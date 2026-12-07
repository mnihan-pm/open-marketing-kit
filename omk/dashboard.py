"""Daily event-campaign analytics. Missing records never imply zero activity."""
import numpy as np
import pandas as pd

FIELDS = {
    "date": ("date", "day", "reporting starts", "date_start"),
    "platform": ("platform", "channel", "source"),
    "campaign": ("campaign", "campaign name", "campaign_name"),
    "spend": ("spend", "amount spent", "cost", "ad spend"),
    "impressions": ("impressions",), "reach": ("reach",),
    "clicks": ("clicks", "link clicks"),
    "landing_page_views": ("landing_page_views", "landing page views"),
    "checkout_starts": ("checkout_starts", "checkouts initiated", "initiate checkout"),
    "registrations": ("registrations", "event registrations", "complete registration"),
    "donations": ("donations", "donation count"),
    "ticket_purchases": ("ticket_purchases", "ticket purchases", "ticket orders"),
    "workshop_bookings": ("workshop_bookings", "workshop bookings", "workshop registrations"),
    "purchases": ("purchases",), "leads": ("leads",),
    "conversions": ("conversions",), "revenue": ("revenue", "conversion value"),
    "donation_value": ("donation_value", "donation amount", "donation value"),
    "ticket_revenue": ("ticket_revenue", "ticket revenue"),
    "workshop_revenue": ("workshop_revenue", "workshop revenue"),
}
LABELS = {
    "spend": "Spend", "impressions": "Impressions", "reach": "Reported reach",
    "clicks": "Clicks", "landing_page_views": "Landing page views", "checkout_starts": "Checkout starts",
    "registrations": "Event registrations", "donations": "Donations", "ticket_purchases": "Ticket purchases",
    "workshop_bookings": "Workshop bookings", "purchases": "Purchases", "leads": "Leads",
    "conversions": "Reported conversions", "revenue": "Reported revenue", "donation_value": "Donation value",
    "ticket_revenue": "Ticket revenue", "workshop_revenue": "Workshop revenue",
    "cpm": "CPM", "ctr": "CTR (%)", "cpc": "CPC", "cpa": "Cost per outcome",
    "cvr": "Outcome rate (%)", "roas": "Value / spend", "frequency": "Frequency",
}
OUTCOMES = ("registrations", "donations", "ticket_purchases", "workshop_bookings", "purchases", "leads", "conversions")
VALUES = ("revenue", "donation_value", "ticket_revenue", "workshop_revenue")
REQUIRED = ("date", "campaign", "spend", "impressions", "clicks")
NUMERIC = tuple(k for k in FIELDS if k not in ("date", "campaign", "platform"))


def suggest_columns(columns):
    lookup = {str(c).strip().lower(): c for c in columns}
    return {k: next((lookup[a] for a in aliases if a in lookup), None) for k, aliases in FIELDS.items()}


def prepare_dashboard(frame, mapping):
    for key in REQUIRED:
        if mapping.get(key) is None:
            raise ValueError(f"Map the required {key} column.")
    selected = [v for k, v in mapping.items() if k in FIELDS and v is not None]
    if len(selected) != len(set(selected)):
        raise ValueError("Map each source column only once.")
    if any(c not in frame.columns for c in selected):
        raise ValueError("A mapped column no longer exists. Review the mapping.")
    result = pd.DataFrame(index=frame.index)
    dates = frame[mapping["date"]].astype(str).str.strip()
    if not dates.str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():
        raise ValueError("Use daily dates in YYYY-MM-DD format, without times or date ranges.")
    result["date"] = pd.to_datetime(dates, format="%Y-%m-%d", errors="coerce")
    if result.date.isna().any():
        raise ValueError("The date column contains an invalid calendar date.")
    for key in ("campaign", "platform"):
        col = mapping.get(key)
        if col is None:
            result[key] = "Unspecified"
        else:
            values = frame[col]
            if values.isna().any() or values.astype(str).str.strip().eq("").any():
                raise ValueError(f"{key.title()} cannot be blank.")
            result[key] = values.astype(str).str.strip()
    for key in NUMERIC:
        col = mapping.get(key)
        if col is None:
            continue
        values = pd.to_numeric(frame[col], errors="coerce")
        if (values.isna() | ~np.isfinite(values) | (values < 0)).any():
            raise ValueError(f"{col}: use non-negative finite numbers with no blanks or currency symbols. Leave unavailable columns unmapped.")
        result[key] = values.astype(float)
    if result.duplicated(["date", "platform", "campaign"]).any():
        raise ValueError("More than one row per date/platform/campaign. Export daily campaign totals, not overlapping breakdowns. For separate accounts, use distinct campaign labels including the account or campaign ID.")
    return result.sort_values(["date", "platform", "campaign"]).reset_index(drop=True)


def divide(a, b, factor=1):
    if a is None or b is None or pd.isna(a) or pd.isna(b) or b == 0:
        return None
    value = a / b * factor
    if not np.isfinite(value):
        raise ValueError("Values are too large to calculate safely.")
    return value


def rollup(data, outcome, value_field=None):
    """Recompute ratios from raw totals; never sum estimated unique reach."""
    totals = {key: float(data[key].sum()) for key in NUMERIC if key in data and key != "reach"}
    if any(not np.isfinite(v) for v in totals.values()):
        raise ValueError("Totals are too large to calculate safely.")
    totals["reach"] = float(data.reach.iloc[0]) if "reach" in data and len(data) == 1 else None
    spend, clicks, impressions = (totals.get(k) for k in ("spend", "clicks", "impressions"))
    totals.update(cpm=divide(spend, impressions, 1000), ctr=divide(clicks, impressions, 100),
                  cpc=divide(spend, clicks), cpa=divide(spend, totals.get(outcome)),
                  cvr=divide(totals.get(outcome), clicks, 100),
                  roas=divide(totals.get(value_field), spend), frequency=divide(impressions, totals["reach"]))
    return totals


def daily_summary(data, outcome, value_field=None):
    rows = [{"date": day, **rollup(group, outcome, value_field)} for day, group in data.groupby("date")]
    if not rows:
        return pd.DataFrame()
    frame = pd.DataFrame(rows).set_index("date")
    # NaN creates a visible chart gap rather than inventing zero conversions.
    return frame.reindex(pd.date_range(data.date.min(), data.date.max(), freq="D")).rename_axis("date").reset_index()


def campaign_summary(data, outcome, value_field=None):
    return pd.DataFrame([{"platform": platform, "campaign": campaign, **rollup(group, outcome, value_field)}
                         for (platform, campaign), group in data.groupby(["platform", "campaign"])])


def percent_change(current, previous):
    if current is None or previous is None or pd.isna(current) or pd.isna(previous) or previous == 0:
        return None
    return divide(current, previous, 100) - 100


def drop_alerts(data, outcome, value_field=None, threshold=20, exclude_latest=True):
    """Descriptive adjacent-calendar-day signals, never causal diagnoses."""
    columns = ["date", "scope", "metric", "previous", "current", "change_pct", "signal"]
    if len(data) == 0:
        return pd.DataFrame(columns=columns)
    latest = data.date.max()
    scopes = [("All selected campaigns", data)]
    scopes += [(f"{platform} / {campaign}", group) for (platform, campaign), group in data.groupby(["platform", "campaign"])]
    records = []
    for scope, group in scopes:
        by_date = {day: block for day, block in group.groupby("date")}
        for day in sorted(by_date):
            before = day - pd.Timedelta(days=1)
            if before not in by_date or (exclude_latest and day == latest):
                continue
            current_rows, prior_rows = by_date[day], by_date[before]
            # Scope changes can look like delivery drops; do not label them as such.
            if set(zip(current_rows.platform, current_rows.campaign)) != set(zip(prior_rows.platform, prior_rows.campaign)):
                continue
            current = rollup(current_rows, outcome, value_field)
            prior = rollup(prior_rows, outcome, value_field)
            candidates = {"spend": "down", "impressions": "down", "clicks": "down", outcome: "down",
                          "ctr": "down", "cvr": "down", "cpm": "up", "cpc": "up", "cpa": "up"}
            if value_field:
                candidates[value_field] = "down"
            for metric, direction in candidates.items():
                change = percent_change(current.get(metric), prior.get(metric))
                if change is None or (direction == "down" and change > -threshold) or (direction == "up" and change < threshold):
                    continue
                records.append(dict(date=day, scope=scope, metric=LABELS[metric], previous=prior[metric],
                                    current=current[metric], change_pct=change,
                                    signal="Cost increased" if direction == "up" else "Metric decreased"))
    return pd.DataFrame(records, columns=columns).sort_values(["date", "scope"], ascending=[False, True]).reset_index(drop=True)
