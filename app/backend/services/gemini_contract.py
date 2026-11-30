
"""Gemini prompt and structured response schema for the card-condition API."""

DEFECT_TYPES = (
    "corner_wear",
    "edge_wear",
    "surface_scratch",
    "card_bending",
    "other_visible_issue",
)

GEMINI_PROMPT = (
    "Inspect this Pokémon card photo for visible corner wear, edge wear, "
    "surface scratches, and card bending. For card_bending, report only "
    "visible creases, folds, or warping; do not infer a bend from perspective, "
    "a hand holding the card, or reflections. A single front photo cannot "
    "rule out hidden bends. Also report other_visible_issue only for visible "
    "discoloration, stains, dents, print defects, or similar issues not "
    "covered by the four named categories. Do not count ordinary card design "
    "or holographic patterns as defects. Do not assess centering; it is "
    "measured separately.\n\n"
    "For every defect category return:\n"
    "- present: true only when visible evidence supports the defect.\n"
    "- confidence: self-assessed confidence from 0 to 1; not calibrated.\n"
    "- severity MUST be exactly one of these lowercase strings: "
    "none, minor, moderate, severe. Do not use any other wording. "
    "If present is false, severity MUST be none. "
    "If present is true, severity MUST be minor, moderate, or severe.\n"
    "- evidence: a short description of the visible evidence.\n"
    "- locations: up to 3 points identifying the approximate centers of "
    "visible defects. Each point must have x and y coordinates from 0 to "
    "1000, where (0,0) is the top-left of the uploaded image and (1000,1000) "
    "is the bottom-right. Return an empty array when no defect is visible. "
    "Do not invent coordinates or point to ordinary card artwork.\n\n"
    "Coordinates refer to the entire uploaded image, not just the card. "
    "Do not infer defects outside visible image areas. Reflections alone "
    "are not proof of scratches. A single front photo cannot rule out "
    "hidden or angle-dependent defects. This is not an official grade.\n\n"
    "For pricing, identify the exact card printing. Transcribe the collector number "
    "including its printed denominator when readable. Give the official set name and "
    "short set code only if you can identify them. Use empty strings for unreadable "
    "or uncertain identifiers. For finish, use unknown unless you can distinguish "
    "normal, holo, or reverse_holo from this photo. Never guess a price."
)


def gemini_response_schema() -> dict:
    """Return the JSON schema expected from Gemini."""

    location_schema = {
        "type": "OBJECT",
        "properties": {
            "x": {"type": "INTEGER"},
            "y": {"type": "INTEGER"},
        },
        "required": ["x", "y"],
    }

    properties = {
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
            "card_identity": {
                "type": "OBJECT",
                "properties": {
                    "collector_number": {"type": "STRING"},
                    "set_name": {"type": "STRING"},
                    "set_code": {"type": "STRING"},
                    "finish": {
                        "type": "STRING",
                        "enum": ["normal", "holo", "reverse_holo", "unknown"],
                    },
                },
                "required": ["collector_number", "set_name", "set_code", "finish"],
            },
            "defects": {
                "type": "OBJECT",
                "properties": properties,
                "required": list(DEFECT_TYPES),
            }
        },
        "required": ["defects", "card_identity"],
    }
