# MTO read preflight 001 — Standard/MTO1

## MTOFIFO

**CONFIRMED MISSING** on the two required linked MTO1 policy surfaces. Current discovery and metadata resolved `CostFlowAssumptionPolicies` / `InventCostFlowAssumptionPolicyEntity` and `InventoryPolicies` / `InventInventoryPolicyEntity`; both report company-specific `(dataAreaId, PolicyId)` keys. Exact `PolicyId=MTOFIFO` bounded `TOP 2` SELECTs returned zero rows for each. Both result DeepLinks identify `fment-standard.operations.eu.dynamics.com` and `cmp=MTO1` in the same session.

This confirms the two records are absent on these queried entities; it does not authorize creation. The approved policy values are recorded in the evidence. Fields such as physical-value inclusion, receipt-liability accrual, deferred revenue, reservation and operational requirements remain undecided or unspecified. No payload or write hash is frozen; no wave is ready for approval. Do not advance to MTOSTD until the MTOFIFO records are created under a later exact approval and read back/reconciled.

## MTO-C-001

**Exact account key: absent** on a fresh `CustomersV3` read with explicit MTO1 context. Returned DeepLink verifies Standard/MTO1.

The following exact references were read live and exist in Standard/MTO1: CustomerGroup `DOM`; Currency `SEK`; payment term `30D` (30 days, zero months); customer payment method `TRANSFER`; delivery term `DAP` (Delivered At Place, current target freight term Prepaid); delivery mode `TRUCK`; tax group `DOMC`; address country/region `SWE` (ISO `SE`, format `0009`). `DOM` defaults to tax group `DOMC`; its payment-term and customer-account-sequence fields are blank. The candidate itself explicitly supplies `30D`, `TRANSFER`, and `MTO-C-001`.

These existence checks do not certify legal tax applicability, account/party/location allocation, system language `sv`, or the behavior of a create. Public metadata/ORCH060 establishes the customer entity/key, required public fields (`CustomerGroupId`, `SalesCurrencyCode`) and candidate field availability/lengths. It is not proof of the complete public create/init/default contract. The legacy customer import manifest also declares `MTO-CV-SHARED-044` as a parent; its applicability to a narrowed one-row candidate has not been dispositioned. The exact populated row remains unchanged; no execution-wave hash was issued.

**MTO-C-001 is not ready for Finanstant write approval.** The row and key preflight are complete, but deployed create/party identity semantics, language behavior and parent dependency applicability remain unresolved.

## Next dependency and candidate

MTOFIFO remains the active dependency because both required records are absent. MTOSTD is not advanced yet. No real write candidate is ready: the MTOFIFO wave still has unresolved create/default fields, and the customer candidate has unresolved create/identity/dependency gates.

## Boundaries

PREP only. No create/update/delete/import/action or ADO operation was performed. Active product scope remains C0001, C0003, D0010 and nine variants; other 48 remain parked. MTO_COLOR remains `UNVERIFIED — BOUNDED TECHNICAL BLOCKER`; no repeated search. D0010 `1 pall = 25 st` remains parked.

Evidence: [read preflight](../Evidence/Work-Cycle-20261108/read-preflight-001.json).
