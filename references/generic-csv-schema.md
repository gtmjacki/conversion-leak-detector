# Generic CSV Schema

For users on other CRMs (Pipedrive, Close, Zoho, Copper) or with custom data warehouses.

## Approach

The user provides CSV file(s). Walk them through column mapping interactively. Don't assume column names — ask.

## Minimum viable schema

To run any meaningful diagnostic, the CSV(s) must include at least:

### Deals/Opportunities table

| Required field | Acceptable column name variations | Used by |
|---|---|---|
| Deal ID | `id`, `deal_id`, `opportunity_id`, `record_id` | All |
| Stage | `stage`, `dealstage`, `stage_name`, `pipeline_stage` | 1, 2, 3, 8 |
| Amount | `amount`, `value`, `deal_value`, `arr`, `mrr` | 1, 6, 8 |
| Created date | `created_date`, `create_date`, `created_at` | 1, 5 |
| Closed date | `close_date`, `closed_date`, `closed_at` | 1, 4, 5, 6 |
| Owner | `owner`, `owner_name`, `assigned_to`, `rep` | 3, 4, 7 |
| Won/Lost flag | `is_won`, `is_closed_won`, `won` (boolean) | 4, 5, 6 |

### Stage history table (optional but high-value)

If the user can provide a stage history export, Checks 1 and 2 become possible.

| Required field | Variations |
|---|---|
| Deal ID | (matches deals table) |
| From stage | `from_stage`, `old_stage`, `previous_stage` |
| To stage | `to_stage`, `new_stage`, `current_stage` |
| Transition date | `changed_at`, `transitioned_at`, `stage_change_date` |

If unavailable, mark Checks 1 and 2 as ⚪ Insufficient data — *current stage only* doesn't allow trended conversion analysis.

### Optional fields (unlock additional checks)

| Field | Variations | Unlocks |
|---|---|---|
| Lost reason | `lost_reason`, `loss_reason`, `closed_lost_reason` | Check 4 |
| Lead source | `lead_source`, `source`, `origin`, `channel` | Check 5 |
| Last activity date | `last_activity`, `last_contacted`, `last_touch` | Check 3 |
| Account/company ID | `account_id`, `company_id`, `org_id` | Check 6 (with companies CSV) |

### Companies/accounts table (for Check 6)

If the user wants ICP-fit analysis, they need a separate companies CSV with:

| Field | Variations |
|---|---|
| Company ID | (matches deals' account/company ID) |
| Employee count | `employees`, `headcount`, `size`, `num_employees` |
| Industry | `industry`, `sector`, `vertical` |
| Optional: ICP tier | `icp_tier`, `segment`, `tier` |

## Column mapping workflow

1. Have the user paste the CSV header row, or `head -3` of the file
2. For each required field, propose a mapping based on column name; confirm with user
3. For each optional field, ask if available; map or skip
4. Show the user the final mapping and the list of checks that will run vs. be skipped
5. Confirm before processing

## Date format handling

CSVs export dates in many formats. Detect and normalize:
- ISO 8601: `2025-03-15T14:30:00Z` → ✓
- US: `3/15/2025` → parse with explicit format
- European: `15/03/2025` → ask user which format if ambiguous
- Excel serial: `45366` → convert from Excel epoch

If date parsing produces >5% nulls, surface to user — likely wrong format spec.

## Stage normalization

Generic CSVs come with whatever stage names the source CRM uses. To run conversion analysis, you need:

1. The ordered list of stages (open → won)
2. Which stages are terminal (closed-won and closed-lost)

Ask the user to provide the stage order. Don't assume alphabetical or guess.
