# Procurement and Sourcing setup review — MTO1

**Date:** 2026-10-26  
**Source:** CMP / UB01 (read-only)  
**Target:** Standard-Temp / MTO1  
**Scope:** Read-only setup comparison; no purchasing transactions or tests.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration item `9024` — Procurement and sourcing Modes of delivery. The source-backed AIR, EXPRESS, OCEAN, and TRUCK modes were created and verified in MTO1 as described below. Procurement parameters remain unchecked because they were target-reviewed only, without source comparison or configuration changes. Vendor groups, tax/payment mappings, and procurement categories remain unchanged pending policy decisions.

## Findings

- **Vendor groups:** Both companies have four groups, but IDs, default payment-term values, and tax-group codes differ. MTO1's existing values were left unchanged; do not overwrite these local financial/tax settings from UB01.
- **Procurement categories:** Both environments have a populated Procurement hierarchy with substantial overlap. The hierarchy name and some parent labels differ (`Procurement` in UB01 vs. `Procurment` in MTO1; `Vendor invoices` vs. `Vendor invoice`). No category imports or hierarchy changes were made.
- **Delivery terms / Incoterms — 2026-10-26:** The user approved configuring the Incoterms but clarified that freight is not prepaid for every term and transportation charges will be added later. The live UB01 query returned 11 terms (CIF, CIP, CPT, CRF, DAP, DAT, DDP, EXW, FAS, FCA, FOB); all 11 were created in MTO1. MTO1 uses Prepaid for CIF/CIP/CPT/CRF/DAP/DAT/DDP and Collect for EXW/FAS/FCA/FOB, based on freight responsibility. Automatic transportation-charge transfer remains No. Target readback verified all 11 records and flags. Source values `CRF` and `DAT` were preserved exactly; CMP/UB01 was not modified.
- **Modes of delivery:** UB01 has AIR, EXPRESS, OCEAN, TRUCK, and XXXNA. Added AIR, EXPRESS, OCEAN, and TRUCK to MTO1 with source descriptions and blank transport/charge mappings, then verified readback. Excluded XXXNA because it is specifically marked for landed cost and that process is not in scope.

## Disposition

Vendor-group and procurement-category setup and payment/tax settings remain unchanged pending local policy mapping. Delivery terms are now configured as described above. No purchasing transactions, tests, or UAT were performed.

## Procurement parameters — MTO1 read-only review

Inspected the Procurement and sourcing parameters form in MTO1. Visible settings include default purchase type `Journal`, prompt quantity on document posting enabled, transfer prompt disabled, purchase-order change management disabled, and header-address/tax defaults disabled. No parameter was changed. The CMP/UB01 form menu did not expose this form through the available source connector, and no corresponding parameter entity was discoverable, so no source comparison is claimed. Review these target defaults with the procurement process owner before changing behavior.

## Vendor/AP parameter comparison — 2026-10-26

Read CMP/UB01 through the Accounts payable parameters form and compared the source values with Standard-Temp/MTO1 readback. CMP remained read-only; no parameter was changed in this comparison.

| Control | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Require SWIFT/IBAN for non-US vendors | No | No | Match; MTO1 is set per the user's explicit direction. |
| Vendor approvals | Yes | No | Intentional difference: user directed no vendor approval workflow; target No is retained. |
| Product receipt ledger posting | Yes | Yes | Match. |
| Invoice matching validation | Yes; allow with warning; automatic header status Yes | Same | Match. |
| Match invoice totals | Yes; tolerance 1%; three-way matching; automatic receipt matching Yes (24 attempts) | Same | Verified matches in the entity/form snapshot. |
| Invoice total components | Source form: subtotal, sales tax and invoice amount matching enabled, each at 5%; discount, charges and round-off matching disabled. | Target component options were not fully reconciled in this pass; target form/entity exposes an overall 1% total tolerance and overall invoice-total matching Yes. | Detailed component-level alignment remains unverified; no change made. |
| Prepayment posting profiles | `PREPAY` for payment-journal prepayments and vendor prepayment invoices | Both parameter references blank | Difference not changed; target profile `PRE` exists but mapping/configuration has not been approved. |
| Imported invoice automation | Auto-submit workflow No; auto-apply prepayment Yes; block follow-up on prepayment failure Yes; auto-create invoice lines Yes (ordered quantity); imported tax override Yes for pending invoices and invoice journals | Auto-submit No; auto-apply prepayment No; block follow-up on failure Yes; auto-create lines No; tax overrides No | Policy/feature differences; left unchanged. Prepayment automation also depends on selecting/configuring the target prepayment profile. |
| Settlement and credit-note defaults | Automatic settlement No; cash discount on credit notes Yes; credit-note-as-correction No | Same on visible source/target controls | Match. |

This section supersedes any inference that CMP/UB01 parameter values were unavailable. The source form is now accessible. Only the user-approved differences (vendor approvals No and SWIFT/IBAN No) are considered settled; all other parameter differences remain as recorded pending appropriate AP/process-owner direction. No invoices, payments, workflows, or tests were run.
