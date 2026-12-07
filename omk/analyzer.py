"""Explicit CSV mapping, strict validation, and weighted campaign summaries."""
import csv
import io
import re
import numpy as np
import pandas as pd
from omk.metrics import INPUTS, calculate_metrics

MAX_BYTES = 10 * 1024 * 1024
MAX_ROWS = 100_000
ALIASES = {
    "campaign": ("campaign", "campaign name", "campaign_name"),
    "spend": ("spend", "cost", "amount spent", "amount spent (usd)", "ad spend"),
    "revenue": ("revenue", "conversion value", "purchase conversion value"),
    "impressions": ("impressions",), "clicks": ("clicks", "link clicks"),
    "conversions": ("conversions", "purchases"), "leads": ("leads",),
}

def read_csv(data: bytes) -> pd.DataFrame:
    if not data or len(data) > MAX_BYTES:
        raise ValueError("Upload a non-empty CSV no larger than 10 MB.")
    try:
        text = data.decode("utf-8-sig")
        # Detect duplicate headers before Pandas silently renames them.
        reader = csv.reader(io.StringIO(text), strict=True)
        header = next(reader)
        clean = [x.strip() for x in header]
        if any(not x for x in clean) or len(clean) != len(set(clean)):
            raise ValueError("CSV headers must be non-empty and unique after trimming spaces.")
        for line_number, row in enumerate(reader, start=2):
            if row and len(row) != len(clean):
                raise ValueError(f"CSV record {line_number} has {len(row)} fields; expected {len(clean)}. Check separators and quoting.")
        frame = pd.read_csv(io.StringIO(text), nrows=MAX_ROWS + 1)
    except (UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError, csv.Error, StopIteration) as exc:
        raise ValueError("Cannot read this CSV. Save a comma-separated UTF-8 CSV with a header row.") from exc
    if frame.empty or len(frame) > MAX_ROWS:
        raise ValueError("CSV must contain 1 to 100,000 data rows.")
    frame.columns = clean
    return frame


def suggest_mapping(columns) -> dict:
    lookup = {str(c).strip().lower(): c for c in columns}
    return {field: next((lookup[a] for a in aliases if a in lookup), None)
            for field, aliases in ALIASES.items()}


def prepare_data(frame: pd.DataFrame, mapping: dict) -> pd.DataFrame:
    if not mapping.get("campaign") or not mapping.get("spend"):
        raise ValueError("Map at least campaign and spend.")
    selected = [mapping.get(k) for k in ALIASES if mapping.get(k) is not None]
    if len(selected) != len(set(selected)):
        raise ValueError("Each source column can be mapped only once.")
    if any(c not in frame.columns for c in selected):
        raise ValueError("A mapped column is missing from the CSV.")
    result = pd.DataFrame(index=frame.index)
    campaign = frame[mapping["campaign"]]
    if campaign.isna().any() or campaign.astype(str).str.strip().eq("").any():
        raise ValueError("Campaign names cannot be blank.")
    result["campaign"] = campaign.astype(str).str.strip()
    for field in INPUTS:
        column = mapping.get(field)
        if column is None:
            continue
        numbers = pd.to_numeric(frame[column], errors="coerce")
        bad = numbers.isna() | ~np.isfinite(numbers) | (numbers < 0)
        if bad.any():
            rows = ", ".join(str(i + 2) for i in np.flatnonzero(bad.to_numpy())[:5])
            raise ValueError(f"{column}: use finite non-negative numbers with no blanks, currency symbols or thousands separators. CSV row(s): {rows}.")
        result[field] = numbers.astype(float)
    return result


def summarize(data: pd.DataFrame):
    """Sum raw values first. Never average row-level ratios."""
    fields = [c for c in INPUTS if c in data.columns]
    grouped = data.groupby("campaign", sort=True)[fields].sum()
    metrics = pd.DataFrame([calculate_metrics(**row.to_dict()) for _, row in grouped.iterrows()], index=grouped.index)
    summary = pd.concat([grouped, metrics], axis=1).reset_index()
    totals = data[fields].sum().to_dict()
    return summary, totals, calculate_metrics(**totals)


def export_csv(frame: pd.DataFrame) -> bytes:
    """Neutralize formula-like text for safer spreadsheet opening."""
    output = frame.copy()
    for column in output.select_dtypes(include=["object", "string"]).columns:
        output[column] = output[column].map(
            lambda x: "'" + x if isinstance(x, str) and re.match(r"^[\s]*[=+@\-]", x) else x)
    return output.to_csv(index=False).encode("utf-8-sig")
