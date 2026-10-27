# Leave and Absence — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No workers, leave balances, requests, or transactions were copied or changed.

## Summary

CMP/UB01 has a Leave and Absence parameter row; MTO1 has none. The sampled source settings enable employee leave requests and pending-leave visibility in team and company calendars, while sick leave and leave-of-absence process features sampled are disabled. The queried leave types, plans, reason codes, absence codes, and absence groups are empty in both companies.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Leave and Absence parameters | Balance as of today; unit Hours; requests enabled; team/company pending leave shown; return-to-work notice, sick-leave workflow, buy/sell leave, half-day definition, calendar disable options all No | No parameter row | Source-only parameter baseline |
| Leave types | 0 | 0 | Match (empty) |
| Leave plans | 0 | 0 | Match (empty) |
| Leave-type reason codes | 0 | 0 | Match (empty) |
| Absence codes / groups | 0 / 0 | 0 / 0 | Match (empty) |

## Disposition

No target changes were made. Source configuration has no leave types or plans to support actual leave processing, and employee/worker data remains deferred. No leave balances or employee requests were queried or migrated; no process testing or UAT was run.
