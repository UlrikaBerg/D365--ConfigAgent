# MTOFIFO wave 002 — partial create, conflicting linked readback

## Outcome

Exact wave `MTO-INV-POLICY-FOUNDATION-MTOFIFO-002` was approved by Finanstant and submitted on Standard/MTO1. The CostFlowAssumptionPolicies create succeeded and read back exactly. The second InventoryPolicies create failed because the underlying item-model-group row already existed. Immediate readback found one InventoryPolicies row, but `IsNegativeFinancialInventoryAllowed=Yes` conflicts with the approved `No`.

**Status: PARTIAL_CREATE_AND_READBACK_CONFLICT; STOPPED.** The wave is not complete and MTOFIFO is not reconciled.

## Stage 1 — Cost flow

The CostFlowAssumptionPolicies create returned one success and zero failures. Exact MTO1 readback matched all ten approved fields: MTOFIFO, description, stocked Yes, FIFO, physical/financial posting Yes, fixed receipt price No, physical value No, receipt accrual Yes, deferred revenue No. RecId `5637146076`. Stage-1 evidence was persisted before stage 2 at [stage1 result](../Evidence/Work-Cycle-20261108/MTOFIFO-wave-002-stage1-result.json).

## Stage 2 — Inventory policy

The second create returned one failure:

> Write failed for table row of type 'InventInventoryPolicyEntity'. Infolog: Info: Cannot create a record in Item model groups (InventModelGroup). Item model group: MTOFIFO. The record already exists.

Exact-key readback then found one InventoryPolicies row with RecId `5637146076`—the same RecId as the cost-flow view. All requested inventory-policy fields match except:

| Field | Approved wave | Target readback |
|---|---|---|
| `IsNegativeFinancialInventoryAllowed` | No | **Yes — conflict** |

This demonstrates that, on this target, the first entity create materialized the shared item-model-group row also exposed through InventoryPolicies. Attempting a second create was therefore rejected as duplicate. The readback’s `Yes` is not accepted as a default and does not change the settled approved value `No`.

## Stop and transaction hold

No retry, update, delete, compensation, route substitution or further D365 write was attempted. The exact execution approval is consumed. Any correction needs a new, separately approved exact wave after a supported update contract is established; do not retry the second create.

`D061-R2R-BRIDGES` remains a hard transaction hold. Receipt-accrual Yes is policy intent only: account 2450, a receipt voucher and transactional use remain unapproved. No product receipts, purchase orders, invoices, vouchers or other transactions were performed.

MTOFIFO is not complete; do not advance to MTOSTD. MTO-C-001 remains unchanged and not approval-ready. Product scope, parked products, bounded MTO_COLOR, D0010 conversion, ADO and company-copy gates are unchanged.

Detailed execution and exact readback evidence: [wave result](../Evidence/Work-Cycle-20261108/MTOFIFO-wave-002-execution-result-001.json).
