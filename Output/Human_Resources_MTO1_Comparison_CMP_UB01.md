# Human Resources — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Configuration comparison only. No workers, positions, departments, or employee records were copied or changed.

## Summary

The shared HR parameters and company-level HR parameters match on the sampled fields. Payroll parameter entities are empty in both companies. Benefits parameters exist globally in CMP/UB01 but not in Standard-Temp. CMP/UB01 has 10 department records while MTO1 has none; departments are organizational master data and were not transferred, consistent with the decision to defer better master data and employees.

| Setup area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Shared HR parameters | Worker/position actions No; departments not mandatory on positions; positions available by default; completed worker/position action deletion No; department-use check No; I-9 verification No | Same | Match |
| HR parameters | Copilot HR Manager/Employee No; recruitment experience Recruitment projects; cash payments No; electronic payments Yes; leaving-soon period 7 days | Same | Match for sampled fields |
| Payroll parameters | No row | No row | Match (empty) |
| Benefits parameters (global) | One row; life events No; hide legacy forms No; new-hire eligible No; enrollment period 0; default pay frequency blank | No row | Source-only global configuration; no change made |
| Departments (global organization master data) | 10 departments | 0 departments | Source-only master data; deliberately not copied |
| Position types, job types, job functions/families, employment categories, personnel action types | No rows in queried source entities | No source-backed configuration to copy | Match (empty) |

## Disposition

Configuration-only HR settings are aligned for the sampled parameters. Benefits setup and department/employee master data remain deferred until suitable target data and scope are available. No employee or department data was transferred, and no HR process tests or UAT were run.
