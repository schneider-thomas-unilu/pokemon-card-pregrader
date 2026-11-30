import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from app.backend.services.card_pricing import lookup_card_prices


class CardPricingTests(unittest.TestCase):
    identity = {"collector_number": "001/165", "set_code": "MEW", "finish": "normal"}
    card = {
        "id": "test-card",
        "card_info": {"name": "Bulbasaur", "set_code": "MEW", "card_number": "1/165"},
        "cardmarket": {"prices": [{"variant_type": "normal", "trend": 1.25}]},
        "tcgplayer": {"prices": [
            {"sub_type_name": "Normal", "market_price": 1.50},
            {"sub_type_name": "Reverse Holofoil", "market_price": 4.00},
        ]},
    }

    @patch.dict("os.environ", {"CARD_PRICING_KEY": "pk_test-key", "CARD_PRICING_KEY0": "older-key"})
    @patch("urllib.request.urlopen")
    def test_compares_the_matched_printing_and_finish(self, urlopen):
        wrong_set = {**self.card, "id": "wrong-set",
                     "card_info": {**self.card["card_info"], "set_code": "OTHER"}}
        urlopen.return_value = io.BytesIO(json.dumps({"results": [wrong_set, self.card]}).encode())
        result = lookup_card_prices(self.identity)
        self.assertEqual(urlopen.call_args.args[0].get_header("X-api-key"), "pk_test-key")
        self.assertEqual([(row["currency"], row["amount"]) for row in result["prices"]],
                         [("EUR", 1.25), ("USD", 1.50)])

    @patch.dict("os.environ", {"CARD_PRICING_KEY": "test-key"})
    @patch("urllib.request.urlopen")
    def test_compares_separate_us_and_eu_catalog_records(self, urlopen):
        us = {**self.card, "id": "pk_us", "cardmarket": None}
        eu = {**self.card, "id": "eu", "tcgplayer": None}
        urlopen.return_value = io.BytesIO(json.dumps({"results": [us, eu]}).encode())
        result = lookup_card_prices(self.identity)
        self.assertEqual({row["currency"] for row in result["prices"]}, {"EUR", "USD"})
        self.assertTrue(result["printing_needs_confirmation"])

    @patch.dict("os.environ", {"CARD_PRICING_KEY0": "test-key"})
    @patch("urllib.request.urlopen")
    def test_ambiguous_printings_are_not_priced(self, urlopen):
        duplicate = {**self.card, "id": "alternate-printing"}
        urlopen.return_value = io.BytesIO(json.dumps({"results": [self.card, duplicate]}).encode())
        self.assertIn("unique printing", lookup_card_prices(self.identity)["message"])

    @patch.dict("os.environ", {"CARD_PRICING_KEY0": "test-key"})
    @patch("urllib.request.urlopen")
    def test_numbered_market_listing_requires_printing_confirmation(self, urlopen):
        card = {**self.card, "cardmarket": {
            **self.card["cardmarket"], "product_url": "https://www.cardmarket.com/Pokemon/Bulbasaur-V3-MEW001",
        }}
        urlopen.return_value = io.BytesIO(json.dumps({"results": [card]}).encode())
        self.assertTrue(lookup_card_prices(self.identity)["printing_needs_confirmation"])

    @patch.dict("os.environ", {"CARD_PRICING_KEY0": "test-key"})
    @patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline"))
    def test_pricing_failure_returns_a_fallback(self, _urlopen):
        self.assertIn("temporarily unavailable", lookup_card_prices(self.identity)["message"])
