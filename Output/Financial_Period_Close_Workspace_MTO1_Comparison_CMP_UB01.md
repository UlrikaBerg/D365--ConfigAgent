# Financial Period Close Workspace — CMP/UB01 to Standard-Temp/MTO1 comparison

**Compared:** 2026-10-27  
**Source:** CMP/UB01 (read-only)  
**Target:** Standard-Temp/MTO1  
**Scope:** Workspace and template-task configuration discovery only. No close schedule/project instances were inspected, created, started, completed, or otherwise acted on.

## Findings

| Area | CMP/UB01 | Standard-Temp/MTO1 | Result |
|---|---|---|---|
| Financial period close workspace menu item | `LedgerPeriodCloseProjectWorkspace` is available | `LedgerPeriodCloseProjectWorkspace` is available | Available in both; menu availability does not prove that a usable checklist is configured |
| Template task records | No rows returned from `PeriodCloseTemplateTasks` | No rows returned from `PeriodCloseTemplateTasks` | No source template tasks to copy; no target template tasks found |

## Disposition

No target changes were made. There is no source template-task baseline to transfer through the exposed entity. The requirement for a formal close checklist, four-business-day target, and AP → AR → GL sequence remains a design/build follow-up; it is not evidenced by the menu item alone. Close schedule instances and execution status were intentionally left untouched to honor the no-transaction/no-testing boundary.

Before establishing a close template, confirm the intended task list, responsible and approving roles, due dates, and legal-entity scope. Do not copy workers or employee assignments; role-based ownership should be designed separately.
