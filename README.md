# OpenMarketingKit

Practical, open-source tools for performance marketers, freelancers, agencies and developers.

**v0.2.0** adds [Campaign Dashboard v1](docs/DASHBOARD.md) for events, donations, tickets and workshops, with daily trends and performance-change signals. The toolkit also brings together a marketing KPI calculator, UTM builder and campaign CSV analyzer. Built with Python, Streamlit, Pandas and Plotly. No API keys required.

## What you can do

- **Campaign Dashboard:** track daily impressions, spend, clicks, reach where valid, event registrations, donations, ticket purchases and workshop bookings. Filter campaigns, compare periods, review cost and conversion rates, and inspect daily performance changes. Start with the fictional demo or upload a daily CSV. See [the dashboard guide](docs/DASHBOARD.md).

- **KPI calculator:** enter spend, revenue, impressions, clicks, conversions and leads. Calculate ROAS, ad-spend-only ROI, CPC, CPM, CTR, CPA, click conversion rate and cost per lead, with definitions.
- **UTM builder:** validate a website URL and generate encoded tracking links. Preserve unrelated query parameters and fragments; replace the five managed UTM fields. Copy from the URL code block or download as text.
- **CSV analyzer:** preview uploaded data, review suggested column mappings, combine rows by campaign, compare campaigns in interactive charts and download campaign summaries and overall totals.

## Run locally

Install [Python](https://www.python.org/downloads/) 3.11 or 3.12. Open a terminal inside the extracted `open-marketing-kit` folder.

macOS / Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed in your terminal, normally `http://localhost:8501`. Stop the app with Ctrl+C. All commands run from the project folder. Dependencies are pinned; upgrade them deliberately and run the tests after changes.

## Try the tools

1. The Campaign Dashboard opens with fictional daily event campaigns. Choose an outcome and try its four reporting tabs. Select KPI Calculator to use the original calculator.
2. Select **UTM Builder** in the sidebar, fill in your website and the three required campaign fields, then generate the URL.
3. Select **CSV Analyzer**, leave the fictional demo enabled and press **Analyze campaigns**. Then try your own CSV. Uploaded files take priority over the demo.

## CSV format and calculation rules

See [the sample](data/sample_campaigns.csv). Its campaigns and results are entirely fictional.

- UTF-8, comma-separated CSV with a unique, non-empty header row. Maximum 10 MB and 100,000 data rows.
- Map **campaign** and **spend** at minimum. Revenue, impressions, clicks, conversions and leads are optional.
- Supported mapped numbers must be finite, non-negative and present in every row. Use `1000.50`, without currency symbols or thousands separators. Missing inputs are not automatically filled with zero.
- Mapping suggests common names such as `Campaign Name`, `Amount Spent` and `Conversion Value`. Review each suggestion. One source column cannot fill multiple roles.
- Campaign names cannot be blank. Names are trimmed; identical names are combined, so distinguish platforms or accounts in your campaign names if needed.
- Unmapped measures and ratios with a zero denominator display **N/A**. Blank metric cells in exported files mean unavailable, not zero.
- Totals sum raw inputs before calculating ratios. Ratios are never averaged across rows. Repeated mapped rows trigger a warning and remain included; verify your export to avoid double counting.
- Use a single currency, compatible attribution settings and the same reporting period. The currency menu changes labels only. v0.1 does not detect mixed currencies or reconcile attribution.
- ROI = `(revenue - ad spend) / ad spend × 100`; this excludes product and operating costs. ROAS is a multiple. Conversion rate uses clicks as its denominator.
- Downloads neutralize formula-like text by prefixing an apostrophe. This can change the exported campaign label for spreadsheet safety.

## Privacy and boundaries

v0.1 reads uploaded exports only; it does not connect to Meta, Google, LinkedIn or any other advertising API. Files are processed in the running server's session memory, not deliberately written to disk or cached by this app. On a hosted deployment, uploads go to that host. There are no analytics integrations, authentication or database in this version. Streamlit usage telemetry is disabled in the project configuration. Use anonymized campaign data and follow your organization's data policies. Do not commit client exports, secrets or personal information.

## Test and contribute

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Tests cover calculations, invalid inputs, CSV parsing and mapping, aggregation, exports, URLs and all three Streamlit pages. GitHub Actions is configured to run them on Python 3.11 and 3.12 after you upload the `.github` folder; its status is not assumed here.

Read [CONTRIBUTING.md](CONTRIBUTING.md) for a first contribution. Use the included issue and pull request templates. Suggested real improvement tasks are in [docs/STARTER_ISSUES.md](docs/STARTER_ISSUES.md).

## Publish and deploy

Follow [START_HERE.md](START_HERE.md): upload the extracted files to your existing GitHub repository, commit them, verify public visibility, and deploy `app.py` on Streamlit Community Cloud. No live application URL exists until you deploy. Add that URL here afterward.

## Project files

```text
app.py                  Streamlit interface
omk/metrics.py          Shared metric calculations and definitions
omk/utm.py              URL validation and tracking-link generation
omk/analyzer.py         CSV loading, mapping, aggregation and export
omk/dashboard.py        Daily event dashboard calculations and change signals
omk/dashboard_ui.py     Dashboard interface and filters
requirements.txt        Pinned runtime dependencies
requirements-dev.txt    Test dependencies
pytest.ini              Test discovery settings
data/                   Fictional sample CSV
tests/                  Unit and app interaction tests
.streamlit/config.toml  Theme and upload settings
.github/                CI, issue templates and PR template
START_HERE.md           Upload and deployment walkthrough
CONTRIBUTING.md         Contributor workflow
CHANGELOG.md            Release history
LICENSE                 MIT license
docs/                   Growth, evidence and starter issues
```

## Roadmap

Possible next improvements: a private Google Sheets connection, more export aliases, documented CSV locale handling and better accessibility testing. Prioritize verified user problems. Direct platform integrations are outside v0.1.

This is a new project. No usage, contributor, adoption or programme-eligibility claims are made. [Community and evidence plan](docs/OPEN_SOURCE_PLAN.md).

## License

[MIT](LICENSE). Contributions are welcome.
