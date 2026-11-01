# Host Connector-Wave Handoff Contract

## Boundary

The repository orchestrator cannot invoke MCP tools. The VS Code/Copilot Super Agent host is the only executor. This contract does not create an MCP client, authenticate, grant scope, or authorize D365/ADO writes. Phase 2 workers are read-only and `write_count` must be zero.

## Human interaction

The cockpit presents one action for the highest-priority dependency-ready wave. The user enables that connector once and types `continue`. Host session evidence must be automatically persisted as mission-local `session-identity.yaml`; the user must not provide worker IDs, repeat environment identity, or copy result records. Identity includes connector/server identity, environment URL/equivalent, role, applicable legal entities, read-only proof, capture timestamp, and evidence references. A mismatch blocks that wave and leaves unrelated connector waves available.

## Handoff

`continue` writes one `handoffs/<wave-id>.yaml` containing mission and wave IDs, the verified connector expectations and identity evidence, all worker IDs, each bounded instruction/scope slice, allowed read operations, prohibited operations, result schema, evidence requirements, and stop conditions. The host executes the complete eligible batch. It must not split the batch into user-operated worker prompts.

## Wave result package

The host writes one YAML package validated by `schemas/wave-result.schema.yaml`. It contains exact mission/wave/connector IDs, identity evidence, package timestamp, `write_count: 0`, evidence references, and one schema-valid result for every queued worker. Each worker result timestamp and evidence references are validated. The import rejects missing/extra/duplicate workers, mismatched identities, stale connector fingerprints, result-schema errors, missing evidence, nonzero writes/actions, and timestamp errors. One `wave-checkpoints/<wave-id>.yaml` stores the complete package; per-worker result references are generated locally for existing cockpit/decision aggregation.

## Resume and duplicate handling

Pending waves and worker queue states are persisted. A process restart retains the connector action. A completed worker is not replanned. A completed wave cannot be imported again through the lifecycle guard; a conflicting package for an already checkpointed wave is rejected. Checkpoint/state reconciliation after an interrupted import must be completed from persisted mission artifacts before another import is attempted.

Each connector-dependent worker and imported result retains the connector ID, expected role/environment/legal entities, verified identity and declaration fingerprints, environment identity evidence, verification timestamp, and evidence reference. On replanning, the current verified/declaration fingerprints are compared with those captured for completed results. An unchanged fingerprint preserves COMPLETE evidence. A changed fingerprint marks only dependent worker evidence and its historical wave as STALE, retains the old result/checkpoint reference, and queues reassessment behind a distinct replacement connector wave. Unrelated completed workers remain COMPLETE; invalidation does not itself execute a worker. The cockpit lists stale evidence and the next required connector action.

## Worker contracts

- ADO capability inventory is bounded to named approved capability IDs and aggregates Configuration records beneath capability-sized work; it does not retrieve the full catalog by default or create record-level workers.
- Target baseline assesses only an approved bounded scope slice and preserves `SCENARIO NOT INSTANTIATED` for optional setup without an approved active scenario. An unreadable form is not a blocker unless a specifically required setting is unreadable.
- Reference comparison is spawned only after a materially useful target finding. Source/reference differences do not establish target defects and reference data is never a golden copy.
- Decision aggregation is connector-independent and limited to five capability-level decisions.

The templates in `mto_orchestrator/phase2_workers.py` define contracts only; they are not host tool implementations.

## Live acceptance limitation

The repository has no supported automatic host identity/result persistence bridge. Connector activation and host execution remain distinct from project action authorization; resolve and enforce both under the active project policy before any future live wave.