# Expense Management — Standard-Temp / MTO1 configuration log

**Reference:** CMP/UB01, read-only  
**Target:** Standard-Temp / MTO1  
**Scope:** Configuration only; no expense reports, advances, posting, or testing.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `6735` (Statistics groups), `6742` (Expense categories), and `6745` (Payment methods). These correspond to source-backed setup created and verified in MTO1, as detailed below. Tax configurations and expense subcategory codes remain unchecked because MTO1 tax-item-group mappings are unresolved; employee/delegate-related and optional setup items were not marked complete. No work-item states or other environment flags were changed.

## Completed and verified

- Created Expense Management parameters in MTO1 using the populated source values: employee-paid personal expenses, no immediate posting, no travel-requisition mandate, evaluate policies on line save, mileage rate 18.5, daily journal name `Daily`, tax recovery off, accounting-date edits off, financial dimensions on, and intercompany expense off.
- Copied three payment methods: Company, CreditCard, Employee. Source offset account 2491 is present in MTO1; all three use Ledger posting, automatic payment off, and source-matched cost owner.
- Created seven expense statistics groups from source.
- Created 11 shared expense categories and updated the already-created `SUBCON-EXP` shared category. The 12 company expense categories from CMP/UB01 are now present in MTO1, with source descriptions/types/default payment methods, valid MTO1 main-account IDs, and statistics groups where applicable.
- Verified expense category and shared-category setup in the target.

## Deferred / not copied

- Source item sales tax groups `H-G` and `H-S` and related tax codes do not exist in MTO1. Category tax-item-group fields were therefore left blank rather than importing broken references. Reconcile or establish target-local tax groups before enabling tax-sensitive expense processing.
- The 45 company expense subcategory assignments and their associated global shared subcategory definitions were not copied in this pass; they depend on the shared-category framework and tax/account mappings. These remain a follow-up rather than being partially imported.
- CMP/UB01 has no expense rates, merchants, expense purposes, or report purposes in the queried entities; no rows were available to copy.
- No expense reports, posting, tests, or UAT were run.
