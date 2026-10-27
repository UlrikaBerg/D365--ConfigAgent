# Credit Management — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No configuration was changed; no customer credit data, holds, releases, orders, or transactions were touched.

## Summary

Both companies have Credit Management parameters and both have `Skip credit check = No`. CMP/UB01 has a more complete control configuration: cross-company checking, payment-term increase checks, confirmation, post-release editing, and blank-expiry handling are enabled; it also has four credit groups, five risk classifications, two blocking rules, and three reason codes. These are absent in MTO1. Cash-discount rankings match. No account statuses or insurance coverage types were found in either company.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Credit Management parameters | `Skip credit check = No`; cross-company check Yes; check payment-term increase Yes; allow confirmation Yes; allow order edit after release Yes; allow blank credit-limit expiry Yes; blocking base invoices outstanding | `Skip credit check = No`; the listed controls are No; same blocking base | Material control-setting differences; align only after policy review |
| Credit management groups | A: Low Risk – 1,000,000 SEK; B: Medium Risk – 250,000 SEK; C: High Risk – 50,000 SEK; D: Blocked – 0 SEK | No groups | Missing in target; source labels encode credit limits, so validate target currency/policy before copying |
| Risk classifications | A Low (0–25); B Medium (26–60); C High (61–90); D Blocked (91–100); E Attans (-100 to -1) | No risk classifications | Missing in target; `Attans` source label retained exactly in report, likely needs business review before any migration |
| Blocking rules | Credit limit expired: block, All accounts, release sales order Yes, 0% threshold/grace; Credit limit used: block, All accounts, release sales order Yes, 100% threshold, 0 grace | No rules | Missing in target; significant order-control behavior, do not enable without approved policy |
| Reason codes | `APPROVED` (Release), `CANCELLED` (Hold), `RECHECK` (Hold) | No reason codes | Missing in target |
| Cash-discount ranking | `1D20` rank 0; `2D10` rank 0 | Same two codes/ranks | Match |
| Customer account statuses | No rows | No rows | Match (empty) |
| Insurance coverage types | No rows | No rows | Match (empty) |

## Relationship to the earlier AR decision

The earlier user-approved AR decision was to enable credit checks for sales orders and free-text invoices. In these Credit Management parameters, `Skip credit check = No` in both environments, so neither configuration explicitly skips checks. However, MTO1 does not have the source's blocking rules or related control settings. The previous AR setting and this module's block rules are distinct configuration layers; do not infer that MTO1 has the same blocking behavior as CMP/UB01.

## Follow-up before implementation

- Confirm the intended order-hold policy for expired and used credit limits, plus cross-company and payment-term-increase checks.
- Confirm the currency and actual limits represented by the source group descriptions before copying group labels/records; do not assume all customer limits should be SEK-valued in MTO1.
- Review the source risk group E name (`Attans`) with the business before any copy.
- No user action is required for this comparison pass. MTO1 remains unchanged. No orders, holds/releases, posting, or tests were run.
