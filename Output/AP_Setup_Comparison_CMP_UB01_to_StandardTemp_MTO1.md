# Accounts payable setup comparison — CMP/UB01 → Standard-Temp/MTO1

## Latest execution status — 2026-10-26

**AP configuration status: Closed for the approved scope.** Remaining policy differences are intentionally deferred; payment-file generation is out of scope.

### Azure DevOps deliverable update — 2026-10-27

In Azure DevOps **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for these six Configuration work items: `6601` Accounts payable parameters; `6582` Matching policy; `6584` Methods of payment; `6585` Cash discounts; `6611` Vendor posting profiles; and `6614` Terms of delivery (11 Incoterms created and verified in MTO1). No other AP items, environment flags, work-item states, or projects were changed. The field’s visible label is MTO1; its internal Azure DevOps reference name remains `Custom.MLS1`.

User-approved decisions applied in MTO1: vendor approvals remain **disabled**; **Require SWIFT and IBAN for non-US vendors** is now **No**. The IBAN/SWIFT setting was saved and re-opened for verification. CMP/UB01 remains read-only. Other vendor/tax/payment-term and prepayment-profile mappings not explicitly approved remain unchanged.

### CMP/UB01 vendor-parameter readback — 2026-10-26

Returned to CMP/UB01 as the read-only source and compared the vendor parameters with MTO1. The following match in both environments: SWIFT/IBAN requirement No; product receipt ledger posting Yes; invoice matching validation Yes; discrepancy handling Allow with warning; automatic header matching Yes; overall invoice-total matching Yes with 1% tolerance; three-way matching; automatic product-receipt matching Yes with 24 attempts; automatic imported-invoice workflow submission No; automatic settlement No; and cash discount on credit notes Yes. Vendor approval differs intentionally (CMP Yes, MTO1 No) per user direction.

Additional source/target differences identified, not changed: CMP uses `PREPAY` in both prepayment posting-profile parameters while MTO1's two references are blank; CMP automatically applies prepayments to imported invoices and blocks follow-up automation after application failure, while MTO1 automatic application is No (failure blocking is Yes); CMP automatically creates imported invoice lines and overrides imported tax for pending invoices and invoice journals, while MTO1 has these options No. These affect invoice automation and rely in part on a target prepayment-profile decision, so no settings were copied in this pass.

Component-level invoice-total controls also differ: CMP enables subtotal, sales-tax, and invoice-amount matching at 5% each; MTO1 has those component controls disabled while its overall total-matching setting remains enabled at 1%. No component-level changes were made pending AP policy review. CMP/UB01 remained read-only, and no invoices, payments, workflows, transactions, or tests were run.

User-approved scope applied to target **MTO1** only. Source **CMP/UB01** remains unchanged. Existing naming differences for vendor groups and tax groups were retained; COD and prepayment posting profile were left unchanged as requested. No destructive operations or transactions were performed.

Additional approved follow-up completed: main accounts `2447`, `1931`, and `1932`; bank group `SEB`; bank account `SEB_SEK`; vendor payment journal `VP`; vendor payment methods `BTRF` and `ISO20022`; and cash discounts/payment terms already detailed below. The source-only 20-day and 21-day payment terms were added without changing existing MTO1 names. The target journal uses MTO1's newly mapped voucher sequence `AP27`.

| Item | MTO1 result | Verification |
|---|---|---|
| Main account `2447` | Created in chart `BAS`, name `Ankomst registrering`, balance-sheet account, posting type default, manual entry allowed | Target query read back `BAS/2447` and account properties |
| Main accounts `1931`, `1932` | Created in chart `BAS` as `Bankkonto EUR` and `Bankkonto USD`; balance-sheet accounts; manual entry prohibited, matching CMP/UB01 | Target query read back both accounts and key properties |
| Bank group `SEB` | Created with source name `Skandinaviska Enskilda Banken` | Target query confirmed group record |
| Bank account `SEB_SEK` | Created from CMP setup: SEK, main account `1930`, group `SEB`, active, advanced bank reconciliation enabled, statement name `SEB`, account number/IBAN/SWIFT copied per user confirmation that they are imaginary | Target query confirmed account exists and key settings. CAMT053 was omitted because target lacked that bank-statement format; the first create was rejected and created no record, then retry without that optional format succeeded. |
| Vendor cash discounts `1D20`, `2D10` | Created with source percentages/terms, Net method, vendor account `4731`, customer account `3731` | Target query read both rows back |
| Payment terms `20`, `21` | Created as 20 and 21 days Net | Target query read both rows back |
| MTO1 vendor parameters | Updated to match CMP on invoice totals matching = Yes, three-way matching = Yes, automatic product receipt matching = Yes, invoice totals tolerance = 1% | Target readback confirmed all four values |
| Vendor posting profile `STD` — `DOM`, `EU`, `IC`, and `IMP` lines | DOM uses 2440/1930/2447/2448; EU uses 2440/1931; IC uses summary 2860; IMP uses 2440/1932 | Target query read all four lines back |
| Vendor payment journal `VP` | Created with target voucher sequence `AP27` (MTO1 `VendPaymVoucher` sequence), bank offset `SEB_SEK`, vendor disbursement type | Target query read back `VP`, bank offset, and sequence code `AP27` |
| Vendor payment method `BTRF` | Created as electronic payment using `SEB_SEK` and journal `VP`; electronic reporting disabled as in source | Target query read back method and references |
| Vendor payment method `ISO20022` | Configured as electronic payment, account type Bank, payment account `SEB_SEK`, journal `VP`, Generic ER enabled, provider Microsoft, ER configuration `ISO20022 Credit transfer (SE)`, invoice aggregation, bank-offset validation enabled | Target readback confirmed all listed fields. User confirmed payment-file generation is not required; no file was generated or transmitted. |

### Still blocked / not changed

- No remaining EU/IMP posting-profile blocker: main accounts `1931` and `1932` were created in MTO1 BAS and the corresponding `STD` / `EU` and `STD` / `IMP` lines were created and read back.
- ISO20022 method is configured and read back against `ISO20022 Credit transfer (SE)`. Payment-file generation is out of scope per user instruction; no file was generated or transmitted.
- CMP journal uses voucher series code `UB_VP`; MTO1 `VP` now uses target-local sequence `AP27` for `VendPaymVoucher`. No source number-sequence code was copied.
- Target IBAN/SWIFT-required setting is now disabled per the user's instruction; re-opened form readback confirmed No. Vendor approvals are also intentionally disabled per the user's instruction.
- Prepayment profile remains MTO1 `PRE`; CMP `PREPAY` was not renamed or substituted.
- Vendor-group and tax-group code differences remain as-is. No source group/tax records were renamed or overwritten.

The MTO1 ISO20022 method was configured in a later continuation as noted above. The prepayment profile remains `PRE`; no change was made.

**As of:** 2026-10-26  
**Mode:** Read-only comparison followed by user-approved, non-destructive MTO1 updates described above.

> **Historical status note:** Earlier comparison sections below reflect the initial read-only review and have been superseded by the latest execution status above. The latest status table and blockers are authoritative.

## Scope and routing

- **Source:** CMP sandbox, legal entity **UB01** (`dynamics365-cmp-sandbox`).
- **Target:** Standard-Temp, legal entity **MTO1** (`dynamics365`).
- Queried live entity sets in each environment with explicit company context. Returned deep links confirmed the respective hosts and companies.
- Comparison covers vendor parameters, vendor posting profiles and lines, vendor groups, payment terms, cash discounts, vendor payment methods, and related sales-tax groups.
- Main-account, bank-account, journal, and ledger dependency checks were started but the query batch was cancelled before results returned; these references remain unverified in the target.

## Summary

| Area | CMP/UB01 source | Standard-Temp/MTO1 target | Assessment / suggested action |
|---|---|---|---|
| Vendor parameters | Default profile `STD`; terms `30`; prepayment profiles `PREPAY`; receipt posting enabled; invoice matching, invoice-total matching, three-way matching, automatic receipt matching, vendor approvals enabled; IBAN/SWIFT not required. | Default profile `STD`; terms `30D`; prepayment profiles blank; receipt posting enabled; invoice matching enabled; invoice-total matching, three-way matching, automatic receipt matching, and vendor approvals disabled; IBAN/SWIFT required. | Material policy differences. Confirm invoice controls, approvals, prepayment handling, and bank-detail policy with AP/control owners before proposing any change. Keep target IBAN/SWIFT requirement unless explicitly approved otherwise. |
| Vendor posting profile headers | `STD` (Standard posting profil), `PREPAY` (Prepayment); cancel and auto-settlement enabled. | `STD` (Standard), `PRE` (Förskott); cancel and auto-settlement enabled. | Names differ; do not assume `PREPAY` maps to `PRE`. Confirm which profile target AP parameters and payment workflows should use. |
| Vendor posting profile lines | `STD` has Group lines: `Dom` → summary `2440`, settle `1930`, offset `2447`, arrival `2448`; `EU` → summary `2440`, settle `1931`; `IC` → summary `2860`; `Import` → summary `2440`, settle `1932`. `PREPAY` has an All line with blank accounts in the exposed entity. | `PRE` has an All line with blank accounts. No `STD` lines returned. | Target appears to lack the source standard group-specific lines. Before copying, resolve group-code mappings and verify all referenced main accounts exist in the MTO1 ledger chart. Do not import source lines until target references are validated. |
| Vendor groups | `Dom` / Domestic vendor, tax `DOM-VE`; `EU`, tax `EU-VE`; `IC`, no tax group; `Import`, tax `FOR-VE`. Each defaults to terms `30`. | `DOM` / Domestic Vendors, tax `DOMV`; `EU`, tax `EUV`; `IC`, no tax group; `IMP`, tax `IMV`. No default terms populated. | Likely conceptual counterparts for `Dom`↔`DOM` and `Import`↔`IMP`, but confirm vendor assignment semantics. Tax IDs differ; validate tax codes and jurisdictions before mapping. Decide whether to populate group defaults with target's `30D` term. |
| Payment terms | `0`, `1`, `3`, `7`, `10`, `14`, `20`, `21`, `30`, `ADV`, `COD`. `30` is 30 days; `ADV` is COD/prepayment; `COD` is cash-on-delivery. | `0D`, `1`, `3D`, `7D`, `10D`, `14D`, `30D`, `30D + LM`, `45D`, `60D`, `90D`, `Förskott`. `30D` is default in vendor parameters; `Förskott` is COD. | Codes are not a direct one-to-one match. Map by due-date and payment behavior: likely `30`→`30D`, `ADV`→`Förskott`; `COD` requires business confirmation because the target also has a distinct `0D`. Source `20`/`21` lack exact target equivalents. |
| Cash discounts | `1D20` = 1% within 20 days; `2D10` = 2% within 10 days. Both use vendor discount account `4731`, Net discount method, offset to main account. | No cash-discount records returned. | Candidate to add only after confirming codes, target account `4731`, and effective tax/discount treatment. |
| Vendor payment methods | `BTRF` and `ISO20022`, both point to bank account `SEB_SEK` and journal `VP`; ISO20022 has electronic reporting enabled. | No vendor payment methods returned. | Do not copy yet. Verify target bank account `SEB_SEK`, payment journal `VP`, currency, payment file/ER format, and bank-specific configuration first. |
| Vendor tax groups | `DOM-VE`, `EU-VE`, `FOR-VE`; descriptions indicate domestic, EU, and foreign vendors. All returned `EUTrade=No`. | `DOMV`, `EUV`, `IMV`; descriptions indicate domestic, EU, and import vendors. All returned `EUTrade=No`. | Potential functional matches by description, but confirm tax-code membership and country/jurisdiction behavior. IDs alone do not establish equivalence. |

## Proposed source-to-target mapping worksheet

Use this as the working proposal for review. “Proposed” mappings are not approved imports. Equivalent business meaning is prioritized over identical codes; no source/target records have been changed.

| Setup object | CMP/UB01 source | Standard-Temp/MTO1 candidate | Confidence | Proposed target action / condition |
|---|---|---|---|---|
| Default vendor posting profile | `STD` | `STD` | High | Keep target `STD`; add the missing source-equivalent Group lines after validating target accounts and vendor groups. |
| Prepayment posting profile | `PREPAY` (header plus All line with blank ledger accounts) | `PRE` (header plus All line with blank ledger accounts) | High, based on names and current line shape | Treat `PREPAY` as candidate alias for `PRE`. Confirm with AP owner, then set MTO1 prepayment profile parameters to `PRE` and retain target code `PRE`; do not create duplicate `PREPAY` unless required by integrations. |
| Vendor group: domestic | `Dom` — Domestic vendor | `DOM` — Domestic Vendors | High | Map source group relations to target group `DOM`; compare vendor membership before transferring group posting lines. |
| Vendor group: EU | `EU` — EU vendors | `EU` — EU vendors | High | Direct code match; verify vendor membership, then map directly. |
| Vendor group: intercompany | `IC` — Intercompany vendors | `IC` — Intercompany Vendors Imp | High | Direct code match; confirm target intercompany vendor population and tax treatment. |
| Vendor group: foreign/import | `Import` — Import vendors | `IMP` — Import vendors | High | Map source `Import` group relations to target `IMP`; confirm import tax and vendor membership. |
| Vendor tax group: domestic | `DOM-VE` — Domestic vendor | `DOMV` — Domestic vendors | Medium-high | Candidate mapping. Compare tax codes, tax direction, settlement and reporting setup before using on target vendors. |
| Vendor tax group: EU | `EU-VE` — EU vendor | `EUV` — EU vendors | Medium-high | Candidate mapping. Validate EU tax-code membership and reporting behavior. |
| Vendor tax group: foreign/import | `FOR-VE` — Foreign vendor | `IMV` — Import vendors | Medium | Candidate only; “foreign” and “import” may differ by jurisdiction. Confirm country scope and tax codes. |
| Default payment term | `30` — 30 days | `30D` — 30 days | High | Map default vendor terms `30` → `30D`; verify invoice due-date calculation. |
| Payment term | `0` — 0 days, Net/COD method | `0D` — 0 days, COD method | Medium | Candidate only; verify cash-payment flag and whether same-day terms mean cash on delivery in the business process. |
| Payment term | `1` — 1 day | `1` — 1 day | High | Direct match by code and duration. |
| Payment term | `3` — 3 days | `3D` — 3 days | High | Map by duration; code differs. |
| Payment term | `7` — 7 days | `7D` — 7 days | High | Map by duration; code differs. |
| Payment term | `10` — 10 days | `10D` — 10 days | High | Map by duration; code differs. |
| Payment term | `14` — 14 days | `14D` — 14 days | High | Map by duration; code differs. |
| Payment term | `ADV` — advance/COD | `Förskott` — advance/COD | Medium-high | Candidate mapping after validating prepayment process and payment-method behavior. |
| Payment term | `COD` — cash on delivery | `0D` or `Förskott` | Low / unresolved | Do not map yet. Target has both a zero-day COD method and a separate advance term; confirm whether source COD means pay on receipt or pay before shipment. |
| Payment term | `20` — 20 days | `20` — 20 days | High | **Created and verified** in MTO1 as 20 days, Net. |
| Payment term | `21` — 21 days | `21` — 21 days | High | **Created and verified** in MTO1 as 21 days, Net. |
| Payment term | — | `30D + LM`, `45D`, `60D`, `90D` | Target-only | Retain unless target owners identify them as unused; do not remove. |
| Cash discount | `1D20` — 1% within 20 days; account `4731` | `1D20` | High | **Created and verified** in MTO1. Target accounts `4731` and `3731` are present in BAS. |
| Cash discount | `2D10` — 2% within 10 days; account `4731` | `2D10` | High | **Created and verified** in MTO1. Target accounts `4731` and `3731` are present in BAS. |
| Payment method | `BTRF` — Bank transfer; bank `SEB_SEK`; journal `VP` | `BTRF` | High | **Created and verified** after creating target `SEB_SEK` bank account and `VP` vendor payment journal. |
| Payment method | `ISO20022` — Credit Transfer (SE); bank `SEB_SEK`; journal `VP`; ER enabled | No matching method returned | Medium; ER package dependency | Configure only after confirming target bank, journal, payment-format/ER configuration, and outbound payment-file requirements. |
| Invoice matching / workflow controls | Invoice matching, invoice totals, 3-way matching, automated receipt matching, and vendor approvals enabled | Invoice matching, invoice totals, 3-way matching, and automated receipt matching enabled; vendor approvals disabled | Partial | The three matching controls and invoice-total tolerance are **updated and verified**. Vendor approvals remain off pending workflow/owner review. |
| Bank-detail validation | IBAN/SWIFT not required in source | IBAN/SWIFT required in target | Compliance decision | Keep stricter target validation by default. Change only with compliance approval. |

### Proposed posting-line map (conditional on target account validation)

| CMP/UB01 profile line | Proposed MTO1 profile line | Proposed accounts | Condition |
|---|---|---|---|
| `STD`, Group `Dom` | `STD`, Group `DOM` | Summary `2440`; settle `1930`; offset `2447`; arrival `2448` | Confirm account `2447` and all referenced accounts exist in MTO1's active chart and that the group relation targets MTO1 `DOM`. |
| `STD`, Group `EU` | `STD`, Group `EU` | Summary `2440`; settle `1931` | Confirm MTO1 `1931` exists and is the intended EUR liquidity account. |
| `STD`, Group `IC` | `STD`, Group `IC` | Summary `2860` | Confirm intercompany vendor and ledger treatment. |
| `STD`, Group `Import` | `STD`, Group `IMP` | Summary `2440`; settle `1932` | Confirm MTO1 `1932` exists and is the intended USD liquidity account. |
| `PREPAY`, All | `PRE`, All | Source line accounts blank | Preserve blank line unless AP owner provides intended prepayment ledger accounts; configure parameter profile reference to target `PRE` only after approval. |

**Account validation caveat:** source main accounts were found in CMP charts `BAS`/`UBBAS`. A preliminary Standard-Temp cross-company lookup returned chart `BAS` accounts `1930`, `2440`, `2448`, `2860`, `4731`; it did not return `1931`, `1932`, or `2447`. This is not yet a complete MTO1 ledger/chart applicability check. Treat the latter three as missing/unverified in the target until confirmed against MTO1's active chart. Main-account IDs are shared chart data, not company-owned rows.

## Worklist status

| Priority | Action | Status |
|---|---|---|
| 1 | Confirm source-to-target vendor group, tax group, term, and prepayment-profile mapping above | Proposed; awaiting review |
| 2 | Validate the AP ledger and target account availability (`2447`, `1931`, `1932`, plus the other referenced accounts) | Partially checked; final MTO1 ledger/chart check still needed |
| 3 | Validate target bank `SEB_SEK`, payment journal `VP`, currency, and ISO 20022 ER format | Not checked; prior dependency query was cancelled |
| 4 | Align vendor approval and IBAN/SWIFT policy | Completed per user direction: approvals No; IBAN/SWIFT requirement No |
| 5 | Produce an import-only DMF package for approved AP differences; keep truncate disabled and stage/validate before application | Not started |

No changes have been made to CMP/UB01 or Standard-Temp/MTO1.

## High-priority validation findings

1. **Invoice matching control differs.** CMP enables invoice-total matching, three-way matching, and automatic receipt matching; MTO1 does not. Microsoft describes three-way matching as comparing invoice price with PO price and invoice quantity with matched receipt quantity. Recommend AP process owner decide the intended control, then validate receipt practices, price tolerances, workflows, and purchase-item defaults before enabling anything.
2. **Workflow approval differs.** CMP has vendor approvals enabled while MTO1 has them disabled. Confirm active vendor workflows and operational ownership before changing this flag.
3. **Posting profile is the principal ledger risk.** CMP `STD` group lines reference `2440`, `2447`, `2448`, `2860`, and settlement accounts `1930`–`1932`. MTO1 uses chart `BAS`; the target lookup returned `2440`, `2448`, `2860`, `1930`, and `4731`, but did not return `2447`, `1931`, or `1932`. Do not copy the source `STD` lines until those missing target accounts are deliberately resolved.
4. **Payment method dependency is unresolved.** Source `BTRF` and `ISO20022` depend on `SEB_SEK` and journal `VP`. The canceled dependency-check batch means target availability was not established.
5. **Name similarity is insufficient for automatic mapping.** Vendor groups, tax groups, and terms use different identifiers. Map them by confirmed behavior and reference data, not by spelling alone.

## Recommended next steps

1. AP owner confirms target policy for vendor approvals, IBAN/SWIFT validation, prepayment profiles, and cash discounts. Invoice-total matching, three-way matching, automatic receipt matching, and the `1%` invoice-totals tolerance are now synchronized to CMP and verified in MTO1.
2. Validate target main accounts `2440`, `2447`, `2448`, `2860`, `1930`, `1931`, `1932`, `4731` against the target legal entity's active ledger chart and posting restrictions.
3. Confirm group mapping `Dom`→`DOM`, `Import`→`IMP`, and the tax group/code mappings. Check vendor records that use each group before changing group defaults.
4. Confirm payment-term equivalences and choose the handling of source-only `20` and `21`, and source `COD` versus target `0D`/`Förskott`.
5. Validate target `SEB_SEK`, `VP`, and the ISO 20022 electronic-reporting format; then decide whether to copy methods of payment.
6. Prepare DMF packages only for approved, mapped differences. Keep truncate disabled; validate/stage first; review counts and errors; obtain approval before applying target changes. No changes have been made.

## Source guidance

- Microsoft Learn, [Configure Accounts payable overview](https://learn.microsoft.com/dynamics365/finance/accounts-payable/accounts-payable-overview)
- Microsoft Learn, [Vendor posting profiles](https://learn.microsoft.com/dynamics365/finance/accounts-payable/vendor-posting-profiles)
- Microsoft Learn, [Accounts payable invoice matching validation](https://learn.microsoft.com/dynamics365/finance/accounts-payable/tasks/set-up-accounts-payable-invoice-matching-validation)
