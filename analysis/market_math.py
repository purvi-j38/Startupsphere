import re
from typing import Any, Dict, Optional, Tuple


_CURRENCY_PATTERNS = [
    ("INR", re.compile(r"(?:₹|\binr\b|\brs\.?\b|\brupees?\b)", re.IGNORECASE)),
    ("EUR", re.compile(r"(?:€|\beur\b|\beuros?\b)", re.IGNORECASE)),
    ("GBP", re.compile(r"(?:£|\bgbp\b|\bpounds?\b)", re.IGNORECASE)),
    ("USD", re.compile(r"(?:\$|\busd\b|\bdollars?\b)", re.IGNORECASE)),
]

_MULT_PATTERNS = [
    (re.compile(r"\b(?:trillion|tn|t)\b", re.IGNORECASE), 1e12),
    (re.compile(r"\b(?:billion|bn|b)\b", re.IGNORECASE), 1e9),
    (re.compile(r"\b(?:crores?|cr\.?)\b", re.IGNORECASE), 1e7),
    (re.compile(r"\b(?:million|mn|m)\b", re.IGNORECASE), 1e6),
    (re.compile(r"\b(?:lakhs?|lac|lacs)\b", re.IGNORECASE), 1e5),
    (re.compile(r"\b(?:thousand|k)\b", re.IGNORECASE), 1e3),
]

_NUMBER_RE = re.compile(
    r"(\d{1,3}(?:,\d{2,3})+|\d+(?:\.\d+)?)\s*(trillion|tn|t|billion|bn|b|crores?|cr\.?|million|mn|m|lakhs?|lac|lacs|thousand|k)?\b",
    re.IGNORECASE,
)


def parse_market_amount(raw: Any) -> Tuple[Optional[float], Optional[str]]:
    """
    Extracts (numeric_magnitude, currency_code) from strings like
    '$12.4 Billion USD', '₹1,200 Cr', 'INR 250M', '$25 Million'.
    Uses the first numeric token (handles ranges like '$10M - $20M' gracefully).
    """
    if not raw:
        return None, None
    text = str(raw).strip()
    if not text:
        return None, None

    currency = None
    for code, pat in _CURRENCY_PATTERNS:
        if pat.search(text):
            currency = code
            break

    match = _NUMBER_RE.search(text)
    if not match:
        return None, currency

    num_str = match.group(1).replace(",", "")
    suffix = (match.group(2) or "").strip()
    try:
        value = float(num_str)
    except ValueError:
        return None, currency

    multiplier = 1.0
    if suffix:
        for pat, mult in _MULT_PATTERNS:
            if pat.fullmatch(suffix):
                multiplier = mult
                break
    return value * multiplier, currency


def _format_pct(ratio: float) -> str:
    pct = ratio * 100.0
    if pct >= 10:
        return f"{pct:.0f}%"
    if pct >= 1:
        return f"{pct:.1f}%"
    if pct >= 0.05:
        return f"{pct:.2f}%"
    return "<0.05%"


def compute_tam_sam_som_bars(mp: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Computes proportional bar ratios & labels for TAM / SAM / SOM.
    Falls back cleanly when numbers are absent or use mixed currencies.
    """
    mp = mp or {}
    tam_val, tam_cur = parse_market_amount(mp.get("tam"))
    sam_val, sam_cur = parse_market_amount(mp.get("sam"))
    som_val, som_cur = parse_market_amount(mp.get("som"))

    compatible = (
        tam_val is not None
        and tam_val > 0
        and (sam_cur is None or tam_cur is None or sam_cur == tam_cur)
        and (som_cur is None or tam_cur is None or som_cur == tam_cur)
    )

    if compatible:
        sam_r = max(0.0, min(1.0, (sam_val / tam_val))) if sam_val is not None else 0.0
        som_r = max(0.0, min(1.0, (som_val / tam_val))) if som_val is not None else 0.0
        # Ensure tiny non-zero slices remain visibly distinct in UI/PDF bars
        sam_bar = round(max(3.0, sam_r * 100.0), 2) if (sam_val or 0) > 0 else 0.0
        som_bar = round(max(2.5, som_r * 100.0), 2) if (som_val or 0) > 0 else 0.0
        return {
            "proportional": True,
            "tam_ratio": 1.0,
            "sam_ratio": sam_bar / 100.0,
            "som_ratio": som_bar / 100.0,
            "tam_bar_pct": 100.0,
            "sam_bar_pct": sam_bar,
            "som_bar_pct": som_bar,
            "tam_pct_label": "100% of TAM",
            "sam_pct_label": f"{_format_pct(sam_r)} of TAM" if sam_val is not None else "N/A",
            "som_pct_label": f"{_format_pct(som_r)} of TAM" if som_val is not None else "N/A",
        }

    return {
        "proportional": False,
        "tam_ratio": 0.0,
        "sam_ratio": 0.0,
        "som_ratio": 0.0,
        "tam_bar_pct": 0.0,
        "sam_bar_pct": 0.0,
        "som_bar_pct": 0.0,
        "tam_pct_label": "Not scaled (non-numeric)" if mp.get("tam") else "Not assessed",
        "sam_pct_label": "Not scaled (mixed/text)" if mp.get("sam") else "Not assessed",
        "som_pct_label": "Not scaled (mixed/text)" if mp.get("som") else "Not assessed",
    }


def readability_band(score: Any) -> str:
    """Human-readable band for Flesch Reading Ease scores."""
    try:
        val = float(score or 0.0)
    except (TypeError, ValueError):
        return "Unknown"
    if val >= 85:
        return "Simple / Direct"
    if val >= 70:
        return "Clear / Accessible"
    if val >= 50:
        return "Professional"
    if val >= 30:
        return "Complex / Formal"
    return "Technical / Dense"
