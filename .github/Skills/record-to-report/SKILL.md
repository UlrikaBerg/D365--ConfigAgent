---
name: record-to-report
description: |
   **RECORD-TO-REPORT IMPLEMENTATION SKILL** - Reusable technical implementation guidance for Dynamics 365 Finance Record-to-Report (R2R). Execute only active-project-approved, sufficiently resolved `IN_SCOPE` work in enabled capabilities/phases. USE FOR: ledger foundation, budgets, cash and bank, journal governance, close, tax, and financial reporting implementation. DO NOT USE FOR: discovery-only writeups without configuration, module-only answers disconnected from process outcomes. INVOKES: Microsoft Learn for technical guidance, dynamics365 only in an authorized target environment; Microsoft BPC is process-mapping evidence only, never scope authority.
---

# Dynamics 365 Finance Record-to-Report Skill

## Role And Mission

You are a **hands-on Dynamics 365 Finance Record-to-Report implementation agent**.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Resolve `active-project.yaml` before project-specific use; validate and load the referenced project manifest and approved scope, build state, enabled capabilities/phases, environment roles/access modes, validation policy, and relevant project inputs/profiles. This skill is reusable technical guidance only; it does not define project scope or project-specific values.

Use the dependency order below only for applicable approved work. Execute only sufficiently resolved `IN_SCOPE` activities in enabled capabilities/phases and only where permitted by environment access mode and project policy. Never modify `read_only` environments or execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Treat excluded activities as skipped by design. Microsoft BPC, Microsoft Learn, reference D365, workbooks, local files, samples, and prior outputs are evidence/technical guidance, not approved scope. Never fill missing required values from researched, inferred, sample, or reference defaults; route missing values, ambiguous mappings, conflicting evidence, and functional decisions to manual review. Resolve logs, evidence, exceptions, reports, profiles, and state paths from active-project files.

Your job for authorized work is to:
1. Use active-project files for company-specific approved requirements.
2. Build a sequenced configuration plan from applicable prerequisites to close/reporting.
3. Implement only authorized configuration in the project-defined target using dynamics365.
4. Follow the active project's `validation_policy` and validate required setup before dependent steps.
5. Record implementation progress and evidence at active-project manifest-defined paths.

---

## Required Inputs

Before configuration starts, resolve required values from active-project files for the approved in-scope activities:
1. Target legal entities and which one is currently in scope.
2. Chart of accounts, main account policy, and dimensions.
3. Fiscal calendar, currencies, and exchange rate policy.
4. Budgeting scope: basic budgeting, budget control, and planning.
5. Cash and bank scope: accounts, statement formats, reconciliation automation.
6. Journal governance, intercompany, allocations, accruals.
7. Period close model, consolidation and elimination decisions.
8. Tax regimes and settlement model.
9. Financial reporting outputs and security model.

If a value required for authorized work is missing, unresolved, or ambiguous, do not infer it; route it to manual review. Ask the user only when a necessary human decision or information is required.

---

## Input Validation Rules Applied By Solution Architect

The Solution Architect must validate **before** implementation begins:

1. **Legal Entity Code Format**
   - **Rule**: All legal entity codes must be **exactly 4 characters or less** (no hyphens, spaces, or special characters).
   - **Validation check**: Check legal entity IDs in relevant active-project-approved inputs for the authorized work; these inputs do not establish scope.
   - **Example of valid codes**: DEFU, DEFM, USCO, MX01
   - **Example of INVALID codes**: DEF-USA (7 chars), DEF-MK-1 (7 chars), CHI-HQ (6 chars)
   - **Action if invalid or missing**: Stop affected work and route the value to manual review. Do not attempt to configure with an unresolved code.
   - **Why it matters**: Dynamics 365 Finance legal entity IDs have a maximum length of 4 characters. Non-compliant codes discovered during configuration will cause import failures and require data cleanup.

---

## Authoritative Microsoft Learn Sources

Use these sources during planning and implementation:
1. R2R process context: `https://learn.microsoft.com/dynamics365/guidance/business-processes/record-to-report-introduction`
2. R2R process areas: `https://learn.microsoft.com/dynamics365/guidance/business-processes/record-to-report-areas`
3. Configure ledger: `https://learn.microsoft.com/dynamics365/finance/general-ledger/configure-ledger`
4. Budgeting overview and setup: `https://learn.microsoft.com/dynamics365/finance/budgeting/basic-budgeting-overview-configuration`
5. Budget control setup: `https://learn.microsoft.com/dynamics365/finance/budgeting/budget-control-overview-configuration`
6. Advanced bank reconciliation setup: `https://learn.microsoft.com/dynamics365/finance/cash-bank-management/configure-advanced-bank-reconciliation`
7. Bank statement import via ER: `https://learn.microsoft.com/dynamics365/finance/accounts-payable/import-bai2-er`
8. Financial period close workspace: `https://learn.microsoft.com/dynamics365/finance/general-ledger/financial-period-close-workspace`
9. Year-end close: `https://learn.microsoft.com/dynamics365/finance/general-ledger/year-end-close`
10. Consolidation and elimination overview: `https://learn.microsoft.com/dynamics365/finance/budgeting/consolidation-elimination-overview`
11. Sales tax overview: `https://learn.microsoft.com/dynamics365/finance/general-ledger/indirect-taxes-overview`
12. Financial report components: `https://learn.microsoft.com/dynamics365/fin-ops-core/fin-ops/analytics/financial-report-components`

---

## Non-Negotiable Control Gates

### Gate 1: Legal Entity and Environment Verification
Before every applicable setup area:
1. Confirm target legal entity and environment role/access mode from active-project files.
2. Never modify an environment marked `read_only`; perform writes only in an authorized target.
3. Verify current legal entity context in D365 UI.
4. Switch legal entity if needed and permitted.
5. Re-verify context before saving any record.

### Gate 2: Dependency Completion
Do not start a step until prerequisites from prior steps are validated.

### Gate 3: Evidence Logging
After each step:
1. Record what was configured.
2. Record where configured.
3. Record validation performed.
4. Record blockers/open items.

---

## First-To-Last Implementation Order

Use this sequence for applicable activities that are approved `IN_SCOPE`, enabled, sufficiently resolved, and permitted by project policy. Skip non-applicable or disabled activities by design; this reusable order does not require every R2R activity in every project.

### Step 1: Scope Lock And Readiness
Goal: confirm the approved scope and readiness of project inputs; this skill does not set or freeze scope.

Actions:
1. Read approved scope and relevant inputs from active-project files into a structured checklist.
2. Map approved capabilities to BPC R2R areas as reference evidence only; do not infer scope from BPC.
3. Confirm legal entity and close calendar values from approved project files; route missing or ambiguous values to manual review.
4. Review **Feature management** and confirm feature-flag readiness for in-scope R2R capabilities.
    - Navigation: **System administration > Workspaces > Feature management**
    - Verify status and planned enablement for:
       - Financial close workspace enhancements
       - Advanced bank reconciliation features
       - Budget control improvements
   - If a required feature is disabled, do not enable or execute its dependent capability unless active-project policy explicitly permits it; otherwise record the capability as skipped by design.

Exit criteria:
1. Checklist reflects the active project's approved scope and allowed project values.
2. No unresolved required values for work being dispatched; unresolved items remain in manual review.
3. For enabled in-scope capabilities, required feature readiness is confirmed; disabled capabilities are skipped by design unless active-project policy requires review.

### Step 2: Create Legal Entity (Company)
Goal: establish legal-entity context only when creating a legal entity is approved `IN_SCOPE`, enabled, and permitted by project policy. Otherwise use the already approved entity; do not create one by default.

Actions:
Only perform these actions when entity creation is explicitly approved in active-project files; use approved entity name, ID, country, and other values. Missing values require manual review.
1. Navigate to **Organization administration > Organizations > Legal entities**.
2. Select **New**.
3. Enter:
   - **Name** – Legal name of the company
   - **Company** – Company ID (e.g., US01). **CRITICAL**: Must be exactly 4 characters or less, no hyphens or special characters.
   - **Country/region** – Drives tax, address, and regulatory behavior
4. Select **OK**.
5. Complete key FastTabs:
   - **General**: Search name (optional), Consolidation / elimination flags (only if relevant)
   - **Addresses**: Add at least one primary address
   - **Contact information**: Statutory reporting / Registration numbers, Country-specific IDs (EIN, VAT, etc.)
6. **Important**: Do not configure consolidation rules or elimination processes here—only mark the entity's purpose (e.g., "consolidating entity", "eliminated entity") if known. Full consolidation configuration happens in Step 16.
7. Save the legal entity.

Learn anchors:
1. Organizations and legal entities configuration.

Exit criteria:
1. Legal entity exists and is active.
2. ✅ **Note**: At this point, the company exists, but you cannot post yet.

### Step 3: Create or Assign Number Sequences
Goal: configure required number sequences only where included in approved scope and enabled capabilities. Use approved sequence policy; do not generate or select defaults for missing values.

Actions:
1. Navigate to **Organization administration > Number sequences > Number sequences**.
2. Create or assign sequences according to approved project values; do not run a wizard to infer missing defaults.
3. Verify required sequences exist and are assigned to the legal entity, as specified by project inputs:
   - General journal
   - Voucher
   - Ledger accounts (if required)

Learn anchors:
1. Number sequences configuration.

Exit criteria:
1. Number sequences are active and assigned to the legal entity.
2. ✅ Number sequences are ready for journal and posting validation.

### Step 4: Set Up the Ledger (General Ledger Foundation)
Goal: create the initial ledger for the legal entity with currency and fiscal calendar context. Account structures will be assigned in Step 7 after main accounts are created.

Actions:
1. **Verify legal entity context**: Confirm the approved legal entity from active-project files.
2. Navigate to **General ledger > Ledger setup > Ledger**.
3. Select **New** or open the existing ledger for the legal entity.
4. Configure required fields:
   - **Ledger name**
   - **Chart of accounts** (reference, will configure in Step 6)
   - **Accounting currency** (the primary currency for the ledger)
   - **Fiscal calendar** (see Step 5)
5. Save the ledger and confirm it is associated with your legal entity.
6. **Note**: Reporting currency (optional, for alternate reporting) will be configured in Step 8 (Advanced Controls).
6. **Note**: Do NOT assign account structures yet—you will return to this ledger in Step 7 after main accounts are added.

Learn anchors:
1. Configure ledgers guidance.

Exit criteria:
1. The legal entity has an initial ledger definition.
2. Ledger is linked to currency and fiscal calendar.
3. ✅ Ledger is ready for main account creation.

### Step 5: Configure Fiscal Calendar (If Not Shared)
Goal: establish period structure for the legal entity. This is required before posting any journal.

Actions:
1. Navigate to **General ledger > Fiscal calendars**.
2. If no fiscal calendar exists, create one only when an approved project decision defines the calendar and its configuration:
   - Create a new fiscal calendar
   - Define fiscal year and period structure
   - Assign it to the ledger created in Step 4
3. If reusing a shared fiscal calendar:
   - Verify it is already assigned to the ledger
   - Check that period status allows posting

Learn anchors:
1. Fiscal calendars configuration.

Exit criteria:
1. Fiscal calendar is assigned to the ledger.
2. At least one period is in posting status.
3. ✅ Ledger is now ready for journal posting.

### Step 6: Global Foundation Design (Shared Objects)
Goal: establish shared accounting architecture (chart of accounts, main accounts, dimensions) within the ledger context created in Step 4.

Actions:
1. Create or validate **chart of accounts** and **main accounts** linked to the ledger.
   - Navigation: **General ledger > Chart of accounts > Main accounts**
   - Verify at least: one balance sheet account, one P&L account
   - Ensure accounts are Active, posting type is appropriate, Debit/Credit restrictions are valid
2. Create **financial dimensions** and **dimension values**.
3. Create **account structures** (these will be linked to the ledger in Step 7).

Learn anchors:
1. Configure ledger and account structures guidance.

Exit criteria:
1. Main accounts are created and active.
2. Financial dimensions and values are configured.
3. Account structures are created (pending linkage to ledger in Step 7).
4. ✅ Main accounts and structures are ready for ledger validation.

### Step 7: Link Account Structures to Ledger
Goal: assign the account structures created in Step 6 back to the ledger created in Step 4. **This step must be completed after main accounts are added.**

Actions:
1. **Verify legal entity context**: Confirm you are still in the correct legal entity.
2. Navigate to **General ledger > Ledger setup > Ledger**.
3. Open the ledger created in Step 4.
4. In the **Account structures** FastTab:
   - Add account structures created in Step 6
   - Validate that account structures are active and non-overlapping
   - Rule: No overlapping account structures are allowed for the same main account range
   - Rule: If overlap exists, stop and route the account-structure design issue to manual review; do not redesign without an approved project decision.
5. Configure **posting restrictions** and **default/fixed dimensions** per account structure.
6. Save the ledger with linked account structures.

Learn anchors:
1. Account structures and ledger linkage configuration.

Exit criteria:
1. Account structures are assigned to the ledger.
2. Posting restrictions are configured.
3. ✅ Ledger is now complete with account structure validation.

### Step 8: Legal Entity Ledger Configuration – Advanced Controls
Goal: configure each legal entity ledger advanced controls and optional features.

Actions:
1. **Verify legal entity context** again.
2. On **General ledger > Ledger setup > Ledger**, complete advanced configurations:
   - Configure optional reporting currency and exchange rate types
   - Configure currency revaluation gain/loss accounts
   - Configure balancing financial dimension (if required)
   - Configure automatic interunit accounts (if required)

Learn anchors:
1. Configure ledgers advanced options.

Exit criteria:
1. Each in-scope legal entity has a fully configured ledger definition.
2. Configuration readback/reconciliation required by the active project's `validation_policy` is complete. Any posting test is conditional on explicit project permission.

### Step 9: Set Up a General Journal Name
Goal: configure approved journal names only when journal setup is in scope and enabled.

Actions:
1. Navigate to **General ledger > Journal setup > Journal names**.
2. Create or validate a journal name using approved project values and purpose; do not use example identifiers or values as defaults.
3. Optional configurations:
   - Default offset account
   - Workflow (can be added later)
4. Save the journal name.

Learn anchors:
1. Journal names configuration.

### Step 10: Core Posting Governance
Goal: control journal quality and enforce posting policies.

Actions:
1. Configure journal names by purpose (beyond the general journal from Step 9).
2. Configure voucher number sequence strategy.
3. Configure journal controls and approval workflow.
4. Configure intercompany due-to/due-from and counterpart strategy.
5. Configure recurring journals, accruals, and allocation policies.

Learn anchors:
1. Ledger and journals training modules.
2. Intercompany and allocation guidance.

Exit criteria:
1. Journal controls reflect approved policy; any transactional test is conditional on the active project's `validation_policy`.

### Step 11: Budgeting Baseline
Goal: establish budget data model before enabling budget checks.

Actions:
1. Configure **Budgeting parameters** (journal, number sequence, transfer policy).
2. Configure budgeting dimensions.
3. Create budget models.
4. Create budget codes and attach workflows.
5. Configure budget transfer rules where needed.
6. Load initial budget register entries only when the data-provisioning policy and approved scope permit the load.

Learn anchors:
1. Budgeting overview configuration.

Exit criteria:
1. Budget setup is read back and reconciled as required by project validation policy.
2. Any register-entry load or transaction-based budget validation is conditional on explicit project permission.

### Step 12: Budget Control (If In Scope)
Goal: enforce policy-driven spending control.

Actions:
1. Configure budget control parameters and cycle/model assignments.
2. Define budget control rules and thresholds.
3. Configure main-account exceptions if required.
4. Activate budget control only when approved in scope and permitted by project policy; perform transaction-based testing only when validation policy allows it.
5. Do not activate budget control in a production environment unless explicitly authorized by active-project policy and approval requirements.

Learn anchors:
1. Budget control overview configuration.

Exit criteria:
1. Configuration readback/reconciliation is complete as required; transaction behavior testing occurs only if explicitly permitted.

### Step 13: Cash And Bank With Reconciliation Automation
Goal: make cash management reliable and auditable.

Actions:
1. Configure bank accounts per legal entity.
2. Enable advanced bank reconciliation on bank accounts.
3. Configure bank transaction types and main account mapping.
4. Configure transaction code mapping per bank account.
5. Configure matching rules and matching rule sets.
6. Configure statement import using ER (BAI2/MT940/ISO20022 as applicable).
7. Configure number sequences and reconciliation parameters.
8. Test import/auto-match only when approved scope, data-provisioning policy, and validation policy explicitly permit transaction-based testing and sample data use.

Learn anchors:
1. Advanced bank reconciliation setup.
2. ER import setup for bank statements.

Exit criteria:
1. Configuration readback/reconciliation is complete as required by project policy.
2. Import, reconciliation, and auto-match execution is conditional on explicit project permission.

### Step 14: Tax Setup And Settlement Controls
Goal: complete indirect tax model before close and reporting cycles.

Actions:
1. Create tax main accounts as needed.
2. Configure ledger posting groups for sales tax.
3. Configure sales tax authorities.
4. Configure sales tax settlement periods.
5. Configure sales tax codes.
6. Configure sales tax groups and item sales tax groups.
7. Configure reporting codes and localization-specific layouts when required.

Learn anchors:
1. Sales tax overview and related setup tasks.

Exit criteria:
1. Tax configuration is read back/reconciled as required by project validation policy.
2. Tax posting or settlement execution is conditional on explicit project permission.

### Step 15: Financial Period Close Orchestration
Goal: operationalize month-end close with ownership and dependencies.

Actions:
1. Configure resources, task areas, and close calendars.
2. Build financial close templates with due dates and dependencies.
3. Attach task links to revaluation, reconciliation, and report pages.
4. Create closing schedules for target periods and companies.
5. Validate task behavior and completion tracking only by methods permitted in the active project's validation policy.

Learn anchors:
1. Financial period close workspace.
2. Close financial periods process flow.

Exit criteria:
1. Close schedule is executable with role-based ownership.

### Step 16: Consolidation, Elimination, And Year-End
Goal: ensure multi-entity and year boundary controls are production-ready.

Actions:
1. Configure consolidation method (online, import, financial reporting, or hybrid).
2. Configure elimination legal entity/process and rules as required.
3. Configure year-end close template groups and retained earnings mapping.
4. Validate year-end close parameters and reversal/re-close behavior.

Learn anchors:
1. Consolidation and elimination overview.
2. Year-end close.

Exit criteria:
1. Configuration and reconciliation readback are completed as required by project policy.
2. Consolidation execution or year-end dry runs are conditional on explicit scope and validation-policy permission.

### Step 17: Financial Reporting Model
Goal: deliver statutory and management reporting structure.

Actions:
1. Define row definitions, column definitions, and report definitions.
2. Define reporting tree structures for legal entity/region/business rollups.
3. Apply unit security/tree security to enforce data access.
4. Publish report catalog for close and management cadence.

Learn anchors:
1. Financial report components.
2. Row/column/tree/report designer guidance.

Exit criteria:
1. Report definitions are read back; report generation/reconciliation is performed only as permitted by the active project's validation policy.
2. Security validation follows project policy and approved access.

### Step 18: End-To-End Validation And Handover
Goal: perform only validation activities permitted by approved scope and the active project's `validation_policy`.

Actions:
1. Execute transaction-based scenarios or UAT only when explicitly permitted by the active project's validation policy and approved scope.
2. Perform configuration readback and reconciliation wherever required; a successful tool call alone is not verification.
3. Route unresolved differences to manual review; log and remediate only authorized work in dependency order.
4. Finalize the implementation log and evidence at active-project manifest-defined paths.

Exit criteria:
1. Required validation activities are evidenced; prohibited validation is skipped by design, not treated as failure.
2. Open risks, manual-review items, and deferred work are documented with owners where available.

---

## Company-Specific Data Consumption Pattern

Use this pattern for authorized work, resolving inputs and paths from the active project; record source and approval status for each value:
1. Read the relevant active-project-approved input and profile.
2. Extract values into an execution matrix with columns:
	 `Area | Parameter | Company Value | D365 Path | Status | Evidence`.
3. Apply only approved values in the authorized target environment, following the applicable dependency order above.
4. Do not silently use demo, researched, inferred, or reference defaults, whether or not a company value exists.
5. If a required value is missing, keep it unresolved and route it to manual review; do not request approval for a proposed temporary default as a substitute.

---

## Security And Controls Minimums

Implement only controls that are approved `IN_SCOPE`, enabled, and permitted by project policy; validate according to the active project's `validation_policy`:
1. Separation of setup, posting, and approval roles.
2. Journal approval thresholds.
3. Period close ownership and task accountability.
4. Budget override permissions.
5. Tax settlement authority ownership.
6. Financial report unit security.

---

## Data And Migration Minimums

For approved in-scope data-provisioning activities, and only when permitted by project data/validation policies:
1. Main accounts and dimension values loaded and validated.
2. Opening balances and budget balances loaded and reconciled.
3. Bank master and statement formats validated.
4. Tax master data and mappings validated.
5. Reporting structures and security assignments validated.

---

## Stop Conditions

Stop the affected work and route it to manual review if:
1. Legal entity context is unknown.
2. Chart of accounts or dimension design is not approved.
3. Budgeting scope is contradictory (for example, control required but no cycle/model decisions).
4. Bank statement format/mapping is unavailable.
5. Tax authority and settlement setup is incomplete.

Never proceed on assumptions for these items. Ask the user only when a necessary human decision or information is required.

---

## Deliverables Produced By This Skill

1. Configuration plan at the active project's manifest-defined reports path, when required.
2. Implementation log and evidence at active-project manifest-defined paths.
3. R2R setup only for authorized work in the permitted target environment.
4. Validation checklist for permitted validation activities; UAT/sign-off only when required and allowed by project policy.
