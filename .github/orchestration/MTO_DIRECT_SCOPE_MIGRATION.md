# MTO-Demo direct capability-scope migration

MTO-Demo is an explicit project exception: the approved MTO capability boundary was decided directly by the Finanstant and no discovery scope file exists. The reusable process default is unchanged: discovery evidence → proposed scope → human approval.

The durable, versioned orchestration catalogue is `mto_orchestrator/fixtures/mto_production_capability_scope.yaml`. It records the MTO-specific IN/LATER capability set and retains the existing OUT product boundaries, direct decision authority, workforce boundary, optional-scenario rule, capability-level dependencies, target-read feasibility, connector role, entity, reference escalation role, priority class, completion pointer, and parallelism group. It is a project-specific accepted-scope source, not a generic default or an inference from module availability.

The active mission manifest points to this catalogue using `scope.capability_catalogue_reference` while preserving canonical `scope.authority: HUMAN`. Separate metadata records `scope_authority: Finanstant direct decision`, the MTO-Demo project exception, and the reusable future default. The production preview reads this reference and the existing durable worker/result state; it does not create workers, alter the mission state, inspect a live environment, or authorize writes.

`NOT_ESTABLISHED` dependency/read-feasibility metadata preserves uncertainty. It does not change `IN` to `OUT`, grant execution authority, assert that configuration is missing, or by itself permit a live worker in a TARGET wave. The planner reports such capabilities with explicit reasons. The persisted category decision blocks only the explicitly dependent catalogue/product-master capability chain; unrelated approved capabilities remain independently classifiable once bounded target-read feasibility is established.

The GL entry is an explicit completed/non-schedulable catalogue record retaining the local MTO Phase 1 fixture summary: 70 deliverables (66 IN, 4 LATER), six validated Block A items, zero D365 configuration changes required, and two non-blocking evidence gaps. It is not a request to repeat GL assessment.
