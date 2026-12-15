import asyncio
import json
import os
from io import BytesIO
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from fastapi import HTTPException
from fastapi import UploadFile
from PIL import Image, ImageDraw

from app.backend.api import analysis
from app.backend.api.photo_uploads import read_points
from app.backend.services.gemini_client import analyze_with_gemini
from app.backend.services.gemini_contract import (
    DEFECT_TYPES,
    GEMINI_PROMPT,
    gemini_response_schema,
)
from app.backend.services.photo_quality import photo_quality_problems


def valid_review():
    return {
        "eligibility": {
            "is_pokemon_card": True,
            "card_fully_visible": True,
            "has_obstructive_glare": False,
            "image_usable": True,
            "rejection_reason": "",
        },
        "defects": {
            key: {"present": False, "confidence": 0.75, "severity": "none", "evidence": "", "locations": []}
            for key in DEFECT_TYPES
        },
    }


class AnalysisHelpersTests(unittest.TestCase):
    def test_provider_error_returns_a_public_message(self):
        body = BytesIO(b'{"error":"bad request","key":"test-secret"}')
        provider_error = HTTPError("https://example.test", 400, "Bad request", None, body)
        with (
            patch.dict(os.environ, {"GEMINI_API_KEY": "test-secret"}),
            patch("app.backend.services.gemini_client.urllib.request.urlopen", side_effect=provider_error),
            self.assertRaises(HTTPException) as raised,
        ):
            analyze_with_gemini(b"card image", "image/jpeg")
        self.assertEqual(raised.exception.status_code, 502)
        self.assertEqual(raised.exception.detail, "The AI service could not process this photo. Please try again.")

    def test_gemini_request_and_result_match_the_app_contract(self):
        review = valid_review()
        review["defects"]["corner_wear"].update(present=True, severity="minor", evidence="visible evidence")
        provider_response = {
            "candidates": [
                {"content": {"parts": [{"text": json.dumps(review)}]}}
            ]
        }
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
            with patch("app.backend.services.gemini_client.urllib.request.urlopen") as urlopen:
                urlopen.return_value.__enter__.return_value.read.return_value = json.dumps(
                    provider_response
                ).encode()
                result = analyze_with_gemini(b"card image", "image/jpeg")

        request = urlopen.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual(payload["contents"][0]["role"], "user")
        self.assertEqual(payload["contents"][0]["parts"][0]["text"], GEMINI_PROMPT)
        self.assertEqual(payload["contents"][0]["parts"][1]["inlineData"]["mimeType"], "image/jpeg")
        self.assertEqual(payload["generationConfig"]["temperature"], 0)
        self.assertEqual(payload["generationConfig"]["responseSchema"], gemini_response_schema())
        self.assertEqual(request.get_header("X-goog-api-key"), "test-key")
        self.assertEqual(result, review)

    def test_reads_four_numeric_landmarks(self):
        points = read_points("[[0,0],[100,0],[100,200],[0,200]]", "Corners")
        self.assertEqual(points[2], (100.0, 200.0))

    def test_rejects_boolean_landmark_coordinates(self):
        with self.assertRaises(HTTPException):
            read_points("[[true,0],[100,0],[100,200],[0,200]]", "Corners")

    def test_quality_gate_flags_low_resolution(self):
        image = Image.new("RGB", (200, 200), "white")
        reasons = photo_quality_problems(image)
        self.assertTrue(any("higher-resolution" in reason for reason in reasons))

    def test_quality_gate_accepts_a_clear_evenly_lit_photo(self):
        image = Image.new("RGB", (400, 600), "#8ac080")
        draw = ImageDraw.Draw(image)
        draw.rectangle((25, 30, 375, 570), fill="#faf8e9", outline="#222222", width=8)
        draw.rectangle((55, 60, 345, 540), outline="#444444", width=5)
        for y in range(100, 500, 35):
            draw.line((75, y, 325, y + 10), fill="#777777", width=3)
        self.assertEqual(photo_quality_problems(image), [])

    def test_analyze_endpoint_explains_review_basis_and_returns_an_estimated_grade(self):
        image = Image.new("RGB", (400, 600), "#8ac080")
        draw = ImageDraw.Draw(image)
        draw.rectangle((25, 30, 375, 570), fill="#faf8e9", outline="#222222", width=8)
        draw.rectangle((55, 60, 345, 540), outline="#444444", width=5)
        for y in range(100, 500, 35):
            draw.line((75, y, 325, y + 10), fill="#777777", width=3)
        image_bytes = BytesIO()
        image.save(image_bytes, format="JPEG")

        review = valid_review()
        with (
            patch.object(analysis, "analyze_with_gemini", return_value=review),
            patch.object(analysis, "lookup_card_prices", return_value={"message": "Market pricing is unavailable."}),
        ):
            result = asyncio.run(
                analysis.analyze_card(
                    image_file=UploadFile(
                        filename="card.jpg", file=BytesIO(image_bytes.getvalue())
                    ),
                    card_corners="[[25,30],[375,30],[375,570],[25,570]]",
                    inner_corners="[[55,60],[345,60],[345,540],[55,540]]",
                )
            )
        self.assertEqual(len(result["card_corners"]), 4)
        self.assertEqual(result["centering"]["left_right_ratio"], "50.0:50.0")
        self.assertEqual(result["centering"]["top_bottom_ratio"], "50.0:50.0")
        self.assertEqual(result["vision"], review)
        self.assertEqual(result["estimated_grade"], {
            "value": 10,
            "scale": "experimental_1_to_10",
            "centering_deduction": 0,
            "defect_deduction": 0,
        })
        self.assertEqual(
            [item["factor"] for item in result["review_basis"]],
            ["Photo quality", "Card outline", "Centering estimate", "Visible condition"],
        )
        self.assertIn("Left:right 50.0:50.0", result["review_basis"][2]["result"])
        self.assertIn("experimental estimated grade", result["grade_note"])

    def test_analyze_endpoint_rejects_inner_border_outside_card(self):
        image = Image.new("RGB", (400, 600), "#8ac080")
        draw = ImageDraw.Draw(image)
        draw.rectangle((25, 30, 375, 570), fill="#faf8e9", outline="#222222", width=8)
        for y in range(100, 500, 35):
            draw.line((75, y, 325, y + 10), fill="#777777", width=3)
        image_bytes = BytesIO()
        image.save(image_bytes, format="JPEG")

        with self.assertRaises(HTTPException) as raised:
            asyncio.run(
                analysis.analyze_card(
                    image_file=UploadFile(
                        filename="card.jpg", file=BytesIO(image_bytes.getvalue())
                    ),
                    card_corners="[[25,30],[375,30],[375,570],[25,570]]",
                    inner_corners="[[0,0],[345,60],[345,540],[55,540]]",
                )
            )
        self.assertEqual(raised.exception.status_code, 422)
        self.assertIn("inside", raised.exception.detail)


if __name__ == "__main__":
    unittest.main()
