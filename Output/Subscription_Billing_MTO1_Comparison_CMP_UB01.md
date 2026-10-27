# Subscription Billing — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No configuration was changed; no billing schedules, usage, invoices, journals, or transactions were copied or run.

## Summary

Subscription Billing parameters and the `Default` billing schedule group are present in both environments and mostly match. Differences exist in the default invoice transaction type and support/renewal start-date setting. Deferral parameters also differ, and the source’s default deferral journal is not present in the target.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Core parameters | Default group `Default`; trade agreements Yes; sales agreements No; daily proration; posting option “Post invoice automatically”; automatic unbilled revenue posting No | Same values | Match for checked settings |
| Invoice transaction type | Free text invoice | Sales order | Difference; business choice required before changing |
| Support/renewal start date | Transaction date | Entity returns enum value 0 (source uses TransactionDate=1; target is not a valid named option in the metadata) | Difference requiring review |
| Default billing schedule group | Monthly, interval 1, Standard item type, Standard pricing, auto-renew No, escalation Yes, invoice separately No, usage option Reading | Same | Match |
| Deferral parameters | Summarize recognition Yes; reverse P&L on credit Yes; equal per period Yes; balance-sheet method; auto-post Yes; default start Transaction date; default journal `SBDef`; separate discount schedule | Same except equal per period No and default journal blank | Difference |
| Deferral journal | `SBDef` exists in source (Daily journal; voucher series `SB01`) | No `SBDef` journal | Required dependency absent in target |
| Allocation parameters | No row | No row | Match (empty) |
| Support/renewal item-group setup | No rows | No rows | Match (empty) |
| Unbilled revenue accounts and item setup | No rows | No rows | Match (empty) |

## Decisions/dependencies for any future implementation

- Confirm whether the desired invoice flow should use sales orders or free-text invoices; do not silently align the target.
- Review the target support/renewal start-date value and select an explicit valid option if this feature is in scope.
- If deferral setup is to be aligned, decide whether equal amounts per period should be Yes and create/verify the required target journal name and voucher series before setting it as the default. Do not copy journal configuration blindly without confirming target journal/voucher setup.
- No billing schedule headers or line records were copied. No operational billing or posting was run.
