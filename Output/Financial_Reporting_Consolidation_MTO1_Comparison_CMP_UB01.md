# Financial Reporting and Consolidation — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No consolidation, financial statement generation, or posting was run.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `7215` (Financial reporting setup), `7218` (Financial reports), `5433` (Elimination rule), and `5434` (Elimination rules definition report). The relevant queried setup is empty in both UB01 and MTO1, as detailed below. This records the completed baseline check, not business-report implementation. No statements or consolidation were run; no work-item states or other environment flags were changed.

## Summary

The queried legal-entity financial statement definitions and consolidation setup are empty in both companies. No ledger statement lines, balance sheet definition lines, ledger translation rules, or elimination rules/lines were found in either UB01 or MTO1.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---:|---:|---|
| Ledger statement definitions | 0 lines | 0 lines | Match (empty) |
| Balance sheet definitions | 0 lines | 0 lines | Match (empty) |
| Ledger translation rules | 0 | 0 | Match (empty) |
| Ledger elimination rules / lines | 0 / 0 | 0 / 0 | Match (empty) |

## Disposition

No source-backed financial reporting or consolidation setup was identified to copy in the queried entities. MTO1 remains unchanged. No financial statements, consolidation, translation, elimination, posting, or UAT was performed.
