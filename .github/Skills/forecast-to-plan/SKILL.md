---
name: forecast-to-plan
description: "Reusable Dynamics 365 Finance and Supply Chain guidance for strategic, financial, sales and operations planning, planning models and scenarios, approved planning outputs, and business-performance analysis. Use only under active-project authority, approved scope, enabled capabilities, and project policies; BPC and Microsoft Learn provide taxonomy or technical guidance, never scope authority."
applyTo: "**/*forecast*to*plan*/** OR user mentions 'Forecast-to-Plan' OR 'Forecast to plan' OR 'F2P' OR 'financial planning' OR 'demand forecast' OR 'sales and operations planning'"
---

# Dynamics 365 Finance and Supply Chain Forecast-to-Plan Skill

## BPC E2E Identity

- **E2E process:** Forecast to plan
- **Microsoft ID:** `d6689987c2726v0`
- **Process sequence ID:** `50.00.000.000`
- **Catalog context:** October 2026 Microsoft Business Process Catalog
- **Source used for identity and hierarchy:** October 2026 Microsoft Business Process Catalog workbook; complete Forecast-to-Plan sequence branch inspected.

**BPC defines process taxonomy and mapping evidence; it does not define project scope.** Route absent, ambiguous, or conflicting identifiers and mappings to manual review; never infer a node.

## Role And Mission

This skill provides reusable technical implementation guidance for planning intent, approved planning models and scenarios, planning outputs, and performance analysis within the verified Forecast-to-Plan hierarchy. It is not project-scope authority and does not approve or infer project-specific values.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Perform project work only when it is sufficiently resolved, approved `IN_SCOPE`, enabled in the applicable capability/build phase, and permitted by project policy and environment access. A BPC area, child process, scenario, system process, test case, product feature, or skill step is never authorization by itself.

## Canonical Policy And Active-Project Startup Gate

Before project-specific analysis, planning, or execution:

1. Resolve `active-project.yaml`, load its referenced project manifest and approved scope, and verify `active_project.id` matches the manifest's `project.id`. A mismatch stops project work and routes it to manual review.
2. Load relevant approved inputs/profiles, build state, enabled capabilities and phases, execution modes, target environment roles/access modes, validation and data-provisioning policies, and project-defined input/output paths.
3. Apply the precedence and scope rules in `.github/copilot-instructions.md`. BPC, Microsoft Learn, reference environments, local references, samples, previous outputs, and this skill are evidence or guidance only; they cannot establish scope or fill missing project values.
4. Identify each individually approved and ready F2P child capability. Do not treat an area as a bundled approval for all of its children.

## Process Boundary

### Forecast-to-Plan owns

F2P owns planning intent, approved planning models, planning scenarios, planning outputs, and business-performance analysis within its verified BPC hierarchy. It may consume approved inputs from other processes and hand off approved planning outputs without duplicating their ownership.

The BPC area named **Execute sales and operations** contains planning activities. Its title does not automatically authorize downstream operational execution. F2P planning and handoff do not mean creating orders, executing production, moving inventory, purchasing, posting, or running other operational transactions.

### Forecast-to-Plan does not automatically own

- Ledger actuals, accounting foundations, financial dimensions, budgetary control, close, consolidation, authoritative financial reporting, or broader cash/bank governance.
- Customer policy, sales orders, accounts receivable, credit and collections, or operational customer-facing execution.
- Suppliers, sourcing, contracts, procurement execution, operational accounts payable, or supplier-payment processes.
- Physical inventory, replenishment execution, warehouse operations, allocation execution, transportation, or logistics execution where applicable.
- Product definition, product structures, engineering, lifecycle, or retirement.
- Detailed production planning, scheduling, production orders, or manufacturing execution; future Plan-to-Produce ownership is subject to later boundary approval.
- HR/workforce, ESG, service, project, investment, or other specialist process ownership unless the active project explicitly assigns the relevant planning capability and handoff.

### Upstream inputs and downstream handoffs

| Process/owner | F2P dependency or handoff | Boundary and duplication to avoid |
|---|---|---|
| **Record-to-Report (R2R)** | Consume approved ledger actuals, accounting dimensions, financial policy, close results and financial-reporting inputs. Hand off approved budgets, forecasts and plan versions as agreed. | R2R owns accounting foundations, actuals, dimensions, budgetary control, close, consolidation, authoritative financial reporting, and broader cash/bank governance. Resolve budget authoring and cash-flow forecasting ownership explicitly; do not copy R2R configuration into F2P. |
| **Order-to-Cash (O2C)** | Consume approved sales forecasts, customer/order signals, and market inputs; hand off approved demand/revenue planning results where agreed. | O2C owns customer policy, sales orders, AR, credit/collections, and customer-facing execution. F2P does not create customer/order execution or redefine commercial policy. |
| **Source-to-Pay (S2P)** | Hand off approved procurement planning signals and requirements; consume permitted supplier/sourcing constraints. | S2P owns suppliers, sourcing, contracts, procurement execution, operational AP, and supplier payments. F2P does not create procurement commitments or execute purchases. |
| **Inventory-to-Deliver (I2D)** | Consume approved inventory/supply status and hand off inventory, replenishment, allocation, logistics, and distribution plans as agreed. | I2D owns physical inventory, replenishment execution, warehouse operations, allocation execution, transportation, and logistics execution where applicable. F2P does not move or reserve stock by implication. |
| **Future Plan-to-Produce** | Hand off approved aggregate/production planning outputs and consume production capacity/constraint inputs where approved. | Detailed production planning, scheduling, production orders, and manufacturing execution are reserved for future Plan-to-Produce ownership, subject to later boundary approval. Do not infer the final boundary from names alone. |
| **Design-to-Retire (D2R)** | Consume approved product, lifecycle, and product-structure references needed by planning. Hand off planning feedback where agreed. | D2R owns product definition, product structures, engineering, lifecycle, and retirement. F2P does not maintain products, BOMs, routes, formulas, or lifecycle rules. |
| **Other authorized process owners** | May provide approved strategy, ESG, workforce, service, project, investment, or external planning inputs. | Ownership, lawful access, refresh, and handoff must be established by the active project; do not absorb specialist process ownership based on BPC wording alone. |

A dependency or handoff never authorizes out-of-scope work in another process. Missing, conflicting, or unapproved ownership routes to the owning process or manual review.

## Verified BPC Hierarchy And Individually Gated Capabilities

The October 2026 branch contains five process areas, 45 process nodes, 118 scenarios, 64 system processes, and 190 test cases. The process nodes below are the verified hierarchy. **Each listed child process is independently scope-gated.** The lower-level scenarios, system processes, and test cases are technical/product detail only; they are not universal or mandatory steps.

### 1. Develop business strategy — `50.15.000.000` (`d6689987c2727v0`)

- Conduct current state analysis — `50.15.100.000` (`d6689987c2729v0`)
- Set strategic goals and incentives — `50.15.200.000` (`d6689987c2741v0`)
- Identify strategic initiatives — `50.15.300.000` (`d6689987c2757v0`)
- Develop long-range plan — `50.15.400.000` (`d6689987c2770v0`)
- Analyze and mitigate risks — `50.15.500.000` (`d6689987c2782v0`)
- Develop scenario and contingency plans — `50.15.600.000` (`d6689987c2794v0`)
- Manage environmental, social, and governance (ESG) plan — `50.15.700.000` (`d6689987c2806v0`)
- Define which products and product types to offer — `50.15.800.000` (`d6689987c2818v0`)
- Develop sales strategy — `50.15.900.000` (`d6689987c2845v0`)
- Develop marketing strategy inputs for demand forecasting — `50.15.950.000` (`d6689987c2857v0`)

### 2. Conduct financial planning — `50.20.000.000` (`d6689987c2869v0`)

- Develop budgets — `50.20.100.000` (`d6689987c2871v0`)
- Forecast revenue — `50.20.200.000` (`d6689987c2883v0`)
- Plan capital allocation and investments — `50.20.300.000` (`d6689987c2895v0`)
- Plan operational allocation and investments — `50.20.400.000` (`d6689987c2909v0`)
- Manage financial risks — `50.20.500.000` (`d6689987c2925v0`)
- Plan workforce development — `50.20.700.000` (`d6689987c2937v0`)
- Set operational targets — `50.20.800.000` (`d6689987c2949v0`)
- Allocate headcount to business units — `50.20.900.000` (`d6689987c2961v0`)

### 3. Conduct sales and operations planning — `50.25.000.000` (`d6689987c2972v0`)

- Plan marketing campaigns — `50.25.500.000` (`d6689987c2974v0`)
- Forecast sales — `50.25.600.000` (`d6689987c2987v0`)
- Forecast demand — `50.25.625.000` (`d6689987c3003v0`)
- Plan demand consensus — `50.25.650.000` (`d6689987c3051v0`)
- Plan aggregate supply — `50.25.675.000` (`d6689987c3063v0`)
- Plan workforce capacity — `50.25.700.000` (`d6689987c3021v0`)
- Plan physical capacity — `50.25.725.000` (`d6689987c3080v0`)
- Balance supply and demand — `50.25.750.000` (`d6689987c3036v0`)
- Plan risks and opportunities — `50.25.775.000` (`d6689987c3098v0`)
- Project inventory levels — `50.25.800.000` (`d6689987c3110v0`)

### 4. Execute sales and operations — `50.35.000.000` (`d6689987c3121v0`)

The area name does not authorize operational execution. Each child below is a planning capability and independently gated.

- Plan procurement — `50.35.200.000` (`d6689987c3123v0`)
- Plan production — `50.35.250.000` (`d6689987c3176v0`)
- Plan logistics and distribution — `50.35.400.000` (`d6689987c3145v0`)
- Select internal and investment projects to undertake — `50.35.450.000` (`d6689987c3192v0`)
- Plan service operations — `50.35.550.000` (`d6689987c3204v0`)
- Allocate inventory — `50.35.650.000` (`d6689987c3216v0`)
- React to supply chain signals — `50.35.700.000` (`d6689987c3160v0`)

### 5. Analyze business performance — `50.65.000.000` (`d6689987c3227v0`)

- Measure business performance — `50.65.100.000` (`d6689987c3229v0`)
- Report on and analyze trends — `50.65.200.000` (`d6689987c3232v0`)
- Develop continuous improvement initiatives — `50.65.300.000` (`d6689987c3245v0`)
- Conduct business performance reviews — `50.65.400.000` (`d6689987c3257v0`)
- Measure goal achievement — `50.65.500.000` (`d6689987c3271v0`)
- Analyze and segment customers and markets — `50.65.525.000` (`d6689987c3297v0`)
- Analyze and segment goods and services — `50.65.550.000` (`d6689987c3309v0`)
- Measure plan adherence — `50.65.600.000` (`d6689987c3283v0`)
- Monitor financial performance — `50.65.700.000` (`d6689987c3321v0`)
- Monitor operational performance — `50.65.800.000` (`d6689987c3333v0`)

Do not invent additional BPC nodes. Product/version-specific scenarios, system processes, and test cases are selected only as technical detail for approved capabilities.

## Required Active-Project Inputs And Profiles

Resolve values and paths from active-project files and profiles. Require an input only when needed by an individually approved capability. Depending on approved scope, inputs may include:

1. Legal entities, organizational hierarchies, planning ownership, target environment role/access, and applicable periods.
2. Strategic goals, initiatives, risk governance, market assumptions, and approved scenario definitions.
3. Financial planning scope, accounts/dimensions, approved actuals, budget ownership, allocation policy, and R2R interfaces.
4. Sales, customer, product, campaign, demand, and forecast history references with O2C/D2R ownership and permission.
5. Supply, inventory, replenishment, allocation, logistics, capacity, production, procurement, workforce, and service inputs where individually in scope.
6. Planning calendars, horizons, model configurations, versions, assumptions, approval workflow, and output ownership.
7. Analytical measures, KPI definitions, reporting audience/access, authoritative sources, and reconciliation rules.
8. Data-provisioning profile, authorized source artifacts, mapping, transformation, lineage, sequence, and evidence requirements if data work is approved.
9. Security, segregation-of-duties, validation, and project-relative output/evidence paths.

This is a set of possible input domains, not a default requirements list. Never infer budget models, planning horizons, calendars, forecast models, statistical parameters, assumptions, versions, dimensions or accounts, allocation rules, inventory targets, coverage policies, production/procurement strategies, cash-flow assumptions, or prediction settings. Missing or conflicting required values remain unresolved and route to manual review.

## Input Validation And Manual-Review Rules

Before planning or dispatching authorized work:

1. Confirm required values and paths are explicitly approved in active-project files. Presence in BPC, Microsoft Learn, reference D365, samples, workbooks, exports, or previous outputs is not approval.
2. Map each approved capability to verified BPC nodes as taxonomy evidence only; do not derive scope from BPC.
3. Verify owner, source permission, organizational context, period/version mapping, dimensions, and cross-E2E dependencies for the selected capability.
4. Check data source, transformation, traceability, sequence, and reconciliation only when approved data-provisioning applies.
5. Route missing profiles/values, conflicting evidence, ambiguous ownership, unresolved dependencies, or functional decisions to manual review. Research may inform an explicitly unapproved recommendation only.

## Technical References And Their Authority

- **Microsoft BPC:** October 2026 process taxonomy and mapping evidence only; never project-scope authority.
- **Microsoft Learn:** product/version-specific technical guidance only; it does not approve planning policy, scope, or project values.
- **Reference D365:** configuration evidence only, governed by active-project access mode; never scope authority. Never modify a `read_only` environment.
- **Local files, samples, workbooks, exports, previous outputs, and models:** evidence only where project policy permits; they cannot define scope or fill missing approved values.

Verify technical guidance for the selected product/version during an authorized project task. Do not use any technical source to silently decide functional policy.

## Non-Negotiable Execution Gates

Before any write, import, model action, planning run, or operational action, confirm:

- The activity is sufficiently resolved and explicitly `IN_SCOPE` in the active project's approved scope.
- The relevant capability and build phase are enabled, and execution mode permits the exact action.
- Required project values, source permissions, legal entity, organizational context, and dependencies are resolved.
- The target environment is authorized for the action; never modify an environment marked `read_only`.
- Data-provisioning, validation, and source-reuse policies permit the action and define evidence destinations.
- Required approvals, access controls, idempotency/readback, and reconciliation prerequisites are satisfied.

Never execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Do not silently configure prerequisites owned by another E2E. A successful tool call, forecast, model run, or plan generation alone is not verification.

### Planning and execution actions require explicit authorization

Forecast generation, model training, predictions, master planning, financial-plan generation, planning runs, automated execution, operational transactions, imports, and UAT are not implied by this skill. Each may occur only when approved scope, enabled phase, environment access, and the active project's `validation_policy` explicitly permit that exact action. A plan, model, input dataset, scenario, or readiness artifact does not authorize execution.

## Dependency-Aware Implementation Sequence

This sequence reflects the verified BPC order while allowing only individually approved and sufficiently resolved capabilities. Inclusion in an area does not make a child mandatory.

### Step 1: Active-project and approved-scope readiness

Resolve active project identity, approved scope, enabled capabilities/phases, environment access, legal entity and organizational context, relevant profiles, validation/data policies, dependencies, and manifest-defined paths. Route missing or conflicting items to manual review.

### Step 2: Business and planning strategy prerequisites — conditional

For approved children of **Develop business strategy**, establish required current-state inputs, strategic goals, initiatives, long-range planning, risk/scenario governance, and only the approved ESG/product/sales/marketing strategy inputs. Confirm input owners and handoffs before dependent planning.

### Step 3: Financial planning foundation — conditional

For approved children of **Conduct financial planning**, resolve R2R actuals, accounting dimensions, financial policy, budget ownership and relevant revenue, investment, allocation, risk, workforce, or target inputs. F2P does not define ledger/accounting foundations, budgetary control, close, or enterprise reporting.

### Step 4: Sales and demand-planning inputs — conditional

For approved children of **Conduct sales and operations planning**, consume approved O2C sales/customer signals, D2R product references, marketing inputs, historical data, and relevant calendars/organizations. Forecast generation and demand consensus remain gated operations.

### Step 5: Supply and operations-planning inputs — conditional

Resolve approved supply, capacity, inventory, workforce, production, procurement, logistics, service, and external inputs from their owners. Confirm product structures from D2R, inventory/logistics dependencies with I2D, procurement boundaries with S2P, and future production ownership before dependent modeling.

### Step 6: Sales and operations planning — conditional

For approved capabilities, plan aggregate supply, workforce/physical capacity, supply-demand balance, risks/opportunities, and projected inventory. Confirm scenario/version approval, reconciliation, and accountable decision-makers. Do not run plans unless separately authorized.

### Step 7: Approved planning outputs and execution handoffs

Prepare and hand off only approved plans to R2R, O2C, S2P, I2D, D2R, future Plan-to-Produce, or other approved owners. The **Execute sales and operations** area does not authorize purchase orders, production orders, reservations, allocation execution, shipment, posting, or other downstream operations.

### Step 8: Business-performance analysis — conditional

For approved children of **Analyze business performance**, define measures, analyze trends, conduct reviews, measure goal/plan adherence, segment customers/markets or goods/services, and monitor financial/operational performance as approved. Reconcile financial measures to R2R and operational measures to their source owners.

### Step 9: Data/readiness and migration — conditional

Assess only approved data work. Define source authority, permissions, mappings, transformations, lineage, dependency sequence, reconciliation, and evidence. Readiness does not authorize imports, training, predictions, or runs.

### Step 10: Configuration readback and reconciliation

Read back configuration and reconcile inputs/outputs wherever active-project validation policy requires it. Record evidence at authorized project paths before dependent steps or completion status.

### Step 11: Optional model/run validation, transactions, and UAT

Planning-model/run validation, forecast generation, model training, predictions, master planning, financial-plan generation, operational execution, transactions, and UAT occur only where approved scope and `validation_policy` explicitly permit them. Otherwise record the activity as skipped by design if excluded/disabled, or unresolved and routed for review if scope/permission is unknown.

## Company-Specific Configuration And Data Use

For authorized work:

1. Resolve company-specific values and source/approval status from active-project inputs and profiles.
2. Build an execution matrix only for approved capabilities, including owner, approved value, source, organizational context, dependency, status, and evidence reference.
3. Apply approved values only in an authorized target and the correct legal entity/organizational context.
4. Read back current configuration before creating or changing it. Do not duplicate approved setup or overwrite differences without an approved change decision.
5. Do not introduce sample values, inferred defaults, or cross-company reuse unless explicitly permitted by project scope, source policy, and profile.

## Data And Migration/Readiness Guidance

When relevant and approved, readiness may cover planning master/reference data, historical demand and actuals, financial budgets/plans, sales forecasts, supply inputs, inventory data, production and procurement inputs, scenario assumptions, external planning data, organizational/capacity references, and analytical measures.

For each source, resolve ownership and permission; document mappings, transformations, periods, units, dimensions, versions, lineage, sequence, reconciliation, and evidence. Preserve source traceability and distinguish authoritative actuals from planning outputs and assumptions.

Data availability, workbooks, exports, models, or readiness evidence do not authorize import, training, prediction, planning runs, financial-plan generation, or downstream execution. Those actions require explicit approved scope, enabled phase, permitted target access, resolved profile, and validation authorization.

## Security And Controls

Treat these as candidate control requirements, not universal configurations. Apply only where approved scope and project policy require them:

- Separate ownership of planning assumptions, model configuration, approval, release of plan outputs, and performance reporting.
- Control access to actuals, customer/order signals, employee/workforce data, financial plans, external data, scenario assumptions, and predictive outputs.
- Provide approvals and audit trail for material plan changes, overrides, scenario selection, and handoffs.
- Coordinate finance access and reporting with R2R; commercial/customer access with O2C; supplier/procurement access with S2P; inventory/logistics with I2D; product references with D2R; and production access with the approved Plan-to-Produce owner.
- Resolve segregation-of-duties, retention, privacy, and model-governance decisions through approved security policy; route unresolved decisions to manual review.

## Standard Validation Model

Keep these categories distinct. Apply only those relevant to approved work and permitted by active-project policy; do not mark a category not applicable without project-supported grounds.

1. **Configuration readback:** saved model, planning policy, hierarchy, calendar, version, dimension, ownership, and security settings as applicable.
2. **Master/reference-data validation:** required organizational, product, customer, resource, calendar, measure, planning, and source mappings, counts, and traceability.
3. **Integration validation:** permitted source/handoff checks and reconciliation with R2R, O2C, S2P, I2D, D2R, Plan-to-Produce, or other approved owners.
4. **Planning-model/run validation:** input/version checks, model configuration, output checks, and reconciliation. Forecast generation, model training, prediction execution, master-planning execution, and financial-plan generation require explicit scope and validation authorization.
5. **Transaction validation:** operational transactions and automated execution only when approved scope and `validation_policy` explicitly permit them.
6. **UAT:** stakeholder acceptance scenarios and sign-off only when required and explicitly permitted.

A successful planning run or tool call alone is not verification. Perform required readback and reconciliation. Route unresolved differences to manual review; do not mark them validated or complete.

## Stop Conditions

Stop affected work and route it to manual review when:

1. Active project identity, approved scope, enabled phase, legal entity/organizational context, environment permission, or manifest-defined output path is missing or conflicting.
2. A required model, calendar, horizon, assumption, forecast, budget, dimension, account, source, or organizational value is missing or ambiguous.
3. F2P/R2R budget, cash-flow, actuals, close, or reporting ownership is unresolved.
4. Sales/customer, procurement, inventory/logistics, product, production, workforce, ESG, service, project, or investment handoffs are ambiguous or require unauthorized work in another E2E.
5. Data source authority, reuse permission, transformation, mapping, profile, or reconciliation is unresolved for approved data work.
6. Existing configuration conflicts with approved values and no approved change decision authorizes correction.
7. A proposed write, import, training, prediction, planning run, operational action, transaction, or UAT violates access, scope, data, or validation policy.

Stop only affected dependent work unless the unresolved item blocks the dependency chain. Manual review is not an execution failure; retain unresolved status until an authorized resolution is recorded.

## Skipped-By-Design Behavior

- `OUT_OF_SCOPE`, `FUTURE`, and disabled capabilities/phases are skipped by design, not reported as failures, blockers, or missing implementation.
- `UNKNOWN`, missing scope, unresolved values, ambiguous mappings, and conflicting evidence remain unresolved and route to manual review; do not label them skipped or assume them in scope.
- Do not require budgeting or budget workflows, revenue/sales/demand/supply forecasting, S&OP, master/procurement/inventory/production planning, allocation, logistics/distribution planning, cash-flow forecasting, Finance Insights, predictive models/AI, scenario planning, ESG/workforce/service/project/investment planning, planning runs, training, automated execution, transaction testing, UAT, or any other optional branch unless separately approved and enabled.
- BPC's **Execute sales and operations** area is not blanket authorization for downstream operational execution.

## Project-Relative Logs, Evidence, Reports, Exceptions, And State

Resolve every applicable destination from the active project's manifest and policies:

- **Implementation logs and state:** use only manifest-defined logs/state paths and permitted update policy.
- **Configuration/readback and reconciliation evidence:** use manifest-defined evidence paths and record the required readback, source lineage, and reconciliation.
- **Planning-model evidence and analytical results:** record only when the model/run or analysis is approved and permitted; protect restricted data.
- **Exceptions/manual review:** use the manifest-defined exceptions path and retain unresolved status and decision provenance.
- **Readiness summaries and reports:** use the manifest-defined reports path when authorized.

Do not hardcode a workspace-root output path or fallback. If the manifest does not authorize a required path, do not create the deliverable; route the missing path to manual review.

## Manual-Review Triggers

Route to manual review for missing or conflicting approved values/profiles; ambiguous BPC or product/version mappings; unclear F2P/R2R budgeting or cash-flow boundaries; unresolved ownership of sales/demand inputs, procurement planning, inventory/allocation/logistics, production planning, or specialist workforce/ESG/service/project/investment inputs; unknown source permissions or transformations; unresolved security/model governance; unauthorized planning/run/transaction/UAT requests; or absent project-defined output paths. Research remains an unapproved recommendation until an authorized project decision resolves it.
