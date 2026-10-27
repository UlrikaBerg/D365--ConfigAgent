# Service Management — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No service orders, service agreements, subscriptions, posting, or testing were copied or run.

## Summary

The queried Service Management setup/reference entities are empty in both companies: subscription groups, service level agreements, service codes, service accounting codes, and service tariff numbers. No source-backed setup was identified to migrate in this pass.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Service subscription groups | No rows | No rows | Match (empty) |
| Service level agreements | No rows | No rows | Match (empty) |
| Service codes | No rows | No rows | Match (empty) |
| Service accounting codes | No rows | No rows | Match (empty) |
| Service tariff numbers | No rows | No rows | Match (empty) |

## Disposition

No target changes were made. Operational service agreements and service orders were not copied or exercised. No service activity, posting, or UAT was run.
