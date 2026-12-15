import asyncio
from io import BytesIO
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from fastapi import HTTPException, UploadFile
from PIL import Image

from app.backend.api import analysis
from app.backend.services import gemini_client
from app.backend.services.gemini_contract import DEFECT_TYPES


def valid_vision():
    return {
        "eligibility": {
            "is_pokemon_card": True, "card_fully_visible": True,
            "has_obstructive_glare": False, "image_usable": True, "rejection_reason": "",
        },
        "defects": {
            key: {"present": False, "confidence": 0.9, "severity": "none", "evidence": "", "locations": []}
            for key in DEFECT_TYPES
        },
    }


def submit_front():
    content = BytesIO()
    Image.new("RGB", (400, 600), "white").save(content, format="PNG")
    content.seek(0)
    return analysis.analyze_card(
        UploadFile(filename="front.png", file=content),
        "[[25,30],[375,30],[375,570],[25,570]]",
        "[[55,60],[345,60],[345,540],[55,540]]",
    )


class AnalysisTimeoutTests(unittest.TestCase):
    def test_primary_timeout_or_overload_switches_to_fallback_immediately(self):
        vision = valid_vision()
        response = {"candidates": [{"content": {"parts": [{"text": json.dumps(vision)}]}}]}
        failures = [
            TimeoutError(),
            HTTPError("https://example.test", 503, "Overloaded", None, BytesIO()),
        ]
        for failure in failures:
            with (
                self.subTest(failure=type(failure).__name__),
                patch.dict("os.environ", {
                    "GEMINI_API_KEY": "test-key", "GEMINI_MODEL": "primary",
                    "GEMINI_FALLBACK_MODEL": "fallback", "API_TIMEOUT_SECONDS": "90",
                }),
                patch.object(gemini_client, "GEMINI_MAX_ATTEMPTS", 3),
                patch.object(gemini_client.urllib.request, "urlopen", side_effect=[
                    failure, BytesIO(json.dumps(response).encode()),
                ]) as request,
            ):
                self.assertEqual(gemini_client.analyze_with_gemini(b"front", "image/jpeg"), vision)
                self.assertEqual(request.call_count, 2)
                self.assertIn("/models/primary:", request.call_args_list[0].args[0].full_url)
                self.assertIn("/models/fallback:", request.call_args_list[1].args[0].full_url)
                self.assertLessEqual(request.call_args_list[0].kwargs["timeout"], 52.5)

    def test_slow_gemini_returns_a_readable_service_error(self):
        async def threadpool(function, *args):
            if function == analysis.analyze_with_gemini:
                await asyncio.sleep(10)
            return function(*args)

        with (
            patch.object(analysis, "GEMINI_REVIEW_TIMEOUT_SECONDS", 0.01),
            patch.object(analysis, "photo_quality_problems", return_value=[]),
            patch.object(analysis, "run_in_threadpool", side_effect=threadpool),
        ):
            with self.assertRaises(HTTPException) as error:
                asyncio.run(submit_front())
        self.assertEqual(error.exception.status_code, 503)
        self.assertIn("took too long", error.exception.detail)

    def test_slow_pricing_still_returns_the_condition_review(self):
        async def threadpool(function, *args):
            if function == analysis.lookup_card_prices:
                await asyncio.sleep(10)
            return function(*args)

        with (
            patch.object(analysis, "PRICING_TIMEOUT_SECONDS", 0.01),
            patch.object(analysis, "photo_quality_problems", return_value=[]),
            patch.object(analysis, "analyze_with_gemini", return_value=valid_vision()),
            patch.object(analysis, "run_in_threadpool", side_effect=threadpool),
        ):
            review = asyncio.run(submit_front())
        self.assertEqual(review["vision"], valid_vision())
        self.assertIn("took too long", review["pricing"]["message"])
