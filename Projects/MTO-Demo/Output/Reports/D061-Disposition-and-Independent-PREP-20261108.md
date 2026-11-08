# D061 dispositions and independent PREP checkpoint

## Policy dispositions recorded

The current explicit human instruction settles all four **preparation directions**, not implementation, commercial use or transactions. The authoritative [new disposition](../Approvals/D061-Preparation-Disposition-20261108.json) overlays the original [D061 recommendation record](Decision-Packs-061/decisions.json), which is retained unchanged as historical evidence.

| Decision | Current disposition | Hold retained |
|---|---|---|
| D061-R2R-BRIDGES | APPROVE | Exact selectors/fallbacks, group/site/default dimensions, posting applicability, reversal relationships and voucher readback/reconciliation design |
| D061-R2R-MANUFACTURING | APPROVE WITH HARD HOLD | Existing absorbed-cost account and governed valuation basis; no invented/copied/zero rate |
| D061-TAX-DOMESTIC-EU | APPROVE WITH TAX HOLD | Actual common-code membership/applicability; no product tax-field population or commercial tax use |
| D061-TAX-IMPORT-EXPORT-EXCEPTIONS | APPROVE WITH EXPLICIT HOLDS | Export commercial use and both insurance/pension vendors; IMG01 is import-goods validation only |

Approved direction retains receipt bridges 300:1419→1410 and 500:1440→1450; expenditure clearing4940 and observed4960/4950 subject combined reconciliation; group300/500 accrual2993 nomination rather than2450; delivered assets100/500 and invoiced issue500 to1450; temporary deliveryCOGS1419, finalCOGS4950 and revenue3000. No shared All selector or actual posting record changed.

Manufacturing's absorbed-cost/valuation hold **does not block C0001, C0003 or D0010**. Tax is a commercial-use hold, **not a stop to technical party preparation**. No repeat approval of these four directions is needed.

## Verified target and bounded reads

Parent verified the existing signed-in caller, explicit MTO1 legal entity, Standard host and same-session metadata/read context. Session: `8fea911f-5ca0-460f-8828-577ae8849d42`. No credentials, privileged-role claims or source personal data were persisted.

Fresh bounded reads returned no rows for:

- `Products` hierarchy;
- `Products` / `Datortillbehör`, `Ljud & högtalare` and possible `Products` root category;
- role bindings for `Products`;
- exact MTO1 customer `MTO-C-001`;
- a stored MTO1 CustomersV3 `LanguageId=sv` example.

The last result **does not establish that system language sv is absent**. The bounded system-language discovery exposed unrelated system entities, not a system-language registry. HCM LanguageCodes is not substituted. Existing source/reference environments were not accessed.

Full queries, contract fields and limitations: [new PREP evidence](../Evidence/Work-Cycle-20261108/D061-post-disposition-prep-003.json).

## Independent product prerequisite

The category foundation can be prepared independently of transactions, manufacturing, product existence and parked dimension/storage issues. Retained direction is `Products`, Swedish presentation `Produkter`, and the two categories `Datortillbehör` / `Ljud & högtalare`; future assignments remain C0001/C0003 and D0010 respectively.

Live metadata narrows required hierarchy/category keys and target-owned category IDs. Three minimum-field local candidates are captured, **not frozen as a wave**. It does not establish whether creating the hierarchy generates a root, how omitted parents behave, or whether a role/localized presentation is required for this exact generic hierarchy. No Sales/Commodity/Commerce role, root node, default or translation route was selected from examples. The historical category direction's reviewer provenance is unverified; a future exact-wave approval must bind the final reconciled content, not silently promote an old candidate.

Shared masters/variants depend on category and dimension prerequisites. No dependent product wave can be made ready by skipping those gates. Release tax blanks and empty group defaults are not evidence of safe omission or legal tax treatment. The current product slice remains only three masters and nine variants; other48 and D0010 conversion stay parked. MTOSTD/MTO_COLOR were not reinvestigated.

## Parallel MTO-C-001 technical PREP

The 15-field payload remains unchanged. The Microsoft Customers V3 documentation establishes five organization-create fields: customer account, party type, customer group, sales currency and organization name. All are supplied. It also requires country when an address description is supplied; SWE is supplied. Generic metadata flags only two of these fields required, illustrating why metadata alone is insufficient.

Deployed metadata now establishes:

- key: company + customer account;
- `PartyNumber`: read-only with `IsEditableOnCreate=true`;
- target-owned `PartyRecordId` and `AddressRecordId`;
- `AddressLocationId`: public string field;
- exactly-one CDSParty relationship by PartyNumber;
- `LanguageId`: string, without an exposed system-language relationship.

These constraints do **not** prove generation of an omitted party/location identifier or acceptance of the candidate's partial synthetic address on this deployed create route. A documented general entity capability is not evidence of the current user's effective write permission; no mutation permission probe was used.

JPY and OPEX-INS are the two historical parent rows. Neither is referenced by the customer using SEK/DOM. Whole-parent completion is therefore not a demonstrated dependency of this separately narrowed candidate; the original parent wave is not marked complete or rewritten. Prior reference facts remain dated and must be refreshed before a future freeze/execution preflight.

Exact readback design now includes all15 governed customer values plus target-owned party/address keys and relationship reconciliation, with stop/no-retry/no-compensation controls.

## R2R reconciliation preparation

The approved account relationships were reconciled to saved ORCH052 observations, not described as installed changes. The new evidence specifies an exact-selector/fallback/site/default-dimension read plan and receipt/invoice plus delivery/invoice reversal checks. Voucher readback design requires exact document/voucher identifiers, accounts, dimensions, currencies, debit/credit, offsets, balance and combined-clearing reconciliation. No voucher identifiers, amounts, tests or results were fabricated. The transaction hold remains; this design authorizes no voucher operation.

## Return boundary D — deployed contract evidence limitation

Neither an independent category wave nor the first customer wave is ready for separate execution approval. The remaining blocker is **supported deployed contract evidence**, not another D061 business-direction decision:

1. Category: hierarchy/root generation, parent omission and required role/presentation behavior for the exact selected design.
2. Customer: direct-create company binding, omitted party/location generation, partial-address behavior and actual system-language sv acceptance.

The current bounded data metadata/reads and official documentation do not certify these runtime behaviors. No code/contract export or known successful matching deployed create/readback was available in the reviewed evidence. No new connector, browser business execution, DMF submission or mutation test is authorized to bridge that gap. Further dependent payload freezing would guess unresolved runtime behavior, so this bounded continuation stops at D.

**Exact next action:** resume from a supported read-only deployed contract/validation artifact for these specific entity behaviors; then refresh exact keys/references and freeze the smallest separate-approval wave. Do not reopen D061 directions or broaden tax/manufacturing scope.

## Controls and inventory

[Remaining-work inventory](../Evidence/Remaining-Work/current-inventory.json) revision16 selects the independent category prerequisite, retains MTO-C-001 parallel technical preparation, and replaces current D061 unresolved-review status with approved-direction/held-implementation status. Original recommendation and execution histories are untouched. Golden MTO1 remains NOT_PASSED.

SOURCE READS/WRITES=0; TARGET BUSINESS WRITES=0; MUTATION PROBES=0; ADO CALLS=0; TRANSACTIONS=0; IMPORTS/DMF SUBMISSIONS/EXPORTS=0. No unrelated historical files were reconciled or staged.

Offline validation: **25/25 tests passed** across D061 dispositions, remaining-work inventory, MTOFIFO acceptance/partial/wave history and pall contract tests. Changed JSON/JavaScript files have no editor diagnostics; the task-scoped diff passes whitespace validation. These tests validate local governance/evidence consistency, not D365 creation behavior or commercial readiness.

Technical references, not project-scope/approval or deployed-behavior authority:

- [Customers V3 entity](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/data-entities/entity-customers-v3-customerv3).
- [Create a hierarchy of product classification](https://learn.microsoft.com/dynamics365/supply-chain/pim/tasks/create-hierarchy-product-classification): hierarchy creation, node creation and type association are separate steps; its Commodity example is not adopted as MTO's role.