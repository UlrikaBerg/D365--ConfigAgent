---
name: rent-to-return
description: |
  **RENT-TO-RETURN IMPLEMENTATION SKILL** — Reusable technical guidance for rental strategy, agreement lifecycle, fulfillment coordination, active-rental management, returns, and rental performance analysis. Execute only sufficiently resolved work authorized by the active project's approved scope, enabled capabilities and phases, environment access, and project policies. Microsoft BPC and Microsoft Learn provide taxonomy or technical guidance only; neither grants scope authority.
applyTo: "**/*rent*to*return*/** OR user mentions 'Rent-to-Return' OR 'Rent to return' OR 'rental agreements'"
---

# Rent-to-Return Implementation Skill

## BPC E2E Identity

- **E2E process:** Rent to return
- **Microsoft ID:** `d6689987c132835v0`
- **Process sequence ID:** `93.00.000.000`
- **Catalog context:** October 2026 Microsoft Business Process Catalog
- **Source used for identity and hierarchy:** `Microsoft BPC/Business Process Catalog OCT 2026.xlsx`, read locally in read-only mode; the complete Rent-to-Return branch was inspected.
- The verified branch contains six process areas, 25 Process nodes, and 59 scenarios. Only the six areas and 25 Process nodes are enumerated here. Scenarios and lower-level catalog details are not universal or mandatory work.

**BPC defines process taxonomy and mapping evidence; it does not define project scope.** Never invent or infer a missing catalog node, mapping, or project authorization.

## Role and Mission

This skill provides reusable technical implementation guidance for Rent-to-Return as an end-to-end business process. It is not project-scope authority and does not approve or infer project-specific values. It supports only sufficiently resolved work explicitly approved `IN_SCOPE` by the active project, for enabled capabilities and phases, under the project's policies and authorized environment access.

Do not assume that one Dynamics 365 application, module, or product owns the complete E2E. Confirm product/version applicability and application ownership from authorized technical evidence and approved project architecture. Treat unresolved application assignment or functional ownership as a manual-review item.

## Canonical Policy and Active-Project Startup Gate

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy; do not replace or reinterpret it. Before project-specific analysis, planning, or execution:

1. Resolve `active-project.yaml`, load its referenced project manifest and approved scope, and verify that `active_project.id` matches the referenced manifest's `project.id`. If the identity is missing or mismatched, stop project work and route it to manual review.
2. Load relevant approved inputs and profiles, build state, enabled capabilities and phases, execution modes, environment roles and access modes, validation and data-provisioning policies, and project-specific input/output paths.
3. Apply the canonical policy to all conflicts, unknowns, scope decisions, and execution decisions. Do not infer this E2E is in scope from the existence of this skill, a BPC node, or a reference artifact.
4. Identify each individually approved and ready child capability. An approved area does not automatically approve all of its children or dependencies.

This reusable skill does not establish scope for any project, including MTO-Demo.

## Process Boundary and Cross-E2E Ownership

### Rent-to-Return owns

Rental-specific strategy and policies, rental agreement lifecycle, fulfillment coordination, active-rental management, rental returns, and rental performance analysis, as represented in the verified BPC hierarchy below. It coordinates the rental lifecycle and its handoffs; it does not absorb another E2E's execution ownership. Every child capability remains independently scope-gated.

### Rent-to-Return does not own

- Customer/commercial policy, customer invoicing, accounts receivable, credit, or collections owned by **Order-to-Cash**.
- Physical inventory, warehouse execution, picking, issue, receipt, physical return, reservation execution, or physical movement owned by **Inventory-to-Deliver**.
- Approved inspection, repair/service work, maintenance execution, or readiness restoration owned by **Service-to-Deliver**.
- Enterprise fixed-asset lifecycle, fixed-asset accounting, depreciation, or disposal owned by **Acquire-to-Dispose**.
- Product/item definitions, variants, and product lifecycle owned by **Design-to-Retire**.
- Accounting foundations, posting governance, close, or authoritative financial reporting owned by **Record-to-Report**.
- External rental-item/service sourcing, suppliers, procurement, accounts payable, or supplier payments owned by **Source-to-Pay**.

Do not infer ownership merely because a value or asset appears in more than one process. Route ambiguous or overlapping ownership for an approved decision.

### Upstream dependencies and downstream handoffs

| Related E2E | Dependency or handoff | Ownership to preserve |
|---|---|---|
| **Order-to-Cash** | Consume approved customer and commercial inputs. Provide approved rental agreement/billable information to the designated customer-billing owner where applicable. | Order-to-Cash owns customer/commercial policy, customer invoicing, AR, credit, and collections. Rental pricing, deposits, billing intervals, recurring billing, charges, and commercial terms require explicit decisions; this skill does not define them. |
| **Inventory-to-Deliver** | Coordinate approved availability/allocation and requests for physical fulfillment or return. | Inventory-to-Deliver owns physical inventory, warehouse execution, reservation execution, picking, issue, receipt, return, and movements. A rental request or reservation decision does not authorize physical execution. |
| **Service-to-Deliver** | Hand off approved inspection, service, repair, maintenance, incident-response, or readiness-restoration needs where applicable. | Service-to-Deliver owns approved service work and execution. Rental lifecycle status does not authorize a service transaction. |
| **Acquire-to-Dispose** | Consume approved ownership/asset references and hand off asset lifecycle changes where applicable. | Acquire-to-Dispose owns enterprise fixed assets, asset accounting, depreciation, and disposal. Do not infer an asset classification or accounting treatment from rental use. |
| **Design-to-Retire** | Consume approved rental-item/product and variant references. | Design-to-Retire owns product/item definition, variants, and lifecycle. Do not create or alter product masters as part of this E2E unless separately approved by the owning scope. |
| **Record-to-Report** | Consume approved accounting, posting, and reporting requirements; provide agreed rental data for reconciliation or analysis. | Record-to-Report owns accounting foundations, posting governance, close, and authoritative financial reporting. Do not infer accounts, tax, posting profiles, or accounting policy. |
| **Source-to-Pay** | Consume approved sourcing/supplier availability or service inputs where relevant. | Source-to-Pay owns external sourcing, supplier relationships, procurement, AP, and supplier payments. Rental demand does not authorize procurement. |

Dependencies and handoffs do not grant authorization to execute another E2E's work. A handoff is conditional on its owner, approved scope, enabled capability, and policies.

## Verified BPC Hierarchy and Individually Scope-Gated Capabilities

The following six process areas and 25 child Process nodes were reverified against the October 2026 catalog workbook. Each area and every child node is independently governed by active-project scope, capability/phase enablement, and policy. Listing a node provides taxonomy only; it does not make it required or authorize it. The node identifiers below are the BPC process sequence IDs and Microsoft IDs.

### 1. Define rental strategy and policies — `93.10.000.000` (`d6689987c132837v0`)

- Develop rental operating policies — `93.10.010.000` (`d6689987c132845v0`)
- Develop rental contract and pricing models — `93.10.020.000` (`d6689987c132847v0`)
- Define rental risk policies — `93.10.030.000` (`d6689987c132846v0`)

### 2. Initiate rental agreements — `93.20.000.000` (`d6689987c132836v0`)

- Capture rental demand — `93.20.010.000` (`d6689987c132863v0`)
- Manage rental item availability — `93.20.020.000` (`d6689987c132864v0`)
- Prepare rental quotations — `93.20.030.000` (`d6689987c132862v0`)
- Reserve rental item — `93.20.040.000` (`d6689987c132878v0`)
- Establish rental agreements — `93.20.050.000` (`d6689987c132879v0`)

### 3. Fulfill rental agreements — `93.30.000.000` (`d6689987c132838v0`)

- Prepare rental item — `93.30.010.000` (`d6689987c132880v0`)
- Deliver rental item — `93.30.020.000` (`d6689987c132897v0`)
- Handover rental item — `93.30.030.000` (`d6689987c132898v0`)

### 4. Manage active rentals — `93.40.000.000` (`d6689987c132840v0`)

- Monitor active rentals — `93.40.010.000` (`d6689987c132899v0`)
- Modify rental agreements — `93.40.020.000` (`d6689987c132915v0`)
- Support rental customers — `93.40.030.000` (`d6689987c132917v0`)
- Manage rental item protection — `93.40.040.000` (`d6689987c132919v0`)
- Manage rental incidents — `93.40.050.000` (`d6689987c132933v0`)

### 5. Return rental items — `93.50.000.000` (`d6689987c132839v0`)

- Initiate rental returns — `93.50.010.000` (`d6689987c132932v0`)
- Collect rental item — `93.50.020.000` (`d6689987c132934v0`)
- Inspect returned rental item — `93.50.030.000` (`d6689987c132948v0`)
- Restore rental item readiness — `93.50.040.000` (`d6689987c132950v0`)
- Close rental agreements — `93.50.050.000` (`d6689987c132949v0`)

### 6. Analyze rental performance — `93.60.000.000` (`d6689987c132841v0`)

- Measure rental fleet utilization — `93.60.010.000` (`d6689987c132963v0`)
- Analyze rental operations — `93.60.020.000` (`d6689987c132964v0`)
- Analyze rental financial performance — `93.60.030.000` (`d6689987c132965v0`)
- Forecast rental demand — `93.60.040.000` (`d6689987c132973v0`)

The 59 scenarios in the catalog are not mandatory skill steps and do not broaden scope. Do not add or infer BPC nodes absent from the verified hierarchy.

## Required Active-Project Inputs and Profiles

Resolve values and source paths from active-project files and profiles. Require an input only when needed by an individually approved capability. Depending on approved scope, inputs may include:

1. Active project identity, approved scope mapping, enabled capabilities/phases, environment role/access mode, legal entity and organizational context.
2. Approved rental strategy, operating/risk policies, agreement lifecycle decisions, and designated decision owners.
3. Rental-demand and customer references, customer/commercial terms, and quotation/agreement requirements where individually approved.
4. Approved rental-item/product references, item condition/readiness, ownership/asset references, and associated D2R/A2D decisions.
5. Availability, locations, inventory status, reservation boundaries, and I2D handoff requirements where relevant.
6. Fulfillment, delivery/pickup, custody-transfer, and physical execution handoff requirements where approved.
7. Active-rental monitoring, agreement-change, customer-support, protection, and incident requirements where approved.
8. Return initiation, collection, inspection, readiness, agreement closure, and physical-return handoff decisions where applicable.
9. Approved service/maintenance, billing, charge, deposit, tax, accounting, posting, and reporting inputs from their owning processes where individually relevant.
10. Supplier/procurement dependencies, if any, from the approved Source-to-Pay scope.
11. Data-provisioning profile, source ownership/permission, mapping, transformation, sequencing, reconciliation, and traceability requirements if data work is approved.
12. Security, segregation-of-duties, validation, evidence, and manifest-defined input/output paths.

This list identifies possible input domains, not a default requirements list. Never infer rental policies, pricing, deposits, billing intervals, rental periods, return or damage/late-fee rules, availability, customer terms, inventory rules, asset classifications, depreciation, accounts, posting profiles, tax, or service/maintenance policies. Blank, `UNKNOWN`, missing, or conflicting required values remain unresolved and route to manual review. Research may inform an explicitly unapproved recommendation only.

## Input Validation and Manual-Review Rules

Before planning or dispatching authorized work:

1. Confirm required values and paths are explicitly approved in active-project files; presence in BPC, Microsoft Learn, reference D365, samples, workbooks, exports, or previous outputs is not approval.
2. Map only approved capabilities to the verified BPC hierarchy. Do not infer scope from taxonomy, process sequence, a scenario, or this skill.
3. Validate legal entity, organizational context, environment access mode, product/version applicability, ownership, prerequisites, and cross-E2E handoffs from approved project evidence.
4. Verify source-use permissions, mappings, transformations, sequencing, reconciliation, and traceability only when approved data-provisioning applies.
5. Route missing profiles/values, conflicting evidence, ambiguous BPC or cross-E2E mappings, unresolved dependencies, application ownership, and functional/security decisions to manual review.

Do not silently substitute defaults or promote a technical recommendation into an approved project decision.

## Technical References and Their Authority

- **Microsoft BPC:** October 2026 process taxonomy and mapping evidence only; never project-scope authority.
- **Microsoft Learn:** product/version-specific technical guidance only; it does not approve scope, rental policy, or project values.
- **Reference D365:** configuration evidence only, governed by active-project access mode; never scope authority. Never modify an environment marked `read_only`.
- **Local files, samples, prior outputs, workbooks, exports, and migration artifacts:** evidence only where project policy permits; they cannot establish scope or fill missing approved project values.

Verify the approved product/application path for each capability. Do not treat any single Dynamics 365 application as owner of the whole E2E or use a technical reference to decide customer, rental, asset, service, inventory, supplier, or financial policy.

## Non-Negotiable Execution Gates

Before any write, import, agreement or reservation action, fulfillment, inventory movement, service work, billing, charge/deposit, posting, transaction, or UAT activity, confirm all of the following:

- The exact activity is sufficiently resolved and explicitly `IN_SCOPE` in the active project's approved scope.
- The relevant child capability and build phase are enabled, and the execution mode permits the exact action.
- Required project values, source permissions, legal entity/organizational context, and prerequisites are resolved.
- The target environment is authorized for the action; never modify a `read_only` environment.
- Dependencies and cross-E2E ownership are resolved and authorized separately where required.
- Data-provisioning and validation policies permit the action and specify controls/evidence.
- Required approvals, least-privilege access, idempotency, readback, and reconciliation are satisfied.

A successful tool call alone is not verification. Never execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Disabled or intentionally excluded activities are skipped by design, not treated as failures, blockers, or missing implementation.

### Actions never implied by Rent-to-Return membership

Membership in this E2E does **not** automatically require or authorize rental agreements; reservations; deposits; rental pricing; recurring billing; extensions; exchanges; substitutions; delivery or pickup; warehouse execution; inspections; damage or late charges; maintenance or service; invoicing; asset accounting or depreciation; procurement; imports; transaction testing; or UAT. Each child capability and each operational action requires its own approved scope and applicable policy permission.

Agreement creation/modification, reservation, fulfillment, physical issue/return, extensions, substitutions, service transactions, billing/invoicing, charges, deposits, postings, imports, and UAT require explicit authorization from approved scope and, where applicable, the active project's `validation_policy`. Artifacts, exports, workbooks, readiness evidence, or a plan do not authorize imports or rental execution.

## Dependency-Aware Implementation Sequence

This is a conditional order for planning selected work, not an instruction to execute it. Preserve prerequisites for approved capabilities; do not require every area or child capability.

1. **Active-project and scope readiness:** resolve project identity, approved scope, individually included capabilities, enabled phases, environment/access mode, validation/data policies, legal entity, profiles, and manifest-defined paths.
2. **Shared prerequisites:** identify approved organization/security, customer, financial, product/item, inventory, asset, service, and supplier decisions from their owning E2Es. Do not configure another process's prerequisites implicitly.
3. **Rental strategy and policies:** consider approved nodes under Define rental strategy and policies. Keep policies, periods, risks, contracts, and pricing unresolved until explicitly decided.
4. **Rental item and service master-data readiness:** consume approved item/product, ownership, asset, condition, and service references; Design-to-Retire, Acquire-to-Dispose, and Service-to-Deliver retain their ownership.
5. **Customer and commercial dependencies:** resolve customer terms and any approved rental quotation/pricing interface with Order-to-Cash. Do not infer customer terms or billing rules.
6. **Agreement initiation:** consider only individually approved demand, quotation, availability, reservation, or agreement capabilities. Reservation execution and agreement creation require explicit authorization.
7. **Availability and reservation dependencies:** resolve the rental availability/allocation decision and Inventory-to-Deliver boundary before any reservation or physical allocation action.
8. **Fulfillment coordination:** prepare approved handoff requirements before any delivery, pickup, item preparation, custody transfer, or warehouse execution. Physical work belongs to its authorized owner.
9. **Active-rental management:** address only approved monitoring, agreement changes, customer support, protection, or incidents after required agreements/dependencies exist.
10. **Service/maintenance dependencies:** route approved inspections, repairs, maintenance, and readiness work to Service-to-Deliver; do not create or execute service transactions implicitly.
11. **Billing and accounting integration:** resolve approved billable-data handoffs with Order-to-Cash and accounting/posting/reporting dependencies with Record-to-Report. Neither billing nor posting is implied.
12. **Return planning and physical-return handoff:** plan only approved return capabilities and coordinate physical collection, receipt, and movement with Inventory-to-Deliver.
13. **Return inspection, charges, and disposition:** inspection/service work, damage or late charges, deposits, agreement closure, and asset disposition require separate decisions and authorized owners; none is a default step.
14. **Rental performance analysis:** use only approved data, measures, access, and reconciliations; financial reporting authority remains with Record-to-Report.
15. **Data/migration readiness:** only for approved data scope, establish source ownership/permission, mapping, transformations, sequence, and reconciliation before any import consideration.
16. **Configuration readback and reconciliation:** perform the configuration/master-data/integration readback required by the active project's validation policy; do not equate tool success with validation.
17. **Optional transaction validation:** perform only when approved scope and validation policy explicitly permit the exact transaction actions.
18. **UAT:** perform only when approved scope and validation policy explicitly permit UAT and its required human ownership/sign-off.

## Company-Specific Configuration and Data Use

Obtain company-specific values only from approved active-project inputs and profiles. Apply them only in an authorized target, after verifying the required legal entity and organizational context. Record source, approval status, target context, and evidence through manifest-resolved project paths. Read current state before creating or changing records; use idempotent operations and readback where applicable. Do not copy values from a reference environment or file into the target unless active-project policy and approved scope explicitly permit that source and mapping.

Never introduce customer-, project-, environment-, company-, sample-, or legal-entity-specific values into this reusable skill.

## Data and Migration Readiness

Separate readiness assessment from import authorization. For individually approved data work, identify only relevant data domains, which may include rental item/product references, customer references, agreement data, pricing references, locations, availability, asset references, service/maintenance references, open agreements, and billing/accounting references. Confirm source ownership and permission; approved mappings and transformations; dependency/load sequence; duplicate and existing-record treatment; traceability; and reconciliation/readiness evidence.

A file, package, export, workbook, readiness checklist, or successful validation of source data does not authorize import. Imports or migrations require explicit approved scope, active-project data/source policies, an authorized target and execution mode, approved mappings/profile, and permitted validation. Never infer data values or execute imports by default.

## Security and Controls

Treat the following as candidate design/control requirements, applying only those required by approved scope and project policy:

- Least-privilege roles for rental policy/design, agreement administration, availability coordination, fulfillment coordination, active-rental support, returns, and analysis; confirm actual duties from approved architecture.
- Segregation between policy/price approval, agreement changes, reservation/fulfillment requests, physical custody and movement, service/inspection decisions, charges/billing, posting, and reconciliation where applicable.
- Approval and audit trail for agreement changes, customer/commercial terms, exceptions, protection, incident response, return disposition, and financial handoffs as explicitly designed.
- Controlled access to customer, asset, location, service, and financial data; respect privacy, data minimization, and authorized environment roles.
- Independent readback/reconciliation and exception escalation according to validation policy.

Do not invent roles, approval thresholds, approval workflows, security assignments, or SoD rules. Route unresolved security and control decisions to manual review. No access change or privileged action is authorized by this skill alone.

## Standard Validation Model

Keep these evidence categories distinct. Mark a category not applicable only when the active project supports that conclusion:

1. **Configuration readback:** saved configuration values, legal-entity/organizational ownership, current state, and reconciliation against approved inputs.
2. **Rental/master-data validation:** approved rental/product/customer/asset references, mappings, counts, ownership, source traceability, and completeness, if relevant and authorized.
3. **Integration validation:** permitted interface/handoff checks, ownership, data mapping, and reconciliation across the approved E2Es.
4. **Rental availability/planning validation:** approved availability, planning, or reservation readiness checks as permitted; do not create a reservation or execute inventory action unless explicitly authorized.
5. **Transaction validation:** operational agreement, reservation, fulfillment, issue/return, service, billing, charge, deposit, or posting transactions only with explicit approved scope and validation-policy permission.
6. **UAT:** stakeholder acceptance scenarios and sign-off only with explicit approved scope and validation-policy permission.

A successful tool call alone is not verification. Perform readback and reconciliation wherever required by `validation_policy`. Keep unresolved differences unresolved; route them to manual review rather than marking them validated or complete.

## Stop Conditions

Stop the affected work and route it to manual review when:

- Active project identity, approved scope, capability/phase enablement, or a required policy/profile is missing or inconsistent.
- A required value, legal entity, organizational context, target role/access mode, prerequisite, source permission, or dependency is unresolved.
- The target is unauthorized or marked `read_only`, or the requested action violates scope, build-phase, data, or validation policy.
- Ownership between Rent-to-Return and another E2E is ambiguous, conflicting, or would duplicate another process's responsibility.
- Product/version or application ownership is unverified, or requested catalog nodes cannot be matched to the verified hierarchy.
- A mapping, source transformation, security decision, rental policy, or other functional choice would have to be guessed.
- Required evidence/readback cannot be produced at manifest-authorized paths.

Stop only the affected work unless its unresolved dependency blocks other work. Do not turn a manual-review condition into a guessed default or execution attempt.

## Skipped-by-Design Behavior

Represent `OUT_OF_SCOPE`, `FUTURE`, and disabled capabilities/phases as skipped by design, not as failures, blockers, or missing implementation. Do not execute them. `UNKNOWN`, missing scope, unresolved mappings/values, and conflicting evidence remain unresolved and route to manual review; do not mislabel them as skipped or failed. Record status only at paths authorized by active-project manifest and policy.

## Project-Relative Outputs and Deliverables

Resolve every path from the active project's manifest and policies; do not hardcode a workspace-root output directory or fallback. Use only manifest-authorized paths for:

- Implementation logs and build-state updates.
- Configuration readback, rental/master-data readiness, integration, and reconciliation evidence.
- Exceptions and manual-review records.
- Readiness summaries and reports.

If a required path is missing or unauthorized, do not create a substitute deliverable; route the missing path to manual review. This skill itself is reusable knowledge, not a project output or scope input.

## Manual-Review Triggers

Route to manual review and retain the unresolved state for missing required values/profiles/paths; mismatched project identity; missing or ambiguous scope; conflicting evidence; ambiguous catalog mappings; unclear E2E ownership; unresolved legal-entity, environment, source, or dependency questions; unverified application/product assignment; policy decisions about pricing, rental periods, customer terms, deposits, billing, returns, damage/late fees, availability, inventory, assets, depreciation, accounts, posting, tax, or service; security/approval decisions; and validation/access conflicts.

Manual review is not an execution failure. Continue unrelated work only when its approved scope and dependencies are independently resolved.
