"""HTTP endpoint for a card condition and market review."""

import asyncio
import logging
from typing import Annotated, Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

from ..services.card_pricing import lookup_card_prices
from ..services.centering import calculate_centering
from ..services.gemini_client import (
    GEMINI_REVIEW_TIMEOUT_SECONDS,
    GEMINI_TIMEOUT_MESSAGE,
    analyze_with_gemini,
)
from ..services.grading import estimate_grade
from ..services.photo_quality import photo_quality_problems
from ..services.photo_views import photo_view_problems
from .photo_uploads import (
    build_edge_detail,
    encode_optional_photo,
    read_optional_photo,
    read_photo,
    read_points,
)


router = APIRouter(tags=["Card Analysis"])
logger = logging.getLogger(__name__)
PRICING_TIMEOUT_SECONDS = 20


@router.post("/analyze")
async def analyze_card(
    image_file: Annotated[UploadFile, File()],
    card_corners: Annotated[str, Form()],
    inner_corners: Annotated[str, Form()],
    back_image_file: Annotated[UploadFile | None, File()] = None,
    side_image_file: Annotated[UploadFile | None, File()] = None,
) -> dict[str, Any]:
    """Review a required front photo with optional back and right-edge photos.

    The two corner fields are JSON arrays of four [x, y] pairs in front-photo
    pixels, ordered top left, top right, bottom right, bottom left relative
    to the card. Local validation can return retake guidance before Gemini is
    called. A successful response includes centering, visible findings, an
    experimental grade and market data when available.
    """
    image_bytes, mime_type, image = await read_photo(image_file)
    corners = read_points(card_corners, "Card corners")
    # Image checks and provider calls run off the async request loop.
    retake_reasons = await run_in_threadpool(photo_quality_problems, image, corners)
    if retake_reasons:
        raise HTTPException(
            status_code=422,
            detail={"message": "Photo did not pass the basic quality check.", "retake_reasons": retake_reasons},
        )

    inner = read_points(inner_corners, "Inner printed border")
    if any(x < 0 or y < 0 or x > image.width or y > image.height for x, y in inner):
        raise HTTPException(status_code=422, detail="Selected inner-border corners must be inside the uploaded image.")
    try:
        centering = calculate_centering(corners, inner)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    back = await read_optional_photo(back_image_file, "Back photo")
    side = await read_optional_photo(side_image_file, "Right-side photo")
    retake_reasons = await run_in_threadpool(photo_view_problems, image, corners, back, side)
    if retake_reasons:
        raise HTTPException(
            status_code=422,
            detail={"message": "Check the uploaded photo views.", "retake_reasons": retake_reasons},
        )

    back_image = await run_in_threadpool(encode_optional_photo, back) if back is not None else None
    side_image = await run_in_threadpool(encode_optional_photo, side) if side is not None else None
    edge_detail = await run_in_threadpool(build_edge_detail, image, corners)
    try:
        async with asyncio.timeout(GEMINI_REVIEW_TIMEOUT_SECONDS):
            vision = await run_in_threadpool(
                analyze_with_gemini,
                image_bytes,
                mime_type,
                edge_detail,
                back_image,
                side_image,
            )
    except TimeoutError as error:
        logger.warning("Gemini exceeded the review time limit.")
        raise HTTPException(status_code=503, detail=GEMINI_TIMEOUT_MESSAGE) from error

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

    estimated_grade = estimate_grade(centering, vision)
    # Give pricing its own deadline so the completed review survives a slow lookup.
    try:
        async with asyncio.timeout(PRICING_TIMEOUT_SECONDS):
            pricing = await run_in_threadpool(lookup_card_prices, vision.get("card_identity"))
    except TimeoutError:
        logger.warning("Market pricing exceeded the review time limit.")
        pricing = {"message": "Market pricing took too long to load."}
    submitted_views = [
        label for label, photo in (("front", image_bytes), ("back", back_image), ("right side", side_image))
        if photo is not None
    ]
    result: dict[str, Any] = {
        "estimated_grade": estimated_grade,
        "pricing": pricing,
        "photo": {
            "width": image.width, "height": image.height,
            "quality": "passed_basic_checks", "views": submitted_views,
        },
        "card_corners": corners,
        "inner_corners": inner,
        "centering": centering,
        "vision": vision,
        # The frontend renders these summaries alongside the result.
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
                    "Gemini reviews the submitted views for possible visible wear and "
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
            "outside the submitted views. This is not an official grade or prediction."
        ),
        "limitations": [
            "The numerical grade is an experimental heuristic, not a validated professional grading prediction.",
            "This is a preliminary photo-based aid, not an official grade or authentication.",
            "Only visible areas in the submitted views can be assessed. Hidden or angle-dependent defects may be missed.",
            "Centering is estimated from manually selected corners; inaccurate landmarks, glare, perspective, or an unclear printed border can affect the result.",
        ],
    }
    return result
