# Inventory posting setup — MTO1 configuration plan

## Outcome and authorization

Configure Inventory management > Setup > Posting > Posting using all five user-supplied PostingPosting*.xlsx workbooks. This supports inventory, procurement, production, sales, and standard-cost-variance accounting tests.

- Target: https://fment-standard-temp.operations.eu.dynamics.com/
- Legal entity: MTO1 (the live UI reports `mto1`).
- User identifies the target as a test environment and requests actual setup from all five workbooks.
- Authorized operations: create missing supported rules using source values; skip identical rules.
- Conflicting existing rules: report only; no replacement approval was given.
- Excluded: deletes, transactional postings, prerequisite master-data creation, shared setup changes, overwrites, integrations, and workflow activation.
- Updated status (2026-10-25): **350 of 358 source rules match saved MTO1 setup.** Inventory 26/26, Procurement 284/284, Production 16/16, Standard cost variance 9/9, and Sales 15/23. The 262 Procurement expense rows were independently rechecked against the live MTO1 Posting UI and source workbook; all 259 nonblank category rows plus three non-category selectors match, with no new writes required. The Sales prepayment Category / Prepayments / Account All → 2420 rule is saved and verified after reload. **Eight Sales rows remain**: four tax/customer-group-scoped rules left unchanged per the user's direction, and four unsupported source posting types. See the latest dated section at the top of `Output/Inventory_Posting_MTO1_Execution_Log.md`.

## Source manifest

Source directory: C:\Users\Ulrika.Bergstrom\OneDrive - Fellowmind Sweden\Documents\CMP Miljö\Posting Profiles

| Workbook filename | Source domain | Expected rows supplied by user |
|---|---|---:|
| PostingPostingExp-Ledger posting definition for inventory..xlsx | Inventory | 26 |
| PostingPostingExp-Ledger posting definition for procurement..xlsx | Procurement | 284 |
| PostingPostingExp-Ledger posting definition for production..xlsx | Production | 16 |
| PostingPostingExp-Ledger posting definition for sales..xlsx | Sales | 23 |
| PostingPostingExp-Ledger posting definition for standard cost variance..xlsx | Standard cost variance | 9 |
| **Total** | | **358** |

Directory inspection and independent Python/openpyxl parsing confirmed all five filenames, exact counts, worksheet names and headers. Source hashes and posting-type counts are recorded in the execution log. No duplicate source selectors were found within any workbook. Other VAT_EXP workbooks are not in scope. Workspace sample data is not a substitute for these five sources.

Independently verified worksheet in every source: `Ledger_posting_definition_for_`.

- Common fields: `INVENTORYACCOUNTTYPE`, `ITEMNUMBER`, `PRODUCTGROUPID`, `MAINACCOUNTIDDISPLAYVALUE`.
- Procurement additionally: `PRODUCTCATEGORYNAME`, `SALESTAXGROUPCODE`, `VENDORACCOUNTNUMBER`, `VENDORGROUPID`.
- Sales additionally: `PRODUCTCATEGORYNAME`, `SALESTAXGROUPCODE`, `CUSTOMERACCOUNTNUMBER`, `CUSTOMERGROUPID`.
- Variance additionally: `COSTGROUPID`, `COSTGROUPTYPE`.

### Approved Inventory subset — exact values (all other domains also in scope)

All item numbers are blank. Blank product group means Item code **All**, blank relation; populated product group means **Group**, with that item-group ID. Main accounts are literal source IDs. Scope: create missing rules only; skip identical; do not overwrite conflicts. No shared master data changes.

| Source type | Live inventory option | All | Group 100 | Group 300 | Group 500 | Group 700 |
|---|---|---:|---:|---:|---:|---:|
| Issue | Inventory issue (2) | 1410 | 1450 | 1410 | 1450 | 1420 |
| Loss | Inventory expenditure, loss (3) | 4910 | 4950 | 4910 | 4950 | 4920 |
| Receipt | Inventory receipt (4) | 1410 | 1450 | 1410 | 1450 | 1420 |
| Profit | Inventory expenditure, profit (5) | 4910 | 4950 | 4910 | 4950 | 4920 |
| InterUnitPayable | Inter-unit payable (9) | — | 4950 | 4910 | 4950 | — |
| InterUnitReceivable | Inter-unit receivable (10) | — | 4950 | 4910 | 4950 | — |

26 distinct approved keys: 4 All and 22 Group rules. User explicitly reconfirmed the target test environment, MTO1, creation approval and no conflict overwrites. Live reopened InventPosting returned the exact approved host and company mto1. Live InventItemGroup shows groups 100, 300, 500, 700 among seven rows with no next page. Account applicability and posting lookups remain to be checked before saving each rule.

## Dependencies and reference validation

1. Use the independently extracted exact source rows from all five workbooks (358 total). Source extraction is complete and not a blocker.
2. Use the authenticated shared browser only, as explicitly requested. Main-account segmented lookups work through the visible floating grid. Do not repeat Dynamics MCP discovery. Compare each remaining posting-type grid and exact selectors before creating missing rules.
3. Validate source posting-type values separately for each source domain against the corresponding live form option. UI option numbers are local radio-control values, not evidence of an exported enum's numeric value. In particular, do not map `Issue` globally across domains.
4. Validate the MTO1 ledger and its chart of accounts, source main accounts and applicability, item groups and released items, vendor/customer groups or accounts, procurement/sales category hierarchy and category identity, tax groups, and cost groups/types as applicable to each row. Procurement expense categories and accounts have now been validated in the live target and all source rules match. Remaining Sales tax-group codes differ from available live values; customer group `Dom` remains unvalidated; F&O still requires a Sales category hierarchy before selecting the source Sales category. Do not infer mappings or create prerequisite hierarchies/categories without a decision.
5. Missing, ambiguous, unsupported, or inaccessible prerequisites block the affected row. Do not create prerequisite records implicitly. Main accounts/categories can be shared references; creating or changing shared records is outside scope.

## Comparison and execution sequence

1. Re-open the discovered `InventPosting` form with explicit MTO1 context and verify its returned live environment link and company before writing.
2. For each source row, determine the full business identity: company, source domain and posting type, item code/relation or category identity, customer/vendor code/relation and tax group where applicable, and cost code/relation where applicable. Resolve actual lookup identities before comparing. Treat main account as the proposed rule value, not as a reason to create a second rule with the same selector.
3. Use the documented selectors: item Table/Group/All/Category; account Table/Group/All; validate applicable cost selectors separately. If multiple populated source selectors do not have an unambiguous mapping, block rather than selecting a precedence silently.
4. Inspect existing records for the complete resolved identity. Load all applicable pages; a single empty posting-type grid does not prove an entire domain is empty. Warn if a form response has 25 rows and check pagination.
5. Identical existing rule: skip and record **Already correct**. Existing rule with a different account or conflicting selector: report **Conflict — no change**. Missing and fully validated supported rule: create only that approved rule.
6. Use visible browser controls and actual account lookups. User explicitly permits entering validated relation values in this browser fallback; allow D365 visible validation. For main accounts, select the exact visible Value result in the segmented lookup, wait for dismissal, Save, and await **Record saved successfully**. Reload the full browser after each posting type and verify all source-derived selectors/accounts. Do not reload before asynchronous save confirmation.
7. Stop an affected chain on validation/save failure. Record partial success and exact error; do not retry blindly or broaden scope.

## Supported interface and discovered controls

**Current supported interface:** authenticated shared browser page `37ccd455-1184-479c-a7d9-03ed464718da`, approved host, MTO1, InventPosting. Visible segmented account lookup, Save and full reload persistence are demonstrated. Browser interactions only; no private backend calls. Historical Dynamics MCP discovery found no suitable public entity and failed to expose account lookup selection; those observations do not block the working browser.

| Domain | Tab | Posting-type radio | Grid | Main-account column |
|---|---|---|---|---|
| Sales | `ctrlTabSales` | `ctrlSalesOrder` | `GridSalesOrder` | `SalesOrder_AccountNum` |
| Procurement | `ctrlTabPurch` | `ctrlPurch` | `GridPurch` | `Purch_AccountNum` |
| Inventory | `ctrlTabInvent` | `ctrlInvent` | `GridInvent` | `Invent_AccountNum` |
| Production | `ctrlTabProd` | `ctrlProd` | `GridProd` | `Prod_AccountNum` |
| Standard cost variance | `ctrlTabVariance` | `ctrlVariance` | `GridVariance` | `Variance_AccountNum` |

Each radio control returned live labels/values. Inventory mappings and each other tab's initial source type were assessed; other mappings still require individual validation. Four Sales source types (CreditNote_IT, SalesForFree_IT, RevRecDeferredRevenue, RevRecDeferredCostOfGoodsSold) have no matching exposed option and must not be substituted. Source decoding is complete; it is not the mapping blocker.

## Security, risks, validation, and recovery

- Read, create and save access to the posting form are demonstrated by persisted Inventory configuration. No security changes are authorized.
- Do not change main accounts, account structures, ledger assignments, categories, groups, costing parameters, or security to resolve a blocked row without separate approval.
- Persistence validation: full browser reload and row-level selector/account checks after each posting type. Inventory 26/26 complete; remaining-domain evidence is recorded as execution progresses.
- End-to-end accounting tests would require separately approved transactional side effects. They are not included and must remain **Not tested**.
- No automated rollback is promised. If an incorrect rule is ever persisted, stop, preserve evidence, and request a specific approved correction/recovery plan. No deletes by default.
- Original workbooks and pre-existing configurations remain unchanged. Only approved missing rules are added. Historical unsaved MCP drafts were discarded. See the authenticated-browser execution-log section for current results, conflicts and blockers.

## Authoritative guidance

Microsoft Learn, reviewed 2026-10-23: https://learn.microsoft.com/dynamics365/finance/general-ledger/inventory-posting-profiles

The configuration section confirms selecting transaction tab and posting type, then item/account applicability, optional sales-tax scope, and main account. It does not establish the export's source enum mapping. No full R2R implementation workbook is required for this bounded posting-rule task.