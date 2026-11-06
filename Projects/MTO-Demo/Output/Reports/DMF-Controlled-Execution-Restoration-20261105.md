# DMF controlled-execution restoration — 2026-11-05

## Authority and outcome

Explicit current human instruction authorizes framework-policy redesign for
Britt-Marie/SuperAgent controlled DMF waves to Standard/MTO1. It explicitly
prohibits importing now and building a replacement if recovery is possible.
Active selector and manifest identify MTO-Demo. Policy enabled conditionally;
transport recovery and test execution remain blocked. No remote authentication,
write-URL allocation, upload, import, source write or permission change performed.
No package, existing approval, scope or build-state execution flag was changed.

## Changed files

- `.github/policy/capability-action-registry.yaml`: replace the one DMF blanket
  NEVER_EXECUTE entry with narrow EXECUTE gates for non-destructive data packages.
  Preserve source-write and unrelated NEVER_EXECUTE restrictions and SHADOW mode.
- `Projects/MTO-Demo/project.yaml`: enable conditional DMF automatic execution;
  add exact Standard/MTO1 target, verified executor/wave/authentication/permission/
  package/preflight/history gates, external credential supply, one-submit,
  monitoring and reconciliation policy. Secure reference remains unresolved.
- `.github/copilot-instructions.md`: require the controlled contract and deny
  unresolved gates; no import authorized by policy enablement.
- `.github/orchestration/DMF_CONTROLLED_EXECUTION.md`: new policy contract (not a
  connector), including actual ZIP versus action hashes, approval provenance,
  secure runtime input, uncertain outcomes and partial-success handling.
- `.github/orchestration/PHASE3_CONTROLLED_EXECUTION_CONTRACT.md`: reference the
  DMF extension without claiming repository helpers implement transport gates.
- `.github/agents/solution-consultant.agent.md`: controlled executor handoff;
  no unrestricted consultant import authority or retired-script use.
- `Projects/MTO-Demo/Output/Reports/Execution-Runway-059/DMF-identity-arrival-runbook.md`:
  supersede current blanket-policy statements; preserve technical readiness gates.
- This report: inspection, changes and remaining restoration requirements.

Unchanged intentionally: `.vscode/mcp.json` (correct target, no new connector or
credentials), retired Package-Deployment skill/probe, Project Manager orchestration
boundary, historical queues/waves/approvals, scope and build state. Unrelated
pre-existing working-tree changes were retained. No Britt-Marie/SuperAgent agent
definition was located in inspected workspace/user customization surfaces; the
external host's policy loading/tool access is not verified. No personal agent
was silently modified; its historical Standard-Temp routing must not override
the exact manifest target if it is used for future execution.

## Does the previous mechanism still exist?

**Partially documented; standalone executable transport not recovered.**

The current retired directory and inspected Git baseline `77ddffb` and framework
commit `7b40da5` contain the skill and `Test-Connection.ps1`, not an uploader.
Retained Git filename history similarly found only that probe. The skill contains
the complete historical OAuth → writable blob URL → blob PUT → ImportFromPackage
→ status/errors code sample, and references a separate uploader not found locally.
The current Phase 3 code models preparation/approval/reconciliation and explicitly
does not call DMF. Historical reports establish OData writes/readback, not a proven
DMF package run with execution ID and reconciliation. This does not disprove that
an earlier external host installed a working importer. That host/platform
installation and any uninspected external/back-up history remain to be checked.

No new connector was built. Do not execute the legacy probe: it allocates a write
URL and uses a suspect `/api/data/` path, unlike the documented `/data/` endpoint.
The archived importer has unsafe company/overwrite defaults, file-based secrets,
signed-URL logging in an example, and no complete target reconciliation gate.
It is not a ready-to-reactivate certified implementation.

## Authentication expected and secure supply

Recovered historical names: `D365_TENANT_ID`, `D365_CLIENT_ID`,
`D365_CLIENT_SECRET`; nonsecret configuration includes `d365Environment`,
`legalEntityId` and data-project identifiers. Probe uses OAuth v2 client credentials
with target-resource `/.default`; archived import sample uses OAuth v1 resource.
Verify the recovered runtime's supported convention rather than mixing them.

The old file loader is not permitted under the new policy. The platform owner
must supply the new credential through an approved vault with runtime-only
resolution/injection. Put only a nonsecret vault reference in
`dmf_execution_policy.credentials.secure_reference` once the actual secure store
is chosen. Do not invent a reference. Client/tenant IDs are nonsecret identifiers;
the administrator must configure the new Client ID in D365 **System administration
→ Setup → Microsoft Entra applications**, mapped to the intended enabled service
user. Client secret/private key/token/SAS values belong only in the secure runtime,
never chat, files, YAML, MCP configuration, prompts, logs or evidence. No actual
new credential/identifier was requested, read or supplied in this change.

Existing MCP login does not prove a recoverable DMF API client or reusable OAuth
token. Authentication and the copied database's application/service-user mapping
remain unverified. Admin-managed mapping/permissions work is not delegated by
this policy change.

## Before a controlled test

1. Platform owner locate earlier host/runtime uploader and confirm its identity,
   version and secure-input contract; restore/adapt it rather than build a new
   connector. If not recoverable, obtain separate connector-build authorization.
2. Configure vault/runtime credential supply and nonsecret reference; verify new
   tenant/client/audience/expiry and intended D365 service-user mapping, enabled
   status, least-privilege entity duties and MTO1 access with read-only evidence.
3. Confirm exact current Standard host/company/connector and supported DMF API,
   authoritative history, status/errors and exact-key readback interfaces. Do not
   use mutating calls as discovery/connectivity probes.
4. Confirm host enforces the new contract; SHADOW YAML is not a technical barrier.
   Existing Phase 3 helpers do not validate live auth, ZIP bytes, approver identity
   or DMF submission lifecycle. Those checks are executor prerequisites.
5. Select an actually approved IN_SCOPE nontransactional wave. Existing candidates
   remain non-executable pending their own scope/action/profile/template/mapping/
   dependency/history gates; policy approval is not wave approval.
6. Certify actual ZIP and target mappings, inspect exact keys, refresh preflight
   (15 minutes at submission), resolve prior/in-flight history, and obtain a fresh
   verified-human approval binding actor/target/ZIP/business/mapping/preflight/
   eligible actions/counts. Supersede historical human-only executor restrictions
   explicitly if reusing those waves. No test approval is recorded here.
7. Only then submit once, retain intent and server execution ID, monitor terminal
   status/errors, read back exact records and reconcile counts/fields/references.
   Unknown submission never permits blind retry; partial outcomes retain success
   and require newly approved residual waves.

## Validation boundary

Editor diagnostics: no errors in the edited registry/manifest. Offline structural
and diff validation is performed separately; no artifact builders were run because
they can regenerate evidence. Their legacy substring assertions for
`automatic_execution: false` do not prove DMF is disabled (company-copy remains
false); they are not execution gates and must not substitute for the explicit
new manifest policy. Runtime enforcement/authentication/import tests have not run.

## Technical reference

Microsoft Learn, Data management package REST API:
https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/data-entities/data-management-api

Documentation supplies API guidance, not project or wave execution authority.