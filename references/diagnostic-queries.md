# Diagnostic Queries

Exact queries and field requirements for each of the eight checks, per data source.

---

## Check 1 — Stage-to-stage conversion rates, trended

**Goal:** Find a stage where the conversion rate has dropped over time while volume entering the stage is flat or up.

**Required fields:** Deal/Opportunity ID, Stage history (with timestamps), Created date, Amount (optional but useful)

### HubSpot (MCP)

Use `HubSpot:search_crm_objects` on `DEAL` with property `dealstage`, then pull `propertiesWithHistory=dealstage` per deal to get stage transitions and timestamps. Group by quarter of stage-entry date.

For each pipeline stage transition (Stage N → Stage N+1):
- Numerator: deals that reached Stage N+1 within the quarter
- Denominator: deals that entered Stage N within the quarter

Trend across the last 4–6 quarters.

### Salesforce (CSV)

Required exports:
1. `Opportunity` with `Id, StageName, Amount, CreatedDate, CloseDate, IsClosed, IsWon`
2. `OpportunityFieldHistory` filtered to `Field = 'StageName'` with `OpportunityId, OldValue, NewValue, CreatedDate`

Reconstruct stage entry timestamps from `OpportunityFieldHistory`. Compute the same numerator/denominator by quarter.

### Generic CSV

Required columns: `deal_id`, `stage`, `stage_entered_date`, `created_date`. If only current stage is known (no history), this check cannot be run — mark as ⚪ Insufficient data.

---

## Check 2 — Time-in-stage, trended

**Goal:** Find the specific stage whose median days-in-stage has grown YoY.

**Required fields:** Same as Check 1 — stage history with timestamps.

For each stage and quarter:
- Median and average days between stage entry and stage exit
- For deals still in stage: days between stage entry and report run date (segregate from closed deals)

Trend median values across quarters. Flag any stage whose median has grown >40% YoY.

---

## Check 3 — Stalled pipeline

**Goal:** Identify open opps with no recent activity, grouped by stage and rep.

**Required fields:** Deal/Opportunity ID, Owner, Stage, IsClosed flag, Last activity date

### HubSpot

`HubSpot:search_crm_objects` on `DEAL` filter:
- `pipeline` = active pipelines
- `dealstage` not in closed-won/closed-lost stages
- `notes_last_contacted` < (today - 14 days) OR is null

Pull `hubspot_owner_id`, `dealstage`, `amount`, `notes_last_contacted`.

### Salesforce

`Opportunity` export filter:
- `IsClosed = FALSE`
- `LastActivityDate < TODAY - 14`

Pull `OwnerId`, `StageName`, `Amount`, `LastActivityDate`.

### Generic CSV

Required: `deal_id`, `owner`, `stage`, `is_closed` (bool), `last_activity_date`. Filter same as above.

**Reporting:** % of open pipeline (count and $) with no activity in 14+ days, broken out by stage and by rep. Flag any rep >40% stalled.

---

## Check 4 — Closed-Lost reasons, ranked

**Goal:** Distribution of why deals are lost, looking for patterns that point to specific upstream problems.

**Required fields:** Deal/Opportunity ID, Closed-Lost reason field, Closed date, Owner.

### HubSpot

`HubSpot:search_crm_objects` on `DEAL` filter:
- `dealstage` = closed-lost stages
- `closedate` within last 2 quarters

Pull `closed_lost_reason` (or whichever custom property the org uses). Confirm the property name with the user — it varies.

### Salesforce

Standard `Opportunity` field: `Reason__c` or custom Lost Reason picklist. Filter `StageName = 'Closed Lost' AND CloseDate >= LAST_N_DAYS:180`.

### Pattern interpretation

- High **"no decision / status quo"** (>30%) → weak discovery, no urgency creation
- High **"lost to competitor"** (>25%) → positioning/differentiation problem
- High **"price / budget"** (>25%) → wrong persona or qualifying too late
- High **"timing"** (>20%) → may be real, may be reps' favorite excuse — check by rep

Always break down by rep. One rep with 60% "no decision" is a coachable pattern hiding in the aggregate.

---

## Check 5 — Win rate by lead source

**Goal:** Detect whether a drop in blended win rate is mix shift vs. genuine source-level decline.

**Required fields:** Deal/Opportunity ID, Lead source, Stage (closed-won or closed-lost), Closed date.

Compute win rate per source as: `closed_won / (closed_won + closed_lost)` over the same period. Compare current period to prior 2 periods.

If source-level rates are stable but blended rate dropped → mix shift. Look at *source volume* mix change, not lead generation overall.

### HubSpot

Filter closed deals last 4 quarters, group by `hs_analytics_source` or `lead_source` (custom).

### Salesforce

`Opportunity.LeadSource` standard field, or custom `Source__c`.

---

## Check 6 — Win rate by ICP fit

**Goal:** Determine whether wins concentrate in a segment that's underrepresented in pipeline.

**Required fields:** Deal/Opportunity ID, Account ID, firmographics (employee count, industry, optionally tech stack), Stage, Closed date.

This requires deals to be linked to accounts/companies with firmographics populated. If firmographics are missing, mark ⚪ Insufficient data and recommend an enrichment pass (Clay, ZoomInfo, etc.) before re-running.

Define ICP-match, ICP-adjacent, out-of-ICP based on the org's stated ICP. If no ICP is documented, ask the user.

Compute:
- Win rate per segment (won / (won + lost))
- % of *current open pipeline* in each segment
- Wins in last 12 months by segment

Flag mismatch: if 80% of wins are in segment A but 60% of pipeline is in segment B, the leak is targeting/scoring, not lead volume.

---

## Check 7 — SDR-to-AE handoff conversion

**Goal:** Measure leakage between meetings booked, meetings held, and opportunities created.

**Required fields:** Meeting records with status, linked to Contact and Owner. Opportunity creation date and source.

This is the hardest data to pull cleanly. Most orgs track meetings inconsistently. Required signals:

- Meeting booked count (per SDR, per period)
- Meeting held count (per SDR, per period) — requires no-show tracking
- Opportunity created from meeting (per AE, per period) — requires the linkage

### HubSpot

Use `Engagements` API for meetings, filter by type and status. Match to deals via associations.

### Salesforce

`Event` object filtered by `Type = 'Meeting'` and a `Status` field. Match to `Opportunity` via `WhoId` or custom linkage.

### Generic CSV

Often requires the user to provide a separate meetings export. If unavailable, mark ⚪ Insufficient data and recommend the user instrument this.

**Calculation:**
- Held rate: `held / booked`
- Opp creation rate: `opps_created / held`

Flag any held-to-opp rate that has dropped >15 points YoY.

---

## Check 8 — Pipeline coverage by stage

**Goal:** Identify mid-funnel velocity problems hidden by healthy total coverage.

**Required fields:** Deal/Opportunity ID, Stage, Amount, expected close date, target/quota for the period.

For each stage, compute:
- Total open pipeline $ in stage
- Coverage ratio = stage pipeline / remaining quota

Flag any stage with coverage <2x while later stages also show <2x — that's a velocity bottleneck. Healthy pattern: high coverage early stages, declining naturally toward close.

If quota/target isn't known, ask the user. Don't fabricate.

---

## Notes on running these against partial data

Not every org tracks every field. The honest reporting move is:

- Run every check the data supports
- Mark unrunnable checks as ⚪ Insufficient data with a one-line note on what's missing
- Surface a "data hygiene gaps" section in the report with the specific fields/processes that would unlock more diagnostic power

Don't refuse to produce a report just because 1–2 checks can't run. A 6-of-8 report is still highly valuable.
