# Project Management and Accounting setup review — MTO1

**Date:** 2026-10-26  
**Source:** CMP / UB01 (read-only)  
**Target:** Standard-Temp / MTO1  
**Scope:** Setup review and safe category-group scaffolding; no project transactions.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `6450` (Ledger posting setup), `6452` (Project groups), `6453` (Project management and accounting parameters), `6454` (Cost template), `6467` (Journal names), `6471` (Category groups), `6472` (Shared categories), `6473` (Project categories), and `9775` (Global project management and accounting parameters). The corresponding setup is created/read back in MTO1 as described below. Project posting and transactions were not run. No project-master/configuration items with unresolved scope or setup dependencies were marked complete; no work-item states or other environment flags were changed.

## Project category groups

CMP/UB01 contains the generic category groups `EXP` (Expense), `Hour` (Hour), `ITEM` (Item), and `REV` (Fee), plus asset-management and service-specific groups. MTO1 already had `Hour` due to production-category setup. Created and verified `EXP`, `ITEM`, and `REV` in MTO1 with the corresponding source descriptions and types. No category ledger accounts or project posting rules were added.

Following the user's approval to use the CMP/UB01 defaults, also created the source-backed `Service` category group (Hour type), and the shared/category records used by the source standard cost template. This includes 13 environment-global shared categories and 13 additional MTO1 project categories; tax-group values were intentionally not copied because no tax mapping was approved for MTO1. MTO1 now has the category structures needed by the standard cost template without creating projects or transactions.

## Cost template, periods, project groups, and defaults

Created MTO1 cost template `STD_COST` with source name `Standard Costind`, line IDs `IID`/`EID`/`HID`, amount-based completion, and automatic completion. Created and verified all 15 source template-line/category mappings for item, expense, and hour categories. The line-create service reported “record already exists” for those rows, but subsequent MTO1 readback confirmed all 15 target rows exist; no duplicate retry was made. Created project periods `Month` and `Week` matching CMP/UB01 descriptions, frequencies, and Monday week start.

Created and verified MTO1 project groups from CMP/UB01: `AM` (Asset management), `CAP` (Capital/Investment), `FP` (Fixed price), and `TM` (Time & Material), preserving their project type, cost posting statuses, on-account treatment, matching/revenue recognition settings, and source cost-template/period references where present. Project journal names and the target voucher sequence are now configured as recorded below.

Applied the approved CMP/UB01 project parameter defaults in MTO1 and reopened the form to verify: default project type **Time and material**; prevent closure with open transactions **Yes**; create item requirement from PO **Yes**; create non-stocked item requirements **Yes**; automatic item consumption **Yes**; allow sales orders for multiple funding sources **Yes**; invoice-proposal transaction status **enabled**; default subproject format `-##`. Other MTO1 settings were left unchanged.

## Project groups, journals, and posting definitions

MTO1 now has four project groups (`AM`, `CAP`, `FP`, `TM`), four project journal names (`Exp`, `Fee`, `Hour`, `Item`), and 34 source-aligned project ledger posting definitions. The groups and posting mappings were copied after approval; posting mappings were verified against the shared chart of accounts. Journals use the MTO1-local `PMA08` sequence. Details and verification are recorded in the dated sections below. No project transactions were created or posted.

## Project parameters comparison

Reviewed Project management and accounting parameters in CMP/UB01 (read-only) and MTO1. The initial comparison found MTO1 defaults differed from UB01. After user approval, the listed MTO1 project defaults were aligned to UB01 and reopened for verification; the verified current values are documented in **Cost template, periods, project groups, and defaults** above. Other parameter differences remain unchanged unless explicitly noted there.

No project master records, projects, contracts, funding sources, budgets, forecasts, invoices, transactions, tests, or UAT were created/performed. CMP/UB01 remained read-only.

## Project ledger posting definitions — 2026-10-26

Following the user's confirmation that MTO1 uses the same chart of accounts, copied the 34 source CMP/UB01 project ledger posting definitions into Standard-Temp/MTO1, preserving account type, project-group/category/category-group scope, and main account; legal-entity values were set to MTO1. Verified the eight referenced main accounts exist in MTO1 and read back all 34 posting rows. No project transactions were posted.

One WIP-cost-value row initially used an incorrect account-type enum through the data entity. It was identified by target readback, deleted only in MTO1, and recreated through the MTO1 ledger-posting form using the displayed **WIP - cost value** account type. A second source-backed cost mapping was used to confirm entity enum behavior; full target readback now shows all 34 source mappings, including correct account-type labels and main accounts. CMP/UB01 was not modified. The only deletion was that single erroneous MTO1 posting-definition row—not an account or group.

## Project journal names — 2026-10-26

Created MTO1 journals `Exp`, `Fee`, `Hour`, and `Item` from CMP/UB01 settings, using the existing MTO1 `PMA08` voucher sequence (scope DataArea/MTO1, format `PMA08-######`) as the target-local counterpart to source sequence `PA-01`. Readback verifies journal descriptions, journal types, detail mode, project-period-end voucher date, entry selection, change-voucher-date behavior, no delete-after-post, and voucher sequence `PMA08`. The first create request for `Fee` used the unsupported enum symbol and read back with invalid type 255. That single MTO1 `Fee` journal was deleted and recreated with the correct `Revenue` enum; final readback reports journal type `Fee` (value 1). No other journal was removed or changed. CMP/UB01 remained read-only.
