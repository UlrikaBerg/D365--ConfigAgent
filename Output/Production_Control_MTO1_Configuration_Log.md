# Production Control configuration — MTO1

**Date:** 2026-10-26  
**Target:** Standard-Temp / MTO1  
**Reference:** CMP / UB01 (read-only)  
**Scope:** Setup only; no production orders, transactions, or tests.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `8102` (Cost groups), `8104` (Route operations), and `9507` (Production control parameters). These have saved and read-back configuration evidence documented below. Other production deliverables remain unchecked where prerequisites, mappings, or setup evidence are incomplete. No work-item states or other environment flags were changed.

## Production pools

Queried `ProductionPools` in the correct company/environment contexts. CMP/UB01 has no production pools. Standard-Temp/MTO1 already contains pool `MFG` — “Manufacturing”. No new pool was created and no existing setup was changed. This avoids creating a duplicate generic pool.

Follow-up read-only check in CMP/UB01 found 11 operations resources (eight human resources, two machine resources, and one vendor resource) and six operations. The resources returned with blank route-group assignments. No production pool was present. The available entity discovery did not identify a production resource-group or production-parameters entity, so those setups are **not verified as missing**. No source records were changed.

## Production and costing parameter review — MTO1

Inspected Production control parameters in Standard-Temp/MTO1. Current settings include production reservation `Manual`, ledger posting `Item and resource`, standard profit setting, price calculation at estimation enabled, and (after the user-approved alignment) ledger posting of picking-list and report-as-finished journals enabled. MTO1 had no costing version or calculation group before this step; the standard-costing version below is now created, while calculation groups remain empty.

Next production setup depends on approved resource/route master data and costing/posting decisions. No speculative resources, production behavior, costs, production orders, transactions, or tests were added.

### User request to align parameters with UB01 — 2026-10-26

The user directed that Production control parameters match CMP/UB01. The read-only CMP/UB01 form showed reservation **Manual**, ledger posting **Item and resource**, standard profit setting, price calculation at estimation enabled, and both **Post picking list in ledger** and **Post report as finished in ledger** enabled. MTO1 matched the other compared General, Journals, Automatic update, Standard update, and production-status settings; its two ledger-posting flags were No. Changed those two MTO1 flags to Yes through the MTO1 form, saved, reopened, and verified both Yes. No production posting, order, transaction, or flow test was run. Number-sequence configuration remains MTO1-local and was not copied from CMP.

## Manufacturing cost groups — 2026-10-26

Read-only CMP/UB01 data showed four cost groups: `MATERIAL` (Direct materials, variable, default), `LABOR` (Direct manufacturing, variable), `OVERHEAD` (Indirect, fixed), and `SUBCON` (Direct outsourcing, variable). MTO1 initially had none. Created these four groups using the **Standard-Temp connector only** and verified their IDs, names, types, behavior, and default flags in MTO1. No cost prices, BOMs, routes, or transactions were created. CMP/UB01 has no costing versions or BOM calculation groups; those were not invented in MTO1.

## Route operation definitions — 2026-10-26

Read CMP/UB01 route operation IDs/names and confirmed MTO1 had no operations. Created and verified in MTO1: `10` Component Preparation; `20` Quality Inspection; `30` Label Printing - Subcontract; `35` Sealing Process - Subcontract; `40` Final Assembly; `50` Final QC & Packaging. These are operation definitions only: no workers/resources, route assignments, cost categories, ledger postings, or route versions were copied or created. CMP/UB01 remained read-only during this step.

## Machine resources — 2026-10-26

Read CMP/UB01 machine-resource records and confirmed MTO1 had no operations resources. Created and verified MTO1 machine resources `ASSEMBLY-W` (Assembly Work Center) and `QC-WC` (Quality Control Work Center), copying source capacities/default times, efficiency/scheduling percentages, and finite/exclusive/bottleneck flags. Source route group and cost-category IDs were blank and remain blank. No human or vendor resources, worker assignments, ledger dimensions, calendars, or resource-group memberships were copied. These records are not yet assigned to routes or scheduling groups.

## Scheduling setup review — MTO1

Inspected the Resource groups form and found no resource groups. Inspected Scheduling parameters without changing them: parameter usage is By company; primary resource selection is Duration; schedule and optimization timeouts are enabled; equal-resource randomization and error-only logging are enabled. These settings remain as found. Route groups and resource groups require an approved scheduling model, calendars, capacity, and resource membership; no speculative groups or assignments were created.

Inspected the Production groups form in MTO1 and found no groups. Production groups contain ledger-posting accounts, so none were created without approved account mappings. Route group setup is also deferred; this session's CMP/UB01 form-menu discovery did not expose the relevant route/resource-group forms, and the route-group entity was not available through data discovery. No source route-group configuration is claimed as inspected or copied. No MTO1 route/resource groups were created, and no CMP data was written.

## Production cost categories — 2026-10-26

Read CMP/UB01 production category setup and copied the source definitions to Standard-Temp/MTO1. Created shared category IDs `Hour`, `LABOR`, and `OVERHEAD` with their source production/project usage flags and names, plus MTO1 company category rows with **Use in production = Yes**. Created MTO1 project category group `Hour` (type Hour) and the source-backed project category rows `Hour` and `OVERHEAD`, preserving the source category group, transaction type, journal activity, worker requirement, and indirect-cost flag. No `LABOR` project-category row was created because none existed in CMP/UB01. Target readback verified all created records.

No category ledger accounts or resource/category posting rules were assigned. MTO1 production parameters still use ledger posting `Item and resource`; changing posting mode or configuring accounts requires approved posting design. No cost prices, BOMs, routes, production orders, transactions, or tests were created.

## Standard-costing version scaffold — 2026-10-26

Created target-only costing version `MFGSTD` (“Manufacturing standard cost”) with costing type **Standard cost**. Readback in MTO1 confirms **Block activation = Yes**, **Block changes = No**, cost prices allowed, purchase and sales prices disallowed, production cost calculation enabled, purchase-price calculation disabled, cost price model **Version cost price**, and calculation restriction enabled. This is an unactivated, restricted scaffold aligned with the existing `MFGSTD` item model group. No prices, calculation results, BOMs, routes, products, or transactions were added; no activation or costing calculation was run. CMP/UB01 remained read-only and has no costing version copied from it.

### Environment-routing incident

An initial create request for the four cost groups was mistakenly sent through the CMP connector with `dataAreaId=MTO1`, creating those four rows in the CMP environment (not Standard-Temp). The intended records were then also created and verified through the correct Standard-Temp connector. Per user direction, the four unintended CMP-environment rows are to remain untouched for now; no cleanup or other CMP write was made. This incident is recorded transparently; all future writes must use the Standard-Temp connector, and CMP remains read-only.
