# Stage A — two final contract questions

## 1. Name-language binding narrowed, exact deployed sequence not yet proved

Fresh read-only Standard/MTO1 SystemUsers evidence returns `UserInfo_language=en-us`; the separate `Language` field is blank. ProductsV2.ProductName remains current-user-language dependent, not a neutral Swedish base name.

The exposed ProductTranslations route uses explicit ProductNumber/LanguageId keys. The safe **mapping design** is Swedish intended values on a verified Swedish key and preserved English values on an explicit English key. With an English-bound master create, Swedish text must not be placed in its English-language name slot. If that create produces an English translation, read/reconcile it instead of blindly creating a duplicate. No session culture change, translation overwrite, language substitution or new description is proposed.

No matching successful deployed create plus Swedish/English translation readback was found in the bounded existing evidence. One bounded bilingual-master read also returned no row. This does not mean sv is absent or ProductTranslations cannot create records; it means exact deployed acceptance remains unproved.

## 2. Dimension timing — neither A, B nor C can be certified

| Field | Mandatory at shared creation (A) | Optional then assign later (B) | Proven default (C) |
|---|---|---|---|
| ProductDimensionGroupName | Not proved | Not proved | Not proved |
| StorageDimensionGroupName | Not proved | Not proved | Not proved |

Both fields remain unflagged as required in public metadata. No blank-group shared-master example or matching omitted-field create/readback was found in the bounded evidence. None of those facts establishes mandatory runtime validation, safe omission or defaults.

Microsoft's UI procedure selects a product dimension group before initial OK, then adds storage/tracking groups afterward. This is useful staging guidance—not certification of the deployed ProductsV2 route. It must not silently make MTO_COLOR mandatory or certify MTOSTD omission.

**MTO_COLOR and MTOSTD remain UNVERIFIED — BOUNDED TECHNICAL BLOCKER, not missing.** No broad definition searches were reopened; neither is selected as a proved final Stage A mandatory group.

## Freeze decision

**Stage A is not ready to freeze.** The requested omission branch depends on proving both groups optional; the mandatory branch depends on identifying a proved mandatory group. Neither condition is satisfied. A hash for a guessed payload would not resolve this evidence gap. No three-master or canary execution payload/hash or approval request was created.

The three approved products, Swedish names and source English lineage remain unchanged. Nine variant tuples remain unfrozen; MTO-C-001 remains parked on its prior generation contract with no repeat history search or changed candidate. Category remains optional; other48 and D0010 conversion remain parked.

**Smallest next evidence needed:** read-only deployed ProductsV2 validation/default logic or matching successful payload/record history demonstrating omission/deferred assignment, plus exact ProductTranslations language acceptance/readback. Current public metadata, documentation and saved evidence cannot substitute for it. Do not repeat broad searches or use mutation probes to establish that proof.

[Bounded evidence and exact queries](../Evidence/Work-Cycle-20261108/stage-A-final-two-questions-006.json). No D365/ADO writes, action invocations, source live reads, DMF or browser business execution occurred. A read-only JOIN was corrected once after a parser rejection; that is recorded, not hidden or treated as business execution.

Validation: **18/18 focused offline tests passed**, with no editor diagnostics in changed JSON/JavaScript and no scoped whitespace errors. Tests cover evidence consistency, parked dependencies and unchanged customer-candidate bytes; they do not prove D365 create/translation acceptance.