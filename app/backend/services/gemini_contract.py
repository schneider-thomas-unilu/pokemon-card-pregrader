
"""Gemini prompt and structured response schema for the card-condition API."""

import math
from typing import Any


DEFECT_TYPES = (
    "corner_wear",
    "edge_wear",
    "surface_scratch",
    "card_bending",
    "other_visible_issue",
)

GEMINI_PROMPT = """
First, determine whether this image is suitable for a Pokémon card condition review.

ELIGIBILITY CHECKS:

1. is_pokemon_card:
Return true only if the visible card can reasonably be identified as a genuine
Pokémon trading card design. Do not accept other trading cards, playing cards,
documents, posters, or unrelated objects. Do not claim to authenticate the card.

2. card_fully_visible:
Return true only if the entire physical card is visible, including all four
corners and all four edges. If any part is cut off, hidden, or outside the image,
return false.

3. has_obstructive_glare:
Return true if glare, flash reflection, or a bright hotspot obscures details
needed to assess the card. Ordinary holographic patterns are not automatically
obstructive glare.

4. image_usable:
Return true only if the card is sufficiently clear, focused, illuminated,
and detailed for a visual condition review. Return false for severe blur,
extreme darkness, overexposure, or insufficient image quality.

5. rejection_reason:
If any eligibility check fails, provide one short, specific reason explaining
why the photo should be rejected. If all checks pass, return an empty string.
Do not invent problems that are not visible.

If the image is ambiguous, do not approve it. Explain the uncertainty in
rejection_reason.

After the eligibility check, inspect the image for visible card defects.
Do not use defect findings to override a failed eligibility check.

DEFECT CHECKS:

Inspect for visible corner wear, edge wear, surface scratches, and card bending.
Before marking a category absent, inspect all four corners and the full perimeter
individually, then scan the card face. Look for localized whitening, fraying,
flattened or lifted corners, and folds entering from an edge even if most of the
card looks clean. Compare opposite edges and adjacent corners. A visible localized
kink, lifted corner with a distorted edge, or crease that breaks the border is
evidence of deformation even if the rest of the front face appears flat.
For card_bending, report only visible creases, folds, or warping. Do not infer
a bend from perspective, a hand holding the card, or reflections. A single
front photo cannot rule out hidden bends.

Also report other_visible_issue only for visible discoloration, stains, dents,
print defects, or similar issues not covered by the four named categories.
Do not count ordinary card design or holographic patterns as defects.
Do not assess centering; it is measured separately.

For every defect category return:
- present: true only when visible evidence supports the defect.
- confidence: self-assessed confidence from 0 to 1; not calibrated.
- severity MUST be exactly one of these lowercase strings:
  none, minor, moderate, severe.
  If present is false, severity MUST be none.
  If present is true, severity MUST be minor, moderate, or severe.
- evidence: a short description of the visible evidence.
- locations: up to 3 points identifying approximate centers of visible defects.
  Each point must have x and y coordinates from 0 to 1000, where (0,0) is
  the top-left of the uploaded image and (1000,1000) is the bottom-right.
  Return an empty array when no defect is visible.
  Do not invent coordinates or point to ordinary card artwork.

Coordinates refer to the entire uploaded image, not just the card.
Do not infer defects outside visible image areas.
Reflections alone are not proof of scratches.
A single front photo cannot rule out hidden or angle-dependent defects.
This is not an official grade.
For pricing, identify the exact card printing. Transcribe the collector number 
including its printed denominator when readable. Give the official set name and 
short set code only if you can identify them. Use empty strings for unreadable 
or uncertain identifiers. For finish, use unknown unless you can distinguish 
normal, holo, or reverse_holo from this photo. Transcribe the card name as printed,
preserving accents and the original script. Also give the official English card
name in english_name if known, preserving suffixes such as ex or VMAX. Use an
empty string if uncertain. For the set, read the short expansion
code beside the collector number (for example WHT). Use the exact expansion name
when identifiable (for example Weiße Flammen), and leave the name blank if only
the series name (for example Karmesin & Purpur) is known. Identify the language from the printed
card text, even when the name is identical in several languages. Give an empty
name or use "unknown" for language when the corresponding text is unreadable.
Never guess a price.
"""


def gemini_review_prompt(*, has_back: bool, has_right_edge: bool) -> str:
    """Extend the front review with condition instructions for each attached view.

    Eligibility and card identity still come from the front. Locations use a
    0-to-1000 scale along each axis of the photo that supports the finding.
    """
    if not has_back and not has_right_edge:
        return GEMINI_PROMPT

    views = ["front"]
    checks = []
    if has_back:
        views.append("back")
        checks.append(
            "Back: Inspect the reverse surface, all four corners, and the perimeter for "
            "whitening, edge wear, scratches, creases, and other visible damage. "
            "Report a supported defect even if it is absent from the front."
        )
    if has_right_edge:
        views.append("right edge")
        checks.append(
            "Right edge: Follow the card's outline along its full length. Look for bowing, "
            "warping, kinks, or folds that visibly depart from a flat plane. Use this evidence "
            "for card_bending even if the front appears flat. Camera tilt, shadows, or apparent "
            "edge thickness alone are insufficient evidence of bending."
        )

    return "\n".join([
        GEMINI_PROMPT,
        "REVIEW OF SUBMITTED VIEWS:",
        f"Submitted photo views: {', '.join(views)}.",
        "The first image is the front. Use it alone for eligibility and card identification. "
        "Treat the enlarged edge detail, if attached, as part of the front view.",
        "Evaluate each listed view for condition. An unclear optional view provides no evidence "
        "and does not affect whether the front is eligible. Ignore an optional view if it clearly "
        "shows another card. Do not infer damage from views that are missing.",
        *checks,
        "Combine evidence across views into one result per defect category. A defect visible from "
        "multiple views counts once. In each positive result, identify which view supports it. "
        "For each location, set view to front, back, or side (right edge) according to the "
        "photo that shows that point. Use only view values enabled in the response schema. "
        "Measure x and y from 0 to 1000 relative to the entire selected photo. Map any "
        "locations from the enlarged detail back to the original front photo. "
        "Return up to three total locations per defect category, prioritizing different "
        "views when they add evidence. Leave locations empty if there is no reliable point.",
    ])


def gemini_response_schema(*, location_views: tuple[str, ...] = ("front",)) -> dict:
    """Require a location view label when the request contains multiple views."""

    location_schema = {
        "type": "OBJECT",
        "properties": {
            "x": {"type": "INTEGER"},
            "y": {"type": "INTEGER"},
        },
        "required": ["x", "y"],
    }
    if len(location_views) > 1:
        location_schema["properties"]["view"] = {"type": "STRING", "enum": list(location_views)}
        location_schema["required"].append("view")

    eligibility_schema = {
        "type": "OBJECT",
        "properties": {
            "is_pokemon_card": {"type": "BOOLEAN"},
            "card_fully_visible": {"type": "BOOLEAN"},
            "has_obstructive_glare": {"type": "BOOLEAN"},
            "image_usable": {"type": "BOOLEAN"},
            "rejection_reason": {"type": "STRING"},
        },
        "required": [
            "is_pokemon_card",
            "card_fully_visible",
            "has_obstructive_glare",
            "image_usable",
            "rejection_reason",
        ],
    }

    defect_properties = {
        defect: {
            "type": "OBJECT",
            "properties": {
                "present": {"type": "BOOLEAN"},
                "confidence": {"type": "NUMBER"},
                "severity": {
                    "type": "STRING",
                    "enum": ["none", "minor", "moderate", "severe"],
                },
                "evidence": {"type": "STRING"},
                "locations": {
                    "type": "ARRAY",
                    "items": location_schema,
                },
            },
            "required": [
                "present",
                "confidence",
                "severity",
                "evidence",
                "locations",
            ],
        }
        for defect in DEFECT_TYPES
    }

    return {
        "type": "OBJECT",
        "properties": {
            "eligibility": eligibility_schema,
            "card_identity": {
                "type": "OBJECT",
                "properties": {
                    "name": {"type": "STRING"},
                    "english_name": {"type": "STRING"},
                    "language": {
                        "type": "STRING",
                        "enum": ["en", "ja", "de", "fr", "it", "es", "pt", "ko",
                                 "zh-cn", "zh-tw", "th", "id", "other", "unknown"],
                    },
                    "collector_number": {"type": "STRING"},
                    "set_name": {"type": "STRING"},
                    "set_code": {"type": "STRING"},
                    "finish": {
                        "type": "STRING",
                        "enum": ["normal", "holo", "reverse_holo", "unknown"],
                    },
                },
                "required": ["name", "english_name", "language", "collector_number", "set_name", "set_code", "finish"],
            },
            "defects": {
                "type": "OBJECT",
                "properties": defect_properties,
                "required": list(DEFECT_TYPES),
            },
        },
        "required": ["eligibility", "defects", "card_identity"],
    }


def validate_gemini_review(result: dict[str, Any], location_views: tuple[str, ...]) -> None:
    """Validate eligibility and defects before grading or rendering findings.

    Normalize retake text and severity in place. In a review with multiple
    views, drop markers whose view label cannot be mapped to an uploaded photo.
    """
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

        verified_locations = []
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
            if len(location_views) > 1 and point.get("view") not in location_views:
                continue
            verified_locations.append(point)
        item["locations"] = verified_locations
