# Inventory Management configuration — MTO1

**Date:** 2026-10-25  
**Target:** Standard-Temp / MTO1  
**Scope:** Configuration only; no transactions, inventory close, flow tests, or UAT.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `8471` (Inventory and warehouse management parameters), `8474` (Tracking number groups), `8556` (Label printers), `8563` (Printer stock types), and `8627` (Zones). These setup areas were inspected/configured and verified as documented in this log. Other item/product-dependent, work-template, and operational work items remain unchecked because MTO1 has no released products and no inventory execution/UAT was performed. No transaction or test actions were run.

## WMS warehouse and starter layout — 2026-10-26

After verifying target context Standard-Temp/MTO1, created warehouse **WMS1 — Main warehouse - WMS** with site `1` (Site 1), **Use warehouse management processes = Yes**, and default inventory status `Available`. The creation used the verified warehouse entity property `OperationalSiteId`; no CMP company or source record was written.

Copied the generic MH01 WMS scaffold to MTO1 (without modifying CMP):

- Location formats `STD` (2-digit Aisle/Rack/Shelf) and `USER` (10-character user-defined), with their segment definitions.
- Location types: `BUFFER`, `IN`, `OUT`, `PICK`, `QC`, `QUARANTINE`, `STAGE`, and `USER`.
- Location profiles: `BUFFER`, `INBOUND`, `OUTBOUND`, `PICK`, `QC`, `QUARANTINE`, `STAGE`, and `USER`, configured for license-plate tracking. Quarantine and staging disallow mixed inventory statuses, matching MH01.
- Eight empty starter locations in WMS1, using the six-character STD pattern: `010101` (INBOUND, default receipt), `010102` (BUFFER), `010103` (PICK), `010104` (OUTBOUND), `010105` (QC), `010106` (QUARANTINE), `010107` (STAGE), and `010108` (USER). All currently use the default Bulk location type because WMS-enabled locations reject legacy location-type enum values; profile provides the WMS behavior.

Readback confirmed WMS1 values persisted, the eight location rows, location profile/format/type setup, and hierarchy `Loc`. Existing warehouse `10 — Main warehouse` remains unchanged and WMS-disabled. Target-specific unit sequence groups `Pcs`, `Kg`, `L`, and `M` have one-line sequences using MTO1 unit symbols `Quantity`, `kg`, `l`, and `m`; the source UOM symbols were not added to or altered in CMP. No released products or inventory were assigned/moved. No transactions, tests, or UAT were performed.

### Work classes and directive codes

Created and queried back the nine MH01 work classes in MTO1: `CycleCount`, `InMov`, `Purchase`, `PurchPrint`, `QualityIn`, `QualityOut`, `RMA`, `Sales`, and `SalesLoad`, each with the source work-order type and a generalized description. Also created MTO1 location directive codes `Outbound` and `Stage`. Source CMP/MH01 remained read-only.

### WMS1 location directives

Created four location directives scoped explicitly to MTO1 site `1` / warehouse `WMS1`, with one line each and source-derived settings:

| Directive | Work type | Directive code | Action settings |
|---|---|---|---|
| `Purchase Put` | Put / Purchase orders | None | `Purchase order Put`; Empty location with no incoming work |
| `Sales order pick` | Pick / Sales orders | None | FEFO batch reservation (batch enabled), then `Sales pick` fallback |
| `Put to Stage` | Put / Sales orders | `Stage` | `Put to stage`; strategy None |
| `Put to baydoor` | Put / Sales orders | `Outbound` | `Put to baydoor`; strategy None |

All four headers, lines, and five actions were read back from the Standard-Temp connector with site `1` and warehouse `WMS1`. The two source quality directives with `WarehouseSelection=All` were not copied. Source CMP/MH01 remained read-only. The source action queries were blank; no location-profile filters were added, so these rules retain the source's unfiltered action-query behavior. They have not been exercised with work or inventory.

Work-template discovery: CMP/MH01 has eight headers (`Counting`, `InSampQC`, `InvMovement`, `Purchase`, `Quality fail`, `Quality pass`, `RMA`, `Sales`) and 20 lines. All source header queries are blank and automatic processing is No. MTO1 has no work templates or template lines. The target entity exposes `TemplateQueryJson` but no warehouse key; the target form inspection did not expose a query editor through the available controls. By decision, defer creating the templates and configuring their filters until relevant master data is available, so the filters can be based on actual MTO1 data. Do not create unrestricted templates. The MH01 wave template auto-creates, auto-processes, and auto-releases waves; that behavior is not enabled/copied in MTO1. No transactions, flow tests, or UAT were performed.

### WMS1 zones — 2026-10-26

Created MTO1 zone group `WMS1-OPS` and eight company-level zones with WMS1-prefixed IDs to avoid collisions with future zone naming. Assigned each starter location in WMS1 to its corresponding functional zone: `010101` receiving, `010102` buffer/storage, `010103` picking, `010104` outbound staging, `010105` quality control, `010106` quarantine, `010107` staging, and `010108` user-defined area. Readback confirmed all eight assignments and the group/zone records. Confirmed WMS1 is WMS-enabled and existing warehouse `10` remains WMS-disabled and unchanged. CMP/MH01 had no zone records and was not modified. No inventory or transactions were created; no tests or UAT were performed.

### WMS1 work pools and mobile-device menu scaffold — 2026-10-26

Created five MTO1 work pools: `WMS1-RCV`, `WMS1-PICK`, `WMS1-QA`, `WMS1-COUNT`, and `WMS1-MOVE`. Created mobile-device menu headers `WMS1-MAIN`, `WMS1-RECEIVING`, `WMS1-QUALITY`, `WMS1-OUTBOUND`, and `WMS1-INVENTORY`, and 11 menu-structure entries linking the submenus and available menu items. Created seven menu items read back successfully: purchase order item receiving, receipt confirmation, inbound work list, inventory movement, reprint label, sales open work list, and quality work list. Source reference was CMP/MH01 and remained read-only.

Four additional work-mode menu items (put-away, sales picking, sales loading, and quality put-away) were rejected by D365 validation because `WorkCreationProcess` must be specified; no records were created for those four. Defer them until the required work-template/master-data decisions are available. No mobile-device users, workers, default warehouse assignments, or work-class links were created because no MTO1 worker master data/user assignment was provided. The menu scaffold is configuration only; no mobile sessions, work execution, transactions, or tests were run.

### Remaining WMS setup dependencies reviewed — 2026-10-26

Checked warehouse work policies, global work-processing policies/rules, replenishment templates, and aisle records in MTO1 and CMP/MH01 (read-only). Neither company had warehouse work policies or work-processing policies/rules; the work-processing policy entities are global, so no new global processing behavior was introduced. Replenishment templates require product/location selection, quantities/units, and work templates, so defer until item/location master data and template design are available. WMS1 currently has only the system `--` default aisle record; no additional aisles were created because all starter location IDs use the same encoded aisle segment and no multi-aisle layout has been specified. This review produced no configuration changes. Remaining work-mode mobile menu items, user/worker assignments, replenishment, and template filters remain gated on master data and approved operating design.

## Manufacturing standard-cost item model group — 2026-10-26

Created `MFGSTD` (“Manufacturing standard cost”) in MTO1 and verified after refresh. The model is **Standard cost**; **Stocked product**, **Post physical inventory**, and **Post financial inventory** are Yes; **Physical negative inventory** is No and **Financial negative inventory** is Yes. Other reservation, receipt/picking, and quarantine controls remain at their new-record defaults. This prepares a manufacturing costing group but does not assign it to products. MTO1 currently has no released products, so no item costing behavior or transactions were changed.

## Purchased/raw materials FIFO item model group — 2026-10-26

Created `FIFO` (“Purchased and raw materials FIFO”) in MTO1, using the generic `FIFO` model from CMP/MH01 as the costing-policy reference. The group was saved and refreshed; it persists with **FIFO** inventory model, **Stocked product = Yes**, **Post physical inventory = Yes**, and **Post financial inventory = Yes**. Readback of `InventoryPolicies` confirms **Physical negative inventory = No**, **Financial negative inventory = Yes**, registration/receiving/picking requirements off, default sales reservation, and approved-vendor check set to Warning only.

The `FIFO` and `MFGSTD` policies are MTO1-local. No released products currently exist in MTO1, so the new groups are not yet assigned to items. No costing versions/prices, item group mappings, products, inventory, transactions, tests, or UAT were created/performed.

## WMS storage dimension group — 2026-10-26

Created and saved target storage dimension group `WMSSTD` (“Advanced warehouse manufacturing inventory”) with **Use warehouse management processes = Yes**. The form was refreshed and read back in MTO1; WMS remains Yes. The dimension lines were initialized for the WMS pattern: Site, Warehouse, Location, Inventory status, and License plate active; all physically tracked; Site financially tracked; remaining dimensions not financially tracked; blank License plate receipt/issue allowed. Warehouse is configured as primary stocking by the WMS group behavior.

The pattern was checked against CMP/MH01 `SWLWHS`. No group was changed in the source. This group setting is effectively irreversible once saved; the saved configuration is intentionally WMS-enabled. No released products, warehouses, reservation hierarchies, unit sequence groups, inventory statuses, or transactions were created in this step. No tests or UAT were run.

## Product master prerequisites — 2026-10-26

Read-only comparison of CMP/UB01 and Standard-Temp/MTO1 found **152** released products in UB01 and **0** in MTO1. UB01 product mixes include customer-specific food products and model groups, so no products or item records were copied or invented. Both companies already have item groups `100`–`700`; MTO1 retains its Swedish names. MTO1 has local item model groups `FIFO` and `MFGSTD`; no item-model-group assignments exist because there are no released products. Neither company has physical dimension groups. UB01 has tracking groups `Batch`, `BatchSer`, `None`, `Owner`, `Serial`, `SerialCont`, and food-specific `TDS_FOOD`; MTO1 had none.

Tracking dimension groups are environment-global. Copied the six generic source groups (`Batch`, `BatchSer`, `None`, `Owner`, `Serial`, `SerialCont`) into the Standard-Temp environment, preserving their source tracking flags. Excluded UB01's food-specific `TDS_FOOD`. Target readback verified the six records. These global definitions are not assigned to products. No products, variants, physical-dimension groups, costs, or transactions were created.

Read-only review also found no size, color, or style dimension groups in either UB01 or MTO1. No variant groups were created because no product-variant requirements were provided. MTO1 retains its existing item groups `100`–`700` and does not have released products yet.

## Cleanup of incomplete item model group

A prior creation attempt added item model group `MFGSTD` (“Manufacturing standard cost”) with unintended defaults: FIFO inventory model, Stocked product off, and physical/financial ledger posting off. The model group form made those settings read-only after the record was committed, preventing correction in place.

At the user's request, the incomplete group was deleted. The form confirmed deletion. Read-only verification after deletion confirmed:

- No `MFGSTD` released products were assigned.
- MTO1 currently has no released products assigned to any item model group.
- Reopened Item model groups form shows no model-group rows.

No other item model groups, items, warehouses, dimension groups, reservation hierarchies, or posting setup were modified. The MTO1 inventory posting workbook setup remains the previously verified 26/26. No transactions or tests were performed.

## Remaining dependencies

Product-specific assignments, physical dimension groups, WMS work-template filters, replenishment templates, and costing calculations remain pending product/BOM/route master data and approved operating values. Do not create placeholder items or cost prices without the agreed product specification. WMS templates and the four rejected mobile work-mode menu items remain deferred until relevant master data exists. No transactions, flow testing, or UAT have been performed.
