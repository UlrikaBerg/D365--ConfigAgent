# MTO-PRD-DIM-001 — Product Dimension Foundation Assessment

**Project:** MTO-Demo  
**Target requested:** Standard / MTO1  
**Scope:** IN_SCOPE  
**Design prerequisite:** RESOLVED_WITH_IMPLEMENTATION_VALIDATION  
**Implementation:** NOT_STARTED  
**Execution authorization:** NOT AUTHORIZED (`false`)

## Approved source design requirements

The approved first-wave products C0001, C0003, and D0010 are Product masters using predefined variants. Each uses Color only:

| Product | Required dimension | Approved source variant color IDs |
|---|---|---|
| C0001 | Color | Black, White |
| C0003 | Color | Black, Blue, Green, Purple, Red |
| D0010 | Color | Black, White |

The shared product-dimension foundation should enable Color and not require Configuration, Size, or Style. Version is not required unless verified target rules explicitly require it. Product-specific variant combinations belong to each product master, not the shared dimension-group definition. Technical source color IDs remain unchanged. Swedish display translations and color-group membership, if required, are owned by `MTO-PRD-COLOR-001`; no colors or translations are created by this assessment.

## Target binding and bounded read-only findings

The active project ID matches the MTO-Demo manifest. The project declares the Standard `implementation_target`, with base legal entity MTO1. Using the selected `dynamics365` target connector, the read-only `LegalEntities` query for MTO1 returned `LegalEntityId: MTO1` and a deep link to `https://fment-standard.operations.eu.dynamics.com/` with `cmp=MTO1`. **Standard/MTO1 binding is verified.** A prior ProductMasters response showing DEMF was from an incorrect context and is explicitly excluded from MTO1 evidence.

The bounded read-only entity searches did not expose a Product Dimension Group entity or a group-line entity reporting enabled product-master dimensions and predefined-variant capability. Accordingly, no suitable existing Color-only group identifier/name or enabled-dimension flags were verified. This is an **MCP/entity visibility limitation**, not evidence that the target configuration is missing. Do not select or create a group based on its name alone. The target entity model does not currently prove whether Configuration, Size, Style, or Version is mandatory for a Color-only predefined-variant master.

## Readiness findings

| Finding | Status | Evidence / limitation |
|---|---|---|
| MTO1 target-company binding | **READY** | Read-only `LegalEntities` query returned MTO1 on the Standard target host; the earlier DEMF response is excluded. |
| Existing suitable shared Color-only product dimension group | **MANUAL_REVIEW at implementation preflight** | Group entity/flags are not visible through the bounded target entity search; this does not establish that the group is absent. No group ID is invented or selected. |
| Product-master predefined-variant support | **MANUAL_REVIEW at implementation preflight** | Predefined variants are the approved product design. Target group compatibility and any required dimensions must be verified immediately before a separately authorized write. |
| Product-specific variant combinations | **READY** as approved design input | Combinations are explicit in the approved design; do not place them in the shared group definition. |
| Additional mandatory setup | **MANUAL_REVIEW at implementation preflight** | MTO1 is verified; group rules are not exposed by the current entity model, so determine whether any additional dimension/setup is required before writes. |

No new target records were read or created. This assessment did not access Product Source, CMP, or Azure DevOps.

## Recommended shared dependency design, conditional on target verification

The design is one shared product dimension group that enables Color only, supports predefined variants, disables Configuration, Size, and Style, and disables Version unless target rules require it. Apply the same group to C0001, C0003, and D0010. Do not create per-product equivalent groups. Reuse shared prerequisites idempotently. The actual existing group and its flags are not visible through the current target entity model; verify the group in the target UI/authorized inspection immediately before any separately authorized write. If a suitable existing group is found, reuse it. If absent or incompatible, separately plan one shared group only after authorization; do not invent its ID/name or write it during this assessment.

One shared Color-only group can support all three masters by design because they share the same required Color dimension and predefined-variant model. Actual target group suitability remains an **implementation-time validation** because its configuration is not exposed by the bounded entity API. Product-specific combinations remain on the individual masters. Color values and translations remain separate under `MTO-PRD-COLOR-001`.

## Required resolution and readback before implementation

1. Immediately before a separately authorized write, re-confirm Standard/MTO1 context; stop if the host/company differs.
2. Inspect the actual candidate dimension-group definition in the target UI or an authorized source that exposes it; record exact identifier/name and Configuration, Size, Color, Style, and Version flags.
3. Verify predefined-variant support and any mandatory dimensions for that candidate. Required design is Color enabled; Configuration/Size/Style disabled; Version disabled unless target rules explicitly require it.
4. Confirm the same suitable group can be assigned to C0001, C0003, and D0010; retain their product-specific color combinations on each master.
5. Before/after any separately authorized implementation, read back the shared group and each master assignment and reconcile enabled dimensions and variant configuration technology. Color values/translations remain under `MTO-PRD-COLOR-001`.

## Failure and manual-review conditions

Route to manual review if the target resolves to a company other than MTO1, MTO1 is inaccessible, the group definition/flags cannot be inspected at the authorized implementation preflight, predefined variants require additional dimensions, Version or any other dimension is required unexpectedly, one shared group is not compatible across all three masters, or readback cannot reconcile the applied group. No D365 write, product, variant, dimension group, color, or translation is authorized by this specification.

## Authority boundary

The scope item is IN_SCOPE. The reusable design prerequisite is `RESOLVED_WITH_IMPLEMENTATION_VALIDATION`: the desired shared Color-only predefined-variant design is clear, and only discovery of the actual group and target-specific mandatory flags remains for the immediately-before-write validation gate. Implementation remains NOT_STARTED and `execution_authorization` remains `false`. This assessment does not authorize D365 writes, product/variant creation, scope or build-state changes, transactions, UAT, or Azure DevOps updates.
