# MTOFIFO contract resolution — seven business decisions required

**PREP only. No payload frozen, no hash and no write approval requested.**

## Contract finding

Current Standard/MTO1 metadata for both `CostFlowAssumptionPolicies` and `InventoryPolicies` marks `PolicyId` required. The seven unresolved enum fields below are **not marked `IsRequired`**. That does not prove a field is safely omittable or establish a deployed create-time default. No omitted-field default or successful create contract for either entity was verified. Therefore the exact two-record wave cannot yet be frozen without inventing policy values.

The approved ORCH050 fields remain settled and are not reopened. Target `FIFO` is a comparison reference, not a template: its `IsNegativeFinancialInventoryAllowed=Yes` conflicts with the approved MTOFIFO `No` and is specifically not copied. The approved “reuse existing Sales reservation behavior” resolves `DefaultSalesReservationMode=SalesDefault` (target FIFO has enum value 0), so that field is not in the decision request.

## Decision table

| Field | Entity | Available values | Existing Standard/MTO1 FIFO evidence | Operational consequence | Recommended value |
|---|---|---|---|---|---|
| `IsUnitCostIncludingPhysicallyUpdatedInventory` | CostFlowAssumptionPolicies | No / Yes | No | Whether physical-only inventory value is included in unit-cost treatment before financial update. | **No**, matching FIFO; confirm. |
| `WillProductReceiptProcessingAccrueLiability` | CostFlowAssumptionPolicies | No / Yes | Yes; ORCH052/D052 leaves purchase-accrual account 2450 semantics unresolved. | Whether receipt processing accrues purchase liability before invoice; must match the receipt/invoice accounting bridge. | **Yes only if R2R confirms the D052 bridge/account treatment.** Please confirm Yes or choose No; no account inference. |
| `WillSalesDeliveryProcessPostDeferredRevenue` | CostFlowAssumptionPolicies | No / Yes | No | Whether sales delivery posts deferred revenue. | **No**, matching FIFO; no deferred-revenue scenario is approved. Confirm or state exception. |
| `IsPickingRequired` | InventoryPolicies | No / Yes | No | Whether picking requirements are enforced by the item-model policy. | **No**, matching FIFO and the approved non-WMS MTOSTD design; confirm or state exception. |
| `IsReceivingRequired` | InventoryPolicies | No / Yes | No | Whether receiving requirements are enforced by the item-model policy. | **No**, matching FIFO and the approved non-WMS MTOSTD design; confirm or state exception. |
| `IsRegistrationRequired` | InventoryPolicies | No / Yes | No | Whether registration requirements are enforced. | **No**, matching FIFO; confirm or state exception. |
| `IsDeductionRequired` | InventoryPolicies | No / Yes | No | Whether deduction requirements are enforced. | **No**, matching FIFO; confirm or state exception. |

### Compact Finanstant decision request

Please confirm the seven MTOFIFO values above as recommended (No, **Yes**, No, No, No, No, No in table order), or specify only the fields to change and their values. The receipt-liability choice must be consistent with the separate D052 R2R accounting bridge decision. This request is for these policy values only—not execution approval. No MTOFIFO write wave will be frozen until the decisions are recorded; afterward PREP still must verify the create contract, exact payload/hash and fresh preflight before any separate exact execution approval.

## MTO-C-001 parallel gate update

The populated MTO-C-001 row is unchanged. Current Standard/MTO1 exact-key preflight remains absent; the DOM group, SEK, 30D, TRANSFER, DAP, TRUCK, DOMC and SWE references are present. `MTO-CV-SHARED-044` contains JPY and OPEX-INS group rows, neither used by MTO-C-001; its row-level reference closure is therefore satisfied by live target references, without altering the historical parent manifest. The broad historical wave itself is not imported or treated as complete.

Still unresolved: deployed `CustomersV3` create/party/location allocation behavior and system `LanguageId=sv` readiness. Public fields/keys and historical DMF field availability do not establish this behavior. MTO-C-001 remains **not ready for an execution wave or approval**; do not rebuild or rename it.

Evidence: [field/reference decision evidence](../Evidence/Work-Cycle-20261108/MTOFIFO-contract-decision-table.json) and [fresh read preflight](../Evidence/Work-Cycle-20261108/read-preflight-001.json).
