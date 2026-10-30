# MTO-PRD-UOM-001 — Swedish Product Unit Foundation Specification

**Project:** MTO-Demo  
**Target:** implementation_target / MTO1  
**Scope:** IN_SCOPE  
**Design prerequisite:** RESOLVED  
**Implementation:** NOT_STARTED  
**Execution authorization:** NOT AUTHORIZED (`false`)

## Verified source evidence and target readiness

The existing Products v5 planning/evidence records carry the supplied USMF source summary for D0010: `ea` means each; `PL` means Pallets; inventory and purchase units are `ea`; sales unit is `PL`; the source relationship is `1 PL = 25 ea`. This source record is summarized as conversation evidence, not a persisted raw source export; it is lineage only, not target configuration authority.

Read-only target metadata confirmed `UnitsOfMeasure` (`UnitOfMeasureEntity`), keyed by `UnitSymbol`, exposes `UnitDescription`, `UnitClass`, `SystemUnitClass`, `BaseUnitClass`, `DecimalPrecision`, `IsBaseUnit`, and `IsSystemUnit`. The target `MTO1` query filtered only for `st` and `pall` returned no rows. Therefore both proposed units are **MISSING_PREREQUISITE** in the queried target entity. No unrelated units were enumerated.

Read-only target metadata confirmed `UnitOfMeasureConversions` (`UnitOfMeasureConversionEntity`), keyed by `(FromUnitSymbol, ToUnitSymbol)`, exposes `Factor`, `Numerator`, `Denominator`, offsets, and rounding. The read-only query restricted to conversions where either endpoint is `st` or `pall` returned no rows. Therefore the proposed target conversion is **MISSING_PREREQUISITE**. No units or conversions were created.

## Approved MTO localization design

Create/reuse only after a fresh implementation preflight confirms exact records and approved values:

| Target symbol | Intended meaning | Unit class | Decimal precision | Base/system treatment |
|---|---|---|---:|---|
| `st` | Swedish piece/each quantity unit; localized counterpart of source `ea` | Quantity | 0 proposed | `st` is the proposed base quantity unit for this localized product scenario; verify base/system flags and D365 constraints before any write. Do not mark as a system unit unless target design/readback explicitly requires it. |
| `pall` | Swedish pallet quantity unit; localized counterpart of source `PL` / Pallets | Quantity | 0 proposed | Non-base quantity unit related to `st`; verify base/system flags and D365 constraints before any write. Do not mark as a system unit unless target design/readback explicitly requires it. |

Zero decimal precision is the approved design default for these whole-quantity demo units. It is not a verified target setting; confirm D365 constraints before implementation. If the target requires another precision or base/system assignment, stop for manual review rather than silently changing the approved design.

### D0010 product-unit mapping

| D0010 role | Source lineage | Approved MTO target design |
|---|---|---|
| Inventory | `ea` (each) | `st` |
| Purchase | `ea` (each) | `st` |
| Sales | `PL` (Pallets) | `pall` |
| Conversion | Source `1 PL = 25 ea` | Proposed target `1 pall = 25 st` |

The target relationship is a deliberate Swedish demo localization, not a mechanical rename. Retain the source symbols, meanings, evidence reference, and factor 25 in implementation traceability. Configure the target relationship with explicit direction and factor 25 only after confirming the quantity-class units exist and the authorized implementation plan permits the write. Do not reinterpret, reverse, or silently transform the factor.

## Idempotency and safe implementation sequence

1. Read back only `st`, `pall`, and conversions whose endpoint is `st` or `pall` in MTO1.
2. If a target unit is absent, any later authorized implementation may create it once using this specification. If an exact compatible unit already exists, reuse it only after confirming symbol, description, class, precision, and flags. Do not overwrite or duplicate.
3. If an existing unit conflicts with this specification, route to manual review; do not mutate it automatically.
4. Check the exact `(pall, st)` relationship before any conversion write. Reuse an exact compatible factor-25 relationship if one exists; create only if absent and separately authorized. A conflicting factor, direction, offset, or rounding is a manual-review blocker, not an update instruction.
5. Re-read all affected unit and conversion records and reconcile exact keys, meanings, class, precision, flags, and conversion direction/factor. Record the source-to-target mapping and read trace in project evidence.

## Failure and manual-review conditions

Stop affected work and route to manual review if:

- unit symbols are absent from or conflict with the approved `st` / `pall` meanings;
- either unit is not compatible with class Quantity, or the target requires a precision/base/system flag that conflicts with the approved design;
- a conversion involving `st` or `pall` exists with a different direction, factor, offset, or rounding;
- D0010 inventory/purchase/sales unit assignments cannot be read back as `st` / `st` / `pall` after separately authorized implementation;
- source USMF lineage cannot be reconciled to `ea`, `PL` / Pallets, and source factor 25;
- target readback, idempotency, or evidence reconciliation fails.

## Validation and authority boundary

Read back exact target unit definitions and the `1 pall = 25 st` conversion after implementation, and reconcile them with D0010's source unit evidence. Keep product assignments separate: inventory `st`, purchase `st`, sales `pall`. Validate MTO1 legal-entity context and retain read evidence.

This specification records a design prerequisite only. `MTO-PRD-UOM-001` remains implementation `NOT_STARTED`; execution authorization remains `false`. No unit, product, product-unit assignment, or conversion is authorized or created by this document. D365 writes, transactions, scope changes, build-state progression, and Azure DevOps updates require their own separate authorization.
