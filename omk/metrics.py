"""Metrics use a single currency and consistent attribution period."""
import math
from typing import Optional

INPUTS = ("spend", "revenue", "impressions", "clicks", "conversions", "leads")
DEFINITIONS = {
    "ROAS": "Revenue / advertising spend. A multiple, not a percentage.",
    "ROI (%)": "(Revenue − advertising spend) / advertising spend × 100. Ad-spend-only ROI; excludes product, agency and operating costs.",
    "CPC": "Advertising spend / clicks.",
    "CPM": "Advertising spend / impressions × 1,000.",
    "CTR (%)": "Clicks / impressions × 100.",
    "CPA": "Advertising spend / conversions.",
    "Conversion rate (%)": "Conversions / clicks × 100. Multiple conversions per click can produce values above 100%.",
    "Cost per lead": "Advertising spend / leads.",
}

def calculate_metrics(**values: Optional[float]) -> dict:
    """Missing inputs or zero denominators return None, never misleading zeroes."""
    unknown = set(values) - set(INPUTS)
    if unknown:
        raise ValueError("Unknown inputs: " + ", ".join(sorted(unknown)))
    data = {}
    for name in INPUTS:
        value = values.get(name)
        if value is None:
            data[name] = None
            continue
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{name} must be a number.") from exc
        if not math.isfinite(number) or number < 0:
            raise ValueError(f"{name} must be finite and non-negative.")
        data[name] = number

    def ratio(a, b, factor=1):
        if a is None or b is None or b == 0:
            return None
        result = a / b * factor
        if not math.isfinite(result):
            raise ValueError("Values are too large to calculate safely.")
        return result

    s, r, i, c, v, l = (data[k] for k in INPUTS)
    return {
        "ROAS": ratio(r, s),
        "ROI (%)": ratio(None if r is None or s is None else r - s, s, 100),
        "CPC": ratio(s, c), "CPM": ratio(s, i, 1000),
        "CTR (%)": ratio(c, i, 100), "CPA": ratio(s, v),
        "Conversion rate (%)": ratio(v, c, 100), "Cost per lead": ratio(s, l),
    }
