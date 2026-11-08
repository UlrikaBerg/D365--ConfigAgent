# MTO PREP checkpoint 002 — MTOFIFO read plan and customer candidate

## PREP mode maintained

No D365 or ADO operations were made in this checkpoint. The output is local preparation evidence, not an execution wave or authorization.

## Product release: MTOFIFO

The next dependency remains MTOFIFO, selected from current build-state and approved ORCH050 policy. ORCH060 provides a useful bounded target-contract map: `CostFlowAssumptionPolicies` / `InventCostFlowAssumptionPolicyEntity` and `InventoryPolicies` / `InventInventoryPolicyEntity`, with `PolicyId` and the approved policy fields. The [read plan](../Evidence/Work-Cycle-20261108/MTOFIFO-read-plan.json) now defines discovery → metadata → exact-key SELECTs and expected reconciliations.

This historical contract evidence is not a current MTO1 read. MTOFIFO remains **UNVERIFIED, NOT MISSING**; there is no fresh collision result, write candidate, or execution hash. Reconcile both linked policy rows before advancing to MTOSTD. Do not infer receipt accrual, physical-value, posting account, reservation or operational requirement values from omissions.

`MTO_COLOR` remains **UNVERIFIED — BOUNDED TECHNICAL BLOCKER**. Do not repeat unsupported interface searches. Retain the settled Color-only design and completed MTOCOLOR evidence. Revisit only when a supported read surface appears or when it becomes the final genuine blocker before product creation. D0010 `1 pall = 25 st` remains parked and product-specific.

## Customer/vendor parallel preparation

The exact MTO-C-001 source row was re-read locally and all 16 source columns matched. A complete 15-public-field target candidate with explicit MTO1 context is saved at [customer-MTO-C-001 candidate](../Evidence/Work-Cycle-20261108/customer-MTO-C-001-candidate.json). Its local canonical SHA-256 is `8dc3d5ae221123c129e29bc673c930ba1f75d56f9a9ef33b5bb1d13dcdf421bc`; this is **a preparation-candidate digest, not a frozen execution-wave hash**.

Candidate values retain the approved domestic customer identity, group/currency, terms/payment/delivery, tax classification, language, non-deliverable synthetic address and `.invalid` contact. `dataAreaId=MTO1` remains in the source row; the target entity payload candidate projects it as explicit company context, pending route certification. No field was dropped to manufacture a minimal contract.

The customer wave is not approval-ready: its historical shared dependency must be certified, system language and DMF staging/default semantics remain unresolved, party/location generated identities need a verified readback design, and the 2026-11-06 exact-key absence result is historical and requires a fresh preflight. Existing vendor data remain unchanged (14 create candidates; two insurance rows held). No name reapproval is requested.

## Scope and other lanes

Only C0001, C0003, D0010 and nine approved variants are active. The other 48 named products remain parked without preparation. ADO queue receives no material proposal; there were no ADO calls. Golden MTO1 remains NOT_PASSED; company-copy work is unchanged and lightweight.

## Next PREP actions

1. On a read-only session whose returned evidence verifies caller, Standard host and MTO1, execute entity discovery and metadata for both MTOFIFO surfaces, then the exact queries in the read plan.
2. If both MTOFIFO records reconcile, proceed to MTOSTD using the same read-only sequence, then R2R and Finance/Tax evidence. Do not claim absence without exact verified reads.
3. Keep the populated party candidate intact while resolving target references and preparing a fresh key preflight; do not invoke create before the complete eleven-condition execution gate and separate exact-wave approval.

Evidence: [PREP checkpoint data](../Evidence/Work-Cycle-20261108/prep-checkpoint-002.json).