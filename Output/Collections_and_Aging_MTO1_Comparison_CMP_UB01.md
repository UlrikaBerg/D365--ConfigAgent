# Customer Collections and Aging — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No collection letters, collection agency activity, customer transactions, or posting were run.

## Summary

UB01 has a five-band aging period definition `SE_B2B` and a collection letter course `DUN-SE` (Swedish B2B Dunning Sequence). MTO1 has neither. Customer parameters in both companies generate collection letters by transaction, update the letter code on posting, do not ignore payments/credit memos, and do not refer accounts to a collection agency. UB01 excludes disputed transactions from collection-fee calculations; MTO1 does not. No collection-agency fees or grace periods exist in either environment.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Aging period definition | `SE_B2B`: current, 30, 60, 90, 90+ days with green-to-red indicators | No aging definition | Source-only aging bands |
| Collection letter course | `DUN-SE` — Swedish B2B Dunning Sequence | No course | Source-only sequence header |
| Collection-letter parameters | Aging definition `SE_B2B`; generation by transaction; update on posting; ignore payments/credits No; exclude disputed from fee Yes; collection agency referral No | Aging definition blank; same except exclude disputed from fee No; referral No | Aging definition missing and disputed-fee flag differs |
| Collection agency fees | 0 | 0 | Match (empty) |
| Collection agency grace periods | 0 | 0 | Match (empty) |

## Disposition

No target changes were made. The source sequence is localized Swedish B2B setup; the aging bands and disputed-fee behavior affect customer collection policy. Align only after confirming that dunning/aging and dispute handling are intended for MTO1. No collection letters or other customer activity were executed.
