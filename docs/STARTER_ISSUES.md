# Prepared starter issues

These are proposals to create manually, not claims that issues or contributions already exist. Check for duplicates and confirm scope first. Add `good first issue` only when a maintainer can support a beginner.

## 1. Document one additional CSV export format

Suggested labels: documentation, good first issue

Problem: Marketers may not know which exported platform fields correspond to the analyzer's measures.

Scope: Add a short mapping example for one real platform format, based on official documentation or a carefully anonymized export. Do not add API integration.

Acceptance: State export type, date and attribution assumptions; show campaign/spend and optional field mappings; include a fictional fixture if needed; link the source and test the example. Do not publish customer data.

## 2. Add a tested column-name alias

Suggested labels: enhancement, good first issue

Problem: A documented export may require manual mapping despite an unambiguous column name.

Scope: Add one justified alias to ALIASES in omk/analyzer.py.

Acceptance: Cite a reproducible export header, add a fictional regression test, avoid ambiguous fields such as generic Results, and ensure existing mappings still pass tests.

## 3. Review keyboard and mobile usability

Suggested labels: accessibility, help wanted

Problem: We need evidence of how the app behaves with keyboard navigation and narrow viewports.

Scope: Test all three pages at phone and desktop widths and with keyboard-only navigation.

Acceptance: Record environment, steps and actual issues; include anonymized screenshots where useful; propose small fixes and retest them. Do not assert compliance based on a quick check.

## 4. Design explicit locale-aware numeric import

Suggested labels: enhancement, help wanted

Problem: Decimal and thousands separators differ between exports; silently guessing risks incorrect spend totals.

Scope: Propose an explicit user-selected numeric format before implementing parsing changes.

Acceptance: Explain ambiguous examples, preserve strict defaults, add fixtures and tests for supported formats and invalid inputs, and document behavior. Agree on design before coding.
