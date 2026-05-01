# HubSpot Schema Reference

Field/property reference for running the eight diagnostic checks against HubSpot via MCP.

## Required MCP tools

- `HubSpot:get_user_details` — verify permissions
- `HubSpot:search_properties` — confirm exact property names per org (custom properties vary)
- `HubSpot:get_properties` — get enum values for picklist properties
- `HubSpot:search_crm_objects` — pull deals, contacts, companies
- `HubSpot:get_crm_objects` — bulk fetch with property history

## Always confirm property names first

Custom properties vary org-to-org. Before running any check, call `search_properties` for each property below to confirm the exact internal name. Common gotchas:

- `closed_lost_reason` may be `lost_reason`, `deal_lost_reason`, `closed_lost_reason__c` (ported from SFDC), etc.
- `lead_source` may be `hs_analytics_source` (HubSpot default), `lead_source` (custom), or both
- ICP fields are almost always custom — ask the user

## Standard properties used by check

### Deal properties

| Check | Property | Notes |
|---|---|---|
| 1, 2 | `dealstage` | Pull with history: `propertiesWithHistory=dealstage` |
| 1, 2 | `pipeline` | Filter to active pipelines only |
| 1, 4, 5, 6 | `closedate` | For period filters |
| 1, 6 | `amount` | For weighted analysis |
| 3 | `notes_last_contacted` | For stalled detection |
| 3, 4, 5, 7 | `hubspot_owner_id` | For rep-level breakouts |
| 4 | `closed_lost_reason` | Custom property name varies |
| 5 | `hs_analytics_source` or custom `lead_source` | |
| 6 | `associatedcompanyid` | To join with company firmographics |

### Company properties (for ICP fit, Check 6)

| Property | Notes |
|---|---|
| `numberofemployees` | |
| `industry` | |
| `annualrevenue` | Often null — depends on enrichment |
| Custom ICP segment field | Almost always custom |

### Contact properties (for Check 7, SDR handoff)

| Property | Notes |
|---|---|
| `hubspot_owner_id` | The SDR owner |
| `lifecyclestage` | Track MQL → SQL transitions |
| `hs_lifecyclestage_*_date` | Stage entry dates |

### Engagement / Meeting properties (for Check 7)

Use the Engagements API. Filter `type = 'MEETING'`. Required fields:
- `engagement.id`
- `engagement.timestamp`
- `engagement.ownerId`
- `metadata.startTime`
- `metadata.endTime`
- `metadata.meetingOutcome` (often `SCHEDULED`, `COMPLETED`, `NO_SHOW`, `RESCHEDULED`, `CANCELED`)

## Pipeline configuration

Pull pipeline definitions with `pipeline` property values. Each org has its own stages — never assume HubSpot's defaults. Confirm:
- Active pipelines (some orgs have many)
- Stage labels and order per pipeline
- Which stages are closed-won, closed-lost, vs. open

## Permission gotchas

- `propertiesWithHistory` requires read access to the property history feature (most paid tiers)
- Engagements API requires CRM access scope
- If permissions are missing, fall back to: latest stage only (no history), and skip Check 7 entirely
