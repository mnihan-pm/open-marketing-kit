"""Run the actual Streamlit script, including all three user journeys."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parents[1] / "app.py")


def test_calculator_and_zero_inputs():
    app = AppTest.from_file(APP).run(timeout=30)
    assert not app.exception
    app.sidebar.radio[0].set_value("KPI Calculator").run()
    assert len(app.metric) == 8
    assert app.metric[0].value == "4.00×"
    for widget in app.number_input:
        widget.set_value(0)
    app.run()
    assert not app.exception
    assert all(m.value == "N/A" for m in app.metric)


def test_utm_success_and_validation():
    app = AppTest.from_file(APP).run(timeout=30)
    app.sidebar.radio[0].set_value("UTM Builder").run()
    app.text_input(key="utm_url").set_value("https://example.com/?ref=a#offer")
    app.text_input(key="utm_source").set_value("google")
    app.text_input(key="utm_medium").set_value("cpc")
    app.text_input(key="utm_campaign").set_value("winter launch")
    app.button[0].click().run()
    assert not app.exception
    assert "utm_campaign=winter+launch" in app.code[0].value
    app.text_input(key="utm_url").set_value("broken")
    app.button[0].click().run()
    assert not app.exception and len(app.error) == 1


def test_sample_analysis_and_invalid_mapping():
    app = AppTest.from_file(APP).run(timeout=30)
    app.sidebar.radio[0].set_value("CSV Analyzer").run()
    assert not app.exception
    app.button[0].click().run(timeout=30)
    assert not app.exception
    assert len(app.metric) == 8
    assert app.metric[0].value == "2.76×"
    assert len(app.dataframe) == 2
    app.selectbox(key="map_spend").set_value(0)
    app.button[0].click().run()
    assert not app.exception and len(app.error) == 1


def test_spend_only_analysis_keeps_missing_metrics_unavailable():
    app = AppTest.from_file(APP).run(timeout=30)
    app.sidebar.radio[0].set_value("CSV Analyzer").run()
    for field in ("revenue", "impressions", "clicks", "conversions", "leads"):
        app.selectbox(key="map_" + field).set_value(0)
    app.button[0].click().run(timeout=30)
    assert not app.exception
    assert all(metric.value == "N/A" for metric in app.metric)
    assert len(app.dataframe) == 2
