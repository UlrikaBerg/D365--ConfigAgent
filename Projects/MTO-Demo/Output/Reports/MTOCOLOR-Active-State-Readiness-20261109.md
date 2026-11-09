# MTOCOLOR active-state investigation — 2026-11-09

**Project:** MTO-Demo  
**Target:** Standard / MTO1  
**Mode:** bounded read-only investigation; no D365 or ADO writes

## Result

The C0001 canary returned `Color group is not active`. The read-only investigation did **not** identify an active/status field or linked activation record in the currently exposed target contracts. Therefore the exact controlling state and MTOCOLOR's active/inactive value remain **unresolved**. This is conflicting evidence, not proof that MTOCOLOR is active or inactive.

No corrective wave or hash was prepared: doing so would require guessing the field/record and update value. The failed C0001 attempt remains consumed and historical; it was not retried. C0003 and D0010 remain unattempted.

## Bounded target evidence

- Fresh `ProductsV2` metadata maps `ProductColorGroupId` to `ProductColorGroups.GroupId` (`ZeroMore` relationship). The public `ProductColorGroups` entity exposes only `GroupId` and `GroupDescription`; neither an active/status field nor another relationship was exposed.
- Fresh MTO1 reads show `MTOCOLOR` exists with blank description and six linked color lines: Black/Svart, Blue/Blå, Green/Grön, Purple/Lila, Red/Röd, White/Vit. Six `en-US` and six `sv` color-name translations are also present.
- The completed MTO-PRD-COLOR-001 wave created the group with only `GroupId: MTOCOLOR`, then the six memberships and translations. Its recorded public metadata exposed no activation field. This establishes that no activation field was included in that wave; it does not prove that a hidden deployed state is absent.
- The target Color groups form displays one group, MTOCOLOR, with description blank. It exposes no Active/status control. No other group was returned by the bounded `ProductColorGroups` read.
- Bounded `ProductsV2`/`ProductMasters` reads returned no existing product master with a nonblank `ProductColorGroupId`; an active product-master comparator was not available.
- A separate Product dimension groups form shows a row labeled `Color` / `Color only` with its Color field Active=`1`. Its exact identity as `MTO_COLOR` and any relationship to the canary's color-group validation were not established. Do not treat this as proof about MTOCOLOR, or as evidence that MTO_COLOR failed or is missing.

Detailed queries, metadata, readbacks, and stop controls: [MTOCOLOR active-state investigation evidence](../Evidence/Work-Cycle-20261109/mtocolor-active-state-investigation-010.json).

## Next smallest dependency

Obtain a supported read-only target record/detail/API view, or D365 technical-owner evidence, that identifies the exact active/blocked predicate and current value for `ProductColorGroups.GroupId=MTOCOLOR`. If the predicate is stored on a linked record, identify its exact key and read that record. Also identify one color group proven usable by a product master and compare the same field/state.

Only if this establishes a specific missing value should a one-record, one-field corrective wave be prepared for separate Finanstant approval. After that correction is separately approved and exactly reconciled, prepare a **new** Stage A product wave with a new hash and fresh exact-key preflight. Do not reuse the failed wave's approval or hash. MTO_COLOR and MTOSTD remain unclassified by this investigation.
