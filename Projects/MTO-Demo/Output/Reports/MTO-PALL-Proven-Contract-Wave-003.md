# Pall foundation — new proven-contract wave 003

**Prepared only. No D365 or ADO mutations.**

## Proven unit execution evidence

Recovered the exact [successful st create and reconciliation](../../Output/Logs/MTO-ORCH026-ST-ATTEMPT2-EXECUTION.yaml): Standard/MTO1, UnitsOfMeasure, one request, one success, zero failures, one exact readback. Its seven submitted fields are retained; no metadata-only field is added. The historical file was read only and byte-hashed in the new evidence.

| Field | Successful st payload | New pall payload |
|---|---|---|
| UnitSymbol | st | pall |
| UnitDescription | Styck | pall |
| UnitClass | Quantity | Quantity |
| DecimalPrecision | 0 | 0 |
| IsBaseUnit | Yes | No |
| IsSystemUnit | No | No |
| SystemOfUnits | Metric | Metric — unchanged proven value |

`DescriptionLanguageId` was not submitted by the successful st create. Its historical and current readback is `sv`. The new wave supplies no language property in unit creation; it requires Swedish-default readback before translation.

## Translation evidence and separate record

Current Standard/MTO1 exact reads returned `(st,sv)` with `TranslatedDescription=Styck`. Discovery and metadata identify UnitOfMeasureTranslations, keys UnitSymbol/LanguageId and field TranslatedDescription. This is readable target contract evidence accepted for preparation by the current human instruction, not a claim of a demonstrated explicit translation POST or proven CREATE permission.

Separate stage 2 payload: `UnitSymbol=pall`, `LanguageId=en-US`, `TranslatedDescription=Pallets`. No D0010 conversion or global conversion is included.

## Immutable payload and canonical hash

- Wave: `MTO-PRD-UOM-001-PALL-FOUNDATION-003`.
- [Frozen two-record payload](../Evidence/Pall-Proven-Contract-20261107/frozen-wave.json).
- SHA256: `3096ceac60ec7eacae18fbe0852a4d105c483b351ceccfba0eeddeea0c9437dc`.
- Algorithm: UTF-8 compact JSON, recursively sorted object keys, preserved array order and Unicode; digest outside the frozen document.

## Fresh preflight

On 2026-11-07 the existing target session `26fd2c9c-7c5e-4f14-9e2a-84580d0403e4` returned zero exact-key rows for `pall` and `(pall,en-US)`. All reads used explicit MTO1 and returned DeepLinks to the Standard host with MTO1 context. Existing st still matches the successful seven-field pattern and reads description language sv.

[Contract, field comparison and preflight evidence](../Evidence/Pall-Proven-Contract-20261107/contract-and-preflight.json). Refresh identity/context and both absence reads after approval immediately before execution; freshness is not carried across turns.

## Exact pending approval and execution design

[New pending execution request](../Approvals/Products/MTO-PRD-UOM-001-PALL-003-execution-request.json). Current preparation instruction is not execution approval; original failed wave/approval remain preserved and cannot be retried.

Finanstant: **YES or NO** to one execution of the new wave and hash above on Standard/MTO1, maximum two one-record creates, using the existing authenticated MCP route?

Required order: fresh preflight → persist intent → pall create once → persist response and exact seven-field plus Swedish-default readback/reconciliation → only if exact, en-US translation create once → persist exact translation and final two-record reconciliation → checkpoint. Stop on any failure, uncertainty or persistence error. No retry, deletion, compensation or route substitution.

## Reusable lesson

When generic/MCP metadata conflicts with demonstrated deployed execution, prefer the smallest proven successful deployed contract and exact readback evidence. Do not add metadata-listed fields that have not been proven accepted by the deployed public endpoint. Distinguish proven create evidence from merely readable translation evidence and retain exact post-create gates.

The remaining-work inventory marks the new wave awaiting execution approval, not installed. Product release remains blocked by its other prerequisites. ADO and company-copy authority are unchanged. Color completion and all original rejected-wave evidence are untouched.

MTO_PRD_UOM_001_PALL_READY_FOR_EXECUTION_CONFIRMATION