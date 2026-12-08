import logging
import time
import base64
import json
import math
import os
import urllib.error
import urllib.parse
import urllib.request
from io import BytesIO
from typing import Annotated, Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageStat, UnidentifiedImageError
from starlette.concurrency import run_in_threadpool

from ..services.centering import calculate_centering
from ..services.card_pricing import lookup_card_prices
from ..services.photo_quality import detail_problem, has_pixel_grid, has_visible_outline
from ..services.gemini_contract import (
    DEFECT_TYPES,
    GEMINI_PROMPT,
    gemini_response_schema,
)

router = APIRouter(prefix="/api")
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
ALLOWED_FORMATS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}
logger = logging.getLogger(__name__)

GEMINI_MAX_ATTEMPTS = int(os.getenv("GEMINI_MAX_ATTEMPTS", "3"))
GEMINI_RETRY_DELAY_SECONDS = float(
    os.getenv("GEMINI_RETRY_DELAY_SECONDS", "1")
)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def _read_points(value: str, label: str) -> tuple[tuple[float, float], ...]:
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


def _quality_gate(
    image: Image.Image, corners: tuple[tuple[float, float], ...] | None = None
) -> list[str]:
    reasons = []
    if min(image.size) < 300 or max(image.size) < 400:
        reasons.append("Use a higher-resolution photo (at least 300 × 400 pixels).")

    if corners:
        # Leave room to see the card perimeter and its rounded corners.
        margin = max(2, min(image.size) * 0.01)
        if any(
            not (margin <= x <= image.width - margin and margin <= y <= image.height - margin)
            for x, y in corners
        ):
            reasons.append(
                "The selected card outline is too close to the photo edge. "
                "Retake the photo with all four corners and edges visible and space around the card."
            )
            return reasons

        left = math.floor(min(x for x, _ in corners))
        top = math.floor(min(y for _, y in corners))
        right = math.ceil(max(x for x, _ in corners))
        bottom = math.ceil(max(y for _, y in corners))
        card = image.crop((left, top, right, bottom))
        edges = [math.dist(a, b) for a, b in zip(corners, corners[1:] + corners[:1])]
        short_side, long_side = sorted((min(edges[::2]), min(edges[1::2])))
        if short_side < 240 or long_side < 320:
            reasons.append(
                "The card occupies too few pixels. Move closer and keep the full card in frame."
            )
        if not has_visible_outline(image, corners):
            reasons.append(
                "The full card outline could not be verified. Keep every edge and corner "
                "visible against a contrasting background, and check the selected corners."
            )
    else:
        card = image.copy()

    original_width, original_height = card.size
    if min(card.size) < 5:
        return reasons + ["Move closer so the entire card fills more of the photo."]
    if has_pixel_grid(card):
        reasons.append("The card looks pixelated. Use the original photo at full resolution.")
    card.thumbnail((512, 512), Image.Resampling.LANCZOS)
    mask = Image.new("L", card.size, 255 if corners is None else 0)
    if corners:
        ImageDraw.Draw(mask).polygon(
            [
                ((x - left) * card.width / original_width, (y - top) * card.height / original_height)
                for x, y in corners
            ],
            fill=255,
        )

    # Exclude the outline and filter borders so background detail cannot hide blur.
    mask = mask.filter(ImageFilter.MinFilter(5))
    mask.paste(0, (0, 0, card.width, 2))
    mask.paste(0, (0, card.height - 2, card.width, card.height))
    mask.paste(0, (0, 0, 2, card.height))
    mask.paste(0, (card.width - 2, 0, card.width, card.height))
    card_pixels = mask.histogram()[255]
    if not card_pixels:
        return reasons + ["Move closer so the entire card fills more of the photo."]

    grayscale = card.convert("L")
    mean_luminance = ImageStat.Stat(grayscale, mask).mean[0]
    if mean_luminance < 12:
        reasons.append("The card is too dark; use brighter, even lighting.")
    elif mean_luminance > 245:
        reasons.append("The card is overexposed; reduce glare and use softer lighting.")
    else:
        reasons.extend(_reflection_reasons(card, mask, card_pixels))

    if problem := detail_problem(grayscale, mask):
        reasons.append(problem)
    return reasons


def _reflection_reasons(card: Image.Image, mask: Image.Image, card_pixels: int) -> list[str]:
    # Reflections that wash out detail often clip all three color channels.
    red, green, blue = card.convert("RGB").split()
    highlights = ImageChops.darker(ImageChops.darker(red, green), blue)
    clipped = highlights.point([0] * 250 + [255] * 6).filter(ImageFilter.MinFilter(3))
    clipped = ImageChops.multiply(clipped, mask)
    clipped_pixels = clipped.histogram()[255]
    if clipped_pixels >= 0.08 * card_pixels:
        return ["A bright reflection covers a large part of the card. Tilt the card or use diffuse lighting."]

    # Overlapping windows catch small hotspots that straddle a tile boundary.
    window = max(8, round(min(card.size) * 0.15))
    step = window // 2
    for top in range(0, card.height - window + 1, step):
        for left in range(0, card.width - window + 1, step):
            box = (left, top, left + window, top + window)
            if clipped.crop(box).histogram()[255] >= 0.45 * window**2:
                return ["A local glare spot obscures part of the card. Change the angle or turn off the flash."]
    return []



def _analyze_with_gemini(
    image_bytes: bytes, mime_type: str, edge_detail: bytes | None = None,
) -> dict[str, Any]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="AI analysis is unavailable because the service is not configured.",
        )

    primary_model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
    fallback_model = os.getenv("GEMINI_FALLBACK_MODEL", "").strip()

    models = [primary_model]
    if fallback_model and fallback_model != primary_model:
        models.append(fallback_model)

    encoded_image = base64.b64encode(image_bytes).decode("ascii")
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": GEMINI_PROMPT},
                    {"inlineData": {"mimeType": mime_type, "data": encoded_image}},
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0,
            "responseMimeType": "application/json",
            "responseSchema": gemini_response_schema(),
        },
    }
    if edge_detail:
        payload["contents"][0]["parts"].extend([
            {"text": (
                "The next image shows enlarged bands from the upper and lower edges "
                "of the same card, in that order. Use it to inspect the corners and "
                "edge contour. Report defect locations in the first image only."
            )},
            {"inlineData": {
                "mimeType": "image/jpeg",
                "data": base64.b64encode(edge_detail).decode("ascii"),
            }},
        ])

    for model_index, model in enumerate(models):
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            + urllib.parse.quote(model, safe="")
            + ":generateContent"
        )

        for attempt in range(1, GEMINI_MAX_ATTEMPTS + 1):
            request = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "X-goog-api-key": api_key,
                },
                method="POST",
            )

            try:
                with urllib.request.urlopen(
                    request,
                    timeout=int(os.getenv("API_TIMEOUT_SECONDS", "45")),
                ) as response:
                    response_body = json.loads(response.read())

                text = response_body["candidates"][0]["content"]["parts"][0]["text"]
                result = json.loads(text)
                defects = result["defects"]

                eligibility = result["eligibility"]

                if not isinstance(eligibility, dict):
                    raise ValueError("Invalid eligibility response.")

                required_eligibility_fields = {
                    "is_pokemon_card": bool,
                    "card_fully_visible": bool,
                    "has_obstructive_glare": bool,
                    "image_usable": bool,
                    "rejection_reason": str,
                }

                for field, expected_type in required_eligibility_fields.items():
                    value = eligibility.get(field)

                    if not isinstance(value, expected_type):
                        raise ValueError(f"Invalid eligibility field: {field}.")

                if (
                    eligibility["is_pokemon_card"]
                    and eligibility["card_fully_visible"]
                    and not eligibility["has_obstructive_glare"]
                    and eligibility["image_usable"]
                ):
                    eligibility["rejection_reason"] = ""
                elif not eligibility["rejection_reason"].strip():
                    eligibility["rejection_reason"] = (
                        "The photo is not suitable for a reliable Pokémon card review. "
                        "Please upload a clearer photo showing the entire card."
                    )

                if not isinstance(defects, dict) or set(defects) != set(DEFECT_TYPES):
                    raise ValueError("Unexpected defect categories.")

                allowed_severities = {"none", "minor", "moderate", "severe"}

                for defect_name, item in defects.items():
                    if not isinstance(item, dict):
                        raise ValueError(f"Invalid result for {defect_name}.")

                    present = item.get("present")
                    confidence = item.get("confidence")
                    severity = item.get("severity")
                    evidence = item.get("evidence")
                    locations = item.get("locations")

                    if not isinstance(present, bool):
                        raise ValueError("Invalid defect presence value.")

                    if (
                        isinstance(confidence, bool)
                        or not isinstance(confidence, (int, float))
                        or not math.isfinite(confidence)
                        or not 0 <= confidence <= 1
                    ):
                        raise ValueError("Invalid defect confidence.")

                    if not isinstance(severity, str):
                        raise ValueError("Invalid defect severity.")

                    severity = severity.strip().lower()

                    severity_aliases = {
                        "no": "none",
                        "not present": "none",
                        "low": "minor",
                        "mild": "minor",
                        "medium": "moderate",
                        "high": "severe",
                    }

                    severity = severity_aliases.get(severity, severity)

                    if severity not in allowed_severities:
                        raise ValueError("Invalid defect severity.")

                    item["severity"] = severity

                    if not isinstance(evidence, str):
                        raise ValueError("Invalid defect evidence.")

                    if not isinstance(locations, list) or len(locations) > 3:
                        raise ValueError("Invalid defect locations.")

                    if not present and (severity != "none" or locations):
                        raise ValueError(
                            "Absent defects must have severity none and no locations."
                        )

                    if present and severity == "none":
                        raise ValueError(
                            "Present defects must have a non-none severity."
                        )

                    for point in locations:
                        if not isinstance(point, dict):
                            raise ValueError("Invalid defect location point.")

                        x = point.get("x")
                        y = point.get("y")

                        if (
                            isinstance(x, bool)
                            or not isinstance(x, int)
                            or isinstance(y, bool)
                            or not isinstance(y, int)
                            or not 0 <= x <= 1000
                            or not 0 <= y <= 1000
                        ):
                            raise ValueError("Defect coordinates must be integers from 0 to 1000.")

                return result

            except urllib.error.HTTPError as error:
                status = error.code
                # Do not return Google's response body to the frontend.
                error.close()
                if status == 404:
                    logger.warning("Gemini model not found: model=%s; trying fallback.", model)
                    break
                if status not in RETRYABLE_STATUS_CODES and status != 404:
                    logger.error(
                        "Gemini rejected the request: model=%s status=%s",
                        model,
                        status,
                    )
                    raise HTTPException(
                        status_code=502,
                        detail="The AI service could not process this photo. Please try again.",
                    ) from error

                logger.warning(
                    "Gemini temporary/model error: model=%s status=%s attempt=%s",
                    model,
                    status,
                    attempt,
                )

            except (urllib.error.URLError, TimeoutError) as error:
                logger.warning(
                    "Gemini network error: model=%s attempt=%s error_type=%s",
                    model,
                    attempt,
                    type(error).__name__,
                )

            except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as error:
                logger.error(
                    "Gemini returned an invalid response: model=%s error_type=%s detail=%s",
                    model,
                    type(error).__name__,
                    str(error)[:300],
                )
                raise HTTPException(
                    status_code=502,
                    detail="The AI service returned an invalid analysis. Please try again.",
                ) from error

            if attempt < GEMINI_MAX_ATTEMPTS:
                delay = GEMINI_RETRY_DELAY_SECONDS * (2 ** (attempt - 1))
                time.sleep(delay)

        if model_index < len(models) - 1:
            logger.warning(
                "Primary Gemini model failed; trying configured fallback model."
            )

    raise HTTPException(
        status_code=503,
        detail="AI analysis is temporarily unavailable. Please try again in a few moments.",
    )


def _centering_penalty(ratio: str) -> int:
    """Apply experimental deductions based on the more uneven centering ratio."""
    try:
        first, second = (float(value) for value in ratio.split(":"))
    except (ValueError, AttributeError):
        raise ValueError("Invalid centering ratio.")

    total = first + second
    if total <= 0:
        raise ValueError("Invalid centering ratio.")

    worst_share = max(first, second) / total * 100

    if worst_share <= 55:
        return 0
    if worst_share <= 60:
        return 1
    if worst_share <= 65:
        return 2
    if worst_share <= 70:
        return 3
    return 4


def _estimate_grade(
    centering: dict[str, Any],
    vision: dict[str, Any],
) -> dict[str, Any]:
    """Calculate an experimental whole-number grade from 1 to 10."""

    grade = 10

    # Centering deduction: use the worse of horizontal and vertical centering.
    horizontal_penalty = _centering_penalty(
        centering["left_right_ratio"]
    )
    vertical_penalty = _centering_penalty(
        centering["top_bottom_ratio"]
    )
    centering_deduction = max(horizontal_penalty, vertical_penalty)
    grade -= centering_deduction

    # Defect deductions based on Gemini's reported severity.
    severity_deductions = {
        "none": 0,
        "minor": 1,
        "moderate": 2,
        "severe": 4,
    }

    defect_deductions = 0

    for item in vision["defects"].values():
        if item["present"]:
            defect_deductions += severity_deductions[item["severity"]]

    grade -= defect_deductions
    grade = max(1, min(10, round(grade)))

    return {
        "value": grade,
        "scale": "experimental_1_to_10",
        "centering_deduction": centering_deduction,
        "defect_deduction": defect_deductions,
    }


def _edge_detail(image: Image.Image, corners: tuple[tuple[float, float], ...]) -> bytes:
    xs, ys = zip(*corners)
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


@router.post("/analyze")
async def analyze_card(
    image_file: Annotated[UploadFile, File()],
    card_corners: Annotated[str, Form()],
    inner_corners: Annotated[str, Form()],
) -> dict[str, Any]:
    image_bytes = await image_file.read(MAX_UPLOAD_BYTES + 1)
    if len(image_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413, detail=f"Image exceeds the {MAX_UPLOAD_MB} MB upload limit."
        )
    try:
        with Image.open(BytesIO(image_bytes)) as source:
            image_format = source.format
            if source.width * source.height > 30_000_000:
                raise HTTPException(
                    status_code=413,
                    detail="Image resolution exceeds the 30-megapixel limit.",
                )
            image = ImageOps.exif_transpose(source).convert("RGB")
    except (UnidentifiedImageError, OSError) as error:
        raise HTTPException(status_code=415, detail="Upload a valid JPEG, PNG, or WebP image.") from error
    if image_format not in ALLOWED_FORMATS:
        raise HTTPException(status_code=415, detail="Upload a valid JPEG, PNG, or WebP image.")

    corners = _read_points(card_corners, "Card corners")
    retake_reasons = await run_in_threadpool(_quality_gate, image, corners)
    if retake_reasons:
        raise HTTPException(
            status_code=422,
            detail={"message": "Photo did not pass the basic quality check.", "retake_reasons": retake_reasons},
        )

    inner = _read_points(inner_corners, "Inner printed border")
    if any(x < 0 or y < 0 or x > image.width or y > image.height for x, y in inner):
        raise HTTPException(status_code=422, detail="Selected inner-border corners must be inside the uploaded image.")
    try:
        centering = calculate_centering(corners, inner)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    edge_detail = await run_in_threadpool(_edge_detail, image, corners)
    vision = await run_in_threadpool(
        _analyze_with_gemini,
        image_bytes,
        ALLOWED_FORMATS[image_format],
        edge_detail,
    )

    eligibility = vision["eligibility"]

    if (
        not eligibility["is_pokemon_card"]
        or not eligibility["card_fully_visible"]
        or eligibility["has_obstructive_glare"]
        or not eligibility["image_usable"]
    ):
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Photo rejected",
                "retake_reasons": [eligibility["rejection_reason"]],
            },
        )

    estimated_grade = _estimate_grade(centering, vision)
    pricing = await run_in_threadpool(lookup_card_prices, vision.get("card_identity"))
    result: dict[str, Any] = {
        "estimated_grade": estimated_grade,
        "pricing": pricing,
        "photo": {"width": image.width, "height": image.height, "quality": "passed_basic_checks"},
        "card_corners": corners,
        "inner_corners": inner,
        "centering": centering,
        "vision": vision,
        "review_basis": [
            {
                "factor": "Photo quality",
                "explanation": (
                    "The app checked card resolution, pixelation, focus, visible edges, "
                    "brightness, reflections, and local glare before accepting the photo."
                ),
                "result": (
                    f"Passed basic checks at {image.width} × {image.height} pixels."
                ),
            },
            {
                "factor": "Card outline",
                "explanation": (
                    "You marked the four outside card corners, which define the "
                    "card plane used to correct perspective in the centering calculation."
                ),
                "result": "Four outside card corners marked.",
            },
            {
                "factor": "Centering estimate",
                "explanation": (
                    "The app maps the selected inner printed-border corners into a "
                    "front-on unit square using a projective transform, then compares "
                    "the opposing border widths. Accuracy depends on landmark placement."
                ),
                "result": (
                    f"Left:right {centering['left_right_ratio']} · "
                    f"Top:bottom {centering['top_bottom_ratio']}."
                ),
            },
            {
                "factor": "Visible condition",
                "explanation": (
                    "Gemini reviews this photo for possible visible wear and "
                    "reports evidence with model-reported confidence. "
                    "This confidence is not calibrated."
                ),
                "result": (
                    f"{sum(item['present'] for item in vision['defects'].values())} possible "
                    "visible issue categories noted; see findings above."
                ),
            },
        ],
        "grade_note": (
            "This is an experimental estimated grade on a 1-to-10 scale, "
            "calculated from measured centering and AI-reported visible defects. "
            "The deduction rules are prototype heuristics and have not been "
            "calibrated against professional grading results. AI may miss "
            "defects, and hidden or angle-dependent damage cannot be assessed "
            "from one photo. This is not an official grade or prediction."
        ),
        "limitations": [
            "The numerical grade is an experimental heuristic, not a validated professional grading prediction.",
            "This is a preliminary photo-based aid, not an official grade or authentication.",
            "Only visible areas in this photo can be assessed; hidden or angle-dependent defects may be missed.",
            "Centering is estimated from manually selected corners; inaccurate landmarks, glare, perspective, or an unclear printed border can affect the result.",
        ],
    }
    return result
