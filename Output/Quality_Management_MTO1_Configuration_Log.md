# Quality Management configuration — MTO1

**Date:** 2026-10-26  
**Source:** CMP / MH01 (read-only; user-directed check)  
**Target:** Standard-Temp / MTO1  
**Scope:** Quality Management is in scope. Source-backed configuration copied to MTO1; no quality orders, measurements, test execution, or transactions.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for these 11 Configuration items: `8512` Defect types; `8513` Calibration groups; `8514` Acceptance sampling chart; `8518` Measuring devices; `8520` Quality order priority; `8521` Test instrument tags; `8659` Test groups; `9668` Item sampling; `9671` Test instruments; `9672` Tests; and `9675` Quality groups. The MTO1 setup is copied and verified; the calibration tag's historical result was not copied and is documented as a prerequisite before future instrument use. Product-specific associations and item-quality-group assignments remain unchecked pending product master data. No quality orders or tests were run.

## Setup comparison

Read-only checks in CMP/MH01 found a small existing QM setup: test group `Measure` (description `Measurment group`, AQL 100, sampling `G0002`, non-destructive) with one test line, `Measurement` / `Dimensional check`; test type Integer, test instrument `Vernier Caliper`, unit `mm`, defect type `DIMENSION`, failure action Fail, manual measurement, and AQL index 0.40 / Major. MH01 also has sample type `Continous` (Continuous process), priority `1` (`1st Prio`), measuring device `Vernier Caliper`, and instrument tag `01` (`Vernier Caliper Measurement`, calibration required). MH01 has no sample associations, quality-check templates, item quality-group assignments, flexible sampling plans, test locations/departments, variable outcomes, or nonconformance codes/groups in the queried entities.

MH01's item sampling `G0002` is order-scoped, uses **Single** acceptance sampling with chart `ISO-2859`, inspection level `II`, minor/major/critical AQL values 6.5/0.40/0.65, sample inspection method None, and quantity specification Acceptance sampling with value 100. The source chart `ISO-2859` is validated in MH01. Its chart definition is not available in MTO1: the target acceptance-chart lookup was empty. The target `G0002` entry was only started as an unsaved form draft to inspect the fields; reopening the target Item samplings form showed an empty grid, confirming **no target QM record was persisted**. No CMP data was changed.

The source pattern has now been copied to MTO1 as recorded below. Product-specific sample associations and item quality-group assignments remain deferred because MTO1 has no released products. No CMP/MH01 records were changed.

## Dependencies

The MH01 test and sample definitions were replicated without inventing acceptance criteria. Product-specific sample associations and item quality-group assignments remain dependent on released product masters. No testing or UAT was performed.

## CMP/MH01 QM setup copied to MTO1 — 2026-10-26

All target writes used Standard-Temp/MTO1. CMP/MH01 was read-only.

| Setup | MTO1 result / verification |
|---|---|
| Acceptance sampling chart | Created `ISO-2859` / `Standard chart`; loaded D365's built-in `Inspection Standard ASQ Z1.4/ISO 2589-1` AQL chart template. Removed template level `S4` because CMP/MH01 includes only `I`, `II`, `III`, `S1`, `S2`, and `S3`. Template indexes are `0.065`, `0.10`, `0.15`, `0.25`, `0.40`, `0.65`, `1.0`, `1.5`, `2.5`, `4.0`, and `6.5`; lot-size ranges run from `2–8` through `500001–Unlimited`. Validated the target chart; form readback shows Validated = Yes. The source chart has the same name/description and selected standard ranges/indexes. |
| Item sampling | Created `G0002` / `G0002 Sampling`: Order scope, Single acceptance chart, chart `ISO-2859`, inspection level `II`, Minor/Major/Critical AQL `6.5` / `0.40` / `0.65`, sample inspection method None, Acceptance sampling quantity, value `100`. Readback also matches source process flags: Full blocking No, Per updated quantity Yes, Break count by item No, nth license plate 0, and warehouse/status/location/license-plate/batch/serial dimensions No. |
| Test instrument and tag | Created test instrument `Vernier Caliper` / `Measurement tool`, unit `mm`, precision `0`, tag required Yes, used for calibration Yes. Created target tag `01` / `Vernier Caliper Measurement`, available, calibration required Yes, periodic group `Periodic`, calibration method Periodic, calibration check Not allowed. Copied the source `CalibrationStartDate` (2026-03-23). D365 rejects inserts for the source tag's system-managed result, started/completed/approved, and next-calibration history fields. Target readback therefore has no copied calibration result and computes `NextCalibrationDate` = 2026-03-24 from the one-day periodic group. The source tag's own recorded next calibration was 2026-08-14. This test instrument tag must have its calibration status refreshed/approved before any future quality order or instrument use; no such use or calibration action was performed. |
| Calibration groups and measuring device | Created `Periodic` (periodic, Day, frequency 1) and `Usage` (usage, Test quantity, trigger 5) groups. Created measuring device `Vernier Caliper` with source description and instrument/tag link fields blank, matching MH01. |
| Test and defect types | Created test `Measurement` / `Dimensional check`, type Integer, instrument Vernier Caliper, unit mm, defect type `DIMENSION`. Copied all three MH01 AQL defect types: `DIMENSION` / Major, `COLOR VAR` / Minor, and `CONTAMINAT` / Critical. |
| Test group and priority | Created quality order priority `1` / `1st Prio`. Created test group `Measure` / `Measurment group`, AQL 100, sampling G0002, destructive No. Added sequence 10 `Measurement` / `Dimensional check`; verified Manual value determination, failure action Fail, defect DIMENSION / Major, AQL index 0.40, certificate-of-analysis inclusion Yes, batch-attribute update No, and Test group only default method. |

MH01 had no quality-check templates, sample associations, item-quality-group assignments, flexible sampling plans, test locations/departments, nonconformance codes/groups, or additional item-specific QM rows to copy. No product assignments were made because MTO1 currently has no released products. The target test instrument's calibration state is not ready for execution until current calibration status is entered through supported calibration procedures. No quality orders, measurements, tests, or UAT were created or run.

### Follow-up list

- **Instrument calibration history:** MTO1 tag `01` / `Vernier Caliper` has no imported calibration result/history and D365 computed its next calibration from the `Periodic` group. Before anyone uses the instrument for QM execution, an authorized calibration owner must perform/record calibration using supported D365 calibration procedures and confirm the next due date. This setup session did not record a calibration or change source history.
- **Product applicability:** When released products exist, decide which items receive quality groups and sample associations; no item assignments were made.
- **Beyond-source coverage:** Add inspection triggers, sample associations, templates, and nonconformance setup only if the business requires coverage beyond the current MH01 baseline.

## Inputs needed for the next configuration pass

The user directed copying the existing CMP/MH01 QM setup, and that source-backed configuration is now copied as detailed above. No additional input is needed for the replicated setup. Product-specific associations remain deferred until MTO1 has released products. Additional business input is only needed if the organization wants inspections beyond the MH01 pattern, for example:

- Inspection triggers: purchase receipt, production/report-as-finished, inventory transfer, sales return, or other required events.
- In-scope products/items and applicable product specifications (product master data is currently absent in MTO1).
- Test groups and test methods, including quantitative tests with minimum/maximum tolerances and qualitative outcomes.
- Sampling rules: sample quantity/frequency, acceptable quality level, and whether each test is destructive.
- Pass/fail disposition: inventory status and batch disposition to assign; whether failed stock is blocked or quarantined.
- Nonconformance categories/root causes and responsible workgroups/owners, if nonconformance management is required.

Do not invent values beyond the MH01 baseline or create placeholder product assignments.
