# Rebate Management — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No configuration was changed; no rebate agreements/deals, claim processing, invoices, journals, or transactions were copied or run.

## Summary

Rebate Management is inactive in both companies. All queried company parameters match. CMP/UB01 has two global status lookup values (`Active`, `Ended`) that are absent from Standard-Temp. Neither company has rebate agreement types, vendor/customer rebate groups, claim fee setup, agreement deals, or agreement headers in the queried entities.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Rebate parameters | Activated No; claim process No; auto-post free-text invoices No; automatic journals No; process by financial dimension No; previously-processed handling Warning; default status blank; include order journal No | Same | Match; feature remains inactive |
| Rebate statuses (global) | `Active`, `Ended` | No rows | Two source lookup values missing in target |
| Agreement types | No rows | No rows | Match (empty) |
| Vendor/customer rebate groups | No rows | No rows | Match (empty) |
| Claim fee setup | No rows | No rows | Match (empty) |
| Agreement deals / agreement headers | 0 / 0 | 0 / 0 | No agreements to migrate |

## Disposition

No implementation is needed for the current inactive baseline. The two global status values could be considered for future setup if Rebate Management is activated, but copying them alone would not enable the feature. MTO1 remains unchanged. No user action is required for this comparison pass.
