import pytest
from omk.metrics import calculate_metrics


def test_known_campaign():
    actual = calculate_metrics(spend=1000, revenue=4000, impressions=100000, clicks=2500, conversions=100, leads=150)
    assert actual == pytest.approx({"ROAS": 4, "ROI (%)": 300, "CPC": .4, "CPM": 10,
        "CTR (%)": 2.5, "CPA": 10, "Conversion rate (%)": 4, "Cost per lead": 1000 / 150})


def test_no_spend_or_activity_is_undefined():
    assert all(v is None for v in calculate_metrics(**dict.fromkeys(
        ["spend", "revenue", "impressions", "clicks", "conversions", "leads"], 0)).values())


def test_missing_is_distinct_from_zero():
    assert calculate_metrics(spend=10)["ROAS"] is None
    assert calculate_metrics(spend=10, revenue=0)["ROAS"] == 0
    assert calculate_metrics(spend=10, revenue=0)["ROI (%)"] == -100


@pytest.mark.parametrize("bad", [-1, float("nan"), float("inf"), "oops"])
def test_reject_invalid_inputs(bad):
    with pytest.raises(ValueError):
        calculate_metrics(spend=bad)


def test_extreme_ratio_rejected():
    with pytest.raises(ValueError):
        calculate_metrics(spend=1e-300, revenue=1e300)


def test_unknown_input_rejected():
    with pytest.raises(ValueError):
        calculate_metrics(cost=100)
