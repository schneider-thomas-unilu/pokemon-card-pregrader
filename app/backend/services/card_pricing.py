import json
import logging
import math
import os
import re
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from .graded_pricing import lookup_graded_prices

logger = logging.getLogger(__name__)


def _normalized(value):
    plain = unicodedata.normalize("NFKD", str(value or "")).casefold()
    return re.sub(r"[^a-z0-9]", "", plain)


def _collector_number(value):
    return tuple(
        re.sub(r"(?<!\d)0+(?=\d)", "", _normalized(part))
        for part in str(value or "").split("/")
    )


def _market_rows(card, source, finish):
    if source == "cardmarket":
        name, currency, metric = "Cardmarket", "EUR", "trend"
        variant_key, link_key = "variant_type", "product_url"
        variants = {"normal": "normal", "holo": "holo"}
    else:
        name, currency, metric = "TCGplayer", "USD", "market_price"
        variant_key, link_key = "sub_type_name", "url"
        variants = {"normal": "normal", "holo": "holofoil", "reverse_holo": "reverseholofoil"}

    block = card.get(source) or {}
    url = block.get(link_key) or ""
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in {f"{source}.com", f"www.{source}.com"}:
        url = None

    rows = []
    for row in block.get("prices") or []:
        variant = row.get(variant_key) or ""
        if finish != "unknown" and _normalized(variant) != variants.get(finish):
            continue
        amount = row.get(metric)
        if type(amount) not in (int, float) or not math.isfinite(amount) or amount <= 0:
            continue
        rows.append({
            "market": name, "currency": currency, "amount": amount,
            "metric": "Price trend" if source == "cardmarket" else "Market price",
            "variant": variant, "url": url, "updated_at": row.get("updated_at"),
        })
    return rows


def lookup_card_prices(identity):
    """Look up a specific printing. A pricing failure must leave the card review usable."""
    api_key = os.getenv("CARD_PRICING_KEY", "").strip() or os.getenv("CARD_PRICING_KEY0", "").strip()
    if not api_key:
        return {"message": "Market pricing is unavailable."}
    if not isinstance(identity, dict):
        return {"message": "The card could not be identified for pricing."}
    number = identity.get("collector_number")
    number_parts = _collector_number(number)
    set_code = _normalized(identity.get("set_code"))
    set_name = _normalized(identity.get("set_name"))
    if not isinstance(number, str) or not number_parts[0] or not (set_code or set_name):
        return {"message": "The set and collector number could not be verified for pricing."}

    query = urllib.parse.urlencode({"q": number.strip()[:40], "limit": 100})
    request = urllib.request.Request(
        f"https://api.pokewallet.io/search?{query}",
        headers={"X-API-Key": api_key, "Accept": "application/json", "User-Agent": "A-Eye/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=6) as response:
            payload = json.load(response)
        candidates = {}
        for card in payload["results"]:
            info = card["card_info"]
            if info.get("product_type") == "sealed":
                continue
            actual_number = _collector_number(info.get("card_number"))
            if actual_number[0] != number_parts[0]:
                continue
            if len(number_parts) > 1 and len(actual_number) > 1 and actual_number != number_parts:
                continue
            actual_set = str(info.get("set_name") or "")
            set_names = {_normalized(actual_set), _normalized(actual_set.partition(":")[2])}
            if not ((set_code and set_code == _normalized(info.get("set_code")))
                    or (set_name and set_name in set_names)):
                continue
            candidates[card["id"]] = card
        by_market = {
            source: [card for card in candidates.values() if card.get(source)]
            for source in ("cardmarket", "tcgplayer")
        }
        sources = {source: cards[0] for source, cards in by_market.items() if len(cards) == 1}
        separate_listings = (
            len(candidates) == 2 and len(sources) == 2
            and sources["cardmarket"]["id"] != sources["tcgplayer"]["id"]
        )
        if len(candidates) != 1 and not separate_listings:
            return {"message": "PokéWallet did not return a unique printing for this set and collector number."}

        card = next(iter(candidates.values()))
        finish = identity.get("finish")
        if finish not in ("normal", "holo", "reverse_holo"):
            finish = "unknown"
        prices = [
            row for source, listing in sources.items()
            for row in _market_rows(listing, source, finish)
        ]
        # A numbered Cardmarket listing can represent a different printing even
        # when PokéWallet associates both marketplaces with one catalog entry.
        cardmarket_url = (sources.get("cardmarket", {}).get("cardmarket") or {}).get("product_url") or ""
        numbered_listing = re.search(r"(?:^|[-/])V\d+(?=[-/]|$)", urllib.parse.urlsplit(cardmarket_url).path, re.I)
        info = card["card_info"]
        graded_prices = lookup_graded_prices(sources.get("tcgplayer", {}).get("tcgplayer"), finish)
        return {
            "card": {
                "name": info.get("name"), "set": info.get("set_name") or info.get("set_code"),
                "number": info.get("card_number"),
            },
            "prices": prices,
            "graded_prices": graded_prices,
            "finish_identified": finish != "unknown",
            "printing_needs_confirmation": separate_listings or bool(numbered_listing),
            "message": None if prices else "No market benchmark was available for this finish.",
        }
    except urllib.error.HTTPError as error:
        logger.warning("PokéWallet pricing request failed with status %s", error.code)
        error.close()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        logger.warning("PokéWallet pricing lookup failed (%s)", type(error).__name__)
    return {"message": "PokéWallet pricing is temporarily unavailable."}
