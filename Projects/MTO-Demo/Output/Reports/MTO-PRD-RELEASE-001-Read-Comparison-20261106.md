# MTO-PRD-RELEASE-001 — fresh bounded release comparison

## Selection and checkpoint

Selected the existing first-wave MTO1 release package, not infrastructure. The
latest committed predecessor is the VARIANT comparison/design specification at
`469498e10b1c855e4d965ec7d632747578014d36`, following MASTER
`9c897e6a9353986279a706300739454fba15b389`. This means completed design/readiness
assessment, not created products. Exactly C0001, C0003, D0010 and their nine
approved color tuples were assessed; the later 51-product preparation did not
expand this run. The existing untracked RELEASE specification was inspected only.

Active project MTO-Demo and mission MTO-TARGET-WAVE-PROOF-001 were resolved.
Current read comparison is attached additively under
`Output/Evidence/Read-Comparisons/MTO-PRD-RELEASE-001/20261106/`; old build state,
mission state, wave checkpoints, specifications and approvals are not overwritten.

## Fresh live evidence and reconciliation

Existing delegated/user-context sessions rotated normally. Fresh caller and
host/company evidence were accepted; historical session IDs are not credentials.
All final business SELECTs supplied explicit company and used discovered metadata.

| Surface | Fresh observation |
| --- | --- |
| EDU/USMF shared and released masters | C0001, C0003, D0010 present on both shared and released surfaces; Item/ProductMaster, predefined variants, source group Color |
| EDU/USMF variants | Exactly 9 shared and 9 released rows; independent grouped counts 2/5/2; exact technical colors match committed VARIANT design; other dimensions blank |
| EDU/USMF policy lineage | C0001/C0003 ea/ea/ea, EXP/Consume, Site/None, purchase item-tax ALL; D0010 ea/ea/PL, STD/Audio, Ware/None, blank item-tax fields |
| Standard/MTO1 products | Zero exact matches in ProductsV2, ReleasedProductsV2 and ReleasedProductMastersV2 for the three product/item IDs |
| Standard/MTO1 variants | Zero exact matches for these masters in ProductVariantsV2 and ReleasedProductVariantsV2; no identity collisions found on these surfaces |
| CMP/UB01 reference | Exact three released products absent; exact st/pall units absent; no alternative reference values invented |
| Standard/MTO1 unit st | Present: Styck, Quantity, precision0, base Yes, system No, Metric; reusable for these observed governed fields |
| Standard/MTO1 unit pall | Absent in exact UnitsOfMeasure query; UOM prerequisite remains |
| Standard/MTO1 item group500 | Present: Inköpta färdigvaror, blank default sales/purchase item-tax fields; posting accounts not verified |
| Standard/MTO1 tracking None | Present with batch/serial/owner and other reviewed tracking flags inactive; matches nontracking design |
| Standard/MTO1 MTOFIFO | No InventoryPolicies row, but valuation-policy coverage insufficient: full item-model existence/FIFO/posting flags remain UNVERIFIED, not certified absent |
| Standard/MTO1 MTOSTD and MTO_COLOR | Suitable storage/product-dimension query entities not discovered; reference definitions UNVERIFIED, not absent. Unrelated item-group lookup is not storage evidence |

D0010 shared storage/tracking fields are blank whereas its released USMF fields
are Ware/None. Preserve the shared/released distinction. Source variant numbers
are captured in the nine-row lineage file, not approved as target numbers. Source
RecIds and InventDimIds are never copied. No source-policy change was found for
the retained model/item groups, units or nine tuples. Current target absence
agrees with earlier pre-implementation evidence; it does not prove copy deletion.

## Reused decisions, not reopened discovery

Maintained Product and Inventory designs plus the recorded D050 approval settle:
MTO_COLOR Color-only; MTOFIFO stocked FIFO with physical/financial posting and
negative inventory disabled; item group500; MTOSTD non-WMS site/warehouse;
tracking None. Units are st/st/st for C0001/C0003 and st/st/pall for D0010.
Separate D0010 conversion remains 1 pall = 25 st. Defaults site1/warehouse10 belong
to separate order-setting work, not new release requirements. Pricing stays LATER.

The three exact prepared ORCH050 release rows were reused as design evidence,
not an approved executable payload. Blank tax, BOM-unit and order-type fields
are not approved defaults. Sales/purchase tax applicability remains owner validation;
the approval covers intersection structure only, not specific codes or rates.

The old RELEASE narrative that all inventory design choices remain unresolved
is superseded by those maintained design decisions. Its claim that st is absent
is also stale. Do not change the historical file to make it appear freshly read.
Target definitions, posting validation and tax applicability still need evidence.

## Azure DevOps readback

Fetched only the relevant exact deliverable records after inspecting existing
mapping evidence: 8407 (create/release product master), New/rev1, Microsoft ID
d6689987c57294v0; and 5928 (released-product inventory accounting), New/rev2,
d6689987c54155v0. Both currently have MSBPC.scope `10 - Unspecified`. These are
tracking observations, not active-project scope authority or implementation proof.
No work item, comment, scope or completion flag changed. The historical mission's
ADO-disabled flag was not changed.

## Future write route and exact remaining work

Prefer existing supported MCP entity operations: shared ProductsV2 and
ProductVariantsV2 under their existing owning packages, then ReleasedProductsV2
and ReleasedProductVariantsV2 for only these 3 products/9 variants. This is a
route recommendation, not a certified write contract or approval. No bulk/DMF
infrastructure is justified by this small slice.

Microsoft Learn explicitly distinguishes **Released product creation V2**: it
creates shared plus released data but is **not OData-exposed**. Do not use its
presence in entity discovery as evidence that generic OData create is supported.

Remaining bounded prerequisites:

1. Establish a supported read-only interface for exact approved MTOFIFO valuation/
   posting flags, MTOSTD dimensions and MTO_COLOR Color-only setup; no source
   substitution or mutation probes. The current exposed-reference gap blocks
   technical readiness, not proof of missing underlying records.
2. Separately implement/read back existing shared foundations, three masters and
   nine variants under their owning packages; all are absent on the checked
   target surfaces. Reuse st; pall and the separate conversion remain dependencies.
3. R2R confirm group500 posting-account compatibility; Finance/Tax validate actual
   required item-tax applicability/codes. Do not reopen the settled inventory design.
4. Validate minimal public write fields and sequencing, then produce an immutable
   three-release/nine-variant package after dependency readback, fresh exact-key
   preflight and separate execution approval. No partial transaction-ready claim.

## State and audit boundary

**BLOCKED_REFERENCE_INTERFACE_AND_TAX_VALIDATION.** Product/source/target/CMP
comparison slice completed; release implementation remains NOT_STARTED and not
authorized. No new business decision is invented and no target readiness claimed.

This was **not a clean read-only run**: one CMP worker issued six prohibited
empty update requests, each reporting TotalRequests/SuccessCount/FailureCount0.
A target interface worker issued four prohibited empty create requests, each
rejected for missing odataPath. No business entity/payload or successful record
mutation was reported. These calls violated the explicit boundary and are excluded
from evidence of capability. Some initial redundant identity queries also preceded
metadata; final bounded business comparison workers used discovery/metadata/SELECT.
No DMF, company copy, browser business execution or ADO changes occurred.

All 336 excluded existing working-tree paths are preserved byte-identically.
Their essential read-only uses were build-state.yaml, the old RELEASE specification,
the ORCH050 release proposal/approval, and existing deliverable inventory. No old
builders, approval writers or evidence generators were run. Host-profile edits
from the previous recovery remain outside this package commit.

References:
- Evidence: `../Evidence/Read-Comparisons/MTO-PRD-RELEASE-001/20261106/comparison.json`
- Active state: `../Evidence/Read-Comparisons/MTO-PRD-RELEASE-001/20261106/package-state.json`
- Exact variant lineage: `../Evidence/Read-Comparisons/MTO-PRD-RELEASE-001/20261106/variant-lineage.csv`
- Microsoft Learn: https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/data-entities