# Standard-Temp / MTO1 module execution tracker

**Last updated:** 2026-10-27  
**Target:** Standard-Temp / MTO1 only  
**Reference:** CMP/UB01 read-only for all modules except Advanced Warehouse, where reference is CMP/MH01.  
**Execution rule:** Configuration only. No transactions, posting, bank reconciliation, flow testing, or UAT unless separately requested.

## Operating protocol to prevent loops

For each module, complete one bounded pass and update this tracker before switching modules:

1. **Baseline:** inspect source and target once; write down exact differences and dependencies.
2. **Decision gate:** apply only already-approved policy choices. Put unresolved/nonessential items in the module follow-up list; do not repeatedly revisit them.
3. **Configure:** create only missing, source-backed target records. Target writes must use the Standard-Temp connector with `companyId=MTO1`; CMP stays read-only.
4. **Verify:** read back saved values from the target form/entity. If data-entity and form readback disagree, mark the record unresolved and stop dependent work.
5. **Close module pass:** update this tracker and the module log, then move to the next module. Do not reopen a closed module unless new instructions or a material discrepancy appears.

Parallelize independent **read-only** source discovery and documentation review only. Keep stateful forms and all target writes serialized under one execution owner. Use existing Project Manager / Solution Consultant roles for orchestration and implementation; no new agents or skills are needed yet.

## Progress snapshot

| Module/workstream | Status | Current disposition |
|---|---|---|
| Record-to-Report / General Ledger / AR / AP / Fixed Assets | Mostly configured; selected comparisons and policy items remain | See existing logs. AP decisions already discussed; do not reopen AP unless explicitly requested. Fixed Assets is to remain unchanged for now. |
| Inventory / Advanced Warehouse / Inventory posting | Configuration scaffold in place; product-dependent work remains | Inventory posting is 26/26 complete. Product-specific WMS templates, work modes, replenishment, and costing wait for product/BOM/route master data. |
| Production Control | Source-aligned parameter check completed | Two ledger-posting flags were aligned and verified. Other production groups/routes/resources/costs remain dependency-gated as recorded in the Production log. |
| Sales and Marketing | Reference structures configured; some source-specific posting/tax decisions remain | Retain user-approved `Mark order as voided = Yes`; avoid reopening completed parameter work. |
| Procurement and Sourcing | Delivery terms/Incoterms configured; comparison captured | Keep existing local vendor/tax/payment mappings unless separately approved. Procurement parameter UI was not available through CMP menu search. |
| Project Management and Accounting | Core scaffold configured | Project groups/defaults/postings/journals configured; no project transactions. |
| Quality Management | Source-aligned baseline copied from CMP/MH01 | Product assignments and some calibration-history follow-up remain; see QM log. Do not repeat source discovery. |
| Cash and Bank Management | In progress; core parameter and bank-group setup done | Booking-date parameter aligned; five source-only bank accounts were authorized as fictitious. Two have been created so far; three remain on the follow-up list. |
| Budgeting | Initial scaffold configured | `BUDGET` model copied; source and target parameters match; no budget codes exist in either company. Further setup requires approved budget codes/journal/workflow design. |
| Asset Management (EAM) | Baseline copied; dependent master data deferred | Asset/work-order lifecycle scaffolds, work-order types, asset types, fault types, job groups, and populated parameters copied from UB01. See EAM log. |
| Landed Cost | Baseline checked; no activation/configuration to copy | CMP/UB01 and MTO1 are both inactive; queried source setup references and shipping-container setup are blank/empty. See Landed Cost log. |
| Expense Management | Core baseline copied; tax/subcategory dependencies deferred | Parameters, payment methods, shared categories, statistics groups, and 12 expense categories copied. Tax-item groups are absent in MTO1; 45 subcategory assignments remain deferred. See Expense log. |
| Asset Leasing | Compared; source-backed setup absent in MTO1 | UB01 has a lease group, two book setups, four journal parameter references, and the required journal names. Target has none. Comparison log created; no target changes made. |
| Subscription Billing | Compared; core setup mostly matches | Differences: invoice transaction type (Free text invoice in UB01 vs Sales order in MTO1), support start-date enum, deferral equal-per-period setting, and missing target `SBDef` journal. No changes made. |
| Credit Management | Compared; control setup incomplete in MTO1 | `Skip credit check = No` in both, but MTO1 lacks UB01's groups, risk classifications, block rules, reason codes, and several control flags. No changes made; requires policy review. |
| Rebate Management | Compared; inactive in both environments | Parameters match and are inactive; UB01 has two global status values not in MTO1. No agreements or claim setup records found; no changes made. |
| Electronic Documents and Payments | Compared; no CMP/UB01 company setup to migrate | One global e-invoicing parameter row exists in each environment; connection details are environment-specific and were not copied or exposed. Electronic tax parameters, messages, and payment layout entities are empty in source. |
| Commerce / Retail | Compared; target company parameters absent | UB01 has RetailParameters; MTO1 has none. Shared parameters differ on Omni-channel payments. One published source discount has no lines/price groups and was not copied. No changes made. |
| Transportation Management | Compared; queried setup empty | No modes, types, or route plans in UB01 or MTO1; no source tenders/appointments found. No changes made. |
| Service Management | Compared; queried setup empty | No subscription groups, SLAs, service codes, service accounting codes, or tariff numbers in UB01 or MTO1. No changes made. |
| Warranty Management | Compared; queried setup empty | No warranty policies, applicable channels, or warranty transaction status records in UB01 or MTO1. No changes made. |
| Product Information Management | Compared; major master-data/prerequisite gap | UB01 has 122 product masters/152 released products; MTO1 has none. Category hierarchies/assignments differ; target also has 16 fewer units and no product lifecycle states. No product records copied. See PIM comparison. |
| Human Resources | Compared; configuration mostly matches | Sampled shared/company HR parameters match; payroll setup empty in both. UB01 has benefits parameters and 10 departments; MTO1 has none. Departments/employees deliberately deferred; no records copied. |
| Leave and Absence | Out of scope per user | Comparison recorded; no setup or employee data copied. Do not return unless scope changes. |
| Foreign Trade / Intrastat | General setup copied; commodity codes excluded per user | MTO1 now has 27 country parameters, 18 transaction codes, four missing currencies, and the Intrastat hierarchy/role/category. No commodity-code rows copied, per user direction. |
| Cost Accounting | Compared; queried data connector setup empty | No connector instances, legal-entity links, ledgers, charts of accounts, or main-account mappings in UB01 or MTO1. No changes made. |
| Intercompany Accounting | Compared; queried setup empty | No GL intercompany mappings or project intercompany parameters in UB01 or MTO1. No changes made. |
| Kitting | Compared; queried setup empty | No Kitting parameters or kit groups in UB01 or MTO1. No changes made; product/master-data prerequisites remain deferred. |
| Document Management | Compared; core setup matches | Parameters, built-in document types, and file type definitions match. No active document tables. Two CMP client-app registrations are absent in MTO1 and were left environment-specific. |
| Withholding Tax | Compared; baseline matches and setup tables empty | Parameters match; no withholding codes, groups, components, group details, or queried report setup in either environment. No changes made. |
| Sales Tax | Compared; significant differences, no changes | UB01 has 29 tax codes/7 tax groups/34 item groups; MTO1 has 18/6/22. UB01 validates tax codes and checks intersections (Error); MTO1 does not. Country/tax design needed before alignment. |
| Ledger Allocations | Compared; setup empty | No allocation rules, bases, sources, or destinations in UB01 or MTO1. No changes made. |
| Fiscal Calendar / Year-End Close | Compared; current-year periods align | UB01 uses FisCalend with 2020–2026; MTO1 uses Fiscal with 2026 only. Both have same sampled 2026 period-status pattern. CMP close groups belong to AS02/LU01, not UB01. No changes made. |
| Financial Dimensions / Account Structures | Compared; material design differences, no changes | Both ledgers have active BS/P&L structures, but MTO1 has 7 segments including ProductGroup/GroupCompany vs UB01 5 segments. Dimension names/sets differ. Requires design reconciliation before any change. |
| Financial Reporting / Consolidation | Compared; queried setup empty | No ledger statement definitions, balance sheet definitions, translation rules, or elimination rules in UB01 or MTO1. No changes made. |
| Budget Control | Compared; setup empty | No configurations, activations, groups, rules, source integrators, or dimensions in UB01 or MTO1. No changes made. |
| Customer Collections / Aging | Compared; source aging and dunning setup absent in MTO1 | UB01 has `SE_B2B` aging bands and `DUN-SE` collection-letter course; MTO1 has neither. Disputed-fee exclusion also differs. No changes made pending collection-policy scope. |
| Financial Period Close Workspace | Compared; workspace available, no template task records found | Workspace menu item is available in both environments, but `PeriodCloseTemplateTasks` returned no rows in either. No close schedule instances were inspected or acted on. Define checklist, ownership, due dates, and legal-entity scope before setup. See close-workspace comparison. |
| Audit and Compliance | Deferred; no MTO1 users currently | Segregation-of-duties review is not needed at this stage because MTO1 has no users. Revisit role assignments and SoD when users are provisioned; no role or user changes made. See audit/compliance discovery report. |

## Immediate work queue

1. **Expense Management follow-up:** copy global shared subcategory definitions and the 45 company subcategory mappings only after MTO1 tax-item-group mappings (`H-G`, `H-S`) are resolved. No user action is required now; do not invent tax setup.
2. **Asset Management follow-up:** manufacturer/model records depend on product master; asset priorities/plans/request types and worker-related setup depend on their corresponding asset, lifecycle, or worker master records. Keep parked until prerequisites exist.
3. **Cash & Bank — parked follow-up:** create `SEB_GBP`, `SEB_JPY`, and `SEB_NOK` using a supported efficient path rather than repeating the manual form. Before creating these, resolve the discrepancy between the bank-account form grid's displayed main accounts and the bank-account entity's `BankMainAccountId` readback for `HB-SEK-001` / `SEB_DKK`. Do not add additional bank accounts until that relation is confirmed.
4. **Subscription Billing follow-up:** resolve the invoice-flow and support start-date choices before any alignment. If deferral alignment is desired, decide the equal-per-period policy and establish/verify the target `SBDef` journal/voucher series first. No change has been made.
5. **Credit Management follow-up:** confirm blocking policy, check behavior, source credit-limit currency, and risk-group E label before aligning. Do not copy limit/rule configuration without those decisions.
6. **Next new module:** proceed to the next in-scope module from project requirements/workbooks. Financial period close task design remains an open R2R follow-up; workspace menu availability alone is not a configured checklist. Budgeting is parked as user directed. Do not return to AP, QM, or Fixed Assets unless the user asks or a material defect is found.
7. **Asset Leasing implementation decision:** if copying is requested, first confirm whether `TAX-SE` is in scope for MTO1; then establish/verify the required target journal names and copy the source lease-group/book/journal-parameter setup. Do not copy lease contracts or schedules.

## Cash & Bank specifics

- Added BAS accounts `1933` DKK, `1934` NOK, `1935` GBP, `1936` JPY, and global DKK currency.
- Created MTO1 `HB-SEK-001` and `SEB_DKK` through the form. The visible MTO1 bank grid shows main account 1940 and 1933 respectively.
- **Verification discrepancy:** BankAccounts SQL readback returned foreign-key-like IDs for `BankMainAccountId` that resolve to unrelated account numbers if joined to MainAccounts as a RecId. Therefore, reconcile the target form display against the persisted ledger dimension using a supported query/interface before treating the records as fully verified or copying more accounts.
- Remaining authorized source accounts: `SEB_GBP` → 1935 GBP; `SEB_JPY` → 1936 JPY; `SEB_NOK` → 1934 NOK. All source bank details were confirmed by the user as fictitious. No payment or reconciliation activity was performed.

## Cross-cutting restrictions

- Never write to CMP, including cleanup of any accidental source-environment records.
- Non-WMS source = CMP/UB01; Advanced Warehouse source = CMP/MH01; target always Standard-Temp/MTO1.
- Do not copy workers yet.
- Do not run transactions, posting, inventory movement, workflow execution, reconciliation, tests, or UAT under the current scope.
- Final HTML summary is deferred until the user says implementation is near completion.
