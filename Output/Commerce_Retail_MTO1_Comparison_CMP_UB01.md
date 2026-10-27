# Commerce / Retail — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No configuration was changed; no POS, channel, sales, discount, or payment activity was run.

## Summary

CMP/UB01 has a company-level Retail parameter row; MTO1 has none. Most of the sampled source options are disabled, while MTO1 has no company row to compare. Global Retail shared parameters exist in both and match on sampled availability, fiscal integration, loyalty, price tracking, and Store Commerce options; Omni-channel payments differs. The source has one enabled/published 10% discount, but it has no associated price groups or discount lines. No Trade Allowance agreements exist in either company.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Retail parameters | Row exists; sampled payment aggregation, return tax, auto-settlement, discount posting, offline gift-card, and related options are No; default order type Sales order | No RetailParameters row | Company setup missing in target; decide whether Retail is in scope before configuring |
| Shared Retail parameters | Product availability optimized; inventory cache 180 seconds, delta cache 60 seconds; fiscal integration No; omni-channel payments Yes; loyalty points per line No; price tracking Yes; Store Commerce Copilot Yes | Same except omni-channel payments No | One feature difference; do not enable without channel/payment scope and target prerequisites |
| Periodic discount | `UB01-000002`, “10% customer discount”; Enabled and Published; SEK; valid 2026-03-20 through 2027-03-20 | No Retail discount records | Source-only promotional setup; no lines or associated price groups exist, so it appears incomplete and was not copied |
| Trade allowance agreements | No agreements | No agreements | Match (empty) |
| Call centers | No call center channels found | No source-backed call-center record to copy | No source setup identified |

## Disposition

No target changes are recommended from this source snapshot. Confirm whether Retail/Commerce is in scope before setting up the missing company-level parameters or enabling omni-channel payments. Do not copy the isolated discount: it is enabled/published but has no child lines or price-group assignments. No transactions, publishing, channel deployment, or testing were performed.
