import re


def parse_query_filters(message: str) -> dict:
    filters = {
        "clean_query": message,
        "max_price": None,
        "min_price": None,
        "min_discount": None,
        "min_rating": None,
        "top_k": 5,
    }

    text = message.lower()

    m = re.search(
        r"(?:under|below|less\s+than|upto|up\s+to|within)\s*(?:rs\.?|inr|₹)?\s*(\d+(?:,\d+)*(?:\.\d+)?)",
        text,
    )
    if m:
        filters["max_price"] = float(m.group(1).replace(",", ""))

    m = re.search(
        r"(?:above|over|more\s+than|greater\s+than|atleast|at\s+least)\s*(?:rs\.?|inr|₹)?\s*(\d+(?:,\d+)*(?:\.\d+)?)",
        text,
    )
    if m:
        filters["min_price"] = float(m.group(1).replace(",", ""))

    m = re.search(
        r"between\s*(?:rs\.?|inr|₹)?\s*(\d+(?:,\d+)*)\s*(?:and|to|-)\s*(?:rs\.?|inr|₹)?\s*(\d+(?:,\d+)*)",
        text,
    )
    if m:
        filters["min_price"] = float(m.group(1).replace(",", ""))
        filters["max_price"] = float(m.group(2).replace(",", ""))

    m = re.search(
        r"(?:more\s+than|above|over|atleast|at\s+least)?\s*(\d+)\s*%\s*(?:off|discount)",
        text,
    )
    if m:
        filters["min_discount"] = int(m.group(1))
    else:
        m = re.search(r"(\d+)\s*%\+\s*(?:off|discount)?", text)
        if m:
            filters["min_discount"] = int(m.group(1))

    m = re.search(
        r"(?:rated?\s*(?:above|over|atleast|at\s+least)?|rating\s*(?:above|over)?|(\d)\s*star)\s*(\d(?:\.\d)?)\+?",
        text,
    )
    if m:
        val = m.group(2) or m.group(1)
        if val:
            filters["min_rating"] = float(val)

    return filters


def relevance_label(score: float) -> str:
    if score >= 0.85:
        return "🟢 Excellent match"
    elif score >= 0.70:
        return "🟡 Good match"
    elif score >= 0.55:
        return "🟠 Moderate match"
    else:
        return "🔴 Weak match"


def discount_label(pct: int) -> str:
    if pct >= 70:
        return f"{pct}% off 🔥"
    elif pct >= 50:
        return f"{pct}% off ✂️"
    elif pct >= 30:
        return f"{pct}% off"
    return f"{pct}% off"
