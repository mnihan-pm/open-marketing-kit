from pathlib import Path
import pandas as pd
import pytest
from omk.analyzer import export_csv, prepare_data, read_csv, suggest_mapping, summarize


def test_sample_has_real_computed_totals():
    raw = read_csv((Path(__file__).parents[1] / "data/sample_campaigns.csv").read_bytes())
    summary, totals, metrics = summarize(prepare_data(raw, suggest_mapping(raw.columns)))
    assert len(summary) == 5
    assert totals["spend"] == 6150
    assert totals["revenue"] == 17000
    assert metrics["ROAS"] == pytest.approx(17000 / 6150)


def test_weighted_totals_not_average_ratios():
    frame = pd.DataFrame({"campaign": ["A", "A", "B"], "spend": [1, 99, 100], "revenue": [10, 90, 400]})
    summary, totals, metrics = summarize(prepare_data(frame, suggest_mapping(frame.columns)))
    assert summary.loc[summary.campaign == "A", "ROAS"].iloc[0] == 1
    assert metrics["ROAS"] == 2.5
    assert metrics["CPA"] is None


@pytest.mark.parametrize("data", [b"", b"campaign,spend\n", b"campaign,spend,spend\na,1,2", b"campaign, spend,spend\na,1,2", b"campaign,\na,1", b"\xff\xfe"])
def test_invalid_csv(data):
    with pytest.raises(ValueError):
        read_csv(data)


@pytest.mark.parametrize("bad", [None, "bad", -1, float("inf"), "1,000"])
def test_bad_numeric_mapping_rejected(bad):
    frame = pd.DataFrame({"campaign": ["A"], "spend": [bad]})
    with pytest.raises(ValueError):
        prepare_data(frame, suggest_mapping(frame.columns))


def test_mapping_cannot_reuse_column():
    frame = pd.DataFrame({"campaign": ["A"], "spend": [10]})
    with pytest.raises(ValueError):
        prepare_data(frame, {"campaign": "campaign", "spend": "spend", "revenue": "spend"})


def test_required_mapping_and_blank_campaign():
    frame = pd.DataFrame({"campaign": ["  "], "spend": [10]})
    with pytest.raises(ValueError):
        prepare_data(frame, {})
    with pytest.raises(ValueError):
        prepare_data(frame, suggest_mapping(frame.columns))


def test_download_neutralizes_formulas():
    result = export_csv(pd.DataFrame({"campaign": ["=1+1", " @SUM(A1)", "Normal"], "spend": [1, 2, 3]})).decode("utf-8-sig")
    assert "'=1+1" in result and "' @SUM(A1)" in result
    assert "Normal" in result


def test_bom_and_aliases():
    frame = read_csv(b'\xef\xbb\xbfCampaign Name,Amount Spent,Clicks\nA,100,20\n')
    data = prepare_data(frame, suggest_mapping(frame.columns))
    assert summarize(data)[2]["CPC"] == 5


@pytest.mark.parametrize("data", [b"campaign,spend\nA,1,2", b"campaign,spend\nA", b'campaign,spend\n"unterminated,1'])
def test_ragged_or_malformed_records(data):
    with pytest.raises(ValueError):
        read_csv(data)
