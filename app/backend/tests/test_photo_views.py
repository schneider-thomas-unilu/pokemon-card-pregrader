import asyncio
import base64
from io import BytesIO
import json
import unittest
from unittest.mock import patch

from fastapi import HTTPException, UploadFile
from PIL import Image

from app.backend.api import routes
from app.backend.main.app import app
from app.backend.services.gemini_contract import DEFECT_TYPES, GEMINI_PROMPT


def photo(name, size, color):
    content = BytesIO()
    Image.new("RGB", size, color).save(content, format="PNG")
    content.seek(0)
    return UploadFile(filename=name, file=content)


class PhotoViewTests(unittest.TestCase):
    def test_api_requires_only_front_photo_and_landmarks(self):
        openapi = app.openapi()
        body = openapi["paths"]["/api/analyze"]["post"]["requestBody"]["content"]["multipart/form-data"]
        schema_name = body["schema"]["$ref"].split("/")[-1]
        schema = openapi["components"]["schemas"][schema_name]
        self.assertEqual(set(schema["required"]), {"image_file", "card_corners", "inner_corners"})
        self.assertTrue({"back_image_file", "side_image_file"} <= schema["properties"].keys())

    def test_optional_views_are_independent_and_labeled(self):
        vision = {
            "eligibility": {
                "is_pokemon_card": True, "card_fully_visible": True,
                "has_obstructive_glare": False, "image_usable": True, "rejection_reason": "",
            },
            "defects": {
                key: {"present": False, "confidence": 0.9, "severity": "none", "evidence": "", "locations": []}
                for key in DEFECT_TYPES
            },
        }
        for use_back, use_side in ((False, False), (True, False), (False, True), (True, True)):
            with self.subTest(back=use_back, side=use_side):
                view_ids = ["front"] + (["back"] if use_back else []) + (["side"] if use_side else [])
                if use_back or use_side:
                    locations = [{"x": 100 + i * 200, "y": 300, "view": view}
                                 for i, view in enumerate(view_ids)]
                else:
                    locations = [{"x": 100, "y": 300}]
                provider_locations = locations
                if use_back and not use_side:
                    provider_locations = locations + [{"x": 700, "y": 300, "view": "side"}]
                if use_side and not use_back:
                    provider_locations = locations + [{"x": 700, "y": 300}]
                vision["defects"]["corner_wear"] = {
                    "present": True, "confidence": 0.9, "severity": "minor",
                    "evidence": "Corner wear at the marked locations.", "locations": provider_locations,
                }
                provider_response = {"candidates": [{"content": {"parts": [{"text": json.dumps(vision)}]}}]}
                front = photo("front.png", (400, 600), "white")
                back = photo("back.png", (800, 1400), "blue") if use_back else None
                side = photo("side.png", (400, 120), "red") if use_side else None
                with (
                    patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}),
                    patch.object(routes, "_quality_gate", return_value=[]) as gate,
                    patch.object(routes, "lookup_card_prices", return_value=None),
                    patch.object(routes.urllib.request, "urlopen") as request,
                ):
                    request.return_value.__enter__.return_value.read.return_value = json.dumps(provider_response).encode()
                    result = asyncio.run(routes.analyze_card(
                        front, "[[25,30],[375,30],[375,570],[25,570]]",
                        "[[55,60],[345,60],[345,540],[55,540]]", back, side,
                    ))

                gate.assert_called_once()
                views = ["front"] + (["back"] if use_back else []) + (["right side"] if use_side else [])
                self.assertEqual(result["photo"]["views"], views)
                self.assertEqual(result["vision"]["defects"]["corner_wear"]["locations"], locations)
                payload = json.loads(request.call_args.args[0].data)
                schema = payload["generationConfig"]["responseSchema"]
                defect = schema["properties"]["defects"]["properties"]["corner_wear"]
                location_schema = defect["properties"]["locations"]["items"]
                parts = payload["contents"][0]["parts"]
                prompt = parts[0]["text"]
                if use_back or use_side:
                    prompt_views = ["front"] + (["back"] if use_back else []) + (["right edge"] if use_side else [])
                    self.assertIn(f"Submitted photo views: {', '.join(prompt_views)}.", prompt)
                    self.assertIn("Use it alone for eligibility and card identification.", prompt)
                    self.assertIn("relative to the entire selected photo.", prompt)
                    self.assertIn("view", location_schema["required"])
                    self.assertEqual(location_schema["properties"]["view"]["enum"], view_ids)
                else:
                    self.assertEqual(prompt, GEMINI_PROMPT)
                    self.assertNotIn("view", location_schema["properties"])
                self.assertEqual("Back: Inspect the reverse surface" in prompt, use_back)
                self.assertEqual("Right edge: Follow the card's outline" in prompt, use_side)
                self.assertEqual(sum("inlineData" in part for part in parts), 2 + use_back + use_side)
                self.assertEqual(parts[1]["inlineData"]["mimeType"], "image/png")
                for i, part in enumerate(parts):
                    label = part.get("text", "")
                    if label.startswith(("Card back.", "Right-edge profile.")):
                        with Image.open(BytesIO(base64.b64decode(parts[i + 1]["inlineData"]["data"]))) as image:
                            self.assertEqual(image.format, "JPEG")
                            self.assertLessEqual(max(image.size), 1280)
                self.assertEqual(any(part.get("text", "").startswith("Card back.") for part in parts), use_back)
                self.assertEqual(any(part.get("text", "").startswith("Right-edge profile.") for part in parts), use_side)

    def test_invalid_optional_image_names_the_view(self):
        upload = UploadFile(filename="invalid.png", file=BytesIO(b"invalid image"))
        with self.assertRaises(HTTPException) as error:
            asyncio.run(routes._read_optional_photo(upload, "Right-side photo"))
        self.assertEqual(error.exception.status_code, 415)
        self.assertIn("right-side photo", error.exception.detail)
