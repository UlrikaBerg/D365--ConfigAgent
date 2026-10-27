# Foreign Trade / Intrastat — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No Intrastat declarations, transactions, or posting were copied or run.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `7043` (Foreign trade parameters) and `7048` (Transaction codes), corresponding to the approved source-backed setup below. The commodity-code entries remain explicitly excluded per user direction; other empty or country-specific foreign-trade deliverables remain unchecked. No work-item states or other environment flags were changed.

## Summary

CMP/UB01 has a populated country/region Intrastat setup (27 rows), 18 transaction codes, and two commodity code records. MTO1 has none of these. No transport methods, statistical procedures, ports, special movements, or state-level Intrastat codes were found in either company. The source also has a global commodity-code hierarchy role for `Intrastat`; that role/hierarchy is missing in MTO1 according to the PIM comparison.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Country/region Intrastat parameters | 27 | 0 | Missing in target; country-specific reporting configuration |
| Transaction codes | 18 | 0 | Missing in target |
| Commodity codes V2 | 2 | 0 | Missing in target; source records depend on the Intrastat commodity hierarchy |
| State Intrastat codes | 0 | 0 | Match (empty) |
| Transport methods | 0 | 0 | Match (empty) |
| Statistical procedures | 0 | 0 | Match (empty) |
| Ports | 0 | 0 | Match (empty) |
| Special movements | 0 | 0 | Match (empty) |
| Intrastat hierarchy role | UB01 has `Intrastat` commodity hierarchy | MTO1 has no Intrastat hierarchy role | Target prerequisite missing |

## Approved copy completed

Per user direction that general Foreign Trade setup may be copied, the following was created in Standard-Temp/MTO1 and read back:

- 27 Intrastat country/region parameter rows, including source country type, Intrastat code, currency, and block-list flag.
- 18 Intrastat transaction codes with source calculation/default values.
- Four missing global currencies required by the copied country parameters: CZK, HUF, PLN, and RON. They were created with CMP/UB01 name and zero-rounding/ordinary-rounding settings.
- Global `Intrastat` commodity hierarchy, its Commodity hierarchy role, and its single category node (`Intrastat`, code `10`) to provide the required structure.

**Commodity-code entries themselves were not copied**, per explicit user direction. Target readback confirms zero rows in IntrastatCommodityCodesV2. A create attempt could not set that entity's system-controlled company key and did not leave a persisted commodity-code row.

Other queried optional references (transport methods, statistical procedures, ports, special movements, state codes) were empty in CMP/UB01 and remain empty in MTO1. No Intrastat transactions were queried for migration or processed; no posting, report generation, or tests were run.
