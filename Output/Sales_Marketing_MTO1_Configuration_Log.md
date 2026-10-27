# Sales and Marketing configuration review — MTO1

**Date:** 2026-10-26  
**Source:** CMP / UB01 (read-only)  
**Target:** Standard-Temp / MTO1  
**Scope:** Setup review and safe reference-code setup only; no sales orders or tests.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `10588` (Modes of delivery), `10594` (Sales origin), and `10595` (Order pools). These are evidenced by the verified setup described below; the two empty sales order pool/origin tables are considered complete as checked-and-empty. `10587` (Sales and marketing parameters) remains unchecked because the reviewed form covers prospects/leads/opportunities and does not establish completion of all sales-order parameter setup. No other Sales items, flags, work-item states, or projects were changed.

## Existing AR / customer group setup

Customer groups already exist in both companies. CMP/UB01 groups are `Dom`, `EU`, `Export`, and `IC`; MTO1 has `DOM`, `EU`, `EXP`, and `IC`. Tax group codes differ by company and were not changed. Payment terms remain blank on the group records, consistent with the AR comparison log. No customer master data was created.

## Sales reference setup

- Sales order pools, hold codes, and origin codes were empty in both CMP/UB01 and MTO1; no source values were available to copy.
- Added and verified MTO1 delivery modes `AIR`, `EXPRESS`, `OCEAN`, and `TRUCK` from CMP/UB01. Transport codes and charge groups remain blank as in source. Excluded `XXXNA`, which is marked for landed cost and is outside the current scope.
- CMP/UB01 has 11 delivery terms; MTO1 now has all 11 source terms. MTO1 freight-charge terms reflect Incoterm freight responsibility rather than copying the source's blanket Prepaid values: CIF/CIP/CPT/CRF/DAP/DAT/DDP are Prepaid; EXW/FAS/FCA/FOB are Collect. Transportation-charge transfer remains No for all because the user said charges will be added later. Target readback confirmed all 11 records and flags; CMP/UB01 was not changed.
- The MTO1 Sales and marketing parameters form inspected is for prospects, leads, and opportunities, not core sales-order parameters; no changes made. Customer parameters and credit-control differences are recorded in the AR comparison log.

## Price-customer group scaffold

CMP/UB01 has five price-customer groups and four referenced pricing priorities; MTO1 initially had neither. Created MTO1 priorities `5` VIP Priority, `10` Wholesale Priority, `20` Retail Priority, and `30` Standard Priority, then created and verified price groups `BP_ITEM` (priority 0), `VIP`, `WHOLESALE`, `RETAIL`, and `STANDARD` with their source priorities and descriptions. An initial create attempt for four groups failed validation because MTO1 did not yet have the required priority lookup records; after creating those prerequisites, all four groups succeeded. The already-created `BP_ITEM` group was also verified.

These are lookup structures only. MTO1 has no sales price agreements, and no item/customer assignments, price amounts, line/multiline discount groups, or sales charge codes were created. CMP/UB01 remained read-only.

## Sales-order parameter review — 2026-10-26

Compared the Accounts receivable parameters form in CMP/UB01 (read-only) with Standard-Temp/MTO1. Defaults match for order type (**Sales order**), reservation (**Manual**), document/invoice/packing-slip time zone (**User**), sales-order pool and origin (blank), direct-delivery chain deferral (No), prompt for customer information (No), prompt quantity on posting (Yes), and sales-order posting/list limits (0 = no limit). MTO1 has **Mark order as voided = Yes** while UB01 has No. The user confirmed this behavior is useful and should remain Yes; no change was needed. Other visible sales setup defaults were generally aligned; no parameter settings were changed. Credit-check configuration is recorded in the AR comparison log.

No orders, shipments, invoices, transactions, flow tests, or UAT were created or run. CMP/UB01 remained read-only.
