# Ledger Allocations — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No allocation journals, calculations, or posting were run.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `5461` (Ledger allocation basis) and `5462` (Ledger allocation rules). Both environments were checked and have no allocation setup in these areas, so the MTO1 deliverables are complete as verified-empty. No allocation execution or posting was performed; no work-item states or other flags were changed.

## Summary

Ledger allocation setup is empty in both companies. No allocation rules, allocation bases, rule sources, rule destinations, or basis sources were found in CMP/UB01 or MTO1.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---:|---:|---|
| Allocation rules | 0 | 0 | Match (empty) |
| Allocation bases | 0 | 0 | Match (empty) |
| Allocation rule sources | 0 | 0 | Match (empty) |
| Allocation rule destinations | 0 | 0 | Match (empty) |
| Allocation basis sources | 0 | 0 | Match (empty) |

## Disposition

No source-backed ledger allocation setup was identified to copy. No changes were made to MTO1, and no allocation processing or posting was run.
