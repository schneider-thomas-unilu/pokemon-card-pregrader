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

    @patch.dict("os.environ", {"CARD_PRICING_KEY": "test-key"})
    @patch("urllib.request.urlopen")
    def test_requires_the_printed_set_language_and_localizes_the_search(self, urlopen):
        english = {**self.card, "id": "english",
                   "card_info": {**self.card["card_info"], "set_id": "10", "language": "fr"}}
        french = {**self.card, "id": "french",
                  "card_info": {**self.card["card_info"], "set_id": "20", "name": "Bulbizarre"}}
        urlopen.side_effect = [
            io.BytesIO(json.dumps({"data": [
                {"set_code": "MEW", "set_id": "10", "language": "eng"},
                {"set_code": "MEW", "set_id": "20", "language": "fre"},
            ]}).encode()),
            io.BytesIO(json.dumps({"results": [english, french]}).encode()),
        ]
        result = lookup_card_prices({**self.identity, "name": "Bulbizarre", "language": "fr"})
        self.assertEqual(result["card"]["language"], "fr")
        self.assertEqual(result["card"]["name"], "Bulbizarre")
        self.assertIn("q=20+001", urlopen.call_args.args[0].full_url)
        self.assertIn("lang=fr", urlopen.call_args.args[0].full_url)

    @patch.dict("os.environ", {"CARD_PRICING_KEY": "test-key"})
    @patch("urllib.request.urlopen")
    def test_english_fallback_is_labeled_when_french_catalog_is_missing(self, urlopen):
        card = {**self.card, "card_info": {**self.card["card_info"], "set_id": "10"}}
        urlopen.side_effect = [
            io.BytesIO(json.dumps({"data": [
                {"set_code": "MEW", "set_id": "10", "language": "eng"},
            ]}).encode()),
            io.BytesIO(json.dumps({"results": [card]}).encode()),
            io.BytesIO(json.dumps({"results": [card]}).encode()),
        ]
        result = lookup_card_prices({
            **self.identity, "name": "Bulbizarre", "english_name": "Bulbasaur", "language": "fr",
        })
        self.assertEqual(result["card"]["language"], "fr")
        self.assertEqual(result["price_language"], "en")
        self.assertTrue(result["shared_reference"])
        self.assertTrue(result["prices"])
        self.assertIn("lang=en", urlopen.call_args.args[0].full_url)

    @patch.dict("os.environ", {"CARD_PRICING_KEY": "test-key"})
    @patch("urllib.request.urlopen")
    def test_recovers_reshiram_expansion_but_labels_shared_prices(self, urlopen):
        card = {**self.card, "card_info": {
            "name": "Reshiram-ex", "card_number": "166/086", "set_id": "20",
            "set_name": "SV: White Flare", "language": "de",
        }}
        other = {**card, "id": "other", "card_info": {**card["card_info"], "name": "Zekrom-ex", "set_id": "30"}}
        urlopen.side_effect = [
            io.BytesIO(json.dumps({"data": [
                {"set_code": "WHT", "set_id": "20", "language": "eng"},
                {"set_code": "BLK", "set_id": "30", "language": "eng"},
            ]}).encode()),
            io.BytesIO(json.dumps({"results": [other, card]}).encode()),
        ]
        result = lookup_card_prices({
            "name": "Reshiram ex", "collector_number": "166/086", "set_name": "Karmesin & Purpur",
            "language": "de", "finish": "normal",
        })
        self.assertEqual(result["card"]["set"], "SV: White Flare")
        self.assertTrue(result["shared_reference"])
        self.assertTrue(result["prices"])
        self.assertEqual(result["graded_prices"], [])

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
