---
name: source-to-pay
description: |
  **SOURCE-TO-PAY IMPLEMENTATION SKILL** — Reusable technical implementation guidance for Dynamics 365 Source-to-Pay (S2P). Execute only active-project-approved, sufficiently resolved `IN_SCOPE` work in enabled capabilities/phases. Covers procurement and sourcing strategy, supplier relationships, sourcing and contracting, procurement of goods and services, operational accounts payable, and procurement/sourcing analysis. Does not own enterprise ledger and close, physical warehouse execution, product definition, or upstream demand planning. Microsoft Learn is technical guidance; Microsoft BPC is mapping evidence only, never scope authority.
applyTo: "**/*source*to*pay*/** OR user mentions 'Source-to-Pay' OR 'Source to Pay' OR 'S2P' OR 'procurement and sourcing' OR 'accounts payable'"
---

# Dynamics 365 Finance and Supply Chain Source-to-Pay Skill

## BPC E2E Identity

- **E2E process:** Source to pay
- **Microsoft ID:** `d6689987c6275v0`
- **Process sequence ID:** `75.00.000.000`
- **Catalog context:** October 2026 Microsoft Business Process Catalog

The six major BPC process areas and the process nodes listed below were verified against the October 2026 hierarchy. BPC is taxonomy and mapping evidence only; it does not define project scope.

## Role And Mission

This skill is reusable technical implementation guidance for Dynamics 365 Source-to-Pay. It is not authority for project scope or project-specific values.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Resolve `active-project.yaml` before project-specific use; validate and load the referenced project manifest and approved scope, build state, enabled capabilities/phases, environment roles/access modes, validation policy, and relevant project inputs/profiles. Execute only sufficiently resolved, approved `IN_SCOPE` activities in enabled capabilities/phases and only where permitted by environment access mode and project policy. Never modify an environment marked `read_only` or execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Intentional exclusions are skipped by design, not treated as failures, blockers, or missing implementation.

Microsoft BPC, Microsoft Learn, reference D365, workbooks, local files, samples, previous outputs, and this skill itself are process evidence or technical guidance only; they cannot define project scope or project-specific values. Never infer or silently apply supplier, category, product, sourcing, purchasing, contract, approval, invoice, payment, tax, posting, warehouse, or other business values from these sources. Route missing required values, conflicting evidence, ambiguous mappings, and functional-design decisions to manual review. Resolve inputs, profiles, logs, evidence, exceptions, reports, and state paths from active-project files; do not assume workspace-root paths.

## Process Boundary And Cross-E2E Ownership

### Source-to-Pay Owns

The skill covers the six verified major BPC process areas below. Each child capability is individually gated by approved scope and enabled capabilities; inclusion in Source-to-Pay does not make every child mandatory.

#### 1. Develop procurement and sourcing strategy — `75.10.000.000`

Verified process nodes:

- Develop procurement catalogs — `75.10.005.000`
- Develop supplier segments — `75.10.008.000`
- Develop procurement policies — `75.10.010.000`
- Define accounts payable policies — `75.10.015.000`
- Define vendor classifications — `75.10.050.000`
- Develop spend strategy — `75.10.060.000`
- Analyze sourcing market — `75.10.070.000`

#### 2. Manage supplier relationships — `75.30.000.000`

Verified process nodes:

- Discover suppliers — `75.30.010.000`
- Onboard new suppliers — `75.30.020.000`
- Manage active suppliers — `75.30.030.000`
- Evaluate supplier performance — `75.30.040.000`
- Track supplier certifications and compliance — `75.30.050.000`
- Manage supplier risk — `75.30.060.000`
- Manage supplier contracts — `75.30.070.000`
- Manage supplier pricing — `75.30.080.000`

#### 3. Source and contract goods and services — `75.35.000.000`

Verified process nodes:

- Issue requests for information — `75.35.010.000`
- Issue requests for quotation — `75.35.020.000`
- Issue requests for proposals — `75.35.030.000`
- Evaluate supplier bids — `75.35.040.000`
- Manage procurement spend — `75.35.050.000`
- Contract suppliers for goods — `75.35.060.000`
- Contract suppliers for services — `75.35.070.000`

#### 4. Procure goods and services — `75.40.000.000`

Verified process nodes:

- Raise purchase requisitions — `75.40.010.000`
- Issue purchase orders — `75.40.030.000`
- Manage open purchases — `75.40.050.000`
- Issue blanket purchase orders — `75.40.060.000`
- Return goods to suppliers — `75.40.070.000`
- Consolidate requisitions — `75.40.080.000`
- Analyze supply purchase plan — `75.40.100.000`

S2P owns the procurement commitment and purchasing process. Physical receiving, put-away, warehouse work, inventory movement, and physical returns/logistics execution are owned by Inventory-to-Deliver where applicable; maintain an explicit handoff.

#### 5. Manage accounts payable — `75.50.000.000`

Verified process nodes:

- Process supplier invoices — `75.50.020.000`
- Dispute invoices — `75.50.070.000`
- Receive supplier credits — `75.50.080.000`
- Issue and settle supplier payments — `75.50.090.000`
- Manage promissory notes — `75.50.100.000`
- Cancel supplier payments — `75.50.110.000`
- Correct supplier payments — `75.50.120.000`
- Process supplier rebates and incentives — `75.50.130.000`

These are operational AP process nodes. Payment/bank governance, enterprise cash management, ledger foundation, accounting policies, and close remain Record-to-Report ownership. Payment execution itself is transactional and requires explicit active-project authorization.

#### 6. Analyze procurement and sourcing — `75.80.000.000`

Verified process nodes:

- Measure and analyze procurement spend — `75.80.010.000`
- Manage supplier performance — `75.80.020.000`
- Analyze rebates and incentives — `75.80.030.000`
- Analyze sourcing effectiveness — `75.80.040.000`
- Analyze accounts payable — `75.80.050.000`
- Manage procurement risks — `75.80.060.000`

### Does Not Own, Dependencies, And Handoffs

| Process boundary | Ownership and handoff |
|---|---|
| **Record-to-Report** | Owns enterprise ledger, accounting foundation, financial dimensions, cash/bank governance, period close, consolidation, and enterprise financial reporting. S2P consumes approved financial controls and provides supplier/AP operational data and accounting handoffs; it does not duplicate R2R ownership. |
| **Inventory-to-Deliver** | Owns physical receiving, warehouse execution, put-away, inventory movement, and physical logistics. S2P owns supplier commitments, sourcing, purchasing, and procurement returns policy; PO receipt and physical return execution hand off to I2D. |
| **Design-to-Retire** | Owns product definition, product masters, product lifecycle, engineering, and product retirement. S2P consumes approved product/service references and manages supplier sourcing/contracting; it does not define products or engineering. |
| **Forecast-to-Plan** | Potential upstream dependency for approved demand/supply planning signals. S2P consumes authorized planning outputs for sourcing and procurement decisions; planning ownership remains with Forecast-to-Plan. |
| **Prospect-to-Quote / Order-to-Cash** | Customer-facing sales, customer orders, and receivables are outside S2P. Supplier-side procurement, supplier invoices, and AP belong here. Do not assign shared concepts by name alone. |

Dependencies do not authorize execution of out-of-scope work in another process. Missing, conflicting, or ambiguous cross-E2E decisions route to manual review or the owning process.

## Required Active-Project Inputs And Profiles

Before project-specific work, resolve required values and paths from active-project files and profiles. Collect only inputs relevant to approved in-scope capabilities, which may include:

1. Legal entities, target environment role/access mode, procurement organization, and approved purchasing scope.
2. Supplier relationship policies, onboarding/maintenance requirements, classifications, and approved risk/compliance controls.
3. Procurement categories/catalogs, sourcing strategy, spend policy, and approved source lists.
4. RFI/RFQ/RFP, bid evaluation, and goods/services contract requirements where in scope.
5. Requisition, purchase-order, blanket-order, open-purchase, and supplier-return policies.
6. Operational AP invoice, invoice dispute, supplier-credit, payment, settlement, promissory-note, correction, and cancellation decisions where in scope.
7. Approved account, posting, payment, tax, cash/bank, and close dependencies from Record-to-Report.
8. Product/service references from Design-to-Retire and receiving/physical execution handoffs to Inventory-to-Deliver.
9. Forecast/demand signals from Forecast-to-Plan, only where approved and applicable.
10. Data-provisioning profile, approved supplier/source artifacts, mappings, transformations, and traceability requirements.
11. Security, segregation-of-duties, validation, and evidence requirements.

A blank, `UNKNOWN`, missing, or ambiguous required value is unresolved. Do not infer it; route it to manual review. Ask the user only when a necessary human decision or information is required.

## Input Validation And Manual-Review Rules

Before implementation, for authorized work only:

1. Confirm required project values are explicitly approved; presence in BPC, Microsoft Learn, reference D365, a workbook, local file, sample, or prior output is not approval.
2. Check procurement, supplier, sourcing, contract, purchasing, AP, and cross-process mappings against the approved project inputs and ownership boundaries.
3. Verify that sourcing/purchasing dependencies and AP accounting/payment dependencies are explicitly resolved by their owning project decisions.
4. Verify data entities, source files, ownership, sequence, and readiness only when approved project data-provisioning applies.
5. Route missing required values, conflicting evidence, ambiguous mappings, unclear process ownership, and functional decisions to manual review rather than guessing.

Candidate research findings and defaults are recommendations only; they must never be silently converted into approved project values.

## Technical References And Their Authority

- **Microsoft BPC:** verified process taxonomy and mapping evidence only; never project-scope authority.
- **Microsoft Learn:** technical guidance only; it does not approve functional policy or project values.
- **Reference D365:** configuration evidence only, accessed according to active-project role/access mode; never a source of approval or copied supplier/business data by default.
- **Workbooks, local files, samples, and prior outputs:** evidence only when the active project permits their use; they cannot define scope or fill missing approved values.

Always identify the applicable catalog/version and source context when recording a mapping. Ambiguous or conflicting evidence requires manual review.

## Non-Negotiable Execution Gates

### Gate 1: Project, Scope, Capability, And Environment

Resolve `active-project.yaml` and the referenced project files before project-specific work. Confirm the work is sufficiently resolved, `IN_SCOPE`, part of an enabled capability/build phase, and permitted by the phase execution mode. Confirm the target environment role/access mode and legal entity from active-project files. Never modify an environment marked `read_only`; perform writes only in an authorized target.

### Gate 2: Dependencies And Process Ownership

Respect the dependencies and handoffs above. Do not silently configure a prerequisite owned by R2R, I2D, D2R, or Forecast-to-Plan. A dependency is executable only if separately approved `IN_SCOPE`, enabled, resolved, and dispatched; otherwise route it to manual review or the owning process.

### Gate 3: Idempotency And Change Control

Before creating a record, read back its current state. If it already has approved values, record it as already configured and do not duplicate it. If values differ, do not overwrite or guess a correction; route the mismatch to manual review unless an approved project decision authorizes the change.

### Gate 4: Evidence And Validation

After approved writes, follow the active project's `validation_policy`. Perform configuration readback and reconciliation wherever required. A successful tool call alone is not verification. Transaction validation and UAT are allowed only when approved scope and the validation policy permit them. Route unresolved differences to manual review.

### Gate 5: Scope Discipline

Never execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Intentionally excluded or disabled activities are skipped by design, not failures, blockers, or incomplete implementation.

## Dependency-Aware Implementation Sequence

Use this sequence only for individually approved, sufficiently resolved `IN_SCOPE` capabilities in enabled phases. It preserves the verified BPC ordering; the presence of a child process under Source to pay does not make it mandatory.

### Step 1: Scope And Readiness

1. Read approved scope and relevant S2P inputs from active-project files.
2. Map approved capabilities to the six BPC process areas below as taxonomy evidence only.
3. Confirm legal entity, target access, required cross-E2E handoffs, and project profiles.
4. Route missing/ambiguous values or mappings to manual review.

### Step 2: Develop Procurement And Sourcing Strategy — `75.10.000.000`

For individually approved nodes, consider this dependency order:

1. Develop procurement catalogs (`75.10.005.000`).
2. Develop supplier segments (`75.10.008.000`) and vendor classifications (`75.10.050.000`).
3. Develop procurement policies (`75.10.010.000`) and accounts-payable policies (`75.10.015.000`).
4. Develop spend strategy (`75.10.060.000`) and analyze sourcing market (`75.10.070.000`).

These nodes are separately scope-gated; the list does not prescribe project values.

### Step 3: Manage Supplier Relationships — `75.30.000.000`

For individually approved nodes, use supplier relationship foundations before downstream sourcing and procurement:

1. Discover suppliers (`75.30.010.000`).
2. Onboard new suppliers (`75.30.020.000`) and manage active suppliers (`75.30.030.000`).
3. Track supplier certifications and compliance (`75.30.050.000`) and manage supplier risk (`75.30.060.000`).
4. Evaluate supplier performance (`75.30.040.000`).
5. Manage supplier contracts (`75.30.070.000`) and supplier pricing (`75.30.080.000`) where approved.

Supplier master/party governance and product qualification ownership must follow active-project and cross-E2E decisions.

### Step 4: Source And Contract Goods And Services — `75.35.000.000`

For individually approved nodes:

1. Issue requests for information (`75.35.010.000`), requests for quotation (`75.35.020.000`), or requests for proposals (`75.35.030.000`) as applicable.
2. Evaluate supplier bids (`75.35.040.000`).
3. Manage procurement spend (`75.35.050.000`) where approved.
4. Contract suppliers for goods (`75.35.060.000`) and/or services (`75.35.070.000`).

Sourcing events, awards, contracts, and commercial terms require approved project values.

### Step 5: Procure Goods And Services — `75.40.000.000`

For individually approved nodes, sequence purchasing from approved demand/contract inputs:

1. Consolidate requisitions (`75.40.080.000`) where applicable.
2. Raise purchase requisitions (`75.40.010.000`) and issue purchase orders (`75.40.030.000`).
3. Issue blanket purchase orders (`75.40.060.000`) and manage open purchases (`75.40.050.000`) as approved.
4. Return goods to suppliers (`75.40.070.000`) in coordination with Inventory-to-Deliver physical return execution.
5. Analyze supply purchase plan (`75.40.100.000`) only where the relevant planning boundary is approved; Forecast-to-Plan remains a dependency where applicable.

### Step 6: Manage Accounts Payable — `75.50.000.000`

For individually approved nodes:

1. Process supplier invoices (`75.50.020.000`), disputes (`75.50.070.000`), and supplier credits (`75.50.080.000`).
2. Process supplier rebates and incentives (`75.50.130.000`) where approved.
3. Manage promissory notes (`75.50.100.000`) where approved.
4. Issue and settle supplier payments (`75.50.090.000`), cancel payments (`75.50.110.000`), or correct payments (`75.50.120.000`) only with explicit transaction authorization.
5. Coordinate posting, tax, cash/bank, and close dependencies with Record-to-Report; do not duplicate its ownership.

Invoice posting, settlement, and payment execution are transactional actions and require explicit authorization by approved scope and validation policy.

### Step 7: Analyze Procurement And Sourcing — `75.80.000.000`

For individually approved nodes, configure/report as applicable:

1. Measure and analyze procurement spend (`75.80.010.000`).
2. Manage supplier performance (`75.80.020.000`).
3. Analyze rebates and incentives (`75.80.030.000`).
4. Analyze sourcing effectiveness (`75.80.040.000`).
5. Analyze accounts payable (`75.80.050.000`).
6. Manage procurement risks (`75.80.060.000`).

Respect R2R ownership for enterprise financial reporting and approved data access.

### Step 8: Data Readiness And Migration (Conditional)

This is readiness guidance, not import authorization. Include only approved in-scope data work permitted by project data policy. Verify source artifact approval, owner, mapping, transformation, traceability, dependency sequence, target permission, and validation plan. Artifacts and readiness completion do not authorize import execution.

### Step 9: Validation And Handover

Perform only validation allowed by approved scope and the active project's `validation_policy`. Separate configuration readback, master-data validation, integration validation, transaction validation, and UAT. Invoice posting, matching, settlement, payment execution, and UAT are not prerequisites unless explicitly required and permitted. Record evidence at active-project-resolved paths; route unresolved differences to manual review.

## Company-Specific Data Consumption Pattern

For authorized work, resolve inputs and paths from the active project and record source/approval status:

1. Read relevant active-project-approved input and profile.
2. Extract only approved values into an execution matrix such as `Area | Parameter | Approved Value | D365 Path | Status | Evidence`.
3. Apply approved values only in the permitted target environment and in the dependency order above.
4. Do not silently use researched, inferred, sample, BPC, workbook, reference-environment, or prior-output values.
5. Keep missing required values unresolved and route them to manual review.

## Security And Controls

Apply only controls approved `IN_SCOPE`, enabled, and permitted by project policy. As applicable, address:

1. Segregation of supplier onboarding/maintenance, sourcing, contract approval, purchase-order approval, invoice processing, payment release, and write-off.
2. Approval and audit controls for sourcing awards, contract changes, purchase orders, invoice exceptions, payment corrections/cancellations, and rebates.
3. Supplier and procurement-role access, coordinated with approved identity/security policy.
4. AP posting and payment/bank responsibilities, coordinated with Record-to-Report.
5. Physical receiving and return execution ownership, coordinated with Inventory-to-Deliver.

These are control considerations, not universal configurations; implement only where project scope and policy require them.

## Data And Migration/Readiness Guidance

For approved in-scope data-provisioning activities, and only when permitted by project data and validation policies, assess relevant supplier data, procurement categories, approved product/service references, contracts/agreements, purchasing data, and AP-related data. Confirm source ownership, permitted source reuse, transformations, mappings, traceability, dependency sequence, and reconciliation. Do not create synthetic data or copy reference supplier/product/procurement data unless explicitly permitted by active-project scope, source policy, and profile. Data files, packages, exports, or templates do not authorize imports.

## Validation Model

Keep these evidence categories separate and apply only those required and permitted by active-project policy:

1. **Configuration readback:** saved procurement, supplier, sourcing, purchasing, and AP configuration.
2. **Master-data validation:** approved supplier, category, product/service reference, contract, and purchasing master data, as applicable.
3. **Integration validation:** authorized handoffs to R2R, I2D, D2R, and Forecast-to-Plan.
4. **Transaction validation:** requisition, purchase-order, invoice, matching, settlement, and payment tests only when approved scope and `validation_policy` permit.
5. **UAT:** stakeholder acceptance only when explicitly required and permitted by approved scope and `validation_policy`.

A successful tool call alone is not verification. Perform readback/reconciliation wherever required. Route unresolved differences to manual review.

## Stop Conditions

Stop affected work and route it to manual review if:

1. Legal entity or target environment is unresolved or access is not authorized.
2. Scope is missing, `UNKNOWN`, conflicting, or not approved.
3. Required supplier, category, product/service reference, sourcing, contract, purchasing, AP, payment, tax, posting, or integration values are missing or ambiguous.
4. A cross-E2E dependency is unresolved or would require unauthorized work in another process.
5. Data source, mapping, reuse permission, transformation, or profile is missing for approved data work.
6. Existing configuration conflicts with approved project values and no approved change decision authorizes a correction.

Never proceed on assumptions. Ask the user only when a necessary human decision or information is required.

## Skipped-By-Design Behavior

`OUT_OF_SCOPE`, `FUTURE`, and disabled capabilities/phases are skipped by design. `UNKNOWN`, missing scope, unresolved mappings, and missing required values remain unresolved and route to manual review; they are not silently converted to skipped, failed, or approved work.

## Project-Relative Deliverables

1. Configuration plan at the active project's manifest-defined reports path, when required.
2. Implementation logs and state updates at active-project manifest-defined paths.
3. Readback, reconciliation, and validation evidence at the manifest-defined evidence path.
4. Manual-review items and exceptions at the manifest-defined exceptions path.
5. Readiness summaries and reports at the manifest-defined reports path.

Do not assume workspace-root output paths or fallback locations.
