---
name: conversion-leak-detector
description: Diagnose whether a B2B revenue org has a conversion problem (deals leak between stages) versus an acquisition problem (not enough top-of-funnel). Pulls data from HubSpot via MCP, Salesforce via CSV export, or any generic CRM CSV, runs eight standard diagnostic checks (stage-to-stage conversion trends, time-in-stage, stalled pipeline, closed-lost reasons, win rate by source, win rate by ICP fit, SDR-to-AE handoff conversion, pipeline coverage by stage), and produces both an HTML executive report for the CRO and a Markdown summary with raw data tables for the RevOps practitioner. Use this skill whenever someone asks to "diagnose conversion," "find the leak," "audit our funnel," "figure out why deals are stalling," "check if we have a pipeline problem," or any variant of "is our number down because we don't have enough leads or because we can't close them?" Also use proactively when reviewing CRM data and conversion-related symptoms appear (declining win rates, lengthening sales cycles, stalled pipeline).
---

# Conversion Leak Detector

Diagnoses whether a B2B revenue org has a **conversion problem** (deals leak between stages) or an **acquisition problem** (not enough top-of-funnel volume). Most teams reflexively spend on acquisition when the real leak is downstream — this skill runs eight standard checks to find out which it is.

## The framing

- **Acquisition problem**: not enough top-of-funnel volume to hit the number even at healthy conversion rates.
- **Conversion problem**: plenty of volume coming in, but it leaks before it closes.

The gut check: if you doubled leads tomorrow, would you hit your number? If no, the leak is downstream and more leads just means more leakage.

## When to trigger

Apply this skill when the user:
- Asks to diagnose conversion, find the leak, audit the funnel, or check whether the problem is leads or close rate
- Shares HubSpot/Salesforce data and mentions declining win rates, lengthening sales cycles, missed quota, or stalled pipeline
- Asks "do I have a pipeline problem?" or "should we hire more SDRs / spend more on ads?"
- Wants a CRO-readable report on funnel health

## Workflow

### Step 1 — Identify the data source

Ask if not stated:

1. **HubSpot via MCP** — preferred. Use HubSpot MCP tools to pull live data.
2. **Salesforce via CSV export** — user provides one or more CSV exports. Map columns to the schema in `references/salesforce-schema.md`.
3. **Generic CSV** — user provides CSV with arbitrary column names. Walk through the column mapping in `references/generic-csv-schema.md`.

### Step 2 — Pull the eight diagnostic datasets

The eight checks are:

1. **Stage-to-stage conversion rates, trended 4–6 quarters** — find the stage where conversion has dropped while volume entering it is flat or up.
2. **Time-in-stage, trended** — find the specific stage that has bloated YoY.
3. **Stalled pipeline** — open opps with no logged activity in 14+ days, grouped by stage and rep.
4. **Closed-Lost reasons, ranked** — last 2 quarters, also broken out by rep.
5. **Win rate by lead source** — win rate not volume, by source.
6. **Win rate by ICP fit** — closed-won deals tagged with firmographics; compare ICP-match vs ICP-adjacent vs out-of-ICP.
7. **SDR-to-AE handoff conversion** — meetings booked → meetings held → opps created.
8. **Pipeline coverage by stage** — coverage ratio at each stage, not just total pipeline.

For exact queries and required fields per data source, see `references/diagnostic-queries.md`.

### Step 3 — Analyze and classify

For each of the eight checks, compute the metric and classify the finding:

- 🟢 Healthy — no action needed
- 🟡 Watch — directional concern, monitor
- 🔴 Leak — clear problem, action required

Then synthesize a top-line verdict: **acquisition problem**, **conversion problem**, **mixed**, or **insufficient data**. The classification logic and thresholds are in `references/classification-logic.md`.

### Step 4 — Produce two deliverables

**A. Executive HTML report (`conversion-diagnostic-{date}.html`)**

CRO-readable. Loads `assets/report-template.html`. Contents:

- Top-line verdict with one-paragraph executive summary
- "If you doubled your leads tomorrow…" gut-check answer
- The eight findings as a visual scorecard (🟢/🟡/🔴)
- Top 3 leaks ranked by severity, each with: what's happening, why it matters, recommended next step
- Action plan: 30/60/90 day priorities
- Footer credit per `references/attribution.md`

**B. RevOps Markdown summary + data tables (`conversion-diagnostic-{date}.md`)**

Practitioner-readable. Contents:

- Same verdict + summary as the HTML
- Each of the eight checks with the raw data table, the calculation method, and the classification reasoning
- The exact queries/filters used to pull each dataset (so the RevOps person can reproduce or extend)
- A "next diagnostics to run" section if findings warrant deeper investigation

### Step 5 — Present both files

Save to the working directory and surface both files to the user. Tell them which is for the CRO and which is for the RevOps team.

## Critical principles

- **Don't fabricate data.** If a check can't be run because the source lacks the required field (e.g., no Lost Reason captured), mark it ⚪ "Insufficient data" and explain what would need to be tracked. Do not hallucinate values.
- **Show the math.** Every finding in the MD report includes the raw numbers, the formula, and the threshold used. The CRO trusts the HTML; the RevOps person verifies it from the MD.
- **By-rep breakouts matter.** Aggregates hide coachable patterns. Where rep-level data exists, surface it for checks 3, 4, and 7.
- **Win rates use closed-deal denominators.** Don't compute win rate as won/total-pipeline. Use won/(won+lost) over the same period.
- **Trended views need at least 4 quarters of data.** If less, note the limitation in the report rather than reporting a misleading trend.
- **Stage definitions vary by org.** Don't assume HubSpot's default deal stages or Salesforce's default Opportunity stages. Pull the actual stage list from the org's pipeline configuration.

## Open-source positioning

This skill is open source. Built and maintained by **Activate the Magic** (fractional RevOps for B2B tech). Vendor-neutral by design — works on any CRM data. See `references/attribution.md` for the credit line that appears in generated reports.

## Reference files

- `references/diagnostic-queries.md` — exact queries per data source for each of the eight checks
- `references/classification-logic.md` — thresholds and logic for 🟢/🟡/🔴 classification + top-line verdict
- `references/hubspot-schema.md` — HubSpot field/property reference
- `references/salesforce-schema.md` — Salesforce object/field reference
- `references/generic-csv-schema.md` — column mapping walkthrough for arbitrary CSVs
- `references/attribution.md` — ATM credit line for generated reports
- `assets/report-template.html` — HTML template for the executive report
- `scripts/compute_metrics.py` — helper functions for the eight calculations
