# Fiscal Calendar and Year-End Close — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No fiscal periods were opened/closed and no year-end close was run.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration items `5463` (Fiscal calendars), `5464` (Ledger calendars), `5510` (Ledger calendars setup), and `5512` (Year-end close template setup). The comparison below documents the existing 2026 calendar alignment and that no UB01 close template was identified. This records the completed baseline assessment; it does not assert extra fiscal years or a close checklist were configured. No periods were opened/closed and no year-end close was run.

## Summary

Both ledgers use a 12-month calendar year and have current fiscal year 2026. Target MTO1 has the single 2026 year in calendar `Fiscal`, while the UB01 ledger uses `FisCalend` with fiscal years 2020–2026. MTO1's ledger period structure has 14 periods for 2026; UB01 has 14 periods per year across seven years (98 total). Both have Period 0 permanently closed, periods 1–12 open, and period 13 on hold in the sampled periods.

The global fiscal calendar lookup has many additional years/calendars in CMP because it includes other legal entities, so this report is scoped to the UB01 ledger's calendar. Fiscal close groups/options returned in CMP belong to AS02 and LU01, not UB01; none are associated with MTO1.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Ledger calendar | `FisCalend`; SEK; BAS | `Fiscal`; SEK; BAS | Fiscal-year calendar name differs |
| Ledger fiscal years | 2020–2026; calendar year | 2026 only; calendar year | Target has no prior/future years in this ledger calendar |
| Ledger fiscal periods | 98 total; 14/year for 2020–2026 | 14 for 2026 | Current year structure aligns; target has shorter history/future horizon |
| Current-year period status (2026) | Period 0 permanently closed; 1–12 open; 13 on hold | Same | Match for sampled 2026 status pattern |
| Fiscal close groups | Two global groups in CMP, associated to AS02 and LU01 only | No groups | No UB01 close-group setup identified to copy |
| Fiscal close ledger options | Two global options in CMP for AS02 and LU01 only | No options | No UB01 close options identified to copy |

## Disposition

No changes were made. Do not copy close-group options from AS02/LU01 into MTO1 because they are company-specific setup tied to other ledgers. The annual calendar structure is already aligned for 2026; additional year creation/history is not inferred from source data for MTO1 without a scheduling decision. No close processing, journal posting, or testing was run.
