---
name: service-to-deliver
description: "Reusable Dynamics 365 Finance and Supply Chain guidance for service strategy, service work planning and management, service delivery, and service performance analysis. Use only under active-project authority, approved scope, enabled capabilities, and project policies; BPC and Microsoft Learn provide taxonomy or technical guidance, never scope authority."
applyTo: "**/*service*to*deliver*/** OR user mentions 'Service-to-Deliver' OR 'Service to deliver' OR 'service work' OR 'service operations'"
---

# Dynamics 365 Finance and Supply Chain Service-to-Deliver Skill

## BPC E2E Identity

- **E2E process:** Service to deliver
- **Microsoft ID:** `d6689987c9178v0`
- **Process sequence ID:** `95.00.000.000`
- **Catalog context:** October 2026 Microsoft Business Process Catalog
- **Source used for identity and hierarchy:** October 2026 Microsoft Business Process Catalog workbook; complete Service-to-Deliver sequence branch inspected.

**BPC defines process taxonomy and mapping evidence; it does not define project scope.** Route absent, ambiguous, or conflicting identifiers and mappings to manual review; never invent a BPC node.

## Role And Mission

This skill provides reusable technical implementation guidance for the service lifecycle represented by the verified BPC hierarchy: service strategy, planning service work, managing service work, delivering services, and analyzing service performance. It is not project-scope authority and does not approve or infer project-specific values.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Perform project work only when sufficiently resolved, approved `IN_SCOPE`, enabled in the applicable capability/build phase, and permitted by project policy and environment access. A BPC area, child process, scenario, system process, test case, feature, or skill step is never authorization by itself.

Do not assume a specific Dynamics 365 product, module, or application owns a BPC process based on its name. Verify product/version applicability through authorized technical evidence and approved project architecture; where unresolved, route to manual review.

## Canonical Policy And Active-Project Startup Gate

Before project-specific analysis, planning, or execution:

1. Resolve `active-project.yaml`, load its referenced project manifest and approved scope, and verify `active_project.id` matches the manifest's `project.id`. A mismatch stops project work and routes it to manual review.
2. Load relevant approved inputs/profiles, build state, enabled capabilities and phases, execution modes, target environment roles/access modes, validation and data-provisioning policies, and project-defined input/output paths.
3. Apply the precedence and scope rules in `.github/copilot-instructions.md`. BPC, Microsoft Learn, reference environments, local references, samples, previous outputs, and this skill are evidence or guidance only; they cannot establish scope or fill missing project values.
4. Identify each individually approved and ready Service-to-Deliver child capability. Do not treat an area as bundled approval for all its children.

## Process Boundary

### Service-to-Deliver owns

Service-to-Deliver owns the service lifecycle represented by its five verified BPC process areas: develop service strategy, plan service work, manage service work, deliver services, and analyze service performance. Each child process remains independently scope-gated. Application/product assignment and operational boundaries must be resolved from approved architecture, not inferred from taxonomy labels.

### Service-to-Deliver does not own

- Customer policy, customer-facing commercial terms, sales/customer order execution, customer invoice execution, receivables, credit/collections, or settlement owned by Order-to-Cash (O2C).
- Physical inventory, warehouse execution, picking, issue, return, replenishment, truck-stock movement, and physical logistics owned by Inventory-to-Deliver (I2D).
- Supplier sourcing, procurement, supplier contracts, external-service purchasing, supplier invoices/AP, and supplier payments owned by Source-to-Pay (S2P).
- Project contracts, project task/work governance, project time/expense, project resource and financial processes owned by Project-to-Profit; project-based service requires an explicit boundary.
- Enterprise capital-asset lifecycle and asset accounting owned by Acquire-to-Dispose (A2D); customer-owned/serviceable assets must be distinguished from enterprise fixed assets.
- Aggregate demand and capacity planning owned by Forecast-to-Plan (F2P), except individually approved service-planning capabilities assigned to this process.
- Ledger, financial dimensions, accounting foundations, posting governance, close, and authoritative financial reporting owned by Record-to-Report (R2R).
- Product and serviceable item definitions and lifecycle owned by Design-to-Retire (D2R).

These boundaries do not decide ownership of service agreements, warranties, SLAs, pricing, service assets, scheduling, billing, or product-specific service operations by naming alone. Resolve overlaps through approved project architecture.

### Upstream dependencies and downstream handoffs

| Related E2E | Dependency or handoff | Ownership to preserve |
|---|---|---|
| **Order-to-Cash (O2C)** | Consume approved customer, commercial, agreement, and service-demand inputs; provide approved service status, time/parts/fees, and billing-support data as agreed. | O2C owns customer policy, commercial customer execution, invoicing, AR, and collections. Explicitly resolve service pricing, contracts, warranties, SLAs, invoice proposals, and billing responsibility. |
| **Inventory-to-Deliver (I2D)** | Provide service-part demand and consume approved availability/status; coordinate issue, return, truck stock, replenishment, and logistics. | I2D owns physical stock, warehouse, picking, issue/return, and physical logistics execution. Service parts allocation does not authorize movement. |
| **Source-to-Pay (S2P)** | Provide contractor/provider work requirements and consume approved supplier/service arrangements. | S2P owns sourcing, suppliers, supplier contracts, procurement, AP, and supplier payments. Service planning does not authorize purchase or supplier transactions. |
| **Project-to-Profit** | Coordinate project-based service contracts, task/work, resource, time/expense, cost, and billing data. | Project-to-Profit owns project lifecycle and project financials. Resolve which process records work and time, applies project financial treatment, and owns customer billing handoff. |
| **Acquire-to-Dispose (A2D)** | Consume approved enterprise asset information and hand off asset-register/lifecycle changes where relevant. | A2D owns enterprise capital asset lifecycle. Distinguish enterprise fixed assets from customer-owned or serviceable assets. |
| **Forecast-to-Plan (F2P)** | Consume approved service-demand and capacity plans; provide service workload/capacity signals where agreed. | F2P owns aggregate planning and forecasts where authorized. Resolve boundary between service demand/capacity modeling and operational scheduling. |
| **Record-to-Report (R2R)** | Consume approved accounting, dimensions, posting and close decisions; hand off approved service cost/revenue data and reconciliation inputs. | R2R owns accounting foundations, posting governance, close, and authoritative financial reporting. Service profitability analysis must reconcile to authoritative financial sources. |
| **Design-to-Retire (D2R)** | Consume approved serviceable products, items, parts, and product-lifecycle references. | D2R owns product/item definition, structures, engineering, and lifecycle. Service work must not define or change product master data. |

Dependencies and handoffs do not authorize out-of-scope work in another E2E. Missing, conflicting, or unapproved ownership routes to the owning process or manual review.

## Verified BPC Hierarchy And Individually Gated Capabilities

The October 2026 branch contains five process areas, 37 processes, 184 scenarios, 38 system processes, and 110 test cases. The process nodes below are the verified hierarchy. **Each listed child process is independently scope-gated.** Scenarios, system processes, and test cases are product/technical details only—not universal or mandatory skill steps.

### 1. Develop service strategy — `95.05.000.000` (`d6689987c9179v0`)

- Develop service pricing strategy — `95.05.100.000` (`d6689987c9181v0`)
- Develop service policies — `95.05.200.000` (`d6689987c9200v0`)
- Develop service catalogs — `95.05.300.000` (`d6689987c9216v0`)
- Define service contracts — `95.05.400.000` (`d6689987c9235v0`)
- Define service risk management strategy — `95.05.500.000` (`d6689987c9251v0`)
- Define service scheduling approach — `95.05.600.000` (`d6689987c9266v0`)
- Define service workflows — `95.05.650.000` (`d6689987c9282v0`)
- Develop frontline team — `95.05.700.000` (`d6689987c9287v0`)
- Forecast service demand — `95.05.750.000` (`d6689987c9292v0`)
- Develop contractor network — `95.05.800.000` (`d6689987c9298v0`)

### 2. Plan service work — `95.15.000.000` (`d6689987c9302v0`)

- Model service capacity — `95.15.100.000` (`d6689987c9304v0`)
- Plan service demand — `95.15.200.000` (`d6689987c9323v0`)
- Forecast service parts demand — `95.15.300.000` (`d6689987c9340v0`)
- Plan service contractor work — `95.15.500.000` (`d6689987c9358v0`)
- Manage service assets — `95.15.600.000` (`d6689987c9375v0`)

### 3. Manage service work — `95.25.000.000` (`d6689987c9382v0`)

- Receive service requests — `95.25.100.000` (`d6689987c9384v0`)
- Maintain open service requests — `95.25.200.000` (`d6689987c9408v0`)
- Allocate service parts inventory — `95.25.300.000` (`d6689987c9424v0`)
- Deploy service resources — `95.25.400.000` (`d6689987c9438v0`)
- Monitor service assets — `95.25.600.000` (`d6689987c9460v0`)
- Coordinate service work with customer — `95.25.650.000` (`d6689987c9474v0`)
- Schedule frontline workers — `95.25.950.000` (`d6689987c9482v0`)

### 4. Deliver services — `95.35.000.000` (`d6689987c9491v0`)

- Gather work order details — `95.35.025.000` (`d6689987c9493v0`)
- Track fronline worker location — `95.35.050.000` (`d6689987c9499v0`)
- Perform service tasks — `95.35.100.000` (`d6689987c9503v0`)
- Collaborate on service work — `95.35.200.000` (`d6689987c9522v0`)
- Manage service truck inventory — `95.35.300.000` (`d6689987c9538v0`)
- Update asset register — `95.35.400.000` (`d6689987c9558v0`)
- Collect customer feedback — `95.35.600.000` (`d6689987c9578v0`)
- Record service timesheet — `95.35.800.000` (`d6689987c9596v0`)
- Update work order details — `95.35.900.000` (`d6689987c9614v0`)
- Finalize work orders — `95.35.950.000` (`d6689987c9620v0`)

### 5. Analyze service performance — `95.45.000.000` (`d6689987c9624v0`)

- Measure frontline worker service performance — `95.45.100.000` (`d6689987c9626v0`)
- Optimize service performance — `95.45.200.000` (`d6689987c9643v0`)
- Analyze service profitability — `95.45.300.000` (`d6689987c9660v0`)
- Identify service trends — `95.45.500.000` (`d6689987c9678v0`)
- Monitor service quality — `95.45.600.000` (`d6689987c9695v0`)

The BPC title “Track fronline worker location” is reproduced as catalog text; verify source interpretation before using it as a product capability name. Do not invent additional nodes. Product/version-specific scenarios, system processes, and test cases may be selected as technical detail only for an approved capability.

## Required Active-Project Inputs And Profiles

Resolve values and paths from active-project files and profiles. Require an input only when needed by an individually approved capability. Depending on approved scope, relevant decisions may include:

1. Legal entities, service organization, operating locations, target environment role/access, and service ownership.
2. Service offerings/types, policies, catalogs, tasks, workflows, pricing, service risk, and scheduling approach.
3. Customer, service contract/agreement, warranty, subscription, SLA, coverage, funding, and commercial terms where relevant.
4. Service requests, work-order lifecycle, priorities, customer coordination, acceptance, and closeout requirements.
5. Resources/workers, roles, skills, territories, calendars, availability, capacity, mobile/location access, and contractor arrangements.
6. Service parts/items, truck stock, warehouse, picking, issue/return, replenishment, and traceability interfaces where applicable.
7. Customer/service asset identity, ownership, coverage, installed base, condition, and A2D/D2R/R2R handoffs.
8. Supplier/provider, external-service, subcontract, procurement and invoice dependencies where relevant.
9. Time/expense, project linkage, cost, pricing/billing, tax, accounts/dimensions, posting, and reporting dependencies where approved.
10. Service performance, quality, profitability, trend measures, data permissions, and source reconciliation.
11. Data profile, approved source artifacts, mapping, transformation, ownership, sequence, reconciliation, and traceability if data work is approved.
12. Security, privacy, validation, segregation-of-duties, and manifest-defined input/output/evidence paths.

This is a set of possible input domains, not a default requirements list. Never infer service types, agreements, pricing, SLA rules, service intervals, territories, resource skills, calendars, service item rules, warranty policies, billing methods, charge rules, accounts, posting profiles, tax, parts policies, subcontracting rules, or customer/supplier terms. Missing or conflicting required values remain unresolved and route to manual review.

## Input Validation And Manual-Review Rules

Before planning or dispatching authorized work:

1. Confirm required values and paths are explicitly approved in active-project files. Presence in BPC, Microsoft Learn, reference D365, samples, workbooks, exports, or previous outputs is not approval.
2. Map each approved capability to verified BPC nodes as taxonomy evidence only; do not derive scope from BPC.
3. Verify product/version applicability, legal entity/organization, customer/service-asset ownership, resource and parts mappings, financial dependencies, and cross-E2E handoffs.
4. Validate source permission, mappings, transformations, traceability, sequence, and reconciliation only when approved data-provisioning applies.
5. Route missing profiles/values, conflicting evidence, ambiguous ownership, unresolved prerequisites, or functional/security decisions to manual review. Research may inform an explicitly unapproved recommendation only.

## Technical References And Their Authority

- **Microsoft BPC:** October 2026 taxonomy and process-mapping evidence only; never project-scope authority.
- **Microsoft Learn:** product/version-specific technical guidance only; it does not approve project scope, service policy, product ownership, or values.
- **Reference D365:** configuration evidence only, governed by active-project access mode; never scope authority. Never modify a `read_only` environment.
- **Local files, service data, exports, workbooks, samples, previous outputs, and migration artifacts:** evidence only where project policy permits; they cannot define scope or fill missing approved values.

Verify the product/application path for the approved capability rather than assigning it based on the process name. Do not use any technical source to silently decide customer, supplier, asset, service, financial, or workforce policy.

## Non-Negotiable Execution Gates

Before any write, import, service planning/scheduling action, work-order action, inventory movement, procurement, billing, posting, or operational transaction, confirm:

- The activity is sufficiently resolved and explicitly `IN_SCOPE` in the active project's approved scope.
- The relevant capability and build phase are enabled, and execution mode permits the exact action.
- Required project values, source permissions, legal entity/organizational context, and dependencies are resolved.
- The target environment is authorized for the action; never modify an environment marked `read_only`.
- Data-provisioning, validation, and source-reuse policies permit the action and define evidence destinations.
- Required approvals, access/privacy controls, idempotency/readback, and reconciliation prerequisites are satisfied.

Never execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Do not silently configure a prerequisite owned by another E2E. A successful tool call alone is not verification.

### Service and operational actions require explicit authorization

Service/work-order creation or updates, scheduling, dispatch, inventory issue/return or truck-stock movement, purchases, contractor execution, time/expense registration, billing/invoicing, posting, imports, and UAT are not implied by this skill. Each may occur only when approved scope, enabled phase, environment access, and the active project's `validation_policy` explicitly permit that exact action. A service plan, source file, agreement, work order, export, or readiness assessment does not authorize execution.

## Dependency-Aware Implementation Sequence

This sequence is conditional. Preserve dependencies for selected work, but do not require every area or child capability.

### Step 1: Active-project and approved-scope readiness

Resolve active project identity, approved scope, enabled capabilities/phases, environment access, legal entity/organization, relevant profiles, validation/data policies, dependencies, product/application applicability, and manifest-defined paths. Route missing or conflicting items to manual review.

### Step 2: Shared organization, finance, product and customer prerequisites

Consume approved organization/security, financial, customer, product/service-item, asset, resource, and inventory decisions from their owners. Do not perform another E2E's setup implicitly.

### Step 3: Develop service strategy — conditional

For approved children, resolve service pricing strategy, service policies/catalogs, contracts, risk, scheduling approach, workflows, frontline team, service demand forecast, and contractor network as relevant. Keep all values and product choices project-approved.

### Step 4: Service offerings/types and service-master foundation

Confirm approved service offerings/types, tasks, catalog and product references, compatible parts, service workflows, and customer/service asset links. D2R owns product/service item definitions; resolve contracts and asset identity with O2C/A2D as applicable.

### Step 5: Customer/service agreement dependencies — conditional

Resolve customer, agreement, warranty, subscription, SLA, coverage and commercial/billing terms only when approved. Coordinate customer-facing policy and invoicing with O2C.

### Step 6: Resource, workforce, skills, territory and capacity dependencies

Resolve worker/resource identity, skills, territories, calendars, availability, capacity, contractor references, privacy/access and labor-cost policies with approved owners. Coordinate aggregate demand/capacity with F2P and project-resource work with Project-to-Profit.

### Step 7: Plan service work — conditional

For approved capabilities, model capacity, plan demand, forecast parts, plan contractor work and manage service assets. Forecasting or planning execution remains gated; it does not authorize dispatch or work.

### Step 8: Manage service work — conditional

For approved capabilities, handle request intake and open requests, parts allocation interfaces, resource deployment, asset monitoring, customer coordination and frontline scheduling. Coordinate physical parts execution with I2D. Work-order creation, allocation, deployment and scheduling actions require explicit authorization.

### Step 9: Parts/material and inventory integration

Define approved interfaces for parts availability, warehouse picking, issue/return, truck stock, replenishment and reconciliation with I2D. S2D does not execute physical inventory movement by implication.

### Step 10: External-service/subcontract procurement integration

Resolve contractor network and planned work, then hand procurement requirements to S2P. Supplier onboarding, purchasing, external-service procurement, supplier invoices and payments remain S2P-owned.

### Step 11: Deliver services — conditional

For approved capabilities, define work details, collaboration, task execution, worker-location/privacy controls, truck-stock interface, asset-register handoff, customer feedback, time capture, work-order updates and closeout. Do not create or execute service work without explicit authorization.

### Step 12: Time, expense, cost and billing integration

Resolve service time/expense capture, project links, service cost, pricing/charges, customer billing, tax, accounting, posting and settlement responsibilities with Project-to-Profit, O2C and R2R. No financial or customer transaction is implied.

### Step 13: Service analysis and performance — conditional

For approved children, measure frontline worker performance, optimize performance, analyze profitability/trends, and monitor quality. Reconcile financial measures with R2R and operational/customer/resource measures with their authoritative owners.

### Step 14: Data/migration readiness — conditional

Assess approved sources, permissions, mappings, transformations, sequencing, lineage, reconciliation and evidence. Readiness is not import authorization.

### Step 15: Configuration readback and reconciliation

Perform required configuration readback and reconciliation under the active project's validation policy before dependent work or sign-off.

### Step 16: Optional transactional validation and UAT

Service/work-order creation, scheduling, dispatch, inventory movement, purchasing, contractor work, time/expense, billing, posting, imports, and UAT occur only where approved scope and `validation_policy` explicitly permit each action. If excluded or disabled, record skipped by design; if scope or permission is unknown, retain unresolved status and route for review.

## Company-Specific Configuration And Data Use

For authorized work:

1. Resolve company-specific values and their source/approval status from active-project inputs and profiles.
2. Build an execution matrix only for approved capabilities, recording approved value, source, owner, legal entity/organization, dependency, status, and evidence reference.
3. Apply approved values only in an authorized target and correct legal entity/organizational context.
4. Read back current configuration before creating or changing records. Do not duplicate approved setup or overwrite differences without an approved change decision.
5. Do not create sample service data, agreements, resources, customers, work orders, transactions, invoices, or sample values. Do not infer defaults or copy reference data unless project scope, source policy, and profile explicitly permit it.

## Data And Migration/Readiness Guidance

When relevant and approved, readiness may cover service offerings/types, customers, customer/service assets, agreements/contracts, resources/workers/skills, territories/calendars, service items and parts, service tasks, pricing/billing references, and open service work.

For each source, resolve ownership and permission; document mappings, transformations, sequence, lineage, reconciliation, and evidence. Distinguish customer-owned/serviceable assets from enterprise fixed assets and product records. Coordinate with O2C, I2D, S2P, Project-to-Profit, A2D, F2P, R2R, and D2R owners as applicable.

Artifacts, exports, workbooks, or readiness assessments do not authorize imports or operational execution. Imports require explicit approved scope, enabled phase, project data/source policy, authorized target, resolved profile, and permitted validation.

## Security And Controls

Treat these as candidate control requirements, not universal configurations. Apply only where approved scope and project policy require them:

- Separate service policy/catalog maintenance, request triage, schedule/dispatch, field execution, parts custody, contractor management, asset-register updates, time/expense approval, customer billing, and financial posting responsibilities.
- Control access to customer data, service assets, worker location, workforce/skills, service history, supplier information, parts inventory, contract/billing terms, and financial results.
- Define approvals, audit trails, exception handling, and privacy/retention controls for work-order changes, parts issue/return, time/expense, subcontracting, asset changes, billing and closeout where relevant.
- Coordinate segregation of duties with approved identity/security policy and the relevant E2E owners.
- Route unresolved functional, security, privacy, or approval decisions to manual review.

## Standard Validation Model

Keep these categories distinct. Apply only those relevant to approved work and permitted by active-project policy; do not mark a category not applicable without project-supported grounds.

1. **Configuration readback:** saved service policy, catalog, workflow, contract, resource/scheduling, billing and security configuration as applicable.
2. **Service/master-data validation:** required service offerings/types, customers, service/customer assets, agreements, workers/skills, territories/calendars, parts, tasks, mappings, counts and traceability.
3. **Integration validation:** permitted source/handoff checks and reconciliation with O2C, I2D, S2P, Project-to-Profit, A2D, F2P, R2R, D2R, or other approved owners.
4. **Service planning/run validation:** input/version checks, capacity/demand/parts model configuration, schedule/output checks and reconciliation. Forecast, scheduling, dispatch and optimization execution require explicit authorization.
5. **Transaction validation:** service/work-order creation, inventory issue/return, time/expense, external procurement, billing/invoicing, posting and operational actions only when approved scope and `validation_policy` explicitly permit each action.
6. **UAT:** stakeholder acceptance scenarios and sign-off only when required and explicitly permitted.

A successful tool call alone is not verification. Perform required readback and reconciliation. Route unresolved differences to manual review; do not mark unresolved work validated or complete.

## Stop Conditions

Stop affected work and route it to manual review when:

1. Active project identity, approved scope, enabled phase, legal entity/organizational context, environment permission, product applicability, or manifest-defined output path is missing or conflicting.
2. A required service type, agreement, pricing, SLA, interval, territory, skill, calendar, service item, warranty, billing, charge, account, posting, tax, parts, subcontracting, customer, or supplier value is missing or ambiguous.
3. Customer/service asset versus enterprise fixed asset or product-record ownership is unresolved.
4. O2C billing/customer, I2D physical inventory, S2P contractor/procurement, Project-to-Profit resource/time/financial, F2P planning, R2R accounting, or D2R product handoff is unclear or would require unauthorized work.
5. Data-source authority, reuse permission, transformation, mapping, profile, or reconciliation is unresolved for approved data work.
6. Existing configuration conflicts with approved values and no approved change decision authorizes correction.
7. A proposed write, import, service plan/run, scheduling/dispatch action, work order, inventory movement, purchase, invoice, posting, transaction, or UAT violates access, scope, data, execution, or validation policy.

Stop only affected dependent work unless the unresolved item blocks the dependency chain. Manual review is not an execution failure; retain unresolved status until an authorized resolution is recorded.

## Skipped-By-Design Behavior

- `OUT_OF_SCOPE`, `FUTURE`, and disabled capabilities/phases are skipped by design, not reported as failures, blockers, or missing implementation.
- `UNKNOWN`, missing scope, unresolved values, ambiguous mappings, and conflicting evidence remain unresolved and route to manual review; do not label them skipped or assume them in scope.
- Do not require service agreements, warranties, service subscriptions, service orders, work orders, dispatching, scheduling, mobile/field service, service parts, returns, repairs, maintenance, customer/internal assets, resource scheduling, timesheets, expenses, subcontracting, customer invoicing, service-level agreements, preventive/reactive service, transaction testing, UAT, or any other optional branch unless separately approved and enabled.
- BPC membership, a work plan, readiness artifact, or service handoff does not authorize operational service execution or another E2E's activity.

## Project-Relative Logs, Evidence, Reports, Exceptions, And State

Resolve every applicable destination from the active project's manifest and policies:

- **Implementation logs and state:** use only manifest-defined logs/state paths and permitted update policy.
- **Configuration/readback evidence:** use manifest-defined evidence paths for saved setup and reconciliations.
- **Service/master-data and integration evidence:** record approved mappings, source traceability, handoffs, and reconciliation at manifest-defined evidence paths.
- **Planning/run and analytical evidence:** record only when planning/run or analysis is approved and permitted; protect restricted data.
- **Exceptions/manual review:** use the manifest-defined exceptions path and retain unresolved status and decision provenance.
- **Readiness summaries and reports:** use the manifest-defined reports path when authorized.

Do not hardcode a workspace-root output path or fallback. If the manifest does not authorize a required path, do not create the deliverable; route the missing path to manual review.

## Manual-Review Triggers

Route to manual review for missing or conflicting approved values/profiles; ambiguous BPC or product/version mappings; unverified application/product ownership; unclear service contracts, pricing, warranties, SLAs, billing or invoice-proposal boundaries; unresolved customer-asset versus fixed-asset/product ownership; unclear service demand/capacity versus scheduling; unresolved workforce/location privacy; parts and physical inventory ownership; contractor procurement; project time/expense/financial overlap; service accounting/posting ownership; unknown source permissions or transformations; unresolved security/approval decisions; unauthorized operation requests; or absent project-defined output paths. Research remains an unapproved recommendation until an authorized project decision resolves it.
