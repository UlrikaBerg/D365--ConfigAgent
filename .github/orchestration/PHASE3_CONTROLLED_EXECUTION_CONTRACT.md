# Phase 3 controlled configuration batches

## Controlled DMF extension (2026-11-05)

DMF data-package execution is conditionally permitted only under
`DMF_CONTROLLED_EXECUTION.md`, the registry action and the active project's
`dmf_execution_policy`. The verified Britt-Marie/SuperAgent host must enforce
every gate; repository helpers do not implement DMF transport or its runtime
gate enforcement. In addition to this contract, bind the actual ZIP digest,
mapping certification, verified human execution approval, authentication and
mapped service-user permissions, and authoritative submission history. Record
intent before submission, persist a known execution ID or UNKNOWN correlation,
monitor the asynchronous job and reconcile exact records. Never resubmit after
an uncertain outcome. No existing wave is approved by enabling this policy.

## Boundary and responsibility

Phase 3 is separate from the existing read-only Phase 1/2 worker and connector-wave pipeline. This repository provides package construction, identity/collision/approval validation, result reconciliation, and append-only persistence. It does **not** call MCP, D365, DMF, or UX. The authorized Super Agent host remains responsible for executing the exact approved batch through an entity-specific supported mechanism. Tool availability and project `read_write` declarations do not authorize a write.

Only non-destructive `CREATE` and `UPDATE` actions are modeled. `DELETE`, transactions, and blind retries are prohibited. UX automation is prohibited by default; an exceptional UX package can be represented only when it carries a separate explicit Finanstant exception approval, and that exception does not authorize ordinary writes or any other batch. The action package is immutable after approval: the one approval binds the package digest, target identity fingerprint, fresh preflight digest, and exact eligible action IDs.

## Lifecycle

`GAP → APPROVED TARGET DESIGN → PAYLOAD DERIVATION → CONNECTOR VERIFICATION → FRESH COLLISION PREFLIGHT → ACTION PACKAGE → ONE FINANSTANT WAVE APPROVAL → CONTROLLED CREATE/UPDATE → READBACK → RECONCILIATION → EXCEPTION HANDLING → PERSISTENCE → COCKPIT UPDATE`

A future Super Agent host must stop on identity mismatch or stale connector declaration. Preflight reads every natural key in the proposed coherent batch. Identical compatible records become `NO CHANGE REQUIRED`; conflicts become `COLLISION — FINANSTANT REQUIRED`; unverifiable keys stop; only absent creates or explicitly expected-before updates may enter the single wave approval.

One approval covers one immutable coherent wave, not one approval per record. The approved action IDs must exactly equal the fresh-preflight eligible subset. Approval does not grant another wave, another payload, another scope, or UX.

## Outcomes and write accounting

Supported action outcomes are:

- `NO CHANGE REQUIRED`
- `CREATE SUCCESS`
- `UPDATE SUCCESS`
- `COLLISION — FINANSTANT REQUIRED`
- `WRITE REJECTED — CONTRACT LEARNING REQUIRED`
- `READBACK MISMATCH`
- `READBACK FAILED`
- `AUTOMATION NOT ECONOMIC`
- `BLOCKED — TECHNICAL EXECUTION PATH`

A successful write response increments `write_count` and `affected_records` even if later readback fails or mismatches; that preserves the fact a mutation may have occurred. Rejected calls count as attempted writes but not successful writes. Ambiguous responses are not retried; a bounded key read determines whether the exact approved state exists, and unresolved results are retained as technical exceptions. Batch status can be `PARTIAL`: successful reconciled actions remain successful, while only failed/conflicting/unverifiable actions are escalated.

Every action result retains the exact approved/attempted payload, target identity, preflight classification, operation response or error, readback, reconciliation, write/affected counts, and the single approval reference. Result persistence rejects any retry count other than zero and any action set not matching the approved eligible subset.

## Contract learning after rejection

On a controlled write rejection: stop; persist the authoritative error, payload, target identity and request reference; do not retry automatically. Remove or change a field only if authoritative returned evidence proves it invalid or required. Derive a revised package and require renewed approval when the payload materially changes. No autonomous trial-and-error mutation loop is allowed. Attempt 1 and Attempt 2 for unit `st` remain immutable historical artifacts; the general executor must not rewrite them.

## Economics and UX

Mechanism preference is proven OData/entity operations, then proven and policy-enabled DMF, then another proven supported programmatic mechanism, then manual Finanstant if automation is not economic. Missing comparable estimates remain `NOT YET MEASURABLE`. If measured automation plus required human overhead exceeds likely expert manual effort, classify `AUTOMATION NOT ECONOMIC`; park the batch with a blocked, zero-approval, zero-write disposition and do not execute it. UX automation is `PROHIBITED` by default; a UX path is representable only with a separate explicit exception approval bound to every action, and it does not authorize ordinary writes or any other batch.

The `st` one-record slice is complete/readback-verified, but Finanstant assessed that its execution took longer than manual configuration. Its two attempts each had distinct explicit one-attempt approval and are immutable historical evidence; they do not represent the reusable one-approval-per-batch policy. Retain it as contract-learning evidence; do not use that isolated slice as the efficiency model for future waves.

If the approved measurement classifies a proposed batch as `AUTOMATION NOT ECONOMIC`, record a blocked zero-approval, zero-write disposition before execution. If comparable estimates are absent, retain `NOT YET MEASURABLE`; do not invent them.
