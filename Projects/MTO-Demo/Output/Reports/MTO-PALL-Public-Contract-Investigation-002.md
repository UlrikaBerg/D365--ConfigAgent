# Pall foundation — deployed public contract investigation

**MTO_PRD_UOM_001_PALL_BLOCKED_DEPLOYED_PUBLIC_CSDL_UNAVAILABLE**

## DEPLOYED UNIT CONTRACT

Current Standard/MTO1 MCP metadata identifies `UnitsOfMeasure`, key `UnitSymbol`, and the six proposed fields. It also still exposes `DescriptionLanguageId`, which the prior actual POST rejected as nonexistent on `Microsoft.Dynamics.DataEntities.UnitOfMeasure`. Therefore this metadata cannot certify the public POST contract.

No deployed public CSDL was obtained from the read-only service metadata attempts. Web extraction failed; the standalone HTTP command yielded no observable HTTP result; integrated-browser navigation timed out and its snapshot was unavailable. These failures do not prove a particular authentication or permission cause. No new authentication or token access was performed.

## DEFAULT SWEDISH DESCRIPTION

Current exact-key reads returned `st` with `UnitDescription=Styck`, Quantity, precision 0, base Yes and system No. Its `sv` translation also reads `Styck`. This verifies current query-visible Swedish data, not public create/default-language semantics. The business value for pall remains `UnitDescription=pall`. `DescriptionLanguageId` must not be supplied in a new unit create.

## DEPLOYED TRANSLATION CONTRACT

MCP metadata identifies `UnitOfMeasureTranslations`, composite keys `UnitSymbol` and `LanguageId`, and `TranslatedDescription`. Maximum lengths are 10, 7 and 60 respectively. Current Swedish `st` translation reads successfully. The deployed public translation type and its create contract remain unverified because CSDL was unavailable.

## CORRECTED PAYLOAD

Business design only, **not frozen for execution**:

| Record | Confirmed values |
|---|---|
| Unit | `UnitSymbol=pall`; `UnitDescription=pall`; `UnitClass=Quantity`; `DecimalPrecision=0`; `IsBaseUnit=No`; `IsSystemUnit=No` |
| English translation | `UnitSymbol=pall`; `LanguageId=en-US`; `TranslatedDescription=Pallets` |

No unit-create language field. No D0010 conversion. No replacement of the original rejected wave or consumed approval.

## NEW CANONICAL HASH

Not issued. The conditional contract-evidence gate did not pass, so no new executable wave was created or hashed. Original canonical hash `35418d26b4768aa9b3a12f0c20ad74c2a6da4ae53e1ab2351a2655c761534691` is preserved and is not retry authority.

## FRESH PREFLIGHT

This investigation performed bounded exact-key reads in explicit MTO1 context. `pall` unit: zero rows. `(pall,en-US)` translation: zero rows. Returned DeepLinks identify the Standard target host and MTO1. These are current absence observations, not a durable freshness certification. Repeat both reads immediately before any future separately approved execution.

## FINAL APPROVAL REQUEST

**No execution approval requested while the deployed public contract remains unresolved.** Minimum next evidence: the two deployed public CSDL types, their EntitySet bindings, keys and property types, obtained through an authorized existing read interface; resolve default-description language semantics if CSDL does not establish them.

After that evidence passes, freeze a new two-record wave and hash, then obtain a new exact approval. Execution must create the unit once, persist exact field readback, then create the translation only after the unit is verified. Stop on failure or uncertainty without retries, compensation or route substitution.

No D365 mutations, source reads, ADO calls or edits to the excluded historical files occurred in this investigation. Color completion, READ_ONLY infrastructure and original rejection artifacts were not changed. The remaining inventory's existing rejected-wave blocker remains valid; no readiness or approval state was advanced.

Evidence: [pall public contract investigation](../Evidence/Release-Advance-20261106/pall-public-contract-investigation-002.json).