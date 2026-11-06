# Controlled DMF execution — Britt-Marie / SuperAgent

## Authority and boundary

Framework redesign authorized by the human instruction of 2026-11-05. This
contract replaces the blanket DMF data-import prohibition, not source-write,
destructive-action, software-deployment, company-copy or transaction restrictions.
Resolve active project, scope, manifest, registry, approved profile and phase.
Only the manifest-authorized, identity-verified executor may submit. Consultant
and Project Manager roles may prepare or hand off; handoff is not authorization.
Historical human-only wave instructions and approvals remain unchanged until an
explicit fresh execution approval supersedes their executor boundary.

The registry remains SHADOW. These are policy gates, not implemented transport
enforcement. A host unable to enforce them must stop. Repository Phase 3 helpers
do not call DMF, verify credentials, authenticate approval provenance, or hash ZIP
bytes on behalf of an executor. Do not claim the transport is restored from a
policy change or from an existing MCP login.

## Pre-submission: every gate must pass

1. Match the exact manifest target host, HTTPS audience, connector, role and
   legal entity. For MTO-Demo: Standard,
   `https://fment-standard.operations.eu.dynamics.com/`, MTO1. Reject redirects,
   historical Standard-Temp identities, CMP and Product Source destinations.
   Verify company context before any write, including company-specific/global
   entity scope. Reference/source environments are always read-only.
2. Verify exact `IN_SCOPE` work, separate action authorization, enabled capability
   and allowed phase, approved source permission/data profile, and dependencies.
   Policy activation, business-design approval and workbook decisions do not
   authorize an import. Existing execution_authorization false stays false.
3. Recover and verify the previous platform/runtime transport first. Do not build
   a replacement connector without separate human authorization. Historical
   samples and the retired Test-Connection probe are not a certified importer.
   Discovery uses read-only metadata/history; never allocate a write URL or
   create a job merely to prove connectivity.
4. In a platform-owned runtime verify OAuth issuer/tenant/application, target
   audience and expiry without emitting tokens. Obtain administrator evidence
   that the new client ID maps to the intended enabled D365 service user, with
   entity-specific DMF privileges and MTO1 organizational access. Token validity
   alone is insufficient. No autonomous security elevation or app mapping.
5. Validate the actual ZIP bytes, manifest, source-to-staging mappings, entity
   names/versions, sequencing, required/default fields, counts and references
   against target evidence. Bind ZIP SHA-256 separately from business-content
   and mapping-certification digests. Action-document hashes are not ZIP hashes.
6. Read exact natural keys. Identical governed fields are NO CHANGE; absent
   creates and expected-before-matched updates alone are eligible. Conflicts or
   unverifiable keys stop. Preflight must be fresh at submission (15 minutes for
   MTO-Demo); retain that evidence for long-running jobs.
7. Check authoritative prior/in-flight history by wave/content/package/target
   and submission correlation. Unknown or pending outcomes block new submission.
   Existing known execution IDs must be monitored/reconciled, not resubmitted.
8. Obtain one verified-human execution approval bound to the exact immutable
   wave, ZIP/business/mapping/preflight digests, target identity/company,
   executor/action, exact eligible action IDs and expected counts. Any material
   binding change invalidates approval. Secure-store reference and monitoring/
   reconciliation facilities must be available before approval is consumed.

## Secure authentication input

The recovered historical client-secret code expects `D365_TENANT_ID`,
`D365_CLIENT_ID`, and `D365_CLIENT_SECRET`; it loads a legacy credential file.
That file-based supply is NOT permitted under this contract. A platform operator
must store the new credential in an approved vault and configure the recovered
runtime to resolve it in memory (or process-scoped injection without shell
history/logging). The new client ID also belongs in the administrator-managed
D365 Microsoft Entra applications mapping. Client ID/tenant IDs are identifiers,
not secrets; no actual new identifiers have been supplied or configured here.

Store only a nonsecret vault reference/owner and sanitized pass/fail evidence in
project policy. Never store client secrets, bearer/refresh tokens, private keys or
signed SAS URLs in tracked/untracked repository files, prompts, chat, YAML,
MCP configuration, logs, execution results or evidence. Redact authorization
headers, signed query strings and sensitive error payloads BEFORE persistence.
If the recovered runtime only accepts credential files, secure input adaptation
is required; it is not permission to reactivate legacy scripts.

## Submit once, monitor, read back, reconcile

- Record a secret-free append-only submission intent/correlation before network
  submission, bound to the approval and digests. Submit only the approved wave
  through the verified supported package API; persist the returned server
  execution ID before further work. Do not invent a server ID from a wave ID.
- The upload URL is credential-bearing: resolve/use it only in memory. Package
  import parameters, including overwrite/composite handling, must be verified
  against the supported API; overwrite=false is not insert-only protection.
- An uncertain upload/import response, timeout or ledger-write failure means
  STOP/UNKNOWN, not automatic failure or permission to resend. Reconcile intent,
  authoritative job history and exact keys. No blind retry or tool/identity swap.
- Bounded monitoring of a known execution ID is allowed and is not a retry of
  submission. Record terminal status, staging/target counts and entity/row
  errors. Pending/unknown/timeout is not completion. Do not parallelize package
  submissions without separately certified supported concurrency.
- Read back every approved natural key and governed field, references and
  Unicode; reconcile unique-key coverage, successful writes, exact no-change
  rows, rejected rows and mismatches. HTTP/staging/Succeeded alone is not proof.
- Preserve partial successes and original intent/execution/approval evidence.
  Inspect all attempted keys before proposing a residual package; residual
  submission needs fresh preflight and a new exact-wave approval. No rollback
  deletes, blanket overwrite or destructive recovery.
- Persist sanitized evidence under manifest-defined logs/evidence/exceptions
  paths. Close the wave only after monitoring and reconciliation pass.

## Current restoration status

No standalone previous importer was found in the current tree or inspected
baseline/framework Git trees. Only an archived full workflow/code sample and
an authentication/write-URL probe remain. The host/platform installation may
still contain the earlier executor; this has not been verified. No connector,
credential, service-user mapping, execution approval or import is created by this
change. Recover that runtime and certify its gates before any controlled test.