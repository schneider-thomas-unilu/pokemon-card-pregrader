import json
import logging
import math
import os
import re
import urllib.error
import urllib.parse
import urllib.request

logger = logging.getLogger(__name__)
GRADE_LABEL = re.compile(r"(psa|cgc|bgs|sgc|tag)(10|[1-9](?:_5)?)")


def lookup_graded_prices(tcgplayer, finish):
    api_key = os.getenv("GRADED_PRICING_API_KEY", "").strip()
    if not api_key or not tcgplayer:
        return []

    url = urllib.parse.urlsplit(tcgplayer.get("url") or "")
    product = re.match(r"/product/(\d+)(?:/|$)", url.path)
    if url.hostname not in {"tcgplayer.com", "www.tcgplayer.com"} or not product:
        return []

    printing = {"normal": "Normal", "holo": "Holofoil", "reverse_holo": "Reverse Holofoil"}.get(finish)
    variants = {row.get("sub_type_name") for row in tcgplayer.get("prices") or []}
    if not printing or (variants and printing not in variants):
        return []

    product_id = product[1]
    query = urllib.parse.urlencode({"tcgPlayerId": product_id, "includeEbay": "true"})
    request = urllib.request.Request(
        f"https://www.pokemonpricetracker.com/api/v2/cards?{query}",
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=6) as response:
            cards = json.load(response)["data"]
        if len(cards) != 1 or str(cards[0].get("tcgPlayerId", product_id)) != product_id:
            return []
        sales = cards[0].get("ebay") or {}
        by_printing = sales.get("salesByPrinting") or {}
        grades = next((value for key, value in by_printing.items()
                       if key.casefold() == printing.casefold()), None)
        if grades is None and not by_printing and variants == {printing}:
            grades = sales.get("salesByGrade")
        if not grades:
            return []
        grades = grades.get("salesByGrade", grades)

        rows = []
        for key, stats in grades.items():
            grade = GRADE_LABEL.fullmatch(key)
            if not grade or not isinstance(stats, dict):
                continue
            amount, count = stats.get("medianPrice"), stats.get("count")
            if (type(amount) not in (int, float) or not math.isfinite(amount) or amount <= 0
                    or type(count) is not int or count < 1):
                continue
            rows.append({
                "grader": grade[1].upper(),
                "grade": float(grade[2].replace("_", ".")),
                "amount": amount,
                "currency": "USD",
                "sales_count": count,
            })
        return sorted(rows, key=lambda row: (row["grader"] != "PSA", row["grader"], -row["grade"]))
    except urllib.error.HTTPError as error:
        logger.warning("Graded price lookup returned HTTP %s", error.code)
        error.close()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        logger.warning("Graded price lookup failed (%s)", type(error).__name__)
    return []
