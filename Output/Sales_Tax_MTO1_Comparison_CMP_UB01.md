# Sales Tax — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No tax transactions, settlements, reports, or posting were run.

## Summary

Sales tax setup differs materially. CMP/UB01 has 29 tax codes, 7 sales tax groups, and 34 item sales tax groups; MTO1 has 18, 6, and 22 respectively. The Tax parameters row differs: both use Total calculation and Invoice date, but UB01 validates tax codes and treats tax-group intersection as Error, whereas MTO1 validation is No and intersection checking is None. UB01 also defaults item sales tax group `H-G`; MTO1 has no default. Both have one tax authority.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Tax parameters | Validate tax code Yes; intersection Error; default item tax group `H-G`; calculation Total, Invoice date | Validate tax code No; intersection None; default item group blank; calculation Total, Invoice date | Material difference in validation controls and default |
| Sales tax codes | 29 | 18 | Different code catalogs |
| Sales tax groups | 7 | 6 | Different group catalogs |
| Item sales tax groups | 34 | 22 | Different item tax mappings; prior Expense comparison also found source groups `H-G`/`H-S` absent in MTO1 |
| Tax authorities | 1 | 1 | Same count; not compared field-by-field |

## Disposition

No target changes were made. Tax codes/groups are jurisdictional and posting-sensitive; do not bulk-copy or change validation/defaults without country/tax design confirmation. The mismatch is also a prerequisite for the deferred Expense Management tax mappings. No tax calculation, settlement, posting, or UAT was performed.
