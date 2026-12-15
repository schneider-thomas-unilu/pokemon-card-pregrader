"""Send card photos to Gemini and handle provider retries and timeouts."""

import base64
import json
import logging
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from fastapi import HTTPException

from .gemini_contract import gemini_response_schema, gemini_review_prompt, validate_gemini_review


logger = logging.getLogger(__name__)
GEMINI_MAX_ATTEMPTS = int(os.getenv("GEMINI_MAX_ATTEMPTS", "3"))
GEMINI_RETRY_DELAY_SECONDS = float(
    os.getenv("GEMINI_RETRY_DELAY_SECONDS", "1")
)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
GEMINI_REVIEW_TIMEOUT_SECONDS = 105
GEMINI_TIMEOUT_MESSAGE = "The AI analysis took too long to complete. Please try again."


def analyze_with_gemini(
    image_bytes: bytes, mime_type: str, edge_detail: bytes | None = None,
    back_image: bytes | None = None, side_image: bytes | None = None,
) -> dict[str, Any]:
    """Send the available views together and return the validated review.

    This client uses blocking HTTP, so the route calls it from a worker thread.
    All attempts and backoff delays share one time budget.
    """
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

    # The detail crop is supporting evidence within the front view's coordinates.
    location_views = tuple(
        view for view, photo in (("front", image_bytes), ("back", back_image), ("side", side_image))
        if photo is not None
    )
    encoded_image = base64.b64encode(image_bytes).decode("ascii")
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": gemini_review_prompt(
                        has_back=back_image is not None, has_right_edge=side_image is not None,
                    )},
                    {"inlineData": {"mimeType": mime_type, "data": encoded_image}},
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0,
            "responseMimeType": "application/json",
            "responseSchema": gemini_response_schema(location_views=location_views),
        },
    }
    if edge_detail:
        payload["contents"][0]["parts"].extend([
            {"text": (
                "The next image shows enlarged bands from the upper and lower edges "
                "of the same card, in that order. Use it to inspect the corners and "
                "edge contour. Map locations from this detail back to the original front photo."
            )},
            {"inlineData": {
                "mimeType": "image/jpeg",
                "data": base64.b64encode(edge_detail).decode("ascii"),
            }},
        ])

    parts = payload["contents"][0]["parts"]
    for photo, label in (
        (back_image, "Card back."),
        (side_image, "Right-edge profile."),
    ):
        if photo is not None:
            parts.extend([
                {"text": label},
                {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(photo).decode("ascii")}},
            ])
    deadline = time.monotonic() + GEMINI_REVIEW_TIMEOUT_SECONDS
    attempt_timeout = float(os.getenv("API_TIMEOUT_SECONDS", "45"))
    request_body = json.dumps(payload).encode("utf-8")
    for model_index, model in enumerate(models):
        has_fallback = model_index < len(models) - 1
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            + urllib.parse.quote(model, safe="")
            + ":generateContent"
        )

        for attempt in range(1, GEMINI_MAX_ATTEMPTS + 1):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise HTTPException(status_code=503, detail=GEMINI_TIMEOUT_MESSAGE)
            # Keep some of the review budget for the fallback model.
            timeout = min(attempt_timeout, remaining / 2 if has_fallback else remaining)
            request = urllib.request.Request(
                url,
                data=request_body,
                headers={
                    "Content-Type": "application/json",
                    "X-goog-api-key": api_key,
                },
                method="POST",
            )

            try:
                with urllib.request.urlopen(
                    request,
                    timeout=timeout,
                ) as response:
                    response_body = json.loads(response.read())

                # The candidate text contains the structured review as a JSON string.
                text = response_body["candidates"][0]["content"]["parts"][0]["text"]
                result = json.loads(text)
                validate_gemini_review(result, location_views)
                return result

            except urllib.error.HTTPError as error:
                status = error.code
                # Log the provider status and return app-specific error messages.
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

            # Move to the fallback when configured, otherwise retry with backoff.
            if attempt < GEMINI_MAX_ATTEMPTS:
                if has_fallback:
                    break
                delay = GEMINI_RETRY_DELAY_SECONDS * (2 ** (attempt - 1))
                time.sleep(min(delay, max(0, deadline - time.monotonic())))

        if has_fallback:
            logger.warning(
                "Primary Gemini model failed; trying configured fallback model."
            )

    if time.monotonic() >= deadline:
        raise HTTPException(status_code=503, detail=GEMINI_TIMEOUT_MESSAGE)

    raise HTTPException(
        status_code=503,
        detail="AI analysis is temporarily unavailable. Please try again in a few moments.",
    )
