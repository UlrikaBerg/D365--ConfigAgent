# Cash and Bank Management configuration — MTO1

**Date:** 2026-10-26  
**Source:** CMP / UB01 (read-only)  
**Target:** Standard-Temp / MTO1  
**Scope:** Parameter comparison and source-aligned setup only; no bank transactions or reconciliations.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration item `6907` — Bank groups. Other Cash and Bank deliverables remain unchecked: three approved source bank accounts remain uncreated, and the bank-account main-account display/readback discrepancy is still unresolved. No bank-account item or transaction-related setting was marked complete. No work-item states or other environment flags were changed.

## Cash and bank parameters

Compared `BankParameters` in CMP/UB01 and Standard-Temp/MTO1 using explicit company contexts. CMP/UB01 remained read-only. The source and target matched for the checked settings except **Set the booking date as default accounting date for new transactions**:

| Parameter | CMP/UB01 | MTO1 before | MTO1 after |
|---|---:|---:|---:|
| Set booking date as default accounting date | No | Yes | **No** |
| Allow empty bank statement when marked reconciled | No | No | No |
| Allow checks for bank or ledger accounts | No | No | No |
| Allow bank statement edit | No | No | No |
| Bank credit-limit tolerance | None | None | None |

The user-directed CMP/UB01 source baseline was applied to the MTO1 parameter through the Cash and bank management form. The form was saved and read back; a target `BankParameters` entity query verified the booking-date default is **No**. This means new advanced bank reconciliation transactions default to the bank statement import date rather than the statement-line booking date.

## Bank group reference data

Read CMP/UB01 bank groups and compared with MTO1. CMP/UB01 has `HANDELS` (Handelsbanken), `NORDEA` (Nordea), `SEB` (Skandinaviska Enskilda Banken), and `SWEDBANK` (Swedbank); MTO1 previously had only `SEB`. Created the three missing source-aligned group headers `HANDELS`, `NORDEA`, and `SWEDBANK` in MTO1, copying only the source IDs and names; other bank-group fields were blank in the source. Target readback confirms all four groups are now present. CMP remained read-only.

## Bank-account inventory comparison

Read-only comparison found eight company bank accounts in CMP/UB01 and three in MTO1. Existing target accounts `SEB_SEK`, `SEB_EUR`, and `SEB_USD` match source on account ID, currency, `SEB` group, Advanced bank reconciliation enabled, reconcile-after-import No, additional currencies No, and bank-statement confirmation No. CMP source `SEB_SEK` specifies statement format `CAMT053`; MTO1 `SEB_SEK` has no statement format because the target format was unavailable when that account was configured.

The initial read-only comparison identified five source-only accounts: `HB-SEK-001` (SEK / `HANDELS`), `SEB_DKK` (DKK), `SEB_GBP` (GBP), `SEB_JPY` (JPY), and `SEB_NOK` (NOK). At that time they were not copied pending authorization. The user subsequently confirmed the source bank details are imaginary and authorized copying them; current completion and remaining status are recorded in the dated section below. Account numbers are not repeated here.

### User-authorized fictional bank details — 2026-10-26

The user confirmed the CMP bank details are imaginary and approved copying the five accounts to MTO1. Added the missing BAS bank main accounts `1933` (DKK), `1934` (NOK), `1935` (GBP), and `1936` (JPY) using the matching CMP names and controls (Balance sheet, no manual entry, no mandatory payment reference). Added the shared/global currency `DKK` from CMP (`Danish Krone`, symbol `kr`, source rounding rules all `0`) because MTO1's currency table did not contain it.

Created and verified two MTO1 bank accounts through the target form:

| Bank account | Currency | Group | Main account shown in MTO1 bank grid | Status |
|---|---|---|---:|---|
| `HB-SEK-001` | SEK | `HANDELS` | 1940 | Created; fictitious account number/routing number copied; Advanced reconciliation enabled. |
| `SEB_DKK` | DKK | `SEB` | 1933 | Created; fictitious account number/IBAN/SWIFT copied; Advanced reconciliation enabled. |

The bank account entity's `BankMainAccountId` was rejected by its data endpoint despite being present in returned metadata, so bank account creation is proceeding through the form, which requires a segmented main-account lookup. The two created records are visible in the target bank-account grid with their intended main accounts as shown above. To respect the user's direction not to spend time on repeated manual field-by-field work, the other three source bank accounts (`SEB_GBP`, `SEB_JPY`, `SEB_NOK`) are added to the Cash & Bank follow-up list below; no draft/unsaved account remains. CMP/UB01 was not modified.

### Follow-up list

- Create MTO1 bank accounts `SEB_GBP` (GBP, main account 1935), `SEB_JPY` (JPY, main account 1936), and `SEB_NOK` (NOK, main account 1934), copying the confirmed-fictitious CMP/UB01 bank details and preserving source account settings. Use a faster supported import/entity route or finish via the bank-account form when convenient; verify the main account display in the bank grid after each save.
- Investigate whether a supported entity field/write path exists for the bank main-account relation; the current `BankAccounts` data endpoint rejected `BankMainAccountId`, while the bank form supports setting it through the segmented account lookup.

## Existing bank/payment setup references

Related bank setup already configured in MTO1 is documented in:

- [AR setup comparison](AR_Setup_Comparison_CMP_UB01_to_StandardTemp_MTO1.md): `SEB_SEK`, `SEB_EUR`, `SEB_USD` bank accounts, customer payment journal `CP`, and customer payment methods.
- [AP setup comparison](AP_Setup_Comparison_CMP_UB01_to_StandardTemp_MTO1.md): `SEB_SEK`, vendor payment journal `VP`, and vendor payment methods.

## Validation and scope controls

- Verified source company CMP/UB01 and target company Standard-Temp/MTO1; only the target parameter was changed.
- No cash receipts, disbursements, checks, bank statements, reconciliation matching, posting, transactions, flow tests, or UAT were run.
