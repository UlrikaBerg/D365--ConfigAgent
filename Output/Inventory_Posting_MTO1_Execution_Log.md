# Inventory posting setup — MTO1 execution log

## Current status — 2026-10-26

The user confirmed transaction combinations are active and the earlier account-lookup blocker should be resolved. The latest verified posting evidence shows Inventory is already **26/26 complete**; no Inventory posting blocker remains and no duplicate rules were created in this continuation. The current combined workbook status is **350/358 matched**. The eight unresolved rows are Sales-only (four tax/customer selectors and four source posting types without corresponding MTO1 options), not Inventory. No transactions or UAT were performed.

## Sales prepayment posting validation — 2026-10-25

The user confirmed that the target sales-tax setup is intentional and instructed leaving sales-tax-scoped posting rules unchanged. The user requested the prepayment rule and confirmed the Sales category was created.

- In the authenticated MTO1 `InventPosting` UI (Sales order > Customer prepayment), the existing All / Account All → **2420** rule was verified and not duplicated.
- Used the Category relation lookup, selected the created child category **Prepayments** under **Sales Category**, and selected main account **2420 — Advances from customers** through the visible account lookup.
- Saved the new Category / Prepayments / Account All → **2420** rule. F&O reported **Record saved successfully**.
- Full browser reload and readback confirmed both Customer prepayment rules persist: All / All → 2420 and Category / Prepayments / All → 2420. No other Sales rows were changed.
- Sales-tax-group rows were left untouched per the user’s direction. In particular, no source-to-target tax-group remapping was applied. The four source posting types without direct MTO1 options also remain untouched.
- Updated workbook match count: **350/358**; Sales **15/23**. Eight Sales rows remain out of scope for this change: four tax/customer-group-scoped rows and four unsupported source posting types. No transactions or UAT were performed.

## Procurement category revalidation — 2026-10-25

The previous category-blocker status below is superseded by live MTO1 category and posting-grid checks. No procurement expense posting rules needed to be written in this continuation because the target already contains matching rules.

- The MTO1 `ProcurementProductCategories` entity now returns **261** rows in hierarchy `Procurment` (the hierarchy label is spelled that way in the live record).
- The 262 procurement Expense rows in the workbook contain 259 distinct nonblank `PRODUCTCATEGORYNAME` values. Exact string comparison confirms **all 259** have a matching category in MTO1's `Procurment` hierarchy; the other two hierarchy rows are the root categories `Procurement` and `Vendor invoice`.
- All **255 distinct main accounts** used by these expense rows exist in the live MTO1 BAS chart.
- The three workbook Expense rows with no category name are explicit non-category selectors, not blocked rows: Excel row 24 is item code All/account 4000; row 284 is item group 400/account 4000; row 285 is item group 600/account 4200. All three target rules match exactly.
- The source Expense rows have blank sales-tax group, vendor account, and vendor group selectors. This does not add selector values beyond the Category relation.
- Authenticated MTO1 Posting UI readback: Purchase order > Purchase expenditure for expense has **262 records** (grid row indices 2–263): 259 Category/All rules plus the 3 non-category rules above. Every row's item code/relation, category relation, account code/relation, tax-group selector, and main account was normalized and compared against the 262 workbook rows; row count and mapping fingerprint matched exactly. **0 writes, duplicates, or changes** were made in this revalidation.

### Updated overall workbook status

- Procurement is now **284/284** verified (22 standard rules previously saved and 262 expense rules just independently matched live).
- Combined with the previously verified Inventory 26/26, Procurement 284/284, Production 16/16, and Standard cost variance 9/9, plus Sales 15/23, the current total is **350/358 matched**. Eight Sales rows remain: four sales-tax/customer-group-scoped rows left unchanged per the user’s instruction and four unsupported source posting types. The Sales category hierarchy blocker is closed. Procurement's prior 262-row category blocker is also closed.

## Sales remaining-row recheck — 2026-10-25

Authenticated MTO1 Sales order posting form was rechecked after the Procurement review. The later Sales prepayment validation above adds the category-scoped prepayment rule; this earlier recheck is retained as point-in-time evidence.

- The source `Revenue` / Item All / Account All / no tax group rule for `3000` is present in the live target grid and matches.
- At this recheck, the source `SalesAdvance` / Item All / Account All rule for `2420` was present and matched. The second `Advanced invoice` category rule was still pending; it was later configured as Category / Prepayments / Account All → 2420 as recorded above.
- Source tax-group codes `DOM-CU`, `EU-CU`, and `FOR-CU` are not target codes. Target candidates by description are `DOMC`, `EUC`, and `EXC`, but their tax-group membership codes differ: source groups use `DOM_EXT`/`DOM_H`/`DOM_L`/`DOM_M`, multiple `EU-*` codes, and `EX-*`/`FOR-*`; target groups use `DOM00`–`DOM03`, `EUG/EUS*`, and `EXG/EXS*`. These are not proven equivalent; no remap was applied.
- The row scoped to item group 100 plus `DOM-CU` also depends on validating source customer group `Dom` against target group `DOM`; no group remap was assumed.
- `CreditNote_IT`, `SalesForFree_IT`, `RevRecDeferredRevenue`, and `RevRecDeferredCostOfGoodsSold` still have no corresponding posting-type radio options in MTO1. They were not substituted with other posting types.
- At the time of this recheck, **9 Sales source rows were unresolved** (4 tax/customer selectors, 1 Sales category hierarchy, 4 unsupported posting types). The later prepayment validation resolves the category row, bringing the current status to **350/358 matched**. No transactions were performed.

## Prior status snapshot — authenticated browser continuation, 2026-10-24 (superseded by 2026-10-25 checks)

### Verified scope and outcome

- Live host verified: https://fment-standard-temp.operations.eu.dynamics.com/; current company **MTO1**.
- All five approved PostingPosting workbooks were read-only parsed; total **358 source rows**. No source workbook was changed.
- At that time, **87/358 source rules matched**. The 2026-10-25 live-grid recheck later confirmed the 262 procurement expense rules already matched, raising the current total to 349/358. No procurement writes were needed in the recheck; no conflicts were overwritten, no deletes or financial transactions were performed.
- Inventory **26/26** complete; Production **16/16** and Standard cost variance **9/9** complete; Procurement standard posting rules **22/22** complete; Sales standard posting rules **14/14** complete.
- At that time, 271 source rows were unresolved. Procurement's 262 expense categories are no longer blocked; only the nine Sales rows remain unresolved according to current evidence.

| Workbook domain | Source rows | Matching saved | Created in browser continuation | Existing identical | Remaining / status |
|---|---:|---:|---:|---:|---|
| Inventory | 26 | 26 | 23 | 3 | 0 — complete; prior full-reload evidence below |
| Procurement | 284 | 22 | 19 | 3 | Historical remainder 262; later verified as exact matches in MTO1 |
| Production | 16 | 16 | 0 | 16 | 0 — matching rules already persisted and reloaded |
| Sales | 23 | 14 | 11 | 3 | 9 unresolved: 4 unsupported source types, 4 tax/customer-group selectors, 1 missing sales category hierarchy |
| Standard cost variance | 9 | 9 | 0 | 9 | 0 — matching rules already persisted and reloaded |
| **Prior total** | **358** | **87** | **53** | **34** | **271 at 2026-10-24** |

### Historical Procurement expense-category dependency (resolved 2026-10-25)

- The 262 remaining rows use source `Expense`, populated `PRODUCTCATEGORYNAME`, and main-account values. They require **Purchase expenditure for expense** with Item code **Category** and the exact category relation.
- Inspected the live category picker in MTO1. It returned a Procurement category hierarchy containing only **Procurement (New category) > Vendor invoice (New category)**. A search for a sample source category beginning `1020` did not return that source category.
- At the time of this earlier UI inspection, the category picker appeared to expose only the two hierarchy roots. The 2026-10-25 entity and posting-grid recheck supersedes that observation: all 259 nonblank source category names exist in MTO1 and all 262 expense posting rows already match.
- No category hierarchy, category master, or product data was created by this agent.

### Sales selectors and unsupported source values

- The source has 4 tax-scoped revenue rows. It uses tax-group IDs `DOM-CU`, `EU-CU`, and `FOR-CU`; the live tax-group lookup showed `DOMC` (domestic customers), `EUC` (EU customers), and `EXC` (export customers), among other values. Exact source IDs were not available in the lookup. Similar descriptions suggest possible mappings, but **no remapping was applied** because the tax group controls tax accounting. The remaining revenue row also specifies customer group `Dom`; that relation was not validated.
- The SalesAdvance row scoped to Category `Advanced invoice` could not be selected. F&O displayed: “A Sales category hierarchy must be set up for the system before you can select a category.” No hierarchy or category was created.
- Four source posting types have no direct corresponding radio option in the live Sales order tab: `CreditNote_IT`, `SalesForFree_IT`, `RevRecDeferredRevenue`, and `RevRecDeferredCostOfGoodsSold`. They were not silently mapped to another posting type.
- No draft from these inspections was saved. After a full browser reload, the page returned to MTO1 / Sales order / Cost of units, delivered with **no lookup dialog and no unsaved draft**.

### Controls and evidence

- Procurement and Sales writes used the authenticated visible F&O browser controls, the account segmented lookup, explicit Save, and the success message **Record saved successfully**. Each new rule was read back from its posting grid with its selectors and main account. Existing identical source rules were skipped. Inventory, Production, and Standard cost variance have full-reload read-back evidence in the sections below.
- F&O posting-profile setup remains configuration evidence only. No receipt, invoice, shipment, production, inventory, tax, or journal transaction was posted; accounting behavior/UAT is **not tested**.
- Remaining decisions apply to Sales only: confirm sales tax group remapping, validate customer group `Dom`, establish the Sales category hierarchy/category, and determine intended handling for the four localization/revenue-recognition source types. Procurement's category blocker is closed.

## Production and Standard cost variance focused continuation — 2026-10-23 (historical evidence)

Approved scope is **Production 16 + Standard cost variance 9 = 25 source rows only**. Inventory is complete below and will not be redone. Procurement and Sales are not assessed in this focused continuation. Browser-only work on shared page `37ccd455-1184-479c-a7d9-03ed464718da`; live URL and company button independently confirm `fment-standard-temp.operations.eu.dynamics.com`, **MTO1**.

- Both source workbooks reread read-only with Python/openpyxl; exact row counts and SHA-256 match the prior extraction below.
- Unexpected saved rows already visible when taking over: Rounding variance All / All → 4940 and Group 500 / All → 3740. After full reload, Production Estimated cost of materials consumed All → 1449 is also persisted. Prior broad run may have saved setup despite returning no output. **Do not duplicate or claim these as new creations in this continuation.**
- Production complete: **16/16 source rules already persisted and matching**, independently verified with a full browser reload for each of eight posting types. **0 created, 16 identical skipped, 0 conflicts, 0 blocked** in this focused continuation. Actual consumed-material Group 300/500/700 accounts and their WIP offsets were checked separately, as were manufactured-cost Group 100 and its WIP offset.
- Standard cost variance complete: **9/9 source rules already persisted and matching** across eight posting types. **0 created, 9 identical skipped, 0 conflicts, 0 blocked** in this focused continuation.
- Mapping guidance: Microsoft Learn Production postings and Standard cost variance posting; estimated and actual WIP offsets are separate posting types. Cost-code semantics require explicit UI inspection before declaring variance selectors matching.

### Final result — 25/25 COMPLETE, persisted setup verified

| Domain | Source rows | Persisted matching / skipped | Created this continuation | Conflicts | Blocked |
|---|---:|---:|---:|---:|---:|
| Production | 16 | 16 | 0 | 0 | 0 |
| Standard cost variance | 9 | 9 | 0 | 0 | 0 |
| **Focused total** | **25** | **25** | **0** | **0** | **0** |

All 25 were already saved before this focused continuation; prior-run creation attribution cannot be reconstructed from the absent output and is not fabricated. No duplicate creation was needed. This result supersedes historical Production/Variance blocked or pending counts below, without asserting current Procurement or Sales status.

**Verification method:** for each of the 16 posting types, full browser reload → domain tab → exact posting-type radio → wait for UI network idle → read checked radio and visible grid input values from the DOM. No private APIs, hidden application state, MCP, or OData used. Production grid was `GridProd_3_0_grid`, item selectors `InventLedger_ItemCodeProd` / `ctrlProdItemRel`, account `Prod_AccountNum`. Variance grid was `GridVariance_3_0_grid`, item selectors `ctrlVarianceItemCode` / `ctrlVarianceItemRel`, cost selectors `ctrlVarianceCostGroupCode` / `ctrlVarianceCostGroupRelation`, account `Variance_AccountNum`. DOM row counts (including header) matched the complete visible sets: Production 2/2/2/2/5/5/3/3; Variance 2/2/2/2/2/2/2/3. Maximum four data rows per type; no truncation observed.

**Cost selector decision:** all nine source rows have blank `COSTGROUPID` and `COSTGROUPTYPE=Undefined`, meaning no specified cost group or cost-group type. UI column help was inspected: Cost code Table restricts to a specific cost group, Group restricts to a cost-group type, and All applies to all cost codes with no relation. All nine persisted rows display **Cost code All, blank Cost relation**. No cost-group type named Undefined was selected or invented. The Group 500 rounding exception is an **item-group** restriction, not a cost-group restriction.

### Final Production rule inventory

All rows below were persisted matches; unchanged. All item relations are blank for Item code All. Source `ITEMNUMBER` is blank throughout.

| Source row | Source posting type | Verified UI posting type | Item code | Item relation | Main account |
|---|---|---|---|---|---:|
| 1 | Picklist | Estimated cost of materials consumed | All | — | 1449 |
| 2 | PicklistOffsetAccount | Estimated cost of materials consumed, WIP | All | — | 1440 |
| 3 | ReportFinished | Estimated manufactured cost | All | — | 1440 |
| 4 | ReportFinishedOffsetAccount | Estimated manufactured cost, WIP | All | — | 1440 |
| 5 | Issue | Cost of materials consumed | All | — | 1449 |
| 6 | Issue | Cost of materials consumed | Group | 300 | 1410 |
| 7 | Issue | Cost of materials consumed | Group | 500 | 1450 |
| 8 | Issue | Cost of materials consumed | Group | 700 | 1420 |
| 9 | IssueOffsetAccount | Cost of materials consumed, WIP | All | — | 1449 |
| 10 | IssueOffsetAccount | Cost of materials consumed, WIP | Group | 300 | 1419 |
| 11 | IssueOffsetAccount | Cost of materials consumed, WIP | Group | 500 | 1459 |
| 12 | IssueOffsetAccount | Cost of materials consumed, WIP | Group | 700 | 1429 |
| 13 | Receipt | Manufactured cost | All | — | 1440 |
| 14 | Receipt | Manufactured cost | Group | 100 | 1450 |
| 15 | ReceiptOffsetAccount | Manufactured cost, WIP | All | — | 1440 |
| 16 | ReceiptOffsetAccount | Manufactured cost, WIP | Group | 100 | 1459 |

### Final Standard cost variance rule inventory

All rows below were persisted matches; unchanged. Cost code **All**, blank Cost relation on every row. Source `ITEMNUMBER` and `COSTGROUPID` are blank, `COSTGROUPTYPE=Undefined` throughout.

| Source row | Source posting type | Verified UI posting type | Item code | Item relation | Main account |
|---|---|---|---|---|---:|
| 1 | PurchPurchasePriceVariance | Purchase price variance | All | — | 4940 |
| 2 | InventCostRevaluation | Inventory cost revaluation | All | — | 4940 |
| 3 | InventCostChangeVariance | Cost change variance | All | — | 4940 |
| 4 | ProdLotSizeVariance | Production lot size variance | All | — | 4940 |
| 5 | ProdProductionPriceVariance | Production price variance | All | — | 4940 |
| 6 | ProdQuantityVariance | Production quantity variance | All | — | 4940 |
| 7 | ProdSubstitutionVariance | Production substitution variance | All | — | 4940 |
| 8 | InventRoundingVariance | Rounding variance | All | — | 4940 |
| 9 | InventRoundingVariance | Rounding variance | Group | 500 | 3740 |

### Controls, evidence limits, and handoff

- Source hashes unchanged: Production `64b8987be09a6b970e8e69f3805ab4bfb9e7a8012e800d3964fb021de7c41174`; Variance `9252a534846cff906f9f9ad9e6d0c987c543260d0a4ebd24f9464fa2b276b28e`.
- All source keys and proposed accounts match persisted records, with no extra rows in the assessed type grids. No writes or Save calls were needed in this focused continuation; therefore no new save-success event is claimed. No account lookup was needed because no source key was missing. Main-account master status/eligibility was not independently retested.
- No existing rules overwritten, no deletes, prerequisite masters, transactions, workflows, or security changes. No unsaved drafts or lookup popups created. Inventory was not opened or redone. Its previously documented 26/26 result is carried forward only.
- Final page: requested host and MTO1, Posting → Production → Manufactured cost, WIP; saved rows Group 100 → 1459 and All → 1440, read mode. Environment banner **Required batch job not running** was visible; unrelated batch setup was not changed.
- This validates posting-rule persistence and source alignment, **not transactional accounting/UAT**. Production ledger-posting parameters, item models, standard costs, and transaction behavior were outside this 25-row task.
- Official references reviewed: [Production postings](https://learn.microsoft.com/dynamics365/finance/general-ledger/production-posting) and [Standard cost variance posting](https://learn.microsoft.com/dynamics365/finance/general-ledger/standard-cost-variance-posting). Documentation examples did not replace approved source account choices.

## Authenticated browser continuation — 2026-10-23 (current)

This section supersedes historical interface blockers and zero-create totals below. Approved scope: all five workbooks, 358 rows. UI-only execution on shared browser page `37ccd455-1184-479c-a7d9-03ed464718da`; verified host `fment-standard-temp.operations.eu.dynamics.com`, company **MTO1**, Posting form. No private application APIs or Dynamics MCP calls used in this continuation.

### Inventory COMPLETE — 26/26 source rules persisted and matching

- Three original identical Issue rules retained: All → 1410, Group 100 → 1450, Group 300 → 1410.
- Parent-created Issue / Group 500 → 1450 independently confirmed at start; retained, not claimed as created in this continuation.
- **22 rules created in this continuation**, each with real main-account lookup selection and **Record saved successfully**, then full browser reload and persisted row verification for each posting type.
- Issue: added Group 700 → 1420; full reload confirmed all five source rows.
- Loss: created All → 4910; Group 100 → 4950; 300 → 4910; 500 → 4950; 700 → 4920. Full reload confirmed all five.
- Receipt: created All → 1410; Group 100 → 1450; 300 → 1410; 500 → 1450; 700 → 1420. Full reload confirmed all five.
- Profit: created All → 4910; Group 100 → 4950; 300 → 4910; 500 → 4950; 700 → 4920. Full reload confirmed all five.
- InterUnitPayable and InterUnitReceivable: created Group 100 → 4950; 300 → 4910; 500 → 4950 for each. Full reload confirmed each set of three.
- Initial Group 700 Save/reload raced before save confirmation and did not persist. Fresh comparison found it missing; recreated once, awaited success, and reloaded. **Count is one persisted creation**, not two. All subsequent saves explicitly awaited the success alert before reload.
- No conflicting Inventory keys observed. No existing records edited, no deletes, no transactions posted. No unsaved Inventory draft remains.
- All five source workbooks independently reread with openpyxl, read-only. Procurement 284, Production 16, Sales 23, Variance 9 remain in scope and pending continuation below.

### Browser technique / evidence

New draft appears at top. Item code may already be a combobox in edit mode, or a textbox until focused. Select Group from visible dropdown; enter source relation, allowing D365 validation. Main account uses visible segmented lookup: fill floating MainAccount search, select exact Value result, wait for popup hidden, Save, wait for success. Do not click the lookup result a second time during asynchronous dismissal (can open account details). Read-mode full reload proves persistence, not transient draft values.

## Latest continuation — ALL FIVE workbooks, after MCP restart (2026-10-23)

**Current result: NOT CONFIGURED. 0 new rules persisted; 3 identical existing rules verified and skipped; 27 confirmed-missing rules blocked; 328 rows not individually compared. Total: 358.**

This section supersedes the Inventory-only scope and obsolete discovery-schema blocker in the historical run below. All five workbooks are approved and in scope; none is delegated elsewhere in this continuation. Source extraction is working, not blocked.

### Counts and classification

| Domain | Source rows read | Newly persisted | Identical verified | Confirmed missing, blocked | Not individually compared |
|---|---:|---:|---:|---:|---:|
| Inventory | 26 | 0 | 3 | 23 | 0 |
| Procurement | 284 | 0 | 0 | 1 | 283 |
| Production | 16 | 0 | 0 | 1 | 15 |
| Sales | 23 | 0 | 0 | 1 | 22 |
| Standard cost variance | 9 | 0 | 0 | 1 | 8 |
| **Total** | **358** | **0** | **3** | **27** | **328** |

- Inventory's complete 26-key assessment below is retained; the three Issue rules were freshly reconfirmed after restart and after draft cleanup. The other 21 missing Inventory keys were not re-enumerated in this restart; their missing status is carried forward from the prior inspection.
- The four additional confirmed-missing keys are the All/default rules for Sales PackingSlip → 1410, Procurement PackingSlip → 1440, Production Picklist → 1449, and Variance PurchPurchasePriceVariance → 4940. Each corresponding initial posting-type grid was empty before drafting and again after closing/reopening.
- **355 rows remain unresolved overall: 27 confirmed missing + 328 not individually compared.** The shared account-selection blocker stops creation across all five tabs. The 328 must not be described as confirmed missing, identical, conflict-free, or failed saves.
- No observed conflicts among assessed keys. Conflict status for the 328 unassessed keys is unknown. No deletes, overwrites, account-master changes, or transactions. No Save was called. All five test drafts were discarded and absence verified.

### Independent source verification

Python/openpyxl 3.1.5 independently loaded every row of every approved workbook from the exact source directory. Each workbook has one worksheet, Ledger_posting_definition_for_. Counts exclude the header. No duplicate source selectors were found within any workbook (all fields except proposed main account compared). Workbooks were read-only and unchanged.

| Domain | SHA-256 |
|---|---|
| Inventory | 13e860ad7180c3120afe85ea9dbcda6b11dd48db2413dde0377148c85e609699 |
| Procurement | ecdc46cf86665a14a7848e99d8183ec9f23c282280831fcc6e8324799c4f0a3a |
| Production | 64b8987be09a6b970e8e69f3805ab4bfb9e7a8012e800d3964fb021de7c41174 |
| Sales | 9f7dfa03d901d6792fe5f079de6cb716ccc8f5da8cadf2351872931400920e78 |
| Standard cost variance | 9252a534846cff906f9f9ad9e6d0c987c543260d0a4ebd24f9464fa2b276b28e |

Source posting-type counts:

- Inventory: Issue 5; Loss 5; Receipt 5; Profit 5; InterUnitPayable 3; InterUnitReceivable 3.
- Procurement: PackingSlip 4; PackingSlipOffsetAccount 3; Receipt 6; Consumption 6; Charge 1; StockVariation 1; PackingSlipPurchaseOffsetAccount 1; Expense 262.
- Production: Picklist 1; PicklistOffsetAccount 1; ReportFinished 1; ReportFinishedOffsetAccount 1; Issue 4; IssueOffsetAccount 4; Receipt 2; ReceiptOffsetAccount 2.
- Sales: PackingSlip 1; PackingSlipOffsetAccount 2; Issue 3; Consumption 2; Revenue 5; Disc 1; PckSlipRevenue 1; PckSlipRevenueOffsetAccount 1; PackingSlipTax 1; CreditNote_IT 1; RevRecDeferredRevenue 1; RevRecDeferredCostOfGoodsSold 1; SalesAdvance 2; SalesForFree_IT 1.
- Variance: PurchPurchasePriceVariance 1; InventCostRevaluation 1; InventCostChangeVariance 1; ProdLotSizeVariance 1; ProdProductionPriceVariance 1; ProdQuantityVariance 1; ProdSubstitutionVariance 1; InventRoundingVariance 2.

Headers were independently verified. Sales has CUSTOMERACCOUNTNUMBER/CUSTOMERGROUPID; Procurement has VENDORACCOUNTNUMBER/VENDORGROUPID; both include PRODUCTCATEGORYNAME and SALESTAXGROUPCODE. Variance includes COSTGROUPID and COSTGROUPTYPE (all nine source rows have Undefined and blank COSTGROUPID). No precedence or category identity was guessed.

### Interface discovery after restart — B2

The discovery schema now works. Searches with procurement, standard cost, posting, inventory, ledger, and definition returned unrelated entities or none. Examples: posting → EmplPostings; ledger → Ledgers; definition → CodaDefinitions. Inventory returned owners/statuses/policies/profiles/site gates, not posting rules. Prior parent searches Inventory posting, Ledger posting definition and InventPosting had also returned no matching posting entity.

No supported posting-rule entity was identified. This is NOT proof that a DMF entity is absent, nor proof that these workbook entities are OData-public. No entity sets/fields were guessed, no unrelated metadata was used to infer posting fields, and no data CRUD was attempted. Custom action search posting returned Actions=[] again.

### Live target and lookup blocker — B1 persists on ALL FIVE tabs

- First opened session 98f999e2-a7a1-436b-9967-c3705354b05d reported no form on a following tab operation. Reopened explicitly. Stable subsequent session: e1c2343f-ce12-4241-9a6b-a0cb88b32bfa.
- Every reopened posting form returned company mto1 and a deep link on https://fment-standard-temp.operations.eu.dynamics.com/. Live target verification preceded all drafts.
- Reconfirmed Issue: Group 100 → 1450; Group 300 → 1410; All → 1410; no next page.
- Created one unsaved Issue/Group 500 draft. Item-group lookup worked normally: all seven groups 100–700 were exposed; selected row 4, and the parent showed Group/500.
- Main-account lookups were tested on all five tabs as shown below. Each said it opened but returned FormState.Name=InventPosting, company mto1, only the parent posting grid, and a blank required SegmentedEntry account with HasLookup=true. No account-selection form, rows, or confirmation interface was exposed.

| Tab / tested type | Main-account lookup | Expected account | Result |
|---|---|---:|---|
| Inventory / Inventory issue, Group 500 | Invent_AccountNum | 1450 | B1; blank account, no selection grid |
| Sales / Cost of units, delivered, All/All | SalesOrder_AccountNum | 1410 | B1; blank account, no selection grid |
| Procurement / Cost of purchased materials received, All/All | Purch_AccountNum | 1440 | B1; blank account, no selection grid |
| Production / Estimated cost of materials consumed, All | Prod_AccountNum | 1449 | B1; blank account, no selection grid |
| Variance / Purchase price variance, All/All | Variance_AccountNum | 4940 | B1; blank account, no selection grid |

Control discovery reported Invent_AccountNum HasLookup=true and RequiresLookup=false. That does not override the lookup-only instruction: no direct assignment was used. No account-existence or save-permission failure was established.

Browser fallback was also checked. Opening the approved host led to Microsoft sign-in, not an authenticated posting form. No credentials were requested, retrieved, or entered. Browser automation could not supply an alternate account-selection interface in this run.

### Additional mapping risk — B3

The Sales radio options expose 12 types. Source CreditNote_IT, SalesForFree_IT, RevRecDeferredRevenue, and RevRecDeferredCostOfGoodsSold have no matching exposed option. These four source rows are INCLUDED in the 22 unassessed Sales rows, not extra rows. Do not substitute Revenue or other options. Applicability/feature/localization and a supported interface need checking before these rows can be implemented. Remaining source mappings and category/tax/customer/vendor prerequisites still require row-level validation.

### Cleanup and validation evidence

Each test draft was abandoned by closing the form without saving. Reopened read-backs showed:

- Sales, Cost of units delivered: empty, no next page (after Sales draft).
- Procurement, Cost of purchased materials received: empty, no next page (after Procurement draft).
- Production, Estimated cost of materials consumed: empty, no next page (after Production draft).
- Variance, Purchase price variance: empty, no next page (after Variance draft).
- Inventory issue: exactly the original three rules, no blank row and no Group 500, no next page (final read-back).

No response in these checks contained 25 rows. No row-limit warning applied. Final live form: InventPosting, MTO1, Inventory issue, original three rules, no draft.

Microsoft Learn was searched and the full Inventory posting profiles page reviewed again: https://learn.microsoft.com/dynamics365/finance/general-ledger/inventory-posting-profiles. The local March 2026 BPC workbook was inspected; process 90.50.048.000 Revalue inventory provides inventory-to-financial-ledger outcome context, not a posting-type mapping or permission for revaluation transactions. No transactional validation was performed.

**Resume dependency:** repair/expose selectable segmented main-account lookups or provide a discovered, metadata-validated posting-rule data interface. An authenticated browser is another possible UI route, but not available in this run. Broad approval and Excel extraction are not blockers. Keep skip-identical/no-overwrite/no-delete controls when resuming; do not repeat drafts while B1 is unchanged.

---

## Historical Inventory-only run (retained evidence; latest section above governs)

## Run identity and scope

- Inspection date: 2026-10-23. An exact time-of-day was not supplied by the tool responses and is not fabricated.
- Requested and live verified environment: https://fment-standard-temp.operations.eu.dynamics.com/
- User identifies the environment as test/non-production.
- Requested legal entity: MTO1; live `InventPosting` form company: `mto1`.
- Session returned by Dynamics: `b37939bc-826b-4d4e-b9fe-0bc563b47d75`.
- Live returned link: https://fment-standard-temp.operations.eu.dynamics.com/?mi=action%3aMcpDeepLinkNavigator&nav=InventPosting&nt=mi&cmp=mto1
- Approval scope recorded from the user request: all five source workbooks, create missing supported source rules, skip identical rules, report conflicts without replacement; no deletes or transactional postings.

## Current scope and source correction

This continuation owns **Inventory tab only**, 26 approved rules. Procurement, Production, Sales, and Standard cost variance are outside this continuation; their completion is not asserted.

The previous file-extraction blocker is withdrawn. The parent session successfully read all five source XLSX workbooks, as confirmed by the user. All 26 Inventory rows were supplied explicitly in the continuation request and are reproduced below. This continuation independently executed Python and confirmed `openpyxl 3.1.5` is available. No CSV conversion or renewed source approval is required. Source workbooks were not edited.

## Result

**Not fully configured: 3 pre-existing identical rules verified; 23 missing rules blocked by the main-account lookup interface. Zero rules saved or created by this continuation.**

| Metric | Count |
|---|---:|
| Approved Inventory rules assessed | 26 |
| Pre-existing identical, verified and unchanged | 3 |
| Created and persisted by this continuation | 0 |
| Missing rules blocked — B1 | 23 |
| Conflicting existing source keys observed | 0 |
| Existing rules overwritten or deleted | 0 |
| Transactions posted | 0 |
| Unsaved drafts remaining after cleanup | 0 |

## Exact blocker B1 — main-account lookup exposes no selection interface

1. Opened `InventPosting` explicitly in MTO1 and verified returned company and target-host deep link.
2. Selected Inventory / `Inventory issue`. The complete grid returned three existing rules: Group 100 → 1450, Group 300 → 1410, All → 1410. `HasNextPage=False`. These rules predate this continuation and are **not** claimed as agent-created.
3. Clicked New, set `InventLedger_ItemCodeInvent` to Group, opened `ctrlInventItemRel` lookup, and selected row 4 (group 500). The lookup listed groups 100, 200, 300, 400, 500, 600, 700. Parent read-back confirmed Group / 500 with blank main account.
4. Opened the lookup for `Invent_AccountNum` three times. Each response said the lookup had opened, but returned `FormState.Name=InventPosting`, the unchanged Inventory grid, and the blank segmented account field. No main-account selection grid, rows, or confirmation control was exposed. Control discovery found only the parent account control with `HasLookup=true`.
5. Clicking the parent account link opened `MainAccount`, caption **Main accounts - chart of accounts: BAS**. This was account maintenance, not a selection lookup. Closed it without edits. Clicking the parent does not resolve account selection in this case.
6. Did not directly assign the segmented-entry account value because the user explicitly requires account references through lookup. Did not save an incomplete rule. All 23 missing rules require that account selection. Only Issue / Group 500 was drafted; the other 22 were not drafted or saved.

Required resolution: expose a functioning account-selection lookup for `Invent_AccountNum` through the form interface, or obtain an explicit changed instruction permitting validated direct account entry. Account absence and save-permission failure are **not** established.

## Draft cleanup and persisted read-back

- Revert reset the draft from Group / 500 to a blank All draft; it did **not** itself remove the new draft.
- Closed the posting form; response: `All forms have been closed.`
- Reopened `InventPosting` explicitly in MTO1, reopened Inventory, selected Inventory issue.
- Fresh grid returned exactly the original three rules, no blank draft, no Group 500, and `HasNextPage=False`. No attempted rule persisted and no unsaved draft remains.
- Inspected each of the other five requested Inventory types sequentially. Each returned `Rows=[]`, `HasNextPage=False`, `HasPrevPage=False`; all their requested keys are missing.
- Final live state: `InventPosting`, company `mto1`, Inventory tab open, `ctrlInvent=10` / **Inter-unit receivable**, empty grid, no draft.
- No final rule-inventory response contained 25 rows; no row-limit warning applies.

## Complete 26-rule result

`All` means item code All and blank item relation. Numbered relations use item code Group. B1 is the exact account-lookup blocker above; missing rules remain unconfigured, not failed saves.

| # | Source type | Live label / radio value | Relation | Required account | Persisted account | Result |
|---|---|---|---|---|---|---|
| 1 | Issue | Inventory issue / 2 | All | 1410 | 1410 | Pre-existing identical; unchanged |
| 2 | Issue | Inventory issue / 2 | 100 | 1450 | 1450 | Pre-existing identical; unchanged |
| 3 | Issue | Inventory issue / 2 | 300 | 1410 | 1410 | Pre-existing identical; unchanged |
| 4 | Issue | Inventory issue / 2 | 500 | 1450 | Missing | Blocked B1; draft canceled |
| 5 | Issue | Inventory issue / 2 | 700 | 1420 | Missing | Blocked B1 |
| 6 | Loss | Inventory expenditure, loss / 3 | All | 4910 | Missing | Blocked B1 |
| 7 | Loss | Inventory expenditure, loss / 3 | 100 | 4950 | Missing | Blocked B1 |
| 8 | Loss | Inventory expenditure, loss / 3 | 300 | 4910 | Missing | Blocked B1 |
| 9 | Loss | Inventory expenditure, loss / 3 | 500 | 4950 | Missing | Blocked B1 |
| 10 | Loss | Inventory expenditure, loss / 3 | 700 | 4920 | Missing | Blocked B1 |
| 11 | Receipt | Inventory receipt / 4 | All | 1410 | Missing | Blocked B1 |
| 12 | Receipt | Inventory receipt / 4 | 100 | 1450 | Missing | Blocked B1 |
| 13 | Receipt | Inventory receipt / 4 | 300 | 1410 | Missing | Blocked B1 |
| 14 | Receipt | Inventory receipt / 4 | 500 | 1450 | Missing | Blocked B1 |
| 15 | Receipt | Inventory receipt / 4 | 700 | 1420 | Missing | Blocked B1 |
| 16 | Profit | Inventory expenditure, profit / 5 | All | 4910 | Missing | Blocked B1 |
| 17 | Profit | Inventory expenditure, profit / 5 | 100 | 4950 | Missing | Blocked B1 |
| 18 | Profit | Inventory expenditure, profit / 5 | 300 | 4910 | Missing | Blocked B1 |
| 19 | Profit | Inventory expenditure, profit / 5 | 500 | 4950 | Missing | Blocked B1 |
| 20 | Profit | Inventory expenditure, profit / 5 | 700 | 4920 | Missing | Blocked B1 |
| 21 | InterUnitPayable | Inter-unit payable / 9 | 100 | 4950 | Missing | Blocked B1 |
| 22 | InterUnitPayable | Inter-unit payable / 9 | 300 | 4910 | Missing | Blocked B1 |
| 23 | InterUnitPayable | Inter-unit payable / 9 | 500 | 4950 | Missing | Blocked B1 |
| 24 | InterUnitReceivable | Inter-unit receivable / 10 | 100 | 4950 | Missing | Blocked B1 |
| 25 | InterUnitReceivable | Inter-unit receivable / 10 | 300 | 4910 | Missing | Blocked B1 |
| 26 | InterUnitReceivable | Inter-unit receivable / 10 | 500 | 4950 | Missing | Blocked B1 |

## Inspection evidence

1. Source directory listing returned the five requested PostingPosting workbooks, plus unrelated VAT_EXP workbooks. Only the five requested workbooks are in scope.
2. Source extraction is available: see the source correction above. Earlier binary-only file-reader results are not a current blocker.
3. Workspace connector configuration points to the requested host. Independently, the live form returned the same host in its deep link, and its company is `mto1`; environment verification is not based solely on configuration text or an example URL.
4. Data discovery with `entitySetSearchFilter='Inventory posting'` and `topHitCount='10'` failed: `Your input to the tool was invalid (must have required property 'tableSearchFilter')`. The exposed schema does not permit that required argument. No metadata/CRUD sequence was possible and none was bypassed with guessed names.
5. Custom action discovery for `posting` returned `Actions: []`. No custom mutating action was invoked. An environment-related search returned an unrelated procurement prerequisite-check action; it was not invoked.
6. Opening the discovered `InventPosting` display menu with explicit `companyId='MTO1'` returned `Opened form 'InventPosting_form'`, `Company='mto1'`, and the target-host deep link.
7. Opened and inspected all five tabs. Each displayed the following initially selected posting type and no rows, with `HasNextPage=False` and `HasPrevPage=False`:

| Domain | Selected posting type observed | Rows returned |
|---|---|---:|
| Sales | Cost of units, delivered | 0 |
| Procurement | Cost of purchased materials received | 0 |
| Inventory | Fixed receipt price profit | 0 |
| Production | Estimated cost of materials consumed | 0 |
| Standard cost variance | Purchase price variance | 0 |

These observations apply only to the selected type in each tab, not every type or any supplied source key. No response contained 25 grid rows.

8. Live options distinguish inventory `Inventory issue` (radio value 2), sales `Cost of units, invoiced` (2), and production `Cost of materials consumed` (4). These are UI selections, not validated mappings of exported `INVENTORYACCOUNTTYPE` strings. Do not equate the meaning of source `Issue` across domains.
9. Microsoft Learn search and full-page review confirmed standard posting-profile setup semantics: https://learn.microsoft.com/dynamics365/finance/general-ledger/inventory-posting-profiles

## Validation limits and outstanding dependency

- The preceding initial-inspection table is historical and applies only to the initially selected types, not to the current six-type comparison above.
- Current Inventory keys, source/live type mappings, item-group existence, and all six requested type grids were inspected. No conflicting source keys were observed.
- BAS account maintenance opened, but existence/eligibility of all six required accounts was not established through a usable selection lookup.
- Save permissions and transactional accounting behavior were not tested. Persistence of the three existing rules and absence of the canceled draft were verified by closing/reopening.
- No shared records, prerequisite master data, transactions, workflows, or security were changed. No deletes or overwrites occurred. No source workbook was edited.
- Required next step is resolution of B1, not source extraction. Other posting tabs remain outside this continuation.
- The existing plan is [Inventory_Posting_MTO1_Configuration_Plan.md](Inventory_Posting_MTO1_Configuration_Plan.md). Documentation is not evidence of deployed setup.