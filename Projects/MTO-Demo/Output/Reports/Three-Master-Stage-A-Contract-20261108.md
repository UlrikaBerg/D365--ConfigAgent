# Three shared masters — Stage A contract reconciliation

**Return D: material product/variant preparation; no execution wave frozen.** Resume c75a8fe. Only C0001, C0003, D0010 and nine approved tuples; category remains optional post-release. No mutation/action approval request is issued.

## Eight-field candidate disposition — same contract for all three

| Supplied field | Classification | Evidence / limitation |
|---|---|---|
| ProductNumber | REQUIRED AND VERIFIED | Official required primary key; editable on create; exact approved IDs; max70 |
| ProductType | REQUIRED AND VERIFIED | Item, required in metadata and docs; approved role and enum |
| ProductSubType | REQUIRED AND VERIFIED | ProductMaster, required in docs although not flagged by generic metadata; explicitly supplied rather than default Product |
| ProductName | UNRESOLVED CONTRACT FIELD | Approved Swedish values and max60 verified; actual language binding unresolved |
| ProductDimensionGroupName | UNRESOLVED CONTRACT FIELD | MTO_COLOR is retained design, not a verified target reference or proved mandatory Stage A field; safe omission remains unproved |
| ProductColorGroupId | VERIFIED EXISTING REFERENCE | Fresh ProductColorGroups read confirms MTOCOLOR; distinct from MTO_COLOR |
| VariantConfigurationTechnology | OPTIONAL AND INTENTIONALLY SUPPLIED | PredefinedVariants; editable on create, exact approved model; conditional required/default behavior not independently certified |
| IsAutomaticVariantGenerationEnabled | OPTIONAL AND INTENTIONALLY SUPPLIED | No; saved source and approved nine-only design; not an invented default |

Microsoft documents Products V2 required identity fields ProductNumber, ProductType and ProductSubType. Exposed metadata flags only ProductType required. Therefore generic IsRequired flags do not establish a complete runtime minimum. All three candidates share the same dependencies; no one product is independently canary-ready ahead of the others.

## Material language finding

[Products V2 documentation](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/data-entities/entity-products-v2-productsv2) defines ProductName as **current-user-language dependent**, not a language-neutral Swedish base name. Retained same-session caller evidence reports en-us. No identity action, user-language change or browser business operation was invoked this turn. Submitting approved Swedish names through the eight-field payload without reconciling culture could put Swedish text into an English translation.

The exposed ProductTranslations route has required editable-on-create keys ProductNumber and LanguageId; ProductName max60 and Description max1000. This supports an explicit language-specific mapping design, not proof of POST/omission or Swedish language acceptance. Exact three-product sv/en-US reads returned no translations; missing masters make that expected, not language absence.

Retained names:

| Product | Approved Swedish | Preserved approved English |
|---|---|---|
| C0001 | Fellowmind ergonomiskt tangentbord | Microsoft Natural Keyboard Elite |
| C0003 | Fellowmind bågformad mus | Microsoft Arc Mouse |
| D0010 | Fellowmind aktiv högtalare | Active speaker |

ORCH041 preserves C0003 source Microsoft Arc™ Mouse separately and explicitly records the approved plain-spelling target transformation. This is not a newly invented transformation. Source English descriptions for C0001/C0003 are evidenced as available; none are written here. No Swedish description is invented. Language sv, sv-SE and en-US spelling cannot be silently interchanged or inferred from a preferred locale.

## Mandatory-dimension decision boundary

Neither MTO_COLOR nor MTOSTD is proved mandatory at shared-create by current metadata. Microsoft's product-dimension guidance requires at least one enabled dimension **to create a variant**, not a proof of the exact deployed shared-create omission behavior. ZeroMore relationships and absent IsRequired flags do not certify runtime optionality.

The user-conditioned alternative attempt—metadata first proves MTO_COLOR mandatory Stage A—was **not triggered**. No dimension search, alternate DMF attempt or source substitution was made. MTO_COLOR remains unverified; MTOSTD is not in the eight-field shared payload. Do not make MTOSTD, category, posting or tax a speculative Stage A dependency. Do not drop MTO_COLOR and claim a reduced payload verified without omission evidence.

**Precise remaining Stage A contract gate:** supported minimum-create behavior with the dimension assignment omitted or safely deferred, plus language-correct Swedish/English name binding. This is technical evidence, not another product-name/tax/account policy interview. No single verified contract yet permits freezing the three eight-field records.

## Existing A → B → C → D routes

| Stage | Current public route assessment | Retained gate |
|---|---|---|
| A shared masters | ProductsV2 / EcoResProductV2Entity; exact three-key collision read empty; editable identity/type/subtype/technology metadata verified | Minimum-create/dimension omission and name-language behavior |
| B shared variants | ProductVariantsV2; six-component natural key, master required, ProductVariantNumber editable on create | Masters must exist; MTO_COLOR and generated numbering/name behavior verified before freeze |
| C company release | ReleasedProductMastersV2; company/item key, ItemNumber and ProductNumber required/editable on create | Actual release create/default behavior, storage and allowable tax omission not certified |
| D released variants | ReleasedProductVariantsV2; company/master/dimension key, master/item required | Shared/released references and generated binding; InventDimId and ProductVariantNumber read-only, never copied |

Stage B discovery described an older AOT while metadata returned EcoResProductVariantV2Entity; both observations are retained, not silently reconciled. Discovery/public metadata establish candidate surfaces, not successful deployed create execution. Released product creation V2 was not assumed OData-writable or investigated. No required stage is proved unavailable; **no DMF investigation**.

Tax fields do not exist on Stage A ProductsV2. Stage C/D exposed tax fields are not marked required. No applicable exact tax value or safe omission is inferred; current MTO1 setup remains unchanged. No tax/posting value is supplied to Stage A, and no release payload is frozen.

## Exact nine tuples and canary design

[Nine local tuples](../Evidence/Work-Cycle-20261108/nine-variant-tuples-prep-005.json) preserve the committed2/5/2 color sets and four intentionally blank dimensions. No generated variant number, source RecId, InventDimId, description or display-name guess is supplied. No variant execution hash or approval is created.

Future canary readback design is C0001 first, then C0003/D0010 only if a later authorized first record reconciles: exactly one shared identity, all governed fields, cross-read master subtype/technology, explicit Swedish/English translation keys and no unexpected variants. Failed/uncertain response, wrong language, missing/duplicate identity or group mismatch stops the sequence. No retry, compensation or route substitution. This is a local verification design, not a request to execute.

## MTO-C-001 parallel technical progress

All15 unchanged fields reconcile to live CustomersV3 metadata and length limits; customer account9/20, organization30/160, address description36/60, street45/250 and email28/255. Current exact key read returned no row. Fresh same-session discovery/metadata/reads verify DOM, SEK,30D,TRANSFER,DAP,TRUCK,DOMC,SWE and DOM's DOMC default. Code presence is not commercial tax-use certification.

Generated identity readback explicitly captures PartyNumber, PartyRecordId, AddressLocationId and AddressRecordId from target, then reconciles customer-party-address links and all15 governed values. No guessed or copied IDs. Existing scoped sv language evidence is not CustomersV3 create proof. Generation/partial address behavior remains final customer contract limitation; keep candidate prepared but PARKED, no new customer hash, no repeated failed history search. Independent nine-tuple/reference work continued; party writes do not overtake products.

## Checkpoint and controls

[Field evidence](../Evidence/Work-Cycle-20261108/three-master-stage-contract-005.json) records current queries, references and stage limitations. Active inventory reflects the precise Stage A gate and completed customer field/reference work. Original eight-field and customer candidates, source lineage, historical specifications and excluded336 files are unchanged. MTOFIFO COMPLETE, D061 holds, other48 parked, D0010 conversion parked; ADO and Golden/copy state unchanged.

**Next dependency-ready action:** reconcile only the supported Stage A dimension-omission and explicit translation language contract. No category or broad dimension search, no new DMF architecture, no action/mutation call. Until that evidence exists, neither a three-master nor a one-master canary execution payload is verified enough to freeze.

Validation: **34/34 offline tests passed**, including field classifications, exact tuples, customer lengths/reference evidence and preserved governance/history checks. Changed JSON/JavaScript has no editor diagnostics. These tests validate recorded preparation consistency, not D365 POST behavior. No business mutation, action invocation, ADO call or DMF investigation occurred.