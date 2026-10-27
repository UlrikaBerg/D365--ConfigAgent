# MTO1 number-sequence V2 reconciliation

**Date:** 2026-10-25  
**Source guide:** `MTO1_Number_Sequence_Mapping_and_Reuse_Guide.xlsx`  
**Live target:** Standard-Temp / MTO1  
**Status:** All 213 rows marked “Change? = Yes” across the workbook have been applied or resolved without a code change, and read back in MTO1. Rows marked “Change? = No” remain unchanged.

## Correct DMF entities confirmed

The supplied guide's entity checklist is correct. The live Data management entity catalog exposes:

- **Number sequence code V2** — DMF entity `SequenceV2Table`, OData entity set `SequenceV2Tables`.
- **Number sequence references V2** — DMF entity `NumberSequencesV2Reference`, OData entity set `NumberSequencesV2References`.

Both V2 entities are available in the target and source connections. The V2 reference entity exposes primary key `(ScopeType, ScopeValue, DataTypeName)` and fields including `NumberSequenceCode`, `ReuseNumbers`, and reference/scope IDs. The V2 code entity exposes `(NumberSequenceCode, ScopeType, ScopeValue)` and `Format`, `AnnotatedFormat`, `Next`, `Smallest`, `Largest`, `InUse`, `Continuous`, `Cyclical`, `Manual`, and related controls.

## Baseline findings before AP implementation

The guide has **406 proposed mapping rows**, with **213 marked “Change? = Yes”**. Its AP-area sheet has **29 proposals**. However, live MTO1 V2 reference assignments do not match the guide's stated “Current sequence code” for **10 of those AP data types**. The guide appears to reference an earlier or different MTO1 state for these rows. Therefore, it is unsafe to import the workbook as-is or generate a blanket replacement package.

| AP data type | Guide says current code | Live MTO1 V2 reference | Guide proposal | Review flag |
|---|---|---|---|---|
| `OneTimeSupplierAccount` | `Acco_52` | `Acco_52` | `AP01` | Baseline matches |
| `PurchAdvanceApplicationVoucher` | `Acco_82` | `Acco_82` | `AP02` | Baseline matches |
| `PurchAdvanceVoucher` | `Acco_80` | `Acco_80` | `AP03` | Baseline matches |
| `PurchAgreementId` | `Purc_17` | `Purc_17` | `AP04` | Baseline matches |
| `PurchaseOrderId` | `Purc_5` | `Purc_5` | `AP05` | Baseline matches |
| `PurchaseOrderVoucher` | `Acco_74` | `Acco_74` | `AP06` | Baseline matches |
| `PurchCommitmentNumber_PSN` | `Budg_6` | `Budg_6` | `AP07` | Baseline matches |
| `PurchCORPackingSlipId` | `Purc_21` | `Purc_21` | `AP08` | Baseline matches |
| `PurchCreditNoteVoucher` | `MTO1_AP05` | `Acco_76` | `AP09` | **Baseline mismatch** |
| `PurchDebitNoteVoucher_MY` | `Acco_98` | `Acco_98` | `AP10` | Baseline matches |
| `PurchId` | `Purc_3` | `Purc_3` | `AP11` | Baseline matches |
| `PurchInternalCreditNoteId` | `MTO1_AP05` | `Acco_68` | `AP12` | **Baseline mismatch** |
| `PurchInternalInvoiceId` | `MTO1_AP02` | `Acco_66` | `AP13` | **Baseline mismatch; proposed external numeric-only format** |
| `PurchInternalPackingSlipId` | `MTO1_AP04` | `Acco_64` | `AP14` | **Baseline mismatch** |
| `PurchInternalRFQId` | `Purc_13` | `Purc_13` | `AP15` | Baseline matches |
| `PurchInvoiceVoucher` | `MTO1_AP02` | `Acco_72` | `AP16` | **Baseline mismatch** |
| `PurchMarkupVoucher` | `MTO1_AP06` | `Acco_78` | `AP17` | **Baseline mismatch** |
| `PurchPackingSlipVoucher` | `MTO1_AP04` | `Acco_70` | `AP18` | **Baseline mismatch** |
| `PurchReqConsolidationOpportunityId` | `Purc_15` | `Purc_15` | `AP19` | Baseline matches |
| `PurchReqVoucher` | `Purc_19` | `Purc_19` | `AP20` | Baseline matches |
| `PurchRFQCaseId` | `Purc_9` | `Purc_9` | `AP21` | Baseline matches |
| `PurchRFQId` | `Purc_11` | `Purc_11` | `AP22` | Baseline matches |
| `VendAccount` | `MTO1_AP01` | `Acco_50` | `AP23` | **Baseline mismatch; proposed externally visible vendor IDs `2#####`** |
| `VendCloseVoucher` | `Acco_60` | `Acco_60` | `AP24` | Baseline matches |
| `VendExchAdjVoucher` | `MTO1_AP07` | `Acco_56` | `AP25` | **Baseline mismatch** |
| `VendorElectronicPaymentReference` | `Acco_104` | `Acco_104` | `AP26` | Baseline matches |
| `VendPaymVoucher` | `MTO1_AP03` | `Acco_58` | `AP27` | **Baseline mismatch; AP payment journal now references `Acco_58`** |
| `VendPromissoryNoteID` | `Acco_54` | `Acco_54` | `AP28` | Baseline matches |
| `VendRecurrenceInvoiceId` | `Acco_106` | `Acco_106` | `AP29` | Baseline matches; proposed external numeric-only format |

The `VendPaymVoucher` difference was especially important: before implementation, MTO1's `VP` vendor payment journal used `Acco_58`. The journal was updated to `AP27` with the AP mapping, and its code and resolved sequence record were verified after the change.

## Live target sequence-state checks

The target V2 sequence code records for many AP-related current codes are present. Examples verified from MTO1:

- `Acco_56` (vendor exchange-adjustment voucher): `MTO1-#########`, next/smallest `130000000`, largest `139999999`.
- `Acco_58` (vendor payment voucher): `MTO1-#########`, next/smallest `140000000`, largest `149999999`.
- `Acco_60` (vendor close voucher): `MTO1-#########`, next/smallest `150000000`, largest `159999999`.
- `Acco_70` (purchase packing-slip voucher): `MTO1-#########`, next/smallest `100000000`, largest `109999999`.
- `Acco_72` (purchase invoice voucher): `MTO1-#########`, next/smallest `110000000`, largest `119999999`.
- `Acco_74` (purchase-order voucher): `MTO1-#########`, next/smallest `110000000`, largest `119999999`.
- `Acco_76` (purchase credit-note voucher): `MTO1-#########`, next/smallest `120000000`, largest `129999999`.
- Most displayed sequence rows report `InUse=No`, but that alone is **not permission to reset**. Existing references and ranges must still be preserved unless an approved design explicitly replaces them.
- Before implementation, proposed `AP01`–`AP29` code rows did not exist in MTO1; they have since been created and validated. The old target codes were left in place rather than deleted.

## AP implementation completed

- Created MTO1 `AP01`–`AP29` under `ScopeType=DataArea`, `ScopeValue=MTO1`; all 29 definitions were read back successfully.
- Updated all 29 matching `NumberSequencesV2References` rows to their proposed AP code; readback confirmed every reference and retained `ReuseNumbers=No`.
- Preserved each live target `Next`, `Smallest`, `Largest`, preallocation/continuous settings, and other sequence controls, except for the guide's `VendAccount` format which requires a five-digit numeric segment. MTO1 has zero vendors; `AP23` therefore uses a fresh `1`–`99,999` range for the requested `2#####` format.
- The guide's six-digit format proposals were invalid for 11 sequences whose live target ranges start at nine-digit values (100,000,000–160,000,000). F&O rejected those formats during validation. To preserve counters/ranges without resetting them, `AP06`, `AP09`, `AP10`, `AP16`, `AP17`, `AP18`, `AP20`, `AP24`, `AP25`, `AP26`, and `AP27` were created with nine numeric placeholders. Their codes and prefixes match the guide; their format widths were corrected to fit the existing ranges.
- Updated MTO1 journal `VP` from voucher series `Acco_58` to `AP27`; readback confirmed the journal resolves to the new sequence record.
- No number values were generated/consumed during validation. Old sequence definitions remain in place and were not deleted.

## GL implementation completed

- Created `GL01`–`GL15`, then updated all 15 corresponding GL references; live readback confirmed all references and all 15 code records.
- Preserved each existing target counter, range, and sequence controls, including continuous/cleanup settings for `GL01` and `GL11`.
- `SubledgerJournalNum` (`GL13`) had a nine-digit target range (1–999,999,999), so its format is `GL13-#########` rather than the guide's six-placeholder format. This retains the live range without resetting it.
- No number values were generated/consumed during validation. Old sequence definitions remain in place and were not deleted.

## FA implementation completed

- Created `FA01`–`FA06`, then updated all six corresponding fixed-asset references; readback confirmed all codes and references. `AssetLeaseLeaseId` retains `ReuseNumbers=Yes`.
- The guide's as-is baseline differed from live MTO1 for `AssetId` (`Fixe_3`, not `Fixe_2`), `AssetLeaseImpairmentProposalId` (`Leas_8`, not `Leas_31`), and `TransferSequenceNumber` (`Fixe_5`, not `Fixe_4`). The new references were mapped from the live state to the guide's proposed FA codes.
- `AssetLeaseImpairmentProposalId`, `AssetLeaseIndexRevalueProcessId`, and `AssetLeaseTerminationProposalId` had seven-digit target ranges. Their formats use seven numeric placeholders to preserve the ranges; the guide's six-placeholder proposal was too short.
- No number values were generated/consumed during validation. Old sequence definitions remain in place and were not deleted.

## BANK implementation completed

- Created `BANK01`–`BANK14` and updated all 14 corresponding bank references; readback confirmed every mapping and code.
- Preserved the target next numbers, ranges, preallocation settings, and other sequence controls. `BankReconcileVoucher`'s current 4-digit range remains intact; its new six-placeholder format supports that range.
- `BankRemittanceFileIdVend` was reconciled in this BANK batch and now references `BANK10`; it was intentionally left untouched during the earlier AP batch.
- No number values were generated/consumed during validation. Old sequence definitions remain in place and were not deleted.

## PROD implementation completed

- Created `PROD01`–`PROD19` and updated all 19 production references; readback confirmed every reference and code.
- Preserved manual-entry behavior on `BOMId` (`PROD01`) and `PmfFormulaId` (`PROD08`). `ProductReceiptId` (`PROD18`) uses eight numeric placeholders to fit its existing 1–99,999,999 range.
- All other target ranges and allocation settings were retained. No sequence numbers were consumed; old code definitions were not deleted.

## AR implementation completed

- Created `AR01`–`AR32` and updated all 32 corresponding AR references; readback confirmed all references, code records, and reuse flags.
- All 32 guide baseline codes matched the live MTO1 reference assignments.
- MTO1 has zero customers. For the proposed external customer-account format `1#####`, `AR03` uses a five-digit numeric segment with range 1–99,999.
- Eleven formats were widened to fit preserved target ranges: `AR02`, `AR05`, `AR07`, `AR08`, `AR10`, `AR12`, `AR15`, `AR21`, `AR27`, `AR29`, and `AR31`. The numeric widths are 7–9 digits depending on each live range.
- No number values were generated/consumed during validation. Old sequence definitions remain in place and were not deleted.

## IM implementation completed

- Created `IM01`–`IM21` and updated all 21 corresponding inventory references; readback confirmed all mappings and sequence records.
- The guide's as-is baseline differed for `InventTransArchiveVoucherId`: live MTO1 used `Inve_50`, not the guide's `Inve_527`; the new reference now points to `IM17`.
- `InventSettleTransId` (`IM15`) uses nine numeric placeholders to preserve the existing 1–999,999,999 range. `ItemId` (`IM21`) retains manual-entry behavior.
- No number values were generated/consumed during validation. Old sequence definitions remain in place and were not deleted.

## OTHER implementation completed

- `InvoiceId` (`Sale_16`), `MCRRoyaltyVendInvoiceId` (`Acco_92`), and `TrvExpInvoiceId` (`Trav_10`) already used the guide's proposed codes, so no reference reassignment was needed. Updated the three formats to numeric-only `#########`; readback confirmed all formats and the original counters/ranges remain intact.

## PMA implementation completed

- Created `PMA01`–`PMA26` and updated all 26 project-management references; update operations succeeded.
- The guide's current-code baselines matched live MTO1 for all 26 references.
- Preserved the existing target counters/ranges and allocation controls. Seven- to nine-digit widths were retained where required, including voucher ranges at 170,000,000–210,000,000.

## TAX implementation completed

- Created `TAX01`–`TAX07` and updated all seven tax references; update operations succeeded.
- Preserved target counters/ranges and allocation settings. `TAX02` uses eight numeric placeholders for its 1–99,999,999 range; `TAX05` uses nine for 1–999,999,999.

## WHS implementation completed

- Created `WHS01`–`WHS41` and updated all 41 warehouse references; readback confirmed all code assignments and sequence records.
- The guide's baseline differed for `WMSJournalId`: live MTO1 was `Inve_60`, not guide-listed `Inve_52`; it now maps to proposed `WHS38`.
- Preserved ranges and allocation controls. Formats were sized to support the target ranges; `WHS32` retains continuous numbering, cleanup, and 24-hour cleanup interval from `Ware_46`.

## Deferred scope

- All 213 guide rows marked “Change? = Yes” have now been addressed. Some were already at the proposed code and needed only a format change (`OTHER`).
- The other 193 mapping rows marked “Change? = No” were left as-is for later, per the user's instruction.
- Old sequence definitions were retained; none were deleted. No sequence numbers were generated during validation.

## Additional pre-import checks

- A live MTO1 query returned **zero vendor records**, so the proposed `VendAccount` range `2#####` does not collide with current vendor account values in this legal entity. This does not establish compatibility with future integrations or any vendor records later imported from another system.
- A live reference scan found no shared assignments among the AP references. `BankRemittanceFileIdVend` has now been moved to `BANK10` as part of the BANK-area implementation.
- The DMF **Import** workspace opened in MTO1, but its “Add template” lookup returned no templates. Following the user's choice of the fastest efficient route, all approved changes were applied through the corresponding V2 OData entities: code creation, reference updates, three same-code format updates, and the existing VP journal voucher-series update. No truncate or package import was used.

**Scope note:** This completes the 213 flagged changes only. The remaining 193 rows marked “Change? = No” have not been changed and can be handled later if requested.
