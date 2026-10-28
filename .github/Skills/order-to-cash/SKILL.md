---
name: order-to-cash
description: |
  **ORDER-TO-CASH IMPLEMENTATION SKILL** — Reusable technical implementation guidance for Dynamics 365 Order-to-Cash (O2C). Execute only active-project-approved, sufficiently resolved `IN_SCOPE` work in enabled capabilities/phases. Covers sales policies and orders, operational accounts receivable, customer billing and payments, credit and collections, and sales-performance analysis. Does not own Prospect-to-Quote, product definition/lifecycle, physical inventory and warehouse execution, or enterprise ledger and close. Microsoft Learn is technical guidance; Microsoft BPC is process-mapping evidence only, never scope authority.
applyTo: "**/*order*to*cash*/** OR user mentions 'Order-to-Cash' OR 'O2C' OR 'sales orders' OR 'accounts receivable' OR 'credit and collections'"
---

# Dynamics 365 Finance Order-to-Cash Skill

## Role And Mission

This is reusable Dynamics 365 Order-to-Cash technical implementation guidance, not authority for project scope or project-specific values.

Follow `.github/copilot-instructions.md` as the canonical authority and precedence policy. Resolve `active-project.yaml` before project-specific use; validate and load the referenced project manifest and approved scope, build state, enabled capabilities/phases, environment roles/access modes, validation policy, and relevant project inputs/profiles. Execute only sufficiently resolved, approved `IN_SCOPE` activities in enabled capabilities/phases and only where permitted by environment access mode and project policy. Never modify an environment marked `read_only` or execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Intentional exclusions are skipped by design, not treated as failures or missing implementation.

Microsoft BPC, Microsoft Learn, reference D365, workbooks, local files, samples, previous outputs, and this skill itself are process evidence or technical guidance only; they cannot define project scope or project-specific values. Never infer or silently apply customer, pricing, credit, collections, posting, tax, warehouse, product, payment, or other business values from these sources. Route missing required values, conflicting evidence, ambiguous mappings, and functional-design decisions to manual review. Resolve inputs, profiles, logs, evidence, exceptions, reports, and state paths from active-project files; do not assume workspace-root paths.

## BPC Identity And Process Boundary

- **End-to-end process:** Order to cash
- **Microsoft ID:** `d6689987c4914v0`
- **Process sequence ID:** `65.00.000.000`

BPC process taxonomy is a mapping reference, not a scope decision. The October 2026 catalog places these five major process areas beneath Order to cash. Child capabilities remain individually governed by the active project's approved scope and enabled capabilities; membership here does not make every activity mandatory.

### Order-to-Cash Owns

1. **Develop sales policies** — order-management policy; sales channels; customer classifications; sales catalogs and pricing strategy; trade allowances; order-risk strategy; AR strategy; credit-and-collections strategy.
2. **Manage sales orders** — subscription sales where applicable; order entry and blanket orders; order changes and holds; store operations where applicable; customer returns/exchanges; cancellation; inventory allocation coordination.
3. **Manage accounts receivable** — customer invoices and credits; subscription billing and revenue-recognition activities where approved; customer payments, prepayments, refunds, and settlement; bad-debt write-offs; customer rebates and trade allowances; commissions; bills of exchange.
4. **Manage credit and collections** — customer credit-risk assessment, customer holds, credit monitoring, interest, and collections.
5. **Analyze sales performance** — sales performance, AR, cash flow, customer risk, revenue, and order-management analysis.

These are candidate functional boundaries derived from the BPC taxonomy. Configure only the child capabilities approved for the active project.

### Does Not Own

- **Prospect-to-Quote** is a separate BPC E2E (`85.00.000.000`). Lead qualification, opportunity pursuit, and quotation activity before accepted-order handoff are outside this skill. The handoff to an accepted order is the proposed O2C boundary. Shared sales policies, customer relationship data, and pricing require explicit cross-skill ownership to prevent duplication.
- **Record-to-Report** owns enterprise ledger, financial dimensions, accounting foundation, period close, consolidation, and enterprise financial reporting. O2C consumes approved accounting policies and validates its AR/subledger integration without taking over those responsibilities.
- **Inventory-to-Deliver** owns physical inventory, warehouse operations, picking, packing, shipment, and freight execution. O2C owns the commercial order and customer-facing outcomes and consumes fulfillment status through approved integration.
- **Design-to-Retire** owns product definition, product masters, variants, engineering/product lifecycle, and retirement. O2C consumes approved released-product information but does not define or govern products.

Dependencies do not authorize out-of-scope work in another process. A missing or ambiguous cross-process prerequisite routes to manual review unless it is separately approved and dispatched.

## Required Active-Project Inputs

Before starting any project-specific work, resolve the applicable values and paths from the active project's manifest, approved scope, input policy, and profiles. Collect only values relevant to approved in-scope capabilities, which may include:

1. Legal entities, target environment role/access mode, and approved sales-order channels.
2. Customer classifications, customer groups, account/party setup, and ownership.
3. Approved catalog, product references, pricing, trade allowance, rebate, and commission policies.
4. Order types, order-entry rules, blanket-order/change/hold/cancellation/return policies.
5. Credit limits, risk classifications, credit checks, customer holds, and release authority.
6. AR invoice, credit, subscription, payment, prepayment, refund, settlement, write-off, and bills-of-exchange decisions.
7. Tax and ledger posting dependencies approved by project authorities; O2C does not invent or own enterprise accounting policy.
8. Integration and handoff requirements with Prospect-to-Quote, Inventory-to-Deliver, Record-to-Report, or Design-to-Retire when relevant.
9. Approved data-provisioning profile, source artifacts, mapping, transformation, and traceability requirements if data work is in scope.
10. Security, segregation-of-duties, validation, and evidence requirements.

If a required value is blank, `UNKNOWN`, unresolved, or ambiguous, do not infer it; route it to manual review. Ask the user only when a necessary human decision or information is required.

## Input Validation Rules

Before implementation, confirm only for authorized work:

1. Required project values are explicitly present and approved, not merely present in a workbook, transcript, BPC, sample, or reference environment.
2. Customer, pricing, credit/collections, payment, tax, and accounting mappings are internally consistent with approved project inputs and their owning process boundaries.
3. Order fulfillment dependencies point to approved Inventory-to-Deliver capabilities; product references point to approved Design-to-Retire data; ledger/subledger dependencies point to approved Record-to-Report decisions.
4. Data entities, source files, owners, sequencing, and readiness are defined only when approved data provisioning applies.
5. Conflicting evidence, missing required values, or functional decisions are recorded as manual review, not resolved through guessed defaults.

## Non-Negotiable Control Gates

### Gate 1: Project, Scope, And Environment

Resolve the active project, manifest, and approved scope before project-specific work. Confirm the activity is sufficiently resolved, `IN_SCOPE`, enabled, and permitted by the phase execution mode. Confirm the environment role/access mode and legal entity from active-project files. Never modify an environment marked `read_only`; write only to an authorized target.

### Gate 2: Dependencies And Process Ownership

Complete or verify approved prerequisites before dependent O2C setup. Do not silently configure a prerequisite owned by another E2E process. Route missing, conflicting, or out-of-scope dependencies to manual review or the owning process.

### Gate 3: Idempotency And Change Control

Before creating a record, read back its current state. If it already exists with the approved values, record it as already configured and do not duplicate it. If values differ, do not overwrite or guess a correction; route the mismatch to manual review unless an approved project decision authorizes the change.

### Gate 4: Evidence And Validation

After approved writes, follow the active project's `validation_policy`. Perform configuration readback and reconciliation wherever required. A successful tool call alone is not verification. Do not execute transactions or UAT when policy prohibits them. Route unresolved differences to manual review.

### Gate 5: Scope Discipline

Never execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Skip intentionally excluded or disabled activities by design; do not report them as failures, blockers, or missing implementation.

## Dependency-Aware Implementation Order

Use this sequence only for applicable approved `IN_SCOPE`, enabled, sufficiently resolved capabilities. Preserve prerequisite order for selected work; this skill does not require every O2C area in every project.

### Step 1: Scope And Readiness

1. Read the active project's approved scope and relevant O2C inputs.
2. Map approved capabilities to the BPC areas below as reference evidence only; do not derive scope from BPC.
3. Confirm approved legal entity, environment role, customer/order context, and cross-E2E dependencies.
4. Identify missing or ambiguous values and route them to manual review.

**Exit condition:** Only the approved work is in the execution checklist; no unresolved required value remains for work dispatched.

### Step 2: Develop Sales Policies

For approved capabilities, sequence policy foundations before dependent order and AR setup:

- Order-management policies and channel decisions.
- Customer classifications.
- Sales catalog and pricing strategy.
- Trade allowances and rebate dependencies.
- Order-risk strategy, coordinated with credit policy.
- AR strategy and credit/collections strategy, coordinated with the owning project decisions.

Do not invent customer classes, prices, discounts, rebates, commissions, risk rules, or approval thresholds.

### Step 3: Establish Customer And Order Foundations

Configure only required approved customer/account foundations and order setup. Confirm customer classifications, sales channels, catalogs, order types, and required references. Product data is consumed from approved Design-to-Retire inputs; channel and opportunity/quote ownership must respect the Prospect-to-Quote boundary.

### Step 4: Manage Sales Orders

For individually approved capabilities, configure and validate the applicable order functions in dependency order:

- Subscription sales, if in scope.
- Sales-order entry and blanket orders.
- Order changes, holds, and cancellation rules.
- Store operations, only if applicable and approved.
- Returns and exchanges.
- Inventory allocation coordination with Inventory-to-Deliver.

Creating or processing orders, returns, allocations, or fulfillment work is transactional execution and requires explicit authorization under the active project's scope and validation policy.

### Step 5: Configure Accounts Receivable

For individually approved capabilities, configure customer billing and receivables foundations:

- Sales invoices and customer credits.
- Subscription billing and revenue recognition where specifically approved.
- Payment and prepayment processing, refunds, and customer settlement.
- Bad-debt write-off policy.
- Rebates, trade allowances, commissions, and bills of exchange where applicable.

Use approved project values and coordinate posting/tax/period dependencies with Record-to-Report. Do not invent accounts, tax mappings, payment terms/methods, or settlement rules.

### Step 6: Configure Credit And Collections

For individually approved capabilities, configure customer credit-risk assessment, holds, credit monitoring, interest, and collection policies. Required limits, risk classifications, thresholds, reasons, and release authority must come from approved project decisions; otherwise route them to manual review.

### Step 7: Sales-Performance Analysis

Configure approved sales, AR, cash-flow, customer-risk, revenue, and order-management analysis/reporting. Enterprise financial-report design and ledger reconciliation remain with Record-to-Report. Report definitions and outputs use active-project-approved paths and validation methods.

### Step 8: Data Readiness And Migration (Conditional)

This step is readiness guidance, not import authorization. Include only approved in-scope data work permitted by project data-provisioning policy. Confirm approved source artifacts, mappings, ownership, transformations, traceability, dependency order, and validation approach. Do not reuse reference/customer data or execute imports unless active-project scope, source policy, environment access, profile, and validation policy explicitly permit it.

### Step 9: Validation And Handover

Perform only validation allowed by active-project scope and `validation_policy`. Separate configuration readback, master-data validation, integration validation, transaction validation, and UAT. Transactions/UAT are not prerequisites unless the active project explicitly requires and permits them. Record evidence at active-project manifest-defined paths; route unresolved differences to manual review.

## Company-Specific Data Consumption Pattern

For authorized work, resolve inputs and paths from the active project and record source/approval status:

1. Read the relevant active-project-approved input and profile.
2. Extract only approved values into an execution matrix such as `Area | Parameter | Approved Value | D365 Path | Status | Evidence`.
3. Apply approved values only in the permitted target environment and in the dependency order above.
4. Do not silently use researched, inferred, sample, BPC, workbook, reference-environment, or prior-output values.
5. Keep missing required values unresolved and route them to manual review.

## Security And Controls Minimums

Apply only controls approved `IN_SCOPE`, enabled, and permitted by project policy. As applicable, address:

1. Separation of duties for sales-order maintenance, credit override/release, invoicing, refunds, settlement, and write-off.
2. Approval and audit controls for order holds/changes, credit overrides, customer refunds, bad-debt write-offs, rebates, and commissions.
3. Customer/account access and security roles, coordinated with approved identity/security policy.
4. AR posting and settlement responsibilities, coordinated with Record-to-Report.
5. Segregation between O2C operations and fulfillment ownership in Inventory-to-Deliver.

These are control considerations, not universal configurations; implement only when project scope and policy require them.

## Data And Migration Minimums

For approved in-scope data-provisioning activities, and only when permitted by project data and validation policies, assess relevant customer/account data, classifications, approved product references, catalogs/prices, open orders, AR balances, payment references, credit/collection attributes, and required integrations. Confirm source ownership, lawful/approved reuse, mappings, transformations, traceability, and reconciliation. Do not create synthetic or copy source data unless explicitly permitted by the active project profile and policy.

## Stop Conditions

Stop affected work and route it to manual review if:

1. Legal entity or target environment is unresolved or access is not authorized.
2. Scope is missing, `UNKNOWN`, conflicting, or not approved.
3. Required customer, pricing, credit, payment, tax, posting, or integration values are missing or ambiguous.
4. A cross-E2E dependency is unresolved or would require unauthorized work in another process.
5. Data source, mapping, reuse permission, or profile is missing for approved data work.
6. Existing configuration conflicts with approved project values and no approved change decision exists.

Never proceed on assumptions. Ask the user only when a necessary human decision or information is required.

## Deliverables

1. Configuration plan at the active project's manifest-defined reports path, when required.
2. Implementation log, evidence, and exceptions at active-project manifest-defined paths.
3. O2C configuration only for authorized work in the permitted target environment.
4. Validation checklist for permitted validation; transaction/UAT scenarios only when required and allowed by project policy.
