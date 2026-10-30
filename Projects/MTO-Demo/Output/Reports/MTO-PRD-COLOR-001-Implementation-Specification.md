# MTO-PRD-COLOR-001 — Product Color Foundation and Swedish Display Design

**Project:** MTO-Demo  
**Target:** Standard implementation target / MTO1  
**Scope:** IN_SCOPE  
**Design prerequisite:** RESOLVED_WITH_IMPLEMENTATION_VALIDATION  
**Implementation:** NOT_STARTED  
**Execution authorization:** NOT AUTHORIZED (`false`)

## Approved technical IDs and Swedish display labels

The approved design preserves English/source technical color IDs. Swedish values are display translations; they do not rename, replace, or transliterate the IDs.

| Technical source color ID | Swedish display label | Target readiness in bounded MTO1 queries |
|---|---|---|
| `Black` | `Svart` | No matching row returned in ProductColors or ProductColorV2; no matching color-group-line or master-color translation row returned |
| `White` | `Vit` | No matching row returned in ProductColors or ProductColorV2; no matching color-group-line or master-color translation row returned |
| `Blue` | `Blå` | No matching row returned in ProductColors or ProductColorV2; no matching color-group-line or master-color translation row returned |
| `Green` | `Grön` | No matching row returned in ProductColors or ProductColorV2; no matching color-group-line or master-color translation row returned |
| `Purple` | `Lila` | No matching row returned in ProductColors or ProductColorV2; no matching color-group-line or master-color translation row returned |
| `Red` | `Röd` | No matching row returned in ProductColors or ProductColorV2; no matching color-group-line or master-color translation row returned |

Readiness statements are bounded to the queried Standard/MTO1 entities and these six exact technical IDs; empty results do not prove global absence. `ProductColors` (`EcoResProductColorEntity`) is keyed by `ColorId` and exposes only `ColorId`, so it does not expose a display name/description. `ProductColorV2` also returned no matching records; its metadata exposes technical ID and swatch fields, not localized labels. The bounded query of `ProductColorGroupLines` for the six IDs returned no rows. No existing color-group membership/shared group was verified.

## Verified target translation structures

- `ProductColorGroupLineTranslations` (`EcoResProductColorGroupLineTranslationEntity`) has key `(ProductColorGroupId, ProductColorId, LanguageId)` and fields `TranslatedColorName` and `TranslatedColorDescription`; it relates to `ProductColorGroupLine` by group ID and color ID.
- `ProductMasterColorTranslations` (`EcoResProductMasterColorTranslationEntity`) has key `(ProductMasterNumber, ProductMasterColorId, LanguageId)` and the same translated name/description fields; it relates to a product master color.
- Bounded MTO1 queries for only the six requested technical IDs returned no translation rows from either object. There is no verified existing shared color group or membership in the queried target.

**Recommended reusable mechanism:** prefer `ProductColorGroupLineTranslations` for the Swedish display labels if implementation preflight confirms all relevant products can use one shared color group and that group-line translations drive the intended display surface. This represents one shared translation per group/color/language instead of duplicating the same label per master. If products cannot share a suitable color group, do not silently fall back to per-master translations: route the mechanism choice for functional/manual review. `ProductMasterColorTranslations` is a verified alternative object, but its per-master key implies separate rows and is not the preferred shared design.

## Product-specific required color sets

These mappings attach approved technical colors to product masters; they do not change the shared color IDs or create product-specific copies of the shared color foundation.

| Product master | Required technical ID / Swedish display pairs |
|---|---|
| C0001 keyboard | `Black` / `Svart`; `White` / `Vit` |
| C0003 mouse | `Black` / `Svart`; `Blue` / `Blå`; `Green` / `Grön`; `Purple` / `Lila`; `Red` / `Röd` |
| D0010 active speaker | `Black` / `Svart`; `White` / `Vit` |

Product-specific variant combinations belong on each product master. The reusable six technical colors and any approved shared color-group translations belong to `MTO-PRD-COLOR-001`. The Color-only product dimension group and predefined-variant capability belong to `MTO-PRD-DIM-001` and must not be conflated with color values, groups, or translations.

## Reuse, idempotency, and implementation sequence

1. Immediately before a separately authorized write, verify Standard/MTO1 context.
2. Recheck only the six technical IDs in ProductColors/ProductColorV2, their relevant group-line memberships, the proposed shared group's definition, and translations for the approved language ID.
3. Reuse an exact compatible technical ID and shared group membership where present. If an ID is absent, any later authorized implementation may create it once. Do not duplicate values per product.
4. Check the exact group/color/language translation key before writing. Reuse an exact matching Swedish label if present; create only when absent and separately authorized. Conflicting IDs, group membership, language, or translation text require manual review, not overwrite.
5. Attach the required subsets to C0001, C0003, and D0010 using their product-specific master-color assignments; keep these assignments separate from shared technical color IDs.
6. Read back the six technical IDs, shared group membership, translation keys/labels, and each product's required subset. Verify exact Unicode and unchanged English technical IDs; reconcile all rows to the approved mappings and retain evidence.

## Failure and manual-review conditions

Route to manual review if the target company/host differs from Standard/MTO1; the color ID is already present with conflicting identity; a shared group cannot serve all three masters; the display mechanism is not confirmed; the approved language identifier is unavailable or unresolved; an existing translation conflicts with the approved Swedish label; target metadata cannot expose a required key/field; or post-write readback/idempotency/reconciliation fails. Do not infer missing color IDs or group memberships from names alone.

## Authority boundary

The six-color and translation design is resolved, with implementation-time validation required because none of the six IDs, relevant memberships, or translations was found in the bounded MTO1 queries and no shared group was verified. Implementation remains `NOT_STARTED`; execution authorization remains `false`. This specification creates no colors, groups, translations, products, or variants and authorizes no D365 write, transaction, scope/build-state change, or Azure DevOps update.
