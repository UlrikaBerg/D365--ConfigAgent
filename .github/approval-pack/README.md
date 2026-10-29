# Finanstant Human Approval Pack

## Purpose and boundary

A Human Approval Pack presents resolved analysis and genuine human decisions in a controlled, traceable form. It coordinates three artifacts: a human-facing Excel workbook, canonical machine-readable approval-decisions YAML, and a full evidence bundle/index. Resolve project identity, policy, and output paths from the active project before producing project artifacts.

A pack is a review and planning artifact only. It never creates or changes scope, build state, D365, or Azure DevOps, and it never authorizes execution. D365/ADO actions require their own independent scope, capability, policy, environment, and human-authorization checks. Agents must never approve their own recommendations.

## Review modes

- `EXCEPTIONS_ONLY` — show unresolved decisions, exceptions, conflicts, material risks, and required approvals.
- `DECISIONS_AND_EVIDENCE` — show each required decision, recommendation, rationale, concise evidence, dependencies, and risk.
- `OKULAR_BESIKTNING` — provide full review of mappings, transformations, expected target state, readback, reconciliation, and supporting evidence.

Review mode changes presentation only. Retain the full evidence set for every mode.

## Decision and pack lifecycle

Decision states: `PROPOSED`, `PENDING_REVIEW`, `APPROVED`, `APPROVED_WITH_CHANGE`, `REJECTED`, `DEFERRED`, `EVIDENCE_REQUESTED`, `MANUAL_REVIEW`. **Blank always means unresolved**; saving, opening, moving, or formatting a workbook is not approval. `APPROVED_WITH_CHANGE` requires an override and comment; rejection requires a comment; deferral requires a reason or dependency; evidence requests must specify the evidence needed.

Pack states: `DRAFT`, `READY_FOR_REVIEW`, `IN_REVIEW`, `CHANGES_REQUESTED`, `PARTIALLY_APPROVED`, `APPROVED`, `REJECTED`, `SUPERSEDED`. Partial approval records approved decisions without closing unresolved ones. Set pack `APPROVED` only when every required decision is approved or approved with change, required evidence and reviewer metadata validate, and no required blocker remains unresolved. Pack approval still does not authorize execution. Superseded versions remain preserved.

## Unicode integrity and localized reference data

Preserve text exactly across source evidence, Agent recommendations, the Excel workbook, reviewer overrides, normalized approval YAML, and later planning artifacts. Support Swedish characters `å ä ö Å Ä Ö`; write Unicode natively, never transliterate, replace characters with ASCII approximations, or silently normalize away diacritics. Validate exact round-trip strings after workbook generation and readback. Corruption such as `bågformad` becoming `b?gformad`, `högtalare` becoming `h?gtalare`, `blå` becoming `bl?`, or `grön` becoming `gr?n` fails validation and routes the affected decision to `MANUAL_REVIEW`. Do not treat corrupted text as a valid mapping.

For localized reference data, represent source value, proposed target value, and human-approved target value separately. Reuse of a source record does not imply preservation of its source value in the target. Preserve source lineage and meaning even when a target value is localized; prohibit silent substitution.

### Unit-of-measure decisions

Record unit decisions with separate source and target units, meanings, relationship, factor, target observation, recommendation, reviewer decision, approved target unit, comment, and evidence reference. Keep technical source lineage intact when the target unit is localized. A project may choose to review `ea` against a proposed localized unit such as `st`; this is an illustrative project-level example only. `st` is not a reusable global default and is not approved for any named project by this framework.

For a source relationship such as `PL -> ea` with factor `25`, require distinct human decisions on whether the scenario should exist, which target units to use, whether the factor retains the same business meaning, and whether target prerequisites exist. Never mechanically transform the unit pair or infer a target conversion from the source relationship. Missing evidence, changed meaning, or absent prerequisites remains unresolved/manual review.

## Workbook integrity and visual semantics

Make human-editable cells immediately obvious and separate from protected evidence: verified/source facts use a protected neutral style; Agent recommendations use a protected recommendation style; human inputs use a clearly highlighted editable style; unresolved/manual-review items use a warning style; approved items may use a positive style and rejected items a negative style. Color, formatting, cell position, and workbook events never confer approval authority. Enforce dropdowns, reviewer-input requirements, protected evidence fields, blank-as-unresolved behavior, unit-transformation validation, and source-to-target traceability. Any Unicode round-trip mismatch or silent localized-value substitution fails validation and requires manual review.

## Workbook generation and compatibility

Generate workbooks only with the reusable `generate-approval-workbook.py` entry point and the maintained Microsoft Excel Object Model available through Windows COM automation. The generator accepts structured UTF-8 JSON pack input and writes a new `.xlsx` path; an existing workbook is never overwritten. Additional domain tabs are supplied as structured tab specifications. If Excel COM automation is unavailable, generation fails closed.

Do not hand-assemble or patch XLSX ZIP/XML parts, relationship IDs, worksheet elements, or data-validation XML. Use Excel's supported worksheet, cell, style, protection, filter, freeze-pane, dropdown/custom-validation, and column/row APIs. Before reporting success, reopen the saved workbook in Excel normal-load mode, verify worksheets, validations, protection and exact input-text readback, and round-trip the required Unicode test strings. Any recovery, validation, or readback failure means generation failed; do not mark the pack `READY_FOR_REVIEW`. ZIP/XML inspection may be supplemental, never the Excel-compatibility acceptance test. Each pack version is immutable and must be generated at a new output path.

## Responsibilities

- **Project Manager:** coordinate readiness, owners, dependencies, and project-authorized artifact paths.
- **Solution Architect:** assemble evidence, recommendations, rationale, and manual-review items; never approve its own recommendation.
- **Solution Consultant:** provide technical implications and, only when separately authorized, readback/reconciliation evidence; never self-approve.
- **Human reviewer:** decide only within delegated authority, record changes and reasons, request evidence, defer, or reject. Refer scope decisions to the authorized scope owner.

The workbook is a review interface, not the canonical decision record or execution token. Validate reviewer identity, pack/version binding, required fields, and evidence references when normalizing decisions. Preserve original Agent recommendations and append-only decision history. See [approval-decisions-template.yaml](approval-decisions-template.yaml) and [approval-workbook-schema.yaml](approval-workbook-schema.yaml) for reusable structures.

## Session reviewer model (SESSION_V1)

### Canonical Agent identity and future Products governance

`agent-identities.json` binds `solution-architect` to the existing canonical
Solution Architect definition, not to an invented person. `recommendation_identity.py`
resolves that registered identity against actual project ANALYZE/PLAN proposal
grants. `new_recommendation()` records `recommender_id`, `recommender_role`,
`recommender_type: AGENT`, actual `recommendation_created_at`, originating
`recommendation_reference` and `governing_agent_reference`. Existing `agent_role`
and `recommended_at` aliases must agree. These fields are created when that Agent
actually authors a new recommendation; this helper does not establish historical
authorship or manufacture new recommendation values.

Project `products_proposal_model` declares the future reviewer, recommender and
explicit domain-to-class mappings, with conversion-specific overrides. Classification
occurs while creating a new proposal, never during normalization. Project
`decision_class_authorizations` explicitly maps these classes to existing reviewer
grants; it does not add approvals or use fuzzy alias inference. Unknown domains/classes
fail closed. The actual class remains in every normalized decision and history.

Products versions 1–4 are pre-session-model UX pilots and are **not eligible for
canonical normalization** under this model. Preserve their artifacts and v4's saved
Fellowmind APPROVE as historical UX evidence. The explicit migration entry point
below does not override project prohibitions or make any existing choice canonical. A future version must be
separately requested and authored with genuine new recommendation provenance.

New workbooks require a BOUND `pack.review_session` with `session_id`, `reviewer_id`,
`display_name`, `reviewer_type: HUMAN`, `authority_source`, and `session_status: BOUND`.
START HERE visibly displays the protected bound identity (B14), name, type, policy
source and status; the session ID (B13) is protected. No identity or timestamp is
typed per row. The authorized caller establishes the reviewer once per session.
Missing session configuration fails before Excel starts. Historical pilot packs
are never migrated, repaired, consumed or normalized by generation. ROW_V1 exists
only inside isolated regression fixtures and is rejected as new pack input.

Projects must define `approval_policy.reviewer_authorizations`, keyed by stable
identity, each with `principal_type: HUMAN` and explicit `decision_classes`, plus
stable `agent_authorizations` keyed by recommender ID, with `principal_type: AGENT`
and explicit `agent_roles`. Every decision has `decision_class`; each immutable
recommendation contains `recommender_id`, `recommender_type: AGENT`, `agent_role`,
timezone-qualified `recommended_at`, and `recommendation_reference` identifying
its originating artifact/version. Role names alone are not identities. The trusted policy projection includes
`project_id` and is described by [reviewer-authorization-schema.json](reviewer-authorization-schema.json).
No project identity or grant is inferred or supplied by the reusable framework.
`build_review_session()` projects the trusted active-project policy into the
generator's session metadata; the orchestrator preserves this metadata
under `pack`. Projects lacking explicit grants must resolve them with their human
owner before generating a session-mode review pack. The workbook renderer checks
structural provenance. The orchestrator independently loads the actual active-project
manifest and enforces reviewer/class and recommender/role grants with
`approval_provenance.py`. Input-supplied policy copies are never authority. Full
YAML uses an installed parser (PyYAML or offline YamlDotNet via inline commands),
never handwritten YAML parsing. Missing session, class, recommendation provenance,
or valid evidence references/status fails before review artifacts are published.
Direct rendering alone is not an authoritative complete-pack READY result.

## Explicit legacy-session migration (no normalization)

[migrate-legacy-approval-session.py](migrate-legacy-approval-session.py) implements
`approval_decisions.migrate_legacy_session` as local PLAN-only artifact handling.
It requires an explicit UTF-8 JSON request with `pack_id`, integer `pack_version`,
repository-relative `workbook_path`, `decisions_yaml_path`, `evidence_index_path`,
`reviewer_id`, `reviewer_display_name`, `reviewer_type: HUMAN`, `review_session_id`,
and a nonempty `decision_bindings` list. Every binding supplies exactly
`decision_id`, `decision_class`, `recommender_provenance`, and `migration_reason`.
No binding is derived from display text or applied to unrelated decisions.

The actual active project must explicitly enable
`approval_policy.legacy_session_migration.enabled` and
`approval_policy.legacy_session_migration.allow_unknown_agent_provenance`.
Existing `historical_pilot_versions.migrate_or_modify: false` is a denial, not
permission to migrate. **MTO-Demo remains unchanged and is not opted in.** Reviewer
authorization, project identity and artifact/log path confinement are checked.

Only the explicit `LEGACY_AGENT_RECOMMENDATION` marker is supported. It means the
original recommendation exists but the exact originating Agent identity was not
recorded. The limitation is explicit; it is not a fabricated Agent ID, role,
person or original timestamp. A known originating identity cannot be replaced by
this marker. It is stored separately from the original immutable recommendation.

The output model is `LEGACY_SESSION_MIGRATED_V1`, not provenance-complete SESSION_V1.
The pack session binds only explicitly named decisions to the authorized reviewer
and classes. Migration processing time is not Excel interaction time. Selected
records stay `PENDING_REVIEW`; their canonical human choice/approved value are
unchanged. Exact saved workbook inputs are retained as audit evidence, not approvals.
The current SESSION_V1 normalizer deliberately still rejects this legacy model:
subsequent normalization needs a separately approved compatible consumer.

Before writing, the tool hashes workbook, decisions and evidence, reconciles the
saved pack/version/project and all decision IDs, and captures scope/build/policy
hashes. It uses read-only ZIP/XML inspection—not a claim of Excel normal-open
validation—and never opens the submitted workbook in Excel. The canonical update
uses a version lock, hash comparison, atomic replacement and full readback. An
append-only PREPARED/COMMITTED/FAILED journal is stored at the manifest's logs path;
existing recommendation, proposal, evidence and prior history remain intact.
Replay of the identical committed input is a no-op; conflicting or partial input
fails closed for manual review. On post-commit failure, original canonical bytes
are restored only if no concurrent canonical mutation occurred; failures remain
in the journal. No workbook/evidence/scope/build changes are permitted.

`--acceptance-test` creates only a temporary legacy workbook with a **simulated**
saved APPROVE, verifies migration without normalization, exact workbook/evidence
hashes, idempotency and conflicting-input rejection. It does not consume any real
human decision or change a project policy. Diagnostics remain in the temporary
acceptance directory. The ordinary `--input` path requires separate explicit
human authorization; the registry entry is not itself an execution grant.

Selecting an identity is an assertion, not authentication. A consumer must verify
the submitted workbook, pack/session identity, all protected content, evidence
index, and original file hash; then obtain a pack/session-bound identity assertion
from an authorized human or identity provider. Never trust a workbook-supplied
policy or `verified` flag. Pass that trusted context to the pure
`normalize_review_session()` API in [normalize_review_session.py](normalize_review_session.py).
Unknown identities/classes, unauthorized grants, missing provenance, agent
self-approval, conflicts, and invalid choice-specific inputs fail atomically.

The API returns a new in-memory planning record; it does not open workbooks or write
canonical files, scope, build state, D365, or ADO. Persistence requires a separately
authorized, validated consumer. `normalized_at` is assigned by the normalizer's
UTC processing clock on successful normalization, **not an Excel interaction time**.
Each decision retains reviewer identity, choice, approved/override value, comment,
evidence, original recommendation/proposal, previous state and append-only history.
Replay of the same validated submission is idempotent. Blank decisions remain
unchanged and unresolved; approval confers neither scope nor execution authority.
New sessions do not preselect or reattribute historical choices. The protected
`proposed_value` is the value approved by APPROVE; a null/unresolved proposal cannot
be approved without an explicit valid change. Current reviewer fields are rebuilt
from submitted input; stale overrides/comments survive only in decision history.

Isolated checks: run `test_review_session.py` for pure provenance/normalization cases,
`test_provenance_complete.py` for temporary pack generation → simulated saved APPROVE
→ native readback → canonical in-memory normalization, and the generator's
`--acceptance-test` for legacy and session Excel/localization coverage.
Existing real project approvals must not be used as test inputs.

## Portable parsing and canonical contracts

`approval_policy` is the canonical project policy key in the registry and runtime.
Current canonical decision records use explicit `schema_version: 2`, matching the
maintained template. SESSION_V1 normalization rejects schema 1 as identifiable
legacy input; no historical pilot is rewritten or silently reinterpreted.

`local_yaml.py` discovers installed PyYAML, then ruamel.yaml, or an existing local
YamlDotNet assembly. `APPROVAL_YAMLDOTNET_ASSEMBLY` may explicitly select a supported
already-installed assembly. Discovery uses existing application roots/PATH, not a
machine-specific product location. Missing/broken parsers fail closed; duplicate
mapping keys are rejected across backends. YAML syntax is parsed/serialized only
by those libraries. JSON input is accepted only as an explicit structured `.json`
contract or subprocess transport, never as a replacement parser for YAML.
No package download, script-file execution, execution-policy override or handwritten
YAML grammar is used by this parser. Tests can use isolated contexts without the
current project's state; optional unavailable Python backends are reported as skipped.

Human project grants use **`principal_type: HUMAN`**. Session `reviewer_type: HUMAN`
is a different field and remains required. A legacy grant's matching `reviewer_type`
may be retained as descriptive metadata, but never substitutes for `principal_type`;
conflicting values are rejected. No reviewer authorization is inferred.

**Approval Queue is the only human-editable decision surface.** Other domain,
prerequisite, exception, mapping and evidence sheets are protected drill-down views;
caller-supplied editable-field requests cannot make them competing approval surfaces.
The queue and standard Domain Details expose protected `evidence_status` and
`evidence_caveat` alongside summary/references. Missing expected protected columns
or changed generated values fail validation, rather than skipping comparison.

`test_product_governance.py` now builds a deterministic temporary repository and
policy fixture; it does not resolve or assert MTO-Demo's live grants/pilot state.
Python caches, compiled files, Excel locks and deterministic disposable worker logs
are ignored; canonical YAML, reusable tests and ordinary Excel/evidence records
are not globally ignored.

## Model-aware generation acceptance

`SESSION_V1` requires exactly four Approval Queue custom-validation fields:
`override_value`, `reviewer_comment`, `deferral_reason`, and `evidence_request`.
Native Excel readback must reconcile each field/range/type/localized Formula1,
not merely count successful calls. Reviewer identity is verified through the
bound pack session and actual project grants; `normalized_at` is assigned only
after successful normalization. Neither is a manual workbook row requirement.
Six-rule checks are limited to explicit legacy regression fixtures and must never
block a valid four-rule session pack or restore obsolete row metadata.

The workbook generator returns `model_acceptance`; the complete-pack orchestrator
requires that model-specific evidence before PACK_READY, alongside physical
artifact existence, decision/evidence reconciliation, five separate reviewer
choices, Unicode, protection/editability and normal fresh-process Excel reopening.
Run `test_session_acceptance.py` for an isolated SESSION_V1 end-to-end check.
