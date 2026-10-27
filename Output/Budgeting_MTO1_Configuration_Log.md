# Budgeting configuration — MTO1

**Date:** 2026-10-26  
**Source:** CMP / UB01 (read-only)  
**Target:** Standard-Temp / MTO1  
**Scope:** Budget setup comparison and model scaffold only; no budget transactions, journals, workflow submissions, posting, or tests.

## Azure DevOps deliverable update — 2026-10-27

In **Enterprise internal template**, set the MTO1 environment-complete flag to Yes and verified readback for Configuration item `7122` — Budget models. The source-aligned `BUDGET` model exists and was read back in MTO1. Other budgeting deliverables remain unchecked because budget codes and budget-journal/workflow design are not established. No work-item states or other environment flags were changed.

## Budget model

CMP/UB01 has one budget model: `BUDGET` / `Operating budget`, active, included in cash-flow forecasts, type Main, with submodel reference `BUDGET`. MTO1 initially had no budget models. Created `BUDGET` / `Operating budget` in MTO1 through the target Budget models entity, preserving active status and cash-flow inclusion. Target readback confirms type Main and submodel `BUDGET` as defaulted by F&O.

The Budget models entity endpoint rejected `Type` and `Submodel` as create properties despite those fields appearing in metadata. Creation without those unsupported properties succeeded; target readback verified the defaults match the source values. No source-side data was changed.

## Budget codes and parameters

No budget codes exist in either CMP/UB01 or Standard-Temp/MTO1. No code rows were invented. Compared visible budget parameters: both companies have transfer rules disabled, budget balance period Fiscal period, account structure derivation disabled, budget journal blank, and revenue zero-budget balance check None. No parameter changes were needed.

## Status and scope

The budget model scaffold is copied and verified. No budget register, forecast, allocation, journal, workflow, posting, cash-flow forecast, transactions, or tests were performed. Further budget setup should wait for approved budget codes, budget journal/workflow design, and actual budgeting requirements rather than create placeholders.
