from pathlib import Path
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from omk.analyzer import read_csv
from omk.dashboard import (daily_summary, drop_alerts, prepare_dashboard, rollup, suggest_columns)

ROOT = Path(__file__).parents[1]


def fixture_data():
    return pd.DataFrame({"date": ["2026-11-01", "2026-11-02", "2026-11-03"],
        "platform": ["Meta"] * 3, "campaign": ["Tickets"] * 3, "spend": [100., 100., 100.],
        "impressions": [10000., 10000., 10000.], "reach": [8000., 8000., 8000.],
        "clicks": [100., 50., 100.], "ticket_purchases": [10., 2., 10.], "ticket_revenue": [200., 40., 200.]})


def prepared():
    raw = fixture_data()
    return prepare_dashboard(raw, suggest_columns(raw.columns))


def test_daily_ratios_and_weighted_period_totals():
    data = prepared()
    totals = rollup(data, "ticket_purchases", "ticket_revenue")
    assert totals["ticket_purchases"] == 22
    assert totals["cpa"] == pytest.approx(300 / 22)
    assert totals["ctr"] == pytest.approx(250 / 30000 * 100)
    assert totals["roas"] == pytest.approx(440 / 300)
    assert totals["reach"] is None  # unique people cannot be summed across days
    day = daily_summary(data, "ticket_purchases", "ticket_revenue").iloc[0]
    assert day["reach"] == 8000 and day["frequency"] == 1.25


def test_reach_not_summed_across_campaigns():
    data = prepared().iloc[:1].copy()
    extra = data.assign(campaign="Other")
    total = rollup(pd.concat([data, extra]), "ticket_purchases")
    assert total["impressions"] == 20000
    assert total["reach"] is None


def test_missing_dates_remain_unknown_and_not_drop_alerts():
    data = prepared().iloc[[0, 2]]
    daily = daily_summary(data, "ticket_purchases")
    assert pd.isna(daily.loc[1, "clicks"])
    assert drop_alerts(data, "ticket_purchases", exclude_latest=False).empty


def test_specific_campaign_and_metric_drops():
    alerts = drop_alerts(prepared(), "ticket_purchases", "ticket_revenue", threshold=40, exclude_latest=False)
    clicks = alerts[(alerts.scope == "Meta / Tickets") & (alerts.metric == "Clicks")]
    assert len(clicks) == 1
    assert clicks.iloc[0].date == pd.Timestamp("2026-11-02")
    assert clicks.iloc[0].change_pct == -50
    costs = alerts[alerts.metric == "Cost per outcome"]
    assert (costs.change_pct == 400).all()


def test_latest_exclusion_and_zero_baseline():
    data = prepared().iloc[:2]
    assert drop_alerts(data, "ticket_purchases", exclude_latest=True).empty
    data = data.copy()
    data.loc[0, "ticket_purchases"] = 0
    alerts = drop_alerts(data, "ticket_purchases", exclude_latest=False)
    assert "Ticket purchases" not in set(alerts.metric)
    assert "Cost per outcome" not in set(alerts.metric)


def test_aggregate_coverage_change_is_not_diagnosed_as_drop():
    data = prepared().iloc[:2]
    extra = data.iloc[:1].assign(campaign="Other")
    alerts = drop_alerts(pd.concat([data, extra]), "ticket_purchases", exclude_latest=False)
    assert not (alerts.scope == "All selected campaigns").any()
    assert (alerts.scope == "Meta / Tickets").any()


@pytest.mark.parametrize("bad", ["01/11/2026", "2026-02-30", "2026-11-01 00:00:00", ""])
def test_unambiguous_daily_dates_required(bad):
    raw = fixture_data()
    raw.loc[0, "date"] = bad
    with pytest.raises(ValueError):
        prepare_dashboard(raw, suggest_columns(raw.columns))


def test_duplicate_campaign_breakdowns_rejected():
    raw = fixture_data()
    raw = pd.concat([raw, raw.iloc[:1]], ignore_index=True)
    with pytest.raises(ValueError, match="More than one row"):
        prepare_dashboard(raw, suggest_columns(raw.columns))


def test_mapping_validation_and_missing_outcome():
    raw = fixture_data()
    mapping = suggest_columns(raw.columns)
    mapping["ticket_purchases"] = None
    data = prepare_dashboard(raw, mapping)
    assert rollup(data, "ticket_purchases")["cpa"] is None
    mapping["spend"] = None
    with pytest.raises(ValueError, match="spend"):
        prepare_dashboard(raw, mapping)


def test_mapping_reuse_and_invalid_numbers():
    raw = fixture_data()
    mapping = suggest_columns(raw.columns)
    mapping["donations"] = mapping["ticket_purchases"]
    with pytest.raises(ValueError, match="only once"):
        prepare_dashboard(raw, mapping)
    raw.loc[0, "spend"] = float("inf")
    with pytest.raises(ValueError, match="finite"):
        prepare_dashboard(raw, suggest_columns(raw.columns))


def test_demo_supports_all_four_workflows_without_summing_outcomes():
    raw = read_csv((ROOT / "data/sample_dashboard.csv").read_bytes())
    data = prepare_dashboard(raw, suggest_columns(raw.columns))
    assert len(data) == 112 and data.date.nunique() == 28
    totals = rollup(data, "donations", "donation_value")
    assert totals["donations"] > 0 and totals["registrations"] > 0
    assert totals["ticket_purchases"] > 0 and totals["workshop_bookings"] > 0
    assert totals["cpa"] == pytest.approx(totals["spend"] / totals["donations"])


def test_dashboard_default_and_outcome_filters():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
    assert not app.exception
    assert len(app.metric) == 12
    outcome_widget = next(w for w in app.selectbox if w.label == "Primary outcome")
    assert outcome_widget.value == "conversions"
    outcome_widget.set_value("donations").run(timeout=30)
    assert not app.exception
    assert any(w.label == "Donation value" for w in app.metric)
    assert any(w.label == "Donations" for w in app.metric)
    platform = next(w for w in app.multiselect if w.label == "Platforms")
    platform.set_value([]).run()
    assert not app.exception
    assert any("Select at least" in info.value for info in app.info)


def test_mapping_persists_when_filters_change_and_invalid_mapping_is_handled():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
    apply_button = next(button for button in app.button if button.label == "Apply dashboard mapping")
    apply_button.click().run(timeout=30)
    assert not app.exception
    next(w for w in app.slider if "Flag changes" in w.label).set_value(30).run(timeout=30)
    assert not app.exception and len(app.metric) == 12
    spend = next(w for w in app.selectbox if w.label == "Spend *")
    spend.set_value(0)
    next(button for button in app.button if button.label == "Apply dashboard mapping").click().run()
    assert not app.exception
    assert any("required spend" in error.value for error in app.error)


def test_manual_period_reach_is_scoped_to_filters():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
    checkbox = next(w for w in app.checkbox if w.label == "Use a platform-reported period reach")
    checkbox.set_value(True).run(timeout=30)
    next(w for w in app.number_input if w.label == "Unique reach for this exact selection").set_value(12345).run(timeout=30)
    assert not app.exception
    assert next(w for w in app.metric if w.label == "Reported reach").value == "12,345"
    next(w for w in app.multiselect if w.label == "Platforms").set_value(["Meta"]).run(timeout=30)
    assert not app.exception
    assert next(w for w in app.metric if w.label == "Reported reach").value == "N/A"
