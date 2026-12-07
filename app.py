"""OpenMarketingKit v0.2 — run with: streamlit run app.py."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from omk import __version__
from omk.analyzer import ALIASES, export_csv, prepare_data, read_csv, suggest_mapping, summarize
from omk.metrics import DEFINITIONS, INPUTS, calculate_metrics
from omk.utm import PARAMETERS, build_utm_url
from omk.dashboard_ui import render_dashboard

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="OpenMarketingKit", page_icon="📊", layout="wide")
st.markdown("""<style>
.block-container {max-width:1280px;padding-top:2.5rem;padding-bottom:3rem;}
h1 {letter-spacing:-.045em;} h2,h3 {letter-spacing:-.025em;}
[data-testid="stMetric"] {background:white;border:1px solid #e2e8f0;
 border-radius:12px;padding:16px;min-height:120px;}
[data-testid="stMetricValue"] {font-size:1.8rem;}
[data-testid="stSidebar"] {border-right:1px solid #e2e8f0;}
</style>""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### OpenMarketingKit")
    st.caption("A clearer view of your marketing.")
    st.divider()
    page = st.radio("Workspace", ["Campaign Dashboard", "KPI Calculator", "UTM Builder", "CSV Analyzer"])
    st.divider()
    currency = st.selectbox("Reporting currency", ["USD", "INR", "EUR", "GBP", "AED"])
    st.caption("Display label only. No currency conversion. Use one currency per analysis.")
    st.caption(f"v{__version__} · MIT licensed")
    st.caption("No ad-platform connections. Uploaded files are processed in server memory for this session; this app does not deliberately save them to disk.")


def cards(metrics):
    for start in range(0, len(metrics), 4):
        for column, (name, value) in zip(st.columns(4), list(metrics.items())[start:start + 4]):
            if value is None or pd.isna(value):
                label = "N/A"
            elif name == "ROAS":
                label = f"{value:,.2f}×"
            elif name.endswith("(%)"):
                label = f"{value:,.2f}%"
            else:
                label = f"{currency} {value:,.2f}"
            column.metric(name, label, help=DEFINITIONS[name])


def glossary():
    with st.expander("How these metrics work"):
        st.caption("N/A means a required input is unavailable or the denominator is zero.")
        for name, definition in DEFINITIONS.items():
            st.markdown(f"**{name}** — {definition}")


st.caption("OPEN SOURCE / PERFORMANCE MARKETING")
if page == "Campaign Dashboard":
    render_dashboard(ROOT, currency)
elif page == "KPI Calculator":
    st.title("Know what your spend delivers.")
    st.write("Calculate the metrics behind your next campaign decision.")
    with st.container(border=True):
        st.subheader("Campaign inputs")
        st.caption("Enter totals for the same time period, currency and attribution window.")
        columns = st.columns(3)
        values = {}
        defaults = dict(spend=1000.0, revenue=4000.0, impressions=100000, clicks=2500, conversions=100, leads=150)
        for index, key in enumerate(INPUTS):
            label = {"spend": f"Advertising spend ({currency})", "revenue": f"Revenue generated ({currency})"}.get(key, key.title())
            values[key] = columns[index % 3].number_input(label, min_value=0.0 if key in ("spend", "revenue") else 0,
                                                       value=defaults[key], key="kpi_" + key)
    st.subheader("Performance snapshot")
    try:
        cards(calculate_metrics(**values))
    except ValueError as exc:
        st.error(str(exc))
    st.caption("ROI here measures return against ad spend only; it does not represent total business profitability.")
    glossary()

elif page == "UTM Builder":
    st.title("Make every campaign traceable.")
    st.write("Create consistent, encoded tracking links for your ads, email and content.")
    with st.form("utm_form"):
        url = st.text_input("Website URL", placeholder="https://example.com/landing-page", key="utm_url")
        left, right = st.columns(2)
        source = left.text_input("Campaign source *", placeholder="google", key="utm_source")
        medium = right.text_input("Campaign medium *", placeholder="cpc", key="utm_medium")
        campaign = st.text_input("Campaign name *", placeholder="winter_launch", key="utm_campaign")
        term = left.text_input("Campaign term (optional)")
        content = right.text_input("Campaign content (optional)")
        submitted = st.form_submit_button("Generate tracking URL", type="primary")
    if submitted:
        try:
            result = build_utm_url(url, source, medium, campaign, term, content)
            st.success("Your tracking URL is ready.")
            st.code(result, language=None, wrap_lines=True)
            st.caption("Hover over the URL block and use the copy icon in its upper-right corner. On mobile, select and copy the URL text.")
            st.download_button("Download URL as text", result, file_name="tracking-url.txt", mime="text/plain", on_click="ignore")
        except ValueError as exc:
            st.error(str(exc))
    with st.expander("UTM parameter guide", expanded=True):
        for key, description in PARAMETERS.items():
            st.markdown(f"**utm_{key}** — {description}")
        st.caption("Use consistent lowercase naming. Values keep your chosen case. Existing unrelated query parameters and URL fragments are retained; the five managed UTM parameters are replaced. No website request is made. Do not put personal information in tracking links.")

else:
    st.title("Turn your export into insight.")
    st.write("Map your CSV columns, compare campaigns and download a clean summary.")
    sample = (ROOT / "data" / "sample_campaigns.csv").read_bytes()
    upload = st.file_uploader("Upload a campaign CSV", type=["csv"], help="Comma-separated UTF-8 CSV. Up to 10 MB and 100,000 rows.")
    use_demo = st.checkbox("Explore the fictional sample dataset", value=True)
    st.download_button("Download sample CSV", sample, file_name="sample_campaigns.csv", mime="text/csv", on_click="ignore")
    if upload is None and not use_demo:
        st.info("Upload a CSV or enable the sample dataset to begin.")
    else:
        if upload is None:
            st.info("Demo mode · All campaigns and results below are fictional.")
        else:
            st.caption("Analyzing your uploaded file. Sample mode is ignored while a file is uploaded.")
        try:
            frame = read_csv(upload.getvalue() if upload is not None else sample)
            st.subheader("1. Preview your data")
            st.caption(f"{len(frame):,} rows · {len(frame.columns)} columns · First 20 rows below")
            st.dataframe(frame.head(20), hide_index=True, width="stretch")
            st.subheader("2. Map your columns")
            st.caption("Campaign and spend are required. Leave unavailable fields unmapped; their metrics will show N/A. Verify suggestions before analyzing.")
            suggestions = suggest_mapping(frame.columns)
            with st.form("mapping_form"):
                mapping = {}
                columns = st.columns(3)
                options = list(range(len(frame.columns) + 1))
                for index, field in enumerate(ALIASES):
                    selected = columns[index % 3].selectbox(
                        field.title() + (" *" if field in ("campaign", "spend") else ""),
                        options=options, index=0 if suggestions[field] is None else list(frame.columns).index(suggestions[field]) + 1,
                        format_func=lambda x: "— Not mapped —" if x == 0 else str(frame.columns[x - 1]), key="map_" + field)
                    mapping[field] = None if selected == 0 else frame.columns[selected - 1]
                analyze = st.form_submit_button("Analyze campaigns", type="primary")
            if analyze:
                data = prepare_data(frame, mapping)
                duplicate_count = int(data.duplicated().sum())
                if duplicate_count:
                    st.warning(f"{duplicate_count} repeated mapped row(s) detected. They are included; verify that these are separate observations before using totals.")
                names = data["campaign"].unique()
                st.subheader("3. Campaign performance")
                st.caption(f"{len(names)} campaigns · {len(data):,} source rows · {currency}")
                summary, totals, metrics = summarize(data)
                cards(metrics)
                st.caption("Totals are calculated from summed inputs. Campaigns with identical names are combined. No automatic currency conversion or attribution reconciliation is performed.")
                st.dataframe(summary, hide_index=True, width="stretch")
                available = [name for name in ("spend", "revenue", "conversions", "leads") if name in summary.columns]
                chart_left, chart_right = st.columns(2)
                money = [k for k in ("spend", "revenue") if k in available]
                figure = px.bar(summary, x="campaign", y=money, barmode="group",
                                title=f"Spend and revenue · {currency}", color_discrete_sequence=["#2563EB", "#0D9488"])
                chart_left.plotly_chart(figure, use_container_width=True)
                if "revenue" in data:
                    fig = px.bar(summary, x="campaign", y="ROAS", title="Return on ad spend · multiple", color_discrete_sequence=["#0D9488"])
                    chart_right.plotly_chart(fig, use_container_width=True)
                elif "clicks" in data:
                    fig = px.bar(summary, x="campaign", y="CPC", title=f"Cost per click · {currency}")
                    chart_right.plotly_chart(fig, use_container_width=True)
                else:
                    chart_right.info("Map revenue for a ROAS comparison or clicks for a CPC comparison.")
                st.download_button("Download campaign analysis", export_csv(summary), file_name="campaign-analysis.csv", mime="text/csv", on_click="ignore")
                totals_frame = pd.DataFrame([{**{"scope": "All campaigns"}, **totals, **metrics}])
                st.download_button("Download overall totals", export_csv(totals_frame), file_name="overall-totals.csv", mime="text/csv", on_click="ignore")
                glossary()
        except (ValueError, OverflowError) as exc:
            st.error(str(exc))

st.divider()
st.caption("OpenMarketingKit · Practical tools. Transparent calculations. No API keys required.")
