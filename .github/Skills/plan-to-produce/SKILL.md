---
name: plan-to-produce
description: "Reusable Dynamics 365 Finance and Supply Chain guidance for production strategy, detailed production planning and scheduling, production operations, production quality, and production analysis. Use only under active-project authority, approved scope, enabled capabilities, and project policies; BPC and Microsoft Learn provide taxonomy or technical guidance, never scope authority."
applyTo: "**/*plan*to*produce*/** OR user mentions 'Plan-to-Produce' OR 'Plan to produce' OR 'P2P' OR 'production planning' OR 'production operations'"
---

# Dynamics 365 Finance and Supply Chain Plan-to-Produce Skill

## BPC E2E Identity

- **E2E process:** Plan to produce
- **Microsoft ID:** `d6689987c5725v0`
- **Process sequence ID:** `70.00.000.000`
- **Catalog context:** October 2026 Microsoft Business Process Catalog
- **Source used for identity and hierarchy:** October 2026 Microsoft Business Process Catalog workbook; complete Plan-to-Produce sequence branch inspected.

**BPC defines process taxonomy and mapping evidence; it does not define project scope.** Route absent, ambiguous, or conflicting identifiers and mappings to manual review; never invent a BPC node.

## Role And Mission

This skill provides reusable technical implementation guidance for the verified production lifecycle: production strategy, detailed production planning and scheduling, production operations, production-quality activities, and production analysis. It is not project-scope authority and does not approve or infer project-specific values.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Perform project work only when sufficiently resolved, approved `IN_SCOPE`, enabled in the applicable capability/build phase, and permitted by project policy and environment access. A BPC area, child process, scenario, system process, test case, feature, or skill step is never authorization by itself.

## Canonical Policy And Active-Project Startup Gate

Before project-specific analysis, planning, or execution:

1. Resolve `active-project.yaml`, load its referenced project manifest and approved scope, and verify `active_project.id` matches the manifest's `project.id`. A mismatch stops project work and routes it to manual review.
2. Load relevant approved inputs/profiles, build state, enabled capabilities and phases, execution modes, target environment roles/access modes, validation and data-provisioning policies, and project-defined input/output paths.
3. Apply the precedence and scope rules in `.github/copilot-instructions.md`. BPC, Microsoft Learn, reference environments, local references, samples, previous outputs, and this skill are evidence or guidance only; they cannot establish scope or fill missing project values.
4. Identify each individually approved and ready P2P child capability. Do not treat a process area as bundled approval for all its children.

## Process Boundary

### Plan-to-Produce owns

P2P owns the production lifecycle represented by its verified BPC hierarchy: develop production strategies, plan production operations, run production operations, control production quality, and analyze production operations. Child capabilities remain individually scope-gated.

### Plan-to-Produce does not own

- Aggregate production/supply planning, demand and supply signals, and approved S&OP outputs owned by Forecast-to-Plan (F2P). P2P consumes those approved inputs and develops detailed production plans within approved boundaries.
- Product definition, BOMs/formulas, routes, engineering structures, product costing design, product lifecycle, or product retirement owned by Design-to-Retire (D2R).
- Physical inventory and warehouse execution, picking/staging, replenishment, finished-goods handling, transportation, or physical logistics owned by Inventory-to-Deliver (I2D).
- Supplier sourcing, purchasing, supplier contracts, operational AP, supplier payments, or external-service procurement owned by Source-to-Pay (S2P).
- Enterprise ledger, financial dimensions, accounting foundations, posting governance, close, or authoritative financial reporting owned by Record-to-Report (R2R).
- Customer policy, sales orders, accounts receivable, credit/collections, or customer-facing execution owned by Order-to-Cash (O2C).

The BPC area **Run production operations** identifies production lifecycle coverage; it does not authorize an operational transaction. A planning, release, or quality handoff does not itself permit execution.

### Upstream inputs and downstream handoffs

| Process/owner | P2P dependency or handoff | Boundary and duplication to avoid |
|---|---|---|
| **Forecast-to-Plan (F2P)** | Consume approved aggregate production/supply plans, demand/supply signals, and S&OP outputs; return detailed production capacity/constraint feedback where agreed. | F2P owns aggregate planning and S&OP. P2P owns detailed production planning and scheduling only as approved. Do not duplicate aggregate forecasting or treat its output as authority to release production. |
| **Design-to-Retire (D2R)** | Consume approved products, BOMs/formulas, routes, engineering structures, costing design, and lifecycle inputs. | D2R owns product and engineering definition. P2P must not silently create or change product structures, routes, formulas, cost design, or lifecycle rules. |
| **Inventory-to-Deliver (I2D)** | Consume approved inventory/material status and coordinate picking, staging, consumption, output receipt, quarantine, rework/scrap movement, and finished-goods logistics. | I2D owns physical inventory, warehouse, replenishment, transportation, and physical logistics execution. P2P does not silently execute inventory movement or warehouse work. |
| **Source-to-Pay (S2P)** | Consume approved supplier, contract, procurement, and external-service arrangements; hand off approved raw-material/service needs and subcontract requirements. | S2P owns suppliers, sourcing, purchasing, supplier contracts, operational AP, supplier payments, and external-service procurement. P2P does not create supplier or purchasing execution. |
| **Record-to-Report (R2R)** | Consume approved ledger, account/dimension, costing/posting, and financial control decisions; hand off production cost, inventory accounting, and reconciliation inputs. | R2R owns ledger/accounting foundation, financial dimensions, posting governance, close, and authoritative financial reporting. P2P does not define accounting policy or independently post. |
| **Order-to-Cash (O2C)** | Consume approved customer/order demand signals for make-to-order or similar production where relevant; provide approved production status/output signals to customer-facing processes. | O2C owns customer policy, sales orders, AR, credit/collections, and customer execution. P2P does not own customer orders or receivables. |

Dependencies and handoffs do not authorize execution in another E2E. Unresolved ownership or prerequisites route to the owning process or manual review. Detailed production planning versus execution boundaries must follow approved architecture rather than naming similarity.

## Verified BPC Hierarchy And Individually Gated Capabilities

The October 2026 branch contains five process areas, 30 processes, 197 scenarios, 163 system processes, and 408 test cases. The process nodes below are the verified hierarchy. **Each listed child process is independently scope-gated.** Scenarios, system processes, and test cases are product/technical detail only—not universal or mandatory skill steps.

### 1. Develop production strategies — `70.10.000.000` (`d6689987c5726v0`)

- Develop production processes — `70.10.010.000` (`d6689987c5728v0`)
- Map value streams — `70.10.030.000` (`d6689987c5750v0`)
- Identify production resources — `70.10.040.000` (`d6689987c5765v0`)
- Develop subcontracting strategy — `70.10.050.000` (`d6689987c5786v0`)
- Correct production processes — `70.10.060.000` (`d6689987c5804v0`)

### 2. Plan production operations — `70.20.000.000` (`d6689987c5818v0`)

- Modify production plan — `70.20.010.000` (`d6689987c5820v0`)
- Create production plan — `70.20.020.000` (`d6689987c5848v0`)
- Schedule production jobs — `70.20.030.000` (`d6689987c5871v0`)
- Release production to the shop floor — `70.20.040.000` (`d6689987c5895v0`)
- Estimate the cost of production — `70.20.050.000` (`d6689987c5914v0`)

### 3. Run production operations — `70.30.000.000` (`d6689987c5928v0`)

- Start production — `70.30.010.000` (`d6689987c5930v0`)
- Adjust production plan — `70.30.020.000` (`d6689987c5945v0`)
- Consume materials — `70.30.030.000` (`d6689987c5968v0`)
- Consume resources — `70.30.040.000` (`d6689987c5990v0`)
- Report production output — `70.30.050.000` (`d6689987c6011v0`)
- Subcontract production — `70.30.060.000` (`d6689987c6037v0`)
- Record production costs — `70.30.070.000` (`d6689987c6056v0`)

### 4. Control production quality — `70.60.000.000` (`d6689987c6068v0`)

- Quarantine manufactured goods — `70.60.010.000` (`d6689987c6070v0`)
- Inspect manufactured goods — `70.60.020.000` (`d6689987c6086v0`)
- Record cost of quality — `70.60.030.000` (`d6689987c6109v0`)
- Report quality test results — `70.60.040.000` (`d6689987c6125v0`)
- Rework defective inventory — `70.60.060.000` (`d6689987c6140v0`)
- Scrap defective production — `70.60.065.000` (`d6689987c6156v0`)
- Report production quality non-conformance — `70.60.070.000` (`d6689987c6175v0`)
- Implement corrective and preventative actions — `70.60.080.000` (`d6689987c6187v0`)

### 5. Analyze production operations — `70.70.000.000` (`d6689987c6203v0`)

- Analyze production costs — `70.70.010.000` (`d6689987c6205v0`)
- Analyze production quality results — `70.70.020.000` (`d6689987c6221v0`)
- Trace manufactured goods — `70.70.030.000` (`d6689987c6234v0`)
- Identify continuous improvement opportunities — `70.70.040.000` (`d6689987c6250v0`)
- Report on production sustainability metrics — `70.70.050.000` (`d6689987c6265v0`)

Do not invent additional BPC nodes. Select lower-level catalog detail only when an approved capability and applicable product/version require it.

## Required Active-Project Inputs And Profiles

Resolve values and paths from active-project files and profiles. Require an input only when needed by an individually approved capability. Depending on approved scope, relevant decisions may include:

1. Legal entities, production organizational ownership, target environment role/access, and operating sites.
2. Manufacturing mode and production strategy, process/value-stream design, and applicable production types.
3. Approved products, BOMs/formulas, routes, engineering structures, versions, units, lifecycle state, and costing design from D2R.
4. Production groups, resources/resource groups, calendars, capacity, skills/worker requirements, and scheduling constraints.
5. Planning policies, coverage settings, production horizons, demand/supply signals, and plan/version governance from F2P and relevant owners.
6. Inventory, material availability, staging, picking, output receipt, location, status, and traceability interfaces with I2D.
7. Supplier/subcontracting strategy, contracts, procurement and service arrangements from S2P.
8. Costing versions, cost groups, rates, dimensions, accounts, posting and close dependencies from approved D2R/R2R decisions.
9. Quality policies, test definitions, sampling, inspection, quarantine, disposition, nonconformance, rework, scrap, and corrective-action governance where relevant.
10. Data-provisioning profile, approved source artifacts, mapping, transformation, ownership, sequence, reconciliation, and traceability when data work is approved.
11. Security, segregation-of-duties, validation, and manifest-defined output/evidence paths.

This is a set of possible input domains, not a default requirements list. Never infer manufacturing mode, production strategy/groups, BOM/formula rules, routes, resources/resource groups, calendars/capacity, planning/coverage policies, scheduling parameters, costing versions, cost groups, posting profiles, quality policies, subcontracting rules, staging policies, yield/scrap assumptions, dimensions, units, or accounts. Missing or conflicting required values remain unresolved and route to manual review.

## Input Validation And Manual-Review Rules

Before planning or dispatching authorized work:

1. Confirm required values and paths are explicitly approved in active-project files. Presence in BPC, Microsoft Learn, reference D365, samples, workbooks, exports, or previous outputs is not approval.
2. Map each approved capability to verified BPC nodes as taxonomy evidence only; do not derive scope from BPC.
3. Verify product/version, manufacturing mode, legal entity/organization, production ownership, resource and inventory mappings, financial dependencies, and cross-E2E handoffs.
4. Validate source permission, mappings, transformations, traceability, sequence, and reconciliation only when approved data-provisioning applies.
5. Route missing profiles/values, conflicting evidence, ambiguous ownership, unresolved prerequisites, or functional/security decisions to manual review. Research may inform an explicitly unapproved recommendation only.

## Technical References And Their Authority

- **Microsoft BPC:** October 2026 taxonomy and process-mapping evidence only; never project-scope authority.
- **Microsoft Learn:** product/version-specific technical guidance only; it does not approve project scope, manufacturing policy, or values.
- **Reference D365:** configuration evidence only, governed by active-project access mode; never scope authority. Never modify a `read_only` environment.
- **Local files, product structures, exports, workbooks, samples, previous outputs, and migration artifacts:** evidence only where project policy permits; they cannot define scope or fill missing approved values.

Verify technical guidance for the approved product/version during authorized project work. Do not use any technical source to silently decide manufacturing, accounting, quality, or operational policy.

## Non-Negotiable Execution Gates

Before any write, import, planning/scheduling run, production action, quality action, posting, or operational transaction, confirm:

- The activity is sufficiently resolved and explicitly `IN_SCOPE` in the active project's approved scope.
- The relevant capability and build phase are enabled, and execution mode permits the exact action.
- Required project values, source permissions, legal entity, organizational context, and dependencies are resolved.
- The target environment is authorized for the action; never modify an environment marked `read_only`.
- Data-provisioning, validation, and source-reuse policies permit the action and define evidence destinations.
- Required approvals, access controls, idempotency/readback, and reconciliation prerequisites are satisfied.

Never execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Do not silently configure a prerequisite owned by another E2E. A successful tool call, planning run, schedule, production action, or quality transaction alone is not verification.

### Planning, production, quality, and posting actions require explicit authorization

Planning runs, scheduling, production or batch-order creation, kanban activity, release, start, material/resource consumption, report-as-finished, ending, subcontract execution, quality activity/transactions, rework, scrap, production costing/posting, imports, and UAT are not implied by this skill. Each may occur only when approved scope, enabled phase, environment access, and the active project's `validation_policy` explicitly permit that exact action. A plan, order, entity export, product structure, workbook, or readiness assessment does not authorize execution.

## Dependency-Aware Implementation Sequence

This sequence is conditional. Preserve dependencies for selected work, but do not require every area or child capability.

### Step 1: Active-project and approved-scope readiness

Resolve active project identity, approved scope, enabled phases, environment access, legal entity and organizational context, required profiles, validation/data policies, dependencies, and manifest-defined paths. Route missing or conflicting items to manual review.

### Step 2: Shared organizational and cross-process prerequisites

Verify approved organizational ownership and consume only authorized prerequisites: product/engineering/costing design from D2R; aggregate demand/supply plans from F2P; inventory policies and logistics interfaces from I2D; supplier/subcontract arrangements from S2P; and accounting/posting policy from R2R. Do not dispatch another E2E's work implicitly.

### Step 3: Develop production strategies — conditional

For approved children, resolve production process design, value-stream mapping, production resources, subcontracting strategy, and production-process correction/change governance. Keep manufacturing mode and production strategy as explicit project decisions.

### Step 4: Production master-data and resource readiness

Confirm approved product structures, versions, units, engineering changes, resources, calendars, capacity, material/status dependencies, quality controls, supplier arrangements, and financial/costing mappings before dependent planning or execution.

### Step 5: Plan production operations — conditional

For individually approved capabilities, create or modify production plans, schedule jobs, prepare release conditions, and estimate production costs according to approved setup. Do not perform planning/scheduling runs or release orders without explicit authorization.

### Step 6: Run production operations — conditional

Only when separately authorized, address starting production, plan adjustments, material/resource consumption, output reporting, subcontract production, and production cost recording. Coordinate physical inventory with I2D, procurement with S2P, and accounting/posting with R2R. These are operational actions, not automatic consequences of scope in the E2E.

### Step 7: Control production quality — conditional

For approved capabilities, configure or plan quality controls for quarantine, inspection, test results, quality cost, nonconformance, corrective/preventative actions, rework, and scrap. Coordinate quality status and physical movement with I2D and product/process changes with D2R. Quality execution remains gated.

### Step 8: Analyze production operations — conditional

For approved children, analyze production costs, quality results, traceability, continuous improvement opportunities, and sustainability metrics. Reconcile to authoritative R2R and operational sources; respect D2R/I2D data ownership.

### Step 9: Data readiness and migration — conditional

Assess only approved data work. Define source authority, reuse permission, mappings, transformations, sequence, traceability, reconciliation, and evidence. Readiness is not import authorization.

### Step 10: Configuration readback and reconciliation

Read back configuration and reconcile required product, resource, inventory, quality, costing, and integration mappings wherever active-project validation policy requires it. Record evidence at authorized project paths before dependent work or completion status.

### Step 11: Optional planning/run validation, transactions, and UAT

Planning runs, scheduling, production or batch orders, kanban, release/start/consumption/output/ending, quality transactions, costing/posting, imports, and UAT occur only where approved scope and `validation_policy` explicitly permit each action. If excluded or disabled, record skipped by design; if scope or permission is unknown, retain unresolved status and route for review.

## Company-Specific Configuration And Data Use

For authorized work:

1. Resolve company-specific values and their source/approval status from active-project inputs and profiles.
2. Build an execution matrix only for approved capabilities, recording approved value, source, owner, legal entity/organizational context, dependency, status, and evidence reference.
3. Apply approved values only in an authorized target and the correct legal entity context; verify context before entity-specific writes where permitted.
4. Read back current configuration before creating or changing it. Do not duplicate approved setup or overwrite differences without an approved change decision.
5. Do not create sample manufacturing setup, product structures, production master data, orders, or transactions. Do not infer defaults or copy reference data unless project scope, source policy, and profile explicitly permit it.

## Data And Migration/Readiness Guidance

When relevant and approved, readiness may cover production products and structures, routes/formulas, resources/calendars/capacity, planning inputs, inventory/material balances and statuses, suppliers/subcontracting references, quality definitions, costing/posting mappings, and traceability data.

For each source, resolve ownership and permission; document mappings, transformations, units, versions, sequence, lineage, reconciliation, and evidence. Coordinate product structures with D2R, inventory and physical logistics with I2D, supplier data with S2P, financial mappings with R2R, and planning inputs with F2P/O2C as applicable.

Source files, entity exports, product structures, workbooks, readiness assessments, or migration artifacts do not authorize imports or operational execution. Imports require explicit approved scope, enabled phase, project data/source policy, an authorized target, resolved profile, and permitted validation.

## Security And Controls

Treat these as candidate control requirements, not universal configurations. Apply only where approved scope and project policy require them:

- Separate production strategy/master-data maintenance, planning, scheduling/release approval, shop-floor reporting, quality inspection/disposition, cost accounting, and posting responsibilities.
- Apply approvals and audit trail to production-plan changes, resource or structure changes, subcontracting, material/resource consumption, output reporting, quality dispositions, rework/scrap, and costing adjustments where relevant.
- Coordinate security and segregation of duties with approved identity policy and with R2R, I2D, S2P, D2R, F2P, and O2C owners.
- Protect product designs, production data, supplier/customer information, employee/resource data, quality records, and financial data according to project-approved access and retention policies.
- Route unresolved functional, security, privacy, or approval decisions to manual review.

## Standard Validation Model

Keep these categories distinct. Apply only those relevant to approved work and permitted by active-project policy; do not mark a category not applicable without project-supported grounds.

1. **Configuration readback:** saved production strategy, planning, resource, scheduling, quality, costing, approval, and security configuration as applicable.
2. **Production/master-data validation:** required products, structures, versions, routes/formulas, resources, calendars, inventory references, quality data, mappings, counts, and traceability.
3. **Cross-process integration validation:** permitted handoff and reconciliation checks with F2P, D2R, I2D, S2P, R2R, and O2C.
4. **Planning/run validation:** input/version checks, plan/schedule configuration, output checks, capacity/material reconciliation. Planning or scheduling execution requires explicit scope and validation authorization.
5. **Transaction validation:** production orders, batches, kanbans, release/start/consumption/output/ending, quality, inventory, subcontracting, and costing/posting transactions only when approved scope and `validation_policy` explicitly permit each action.
6. **UAT:** stakeholder acceptance scenarios and sign-off only when required and explicitly permitted.

A successful run or tool call does not constitute verification. Perform required readback and reconciliation; route unresolved differences to manual review. Do not mark unresolved work validated or complete.

## Stop Conditions

Stop affected work and route it to manual review when:

1. Active project identity, approved scope, enabled phase, legal entity/organizational context, environment permission, or manifest-defined output path is missing or conflicting.
2. A required manufacturing mode, strategy, production group, product structure, route/formula, resource, calendar/capacity, planning policy, costing/posting, quality, inventory, or supplier value is missing or ambiguous.
3. F2P/P2P planning boundaries or D2R, I2D, S2P, R2R, O2C ownership/handoffs are unresolved.
4. A prerequisite would require unauthorized work in another E2E or conflicts with approved scope.
5. Data-source authority, reuse permission, transformation, mapping, profile, or reconciliation is unresolved for approved data work.
6. Existing configuration conflicts with approved project values and no approved change decision authorizes correction.
7. A proposed write, import, planning/scheduling run, production/quality action, transaction, posting, or UAT violates access, scope, data, execution, or validation policy.

Stop only affected dependent work unless the unresolved item blocks the dependency chain. Manual review is not an execution failure; retain unresolved status until an authorized resolution is recorded.

## Skipped-By-Design Behavior

- `OUT_OF_SCOPE`, `FUTURE`, and disabled capabilities/phases are skipped by design, not reported as failures, blockers, or missing implementation.
- `UNKNOWN`, missing scope, unresolved values, ambiguous mappings, and conflicting evidence remain unresolved and route to manual review; do not label them skipped or assume them in scope.
- Do not require discrete, process, or lean manufacturing; production/batch orders; kanban; master planning; finite-capacity scheduling; subcontracting; co-/by-products; formulas; BOMs; routes; shop-floor execution; time registration; quality orders; quarantine; rework/scrap; production costing/posting; make-to-order; configure-to-order; planning optimization; imports; transaction testing; UAT; or any other optional branch unless separately approved and enabled.
- Planning, schedule, quality, cost, or readiness outputs do not authorize production execution or downstream work.

## Project-Relative Logs, Evidence, Reports, Exceptions, And State

Resolve every applicable destination from the active project's manifest and policies:

- **Implementation logs and state:** use only manifest-defined logs/state paths and permitted update policy.
- **Configuration/readback evidence:** use manifest-defined evidence paths for saved setup and reconciliations.
- **Production/master-data and integration evidence:** record approved mappings, traceability, handoffs, and reconciliation at manifest-defined evidence paths.
- **Planning/run and quality evidence:** record only when the associated run or quality activity is approved and permitted.
- **Exceptions/manual review:** use the manifest-defined exceptions path and retain unresolved status and decision provenance.
- **Readiness summaries and reports:** use the manifest-defined reports path when authorized.

Do not hardcode a workspace-root output path or fallback. If the manifest does not authorize a required path, do not create the deliverable; route the missing path to manual review.

## Manual-Review Triggers

Route to manual review for missing or conflicting approved values/profiles; ambiguous product/version or BPC mappings; unresolved manufacturing-mode or production-boundary decisions; unclear F2P/P2P planning ownership; unresolved D2R product-structure/costing, I2D inventory/logistics, S2P subcontracting/procurement, R2R posting/accounting, or O2C demand handoffs; missing source permissions or transformations; unresolved quality, security, or approval policy; prohibited operation requests; or absent project-defined output paths. Research remains an unapproved recommendation until an authorized project decision resolves it.
