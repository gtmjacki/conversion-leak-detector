# Conversion Leak Detector

> An open-source Claude skill that diagnoses whether a B2B revenue org has a **conversion problem** (deals leak between stages) or an **acquisition problem** (not enough top-of-funnel volume).

Most teams hear "the number's down" and reflexively spend on top-of-funnel — more SDRs, more ads, more leads. But if the funnel leaks, more water doesn't fix the bucket. This skill runs eight standard diagnostic checks against your CRM data to find out which problem you actually have, and produces both an executive HTML report and a RevOps-grade Markdown summary with the raw data.

---

## What it diagnoses

The eight checks:

1. **Stage-to-stage conversion rates, trended 4–6 quarters** — find where conversion has dropped at flat-or-up volume
2. **Time-in-stage, trended** — find the specific stage that's bloated YoY
3. **Stalled pipeline** — open opps with no activity in 14+ days, by stage and rep
4. **Closed-Lost reasons, ranked** — patterns point to upstream problems (weak discovery, positioning, persona/qualification, timing)
5. **Win rate by lead source** — separates mix shift from genuine source decline
6. **Win rate by ICP fit** — wins concentrated in a segment that's underrepresented in pipeline
7. **SDR-to-AE handoff conversion** — meetings booked → held → opps created
8. **Pipeline coverage by stage** — mid-funnel velocity bottlenecks hidden by healthy total coverage

Each check is classified 🟢 Healthy / 🟡 Watch / 🔴 Leak / ⚪ Insufficient data. The skill then synthesizes a top-line verdict — **acquisition problem**, **conversion problem**, **targeting/mix problem**, **mixed**, or **insufficient data** — and recommends a 30/60/90 day action plan.

---

## Data sources supported

- **HubSpot** via the official HubSpot MCP server (live data, no exports needed)
- **Salesforce** via CSV exports (Opportunity, OpportunityFieldHistory, Account, Event)
- **Generic CSV** for Pipedrive, Close, Zoho, Copper, or any custom warehouse — interactive column mapping

See [`references/`](./references/) for the exact schemas and queries per source.

---

## Installation

### Option 1: Install in Claude.ai (web/desktop/mobile)

1. Download the latest [`conversion-leak-detector.skill`](./releases) file
2. In Claude → Settings → Skills → Upload
3. The skill will trigger automatically when you mention conversion diagnosis, funnel audits, or "is it leads or close rate"

### Option 2: Install in Claude Code

```bash
git clone https://github.com/[your-username]/conversion-leak-detector.git
# Place under your skills directory or reference per Claude Code's skill loading
```

### Option 3: Use directly from this repo

Open the [`SKILL.md`](./SKILL.md) and the relevant [`references/`](./references/) file in any Claude session and prompt with: *"Use this skill to diagnose conversion. Here's our data: [paste CSV / connect HubSpot MCP]."*

---

## Quick start

### With HubSpot MCP

```
Run the conversion leak detector on our HubSpot data for Q1–Q4 last year.
Our ICP is B2B SaaS companies with 100–1000 employees.
```

### With Salesforce CSVs

Export the four CSVs listed in [`references/salesforce-schema.md`](./references/salesforce-schema.md), then:

```
Run the conversion leak detector. Here are our Salesforce exports:
- opportunities.csv
- opportunity_field_history.csv
- accounts.csv
- events.csv

Our quota for the period was $4.2M. Our ICP is mid-market B2B fintech.
```

### With a generic CSV

```
Run the conversion leak detector on this CSV: [upload].
I'll walk you through the column mapping.
```

---

## What you get

### Executive HTML report (for the CRO)

A single self-contained `.html` file with:
- Top-line verdict + executive summary
- The "if you doubled your leads tomorrow" gut-check answer
- Eight-finding scorecard with status indicators
- Top 3 leaks ranked by severity, each with what's happening / why it matters / next step
- 30/60/90 action plan

### Markdown report (for the RevOps practitioner)

A `.md` file with:
- Same verdict + summary
- Each check's raw data table
- The exact queries/filters used (so you can reproduce or extend)
- Classification reasoning per check
- "Next diagnostics to run" if findings warrant deeper investigation

---

## Why this exists

This skill was built by [Activate the Magic](https://activatethemagic.com), a fractional RevOps consultancy for B2B tech companies in the $5–50M ARR range. We ran this diagnosis enough times for clients that codifying it as an open-source skill made more sense than keeping it as internal IP.

Vendor-neutral by design. Works on any CRM data.

---

## Contributing

Issues and PRs welcome. Especially valuable:
- Additional CRM source mappings (Pipedrive, Close, etc.)
- Improved classification thresholds based on benchmark data
- Industry-specific or motion-specific (PLG, enterprise, etc.) variants

---

## License

MIT. Use it, fork it, adapt it for your stack.

---

## Maintained by

[Activate the Magic](https://activatethemagic.com) — Fractional RevOps for B2B tech.

If you want this run *for* your org rather than running it yourself, that's what we do for a living. But the skill is yours either way.
