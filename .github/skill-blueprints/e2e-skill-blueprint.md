# Finanstant E2E Skill Blueprint

> **Construction guidance only. This document is not an executable Agent Skill.** It is outside `.github/Skills/` and must not be used as an implementation instruction or discovered as a skill. It contains no project-, customer-, sample-, or environment-specific values.

## Purpose and Conformance

Use this blueprint to design future reusable Finanstant end-to-end (E2E) business-process skills. It standardizes governance and document structure, not process content.

The blueprint distinguishes:

- **Mandatory common structure:** identity, canonical policy reference, startup and scope gates, environment access, evidence, validation, manual review, and project-relative deliverables.
- **Domain-specific content:** BPC-derived process boundary and hierarchy, required values, technical sources, dependencies, and implementation sequence. Design these from verified current BPC taxonomy and technical evidence; do not copy functional steps from another E2E.
- **Optional sections:** include only when the process needs them, such as migration sequencing, specialized controls, integrations, or operational validation scenarios. Omission does not authorize or require that capability.

> Do not copy Order-to-Cash functional content into another E2E. Do not invent BPC nodes. Do not infer project scope. Do not insert sample business values. Do not make every child capability mandatory. Do not create one skill per individual BPC node. Do not treat this blueprint as an executable skill.

## 1. Skill Frontmatter — Mandatory

Every executable process skill has YAML frontmatter at the very beginning of its `SKILL.md`:

- `name`: the skill's lowercase kebab-case name.
- `description`: concise, accurate E2E purpose and boundary; state that execution is limited by active-project authority, approved scope, and enabled capabilities. Describe technical references without granting them scope authority.
- `applyTo`: a focused pattern for the skill's process folder and relevant user terminology. It must not be so broad that unrelated work invokes the skill.

Do not put a heading, commentary, or banner before the opening frontmatter delimiter. Do not add project-specific settings to frontmatter.

## 2. Naming Convention — Mandatory

- Use lowercase kebab-case for the folder and skill name; both should match.
- Use the Microsoft BPC E2E process name where suitable, normalized to lowercase kebab-case.
- Do not use customer, project, environment, or legal-entity names in reusable skill names.
- Do not name a skill after an individual BPC node unless a separately approved architecture decision establishes that it is a reusable specialist skill.

## 3. BPC E2E Identity — Mandatory

Include a concise identity block with:

- E2E process name, exactly as represented by the verified catalog release.
- Microsoft ID, when present in the source.
- Process sequence ID, when present in the source.
- Catalog release/context and the source artifact used to verify this identity.

State explicitly: **BPC defines process taxonomy and mapping evidence; it does not define project scope.** If the identifier, hierarchy, or mapping is absent or ambiguous, mark it for manual review rather than inventing or guessing.

## 4. Role and Mission — Mandatory

Describe the skill as reusable technical implementation guidance for the E2E. State that it:

- Is not project-scope authority.
- Does not approve or infer project-specific values.
- Supports only sufficiently resolved, approved work authorized by active-project policy.

## 5. Canonical Policy and Startup Gate — Mandatory

Reference `.github/copilot-instructions.md` as the canonical authority and precedence policy; do not reproduce the full precedence list in each skill.

Before project-specific analysis, planning, or execution, require the agent to:

1. Resolve `active-project.yaml` and load its referenced project manifest and approved scope.
2. Validate that the active project identity matches the project ID in the referenced manifest. A mismatch stops project work and routes it to manual review.
3. Load relevant project inputs and profiles, build state, enabled capabilities/build phases, environment roles/access modes, validation policy, and project-specific paths.
4. Apply the canonical policy to all conflicts, unknowns, and execution decisions.

## 6. Process Boundary — Mandatory

Define process ownership from verified BPC E2E hierarchy and functional evidence. Include:

- **Owns:** the process areas and outcomes assigned to this E2E.
- **Does not own:** adjacent E2Es, specialist areas, and cross-cutting responsibilities assigned elsewhere.
- **Upstream dependencies:** inputs and decisions consumed from other processes.
- **Downstream handoffs:** outputs and state handed to other processes.
- **Cross-E2E ownership table:** process area or outcome, owning E2E, dependency/handoff, and boundary notes.

Do not infer ownership from names alone. Ambiguous or overlapping boundaries require manual review.

## 7. Required Active-Project Inputs and Profiles — Mandatory

List the project values needed for authorized work, by domain. Resolve all values and source paths from active-project files and profiles. Mark inputs as required only when relevant to approved scope. A blank, `UNKNOWN`, missing, or conflicting value is unresolved—not permission to use a default.

## 8. Input Validation and Manual-Review Rules — Mandatory

Define how to assess required project values without assigning scope. Route the following to manual review:

- Missing required values or profiles.
- Conflicting evidence or project inputs.
- Ambiguous BPC identifiers or cross-process mappings.
- Functional design, policy, or ownership decisions.
- Unresolved prerequisites or mismatches.

Research can inform a candidate recommendation only. Clearly label it as unapproved; never silently convert it into a project decision.

## 9. Technical Reference Sources — Mandatory

List appropriate, verified technical sources and the permitted role of each:

- **Microsoft BPC:** taxonomy and process-mapping evidence only; never scope authority.
- **Microsoft Learn:** product/process technical guidance, not project approval.
- **Reference D365:** configuration evidence only, governed by its active-project access mode; never scope authority.
- **Local files, samples, and prior outputs:** evidence only when project policy permits; never use them to fill missing approved project values or define scope.

Identify the source release or context when relevant. Do not imply that a reference source is authoritative for customer policy.

## 10. Non-Negotiable Execution Gates — Mandatory

Before any write or operational action, confirm all of the following:

- The work is `IN_SCOPE` in the active project's approved scope.
- The relevant capability and build phase are enabled, and their execution mode permits the action.
- Required project values are sufficiently resolved.
- The environment is authorized for the action; access mode permits the requested operation.
- Dependencies and validation controls are satisfied.

Never execute `OUT_OF_SCOPE`, `FUTURE`, `UNKNOWN`, unresolved, or disabled work. Never modify an environment marked `read_only`. Intentionally excluded or disabled work is **skipped by design**, not a failure, blocker, or missing implementation.

## 11. Dependency-Aware Implementation Sequence — Mandatory Structure; Domain Content Required

Provide a first-to-last dependency-aware sequence based on the verified E2E hierarchy and technical prerequisites. Preserve useful ordering for selected work, but make child capabilities individually scope-gated. Inclusion in the E2E does not make every child capability mandatory.

Mark conditional and optional branches clearly. Do not copy functional steps from Order-to-Cash or another E2E merely to populate this section. Do not interpret the sequence as authorization to execute excluded work.

## 12. Company-Specific Data Consumption — Mandatory

Describe how approved company values are sourced from the active project's inputs and profiles, applied only in an authorized target, and recorded with source/approval status. Require idempotency/readback where relevant. Do not introduce customer-specific examples, sample values, or inferred defaults.

## 13. Data and Migration/Readiness Guidance — Mandatory

Separate planning/readiness from import authorization. For relevant, approved data work, define prerequisites, dependency order, source ownership, mappings, transformations, and evidence. Require source traceability and explicit project permission for source reuse or transformation.

A package, data file, workbook, export, or other artifact does not authorize execution. Imports or migrations are permitted only when approved scope, project source/data policies, target access, profile, and validation policy allow them.

## 14. Security and Controls — Mandatory

Describe the process-relevant roles, segregation of duties, approvals, exception handling, and access controls as candidate technical design requirements. Configure only controls required by approved scope and project policy. Route unresolved functional/security decisions to manual review.

## 15. Standard Validation Model — Mandatory Structure; Categories Apply as Relevant

Keep these evidence categories distinct and mark irrelevant categories as not applicable only when the active project supports that conclusion:

1. **Configuration readback:** saved configuration values and ownership.
2. **Master-data validation:** required records, mappings, counts, and traceability.
3. **Integration validation:** permitted interface/handoff checks and reconciliation.
4. **Transaction validation:** operational transaction tests.
5. **UAT:** stakeholder acceptance scenarios and sign-off.

## 16. Validation Rules — Mandatory

- A successful tool call alone is not verification.
- Perform configuration readback and reconciliation wherever the active project's `validation_policy` requires them.
- Transaction validation and UAT require both approved scope and explicit permission in the active project's validation policy.
- Do not run prohibited transactions, operational flows, or UAT.
- Route unresolved mismatches to manual review; do not mark unresolved work as validated or complete.

## 17. Stop Conditions — Mandatory

List domain-specific blockers that stop the affected work. At minimum, stop when target environment access is not authorized, a required value or prerequisite is unresolved, a dependency conflicts with approved scope, or a proposed action violates validation policy. Route unresolved decisions to manual review; do not stop unrelated authorized work unless the dependency requires it.

## 18. Skipped-by-Design Behavior — Mandatory

State how out-of-scope, future, unknown, unresolved, disabled, or otherwise intentionally excluded activities are represented. `OUT_OF_SCOPE`, `FUTURE`, and disabled capabilities/phases are skipped by design. `UNKNOWN`, missing scope, and unresolved mappings remain unresolved and route to manual review rather than being mislabeled as skipped or failed.

## 19. Project-Relative Outputs and Deliverables — Mandatory

Resolve every path from the active project's manifest and policies. Define only the applicable paths for:

- Logs and state updates.
- Evidence and reconciliation.
- Exceptions and manual review.
- Readiness summaries and reports.

Do not hardcode a workspace-root output path or fallback. Do not create a deliverable where the manifest does not authorize a path; route the missing path to manual review.

## 20. Manual-Review Triggers — Mandatory

Provide a compact trigger list covering missing required values, conflicting evidence, ambiguous mappings, unresolved dependencies, access/validation conflicts, and functional decisions. Manual review is not an execution failure; retain the unresolved state until an authorized resolution is recorded.

## 21. Skill-Creation Checklist — Mandatory for Authors

Before publishing a new reusable E2E skill, verify:

- The E2E identity and child hierarchy were checked against a stated BPC release.
- Scope authority remains with the active project and human-approved scope.
- Boundaries and cross-E2E ownership are explicit and non-duplicative.
- Every child capability is conditional on approved scope and enablement.
- Examples and defaults cannot be mistaken for project decisions.
- Data reuse, environment access, transaction execution, and UAT are gated by project policy.
- All paths are active-project-resolved.
- The skill contains no customer-, project-, sample-, or environment-specific values.

## 22. Skill-Validation Checklist — Mandatory for Reviewers

Before accepting a new skill, validate:

- Frontmatter is valid and begins the file; the skill name and folder use lowercase kebab-case.
- The skill references `.github/copilot-instructions.md` without duplicating the full precedence policy.
- Scope, environment, capability, and validation gates are explicit.
- The dependency sequence is supported by BPC/technical evidence and does not expand scope.
- Manual-review and skipped-by-design behavior are distinct.
- Transaction, migration, and UAT steps are conditional on project authorization.
- No fixed workspace-root project paths or unapproved defaults remain.
- The document is an executable skill only when placed in the approved skill library; this blueprint itself is not executable.
