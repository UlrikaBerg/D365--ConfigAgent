# MTO-PRD-MASTER-001 — First-Wave Shared Product-Master Specification

**Project:** MTO-Demo  
**Target:** Standard implementation target / MTO1  
**Scope:** IN_SCOPE  
**Design prerequisite:** RESOLVED_WITH_IMPLEMENTATION_VALIDATION  
**Implementation:** NOT_STARTED  
**Execution authorization:** NOT AUTHORIZED (`false`)  
**Assessment date:** 2026-10-30

## Purpose and boundary

Specify exactly three shared product masters—C0001, C0003, and D0010—by composing the approved language, unit, dimension, color, and category prerequisite designs. This is a read-only target assessment and implementation design. No products, translations, categories, units, dimension groups, colors, variants, released products, or conversions were created. This item does not authorize D365 writes, transactions, UAT, or Azure DevOps activity.

The active project and manifest resolve to MTO-Demo. The project declares `https://fment-standard.operations.eu.dynamics.com/` as the implementation target with base legal entity MTO1; the configured `dynamics365` MCP URL matches that Standard host. The collision recheck used company context MTO1 only.

## Target collision recheck

Read-only entity metadata identified `ProductMasters` (`ProductMaster`), keyed by `ProductNumber`, as the shared-product identity surface. Its metadata confirms the `ProductType` field, `VariantConfigurationTechnology` field and `PredefinedVariants` enum, and the product name/description fields. `ReleasedProductMastersV2` (`ReleasedProductMasterV2`) is keyed by `(dataAreaId, ItemNumber)` and exposes the MTO1 released-product identity. Queries were restricted to the three requested identifiers; no unrelated products were enumerated.

| Identifier | Shared `ProductMasters.ProductNumber` | MTO1 `ReleasedProductMastersV2.ItemNumber` | Result |
|---|---|---|---|
| C0001 | No matching row | No matching row | No observed collision in either bounded query |
| C0003 | No matching row | No matching row | No observed collision in either bounded query |
| D0010 | No matching row | No matching row | No observed collision in either bounded query |

These are bounded entity-query results, not proof of global absence from every product, variant, or integration surface. The shared and released-product queries returned empty result sets for exactly these identifiers. Recheck both identities immediately before any separately authorized creation; any intervening match or ambiguous identity is a stop/manual-review condition. A missing released row is not a request to release the product in this scope item.

## Deterministic product-master definitions

Target shared `ProductNumber` is the same exact identifier supplied as each source identity. Preserve that source-to-target mapping; do not generate or substitute another product number. The collision check showed no match at assessment time, and the target metadata allows `ProductNumber` on create. The target item-number identity will be checked again before an authorized create.

All three products use D365 product type `Item`, product subtype **Product master**, and variant configuration technology **Predefined variants**. The product dimension design is Color only, using the single compatible shared Color-only group when its definition and identifier have been verified at implementation preflight. No dimension-group or color-group identifier is inferred here.

| Source identity → target shared product number | Swedish base `ProductName` | Source English `en-us` name to preserve | Source description | Variant model / dimension | Required technical colors | Target category | Unit requirement |
|---|---|---|---|---|---|---|---|
| C0001 → C0001 | Fellowmind ergonomiskt tangentbord | Microsoft Natural Keyboard Elite | Not available in the approved language design; leave English description blank | Product master; Predefined variants; Color only | Black, White | `Datortillbehör` | `st` (target unit requirement for downstream released-product setup) |
| C0003 → C0003 | Fellowmind bågformad mus | Microsoft Arc Mouse | Not available in the approved language design; leave English description blank | Product master; Predefined variants; Color only | Black, Blue, Green, Purple, Red | `Datortillbehör` | `st` (target unit requirement for downstream released-product setup) |
| D0010 → D0010 | Fellowmind aktiv högtalare | Active speaker | Not available in the approved language design; leave English description blank | Product master; Predefined variants; Color only | Black, White | `Ljudprodukter` | Inventory `st`; purchase `st`; sales `pall` (downstream released-product setup) |

Store the Swedish name in the shared product's base name field. Preserve the exact supplied English source name as the `en-us` product-name translation/source lineage. The approved language specification reports no available source descriptions for these products; leave translation and base descriptions blank. Do not invent, paraphrase, or machine-generate a Swedish or English description. Retain the source identity, source English name, source language ID `en-us`, and available source evidence alongside the product record/readback.

The proposed product category mappings use the approved shared hierarchy design `Fellowmind-produkter` → `Datortillbehör` / `Ljudprodukter`. These are category labels/mappings, not category IDs. Validate the target hierarchy role and category assignment mechanism; do not create a product-specific category or invent category identifiers. Source category/hierarchy information remains lineage only and is not copied into the MTO product structure.

The `st` / `pall` unit requirements are carried into the product definition as downstream released-product requirements. Do not write released-product unit assignments in this item. D0010's `1 pall = 25 st` relationship belongs exclusively to `MTO-PRD-D0010-UOM-CONV-001`; reference it as a dependency and do not implement it here.

## Dependency closure

Statuses describe readiness for this product-master design, not permission to implement. Shared prerequisites are owned by their referenced scope items and must be resolved/reused before dependent creation. Do not create a prerequisite as a side effect of this scope item.

| Required dependency or later step | C0001 | C0003 | D0010 | Design basis / handling |
|---|---|---|---|---|
| Product identity, Swedish base name, subtype, and variant model | DESIGNED_READY | DESIGNED_READY | DESIGNED_READY | Exact values are defined above; same source/target identifiers are explicit. |
| `MTO-PRD-LANG-001` — Swedish base-name and `en-us` source-name handling | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | Design is settled; before a write, verify target language readiness and `en-us` translation key/behavior as specified by LANG. Descriptions remain blank because none are available. |
| `MTO-PRD-UOM-001` — target units | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | Recheck/reuse compatible `st` and `pall` definitions and their approved meanings/flags before downstream unit assignments. The bounded UOM design read returned no target rows for these units. |
| `MTO-PRD-DIM-001` — shared Color-only group and predefined-variant support | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | Verify actual group flags, predefined-variant support, and any mandatory dimensions before assigning the shared group; the target group configuration was not exposed in the bounded entity assessment. |
| `MTO-PRD-COLOR-001` — shared technical color foundation | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | Recheck/reuse the approved technical IDs and compatible shared translation mechanism. The bounded target queries did not verify the six IDs, membership, or translations. |
| Product-specific technical color set | PRODUCT_SPECIFIC | PRODUCT_SPECIFIC | PRODUCT_SPECIFIC | Use only the exact product color subset in the definition table; actual variant records are outside this item. |
| `MTO-PRD-CAT-001` — shared hierarchy, categories, and role | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | IMPLEMENTATION_VALIDATION_REQUIRED | Apply only the proposed shared mapping after role/ownership compatibility and the target assignment path are verified. No category identifier is inferred. |
| `MTO-PRD-VARIANT-001` — actual color variants | DEFERRED | DEFERRED | DEFERRED | Create no variants here; use the approved product-specific combinations in the separate variant scope item. |
| `MTO-PRD-RELEASE-001` — release to MTO1 | DEFERRED | DEFERRED | DEFERRED | Create no MTO1 released-product record here. |
| `MTO-PRD-LOCALIZATION-001` — detailed localization and readback | DEFERRED | DEFERRED | DEFERRED | This item preserves the base name and source `en-us` name required by the master recipe; detailed localization/readback is separate. |
| `MTO-PRD-D0010-UOM-CONV-001` — `1 pall = 25 st` | NOT_REQUIRED | NOT_REQUIRED | DEFERRED | D0010 conversion is a separate approved demo scenario. No conversion is configured here. |
| Swedish descriptions or extra product-specific categories/colors | NOT_REQUIRED | NOT_REQUIRED | NOT_REQUIRED | No Swedish descriptions or additional categories/colors are supplied or needed by this design. Do not invent them. |

## Product Factory creation recipe and deterministic order

This is a future, idempotent recipe for a separately authorized implementation. It does not execute in Brick 106.

1. **Check identifier collision.** Reconfirm Standard/MTO1 binding. Read only the exact shared identifiers `C0001`, `C0003`, and `D0010` from `ProductMasters` and the exact MTO1 item numbers from `ReleasedProductMastersV2`. Stop if any identity now exists or if shared/released identity disagrees with source lineage; never overwrite or adopt an ambiguous record.
2. **Resolve approved shared prerequisites.** Confirm LANG, UOM, DIM, COLOR, and CAT prerequisites from their approved specifications and separately authorized implementation/readback. If any required record is absent, incompatible, or still unresolved, stop and route to the owning prerequisite scope/manual review; this item does not create it.
3. **Reuse compatible prerequisite records.** Reuse the same verified shared language handling, units, Color-only predefined-variant group, technical-color foundation, and category hierarchy/categories. Check exact keys and roles; do not create duplicates, per-product copies, or speculative IDs.
4. **Create shared masters only when absent.** Create the three shared products in the fixed order C0001, C0003, D0010, using the exact source identity as `ProductNumber`. If a rerun finds an exact compatible master, reuse it and continue only after readback. A conflicting identity is manual review, never a create/update fallback.
5. **Apply approved master identity.** Set product type `Item`, subtype Product master, Predefined variants, the verified shared Color-only dimension group, and the exact Swedish base `ProductName`. Do not create variant records or populate descriptions.
6. **Preserve English source name/lineage.** Add or reuse the exact `en-us` product-name translation only when its key and source attribution are compatible. Preserve the English source name and source identity; keep unavailable descriptions blank. Conflicting translation content is manual review, not overwrite.
7. **Attach category mapping.** After validating the approved shared category hierarchy/role, map C0001 and C0003 to `Datortillbehör`, and D0010 to `Ljudprodukter`. Reuse exact compatible assignments; do not invent category codes/IDs or duplicate categories.
8. **Do not create variants or release to MTO1.** Actual variants, release, and downstream released-product unit assignments belong to their separate scope items. Do not configure D0010's pallet conversion here.
9. **Read back and reconcile before dependent work.** Read back each shared product number, product type, subtype/master identity, variant technology, dimension group, Swedish base name, source translation, descriptions, category assignment, and lineage. Reconcile exact keys and values against this specification. Any missing, conflicting, or unexposed required field blocks dependent steps and routes to manual review.

Reruns must not create duplicate products, translations, category assignments, or prerequisite records. Idempotency is based on exact entity keys plus compatible values, not name similarity. This recipe does not authorize any create operation.

## Failure and manual-review conditions

Stop affected work and route to manual review if:

- a shared or MTO1 released-product identifier appears between assessment and authorized implementation, or an identity cannot be distinguished;
- target host/company is not the verified Standard/MTO1 context;
- an approved prerequisite is missing, incompatible, not implementation-validated, or cannot be read back;
- `ProductNumber` cannot be explicitly assigned to the requested identifier or D365 assigns a different identity;
- product-master subtype, `Item` product type, Predefined variants, or the shared Color-only group cannot be reconciled;
- an `en-us` key/name conflicts with source lineage, or a proposed description lacks approved source text;
- category role/ownership/assignment is incompatible, source hierarchy copying is required, or an exact category identifier is requested but not established;
- a unit mapping, source identity, Unicode name, category assignment, or post-write master readback cannot be reconciled;
- any request attempts variant creation, MTO1 release, detailed localization/readback, or the D0010 conversion within this item.

## Readback and authority boundary

The active project's validation policy requires configuration readback; a successful write call alone is not verification. After any separately authorized master creation, verify each master identity and all fields in recipe step 9 before allowing dependent steps. No variant, released-product, unit-conversion, transaction, UAT, scope, approval, or Azure DevOps action is authorized by this specification. `MTO-PRD-MASTER-001` remains implementation `NOT_STARTED` with `execution_authorization: false`.
