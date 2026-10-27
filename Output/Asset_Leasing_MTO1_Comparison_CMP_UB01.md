# Asset Leasing — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No target setup was changed; no lease records, schedules, or transactions were copied.

## Comparison summary

| Setup area | CMP/UB01 source | Standard-Temp/MTO1 target | Result |
|---|---|---|---|
| Lease groups | `ROU-LEASE` — Right-of-Use Lease Group | No lease groups | Missing in target |
| Book setup | `IFRS-16` and `TAX-SE` | No book setup records | Missing in target |
| Lease journal parameters | Initial recognition `AL01`, monthly `AL03`, invoice `AL02`, modification `AL04`; manual classification override Yes; confirmed lease deletion No; cross-entity batch No | No lease journal parameter records | Missing in target |
| Required journal names | `AL01` and `AL03` are Asset leasing journals; `AL02` is Vendor invoice recording; `AL04` is Asset leasing. Voucher series match each name. | None of `AL01`–`AL04` exist | Journal prerequisites missing |
| Lease expense types | No records found | No records found | Match (empty) |
| Lease index rates | No records found | Not queried in company scope because this entity is global; source cross-company query was empty | Source has no rates |

### Source book details

- `IFRS-16`: IFRS 16 framework; Automatic lease classification; Current posting layer; no vendor payment; 12-month short-term threshold; low-value threshold 50,000; present-value/fair-value threshold 90%; lease-term/useful-life threshold 75%; leasing convention None.
- `TAX-SE`: Swedish Tax Lease Book; Finance lease type; Tax posting layer; no vendor payment. The source entity reports its accounting-framework enum label as IFRS 16. The book’s tax-specific purpose and configuration should be confirmed before copying rather than interpreting it as an approved MTO1 tax policy.

## Readout / next step

Asset Leasing has a meaningful source configuration but is not configured in MTO1. The source also has four lease records (count only); these are business/contract records and were not inspected or copied. Copying the setup would require target journal prerequisites and a decision whether the `TAX-SE` book belongs in MTO1. No user action is required for this comparison pass; keep the target unchanged until implementation is explicitly requested or policy decisions are available.
