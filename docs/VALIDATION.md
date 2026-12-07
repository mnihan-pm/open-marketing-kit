# Validation of OpenMarketingKit v0.2.0 / Campaign Dashboard v1

Checked on 7 December 2026.

- Automated tests: **62 passed**. Includes all original tools, dashboard date and number validation, weighted calculations, reach handling, missing-date gaps, day-over-day signals, campaign coverage changes, outcome filters, saved mappings and scope-specific period reach.
- Python source compilation completed successfully.
- Dependency consistency: `python -m pip check` reported no broken requirements.
- The actual Streamlit server started on a local-only port and was restarted with the updated project.
- Browser inspection confirmed the new dashboard, filters, metric cards, daily charts and performance-change report with its download control.
- The dashboard fixture has 112 fictional daily records covering four campaigns over 28 days. No real campaign data or adoption evidence is included.

Local runtime: Python 3.9.6, Streamlit 1.50.0, Pandas 2.3.3, Plotly 6.3.1 and NumPy 2.0.2. Use Python 3.11 or 3.12 for a new installation. Included GitHub Actions checks for those versions run after upload; their remote results have not been observed here.

Not verified here: GitHub upload/remote CI, Community Cloud deployment, comprehensive mobile/accessibility compliance or actual advertising platform exports beyond fixtures. Automatic Google Sheets / Adveronix data refresh is not configured. Source data and metric definitions need review before connecting a real account.

Reproduce from the project root:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pip check
python -m streamlit run app.py
```
