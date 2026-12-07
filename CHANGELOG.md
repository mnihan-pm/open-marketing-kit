# Changelog

## 0.2.0 — Campaign Dashboard v1

### Added
- Default dashboard for events, donations, ticket sales and workshop bookings.
- Date/platform/campaign filters and selectable outcome/value definitions.
- Overview metrics, weighted rates, daily charts and previous-period comparisons.
- Daily change signals by campaign, with configurable thresholds and incomplete-day exclusion.
- Non-additive reach handling, campaign reach charts and scoped optional period reach.
- Separate outcome and value breakdowns, CSV exports and fictional daily sample data.
- Dashboard validation, calculations and Streamlit interaction tests.

### Scope
- CSV/demo dashboard only; automatic Google Sheets and Adveronix integration is not configured.
- Missing days stay unknown. Overlapping daily campaign records are rejected.
- Signals describe observed changes and do not claim causal diagnoses.
- Existing three tools remain available.

## 0.1.0 — Initial source package

### Added
- Validated marketing KPI calculator with definitions and undefined-metric handling.
- UTM URL builder with encoding, query/fragment preservation and copyable output.
- Uploaded-CSV analyzer with column mapping, campaign aggregation, comparison charts and CSV downloads.
- Fictional campaign dataset, unit tests and Streamlit app tests.
- MIT license, contribution and deployment guides, issue/PR templates and CI configuration.

### Scope
- CSV uploads only; no direct ad-platform API integrations.
- Single currency and compatible attribution settings required.
- ROI uses advertising spend only; unavailable metrics show N/A.
- No authentication, persistent database or automated usage tracking.

This package is prepared for an initial release. GitHub publication, cloud deployment and real adoption have not been verified here.
