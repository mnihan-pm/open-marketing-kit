"""Streamlit presentation for the first event-performance dashboard."""
import hashlib

import pandas as pd
import plotly.express as px
import streamlit as st

from omk.analyzer import export_csv, read_csv
from omk.dashboard import (FIELDS, LABELS, OUTCOMES, REQUIRED, VALUES, campaign_summary,
                           daily_summary, drop_alerts, percent_change, prepare_dashboard, rollup, suggest_columns)


def render_dashboard(root, currency):
    st.title("Every campaign. Every outcome.")
    st.write("Daily performance for events, donations, ticket sales and workshops.")
    st.caption("Dashboard v1 · CSV uploads and fictional demo · Google Sheets connection is not configured yet.")
    sample = (root / "data/sample_dashboard.csv").read_bytes()
    upload = st.file_uploader("Upload daily campaign data", type=["csv"], key="dash_upload")
    st.download_button("Download dashboard sample", sample, "sample_dashboard.csv", "text/csv", on_click="ignore")
    content = upload.getvalue() if upload else sample
    demo = upload is None
    if demo:
        st.info("DEMO DATA · Fictional campaigns and results. Choose a primary outcome below to explore each use case.")
    fingerprint = hashlib.sha256(content).hexdigest()[:12]
    try:
        frame = read_csv(content)
        with st.expander("Source preview and column mapping", expanded=not demo):
            st.dataframe(frame.head(10), hide_index=True, width="stretch")
            st.caption("Required: date, campaign, spend, impressions and clicks. One row per day / platform / campaign. Dates: YYYY-MM-DD. Clicks must use the same definition throughout.")
            suggestions = suggest_columns(frame.columns)
            with st.form("dash_mapping_form_" + fingerprint):
                mapping = {}
                cols = st.columns(3)
                for idx, field in enumerate(FIELDS):
                    option = cols[idx % 3].selectbox(
                        LABELS.get(field, field.title()) + (" *" if field in REQUIRED else ""),
                        list(range(len(frame.columns) + 1)),
                        index=0 if suggestions[field] is None else list(frame.columns).index(suggestions[field]) + 1,
                        format_func=lambda x: "— Not mapped —" if x == 0 else str(frame.columns[x - 1]),
                        key=f"dash_map_{fingerprint}_{field}")
                    mapping[field] = None if option == 0 else frame.columns[option - 1]
                applied = st.form_submit_button("Apply dashboard mapping", type="primary")
            if applied:
                # Commit only valid mappings. Results survive filter and chart interactions.
                prepare_dashboard(frame, mapping)
                st.session_state["dash_saved_mapping_" + fingerprint] = mapping
        mapping = st.session_state.get("dash_saved_mapping_" + fingerprint, suggestions)
        data = prepare_dashboard(frame, mapping)
        st.subheader("Choose your reporting view")
        available_outcomes = [field for field in OUTCOMES if field in data]
        if not available_outcomes:
            st.warning("Map at least one outcome column (registrations, donations, ticket purchases, workshop bookings, purchases, leads or reported conversions) to enable outcome reporting.")
        first, second, third = st.columns(3)
        outcome = first.selectbox("Primary outcome", available_outcomes or ["conversions"],
                                  index=available_outcomes.index("conversions") if "conversions" in available_outcomes else 0,
                                  format_func=lambda k: LABELS[k], key="dash_outcome_" + fingerprint)
        value_options = [None] + [field for field in VALUES if field in data]
        recommended = {"donations": "donation_value", "ticket_purchases": "ticket_revenue", "workshop_bookings": "workshop_revenue"}.get(outcome, None if outcome in ("registrations", "leads") else "revenue")
        value_field = second.selectbox("Value to report", value_options,
            index=value_options.index(recommended) if recommended in value_options else 0,
            format_func=lambda k: "No monetary value" if k is None else LABELS[k], key=f"dash_value_{fingerprint}_{outcome}")
        threshold = third.slider("Flag changes of at least (%)", min_value=5, max_value=80, value=20, step=5)
        platforms = st.multiselect("Platforms", sorted(data.platform.unique()), default=sorted(data.platform.unique()), key="dash_platforms_" + fingerprint)
        subset = data[data.platform.isin(platforms)]
        names = sorted(subset.campaign.unique())
        campaigns = st.multiselect("Campaigns", names, default=names, key="dash_campaigns_" + fingerprint + "_" + "|".join(platforms))
        subset = subset[subset.campaign.isin(campaigns)]
        if subset.empty:
            st.info("Select at least one platform and campaign.")
            return
        start_default = max(subset.date.min(), subset.date.max() - pd.Timedelta(days=13))
        dates = st.date_input("Date range", value=(start_default.date(), subset.date.max().date()),
                              min_value=subset.date.min().date(), max_value=subset.date.max().date(), key="dash_dates_" + fingerprint)
        if len(dates) != 2:
            st.info("Choose both a start and an end date.")
            return
        start, end = (pd.Timestamp(d) for d in dates)
        selected = subset[subset.date.between(start, end)]
        if selected.empty:
            st.info("No records for the selected date range.")
            return
        exclude_latest = st.checkbox("Exclude the latest source date from drop alerts (it may be incomplete)", value=True)
        span = (end - start).days + 1
        previous = subset[subset.date.between(start - pd.Timedelta(days=span), start - pd.Timedelta(days=1))]
        current_totals = rollup(selected, outcome, value_field)
        previous_totals = rollup(previous, outcome, value_field) if not previous.empty else {}
        complete_previous = previous.date.nunique() == span
        complete_current = selected.date.nunique() == span
        use_comparison = complete_previous and complete_current
        st.caption(f"{start.date()} to {end.date()} · {currency} · {len(selected):,} daily campaign records · Primary outcome: {LABELS[outcome]}")
        st.caption(f"Latest date in source: {data.date.max().date()} · Source: {'fictional sample' if demo else 'uploaded CSV'} · No automatic source refresh in this version.")
        reach_scope = hashlib.sha256((fingerprint + str(start) + str(end) + str(platforms) + str(campaigns)).encode()).hexdigest()[:12]
        with st.expander("Add deduplicated reach for this exact reporting view (optional)"):
            st.caption("Daily reach cannot be added across days or campaigns. If your platform provides unique reach for this exact date range and campaign selection, enter that reported value here. Do not sum reach across platforms. This value resets when the reporting view changes.")
            manual_reach = st.checkbox("Use a platform-reported period reach", key="dash_manual_reach_" + reach_scope)
            if manual_reach:
                current_totals["reach"] = st.number_input("Unique reach for this exact selection", min_value=0, value=0, step=1, key="dash_reach_" + reach_scope)
        st.subheader("Performance overview")
        st.caption("Card changes compare the preceding equal-length period when every date is represented. Campaign mix may differ. Reach is not summed across dates or campaigns.")
        if not use_comparison:
            st.caption("Previous-period comparison unavailable: one period lacks one or more daily records.")
        keys = ["spend", "impressions", "clicks", "reach", outcome, "cpa", "cpm", "ctr", "cpc", "cvr"]
        if value_field:
            keys += [value_field, "roas"]
        else:
            keys += ["landing_page_views", "checkout_starts"]
        money = {"spend", "cpa", "cpm", "cpc", *VALUES}
        help_text = {"reach": "Taken from a single daily campaign record, or the optional platform-reported period reach you supplied for this reporting view. Never summed across records.",
                     "cpa": "Spend divided by your selected primary outcome.", "cvr": "Primary outcomes / clicks × 100.",
                     "roas": "Selected monetary value / spend. Donation return is fundraising value per ad spend, not profit.",
                     "ctr": "Clicks / impressions × 100. Use a consistent click definition.", "cpm": "Spend / impressions × 1,000."}
        for offset in range(0, len(keys), 4):
            for col, key in zip(st.columns(4), keys[offset:offset + 4]):
                number = current_totals.get(key)
                formatted = "N/A" if number is None else f"{currency} {number:,.2f}" if key in money else f"{number:,.2f}%" if key in ("ctr", "cvr") else f"{number:,.2f}×" if key == "roas" else f"{number:,.0f}"
                change = percent_change(number, previous_totals.get(key)) if use_comparison and key != "reach" else None
                delta = None if change is None else f"{change:+.1f}% vs previous period"
                col.metric(LABELS[key], formatted, delta=delta, delta_color="inverse" if key in ("cpa", "cpc", "cpm") else "off" if key == "spend" else "normal", help=help_text.get(key))
        st.caption("Reach requires a deduplicated report or a single record; you can enter the exact period reach above. Daily reach remains available in the source table. Different outcome types are shown separately and are never added together.")
        trend, outcomes_tab, changes_tab, campaigns_tab = st.tabs(["Daily trends", "Outcome breakdown", "Where performance changed", "Campaign table"])
        daily = daily_summary(selected, outcome, value_field)
        with trend:
            available = [k for k in current_totals if k != "frequency" and (k in LABELS) and daily[k].notna().any()]
            metric = st.selectbox("Daily metric", available, index=available.index(outcome) if outcome in available else 0, format_func=lambda k: LABELS[k])
            figure = px.line(daily, x="date", y=metric, markers=True, title=LABELS[metric] + " by day", color_discrete_sequence=["#2563EB"])
            figure.update_traces(connectgaps=False)
            st.plotly_chart(figure, use_container_width=True)
            col1, col2 = st.columns(2)
            for col, key in ((col1, "spend"), (col2, "ctr")):
                chart = px.line(daily, x="date", y=key, markers=True, title=LABELS[key] + " by day", color_discrete_sequence=["#0D9488"])
                chart.update_traces(connectgaps=False)
                col.plotly_chart(chart, use_container_width=True)
            if "reach" in selected:
                reach_rows = []
                for (platform, campaign), group in selected.groupby(["platform", "campaign"]):
                    reach_daily = daily_summary(group, outcome, value_field)[["date", "reach"]]
                    reach_daily["Campaign"] = platform + " / " + campaign
                    reach_rows.append(reach_daily)
                reach_figure = px.line(pd.concat(reach_rows), x="date", y="reach", color="Campaign", markers=True, title="Daily reported reach by campaign · not deduplicated across days")
                reach_figure.update_traces(connectgaps=False)
                st.plotly_chart(reach_figure, use_container_width=True)
            st.caption("Gaps mean missing records, not zero delivery. Daily totals can reflect changing campaign coverage; inspect the campaign table before interpreting movement.")
            st.download_button("Download daily performance", export_csv(daily), "daily-performance.csv", "text/csv", on_click="ignore")
        with outcomes_tab:
            outcome_fields = [k for k in OUTCOMES if k in selected]
            value_fields = [k for k in VALUES if k in selected]
            rows = []
            for field in outcome_fields:
                count = current_totals[field]
                rows.append({"Outcome": LABELS[field], "Count": count, f"Cost per outcome ({currency})": current_totals["spend"] / count if count else None})
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
            st.caption("Each cost uses all selected spend. Filter to the relevant campaigns for a meaningful cost per registration, donation, ticket purchase or workshop booking. Ticket purchases count orders, not necessarily tickets or attendees.")
            if value_fields:
                st.dataframe(pd.DataFrame([{"Value": LABELS[k], "Amount": current_totals[k], "Currency": currency} for k in value_fields]), hide_index=True, width="stretch")
            st.caption("Do not sum generic purchases/conversions with specific outcomes; they may describe the same action. Reported revenue may overlap donation, ticket and workshop value. No cross-platform attribution deduplication is performed.")
        with changes_tab:
            # Include the prior day just outside the filter so the first selected date can be evaluated.
            alert_source = subset[subset.date.between(start - pd.Timedelta(days=1), end)]
            # Exclusion refers to the latest source date, not an arbitrary historical filter end.
            alerts = drop_alerts(alert_source, outcome, value_field, threshold, exclude_latest=False)
            alerts = alerts[alerts.date.between(start, end)]
            if exclude_latest:
                alerts = alerts[alerts.date != data.date.max()]
            st.subheader("Daily change signals")
            st.caption(f"Changes of at least {threshold}% against the immediately preceding calendar day. Missing dates, changing aggregate campaign coverage and zero baselines are skipped. The latest source date is excluded when the checkbox is enabled.")
            if alerts.empty:
                st.success("No qualifying changes in comparable daily records for this selection.")
            else:
                st.dataframe(alerts, hide_index=True, width="stretch")
                st.download_button("Download daily change signals", export_csv(alerts), "daily-change-signals.csv", "text/csv", on_click="ignore")
            st.info("These are observed changes, not explanations of cause. If outcomes fall, check spend and impressions first, then CTR, clicks and outcome rate. Check tracking and reporting delays before changing campaigns. Small baselines can produce large percentage changes.")
        with campaigns_tab:
            table = campaign_summary(selected, outcome, value_field)
            st.dataframe(table, hide_index=True, width="stretch")
            st.download_button("Download dashboard campaign report", export_csv(table), "dashboard-campaigns.csv", "text/csv", on_click="ignore")
            with st.expander("Metric definitions and reporting assumptions"):
                st.write("CPM = spend / impressions × 1,000. CTR = clicks / impressions × 100. CPC = spend / clicks. Cost per outcome = spend / selected outcome count. Outcome rate = selected outcomes / clicks × 100. Value / spend = selected monetary value / spend. N/A means unavailable or a zero denominator.")
                st.write("All uploaded rows must use one currency, reporting timezone and consistent attribution window. Exclude total rows and overlapping breakdowns. Registrations and bookings reflect reported actions, not verified attendance. This dashboard cannot reconcile multiple platforms claiming the same conversion.")
    except (ValueError, OverflowError) as exc:
        st.error(str(exc))
