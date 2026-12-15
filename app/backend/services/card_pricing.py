"""Match a card identity to raw and graded market price references."""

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
# Map Gemini's printed-language codes to the aliases used by the set catalog.
SET_LANGUAGES = {
    "en": {"en", "eng"}, "ja": {"ja", "jpn", "jap"}, "de": {"de", "deu", "ger"},
    "fr": {"fr", "fra", "fre"}, "it": {"it", "ita"}, "es": {"es", "spa"},
    "pt": {"pt", "por"}, "ko": {"ko", "kor"}, "th": {"th", "tha"}, "id": {"id", "ind"},
    "zh-cn": {"zh-cn", "chn", "chs"}, "zh-tw": {"zh-tw", "cht"},
}
TCGPLAYER_FINISHES = {"normal": "normal", "holo": "holofoil", "reverse_holo": "reverseholofoil"}


def _normalized(value):
    plain = unicodedata.normalize("NFKD", str(value or "")).casefold()
    return re.sub(r"[^a-z0-9]", "", plain)


def _collector_number(value):
    """Normalize padding while keeping the set denominator and letter prefixes."""
    return tuple(
        re.sub(r"(?<!\d)0+(?=\d)", "", _normalized(part))
        for part in str(value or "").split("/")
    )


def _set_name_matches(provider_name, set_name):
    """Accept catalog names with or without a series prefix before the colon."""
    full_name = str(provider_name or "")
    return bool(set_name) and set_name in {
        _normalized(full_name), _normalized(full_name.partition(":")[2]),
    }


def _name_matches(printed_name, info, *, exact=False):
    """Match catalog names in any script, allowing listing suffixes by default."""
    def normalized_name(value):
        return "".join(char for char in unicodedata.normalize("NFKC", value).casefold() if char.isalnum())

    expected = normalized_name(printed_name)
    if not expected:
        return False
    names = [str(info.get(field) or "") for field in ("name", "clean_name")]
    if exact:
        return any(normalized_name(re.sub(r"\s*-\s*[A-Z]*\d+/[A-Z]*\d+\s*$", "", name, flags=re.I))
                   == expected for name in names)
    return any(normalized_name(name).startswith(expected) for name in names)


def _market_rows(card, source, finish):
    """Convert Cardmarket EUR trends and TCGplayer USD market prices to display rows."""
    if source == "cardmarket":
        name, currency, metric = "Cardmarket", "EUR", "trend"
        variant_key, link_key = "variant_type", "product_url"
        variants = {"normal": "normal", "holo": "holo"}
    else:
        name, currency, metric = "TCGplayer", "USD", "market_price"
        variant_key, link_key = "sub_type_name", "url"
        variants = TCGPLAYER_FINISHES

    block = card.get(source) or {}
    url = block.get(link_key) or ""
    parsed = urllib.parse.urlsplit(url)
    # Display links only when they use HTTPS on the named marketplace.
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


def _could_be_tcgplayer_finish(card, finish):
    """Keep a candidate with compatible or missing US finish data."""
    prices = (card.get("tcgplayer") or {}).get("prices") or []
    variants = {_normalized(row["sub_type_name"]) for row in prices if row.get("sub_type_name")}
    return not variants or TCGPLAYER_FINISHES[finish] in variants


def lookup_card_prices(identity):
    """Look up raw and graded prices for the identified set, number and finish.

    Raw and graded prices can fall back to English independently. The response
    carries each reference language so the frontend can label fallback prices.
    Unavailable or ambiguous matches return a message for the completed review.
    """
    api_key = os.getenv("CARD_PRICING_KEY", "").strip() or os.getenv("CARD_PRICING_KEY0", "").strip()
    if not api_key:
        return {"message": "Market pricing is unavailable."}
    if not isinstance(identity, dict):
        return {"message": "The card could not be identified for pricing."}
    number = identity.get("collector_number")
    number_parts = _collector_number(number)
    set_code = _normalized(identity.get("set_code"))
    set_name = _normalized(identity.get("set_name"))
    language = identity.get("language")
    if language is not None and language not in SET_LANGUAGES:
        return {"message": "A supported printed language could not be verified for pricing."}
    printed_name = str(identity.get("name") or "").strip()
    english_name = str(identity.get("english_name") or "").strip()
    can_recover_set = bool(language and printed_name and len(number_parts) == 2 and all(number_parts))
    if not isinstance(number, str) or not number_parts[0] or not (set_code or set_name or can_recover_set):
        return {"message": "The set and collector number could not be verified for pricing."}
    finish = identity.get("finish")
    if not isinstance(finish, str) or finish not in TCGPLAYER_FINISHES:
        finish = "unknown"
    headers = {"X-API-Key": api_key, "Accept": "application/json", "User-Agent": "PokeView/1.0"}

    def fetch(path):
        request = urllib.request.Request(f"https://api.pokewallet.io/{path}", headers=headers)
        with urllib.request.urlopen(request, timeout=6) as response:
            return json.load(response)

    def find_english_references(named_sets, catalog_languages):
        """Find English records by set or an exact name and full collector number."""
        english_sets = {set_id for set_id in named_sets if catalog_languages[set_id] in SET_LANGUAGES["en"]}
        query = number.strip()[:40]
        if len(english_sets) == 1:
            query = f"{next(iter(english_sets))} {number.split('/')[0].strip()[:40]}"
        params = urllib.parse.urlencode({"q": query, "limit": 100, "lang": "en"})
        matches = {}
        for card in fetch(f"search?{params}")["results"]:
            info = card["card_info"]
            set_id = str(info.get("set_id") or info.get("set_code"))
            if (info.get("product_type") == "sealed"
                    or catalog_languages.get(set_id) not in SET_LANGUAGES["en"]):
                continue
            actual_number = _collector_number(info.get("card_number"))
            if english_sets:
                if (set_id not in english_sets or actual_number[0] != number_parts[0]
                        or (len(number_parts) == len(actual_number) == 2 and actual_number != number_parts)):
                    continue
            elif not (can_recover_set and actual_number == number_parts
                      and _name_matches(english_name or printed_name, info, exact=True)):
                continue
            if english_name and not _name_matches(english_name, info):
                continue
            matches[card["id"]] = card
        return matches

    try:
        set_ids = set()
        catalog_languages = {}
        named_sets = set()
        if language:
            # Search can localize display text, so verify printing language by set ID.
            catalog = fetch("sets")["data"]
            catalog_languages = {str(entry["set_id"]): entry.get("language") for entry in catalog}
            named_sets = {
                str(entry["set_id"]) for entry in catalog
                if ((set_code and set_code == _normalized(entry.get("set_code")))
                    or _set_name_matches(entry.get("name"), set_name))
            }
            set_ids = {
                set_id for set_id in named_sets if catalog_languages[set_id] in SET_LANGUAGES[language]
            }
            if not set_ids and not can_recover_set and not named_sets:
                return {"message": "PokéWallet has no verified price catalog for this set in the printed language."}
        search_query = number.strip()[:40]
        if len(set_ids) == 1:
            search_query = f"{next(iter(set_ids))} {number.split('/')[0].strip()[:40]}"
        params = {"q": search_query, "limit": 100}
        if language:
            params["lang"] = language
        payload = fetch(f"search?{urllib.parse.urlencode(params)}")
        candidates = {}
        references = {}
        for card in payload["results"]:
            info = card["card_info"]
            if info.get("product_type") == "sealed":
                continue
            actual_number = _collector_number(info.get("card_number"))
            if actual_number[0] != number_parts[0]:
                continue
            if len(number_parts) > 1 and len(actual_number) > 1 and actual_number != number_parts:
                continue
            if language:
                set_id = str(info.get("set_id") or info.get("set_code"))
                matches_set = set_id in set_ids
                # Recover a missing set match using the full number and exact name.
                if not set_ids and can_recover_set and actual_number == number_parts and (
                    not named_sets or set_id in named_sets
                ) and _name_matches(printed_name, info, exact=True):
                    catalog_language = catalog_languages.get(set_id)
                    matches_set = catalog_language in SET_LANGUAGES[language]
                    if language != "en" and catalog_language in SET_LANGUAGES["en"]:
                        references[card["id"]] = card
            else:
                matches_set = ((set_code and set_code == _normalized(info.get("set_code")))
                               or _set_name_matches(info.get("set_name"), set_name))
            if not matches_set:
                continue
            candidates[card["id"]] = card
        if not candidates and not references and language and language != "en":
            references = find_english_references(named_sets, catalog_languages)
        if len(references) > 1 and finish != "unknown":
            references = {card_id: card for card_id, card in references.items()
                          if _could_be_tcgplayer_finish(card, finish)}
        shared_reference = not candidates and len(references) == 1
        if shared_reference:
            candidates = references
        if len(candidates) > 1 and printed_name:
            named = {card_id: card for card_id, card in candidates.items()
                     if _name_matches(printed_name, card["card_info"])}
            if named:
                candidates = named
        if len(candidates) > 1 and finish != "unknown":
            # Normal and patterned foils can share a collector number. Keep
            # records without US finish data for the usual marketplace checks.
            candidates = {card_id: card for card_id, card in candidates.items()
                          if _could_be_tcgplayer_finish(card, finish)}
        by_market = {
            source: [card for card in candidates.values() if card.get(source)]
            for source in ("cardmarket", "tcgplayer")
        }
        sources = {source: cards[0] for source, cards in by_market.items() if len(cards) == 1}
        # Keep distinct, unique marketplace matches and flag the printing for confirmation.
        separate_listings = (
            len(candidates) == 2 and len(sources) == 2
            and sources["cardmarket"]["id"] != sources["tcgplayer"]["id"]
        )
        if len(candidates) != 1 and not separate_listings:
            return {"message": "PokéWallet did not return a unique printing for this set and collector number."}

        card = next(iter(candidates.values()))
        prices = [
            row for source, listing in sources.items()
            for row in _market_rows(listing, source, finish)
        ]
        # A numbered Cardmarket listing can represent a different printing even
        # when PokéWallet associates both marketplaces with one catalog entry.
        cardmarket_url = (sources.get("cardmarket", {}).get("cardmarket") or {}).get("product_url") or ""
        numbered_listing = re.search(r"(?:^|[-/])V\d+(?=[-/]|$)", urllib.parse.urlsplit(cardmarket_url).path, re.I)
        info = card["card_info"]
        graded_prices = [] if shared_reference else lookup_graded_prices(
            sources.get("tcgplayer", {}).get("tcgplayer"), finish, language=language,
        )
        graded_reference = None
        # An English graded reference can supplement printed-language raw prices.
        if (not graded_prices and language not in (None, "en") and finish != "unknown"
                and os.getenv("GRADED_PRICING_API_KEY", "").strip()):
            try:
                english = references or find_english_references(named_sets, catalog_languages)
                matches = [listing for listing in english.values()
                           if listing.get("tcgplayer") and _could_be_tcgplayer_finish(listing, finish)]
                if len(matches) == 1:
                    matched = matches[0]
                    graded_prices = lookup_graded_prices(matched["tcgplayer"], finish, language="en")
                    if graded_prices:
                        reference_info = matched["card_info"]
                        graded_reference = {
                            "name": english_name or reference_info.get("clean_name") or reference_info.get("name"),
                            "set": reference_info.get("set_name") or reference_info.get("set_code"),
                            "number": reference_info.get("card_number"),
                            "language": "en",
                        }
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
                if isinstance(error, urllib.error.HTTPError):
                    error.close()
                logger.warning("English graded reference lookup failed (%s)", type(error).__name__)
        return {
            "card": {
                "name": printed_name or info.get("name"), "set": info.get("set_name") or info.get("set_code"),
                "number": info.get("card_number"),
                "language": language,
                "market_url": next((row["url"] for row in _market_rows(
                    sources.get("cardmarket", {}), "cardmarket", "unknown"
                ) if row["url"]), None),
            },
            "prices": prices,
            "graded_prices": graded_prices,
            "graded_reference": graded_reference,
            "finish_identified": finish != "unknown",
            "shared_reference": shared_reference,
            "price_language": "en" if shared_reference else language,
            "printing_needs_confirmation": separate_listings or bool(numbered_listing),
            "message": None if prices else "No market benchmark was available for this finish.",
        }
    except urllib.error.HTTPError as error:
        logger.warning("PokéWallet pricing request failed with status %s", error.code)
        error.close()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        logger.warning("PokéWallet pricing lookup failed (%s)", type(error).__name__)
    return {"message": "PokéWallet pricing is temporarily unavailable."}
