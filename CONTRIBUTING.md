# Contributing to OpenMarketingKit

Thank you for helping make everyday marketing work clearer. Documentation, reproducible bug reports, accessibility feedback, tests and code improvements are welcome. Marketing experience is valuable even if you are new to programming.

## First contribution

1. Read the README and try the fictional CSV example.
2. Check existing issues before opening a new one. Describe the user problem and a small proposed solution. Ask for a `good first issue` if you would like guidance.
3. Wait for scope agreement on larger changes. Small spelling fixes can go straight to a PR.
4. **Fork** the repository to create your own GitHub copy. Clone that fork using GitHub Desktop or Git. Create a new branch such as `fix-csv-error-message` for your change.
5. Follow the README's local setup. Install `requirements-dev.txt` and run `python -m pytest -q` before and after your change.
6. Keep calculations in `omk`, separate from the Streamlit interface. Add tests for meaningful behavior changes. Keep functions short and validation messages helpful.
7. Commit and push your branch. In GitHub click **Compare & pull request** and target the original repository's default branch. Fill in the PR template and reference the issue, such as `Closes #12`.
8. Respond to review comments and push updates to the same branch. Maintainers review usefulness, correctness, documentation and test results before merging.

## Standards

- Use Python 3.11 or 3.12 for development and four-space indentation.
- State units, denominators and attribution assumptions. Do not silently invent missing data or average campaign ratios.
- Use fictional, anonymized sample data. Never submit API keys, access tokens, client exports or personal data.
- Describe AI assistance when relevant and verify all generated code yourself. You remain responsible for correctness, licensing and originality.
- Keep PRs focused. Avoid large formatting-only diffs mixed with behavior changes.
- Be respectful. Explain tradeoffs and welcome beginners; harassment and discriminatory behavior are unacceptable. Raise conduct concerns privately with a maintainer using their published GitHub profile contact where available.
- Contributions are licensed under the project's MIT license. Do not copy incompatible code.

## Reporting a bug

Include what you tried, expected and observed; Python version, operating system and package versions; and a minimal fictional CSV if relevant. Include the error text after removing private information. For security issues, use GitHub's private vulnerability reporting when enabled; avoid public disclosure of exploit details until maintainers can investigate.

## Honest community activity

We accept useful work because it improves the project. Do not create fake accounts, duplicate contributions, trivial PR splits or reciprocal merges to inflate metrics. No contributor counts, adoption statistics or programme eligibility claims may be invented.
