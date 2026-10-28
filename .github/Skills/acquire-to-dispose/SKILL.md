---
name: acquire-to-dispose
description: "Reusable Dynamics 365 Finance and Supply Chain guidance for the governed lifecycle of capital assets and asset leases—from strategy and acquisition through in-service management, maintenance, disposition, and analysis. Use only under active-project authority, approved scope, enabled capabilities, and project policies; BPC and Microsoft Learn provide taxonomy or technical guidance, never scope authority."
applyTo: "**/*acquire*to*dispose*/** OR user mentions 'Acquire-to-Dispose' OR 'Acquire to dispose' OR 'A2D' OR 'fixed asset lifecycle' OR 'asset maintenance' OR 'asset disposal'"
---

# Dynamics 365 Finance and Supply Chain Acquire-to-Dispose Skill

## BPC E2E Identity

- **E2E process:** Acquire to dispose
- **Microsoft ID:** `d6689987c110v0`
- **Process sequence ID:** `10.00.000.000`
- **Catalog context:** October 2026 Microsoft Business Process Catalog
- **Source used for identity and hierarchy:** the October 2026 Microsoft Business Process Catalog workbook, with the Acquire-to-Dispose sequence branch inspected for this design.

**BPC defines process taxonomy and mapping evidence; it does not define project scope.** If the identifier, hierarchy, or process mapping is absent, ambiguous, or conflicting, route it to manual review rather than guessing.

## Role And Mission

This skill is reusable technical implementation guidance for the governed lifecycle of capital assets and asset leases represented by the verified BPC hierarchy. It is not project-scope authority and does not approve, infer, or supply project-specific values.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Use this sequence only for sufficiently resolved, approved `IN_SCOPE` work in enabled capabilities/build phases, where active-project policy and environment access authorize the requested activity. Inclusion in this skill or in BPC does not make an activity mandatory.

## Canonical Policy And Active-Project Startup Gate

Before project-specific analysis, planning, or execution:

1. Resolve `active-project.yaml`, load its referenced project manifest and approved scope, and verify that the active project ID matches the manifest's project ID. A mismatch stops project work and routes it to manual review.
2. Load relevant approved inputs and profiles, build state, enabled capabilities and phases, execution modes, environment roles/access modes, validation policy, data-provisioning policy, and project-defined input/output paths.
3. Apply the canonical precedence policy in `.github/copilot-instructions.md`. Do not use this skill, BPC, Microsoft Learn, reference environments, samples, workbooks, or prior outputs to determine scope or fill missing approved values.
4. Identify only the A2D capabilities explicitly approved and ready for the current phase. Keep other children unresolved or skipped according to the policy below.

## Process Boundary

### Acquire-to-Dispose owns

A2D covers the capital-asset and asset-lease outcomes represented by its six verified BPC process areas: define asset strategy; acquire assets; manage active assets; perform asset maintenance; dispose of assets; and analyze assets. Each child process remains individually scope-gated.

### Acquire-to-Dispose does not own

A2D does not take over enterprise accounting foundations, product engineering/lifecycle, supplier procurement/AP, warehouse execution, or customer-facing sales and receivables. A handoff does not authorize work in another E2E.

### Upstream dependencies and downstream handoffs

| Related process | Boundary, dependency, or handoff |
|---|---|
| **Design-to-Retire (D2R)** | D2R owns product definition, engineering, product lifecycle, and product retirement. A2D owns the capital-asset and asset-lease lifecycle in this hierarchy. Product retirement is not asset disposal. Resolve product-versus-asset classification explicitly when ambiguous. |
| **Record-to-Report (R2R)** | R2R owns the enterprise ledger, accounting foundation, financial dimensions, broader cash/bank governance, period close, consolidation, and enterprise financial reporting. A2D consumes approved accounting decisions and provides asset/lease subledger outcomes and reconciliation inputs. Resolve the specific boundary for books, depreciation/lease accounting postings, subledger reconciliation, and close. |
| **Source-to-Pay (S2P)** | S2P owns supplier sourcing, purchasing, supplier contracts, operational AP, and supplier-payment processes. A2D may define the asset acquisition outcome and consume those processes; it does not duplicate supplier, purchase-order, invoice, or payment ownership. |
| **Inventory-to-Deliver (I2D)** | I2D owns warehouse/inventory execution and physical logistics where applicable. A2D owns the governed asset lifecycle; resolve whether receipt, storage, spare parts, physical transfer, or other logistics are handled by I2D for the approved design. |
| **Order-to-Cash (O2C)** | O2C owns customer-facing sales, invoicing, and receivable activity where an asset-sale disposal requires such a handoff. A2D retains the asset-disposal decision and asset accounting outcome; it does not silently take over customer order or receivables processing. |

Dependencies and handoffs are not authorization to configure or execute another E2E. If an owning process is not separately approved, enabled, resolved, and dispatched, route the dependency to the owner or manual review.

## Verified BPC Hierarchy

The October 2026 Acquire-to-Dispose branch contains six process areas and 43 process nodes. Its lower-level catalog also contains 207 scenarios, 230 system processes, and 545 test cases; these are technical/product paths, not mandatory skill steps. Do not turn them into universal requirements or infer product/version applicability from their presence.

### 1. Define asset strategy — `10.05.000.000` (`d6689987c111v0`)

- Classify assets — `10.05.010.000` (`d6689987c113v0`)
- Define leasing policies — `10.05.030.000` (`d6689987c144v0`)
- Define asset accounting books — `10.05.060.000` (`d6689987c165v0`)
- Define depreciation and amortization policies — `10.05.080.000` (`d6689987c185v0`)
- Develop maintenance strategy — `10.05.100.000` (`d6689987c214v0`)

### 2. Acquire assets — `10.20.000.000` (`d6689987c230v0`)

- Plan fixed assets — `10.20.100.000` (`d6689987c232v0`)
- Plan asset leases — `10.20.150.000` (`d6689987c248v0`)
- Budget fixed assets — `10.20.200.000` (`d6689987c264v0`)
- Budget asset leases — `10.20.250.000` (`d6689987c286v0`)
- Reallocate asset budgets — `10.20.275.000` (`d6689987c305v0`)
- Source assets — `10.20.300.000` (`d6689987c321v0`)
- Purchase assets — `10.20.400.000` (`d6689987c350v0`)
- Produce assets — `10.20.500.000` (`d6689987c370v0`)
- Lease assets — `10.20.600.000` (`d6689987c387v0`)
- Install and commission assets — `10.20.700.000` (`d6689987c406v0`)
- Record fixed asset acquisitions — `10.20.800.000` (`d6689987c425v0`)
- Record asset lease right-of-use — `10.20.900.000` (`d6689987c448v0`)

### 3. Manage active assets — `10.40.000.000` (`d6689987c460v0`)

- Maintain fixed assets — `10.40.025.000` (`d6689987c462v0`)
- Maintain asset leases — `10.40.035.000` (`d6689987c479v0`)
- Make payments on asset leases — `10.40.060.000` (`d6689987c494v0`)
- Revalue and adjust assets — `10.40.090.000` (`d6689987c513v0`)
- Depreciate assets — `10.40.100.000` (`d6689987c532v0`)
- Insure assets — `10.40.200.000` (`d6689987c553v0`)
- Transfer assets — `10.40.300.000` (`d6689987c570v0`)
- Improve assets — `10.40.400.000` (`d6689987c592v0`)

### 4. Perform asset maintenance — `10.50.000.000` (`d6689987c598v0`)

- Budget asset maintenance — `10.50.010.000` (`d6689987c600v0`)
- Forecast maintenance — `10.50.020.000` (`d6689987c619v0`)
- Schedule maintenance jobs — `10.50.030.000` (`d6689987c637v0`)
- Perform preventative maintenance — `10.50.040.000` (`d6689987c654v0`)
- Perform corrective maintenance — `10.50.042.000` (`d6689987c675v0`)
- Perform predictive maintenance — `10.50.044.000` (`d6689987c696v0`)

### 5. Dispose of assets — `10.60.000.000` (`d6689987c716v0`)

- Scrap an asset — `10.60.020.000` (`d6689987c718v0`)
- Sell an asset — `10.60.030.000` (`d6689987c732v0`)
- Replace an asset — `10.60.040.000` (`d6689987c753v0`)
- Retire assets — `10.60.050.000` (`d6689987c766v0`)
- Decommission assets — `10.60.060.000` (`d6689987c782v0`)

### 6. Analyze assets — `10.70.000.000` (`d6689987c796v0`)

- Monitor asset inventory — `10.70.010.000` (`d6689987c798v0`)
- Analyze asset leases — `10.70.020.000` (`d6689987c815v0`)
- Analyze fixed assets — `10.70.025.000` (`d6689987c830v0`)
- Monitor asset performance — `10.70.030.000` (`d6689987c846v0`)
- Analyze maintenance costs — `10.70.040.000` (`d6689987c863v0`)
- Analyze asset utilization — `10.70.050.000` (`d6689987c877v0`)
- Reconcile asset subledger — `10.70.060.000` (`d6689987c888v0`)

The listed hierarchy establishes taxonomy only. It does not imply that all areas, child processes, products, or lower-level catalog paths apply to a project.

## Required Active-Project Inputs And Profiles

Resolve values and source paths from active-project files and profiles. Require an input only when needed by an individually approved capability. Depending on scope, relevant decisions may include:

1. Approved legal entities, target environment/access mode, asset owner, and asset/lease organizational ownership.
2. Asset classes/groups and classification criteria.
3. Books/value models, accounting treatment, posting accounts/profiles, and approved financial dimensions.
4. Depreciation/amortization methods, conventions, useful lives, residual values, calendars, and effective dates.
5. Lease accounting policies, lease books, recognition and payment responsibilities, and applicable accounting decisions.
6. Acquisition planning, budget, capitalization, sourcing, purchasing, production, commissioning, and recognition responsibilities.
7. Asset status, location, custody, transfer, improvement, revaluation, insurance, and record-retention policies, only where relevant.
8. Maintenance strategy, work-management model, maintenance planning, service sourcing, parts, and safety/control requirements, only where relevant.
9. Sale, scrap, replacement, retirement, and decommissioning methods and their accounting, physical, and customer-facing handoffs.
10. Approved analysis, reconciliation, reporting, security, and validation requirements.
11. Data profile and approved source artifacts, owners, mappings, transformations, sequence, and traceability requirements if data work is in scope.

This list identifies possible input domains, not default requirements. Never infer asset classes/groups, books/value models, depreciation profiles, useful lives, conventions, accounts/posting profiles, lease or maintenance policies, acquisition/disposal methods, suppliers, tax, dimensions, locations, or opening balances. A blank, missing, `UNKNOWN`, or conflicting required value is unresolved—not permission to use a default.

## Input Validation And Manual-Review Rules

Before dispatching authorized work:

1. Confirm required values and paths come from active-project-approved inputs; presence in BPC, Microsoft Learn, reference D365, an export, workbook, sample, or prior output is not approval.
2. Check that the selected asset, lease, maintenance, accounting, product/version, legal-entity, and cross-E2E mappings are explicit and consistent.
3. Check required dependencies and permissions without expanding scope to another process.
4. Validate data readiness only when approved data provisioning applies; readiness does not authorize import.
5. Route missing required values, ambiguous asset/product or subledger/ledger boundaries, conflicting evidence, unresolved prerequisites, and functional or security decisions to manual review.

Research may inform a candidate recommendation only. Clearly label it as unapproved; do not convert it into a project decision.

## Technical References And Their Authority

- **Microsoft BPC:** October 2026 taxonomy and process-mapping evidence only; never project-scope authority.
- **Microsoft Learn:** technical guidance for the approved product and capability only; it does not approve project policy or values. Verify applicable product/version documentation during authorized planning.
- **Reference D365:** configuration evidence only, governed by active-project access mode; never scope authority or a source for copying asset data. Never modify a `read_only` environment.
- **Local files, profiles, workbooks, exports, samples, and prior outputs:** evidence only where active-project policy permits. They cannot establish scope or fill missing approved values.

Record the applicable source and context for mappings. Conflicting or ambiguous references require manual review.

## Non-Negotiable Execution Gates

Before any write, import, or operational action, confirm all of the following:

- The activity is sufficiently resolved and explicitly `IN_SCOPE` in the active project's approved scope.
- Its capability and build phase are enabled, and the execution mode allows the requested action.
- Required project values, target legal entity, and dependencies are resolved.
- Environment role/access mode permits the action; never modify an environment marked `read_only`.
- Project data-provisioning and validation policies permit the action and its evidence path is available.
- Required approvals, segregation-of-duties controls, and readback/reconciliation prerequisites are satisfied.

A successful tool call alone is not verification. Do not silently configure a prerequisite owned by another E2E. Never execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work.

### Operational action restrictions

Acquisition transactions, depreciation, lease payments, value adjustments, transfers, maintenance transactions, disposals, postings, imports, and UAT may be performed only when the activity is approved in scope and the active project's `validation_policy` and other applicable policies explicitly permit that exact action. A plan, migration-readiness artifact, test case, or configuration does not authorize execution.

## Dependency-Aware Implementation Sequence

This sequence preserves a useful dependency order for selected work. Every listed process is individually scope-gated. Omission, exclusion, or a skipped branch does not block unrelated authorized work unless it is a true approved prerequisite.

### Step 1: Project scope and readiness

Resolve the active project, approved A2D scope, target access, legal entity, enabled phase, required profiles, product/version path, dependencies, validation policy, and manifest-defined paths. Do not derive scope from BPC. Route missing or conflicting prerequisites to manual review.

### Step 2: Define asset strategy — conditional

For approved children only, resolve asset classification (`10.05.010.000`), leasing policies (`10.05.030.000`), asset accounting books (`10.05.060.000`), depreciation and amortization policies (`10.05.080.000`), and maintenance strategy (`10.05.100.000`). These policy decisions must be supplied or approved by the project; the skill must not choose them.

### Step 3: Plan and acquire assets — conditional branches

For approved capabilities only, sequence fixed-asset and lease planning (`10.20.100.000`, `10.20.150.000`) and any approved budgeting/reallocation (`10.20.200.000`, `10.20.250.000`, `10.20.275.000`) before the relevant acquisition path. Coordinate asset sourcing and purchasing (`10.20.300.000`, `10.20.400.000`) with S2P; produce assets (`10.20.500.000`) only if approved; lease assets (`10.20.600.000`) only if approved. Resolve installation/commissioning (`10.20.700.000`) and fixed-asset or lease right-of-use recognition (`10.20.800.000`, `10.20.900.000`) with the approved R2R and operational handoffs.

No budget, source, purchase, production, lease, or acquisition branch is mandatory merely because it appears in the hierarchy.

### Step 4: Manage active assets — conditional

For approved children, address fixed-asset/lease maintenance (`10.40.025.000`, `10.40.035.000`), lease payments (`10.40.060.000`), revaluation/adjustments (`10.40.090.000`), depreciation (`10.40.100.000`), insurance (`10.40.200.000`), transfers (`10.40.300.000`), or improvements (`10.40.400.000`) only when individually approved. Coordinate accounting and payment handoffs with R2R/S2P, and physical movement with I2D where applicable.

### Step 5: Perform asset maintenance — conditional

For approved work only, order maintenance budget and forecasting (`10.50.010.000`, `10.50.020.000`) before any applicable scheduling (`10.50.030.000`) and preventative, corrective, or predictive maintenance (`10.50.040.000`, `10.50.042.000`, `10.50.044.000`). Resolve external service procurement and parts/logistics with S2P/I2D. No maintenance execution is implied.

### Step 6: Dispose of assets — conditional

For approved work only, resolve the asset-disposal decision and its accounting, physical, data-retention, and customer-facing consequences before any scrap, sale, replacement, retirement, or decommissioning path (`10.60.020.000` through `10.60.060.000`). Coordinate the asset-sale handoff with O2C if applicable, accounting with R2R, and physical logistics with I2D. No disposal action is implied.

### Step 7: Analyze assets — conditional

For approved capabilities, determine requirements for asset inventory, lease, fixed-asset, performance, maintenance-cost, utilization, and subledger analysis (`10.70.010.000`, `10.70.020.000`, `10.70.025.000`, `10.70.030.000`, `10.70.040.000`, `10.70.050.000`, `10.70.060.000`). Keep enterprise reporting and close with R2R; define asset-subledger reconciliation ownership and evidence explicitly.

### Step 8: Data readiness and permitted validation

Prepare only approved data work under the active project's data policy. Perform only validation permitted by approved scope and `validation_policy`. Readiness is not import authorization; validation planning is not transaction authorization.

## Company-Specific Configuration And Data Use

For authorized work:

1. Read approved company-specific values and their source/approval status from active-project inputs and profiles.
2. Create an execution matrix only for in-scope capabilities, recording approved value, target, dependency, status, and evidence reference.
3. Apply approved values only in the authorized target and correct legal-entity context. Verify the context before entity-specific writes where permitted.
4. Read back current configuration before creating or changing records. Do not duplicate existing approved setup; route mismatches for review unless an approved change decision exists.
5. Never supply sample assets or infer defaults. Missing values remain unresolved.

## Data And Migration Readiness

Separate planning/readiness from import authorization. For approved, relevant data work, assess source ownership and permitted reuse, target entity, asset/lease record completeness, books and balances, accumulated depreciation where applicable, location/maintenance relationships, mappings, transformations, dependency sequence, traceability, reconciliation, and project-approved evidence.

An export, workbook, package, data file, or readiness result does not authorize import or operational execution. Imports require explicit approved scope, enabled phase, project data/source policy, authorized target, resolved profile, and permitted validation. Do not create or copy sample/reference asset data.

## Security And Controls

Treat these as candidate design concerns, not universal configurations; implement only where approved scope and project policy require them:

- Segregate asset policy/master-data maintenance, acquisition approval, accounting/book control, lease administration/payment, maintenance planning/execution, and asset disposal/approval.
- Define approval, audit trail, exception handling, and access for asset changes, adjustments, transfers, improvements, and disposal.
- Coordinate supplier, purchase, AP, and supplier-payment duties with S2P; ledger, posting, cash/bank, and close duties with R2R; warehouse execution with I2D; and customer invoicing with O2C where relevant.
- Resolve security-role and segregation-of-duties decisions using approved identity/security policy. Route unresolved functional or security decisions to manual review.

## Standard Validation Model

Keep these categories separate. Apply only those relevant to approved work and permitted by active-project policy; do not mark a category not applicable without project-supported grounds.

1. **Configuration readback:** saved asset, book, lease, depreciation, maintenance, approval, and reporting configuration as applicable.
2. **Asset/master-data validation:** required asset/lease records, classifications, ownership, mappings, counts, source traceability, and balances where approved.
3. **Integration validation:** permitted handoff and reconciliation checks with S2P, R2R, I2D, O2C, or D2R as applicable.
4. **Transaction validation:** acquisition transactions, depreciation, lease payments, value adjustments, transfers, maintenance transactions, disposals, postings, and related operational tests only when approved scope and `validation_policy` explicitly permit each action.
5. **UAT:** stakeholder acceptance scenarios and sign-off only when required and explicitly permitted.

A successful tool call alone is not verification. Perform required readback and reconciliation; route unresolved differences to manual review. Do not mark unresolved work validated or complete.

## Stop Conditions

Stop the affected work and route it to manual review if:

1. Active project identity, approved scope, enabled phase, legal entity, environment access, or output path is missing or conflicting.
2. A required asset, lease, accounting, maintenance, acquisition, disposal, security, or validation value is missing or ambiguous.
3. Product-versus-asset, asset-subledger-versus-ledger, procurement, warehouse, customer-sale, or other cross-E2E ownership is unresolved.
4. A prerequisite would require unauthorized work in another process or conflicts with approved scope.
5. Existing setup conflicts with approved project values and no approved change decision authorizes correction.
6. A proposed write, import, transaction, posting, test, or UAT violates environment, data, execution, or validation policy.

Stop only the affected dependent work unless the unresolved item blocks the dependency chain. Manual review is not an execution failure; preserve the unresolved state until an authorized resolution is recorded.

## Skipped-By-Design Behavior

- `OUT_OF_SCOPE`, `FUTURE`, and disabled capabilities/phases are skipped by design, not reported as failures, blockers, or missing implementation.
- `UNKNOWN`, missing scope, unresolved values, ambiguous mappings, and conflicting evidence remain unresolved and route to manual review; do not label them skipped or assume them in scope.
- Do not require leases, maintenance, fixed-asset budgeting, sourcing/purchasing, production of assets, a particular depreciation/amortization method, multiple books, insurance, transfers, improvements, revaluations, sales, scrapping, replacement, disposal, migration, transaction testing, UAT, or any other optional branch unless separately approved and enabled.

## Project-Relative Logs, Evidence, Exceptions, Reports, And State

Resolve each applicable destination from the active project's manifest and policies:

- **Logs and build state:** use only the manifest-defined logs/state paths and permitted update policy.
- **Evidence and reconciliation:** use the manifest-defined evidence paths and record readback/reconciliation results required by validation policy.
- **Exceptions and manual review:** use the manifest-defined exceptions path; preserve unresolved status and decision provenance.
- **Readiness summaries and reports:** use the manifest-defined reports path when authorized.

Do not hardcode a workspace-root output path or fallback. If the manifest does not authorize a required path, do not create the deliverable; route the missing path to manual review.

## Manual-Review Triggers

Route to manual review when required values or profiles are missing; project evidence conflicts; BPC or product/version mapping is ambiguous; asset/product or cross-E2E ownership is unclear; required accounting, lease, depreciation, maintenance, acquisition, disposal, security, migration, or validation decisions are unresolved; environment access or validation permissions conflict; or a required output path is absent. Research recommendations remain unapproved until resolved by an authorized project decision.
