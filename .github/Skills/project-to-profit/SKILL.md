---
name: project-to-profit
description: "Reusable Dynamics 365 Finance and Supply Chain guidance for project strategy, contracts, approved project tasks and work, delivery, project financials, and project performance analysis. Use only under active-project authority, approved scope, enabled capabilities, and project policies; Microsoft BPC and Microsoft Learn provide taxonomy or technical guidance, never scope authority."
applyTo: "**/*project*to*profit*/** OR user mentions 'Project-to-Profit' OR 'Project to profit' OR 'project accounting' OR 'project delivery'"
---

# Dynamics 365 Finance and Supply Chain Project-to-Profit Skill

## BPC E2E Identity

- **E2E process:** Project to profit
- **Microsoft ID:** `d6689987c7166v0`
- **Process sequence ID:** `80.00.000.000`
- **Catalog context:** October 2026 Microsoft Business Process Catalog
- **Source used for identity and hierarchy:** October 2026 Microsoft Business Process Catalog workbook; complete Project-to-Profit sequence branch inspected.

**BPC defines process taxonomy and mapping evidence; it does not define project scope.** Route absent, ambiguous, or conflicting identifiers/hierarchy mappings to manual review; never invent a BPC node.

## Role And Mission

This skill provides reusable technical implementation guidance for the project lifecycle in the verified BPC hierarchy: strategy, contracts, planning approved project tasks and work, delivery, financial management, and performance analysis. It is not project-scope authority and does not approve or infer project-specific values.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Perform project work only when sufficiently resolved, approved `IN_SCOPE`, enabled in the applicable capability/build phase, and permitted by project policy and environment access. A BPC area, child process, scenario, system process, test case, feature, or skill step is never authorization by itself.

## Canonical Policy And Active-Project Startup Gate

Before project-specific analysis, planning, or execution:

1. Resolve `active-project.yaml`, load its referenced project manifest and approved scope, and verify `active_project.id` matches the manifest's `project.id`. A mismatch stops project work and routes it to manual review.
2. Load relevant approved inputs/profiles, build state, enabled capabilities and phases, execution modes, target environment roles/access modes, validation and data-provisioning policies, and project-defined input/output paths.
3. Apply the precedence and scope rules in `.github/copilot-instructions.md`. BPC, Microsoft Learn, reference environments, local references, samples, previous outputs, and this skill are evidence or guidance only; they cannot establish scope or fill missing project values.
4. Identify each individually approved and ready Project-to-Profit child capability. Do not treat an area as bundled approval for all its children.

## Process Boundary

### Project-to-Profit owns

Project-to-Profit owns the project lifecycle represented by its six verified BPC process areas. It may manage project-specific structure, governance, contract-related project records, task/work planning, delivery tracking, project-financial processes, and project performance analysis when separately approved.

### Project-to-Profit does not own

- Ledger and dimensions, accounting foundations, budgetary control, period close, consolidation, authoritative financial reporting, or enterprise accounting policy owned by Record-to-Report (R2R).
- Customer policy, customer-facing contract/commercial decisions unless explicitly assigned, sales orders, customer billing/invoice execution, receivables, credit/collections, and settlement owned by Order-to-Cash (O2C).
- Supplier sourcing, supplier contracts, procurement and purchase-order execution, operational AP, supplier payments, or supplier/external-service execution owned by Source-to-Pay (S2P).
- Portfolio selection, financial forecasts, or enterprise capacity planning owned by Forecast-to-Plan (F2P), except approved project-specific consumption or output handoffs.
- Physical inventory, warehouse, picking/staging, material movement, replenishment, and logistics execution owned by Inventory-to-Deliver (I2D).
- Capital-asset lifecycle and asset accounting processes owned by Acquire-to-Dispose (A2D); P2P may hand off approved capitalization candidates or project conversion data.
- Product definition, product structures, engineering, product lifecycle, or production execution owned by Design-to-Retire (D2R) and Plan-to-Produce (P2P-Production).

These boundaries do not infer ownership of every project capability from its label. Where a capability spans processes, document the owner and handoff based on approved project decisions.

### Upstream dependencies and downstream handoffs

| Related E2E | Dependency or handoff | Ownership to preserve |
|---|---|---|
| **Record-to-Report (R2R)** | Consume approved ledger, dimensions, accounts, periods, tax/posting, cost/revenue accounting, budgetary-control, and close decisions; hand off project financial data and reconciliations. | R2R owns accounting foundations, ledger, financial dimensions, posting governance, close, consolidation, and authoritative financial reporting. Explicitly resolve project-accounting ownership; do not duplicate R2R foundation or close setup. |
| **Order-to-Cash (O2C)** | Consume approved customer/contract terms and provide project milestone, billable time/expense/fee, and invoice-support data as agreed. | O2C owns customer policy, customer-facing invoice execution, AR, credit/collections, and settlement. Project contract records, invoice proposals, advances, retention, and project billing boundaries require explicit decisions. |
| **Source-to-Pay (S2P)** | Provide project purchase/subcontract/service requirements and consume approved supplier/purchase outcomes. | S2P owns suppliers, sourcing, contracts with suppliers, purchasing, external-service procurement, operational AP, and supplier payments. Project delivery must not issue purchases or process supplier invoices by implication. |
| **Forecast-to-Plan (F2P)** | Consume approved portfolio selection, financial forecasts, resource/capacity forecasts, and planning inputs; provide approved project demand/capacity outputs where agreed. | F2P owns portfolio/investment planning and applicable financial/resource forecasting. Resolve who owns project budget and resource forecasting before implementation. |
| **Inventory-to-Deliver (I2D)** | Provide approved project material requirements and consume inventory status/cost references. | I2D owns physical material consumption, warehouse, picking/staging, movements, and inventory execution. Project material tracking is not authority for physical execution. |
| **Acquire-to-Dispose (A2D)** | Hand off approved project capitalization candidates, project cost detail, and conversion evidence. | A2D owns asset creation/lifecycle and asset accounting processes in its scope. Resolve capitalization eligibility, conversion, and accounting ownership explicitly. |
| **Design-to-Retire (D2R)** | Consume approved product/material references where project tasks use defined products. | D2R owns product definition, engineering and lifecycle; P2P does not create products or structures. |
| **Plan-to-Produce (production)** | Consume approved production planning/output or component status for project delivery when applicable. | Plan-to-Produce owns production operations and manufacturing quality. P2P's “Produce project materials” node is not blanket authority for manufacturing execution. |

Dependencies and handoffs do not authorize out-of-scope work in another E2E. Missing, conflicting, or unapproved ownership routes to the owning process or manual review.

## Verified BPC Hierarchy And Individually Gated Capabilities

The October 2026 branch contains six process areas, 37 process nodes, 218 scenarios, 133 system processes, and 413 test cases. The process nodes below are the verified hierarchy. **Each child process is independently scope-gated.** The lower-level scenarios, system processes, and test cases are product/technical details only; they are not universal or mandatory skill steps.

### 1. Develop project strategy — `80.10.000.000` (`d6689987c7167v0`)

- Develop program charter — `80.10.010.000` (`d6689987c7169v0`)
- Develop project management strategy — `80.10.200.000` (`d6689987c7181v0`)
- Develop project governance strategy — `80.10.300.000` (`d6689987c7195v0`)
- Develop project approval processes — `80.10.400.000` (`d6689987c7209v0`)

### 2. Manage project contracts — `80.20.000.000` (`d6689987c7222v0`)

- Estimate project contracts — `80.20.010.000` (`d6689987c7224v0`)
- Negotiate project contracts — `80.20.040.000` (`d6689987c7240v0`)
- Finalize project contracts — `80.20.050.000` (`d6689987c7256v0`)
- Maintain project contracts — `80.20.060.000` (`d6689987c7269v0`)
- Process project change requests — `80.20.100.000` (`d6689987c7283v0`)
- Define project stakeholders — `80.20.200.000` (`d6689987c7298v0`)

### 3. Plan approved project tasks and work — `80.30.000.000` (`d6689987c7313v0`)

- Define project scope — `80.30.020.000` (`d6689987c7315v0`)
- Plan projects resources — `80.30.030.000` (`d6689987c7334v0`)
- Plan project tasks — `80.30.040.000` (`d6689987c7354v0`)
- Assign project resources — `80.30.050.000` (`d6689987c7373v0`)
- Forecast project resources — `80.30.060.000` (`d6689987c7392v0`)
- Manage project budget — `80.30.070.000` (`d6689987c7410v0`)

### 4. Manage project delivery — `80.40.000.000` (`d6689987c7429v0`)

- Govern projects — `80.40.005.000` (`d6689987c7431v0`)
- Control project scope — `80.40.008.000` (`d6689987c7446v0`)
- Track project expenses — `80.40.020.000` (`d6689987c7461v0`)
- Track project time — `80.40.050.000` (`d6689987c7482v0`)
- Track project fees — `80.40.055.000` (`d6689987c7502v0`)
- Purchase project materials — `80.40.110.000` (`d6689987c7515v0`)
- Use and track project materials — `80.40.115.000` (`d6689987c7534v0`)
- Produce project materials — `80.40.120.000` (`d6689987c7542v0`)
- Subcontract project components — `80.40.140.000` (`d6689987c7558v0`)
- Manage project communications — `80.40.200.000` (`d6689987c7573v0`)
- Manage project knowledge and documentation — `80.40.300.000` (`d6689987c7589v0`)

### 5. Manage project financials — `80.50.000.000` (`d6689987c7604v0`)

- Correct project transactions — `80.50.030.000` (`d6689987c7606v0`)
- Convert projects to fixed assets — `80.50.040.000` (`d6689987c7625v0`)
- Invoice project milestones — `80.50.050.000` (`d6689987c7639v0`)
- Invoice project transactions — `80.50.055.000` (`d6689987c7658v0`)
- Recognize project revenue — `80.50.060.000` (`d6689987c7677v0`)

### 6. Analyze project performance — `80.60.000.000` (`d6689987c7698v0`)

- Monitor project status — `80.60.020.000` (`d6689987c7700v0`)
- Analyze project metrics — `80.60.030.000` (`d6689987c7716v0`)
- Monitor project risks — `80.60.100.000` (`d6689987c7731v0`)
- Manage project quality — `80.60.200.000` (`d6689987c7746v0`)
- Measure project progress — `80.60.300.000` (`d6689987c7760v0`)

Do not invent additional BPC nodes. Product/version-specific scenarios, system processes, and test cases may be selected as technical detail only when an approved capability requires them.

## Required Active-Project Inputs And Profiles

Resolve values and paths from active-project files and profiles. Require an input only when needed by an individually approved capability. Depending on approved scope, relevant decisions may include:

1. Legal entities, project organization, project ownership, target environment role/access, and applicable security context.
2. Project strategies, lifecycle/governance, approval authority, and project types/groups/categories if explicitly selected.
3. Customer/contract parties, contract type/terms, stakeholders, funding sources, billing rules, price models, and change-control authority where relevant.
4. Project scope, tasks/work breakdown, deliverables, resources, resource policies, calendars, rates, effort, capacity, and time/expense rules.
5. Project procurement, subcontracting, external services, materials, inventory references, physical handoffs, and supplier terms where applicable.
6. Project budgets/forecasts, cost methods, dimensions, accounts, posting profiles, revenue-recognition policy, invoicing, capitalization, and settlement dependencies where individually approved.
7. Project risk, quality, communications, documentation, performance measures, and reporting requirements.
8. Data-provisioning profile, authorized source artifacts, mapping, transformation, ownership, sequence, reconciliation, and traceability requirements if data work is approved.
9. Validation policy, segregation-of-duties/security requirements, and manifest-defined input/output/evidence paths.

This is a set of possible input domains, not a default requirements list. Never infer project types, project groups/categories, contract types, billing rules, funding sources, revenue-recognition or cost methods, project dimensions, accounts, posting profiles, resource policies, price models, hour rates, expense rules, budget/forecast models, capitalization policy, or customer/supplier terms. Missing or conflicting required values remain unresolved and route to manual review.

## Input Validation And Manual-Review Rules

Before planning or dispatching authorized work:

1. Confirm required values and paths are explicitly approved in active-project files. Presence in BPC, Microsoft Learn, reference D365, samples, workbooks, exports, or previous outputs is not approval.
2. Map each approved capability to verified BPC nodes as taxonomy evidence only; do not derive scope from BPC.
3. Verify legal entity/project organization, project/customer/contract mappings, resource ownership, cost and revenue dependencies, and cross-E2E handoffs for the selected capability.
4. Validate data source authority, reuse permission, transformations, traceability, sequencing, and reconciliation only when approved data provisioning applies.
5. Route missing profiles/values, conflicting evidence, ambiguous ownership, unresolved prerequisites, or functional/security decisions to manual review. Research may inform an explicitly unapproved recommendation only.

## Technical References And Their Authority

- **Microsoft BPC:** October 2026 taxonomy and process-mapping evidence only; never project-scope authority.
- **Microsoft Learn:** product/version-specific technical guidance only; it does not approve project scope, commercial terms, accounting policy, or project values.
- **Reference D365:** configuration evidence only, governed by active-project access mode; never scope authority. Never modify a `read_only` environment.
- **Local files, exports, workbooks, samples, previous outputs, and migration artifacts:** evidence only where project policy permits; they cannot define scope or fill missing approved values.

Verify technical guidance for the approved product/version during authorized project work. Do not use any technical source to silently decide project, contract, billing, accounting, revenue-recognition, or capitalization policy.

## Non-Negotiable Execution Gates

Before any write, import, project transaction, billing/revenue action, posting, or operational action, confirm:

- The activity is sufficiently resolved and explicitly `IN_SCOPE` in the active project's approved scope.
- The relevant capability and build phase are enabled, and execution mode permits the exact action.
- Required project values, source permissions, legal entity/project organization, and dependencies are resolved.
- The target environment is authorized for the action; never modify an environment marked `read_only`.
- Data-provisioning, validation, and source-reuse policies permit the action and define evidence destinations.
- Required approvals, access controls, idempotency/readback, and reconciliation prerequisites are satisfied.

Never execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Do not silently configure a prerequisite owned by another E2E. A successful tool call alone is not verification.

### Project and financial actions require explicit authorization

Project creation or changes, project budgets/forecasts, resource forecasts, timesheets, expenses, purchases, material use, subcontract execution, invoice proposals/invoices, revenue recognition, estimates, capitalization, project or cost postings, settlements, imports, and UAT are not implied by this skill. Each may occur only when approved scope, enabled phase, environment access, and the active project's `validation_policy` explicitly permit that exact action. A plan, contract, source file, workbook, readiness assessment, or data export does not authorize execution.

## Dependency-Aware Implementation Sequence

This sequence is conditional. Preserve dependencies for selected work, but do not require every area or child capability.

### Step 1: Active-project and approved-scope readiness

Resolve active project identity, approved scope, enabled capabilities/phases, environment access, legal entity/project organization, relevant profiles, validation/data policies, dependencies, and manifest-defined paths. Route missing or conflicting items to manual review.

### Step 2: Shared organization and financial prerequisites

Verify approved project organization, legal entity, accounting periods, ledger, dimensions, tax and posting dependencies with R2R. Consume only authorized customer, supplier, resource, product, inventory, asset, or production references from their owning processes. Do not configure another E2E's prerequisite implicitly.

### Step 3: Project strategy and governance — conditional

For approved children of **Develop project strategy**, resolve charter, management approach, governance, and approval processes. Keep project type and strategy decisions project-owned and explicit.

### Step 4: Project foundation — conditional

Resolve applicable project categories/groups/types and project foundation only where approved. Confirm project lifecycle and organizational ownership; no default type or category is implied.

### Step 5: Project contracts and commercial foundation — conditional

For approved children of **Manage project contracts**, address estimates, negotiation, finalization, maintenance, change requests, and stakeholders. Confirm customer-facing commercial/billing ownership with O2C and supplier/subcontract terms with S2P.

### Step 6: Plan approved tasks and work — conditional

For approved children of **Plan approved project tasks and work**, resolve scope/tasks, resources, assignments, resource forecasts, and project budget. Coordinate capacity and portfolio/financial forecasts with F2P, resource data with its owner, and accounting/budget control with R2R.

### Step 7: Resource and capacity dependencies

Confirm approved workforce/resource availability, rates, skills, calendars, and capacity before dependent task assignment or forecasts. Do not infer rates or resource policies.

### Step 8: Project procurement and material dependencies

Resolve project purchase needs, materials, subcontracting, and production dependencies. Hand supplier execution to S2P, physical inventory and warehouse execution to I2D, product structures to D2R, and production execution to Plan-to-Produce.

### Step 9: Project delivery — conditional

For approved children of **Manage project delivery**, govern projects and scope, track time/expenses/fees, coordinate approved material/production/subcontract handoffs, and manage communications/documentation. Tracking setup does not authorize transactions.

### Step 10: Project costs and financial configuration — conditional

For approved children of **Manage project financials**, resolve project transaction correction, cost/accounting, invoice milestone/transaction, revenue recognition, and capitalization boundaries. Coordinate accounting with R2R, customer invoicing with O2C, and asset conversion with A2D.

### Step 11: Billing, revenue, budgets, forecasts, and controls — optional

Include only individually approved capabilities. Billing terms/recognition methods, budget models, forecasts, and capitalization policy must be explicitly resolved. R2R controls financial accounting; O2C owns customer invoice and receivables execution; F2P owns approved planning/forecast scope.

### Step 12: Project analysis and performance — conditional

For approved children of **Analyze project performance**, address status, metrics, risks, quality, and progress. Reconcile project financial results to R2R and operational/customer/supplier data to their source owners.

### Step 13: Data readiness and migration — conditional

Assess only approved data work. Define source authority, reuse permission, mappings, transformations, dependency sequence, reconciliation, traceability, and evidence. Readiness is not import authorization.

### Step 14: Configuration readback and reconciliation

Read back configuration and reconcile required mappings wherever active-project validation policy requires it. Record evidence at authorized project paths before dependent work or completion status.

### Step 15: Optional transaction validation and UAT

Transactions, invoices, revenue recognition, capitalization, postings, settlements, imports, and UAT occur only where approved scope and `validation_policy` explicitly permit each action. If excluded or disabled, record skipped by design; if scope or permission is unknown, retain unresolved status and route for review.

## Company-Specific Configuration And Data Use

For authorized work:

1. Resolve company-specific values and their source/approval status from active-project inputs and profiles.
2. Build an execution matrix only for approved capabilities, recording approved value, source, owner, legal entity/project organization, dependency, status, and evidence reference.
3. Apply approved values only in an authorized target and correct legal entity/organizational context.
4. Read back current configuration before creating or changing records. Do not duplicate approved setup or overwrite differences without an approved change decision.
5. Do not create sample projects, contracts, resources, financial configurations, transactions, invoices, budgets, forecasts, or other sample values. Do not infer defaults or copy reference data unless project scope, source policy, and profile explicitly permit it.

## Data And Migration/Readiness Guidance

When relevant and approved, readiness may cover projects, project contracts, customers, funding sources, categories/groups/types, tasks/work structures, resources, rates/prices, budgets/forecasts, open project transactions, billing/revenue data, purchasing/material references, financial dimensions and accounting references, and source traceability.

For each source, resolve ownership and permission; document mappings, transformations, sequencing, lineage, reconciliation, and evidence. Preserve provenance for open transactions and project financial data and coordinate dependencies with the owning E2E.

Source files, entity exports, product structures, workbooks, readiness assessments, or migration artifacts do not authorize imports or operational execution. Imports require explicit approved scope, enabled phase, project data/source policy, authorized target, resolved profile, and permitted validation.

## Security And Controls

Treat these as candidate control requirements, not universal configurations. Apply only where approved scope and project policy require them:

- Separate project/contract setup, scope changes, resource assignment, time/expense approval, purchasing, customer invoicing, revenue recognition, capitalization, posting, settlement, and project reporting duties.
- Apply approvals and audit trails to contract changes, project budget/forecast changes, scope changes, expenses, timesheets, invoice proposals, revenue recognition, capitalization, and corrections where relevant.
- Coordinate finance access and posting with R2R; customer and invoice access with O2C; supplier/purchasing access with S2P; resource data with its owner; inventory with I2D; assets with A2D; product and production data with D2R/Plan-to-Produce.
- Protect customer, supplier, employee/resource, contract, project, and financial data according to approved access, privacy, and retention policies.
- Route unresolved functional, security, privacy, or segregation-of-duties decisions to manual review.

## Standard Validation Model

Keep these categories distinct. Apply only those relevant to approved work and permitted by active-project policy; do not mark a category not applicable without project-supported grounds.

1. **Configuration readback:** saved project, contract, workflow, planning, project-financial, billing, and security configuration as applicable.
2. **Project/master-data validation:** required project/contract records, customers/funding references, tasks, categories, resources, rates, mappings, counts, and traceability.
3. **Integration validation:** permitted handoff and reconciliation checks with R2R, O2C, S2P, F2P, I2D, A2D, D2R, Plan-to-Produce, or other approved owners.
4. **Project financial-model validation:** project cost/revenue/budget model configuration, approved contract/billing terms, mappings, and reconciliation. Estimates, calculations, forecasts, and revenue recognition execution require explicit authorization.
5. **Transaction validation:** project transactions, timesheets, expenses, purchases, material use, invoice proposals/invoices, revenue recognition, estimates, capitalization, postings, and settlements only when approved scope and `validation_policy` explicitly permit each action.
6. **UAT:** stakeholder acceptance scenarios and sign-off only when required and explicitly permitted.

A successful tool call alone is not verification. Perform required readback and reconciliation. Route unresolved differences to manual review; do not mark unresolved work validated or complete.

## Stop Conditions

Stop affected work and route it to manual review when:

1. Active project identity, approved scope, enabled phase, legal entity/project organization, environment permission, or manifest-defined output path is missing or conflicting.
2. A required project type/group/category, customer/contract/funding term, resource/rate, budget/forecast, account/dimension, billing/revenue, cost, capitalization, or security value is missing or ambiguous.
3. Project financial ownership, customer invoicing, supplier procurement, resource, inventory/material, asset capitalization, product/production, or cross-E2E handoff is unresolved.
4. A prerequisite would require unauthorized work in another E2E or conflicts with approved scope.
5. Data-source authority, reuse permission, transformation, mapping, profile, or reconciliation is unresolved for approved data work.
6. Existing configuration conflicts with approved values and no approved change decision authorizes correction.
7. A proposed write, import, transaction, invoice, revenue recognition, capitalization, posting, settlement, test, or UAT violates access, scope, data, execution, or validation policy.

Stop only affected dependent work unless the unresolved item blocks the dependency chain. Manual review is not an execution failure; retain unresolved status until an authorized resolution is recorded.

## Skipped-By-Design Behavior

- `OUT_OF_SCOPE`, `FUTURE`, and disabled capabilities/phases are skipped by design, not reported as failures, blockers, or missing implementation.
- `UNKNOWN`, missing scope, unresolved values, ambiguous mappings, and conflicting evidence remain unresolved and route to manual review; do not label them skipped or assume them in scope.
- Do not require fixed-price, time-and-material, investment, internal, or cost projects; quotations/contracts; work breakdown structures; resource scheduling; timesheets; expenses; purchase orders; item consumption; project inventory; project invoicing/proposals; advances; retention; revenue recognition; estimates; project budgets/forecasts; capitalization; intercompany, subscription, grant, or project accounting activity; transaction testing; UAT; or any optional branch unless separately approved and enabled.
- BPC membership does not authorize execution, and a project handoff does not authorize another E2E's work.

## Project-Relative Logs, Evidence, Reports, Exceptions, And State

Resolve every applicable destination from the active project's manifest and policies:

- **Implementation logs and state:** use only manifest-defined logs/state paths and permitted update policy.
- **Configuration/readback evidence:** use manifest-defined evidence paths for saved setup and reconciliations.
- **Project/master-data and integration evidence:** record approved mappings, source traceability, handoffs, and reconciliation at manifest-defined evidence paths.
- **Financial-model and analytical evidence:** record only when analysis or model work is approved and permitted; protect restricted data.
- **Exceptions/manual review:** use the manifest-defined exceptions path and retain unresolved status and decision provenance.
- **Readiness summaries and reports:** use the manifest-defined reports path when authorized.

Do not hardcode a workspace-root output path or fallback. If the manifest does not authorize a required path, do not create the deliverable; route the missing path to manual review.

## Manual-Review Triggers

Route to manual review for missing/conflicting approved values or profiles; ambiguous BPC or product/version mappings; unresolved project accounting, budget, billing, revenue recognition, capitalization, funding, contract, or settlement ownership; unclear resource, procurement, inventory, asset, product, production, or customer handoffs; missing source permissions or transformations; unresolved security/approval decisions; unauthorized transaction/import/UAT requests; or absent project-defined output paths. Research remains an unapproved recommendation until an authorized project decision resolves it.
