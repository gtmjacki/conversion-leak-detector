# Salesforce Schema Reference

Required CSV exports and field mappings for Salesforce-based diagnostics.

## Required exports

The user should provide these as CSV exports from Salesforce reports or Workbench/Data Loader queries.

### 1. Opportunity export (required for all checks)

**SOQL:**
```sql
SELECT Id, Name, AccountId, OwnerId, StageName, Amount, CloseDate,
       CreatedDate, IsClosed, IsWon, LeadSource, Type,
       LastActivityDate, ForecastCategory
FROM Opportunity
WHERE CreatedDate = LAST_N_DAYS:540
```

If the org has custom Lost Reason: add `Reason__c` or whichever custom field name is used.

### 2. OpportunityFieldHistory export (required for Checks 1, 2)

**SOQL:**
```sql
SELECT OpportunityId, Field, OldValue, NewValue, CreatedDate, CreatedById
FROM OpportunityFieldHistory
WHERE Field = 'StageName' AND CreatedDate = LAST_N_DAYS:540
```

This is what enables stage-transition timing and conversion-rate trending. Without it, Checks 1 and 2 cannot run cleanly.

### 3. Account export (for Check 6 — ICP fit)

**SOQL:**
```sql
SELECT Id, Name, Industry, NumberOfEmployees, AnnualRevenue, Type,
       BillingCountry
FROM Account
WHERE Id IN (SELECT AccountId FROM Opportunity WHERE CreatedDate = LAST_N_DAYS:540)
```

Add custom ICP segment field if present (`ICP_Segment__c`, `Tier__c`, etc.).

### 4. Event/Task export (for Check 7 — SDR handoff)

**SOQL:**
```sql
SELECT Id, WhoId, WhatId, OwnerId, Type, Subject, ActivityDate,
       StartDateTime, EndDateTime, Status
FROM Event
WHERE Type = 'Meeting' AND ActivityDate = LAST_N_DAYS:365
```

Many orgs don't track meeting outcomes consistently. If Status field isn't reliably populated, Check 7 will be limited.

### 5. Quota / Period targets

Salesforce stores quotas in `Quota` object (Forecasting feature) or in custom objects. If neither is accessible, ask the user for target ARR by quarter.

## Field name variations

Salesforce orgs vary heavily based on configuration. Common variations:

- Lost reason: standard `Loss_Reason__c`, `Reason__c`, `Closed_Lost_Reason__c`, `Lost_Reason_Detail__c`
- Lead source: standard `LeadSource`, custom `Source__c`, `Original_Source__c`
- Stage: `StageName` is standard but stages themselves are configured per-pipeline (RecordType)
- Pipeline: usually mapped via `RecordTypeId` — pull `RecordType.Name` to identify

## Multi-pipeline orgs

If `RecordTypeId` segments opportunities by pipeline (Enterprise vs SMB, New Business vs Renewal, etc.):
- Filter to one pipeline at a time, or run analysis per-pipeline
- Don't pool stages across pipelines — they aren't comparable

## Permission considerations

- `OpportunityFieldHistory` requires "Field History Tracking" enabled on StageName
- If not enabled, the data simply doesn't exist for past periods — the user has to enable it going forward
- This is a common reason Check 1 and Check 2 return ⚪ Insufficient data; the diagnostic itself becomes the recommendation ("turn on field history tracking")
