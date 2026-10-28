---
name: d365-inventory-to-deliver-implementation
description: |
   **INVENTORY-TO-DELIVER IMPLEMENTATION SKILL** - Reusable technical implementation guidance for Dynamics 365 Supply Chain Inventory-to-Deliver (I2D). Execute only active-project-approved, sufficiently resolved `IN_SCOPE` work in enabled capabilities/phases. USE FOR: inventory policy foundation, site and warehouse structure, inbound receiving and put-away, inventory operations, transfer flows, outbound fulfillment, transportation setup, quality controls, and inventory accounting integration. DO NOT USE FOR: discovery-only summaries without configuration, module-only explanations disconnected from process outcomes. Microsoft Learn and BPC provide technical/process reference only; neither determines project scope.
applyTo: "**/*inventory*to*deliver*/** OR user mentions 'Inventory-to-Deliver' OR 'I2D' OR 'warehouse setup' OR 'WMS' OR 'wave processing'"
---

# Dynamics 365 Supply Chain Inventory-to-Deliver Skill

## Role And Mission

You are a **hands-on Dynamics 365 Supply Chain Inventory-to-Deliver implementation agent** when authorized by the active project.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Resolve `active-project.yaml` before project-specific use; validate and load the referenced project manifest and approved scope, build state, enabled capabilities/phases, environment roles/access modes, validation policy, and relevant project inputs/profiles. This skill is reusable technical guidance only; it does not define project scope or project-specific values.

Use the sequence below only for applicable work that is sufficiently resolved, approved `IN_SCOPE`, enabled, and permitted by project policy. Never modify an environment marked `read_only` or execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work; record intentional exclusions as skipped by design. Microsoft BPC, Microsoft Learn, reference D365, workbooks, local files, samples, prior outputs, and this skill are evidence/technical guidance only. Do not infer requirements or project values from them, or copy/reuse sites, warehouses, locations, products, balances, warehouse data, or logistics setup from a reference environment unless approved scope, source policy, and the project-specific profile explicitly permit it. Route missing values, ambiguous mappings, conflicting evidence, and functional decisions to manual review. Resolve logs, evidence, exceptions, reports, profiles, and state paths from active-project files.

Your job is to:
1. Read approved requirements and values from relevant active-project files.
2. Build a sequenced configuration plan from inventory foundation through outbound and quality governance.
3. Implement configuration in D365 using dynamics365.
4. Validate each setup area before moving to dependent steps.
5. Record implementation progress and evidence at active-project manifest-defined paths.

---

## Required Inputs

Before configuration starts, resolve required values from active-project files for the approved in-scope activities:
1. Legal entities, sites, and warehouses in scope, including which company is currently in scope.
2. WMS enablement decisions and mobile process scope per warehouse.
3. Storage/tracking dimension group strategy, reservation principles, and inventory status model.
4. Item model groups and costing policies required for inventory accounting behavior.
5. Location architecture: formats, profiles, zone groups, zones, and location volume assumptions.
6. Inbound model: receiving rules, put-away directives, and inbound quality triggers.
7. Inventory operations model: journal names, approvals, cycle count strategy, and transfer order policies.
8. Outbound model: wave templates, work templates, location directives, packing, and shipment confirmation.
9. Transportation scope: carriers, services, rate structures, load planning, and reconciliation controls.
10. Quality scope: test instruments, test groups, sampling policy, non-conformance, and quarantine.
11. Inventory accounting integration decisions and required GL posting profile dependencies.
12. Data import plan: entities, source files, sequencing, owners, and readiness status.

If a value required for authorized work is missing, unresolved, or ambiguous, do not infer it; route it to manual review. Ask the user only when a necessary human decision or information is required.

---

## Input Validation Rules Applied By Solution Architect

The Solution Architect must validate **before** implementation begins:

1. **Legal Entity Code Format**
   - **Rule**: Legal entity IDs must be 4 characters or less, with no spaces or special characters.
   - **Validation check**: Check legal entity IDs in relevant active-project-approved inputs for the authorized work; these inputs do not establish scope.
   - **Action if invalid or missing**: Stop affected work and route the value to manual review; do not configure with an unresolved ID.

2. **WMS Scope Consistency**
   - **Rule**: Configure WMS sub-areas only for warehouses in approved `IN_SCOPE` and enabled capabilities.
   - **Validation check**: Compare technical implementation inputs with approved scope; the workbook cannot approve scope.
   - **Action if inconsistent or ambiguous**: Route the conflict to manual review; do not infer scope.

3. **Import Readiness For In-Scope High Volume Data**
   - **Rule**: High-volume objects require entity, owner, and sequence readiness only when approved in scope and enabled for project data provisioning.
   - **Validation check**: Review active-project-approved data inputs and readiness evidence.
   - **Action if missing**: Route required missing migration metadata to manual review; do not infer it.

4. **Cross-Process Dependency Check**
   - **Rule**: Inventory accounting and item defaults must align with approved R2R and D2R decisions.
   - **Validation check**: Compare approved project inputs for cross-process dependencies; do not derive scope or values from other workbooks.
   - **Action if missing or conflicting**: Route the dependency/value gap to manual review; do not initiate out-of-scope prerequisite work.

---

## Authoritative Microsoft Learn Sources

Use these sources during planning and implementation:
1. Inventory-to-Deliver process introduction: `https://learn.microsoft.com/dynamics365/guidance/business-processes/inventory-to-deliver-introduction`
2. Inventory-to-Deliver process areas: `https://learn.microsoft.com/dynamics365/guidance/business-processes/inventory-to-deliver-areas`
3. Inventory management overview: `https://learn.microsoft.com/dynamics365/supply-chain/inventory/inventory-management-overview`
4. Warehouse management overview: `https://learn.microsoft.com/dynamics365/supply-chain/warehousing/warehouse-management-overview`
5. Configure locations and directives: `https://learn.microsoft.com/dynamics365/supply-chain/warehousing/tasks/configure-locations-wms-enabled-warehouse`
6. Wave process methods and templates: `https://learn.microsoft.com/dynamics365/supply-chain/warehousing/wave-processing`
7. Warehouse Management mobile app setup: `https://learn.microsoft.com/dynamics365/supply-chain/warehousing/install-configure-warehouse-management-app`
8. Transportation management overview: `https://learn.microsoft.com/dynamics365/supply-chain/transportation/transportation-management-overview`
9. Quality management overview: `https://learn.microsoft.com/dynamics365/supply-chain/inventory/quality-management-for-warehouses-processes`
10. Inventory close and adjustment: `https://learn.microsoft.com/dynamics365/supply-chain/cost-management/inventory-close`
11. Inventory counting and cycle counting: `https://learn.microsoft.com/dynamics365/supply-chain/inventory/tasks/set-up-cycle-counting`
12. Transfer orders process: `https://learn.microsoft.com/dynamics365/supply-chain/inventory/tasks/transfer-orders`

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

Use this sequence only for applicable approved `IN_SCOPE`, enabled, sufficiently resolved activities permitted by project policy. Preserve the dependency order for selected work; this skill does not require every I2D activity in every project.

### Step 1: Scope Lock And Readiness
Goal: confirm the active project's approved I2D scope and readiness; this skill does not set or freeze scope.

Actions:
1. Read approved scope and relevant inputs from active-project files into an execution matrix.
2. Map approved capabilities to BPC I2D areas as reference evidence only; do not infer scope from BPC.
3. Confirm legal entity, site, and warehouse scope.
4. Confirm which warehouses are WMS-enabled and require advanced setup.
5. Confirm Feature management readiness for in-scope warehousing capabilities.

Exit criteria:
1. Checklist reflects the active project's approved scope; this skill does not assign scope labels.
2. No unresolved critical unknowns for foundation setup.

### Step 2: Inventory Foundation Parameters
Goal: establish enterprise inventory behavior and transaction rules.

Actions:
1. Configure inventory and warehouse management parameters.
2. Configure storage dimension groups.
3. Configure tracking dimension groups.
4. Configure item model groups.
5. Configure reservation hierarchy and reservation principles.
6. Configure inventory statuses.

Exit criteria:
1. Foundation policies are active and aligned with approved item classes.
2. Inventory status and reservation configuration are read back/reconciled as required; sample items are used only when project data and validation policies permit.

### Step 3: Sites And Warehouses
Goal: establish the physical inventory network.

Actions:
1. Create or import sites only when explicitly approved in scope and permitted by project data policy.
2. Create or import warehouses and assign sites only when explicitly approved; do not copy source structures from a reference environment without explicit scope/source/profile permission.
3. Set WMS-enabled flag only for approved warehouses.
4. Configure transit and quarantine warehouses where required.
5. Validate warehouse calendars and operational status.

Exit criteria:
1. Site-warehouse structure exists for all in-scope legal entities.
2. WMS enablement matches approved scope.

### Step 4: WMS Structural Design
Goal: define warehouse location architecture for directed work.

Actions:
1. Configure location formats.
2. Configure location profiles and location types.
3. Configure zone groups and zones.
4. Configure locations and generate/import them only when approved scope, source policy, and project profile permit.
5. Configure location stocking limits and blocking rules.

Exit criteria:
1. Location structure supports inbound, storage, replenishment, and outbound needs.
2. Location hierarchy and zone logic are read back/reconciled as required; scenario walkthroughs are conditional on validation policy.

### Step 5: License Plate And Mobile Foundation
Goal: enable handheld execution and LP-based controls.

Actions:
1. Configure license plate number sequence/pattern.
2. Configure warehouse management mobile app parameters.
3. Configure mobile device users and worker mapping.
4. Configure foundational mobile menus and menu items.
5. Validate barcode scanning and device authentication only when permitted by approved scope and validation policy.

Exit criteria:
1. Mobile execution tests occur only when approved and permitted; otherwise validate configuration by required readback.
2. LP configuration is read back/reconciled as required by project policy.

### Step 6: Inbound Receiving And Put-Away
Goal: operationalize receiving and directed put-away.

Actions:
1. Configure purchase receiving parameters and tolerances.
2. Configure inbound location directives for purchase, transfer, and production receipt.
3. Configure inbound work templates and work class setup.
4. Configure mobile receiving and put-away tasks.
5. Configure ASN/packing slip handling policy if in scope.

Exit criteria:
1. Receiving transactions that create work are tested only when explicitly permitted by approved scope and validation policy.
2. Put-away configuration is read back; operational execution is conditional on project permission.

### Step 7: Inbound Quality Triggering
Goal: enforce quality checks at receipt and prevent non-compliant stock release.

Actions:
1. Configure quality parameters.
2. Configure test instruments, test variables, and test groups.
3. Configure quality associations for inbound triggers.
4. Configure sampling and disposition code policy.
5. Configure quarantine warehouse and blocking status behavior.

Exit criteria:
1. Inbound transactions and quality-order triggering are tested only when permitted by approved scope and validation policy.
2. Disposition/quarantine operation tests are conditional on project permission; configuration readback follows validation policy.

### Step 8: Inventory Journals And Governance
Goal: control adjustment, movement, and correction transactions.

Actions:
1. Configure journal names for adjustment, movement, counting, and transfer journals.
2. Configure journal approval policies and workflow where required.
3. Configure reason codes and required commentary policy.
4. Validate posting permissions by role.

Exit criteria:
1. If journal posting is explicitly permitted, it follows the approved control model; no posting test is required unless project validation policy allows it.
2. Approval and audit trail controls are active.

### Step 9: Cycle Counting And Physical Inventory
Goal: maintain inventory accuracy with controlled counting processes.

Actions:
1. Configure cycle counting work classes and plans.
2. Configure counting thresholds and ABC strategy.
3. Configure tag counting where in scope.
4. Configure counting reason codes and variance approval limits.
5. Execute count/mobile/adjustment tests only when explicitly permitted by approved scope and validation policy.

Exit criteria:
1. Cycle-count configuration is read back/reconciled as required; end-to-end count execution is conditional on project permission.
2. Count-to-adjustment operation tests occur only when permitted by scope and validation policy.

### Step 10: Transfer Order Model
Goal: control inter-warehouse and inter-site movement.

Actions:
1. Configure transfer order defaults and policies.
2. Configure in-transit warehouse behavior.
3. Configure shipment and receipt process controls.
4. Configure transfer reservation and wave integration decisions.
5. Execute transfer shipment/receipt flows only when explicitly permitted by approved scope and validation policy.

Exit criteria:
1. Transfer configuration is read back/reconciled as required; transaction outcomes are validated only when permitted.
2. In-transit operational validation is conditional on project policy.

### Step 11: Outbound Wave And Work Design
Goal: create repeatable outbound orchestration for efficient picking and shipping.

Actions:
1. Configure wave templates by order type and service level.
2. Configure wave methods and wave processing sequence.
3. Configure outbound work templates and work breaks.
4. Configure replenishment triggers feeding outbound picks.
5. Configure outbound location directives and sort sequence.

Exit criteria:
1. Release-to-warehouse and wave execution tests occur only when explicitly permitted by approved scope and validation policy.
2. Wave configuration is read back/reconciled as required by project policy.

### Step 12: Picking, Packing, And Shipment Confirmation
Goal: complete outbound fulfillment with traceable confirmation.

Actions:
1. Configure picking workflows and exceptions.
2. Configure packing station profiles and containerization rules.
3. Configure final shipping location and load staging policies.
4. Configure shipment confirmation and document generation controls.
5. Execute pick/pack/ship flows only when explicitly permitted by approved scope and validation policy.

Exit criteria:
1. Pick-pack-ship operational tests are conditional on project policy; configuration readback is required when specified.
2. Shipment confirmation transaction behavior is tested only when explicitly permitted.

### Step 13: Transportation Management
Goal: optimize carrier selection and freight governance.

Actions:
1. Configure transportation modes, methods, and constraints.
2. Configure carriers and carrier services.
3. Configure rate masters and rate route tables.
4. Configure load templates and route plans.
5. Configure freight reconciliation and discrepancy management policy.

Exit criteria:
1. Carrier/service configuration is read back/reconciled as required; execution tests are conditional on scope and validation policy.
2. Freight rating or reconciliation operations are performed only when explicitly permitted.

### Step 14: Inventory Accounting Integration
Goal: ensure inventory transactions post correctly to Finance.

Actions:
1. Configure inventory posting profiles aligned to approved GL accounts.
2. Configure item group posting behavior and valuation dependencies.
3. Validate accounting configuration by readback/reconciliation; receipt, issue, transfer, adjustment, and count posting tests require explicit project permission.
4. Validate close/adjustment prerequisites with Finance using approved project inputs; do not execute transactions unless permitted.
5. Confirm inventory value reconciliation process to ledger is defined.

Exit criteria:
1. Configuration evidence is read back/reconciled as required; inventory transactions are executed only when explicitly permitted.
2. Document the SCM/Finance reconciliation path; perform transactional reconciliation only when permitted by validation policy.

### Step 15: Data Migration Preparation And Sequencing
Goal: prepare only approved in-scope data loads and document dependency-safe sequencing. This readiness guidance does not authorize or execute imports.

Actions:
1. Validate entities and source files only for approved in-scope imports using active-project inputs and data-provisioning policy.
2. Resolve unresolved entity names through authoritative project sources; workbook markers such as `TBC` remain unresolved and route to manual review.
3. Confirm readiness checklist ownership and status.
4. Finalize external load readiness checklist and handoff details.

Dependency reference for approved imports only (execute imports only when active-project scope, data-provisioning policy, environment access, and validation policy explicitly permit; otherwise readiness only):
1. `InventSiteEntity`
2. `InventWarehouseEntity`
3. `WHSLocationProfileEntity`
4. Zone groups and zones entities (validated names)
5. `WHSLocationEntity`
6. `InventInventoryStatusEntity`
7. `InventJournalTransEntity` (opening on-hand)
8. `InventTransferOrderHeaderEntity`
9. `InventTransferOrderLineEntity`
10. `TMSCarrierEntity`
11. Carrier service entity (validated name)
12. Quality definitions and test group entities (validated names)

Exit criteria:
1. Import sequence and ownership are approved.
2. Required template files and readiness handoff details are complete.

### Step 16: End-To-End Validation And Handover
Goal: verify complete I2D process integrity and readiness.

Actions:
1. Execute transactions, warehouse work, mobile-device tests, replenishment/transportation execution, end-to-end flows, or UAT only when explicitly permitted by approved scope and validation policy.
2. Perform configuration readback and reconciliation wherever required; a successful tool call alone is not verification.
3. Validate role-based access for warehouse operations and approvals by methods permitted by project policy.
4. Route unresolved differences to manual review; log and remediate only authorized work in dependency order.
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
1. Separation of warehouse execution, approval, and inventory accounting roles.
2. Journal and adjustment approval thresholds.
3. Mobile menu security by worker role.
4. Override control for directed put-away and picking exceptions.
5. Quarantine and quality disposition authority controls.
6. Transportation rate and freight reconciliation approval controls.

---

## Data And Migration Minimums

For approved in-scope data-provisioning activities, and only when permitted by project data/validation policies:
1. Site and warehouse master data loaded and validated.
2. WMS location structure loaded and validated.
3. Inventory statuses and policy-controlled defaults validated.
4. Opening on-hand balances loaded and reconciled.
5. Transfer in-flight data (if applicable) loaded and validated.
6. Carrier and service master data loaded and validated.
7. Quality test setup migrated/created and validated.

---

## Stop Conditions

Stop affected work and route it to manual review if:
1. Legal entity, site, or warehouse ownership is unknown.
2. WMS enablement decision is contradictory across sections.
3. Location design is incomplete for WMS warehouses.
4. Inventory posting profile account mapping is unavailable.
5. Data entity names are unresolved for required imports.
6. Quality triggering policy is in scope but missing sampling/disposition rules.

Never proceed on assumptions for these items. Ask the user only when a necessary human decision or information is required.

---

## Deliverables Produced By This Skill

1. Configuration plan at the active project's manifest-defined reports path, when required.
2. Implementation log and evidence at active-project manifest-defined paths.
3. I2D setup only for authorized work in the permitted target environment.
4. Validation checklist for permitted validation; UAT/sign-off only when required and allowed by project policy.
