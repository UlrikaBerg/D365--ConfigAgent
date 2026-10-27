# MTO1 number-sequence guide review and execution plan

**Reviewed:** 2026-10-25  
**Input:** `Documents\Copilot\Skapad\MTO1_Number_Sequence_Mapping_and_Reuse_Guide.xlsx`  
**Target:** Standard-Temp / MTO1. CMP/UB01 is not a target for this mapping.  
**Changes made:** None to number sequences.

## Guide contents

The workbook contains 406 mapped references:

- **213** are marked `Yes` for renaming/reformatting.
- **193** are marked `No` and should remain unchanged.
- Changes span 11 areas, including 29 Accounts Payable (AP) rows, 14 Bank, 15 GL, 21 Inventory, 19 Production, 26 PMA, 41 Warehouse, and other areas.
- Design rules propose internal module-prefixed formats, customer IDs `1#####`, vendor IDs `2#####`, and numeric-only external invoice/document IDs `#########`.
- The guide explicitly says to export target Number sequence code V2 and Number sequence references V2, preserve/rebuild target `ANNOTATEDFORMAT`, do not copy consumed counters blindly, and validate the resulting references and generated examples.

## Live target comparison

Queried MTO1 `NumberSequencesV2References` in Standard-Temp and compared AP examples with the guide's “Current sequence code”. The guide snapshot is **not a reliable current-state import source** for several important AP rows:

| Reference / data type | Guide current code | Live MTO1 V2 reference | Proposed guide code | Finding |
|---|---|---|---|---|
| `VendAccount` | `MTO1_AP01` | `Acco_50` | `AP23` | Guide snapshot stale/different; changes vendor identifiers to `2#####`. |
| `VendPaymVoucher` | `MTO1_AP03` | `Acco_58` | `AP27` | Guide snapshot stale/different; target journal `VP` currently uses `Acco_58`. Updating this reference requires coordinating the journal's voucher sequence code. |
| `PurchInternalInvoiceId` | `MTO1_AP02` | `Acco_66` | `AP13` / `#########` | Guide snapshot differs; proposed externally visible invoice format needs explicit business approval. |
| `PurchInternalCreditNoteId` | `MTO1_AP05` | `Acco_68` | `AP12` | Guide snapshot differs. |
| `PurchInternalPackingSlipId` | `MTO1_AP04` | `Acco_64` | `AP14` | Guide snapshot differs. |
| `PurchInvoiceVoucher` | `MTO1_AP02` | `Acco_72` | `AP16` | Guide snapshot differs. |
| `PurchPackingSlipVoucher` | `MTO1_AP04` | `Acco_70` | `AP18` | Guide snapshot differs. |
| `PurchCreditNoteVoucher` | `MTO1_AP05` | `Acco_76` | `AP09` | Guide snapshot differs. |
| `PurchMarkupVoucher` | `MTO1_AP06` | `Acco_78` | `AP17` | Guide snapshot differs. |

The live target journal `VP` is configured with target-local voucher series `Acco_58`, offset bank `SEB_SEK`, and no payment generation before posting. The number-reference entity query does not expose the sequence definition's current next value, annotated format, continuity, range, or usage state.

## Safety decision

**Do not import the guide workbook as-is.** The current-code mismatches mean it may be based on an older target snapshot. The 213 proposed changes also include externally communicated vendor and invoice identifiers. Renaming/reformatting those can affect new vendor IDs, invoices, credit notes, and other document numbers. Existing document numbers will not be rewritten, but future number assignment behavior would change.

No number-sequence rows have been created, updated, or deleted.

## Recommended execution order

1. **Refresh target exports first:** export `Number sequence code V2` and `Number sequence references V2` from Standard-Temp/MTO1. Keep the source-package exports read-only and preserve all raw fields, especially annotated formats, status, bounds, next value, continuity/cyclical/manual settings, scope, and reference datatype.
2. **Reconcile the guide to live data:** join by `(ScopeType, ScopeValue, DataTypeName)`; compare current sequence code and configuration. Resolve every stale snapshot and duplicate proposed code before generating an import file.
3. **Separate decisions by risk:** approve internal numbering changes separately from customer/vendor/invoice-visible numbers. Keep externally communicated identifiers unchanged unless AP/procurement/business owners explicitly approve the proposed patterns and confirm external trading-partner, document, legal, and integration requirements.
4. **Protect numbering state:** preserve the current next available value and any consumed ranges. Never reset or reuse numbers. Rebuild `ANNOTATEDFORMAT` from the MTO1 export structure; do not string-replace `MTO1` or copy source annotated formats.
5. **Create/update sequence definitions before references:** stage and validate the definitions, retain existing scope and number-sequence properties unless the approved mapping specifically changes them, then update references only to existing validated target sequence codes.
6. **Reconcile dependent setup:** update journal names and payment methods only after their target sequence references exist. In particular, if `VendPaymVoucher` is moved from `Acco_58` to `AP27`, update journal `VP` to that validated MTO1-local sequence at the same controlled time.
7. **DMF preflight and application:** use separate controlled packages (number sequence definitions first, references next); truncation disabled. Review staging errors and record counts before applying. Do not run a package containing unapproved vendor/customer/external invoice sequence changes.
8. **Validate without posting:** read back every changed reference and sequence definition, verify all references resolve, and create only non-posting/sample number allocations where safe. Confirm the next value and format. No journal, invoice, payment, or other financial transactions are part of this change.

## Decisions needed before implementation

- Approve or reject the 213 `Yes` changes, preferably first by module/area. AP has 29 proposed changes.
- Explicitly decide whether to change vendor account IDs from the live `Acco_50` sequence to format `2#####`.
- Explicitly decide whether externally communicated invoice/credit-note IDs should become numeric-only `#########`.
- Confirm the desired treatment of the current MTO1 `VP` journal sequence (`Acco_58`) if `VendPaymVoucher` is proposed to change to `AP27`.
- Provide/identify the fresh MTO1 DMF exports so current definitions, annotated formats, counters, and code mappings can be validated before import.
