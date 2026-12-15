import asyncio
import base64
from io import BytesIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps

from app.backend.api import analysis
from app.backend.api.photo_uploads import read_optional_photo
from app.backend.main.app import app
from app.backend.services import gemini_client
from app.backend.services.gemini_contract import DEFECT_TYPES, GEMINI_PROMPT
from app.backend.services.photo_views import photo_view_problems


def evaluation_photo(name):
    path = Path(__file__).resolve().parents[3] / "evaluation" / "images" / name
    return UploadFile(filename=name, file=BytesIO(path.read_bytes()))


def photo(name, size, color):
    content = BytesIO()
    Image.new("RGB", size, color).save(content, format="PNG")
    content.seek(0)
    return UploadFile(filename=name, file=content)


class PhotoViewTests(unittest.TestCase):
    def test_api_requires_only_front_photo_and_landmarks(self):
        openapi = app.openapi()
        operation = openapi["paths"]["/api/analyze"]["post"]
        self.assertEqual(operation["tags"], ["Card Analysis"])
        body = operation["requestBody"]["content"]["multipart/form-data"]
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
                back = evaluation_photo("image1_back.jpg") if use_back else None
                side = evaluation_photo("image1_side.jpg") if use_side else None
                with (
                    patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}),
                    patch.object(analysis, "photo_quality_problems", return_value=[]) as gate,
                    patch.object(analysis, "lookup_card_prices", return_value=None),
                    patch.object(gemini_client.urllib.request, "urlopen") as request,
                ):
                    request.return_value.__enter__.return_value.read.return_value = json.dumps(provider_response).encode()
                    result = asyncio.run(analysis.analyze_card(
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

    def test_mismatched_views_stop_the_review_before_gemini(self):
        front = evaluation_photo("image1.jpeg")
        back = evaluation_photo("image1_side.jpg")
        side = evaluation_photo("image1_back.jpg")
        with (
            patch.object(analysis, "photo_quality_problems", return_value=[]),
            patch.object(analysis, "analyze_with_gemini") as gemini,
            self.assertRaises(HTTPException) as error,
        ):
            asyncio.run(analysis.analyze_card(
                front, "[[25,30],[1450,30],[1450,2000],[25,2000]]",
                "[[55,60],[1400,60],[1400,1950],[55,1950]]", back, side,
            ))

        self.assertEqual(error.exception.status_code, 422)
        reasons = error.exception.detail["retake_reasons"]
        self.assertTrue(any(reason.startswith("Back photo") for reason in reasons))
        self.assertTrue(any(reason.startswith("Right-side photo") for reason in reasons))
        gemini.assert_not_called()

    def test_a_card_back_or_edge_in_the_front_slot_stops_the_review_before_gemini(self):
        for suffix in ("back", "side"):
            with (
                self.subTest(view=suffix),
                patch.object(analysis, "photo_quality_problems", return_value=[]),
                patch.object(analysis, "analyze_with_gemini") as gemini,
                self.assertRaises(HTTPException) as error,
            ):
                asyncio.run(analysis.analyze_card(
                    evaluation_photo(f"image5_{suffix}.jpg"),
                    "[[250,200],[3200,200],[3200,4300],[250,4300]]",
                    "[[280,230],[3170,230],[3170,4270],[280,4270]]",
                ))

            self.assertEqual(error.exception.status_code, 422)
            reasons = error.exception.detail["retake_reasons"]
            self.assertTrue(any(reason.startswith("Front photo") for reason in reasons))
            gemini.assert_not_called()

    def test_accepts_a_sideways_photo_of_a_bent_card_back(self):
        front = Image.new("RGB", (400, 600), "white")
        corners = ((25, 30), (375, 30), (375, 570), (25, 570))
        with Image.open(evaluation_photo("image7_back.jpg").file) as image:
            back = ImageOps.exif_transpose(image).transpose(Image.Transpose.ROTATE_90)
        self.assertEqual(photo_view_problems(front, corners, back, None), [])

    def test_invalid_optional_image_names_the_view(self):
        upload = UploadFile(filename="invalid.png", file=BytesIO(b"invalid image"))
        with self.assertRaises(HTTPException) as error:
            asyncio.run(read_optional_photo(upload, "Right-side photo"))
        self.assertEqual(error.exception.status_code, 415)
        self.assertIn("right-side photo", error.exception.detail)
