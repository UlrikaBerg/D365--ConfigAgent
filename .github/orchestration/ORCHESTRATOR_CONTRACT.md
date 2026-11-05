# Super Agent Orchestrator — Phase 1 and Connector-Wave Contracts

Phase 1 is a repository-based, fixture/local-only, read-only MVP. It does not call MCP, Azure DevOps, D365, CMP, or other networks. It never writes target configuration. A connector declaration or the project's `read_write` setting is not write authorization.

Connector-wave planning and result-import contracts are implemented separately from the Phase 1 fixture scheduler. They do not provide an MCP client or repository-to-host bridge. Live execution is permitted only through the active Super Agent host after project authorization, identity verification, and the human connector gate; the repository accepts one bounded wave result package, never individual worker reports. See `HOST_CONNECTOR_WAVE_CONTRACT.md`.

## Intake and persistence

The CLI renders the mission choices in `mto_orchestrator.intake`. Conditional questions are chosen by mission; trusted active-project declarations can prefill known project, target, connector, and ADO context, but their verification status remains `NOT_VERIFIED`. Missing identity/scope values remain explicitly unresolved. Structurally valid drafts may be persisted; unresolved scope or identity prevents runnable work.

Mission manifests are schema-validated before atomic YAML persistence. Orchestration state and worker results are also schema-validated and atomically persisted after material transitions. Credentials and secrets are prohibited.

## Connector identity

Declarations bind connector ID, configured server identity, URL, role, legal entities, read/write declarations, verification evidence and status. Phase 1 supplies deterministic fake verifiers only. They are labeled `FIXTURE`, cannot verify read/write capabilities, and cannot authorize cross-environment movement. A future live verifier must bind configured endpoint, observed environment, legal entity, role, and permission evidence independently.

## Workers and scheduling

Phase 1 executes only local fixture/read-only workers. Dependency graphs are validated for unknown nodes and cycles. Independent workers run concurrently; dependent workers wait. A failure is isolated to its lane. Completed worker result files are immutable per attempt. Retries are limited to configured transient failures. No worker may enter `EXECUTING`.

The MTO demo uses a local, fixture-only migration summary. Its target identity observations are synthetic fixture values, not a live MTO1 verification. The local ADO summary worker does not call Azure DevOps.

## Decisions and efficiency

Results use the seven contract classifications in `schemas/worker-result.schema.yaml`. Decision records are deduplicated by capability and explicit decision key. At most five are surfaced per checkpoint; deferred details remain persisted. Efficiency requires explicit worker estimates and a threshold; missing estimates are `UNRESOLVED`, not guessed. Work over the configured threshold is parked as `AUTOMATION NOT ECONOMIC` while independent work can continue.

## Resume and lifecycle

Mission state is stored independently from chat. Resume validates schemas, compares connector declaration fingerprints, marks changed identity evidence stale, preserves completed result references, and schedules only unfinished work. Pause preserves queued work; cancel marks queued work cancelled and retains completed evidence. Phase 1 has no write rollback requirement because writes are not implemented.

Mission lifecycle: `DRAFT`, `ACTIVE`, `PAUSED`, `COMPLETE`, `FAILED`, `CANCELLED`. Worker lifecycle and the detailed result classifications are persisted separately.

## CLI

From the repository root:

- `python -m mto_orchestrator new`
- `python -m mto_orchestrator validate <mission-id>`
- `python -m mto_orchestrator run <mission-id>`
- `python -m mto_orchestrator cockpit <mission-id>`
- `python -m mto_orchestrator list`
- `python -m mto_orchestrator resume <mission-id>`
- `python -m mto_orchestrator pause <mission-id>`
- `python -m mto_orchestrator cancel <mission-id>`
- `python -m mto_orchestrator resolve-decision <mission-id> <decision-id> --status answered|deferred --response "..." --recorded-by "..."`
- `python -m mto_orchestrator demo`
- `python -m mto_orchestrator demo-efficiency`

Decision responses are persisted for read-only continuation. The CLI's `recorded_by` text is not authenticated, so the resulting event is explicitly marked unverified and is never an execution approval.

Override the local mission store with `--store <path>` before the command. Demo output is isolated under `.orchestrator/demo-run/`; ordinary local missions are under `.orchestrator/missions/`.

## Phase 1 exclusions

No live module workers, ADO synchronization, target writes, governance runtime, destructive operation, or module discovery in Phase 1. Phase 3 has separate package/preflight/approval/result validators in `mto_orchestrator.phase3_execution` and the `PHASE3_CONTROLLED_EXECUTION_CONTRACT.md`; these are repository-side contract/persistence helpers only and do not call MCP, D365, DMF, or UX. Phase 3 still requires a separately verified host executor and active-project authorization; these helpers do not establish or grant either.

## Connector-wave CLI boundary

- `python -m mto_orchestrator plan-waves <mission-id>` groups dependency-ready workers by declared connector/environment/legal-entity identity and persists one pending action per wave.
- `python -m mto_orchestrator continue <mission-id>` consumes host-produced `session-identity.yaml` evidence (or `--identity-evidence <path>`), verifies it, and writes one complete worker-batch handoff. It does not run the batch.
- `python -m mto_orchestrator import-wave-result <mission-id> <package.yaml>` validates and checkpoints one complete host-produced wave result package; writes/actions must remain zero.
- Cockpit renders one next connector action and connector-switch/economics metrics. Connector-independent local activity remains outside a waiting connector wave.

The host integration must automatically provide identity evidence, execute the entire prepared batch, and persist the complete package. If that path is unavailable, live Phase 2 is blocked; do not ask users to launch workers or transfer per-worker results.
