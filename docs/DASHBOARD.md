# Campaign Dashboard v1

The new default page in OpenMarketingKit v0.2.0 reports on events, donations, ticket purchases and workshops. Existing calculator, UTM builder and CSV analyzer remain available in the sidebar.

## Open and explore

Start the app using the README instructions, or refresh an already running local app. Select **Campaign Dashboard** in the sidebar if another page is selected.

The demo uses **112 fictional records across four campaigns and 28 days**, with deliberately simulated performance changes. It is not a live connection or evidence of actual campaign performance. No real campaign data is included.

1. Choose a **Primary outcome**: event registrations, donations, ticket purchases, workshop bookings, purchases, leads or reported conversions, depending on your available columns.
2. Choose the appropriate **Value to report**, such as donation value or ticket revenue. Do not use unrelated revenue as return for an individual objective.
3. Filter platforms, campaigns and dates. For meaningful cost per donation or cost per ticket purchase, select campaigns that actually optimize for that outcome.
4. Review the overview cards, then the **Daily trends**, **Outcome breakdown**, **Where performance changed** and **Campaign table** tabs.
5. Download daily results, campaign results and change signals using their download buttons.

## What is included

- Total spend, impressions and clicks, reported reach where valid, selected outcomes and cost per outcome.
- CPM, CTR, CPC, click-to-outcome rate and selected monetary value / spend.
- All available outcome counts and costs kept separately: event registrations, donations, ticket purchases, workshop bookings, purchases, leads and generic conversions.
- Donation value, ticket revenue, workshop revenue and generic reported revenue, when mapped.
- Optional landing-page views and checkout starts.
- Daily metric selector, spend and CTR charts, and daily reported reach by campaign.
- Previous equal-length period comparisons when every calendar date is represented in both periods. A previous value of zero produces no percentage change. Campaign mix may differ between periods.
- Threshold-based signals for lower spend, impressions, clicks, selected outcomes, selected value, CTR and outcome rate, or higher CPM, CPC and cost per outcome.

## Upload your own report

Use **Download dashboard sample** to see the expected structure. Export a daily report, save it as a comma-separated UTF-8 CSV, then upload it. Review **Source preview and column mapping** and press **Apply dashboard mapping**.

Required columns: date, campaign, spend, impressions and clicks. Platform is optional and becomes `Unspecified` if unmapped. All outcome, value, reach and funnel fields are optional; unavailable measures stay N/A. To calculate outcome-specific metrics, map at least one outcome column.

Dates must be daily `YYYY-MM-DD` values. Dates containing timestamps or ranges are rejected to avoid silent timezone or day/month guessing. Mapped numeric values must be non-negative, finite, and non-blank, without currency symbols or thousands separators.

Each row must uniquely represent one **date / platform / campaign**. Do not mix campaign-level totals with ad, placement or demographic breakdowns. Multiple rows at the same grain are rejected instead of double counted. Include an account name or campaign ID in campaign labels if names repeat within a platform.

Use a single currency, reporting timezone, click definition and attribution window. The sidebar currency selection changes labels only. An export from Google Sheets works the same way as other CSVs. No date or campaign filter applies currency conversion or reconciles attribution automatically.

## Reach is not additive

Reach counts unique people within the source report's scope; the same person may appear on multiple days or in multiple campaigns. Adding those rows cannot produce a deduplicated period reach. [Meta's reach explanation](https://te-in.facebook.com/business/news/making-ad-metrics-clearer).

The overview's reported reach is available for a single source record. Otherwise it shows N/A until you optionally enter a platform-reported, deduplicated reach for the exact selected scope under **Add deduplicated reach for this exact reporting view**. This input resets when dates, platforms, campaigns or the uploaded file change. Never add platform reach together to invent cross-platform unique reach.

Daily reach remains available in the source preview and the campaign reach chart. Campaign summaries spanning multiple days and daily summaries spanning multiple campaigns leave reach unavailable. An optional manually supplied period reach affects only the overview card; it is not copied into daily or campaign exports, whose grain differs.

## Reading performance-change signals

Signals describe where a metric changed; they do not prove why. They compare adjacent calendar days with data. They skip missing preceding days and zero/undefined baselines. Aggregate comparisons also skip days whose campaign coverage differs. Individual campaign comparisons can still be shown when comparable.

The latest date in the entire source is excluded from alerts by default because it might be incomplete. You can change this checkbox for complete historical reports. This exclusion affects change signals, not overview cards or charts. A historical filter's end date is not automatically excluded unless it is also the latest source date.

If conversions fall, inspect spend and impressions, then CTR/clicks and outcome rate. Check tracking, reporting delay, attribution and campaign status before changing budgets. Small baselines can produce large percentages; the threshold is a screening tool, not statistical significance. No comparison is made across a missing date, and no missing date is silently filled with zero. Missing campaign rows within an otherwise represented date still require source investigation.

## Outcome definitions

Ticket purchases are purchase events/orders, not necessarily ticket quantities or attendees. Workshop bookings and event registrations are reported actions, not verified attendance. A donation is a donation event, not necessarily a unique donor.

Generic purchases or conversions can overlap more specific actions. They are never automatically summed into a grand conversion count. Generic reported revenue can also overlap donation, ticket or workshop amounts. Cross-platform conversions are reported totals, not deduplicated unique outcomes. Each outcome cost in the breakdown uses the entire selected spend; filter to the relevant campaigns before interpretation.

## Google Sheets connection: next integration

This release runs from uploaded CSVs and fictional data. It does not automatically refresh a Google Sheet, connect to Adveronix or authorize an advertising platform.

For the next integration, provide your actual Sheet and column structure. We can reuse these mappings and calculations behind a read-only private Sheets connection, add refresh controls, distinguish fetch time from source-update time, and restrict dashboard access before connecting client data. Keep the Sheet private. Do not put credentials or campaign exports in the public GitHub repository.
