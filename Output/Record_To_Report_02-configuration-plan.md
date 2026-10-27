# Record-to-Report Configuration Plan

**Process:** Record-to-Report (R2R)  
**Source Requirements:** Output/Record_To_Report_01-requirements.md  
**Implementation Template:** Processes/Implement_Record_To_Report.template.md  
**Skill Used:** .github/skills/record-to-report/SKILL.md  
**Date Created:** 2026-04-11  
**Target Legal Entities:** USMF (Master), USSE, DEMF, GBMF  
**Go-Live Scope:** All four legal entities live day one  

## Process Context

Record-to-Report (R2R) is the end-to-end business process for collecting, analyzing, and reporting financial data. It ensures accurate financial statements and compliance. The process includes defining accounting policies, managing budgets, handling cash and bank transactions, recording financial transactions, closing financial periods, and analyzing financial performance.

## Configuration Summary

High-level configuration needed: legal entities, chart of accounts, financial dimensions, fiscal calendar, posting profiles, currencies, intercompany accounting, general ledger journals, financial period close, financial reporting, audit and compliance controls.

## Sequencing and Dependencies

The implementation follows a strict first-to-last order as per the Record-to-Report skill. Each step has prerequisites that must be completed before proceeding. Dependencies are noted for each step.

### Step 1: Scope Lock And Readiness
**Goal:** Freeze scope and implementation inputs.  
**Prerequisites:** None  
**Dependencies:** Requirements from Output/Record_To_Report_01-requirements.md and template must be confirmed.  
**Actions:**
1. Parse template into structured setup checklist.
2. Map in-scope capabilities to BPC R2R areas.
3. Confirm legal entity scope: USMF, USSE, DEMF, GBMF.
4. Review Feature management for required features.
**Exit Criteria:** Scope matrix complete, no unresolved unknowns.

### Step 2: Create Legal Entity (Company)
**Goal:** Establish legal entity context.  
**Prerequisites:** Step 1 complete.  
**Dependencies:** Legal entity codes validated (all <=4 chars).  
**Actions:**
1. Create USMF (Master), USSE, DEMF, GBMF.
2. Configure names, countries, addresses, contact info.
**Exit Criteria:** Legal entities exist and active.

### Step 3: Create or Assign Number Sequences
**Goal:** Ensure number sequences for journals and accounts.  
**Prerequisites:** Step 2 complete.  
**Dependencies:** Legal entities created.  
**Actions:**
1. Run number sequence wizard for each legal entity.
2. Verify general journal, voucher, ledger accounts sequences.
**Exit Criteria:** Sequences active and assigned.

### Step 4: Set Up the Ledger (General Ledger Foundation)
**Goal:** Create initial ledger with currency and fiscal calendar.  
**Prerequisites:** Step 3 complete.  
**Dependencies:** Legal entities and number sequences ready.  
**Actions:**
1. Verify legal entity context (start with USMF).
2. Create ledger for each legal entity: name, chart of accounts (placeholder), accounting currency (USD for USMF/USSE, EUR for DEMF, GBP for GBMF), fiscal calendar.
**Exit Criteria:** Ledgers defined and linked.

### Step 5: Configure Fiscal Calendar (If Not Shared)
**Goal:** Establish period structure.  
**Prerequisites:** Step 4 complete.  
**Dependencies:** Ledgers created.  
**Actions:**
1. Create fiscal calendar: Jan-Dec, 12 periods + 13 for adjustments.
2. Assign to ledgers.
**Exit Criteria:** Calendars assigned, periods open.

### Step 6: Global Foundation Design (Shared Objects)
**Goal:** Establish shared accounting architecture.  
**Prerequisites:** Step 5 complete.  
**Dependencies:** Ledgers and calendars ready.  
**Actions:**
1. Create shared chart of accounts with 7-digit main accounts (ranges: 1000000-1999999 Assets, etc.).
2. Create financial dimensions: Department (mandatory P&L), Cost Center (mandatory P&L), Business Unit (optional), Project (optional).
3. Create account structures.
**Exit Criteria:** Main accounts, dimensions, structures created.

### Step 7: Link Account Structures to Ledger
**Goal:** Assign account structures to ledgers.  
**Prerequisites:** Step 6 complete.  
**Dependencies:** Main accounts and structures created.  
**Actions:**
1. Assign structures to each ledger.
2. Configure posting restrictions and dimensions.
**Exit Criteria:** Structures linked, no overlaps.

### Step 8: Legal Entity Ledger Configuration – Advanced Controls
**Goal:** Configure advanced ledger options.  
**Prerequisites:** Step 7 complete.  
**Dependencies:** Structures linked.  
**Actions:**
1. Configure reporting currencies, revaluation accounts, balancing dimensions, interunit accounts.
**Exit Criteria:** Ledgers fully configured.

### Step 9: Set Up a General Journal Name
**Goal:** Enable journal posting.  
**Prerequisites:** Step 8 complete.  
**Dependencies:** Ledgers complete.  
**Actions:**
1. Create journal name: GEN for general journal.
2. Configure optional settings.
**Exit Criteria:** Journal name active.

**Validation Checkpoint - Trial Posting**
1. Create test journal: Debit cash 100, Credit AP 100.
2. Post and verify voucher, trial balance.
**Exit Criteria:** Posting succeeds, balances correct.

### Step 10: Core Posting Governance
**Goal:** Control journal quality.  
**Prerequisites:** Step 9 complete.  
**Dependencies:** Journal names exist.  
**Actions:**
1. Configure additional journal names: Accrual, Allocation, Intercompany.
2. Configure controls, workflows, intercompany.
**Exit Criteria:** Journals configured, test posting succeeds.

### Step 11: Budgeting Baseline
**Goal:** Establish budget data model.  
**Prerequisites:** Step 10 complete.  
**Dependencies:** Posting governance ready.  
**Actions:**
1. Configure budgeting parameters, dimensions, models, codes.
2. Load initial budgets.
**Exit Criteria:** Budget entries update balances.

### Step 12: Budget Control (If In Scope)
**Goal:** Enforce spending control.  
**Prerequisites:** Step 11 complete.  
**Dependencies:** Budgeting baseline ready.  
**Actions:**
1. Configure budget control rules, thresholds.
2. Activate after testing.
**Exit Criteria:** Controls enforce policy.

### Step 13: Cash And Bank With Reconciliation Automation
**Goal:** Reliable cash management.  
**Prerequisites:** Step 12 complete.  
**Dependencies:** Budgeting ready.  
**Actions:**
1. Configure bank accounts, advanced reconciliation.
2. Set up statement import via ER.
**Exit Criteria:** Import and auto-match work.

### Step 14: Tax Setup And Settlement Controls
**Goal:** Complete indirect tax model.  
**Prerequisites:** Step 13 complete.  
**Dependencies:** Cash and bank ready.  
**Actions:**
1. Configure tax accounts, authorities, codes, groups.
**Exit Criteria:** Tax postings produce correct balances.

### Step 15: Financial Period Close Orchestration
**Goal:** Operationalize month-end close.  
**Prerequisites:** Step 14 complete.  
**Dependencies:** Tax setup ready.  
**Actions:**
1. Configure close workspace, templates, schedules.
**Exit Criteria:** Close schedule executable.

### Step 16: Consolidation, Elimination, And Year-End
**Goal:** Multi-entity and year controls.  
**Prerequisites:** Step 15 complete.  
**Dependencies:** Close orchestration ready.  
**Actions:**
1. Configure consolidation, eliminations, year-end.
**Exit Criteria:** Consolidation balances reconcile.

### Step 17: Financial Reporting Model
**Goal:** Deliver reporting structure.  
**Prerequisites:** Step 16 complete.  
**Dependencies:** Consolidation ready.  
**Actions:**
1. Define row/column/report definitions, trees, security.
**Exit Criteria:** Reports generate and reconcile.

### Step 18: End-To-End Validation And Handover
**Goal:** Verify process integrity.  
**Prerequisites:** Step 17 complete.  
**Dependencies:** All prior steps complete.  
**Actions:**
1. Execute UAT scenarios.
2. Log defects, finalize log.
**Exit Criteria:** All scenarios pass.

## Data Considerations

Master data: Legal entities, chart of accounts, dimensions, currencies, exchange rates, posting profiles, journals, security roles.  
Transactional: Opening balances.  
Entities: LegalEntityEntity, MainAccountEntity, etc.

## Security & Controls

Implement separation of duties, journal approvals, period close ownership, budget permissions, tax authorities, report security.

## Validation Steps

1. Post journal with dimensions, verify accounts.
2. Run intercompany, verify due-to/from.
3. Close period, verify restrictions.
4. Generate reports, verify balances.

## Risks / Dependencies

- Legal entities first.
- Incorrect dimensions affect reporting.
- Master data import before transactions.

## Open Items

None. All decisions captured.</content>
<parameter name="filePath">c:\Users\Ulrika.Bergstrom\OneDrive - Fellowmind Sweden\Documents\Agent VS\D365--ConfigAgent\Output\Record_To_Report_02-configuration-plan.md