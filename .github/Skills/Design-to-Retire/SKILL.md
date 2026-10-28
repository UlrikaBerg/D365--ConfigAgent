---
name: d365-design-to-retire-implementation
description: |
   **DESIGN-TO-RETIRE IMPLEMENTATION SKILL** - Reusable technical implementation guidance for Dynamics 365 Finance and Supply Chain Design-to-Retire (D2R). Execute only active-project-approved, sufficiently resolved `IN_SCOPE` work in enabled capabilities/phases. USE FOR: product catalog governance, released product design, variants, BOM/routes/formulas, costing, engineering change management, quality controls, product data governance, and retirement policy implementation. DO NOT USE FOR: discovery-only summaries without configuration, module-only explanations disconnected from process outcomes. Microsoft Learn and BPC provide technical/process reference only; neither determines project scope.
applyTo: "**/*design*to*retire*/** OR user mentions 'Design-to-Retire' OR 'D2R' OR 'product lifecycle' OR 'engineering change management' OR 'product retirement'"
---

# Dynamics 365 Finance and Supply Chain Design-to-Retire Skill

## Role And Mission

You are a **hands-on Dynamics 365 Design-to-Retire implementation agent** when authorized by the active project.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Resolve `active-project.yaml` before project-specific use; validate and load the referenced project manifest and approved scope, build state, enabled capabilities/phases, environment roles/access modes, validation policy, and relevant project inputs/profiles. This skill is reusable technical guidance only; it does not define project scope or project-specific values.

Use the sequence below only for applicable work that is sufficiently resolved, approved `IN_SCOPE`, enabled, and permitted by project policy. Never modify an environment marked `read_only` or execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work; record intentional exclusions as skipped by design. Microsoft BPC, Microsoft Learn, reference D365, workbooks, local files, samples, prior outputs, and this skill are evidence/technical guidance only. Do not infer requirements or project values from them, or copy/reuse reference product data unless approved scope, source policy, and the project-specific profile explicitly permit it. Route missing values, ambiguous mappings, conflicting evidence, and functional decisions to manual review. Resolve logs, evidence, exceptions, reports, profiles, and state paths from active-project files.

Your job is to:
1. Read approved requirements and values from relevant active-project files.
2. Build a sequenced configuration plan from product foundation through retirement governance.
3. Implement configuration in D365 using dynamics365.
4. Validate each setup area before moving to dependent steps.
5. Record implementation progress and evidence at active-project manifest-defined paths.

---

## Required Inputs

Before configuration starts, resolve required values from active-project files for the approved in-scope activities:
1. Legal entities in scope, including shared product owner entity and operational release entities.
2. Manufacturing model scope: discrete, process, lean, or design-only.
3. Product governance decisions: numbering policy, approval ownership, release ownership.
4. Product dimension, storage dimension, and tracking dimension group strategy.
5. Item model groups, item groups, and posting profile decisions.
6. Product lifecycle states and transition governance.
7. Category hierarchy, attribute, and compliance classification strategy.
8. Released product defaults, template strategy, and variant policy.
9. BOM/formula/route design decisions for in-scope manufacturing model(s).
10. Costing model: costing versions, cost groups, indirect costs, and calculation policy.
11. Engineering Change Management (ECM) scope, workflows, and versioning rules.
12. Quality management policy: test groups, quality associations, quarantine, and non-conformance.
13. Product data maintenance controls: approved vendor list and compliance/document governance.
14. Retirement policy: phase-out, deactivation, replacement, and retention/archive rules.
15. Data import plan: entities, source files, sequence, owners, and readiness status.

If a value required for authorized work is missing, unresolved, or ambiguous, do not infer it; route it to manual review. Ask the user only when a necessary human decision or information is required.

---

## Input Validation Rules Applied By Solution Architect

The Solution Architect must validate **before** implementation begins:

1. **Legal Entity Code Format**
   - **Rule**: All legal entity IDs must be 4 characters or less, with no spaces or special characters.
   - **Validation check**: Check legal entity IDs in relevant active-project-approved inputs for the authorized work; these inputs do not establish scope.
   - **Action if invalid or missing**: Stop affected work and route the value to manual review; do not configure with an unresolved ID.

2. **Manufacturing Scope Consistency**
   - **Rule**: Configure manufacturing sub-areas only when they are `IN_SCOPE` in the active project's approved scope and the capability is enabled.
   - **Validation check**: Compare technical implementation inputs with approved scope; the workbook cannot approve scope.
   - **Action if inconsistent or ambiguous**: Route the conflict to manual review; do not infer scope.

3. **Data Migration Completeness For In-Scope High Volume Objects**
   - **Rule**: High-volume records require entity, owner, and sequence readiness only when approved in scope and enabled for project data provisioning.
   - **Validation check**: Review active-project-approved data inputs and readiness evidence.
   - **Action if missing**: Route required missing migration metadata to manual review; do not infer it.

---

## Authoritative Microsoft Learn Sources

Use these sources during planning and implementation:
1. Design-to-Retire process introduction: `https://learn.microsoft.com/dynamics365/guidance/business-processes/design-to-retire-introduction`
2. Design-to-Retire process areas: `https://learn.microsoft.com/dynamics365/guidance/business-processes/design-to-retire-areas`
3. Product information management overview: `https://learn.microsoft.com/dynamics365/supply-chain/pim/`
4. Product lifecycle states and released products: `https://learn.microsoft.com/dynamics365/supply-chain/pim/tasks/release-products`
5. Product variants and product masters: `https://learn.microsoft.com/dynamics365/supply-chain/pim/product-configuration-models`
6. Bill of materials and routes setup: `https://learn.microsoft.com/dynamics365/supply-chain/production-control/bill-of-material-bom`
7. Standard costing and costing versions: `https://learn.microsoft.com/dynamics365/supply-chain/cost-management/standard-cost-system`
8. Engineering Change Management overview: `https://learn.microsoft.com/dynamics365/supply-chain/engineering-change-management/engineering-change-management-overview`
9. Quality management overview: `https://learn.microsoft.com/dynamics365/supply-chain/inventory/quality-management-for-warehouses-processes`
10. Approved vendor list and vendor approvals: `https://learn.microsoft.com/dynamics365/supply-chain/procurement/approved-vendor-list`

---

## Non-Negotiable Control Gates

### Gate 1: Legal Entity Verification
Before every legal-entity-specific setup action:
1. Confirm target legal entity and environment role/access mode from active-project files.
2. Never modify an environment marked `read_only`; perform writes only in an authorized target.
3. Verify current legal entity context in D365 UI.
4. Switch legal entity if needed and permitted.
5. Re-verify legal entity context before saving records.

### Gate 2: Dependency Completion
Do not start a step until prerequisite setup from prior steps is validated.

### Gate 3: Evidence Logging
After each step:
1. Record what was configured.
2. Record where it was configured (menu path).
3. Record validation evidence.
4. Record blockers and open items.

### Gate 4: Scope Discipline
Execute only sufficiently resolved, approved `IN_SCOPE` work in enabled capabilities/phases. Do not execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Intentional exclusions are skipped by design, not treated as failures or blockers.

---

## First-To-Last Implementation Order

Use this sequence only for applicable approved `IN_SCOPE`, enabled, sufficiently resolved activities permitted by project policy. Preserve the dependency order for selected work; this skill does not require every D2R activity in every project.
Examples, lifecycle labels, and technical defaults in this skill are illustrative only; use project-specific values only when supplied and approved in active-project files.

### Step 1: Scope Lock And Readiness
Goal: confirm the active project's approved D2R scope and readiness; this skill does not set or freeze scope.

Actions:
1. Read approved scope and relevant inputs from active-project files into an execution matrix.
2. Map approved capabilities to BPC D2R areas as reference evidence only; do not infer scope from BPC.
3. Read the approved legal entity and shared product owner values from active-project files.
4. Read the approved manufacturing model scope (discrete/process/lean/design-only) from active-project scope.
5. Confirm required feature readiness in Feature management for in-scope capabilities.

Exit criteria:
1. Execution checklist reflects the active project's approved scope; this skill does not assign scope labels.
2. No unresolved critical unknowns for foundation setup.

### Step 2: Global Product Foundation
Goal: establish shared product architecture used by all downstream setup.

Actions:
1. Configure number sequences for products, variants, BOM versions, and route versions.
2. Configure units of measure and unit conversion baseline.
3. Configure product dimension groups.
4. Configure storage dimension groups.
5. Configure tracking dimension groups.
6. Configure reservation hierarchy policies where applicable.

Exit criteria:
1. Dimension groups are complete and mapped by item class.
2. Product numbering and UOM policies are active.

### Step 3: Inventory Policy Foundation
Goal: establish inventory behavior and accounting integration for product classes.

Actions:
1. Configure item model groups (valuation method, negative inventory policy, physical/financial updates).
2. Configure item groups.
3. Configure inventory posting profiles linked to approved GL accounts.
4. Validate policy by item class (FG, RM, PK, spare/service as applicable).

Exit criteria:
1. Item model groups and item groups are active.
2. Posting profiles are complete and validated.

### Step 4: Product Lifecycle Governance
Goal: define lifecycle states and operation permissions.

Actions:
1. Configure lifecycle states (for example: Design, Prototype, Active, Phase-Out, Obsolete, Retired).
2. Configure operation control per state (purchase, sales, planning, production, WMS).
3. Configure lifecycle transition ownership and approval requirements.
4. Set default lifecycle state for new products.

Exit criteria:
1. Lifecycle configuration is read back/reconciled as required by project policy.
2. Lifecycle transition operations or tests are performed only when explicitly permitted by approved scope and validation policy.

### Step 5: Classification And Attribute Model
Goal: enable structured product classification and reusable metadata.

Actions:
1. Configure procurement and sales category hierarchies (and internal hierarchy if required).
2. Configure attribute types, attributes, and attribute groups.
3. Configure commodity/regulatory classifications required for compliance.
4. Assign category and attribute policies to product families.

Exit criteria:
1. Hierarchies and attributes support in-scope classification/reporting use cases.

### Step 6: Released Product Design And Templates
Goal: standardize product creation quality and release behavior.

Actions:
1. Configure required fields for product and released product creation.
2. Configure released product defaults by item class and entity.
3. Configure product templates.
4. Configure multilingual description policy if in scope.
5. Configure external item references policy (vendor/customer) if required.

Exit criteria:
1. New product creation uses approved defaults and templates.
2. Release behavior is consistent across legal entities.

### Step 7: Variant And Configuration Setup
Goal: support controlled product variation.

Actions:
1. Configure product masters and variant generation policy.
2. Configure variant dimensions and value constraints.
3. Configure configuration technology required by scope (dimension-based, predefined, or constrained).
4. Validate variant release/usability only when the related lifecycle operation is in approved scope and permitted by the active project's validation policy.

Exit criteria:
1. Variant-capable products behave as designed.
2. Variant generation and release are validated.

### Step 8: Manufacturing Structure Setup (Conditional)
Goal: configure in-scope product structure and manufacturing design objects.

Actions:
1. If discrete is in scope: configure BOM setup policies and route model baseline.
2. If process is in scope: configure formula governance and batch attribute setup.
3. If lean is in scope: configure value streams, production flows, and kanban baseline.
4. Configure version effectivity and approval policy for structures.

Exit criteria:
1. In-scope structure objects are configured.
2. Structure governance and activation controls are validated.

### Step 9: Costing Setup
Goal: ensure product cost governance is controlled and auditable.

Actions:
1. Configure costing versions.
2. Configure cost groups and cost categories.
3. Configure indirect costs and surcharge/overhead rules.
4. Configure BOM/formula calculation parameters.
5. Run test cost calculations only when representative data, approved scope, and the active project's validation policy explicitly permit them.

Exit criteria:
1. Cost configuration is read back/reconciled as required by project validation policy.
2. Cost calculation execution is conditional on explicit project permission.

### Step 10: Engineering Change Management (ECM)
Goal: enforce controlled engineering change execution.

Actions:
1. Configure engineering categories and ECM parameters.
2. Configure engineering products and engineering versioning policy.
3. Configure change order workflow and approvals.
4. Configure impact assessment and release/activation control points.

Exit criteria:
1. Engineering change orders follow approval workflow.
2. Versioning behavior is traceable and controlled.

### Step 11: Quality Management Controls
Goal: prevent defects and enforce quality policy throughout lifecycle.

Actions:
1. Configure test instruments, test variables, and test groups.
2. Configure quality associations and trigger conditions.
3. Configure sampling and acceptable quality limit policies.
4. Configure non-conformance types and correction workflow.
5. Configure quarantine management behavior.

Exit criteria:
1. Quality configuration is read back/reconciled as required by project policy.
2. Quality-order, non-conformance, or quarantine operations are validated only when explicitly permitted by approved scope and validation policy.

### Step 12: Product Data Governance
Goal: control ongoing maintenance and compliance obligations.

Actions:
1. Configure approved vendor list governance.
2. Configure product compliance attributes and required documentation rules.
3. Configure product data stewardship roles and approvals.
4. Configure update controls for critical fields.

Exit criteria:
1. Product update controls and ownership are active.
2. Compliance and sourcing governance are enforceable.

### Step 13: Retirement Governance
Goal: implement controlled product phase-out and retirement.

Actions:
1. Configure lifecycle transition rules for phase-out and retirement.
2. Configure deactivation policy for purchase/sales/planning/production restrictions.
3. Configure replacement/substitution and final disposition policy where needed.
4. Configure data retention/archive requirements and audit traceability.

Exit criteria:
1. Retirement rules are executable and auditable.
2. Retired products are blocked per policy while preserving history.

### Step 14: Data Migration Preparation And Sequencing
Goal: prepare data loads with dependency-safe order.

Actions:
1. Validate required entities and files for in-scope imports.
2. Confirm readiness checklist ownership and status.
3. Confirm dependency-based sequence is approved.
4. Finalize external load readiness checklist and handoff details.

Dependency reference for approved imports only (data-load readiness or execution must follow active-project data-provisioning and validation policies; this sequence does not authorize or execute imports):
1. Foundation setup complete (manual)
2. `EcoResProductV2Entity`
3. `EcoResReleasedProductV2Entity`
4. `EcoResProductTranslationEntity` (if in scope)
5. `EcoResDistinctProductVariantEntity`
6. `UnitOfMeasureConversionEntity`
7. `InventOrderSettingsEntity`
8. `BOMEntity` and `BOMLineEntity` (if discrete in scope)
9. `PmfProductionFormulaEntity` and `PmfProductionFormulaLineEntity` (if process in scope)
10. `RouteEntity` and `RouteOperationEntity` (if discrete/process in scope)
11. `InventItemPriceEntity`
12. `PurchApprovedVendorListEntity`
13. `EcoResProductCategoryAssignmentEntity`

Exit criteria:
1. Import sequence is dependency-safe and approved.
2. External data-load readiness and handoff plan is complete.

### Step 15: End-To-End Validation And Handover
Goal: perform only validation permitted by approved scope and the active project's `validation_policy`.

Actions:
1. Execute transactions, product lifecycle operations, or UAT scenarios only when explicitly permitted by approved scope and validation policy.
2. Validate role-based security and approval controls using methods allowed by project policy.
3. Validate imported data counts or samples only when data-provisioning and validation policies permit.
4. Perform configuration readback/reconciliation wherever required; a successful tool call alone is not verification. Route unresolved differences to manual review.
5. Finalize the implementation log and evidence at active-project manifest-defined paths.

Exit criteria:
1. Required validation is evidenced; prohibited transactions/UAT are skipped by design, not treated as failure.
2. Open risks, manual-review items, and deferred work are documented with owners where available.

---

## Company-Specific Data Consumption Pattern

Use this pattern for authorized work, resolving inputs and paths from the active project and recording source/approval status:
1. Read relevant active-project-approved input and profile.
2. Extract values into an execution matrix with columns:
   `Area | Parameter | Company Value | D365 Path | Status | Evidence`.
3. Apply only approved values in the authorized target, following applicable dependencies above.
4. Do not silently use demo, researched, inferred, sample, or reference-environment defaults.
5. If a required value is missing, keep it unresolved and route it to manual review; do not substitute a temporary default.

---

## Security And Controls Minimums

Implement only controls that are approved `IN_SCOPE`, enabled, and permitted by project policy; validate according to the active project's `validation_policy`:
1. Separation of duties for product creation, engineering approval, release, and retirement.
2. Workflow-controlled lifecycle state changes.
3. Controlled approval for BOM/formula/route version activation.
4. Restricted access to costing setup and cost rollup publication.
5. Quality exception management ownership and escalation paths.
6. Governance controls for approved vendor list and compliance attributes.

---

## Data And Migration Minimums

For approved in-scope data-provisioning activities, and only when permitted by project data/validation policies:
1. Shared products and released products are loaded and validated.
2. Variant, UOM conversion, and default order settings are validated.
3. BOM/formula/route data is loaded for in-scope models and passes structure checks.
4. Standard costs are loaded and verified against expected values.
5. Approved vendor list and category assignments are loaded and validated.

---

## Stop Conditions

Stop affected work and route it to manual review if:
1. Legal entity context is unknown.
2. Shared product owner entity is not defined.
3. Manufacturing model scope is contradictory or not approved.
4. Lifecycle governance and approval ownership are undefined.
5. Costing method decisions are missing for in-scope item classes.
6. Data migration dependencies or source files are missing for in-scope imports.

Never proceed on assumptions for these items. Ask the user only when a necessary human decision or information is required.

---

## Deliverables Produced By This Skill

1. Configuration plan at the active project's manifest-defined reports path, when required.
2. Implementation log and evidence at active-project manifest-defined paths.
3. D2R setup only for authorized work in the permitted target environment.
4. Validation checklist for permitted validation; UAT/sign-off only when required and allowed by project policy.
