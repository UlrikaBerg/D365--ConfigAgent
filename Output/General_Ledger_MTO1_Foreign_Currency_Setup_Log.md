# General ledger foreign-currency setup — MTO1

**Date:** 2026-10-25  
**Target:** Standard-Temp / MTO1  
**Scope:** Configuration only; no transactions, posting tests, or UAT.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `5491` (Currency exchange rates), `5492` (Currency revaluation accounts), `5496` (Exchange rate types), `5503` (Journal names), and `5507` (General ledger parameters). These areas have MTO1 setup evidence below. No fiscal-calendar, account-structure, or other GL work items were changed; no work-item states or other environment flags were altered.

## Completed configuration

- Created shared exchange-rate type **Default** (description: “Default global rate”). The integrated **Riksbanken** rate type was intentionally not copied or enabled.
- Added exchange rates from the approved CMP/UB01 **Default** source setup for MTO1's foreign transaction currencies against SEK:

| From | To | Effective from | Effective through | Rate |
|---|---|---|---|---:|
| EUR | SEK | 2026-01-01 | 2154-12-31 | 10.52 |
| USD | SEK | 2026-01-01 | 2026-09-30 | 9.2 |
| USD | SEK | 2026-10-01 | 2154-12-31 | 10.7241 |

- Updated MTO1 ledger accounting exchange-rate type to **Default**.
- Set ledger currency revaluation defaults to **Realized gain 3960**, **Realized loss 7960**, **Unrealized gain 3960**, and **Unrealized loss 7960**. These active BAS accounts already existed and have the same descriptions and intended roles as in UB01.
- Left reporting-currency rate type, financial gain/loss fields, and currency-specific revaluation overrides blank, consistent with the source ledger and current MTO1 setup. The ledger uses SEK as both accounting and reporting currency.

## Verification

After configuration, live MTO1 reads confirmed the **Default** exchange-rate type, all three listed rates and effective periods, the ledger rate type and all four gain/loss account assignments, and active BAS accounts 3960 and 7960. The currency-specific `CurrencyRevaluationAccountsV2` list remains empty, so ledger-level defaults apply.

## Scope and caveats

- Exchange-rate types and rates are **global/shared setup** in this environment; the Default type and rate rows are not limited to MTO1. Their company-wide impact should be considered if additional legal entities use the same global exchange-rate catalog.
- Rates were copied from the source environment's Default schedule as setup values. No independent market-rate validation or automated rate integration was performed.
- No Riksbanken integration setup, main-account revaluation flags, account structures, AR/AP parameters, currency-specific overrides, transactions, or tests were changed/performed.

## Reference

Microsoft Learn, [Foreign currency revaluation for General ledger](https://learn.microsoft.com/dynamics365/finance/general-ledger/foreign-currency-revaluation-general-ledger): ledger exchange-rate type and realized/unrealized gain/loss accounts provide defaults when currency-specific accounts are not configured.

## General ledger journals and parameter alignment — 2026-10-25

### Journal names

Created and read back three source-equivalent general ledger journal names in MTO1:

| Name | Type | Voucher sequence | Offset | Approval |
|---|---|---|---|---|
| `Daily` | Daily | `GL02` | Ledger | Off |
| `ALLO` | Allocation | `GL02` | Ledger | Off |
| `PE` | Periodic | `GL02` | Ledger | Off |

`GL02` is MTO1's own `AdvancedLedgerEntryVoucher` sequence; source sequence `UB_DP` was not copied. Existing `CP` and `VP` journal names were retained. Bank, fixed-asset, leasing, project, payroll, subscription-billing, and AP workflow journals were not copied because those are module-specific or require separate scope decisions.

### General ledger parameters

After comparing the live MTO1 and UB01 parameter forms, the following low-risk source settings were applied to MTO1 and verified after reopening the form:

- **Interrupt in case of error account:** Yes (was No).
- **Extended ledger journal:** Yes (was No). This changes the journalizing report sort to date/time rather than journal number.

Initially held for clarification, then changed to match UB01 after the user's explicit approval:

- **Allow multiple transactions within one voucher:** **Yes** (was No), matching UB01. The control warns that Microsoft does not recommend enabling it because of accounting and reporting impacts; the change was made only after explicit user approval.
- **Maximum penny difference** and **maximum penny-rounding in the reporting currency:** both **1.00** (were 0.00), matching UB01.

After saving the form, it was refreshed and read back in MTO1; both the multiple-transactions option and the 1.00 rounding limits persisted. Other compared settings matched; no change was made to them. No transactions, tests, or UAT were run.
