# Build usefulness first; record genuine evidence

## Current position

OpenMarketingKit is a new source project. This package does not establish adoption, external contributions or eligibility for any programme. Do not submit an application claiming those things without evidence.

## Claude for Open Source: official criteria checked 7 December 2026

[Anthropic's official programme page](https://claude.com/contact-sales/claude-for-oss) lists these routes:

| Route | Published criterion |
| --- | --- |
| Maintainer/library author | Packages with 500+ dependent repositories, 100+ dependent packages, or 200,000+ combined monthly registry downloads. |
| Core contributor | Listed committer or maintainer on a recognized foundation or language project. |
| Active contributor | 100+ authored PRs merged into repositories you do not own in the last 12 months. |
| Community builder | One owned repository with 20+ unique external contributors whose PRs were merged in the last 12 months. |
| Critical infrastructure | A maintained repository with OpenSSF criticality score at least 0.4. |

The page currently offers six months of Claude Ultra and also invites maintainers of ecosystem dependencies who do not fit these routes to explain their work. Recheck the page and linked terms before applying; meeting a listed criterion does not establish acceptance.

## Our assessment

Community building is a plausible long-term route for this project, but the usefulness of the toolkit must drive contribution work. A small Streamlit application does not automatically attract 20 independent contributors. There is no evidence of that activity yet.

The package-adoption route is less natural until useful reusable modules are packaged and demonstrably used by other projects. Core contribution requires recognized upstream responsibility. The active-contributor route depends on sustained accepted work in other people's repositories, independent of this app. Critical-infrastructure status is unlikely for a new application and cannot be inferred from publishing it. None should be claimed now.

## First community work

- Use the MVP in your own workflow with anonymized campaign exports. Record actual pain points and correct calculations before adding features.
- Ask a few real marketers to try a specific task and share what failed. Publish requests for feedback in relevant communities where project sharing is allowed; do not imply endorsement.
- Convert repeated needs into scoped issues with acceptance criteria. Start with the prepared proposals in STARTER_ISSUES.md.
- Welcome external maintainers, documentation contributors and testers. Offer context and review help instead of asking for meaningless PRs.
- Review PRs for correctness and usefulness. Record decisions and release notes. Thank contributors with permission and link their actual work.
- Prioritize reliability, examples, accessibility and export support before direct platform APIs.

## Evidence to record monthly

Use EVIDENCE_TEMPLATE.csv. Record the observation date, date range, metric, source URL, exact method and value. Leave unmeasured values blank. Do not estimate downloads from stars, forks or traffic. GitHub traffic has a limited retention window, so capture dated snapshots consistently and preserve them privately as needed.

For external contributor counts, export merged PRs for the rolling 12-month period. Keep PR URLs, author identities, merge dates and repository ownership. Exclude owner-authored work, identify bots separately, and deduplicate people without merging unrelated identities. State ambiguous cases. Do not count unmerged PRs, comments or issue authors as merged contributors.

For upstream work, retain each authored PR's URL and merge date and show that you do not own its target repository. For adoption, link registry statistics and dependency evidence with dates and limitations. For criticality, retain the actual score output, tool version and computation date; stars alone do not establish it.

Record failures and limitations too. No fake users, paid metric inflation, duplicate accounts, token PRs, artificial PR splitting or reciprocal merge arrangements.

## An honest future application

Write the application's factual answers only when evidence exists. Explain the marketing problem, the implemented tools, public repository and live demo, meaningful examples of community use, your maintenance responsibilities and how assistance would improve upkeep. Link the evidence supporting whichever route is actually met. If a threshold is not met, say so plainly. Never present this plan as proof of eligibility.
