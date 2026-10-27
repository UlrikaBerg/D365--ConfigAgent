# Accounts receivable setup comparison — CMP/UB01 → Standard-Temp/MTO1

**Date:** 2026-10-26  
**Mode:** Read-only AR comparison plus approved in-scope standard posting-profile setup.  
**Source:** CMP/UB01 (unchanged). **Target:** Standard-Temp/MTO1.

## Status

The `STD` customer posting profile header already exists in MTO1. Its four source-equivalent group lines have been added and read back. Missing EUR/USD currencies and bank accounts, the customer payment journal `CP`, and five source-equivalent customer payment methods have also been added and read back. The ISO20022 `camt.054` import configuration is now selected for `SEPA-EUR` in the MTO1 payment-method form, saved, then reopened; the generic electronic import checkbox remains Yes and the selected configuration displays `ISO20022 Camt.054` / `camt.054`. No file import or payment was run. MTO1 currently has zero customer records; CMP/UB01 has 36.

### Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration work items `6105` (Cash discounts), `6107` and `6139` (Methods of payment; duplicate catalog entries for the same configured setup), and `6130` (Customer posting profiles). The flags reflect the completed MTO1 records and verified settings documented below. No AR item states, other environment flags, or other projects were changed. The `MSBPC.scope` and remaining policy-dependent AR deliverables were left untouched.

### User-approved credit settings — 2026-10-26

Set and reopened MTO1 Credit and collections parameters to verify **Check credit limit on sales order = Yes** and **Check credit limit on free text invoice = Yes**. Also changed the customer credit-limit type from **None** to **Balance+All**, matching CMP/UB01's live `CustomerParameters` value. No transactions or credit-check tests were run.

## Standard customer posting profile

| CMP/UB01 group | Target group | Summary account | Settlement account | MTO1 result |
|---|---|---:|---:|---|
| `Dom` | `DOM` | 1510 | 1930 | Added and verified |
| `EU` | `EU` | 1510 | 1931 | Added and verified |
| `Export` | `EXP` | 1510 | 1932 | Added and verified |
| `IC` | `IC` | 1560 | — | Added and verified |

Target BAS contains all referenced accounts `1510`, `1560`, `1930`, `1931`, and `1932`. The account numbers and descriptions were checked against the live charts. Group equivalences are by business meaning; tax-group identifiers remain distinct and were not changed.

## Other AR setup comparison

### Customer parameters

| Setting | CMP/UB01 | MTO1 | Assessment |
|---|---|---|---|
| Default posting profile | `STD` | `STD` | Match |
| Revenue, discount, and consumption posting defaults | Item | Item | Match |
| Cash-flow terms of payment | `30` (30 days) | `3D` (3 days) | Difference; do not change without policy confirmation |
| Prepayment posting profile | `ADVANCES` | blank | Difference; target header `ADVANCES` is not configured |
| Credit limit check on sales order | Yes | No | Credit-control policy decision required |
| Credit limit check on free-text invoice | Yes | No | Credit-control policy decision required |
| Credit note posted as correction | No | Yes | Accounting policy decision required |
| Customer tax group mandatory | No | No | Match |
| Cash discount on credit notes | Yes | Yes | Match |
| Discount calculation on posting | No | No | Match |

### Customer groups

| CMP/UB01 group | Target MTO1 group | Source tax group | Target tax group | Status |
|---|---|---|---|---|
| `Dom` | `DOM` | `DOM-CU` | `DOMC` | Likely counterpart; tax-group membership not validated |
| `EU` | `EU` | `EU-CU` | `EUC` | Same group ID; tax-group membership not validated |
| `Export` | `EXP` | `FOR-CU` | `EXC` | Likely counterpart; confirm foreign/export jurisdiction treatment |
| `IC` | `IC` | blank | blank | Same group ID |

Customer group payment terms are blank in both environments. Do not set group defaults based only on the terms available.

### Payment terms

- Source terms include `0`, `1`, `3`, `7`, `10`, `14`, `20`, `21`, `30`, `ADV`, and `COD`.
- Target equivalents by duration include `0D`, `3D`, `7D`, `10D`, `14D`, `20`, `21`, and `30D`; target also has `30D + LM`, `45D`, `60D`, `90D`, and `Förskott`.
- Source `COD` is explicitly cash on delivery; target `0D` is zero-day Net/COD enum, while `Förskott` is advance/COD. Keep the distinctions until business confirms the intended semantics.

### Cash discounts

`1D20` (1% within 20 days) and `2D10` (2% within 10 days) match in both environments. Both use Net method and customer discount account `3731`; no AR cash-discount update is needed.

### Customer payment methods

- CMP/UB01 has `BANKGIRO` and `PLUSGIRO` using `SEB_SEK` and journal `CP`; `SEPA-EUR` uses `SEB_EUR`; `SWIFT-USD` uses `SEB_USD`; `TRANSFER` uses `SEB_SEK` without a journal.
- MTO1 now has all five methods and the `CP` journal. `SEB_EUR` and `SEB_USD` bank accounts were created with the source's fictional/test bank details and linked to BAS accounts `1931`/`1932`. EUR and USD were missing from the global currency catalog, so standard EUR/USD currency definitions were added; all four dependencies read back successfully.
- Created methods: `BANKGIRO` and `PLUSGIRO` (electronic, `CP`, `SEB_SEK`); `SEPA-EUR` (`CP`, `SEB_EUR`); `SWIFT-USD` (`CP`, `SEB_USD`); and `TRANSFER` (no journal, `SEB_SEK`). Other four methods match the source's non-ER configuration.
- `SEPA-EUR` now has the downloaded **ISO20022 camt.054** import configuration selected in the Customer methods of payment form. The record was saved and reopened to verify the generic electronic import checkbox and configuration names. No payment file was imported.

## Remaining AR decisions / dependencies

1. Confirm credit-note correction posting policy before changing the target setting.
2. Decide whether to configure an `ADVANCES` prepayment profile for MTO1 and set the customer-parameter reference.
3. Validate tax codes and jurisdiction membership for `DOM-CU`→`DOMC`, `EU-CU`→`EUC`, and `FOR-CU`→`EXC` before assigning target groups to customers.
4. Map source payment terms by due-date and cash/advance behavior; retain target-only terms.

**No customer master data, AR parameters, customer groups, cash discounts, or tax-group definitions were modified.** AR setup changes in this continuation are limited to the four live-validated `STD` posting-profile lines, required global currencies, bank accounts, `CP` journal, and the five customer payment methods. CAMT.054 form attachment remains pending verification.
