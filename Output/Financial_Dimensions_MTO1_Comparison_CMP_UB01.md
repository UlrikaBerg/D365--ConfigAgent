# Financial Dimensions and Account Structures — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No account structures, dimension values, or postings were changed.

## Summary

Both ledgers use active Balance Sheet and Profit & Loss account structures, but the structure names, segment orders, and segments differ. The source UB01 structures use five segments; MTO1 structures use seven, including custom dimensions `ProductGroup` and `GroupCompany`. Some financial dimension attributes also differ by name (`CostCenter` in UB01 vs `CostCenters` in MTO1), and UB01 has additional `LegalEntity`, `GroupCode`, `Property`, and `SalesStream` attributes. Delimiter settings match (hyphen).

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Ledger account structures | `UB01BS`, `UB01PL`: MainAccount–BusinessUnit–Department–CostCenter–Project | `MTO BS`, `MTO P&L`: MainAccount–BusinessUnit–CostCenters–Department–Project–ProductGroup–GroupCompany | Both active; segment order and allowed dimensions differ |
| Ledger links | UB01 ledger uses `UB01BS`/`UB01PL` | MTO1 ledger uses `MTO BS`/`MTO P&L` | Each ledger points to its own structures |
| Dimension attributes | BusinessUnit, CostCenter, Department, LegalEntity, ProductGroup, Project, GroupCode, Property, SalesStream | BusinessUnit, CostCenters, Department, ProductGroup, Project, GroupCompany | Different names and custom attribute sets |
| Custom dimension values (FinancialDimensionValues entity) | 32 rows: BusinessUnit 4, CostCenter 19, Department 7; Project values include MTO1/KB01 | 0 rows in the entity | No custom values to copy into target from this entity; business/master data intentionally deferred |
| Financial dimension sets | `MA + BU + DEP + CC` and `Main account set` | `Main account set` only | Source-only reporting/processing set |
| Dimension delimiter | Hyphen | Hyphen | Match |
| Advanced rule structures/rules queried | Not yet compared in this pass | Not yet compared in this pass | Out of current bounded comparison |

## Disposition

No changes were made. Financial dimensions are embedded in account structures, posting profiles, defaults, and master data; do not copy source structures over MTO1's existing active structures or rename `CostCenters` without confirming ledger design. The current structure definitions are materially different and should be reconciled in a dedicated design decision before changes. No values, account combinations, postings, or tests were transferred/run.
