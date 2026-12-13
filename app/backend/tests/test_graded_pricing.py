import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from app.backend.services.graded_pricing import lookup_graded_prices


class GradedPricingTests(unittest.TestCase):
    tcgplayer = {
        "url": "https://www.tcgplayer.com/product/12345",
        "prices": [{"sub_type_name": "Normal"}, {"sub_type_name": "Reverse Holofoil"}],
    }

    @patch.dict("os.environ", {"GRADED_PRICING_API_KEY": "test-key"})
    @patch("urllib.request.urlopen")
    def test_selects_sales_from_the_matched_printing(self, urlopen):
        sales = {
            "salesByGrade": {"psa10": {"count": 20, "medianPrice": 15}},
            "salesByPrinting": {
                "Reverse Holofoil": {"cgc9_5": {"count": 8, "medianPrice": 42}},
            },
        }
        urlopen.return_value = io.BytesIO(json.dumps({
            "data": [{"tcgPlayerId": 12345, "ebay": sales}],
        }).encode())
        self.assertEqual(lookup_graded_prices(self.tcgplayer, "reverse_holo"), [{
            "grader": "CGC", "grade": 9.5, "amount": 42, "currency": "USD", "sales_count": 8,
        }])
        self.assertIn("tcgPlayerId=12345", urlopen.call_args.args[0].full_url)

    @patch.dict("os.environ", {"GRADED_PRICING_API_KEY": "test-key"})
    @patch("urllib.request.urlopen")
    def test_reads_the_single_card_object_returned_by_product_lookup(self, urlopen):
        card = {
            "tcgPlayerId": "12345",
            "ebay": {"salesByPrinting": {
                "Normal": {"salesByGrade": {"psa10": {"count": 3, "medianPrice": 20}}},
            }},
        }
        urlopen.return_value = io.BytesIO(json.dumps({"data": card}).encode())
        self.assertEqual(lookup_graded_prices(self.tcgplayer, "normal", language="ja"), [{
            "grader": "PSA", "grade": 10.0, "amount": 20, "currency": "USD", "sales_count": 3,
        }])
        self.assertIn("language=japanese", urlopen.call_args.args[0].full_url)

    @patch.dict("os.environ", {"GRADED_PRICING_API_KEY": "test-key"})
    @patch("urllib.request.urlopen")
    def test_does_not_use_primary_prices_for_an_unmatched_finish(self, urlopen):
        urlopen.return_value = io.BytesIO(json.dumps({
            "data": [{"ebay": {"salesByGrade": {"psa10": {"count": 10, "medianPrice": 15}}}}],
        }).encode())
        self.assertEqual(lookup_graded_prices(self.tcgplayer, "reverse_holo"), [])

    @patch.dict("os.environ", {"GRADED_PRICING_API_KEY": "test-key"})
    @patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline"))
    def test_provider_failure_returns_no_quotes(self, _urlopen):
        self.assertEqual(lookup_graded_prices(self.tcgplayer, "normal"), [])
