# MTO-PRD-VARIANT-001 — First-Wave Product-Variant Specification

**Project:** MTO-Demo  
**Target:** Standard implementation target / MTO1  
**Scope:** IN_SCOPE  
**Design prerequisite:** RESOLVED_WITH_IMPLEMENTATION_VALIDATION  
**Implementation:** NOT_STARTED  
**Execution authorization:** NOT AUTHORIZED (`false`)  
**Assessment date:** 2026-10-30

## Purpose and authority boundary

This specification defines exactly nine first-wave shared product variants for C0001, C0003, and D0010. It is a read-only target assessment and implementation design; no variant, product master, color, translation, release, or other D365 record was created. It authorizes no D365 write, transaction, UAT, or Azure DevOps action.

The active project and manifest resolve to MTO-Demo. The declared implementation target and configured `dynamics365` MCP URL resolve to Standard (`https://fment-standard.operations.eu.dynamics.com/`) with company context MTO1. All target checks below were bounded to the requested masters and exact variant natural keys. No unrelated variants were enumerated.

## Bounded target collision/readiness assessment

Target metadata identified:

- `ProductMasters`, with shared master key `ProductNumber`.
- `ProductNumberIdentifiedProductVariants`, with primary key `ProductVariantNumber` and fields for `ProductMasterNumber`, configuration, size, color, style, version, `ProductName`, and product description.
- `ReleasedProductVariantsV2`, with MTO1 key `(dataAreaId, ProductMasterNumber, ProductConfigurationId, ProductSizeId, ProductColorId, ProductStyleId, ProductVersionId)` and a target `ProductVariantNumber` field.

The bounded MTO1 read of `ProductMasters` for exactly C0001, C0003, and D0010 returned no rows. **The three target masters are absent, as expected before implementation; this is not a design error.** Read-only checks of `ProductNumberIdentifiedProductVariants` and `ReleasedProductVariantsV2` for exactly the nine combinations below, with Configuration/Size/Style/Version blank, returned no rows. No matching shared or MTO1 released variant identity was observed. Empty results are bounded evidence only and do not establish global absence across every target surface. Recheck the same exact identities immediately before any separately authorized work.

## Exact approved first-wave combinations

The approved natural variant key is the source lineage tuple:

`ProductMasterNumber + Configuration + Size + Color + Style + Version`

For every approved row below, Configuration, Size, Style, and Version are intentionally blank; preserve each blank component in source lineage/readback rather than shifting or omitting components. Color is the unchanged technical source ID. The table contains exactly nine approved variants; no other color/master combinations are in first-wave scope.

| # | Product master | Approved Swedish master name | Configuration | Size | Technical Color ID | Swedish color display label | Style | Version | Conceptual Swedish display name (not a stored value by default) |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | C0001 | Fellowmind ergonomiskt tangentbord | blank | blank | `Black` | `Svart` | blank | blank | Fellowmind ergonomiskt tangentbord - Svart |
| 2 | C0001 | Fellowmind ergonomiskt tangentbord | blank | blank | `White` | `Vit` | blank | blank | Fellowmind ergonomiskt tangentbord - Vit |
| 3 | C0003 | Fellowmind bågformad mus | blank | blank | `Black` | `Svart` | blank | blank | Fellowmind bågformad mus - Svart |
| 4 | C0003 | Fellowmind bågformad mus | blank | blank | `Blue` | `Blå` | blank | blank | Fellowmind bågformad mus - Blå |
| 5 | C0003 | Fellowmind bågformad mus | blank | blank | `Green` | `Grön` | blank | blank | Fellowmind bågformad mus - Grön |
| 6 | C0003 | Fellowmind bågformad mus | blank | blank | `Purple` | `Lila` | blank | blank | Fellowmind bågformad mus - Lila |
| 7 | C0003 | Fellowmind bågformad mus | blank | blank | `Red` | `Röd` | blank | blank | Fellowmind bågformad mus - Röd |
| 8 | D0010 | Fellowmind aktiv högtalare | blank | blank | `Black` | `Svart` | blank | blank | Fellowmind aktiv högtalare - Svart |
| 9 | D0010 | Fellowmind aktiv högtalare | blank | blank | `White` | `Vit` | blank | blank | Fellowmind aktiv högtalare - Vit |

Technical IDs `Black`, `White`, `Blue`, `Green`, `Purple`, and `Red` must remain unchanged. Swedish labels are display translations from the shared color foundation, owned by `MTO-PRD-COLOR-001`; do not rename the technical IDs or create per-variant color translations where the shared color design supplies the label.

## Natural identity, target numbering, and naming recommendation

The natural source identity is the full six-component tuple shown above. D365 metadata exposes the shared variant entity's primary key as `ProductVariantNumber`, separate from the natural source tuple, while the MTO1 released variant key is master plus configuration/size/color/style/version and company. Metadata also exposes `ProductName` on the shared variant entity. Metadata alone does not establish whether the environment generates a variant number, derives the display name, or requires an explicit name during creation.

**Recommendation:** persist the master identity and required Color dimension value; let the target's configured variant-number/naming behavior generate any target-specific variant number and display name. Do not invent a variant number or write a duplicate name/translation solely to encode the color. Treat the Swedish display name as derived conceptually from the approved Swedish master name plus the shared Swedish color label (examples above); the punctuation/format is illustrative, not mandatory. Before implementation, inspect the authorized target nomenclature/creation behavior and confirm whether `ProductName` is generated or must be explicitly supplied. Read back the resulting `ProductVariantNumber` and user-facing name. If D365 requires an explicit number or name and its approved deterministic rule cannot be verified, stop for manual review rather than invent a rule or use display formatting as an identifier.

## Dependency requirements

| Dependency | Readiness for these variants | Required handling |
|---|---|---|
| `MTO-PRD-MASTER-001` — C0001, C0003, D0010 shared product masters and approved Swedish base identities | IMPLEMENTATION_VALIDATION_REQUIRED | Target masters are currently absent, as expected. Resolve each master by exact approved product number and verify master subtype, predefined-variant technology, and shared Color-only dimension assignment before variant handling. The MASTER design checkpoint is committed at HEAD; shared target master records still require separate implementation and readback. |
| `MTO-PRD-DIM-001` — shared Color-only product dimension group and predefined variants | IMPLEMENTATION_VALIDATION_REQUIRED | Verify the actual group and that Color is enabled with no unexpected required dimensions. Target group definition/flags were not exposed in the bounded entity assessment; no group identifier is inferred. |
| `MTO-PRD-COLOR-001` — technical IDs, shared color group membership, Swedish display labels | IMPLEMENTATION_VALIDATION_REQUIRED | Verify/reuse the exact technical IDs and shared translation mechanism. The committed color design's bounded target queries found no matching technical color rows, memberships, or translations; do not create colors or translations in this scope item. |
| Approved master-to-variant color combinations in this specification | DESIGNED_READY | The nine combinations and their natural keys are explicit and complete. Never generate a Cartesian product or add unlisted combinations. |
| Variant number and display-name behavior | IMPLEMENTATION_VALIDATION_REQUIRED | Inspect target variant nomenclature/creation behavior before any write; do not infer a number or explicit name rule from formatting or metadata alone. |
| `MTO-PRD-LANG-001` — Swedish master base names and `en-us` source preservation | IMPLEMENTATION_VALIDATION_REQUIRED | Master language handling belongs to LANG/MASTER. No English or Swedish translation row is created by this variant item. Confirm the master name is already correct before deriving/displaying variant names. |
| `MTO-PRD-UOM-001` and `MTO-PRD-CAT-001` | NOT_REQUIRED for shared variant identity creation | Units and product-category assignments remain with their own prerequisite/release work; do not modify them here. |
| `MTO-PRD-RELEASE-001` — release to MTO1 | DEFERRED | Release remains separate; no released product or released variant is created by this item. |
| `MTO-PRD-LOCALIZATION-001` — detailed localization/readback | DEFERRED | Detailed localization validation is separate. This specification uses approved Swedish color display labels without adding variant translations. |

Shared color creation and translations belong to `MTO-PRD-COLOR-001`; shared product-master creation belongs to `MTO-PRD-MASTER-001`; neither is repeated here. This variant design depends on the master, dimension, and color prerequisites being resolved and implementation-validated before any separately authorized variant creation.

## Deterministic Product Factory variant recipe

This sequence is a design only and does not execute in Brick 107:

1. **Resolve the master by approved product number.** Check only C0001, C0003, and D0010. Confirm each exact shared master exists and read back its Swedish base name, Product master subtype, predefined-variant technology, and validated shared Color-only group. If a master is absent, stop; its creation belongs to `MTO-PRD-MASTER-001`.
2. **Resolve shared technical dimension values.** Recheck/reuse only the approved technical IDs needed for each product from `MTO-PRD-COLOR-001`. Confirm shared color membership/translation behavior; do not create, rename, or duplicate color values or translations here.
3. **Compute the natural key.** For each row in the nine-row approved matrix, set the exact `ProductMasterNumber`, blank Configuration, blank Size, approved `ProductColorId`, blank Style, and blank Version. Retain all blank components in lineage.
4. **Check for an existing variant.** Query the exact full natural key in shared variants, and where applicable its MTO1 released representation. Reuse an exact compatible variant; conflicting master, color, blank dimensions, or identity is a manual-review condition. A name match alone is not identity.
5. **Create only missing approved combinations.** Create only absent rows from the exact nine-row matrix after all dependencies and number/name behavior are validated and separate execution authority is granted. Never create variants outside this set.
6. **Preserve source identity and lineage.** Record the source master number, source technical color ID, full six-part natural key including blank fields, source color label, target variant number returned by D365, and source evidence reference. Do not invent a target variant number.
7. **Read back before dependent steps.** Reconcile each product-master link, all five dimension fields, target variant number, and displayed name. Verify exact technical IDs and shared Swedish label behavior. Any mismatch blocks downstream work and goes to manual review.

Reruns use exact natural keys and compatible master/color assignments to reuse variants. They must not create duplicate variants, product masters, colors, color translations, or other prerequisites. No variants beyond the nine listed may be created by this recipe.

## Failure and manual-review conditions

Stop affected work and route to manual review if:

- the active target host or company is not verified Standard/MTO1;
- an approved master is absent, has conflicting identity, or does not have the approved product-master/predefined-variant/Color-only setup;
- any required technical color ID or shared translation mechanism is missing, conflicting, or cannot be reconciled;
- any exact natural key already exists with a different master, color, or nonblank Configuration/Size/Style/Version value;
- the target requires a `ProductVariantNumber` or explicit `ProductName` rule that cannot be verified from approved configuration;
- target behavior attempts to create extra combinations beyond the nine approved rows;
- a Swedish display label would require renaming a technical ID or duplicating a shared translation per variant;
- a generated variant number, master link, dimension value, name, or readback does not reconcile;
- the committed `MTO-PRD-MASTER-001` design is not followed by separately authorized creation and readback of its shared master records before variant work begins.

## Target readback and authority boundary

After any separately authorized creation, read back exactly the nine approved natural keys and reconcile each to its product master, Configuration/Size/Color/Style/Version values, generated target variant number, and displayed name. Confirm that no unapproved combination was created. Read back shared color IDs/labels through their owning prerequisite and distinguish those shared translations from per-variant records. Do not create or validate released variants as a substitute for shared variant readback; release belongs to `MTO-PRD-RELEASE-001`.

`MTO-PRD-VARIANT-001` remains implementation `NOT_STARTED` with `execution_authorization: false`. This specification creates no D365 record, product variant, color, translation, released product, or Azure DevOps update.
