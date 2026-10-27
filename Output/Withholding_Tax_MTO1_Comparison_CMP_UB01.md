# Withholding Tax — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No withholding calculations, settlements, payments, or postings were run.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `7034` (Withholding tax authorities), `7035` (Item withholding tax groups), `7036` (Withholding tax groups), `7038` (Withholding tax codes), `7039` (Withholding tax settlement periods), `7059` (Ledger posting groups), and `7067` (Withholding tax revenue types). The corresponding setup was checked and found empty in both UB01 and MTO1. This marks the baseline review complete, not tax configuration implemented. No calculations, settlements, payments, or postings were run; no work-item states or other flags were changed.

## Summary

Withholding tax parameters match in UB01 and MTO1: intersection checks are disabled and invoice-time calculation is disabled. Neither company has withholding tax codes, groups, group/code details, components, or report setup in the queried entities.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Withholding parameters | Check intersection None; calculate withholding on invoice No | Same | Match |
| Withholding tax codes | 0 | 0 | Match (empty) |
| Withholding groups / details | 0 / 0 | 0 / 0 | Match (empty) |
| Withholding components | 0 | 0 | Match (empty) |
| Withholding report setup (queried entity) | 0 | 0 | Match (empty) |

## Disposition

No source-backed withholding tax setup was identified to copy. No changes were made to MTO1. No withholding transactions, reports, settlements, posting, or tests were run.
