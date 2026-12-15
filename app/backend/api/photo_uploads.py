"""Decode the photo and corner fields in a card review upload."""

import json
import math
import os
from io import BytesIO

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError


MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
ALLOWED_FORMATS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}


def read_points(value: str, label: str) -> tuple[tuple[float, float], ...]:
    """Parse four pixel pairs. The quality and centering checks handle their geometry."""
    try:
        points = json.loads(value)
    except json.JSONDecodeError as error:
        raise HTTPException(status_code=422, detail=f"{label} must be valid JSON.") from error
    if not isinstance(points, list) or len(points) != 4:
        raise HTTPException(status_code=422, detail=f"{label} must contain four corners.")
    valid_points = all(
        isinstance(point, list)
        and len(point) == 2
        and all(
            not isinstance(value, bool)
            and isinstance(value, (int, float))
            and math.isfinite(value)
            for value in point
        )
        for point in points
    )
    if not valid_points:
        raise HTTPException(
            status_code=422, detail=f"{label} corners must each contain finite numeric x and y coordinates."
        )
    return tuple((float(point[0]), float(point[1])) for point in points)


def build_edge_detail(image: Image.Image, corners: tuple[tuple[float, float], ...]) -> bytes:
    """Stack the upper and lower bands of the front crop for Gemini to inspect."""
    xs, ys = zip(*corners)
    # Leave a little background around the perimeter to show the edge contour.
    padding = round(min(max(xs) - min(xs), max(ys) - min(ys)) * 0.035)
    crop = image.crop((
        max(0, math.floor(min(xs)) - padding), max(0, math.floor(min(ys)) - padding),
        min(image.width, math.ceil(max(xs)) + padding), min(image.height, math.ceil(max(ys)) + padding),
    ))
    crop.thumbnail((1440, 1920), Image.Resampling.LANCZOS)
    band = max(1, round(crop.height * 0.25))
    detail = Image.new("RGB", (crop.width, 2 * band + 12), "#707070")
    detail.paste(crop.crop((0, 0, crop.width, band)), (0, 0))
    detail.paste(crop.crop((0, crop.height - band, crop.width, crop.height)), (0, band + 12))
    output = BytesIO()
    detail.save(output, format="JPEG", quality=94)
    return output.getvalue()


async def read_photo(upload: UploadFile, label: str = "Image") -> tuple[bytes, str, Image.Image]:
    """Return the original bytes, detected MIME type and EXIF-oriented RGB image.

    The local photo checks and corner coordinates use the oriented pixels.
    """
    image_bytes = await upload.read(MAX_UPLOAD_BYTES + 1)
    if len(image_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413, detail=f"{label} exceeds the {MAX_UPLOAD_MB} MB upload limit."
        )
    invalid_format = ("Upload a valid JPEG, PNG, or WebP image." if label == "Image"
                      else f"Upload a valid JPEG, PNG, or WebP for the {label.lower()}.")
    try:
        with Image.open(BytesIO(image_bytes)) as source:
            # Inspect the actual format and dimensions before decoding the pixels.
            image_format = source.format
            if image_format not in ALLOWED_FORMATS:
                raise HTTPException(status_code=415, detail=invalid_format)
            if source.width * source.height > 30_000_000:
                raise HTTPException(
                    status_code=413,
                    detail=f"{label} resolution exceeds the 30-megapixel limit.",
                )
            image = ImageOps.exif_transpose(source).convert("RGB")
    except (UnidentifiedImageError, OSError) as error:
        raise HTTPException(status_code=415, detail=invalid_format) from error
    return image_bytes, ALLOWED_FORMATS[image_format], image


async def read_optional_photo(upload: UploadFile | None, label: str) -> Image.Image | None:
    """Apply the same upload limits to optional views when present."""
    if upload is None:
        return None
    _, _, image = await read_photo(upload, label)
    return image


def encode_optional_photo(image: Image.Image) -> bytes:
    """Resize the validated view in place and encode a bounded JPEG for Gemini."""
    image.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
    output = BytesIO()
    image.save(output, format="JPEG", quality=90)
    return output.getvalue()
