# MTO-PRD-LANG-001 — Product Language and Translation Implementation Specification

**Project:** MTO-Demo  
**Target legal entity:** MTO1  
**Scope:** IN_SCOPE  
**Design prerequisite:** RESOLVED by the current human design decision  
**Implementation:** NOT_STARTED  
**Execution authorization:** NOT AUTHORIZED (`false`)

## Approved language model

MTO1 uses Swedish as its system language for customer-facing/demo product identity. This is the approved design input for planning; it does not assert that D365 has already been inspected or configured to that language.

### Swedish base fields

Store the Swedish customer-facing product name in the base product name field:

| Product | Swedish base product name |
|---|---|
| C0001 | Fellowmind ergonomiskt tangentbord |
| C0003 | Fellowmind bågformad mus |
| D0010 | Fellowmind aktiv högtalare |

Do not create a Swedish `ProductTranslations` row merely to duplicate a Swedish value already held in the Swedish base field. Swedish product descriptions remain blank until approved source text is supplied. Do not invent, paraphrase, or machine-generate missing descriptions.

### English source preservation

Use the verified source language ID **`en-us`** for source-English preservation in `ProductTranslations`. Keep the original English value separate from the Swedish base value. Preserve source identifiers and source lineage with each implementation/readback record.

| Product | Original English source name | Source description |
|---|---|---|
| C0001 | Microsoft Natural Keyboard Elite | Not available; leave blank |
| C0003 | Microsoft Arc Mouse | Not available; leave blank |
| D0010 | Active speaker | Not available; leave blank |

Create an `en-us` translation only for source English content actually available and attributable to the source product. Do not create a placeholder English description or overwrite source lineage with the Fellowmind name.

## D365 object and implementation sequence

The target metadata assessment identified `ProductTranslations` with key `(ProductNumber, LanguageId)` and fields `ProductName` and `Description`. Its metadata exposes relationships to product masters, distinct products, variants, and released product master/distinct/variant entities. Base `ProductMaster` and `ProductVariantV2` also expose name/description fields without a language key. `ReleasedProductsV2` does not expose a language-keyed name/description field; the translation entity exposes related released-product objects, but the exact relationship to that released V2 entity must be confirmed by implementation readback.

1. Read back MTO1's Swedish system-language setting and confirm the approved design value before product writes. The human design decision supplies Swedish as the intended system language; this readback has not been performed in this specification task.
2. For each approved shared product master, set the Swedish base product name and preserve original source identity.
3. Add `ProductTranslations` rows with `LanguageId: en-us` only for source English names/descriptions that are available. No Swedish duplicate row is needed.
4. Leave missing Swedish descriptions and missing source descriptions blank until approved content exists.
5. For one representative created variant, verify whether `ProductTranslations` keyed by its `ProductVariantNumber` behaves as expected; then read back the relevant source-language translation and source lineage. Do not assume variant behavior from metadata alone.
6. After MTO1 release, verify translation linkage/readback against the released product object. This post-release check is required but does not block creation of a shared product master.

## Source lineage and integrity

- Retain the source product number, original English name, source language `en-us`, source evidence reference, and any available source description separately from Swedish base values.
- Preserve exact Unicode in Swedish values.
- Technical color IDs remain source identifiers. Swedish color display labels are governed by `MTO-PRD-COLOR-001`, not by this language scope item.
- No D365 records are created by this specification. Scope inclusion and this design do not grant execution authority.

## Failure and manual-review conditions

Stop the affected item and route it to manual review if:

- MTO1 system language readback conflicts with the approved Swedish design;
- D365 rejects `en-us` or the expected `ProductTranslations` keys/relationships differ from those assessed;
- the original English value cannot be tied to the source product, or an English description is unavailable (leave it blank; do not infer it);
- a variant or released-product translation does not reconcile to the expected product/variant identity;
- a translation would replace or obscure the source value, technical identifier, or source lineage;
- readback, Unicode, or protected source/target reconciliation fails.

## Validation and authorization boundary

Read back base Swedish product names, each source-language `en-us` translation, product/variant key relationships, and source lineage. Validate a representative variant during implementation and validate released-product behavior during MTO1 readback. Missing descriptions are expected to remain blank until approved content exists.

Execution remains unauthorized until separately evaluated and explicitly authorized under the approved scope, capability registry, project policies, environment controls, and build phase. This specification does not authorize product or translation creation, scope changes, build-state progression, or Azure DevOps updates.
