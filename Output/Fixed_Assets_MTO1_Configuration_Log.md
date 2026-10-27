# Fixed Assets configuration — MTO1

**Date:** 2026-10-25  
**Target:** Standard-Temp / MTO1  
**Source comparison:** CMP / UB01  
**Scope:** Configuration only; no transactions or tests.

## Completed

The live Fixed assets parameters form was verified in MTO1. Both approved fields were blank before configuration. Set and saved:

| Parameter | Previous | Configured |
|---|---|---|
| Default posting profile | Blank | `FA-STD` |
| Default book | Blank | `IFRS` |

The form was refreshed and both values persisted. The user confirmed that the TAX book is out of scope for now.

## Not changed

No asset groups, books, depreciation profiles, group/book setup, posting profile lines or accounts, asset numbering, locations, or number sequences were modified. The MTO1-specific asset groups and posting profile setup remain intact. No acquisitions, depreciation runs, disposals, journals, transactions, flow tests, or UAT were performed.

## Next FA configuration decisions

The user directed that Fixed Assets be left unchanged for now. No asset groups, books, depreciation profiles, group/book setup, posting profile lines/accounts, or asset number sequences were changed. Future IFRS setup is deferred until UB01's groups are mapped to MTO1's groups—especially the nonmatching `VEH` and `LEASE` codes—and depreciation/profile defaults are confirmed for those target classes. TAX remains out of scope as previously confirmed.
