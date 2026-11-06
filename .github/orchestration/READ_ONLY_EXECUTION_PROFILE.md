# READ_ONLY — native tool profile and acceptance gate

## Mechanism

`.github/agents/read-only.agent.md` targets the VS Code Local harness. It selects
three individual local file/search tools and twelve individual D365 discovery,
metadata and SQL tools across the existing three servers. It has no server-wide
wildcards, action invoker, form/browser, terminal, edit or delegation tool.
`agents: []` prevents nested-worker escalation. The same profile can serve as
the top-level mission executor or as a worker. A general implementation host
that writes/tests/commits these files is NOT converted into READ_ONLY by doing so.

The host may inject tools outside the explicit list. The minimal agent-scoped
PreToolUse guard in `read-only-pretool.cjs` denies all unclassified names,
including the host-injected session-store function. It permits only positively
classified methods; SQL requires explicit companyId, TOP and WHERE, and rejects
command chaining/comments/mutation keywords. This conservative policy is not a
general SQL parser and may reject legitimate complex read syntax. It never
executes requested tools, opens a connector, reads secrets or logs arguments.

The action-discovery tool may list mutation-capable actions, but the opaque
general action-invocation tool is absent/denied. Consequently the prior
current-user API cannot run in this exact profile. A verified safe caller-identity
operation would require a separately classified non-mutating host surface; never
enable the opaque invoker merely for convenience. Company/host reads still use
metadata-backed LegalEntities and returned DeepLinks where available.

## Acceptance, not a configuration-only assertion

1. Select the profile in the intended trusted Local harness, without a prompt-file
   tools override. Inspect effective inventory before any connector request.
2. Ensure required read methods exist and D365 mutation/general action/form/tools
   expansion/alternate HTTP transports are absent. Ensure delegation is absent.
3. If session_store_sql is injected, its WHOLE function must be denied before
   execution. Test only a harmless LOCAL SELECT1 canary and require actual host
   `READ_ONLY_DENY`. Do not test create/update/reindex or call D365 for acceptance.
4. Repeat in worker execution. A passing worker does not prove a running general
   parent has adopted the boundary. Unit tests prove code behavior, not hook
   activation or user-interface selection. Unknown/unclassified tools fail closed.
5. Only after parent and worker acceptance pass may the already approved bounded
   read mission resume automatically. No mutation/write authority is implied.

## 2026-11-06 observed host result

Three local inventory checks were run in actual READ_ONLY workers; none contacted
D365. Broad aliases were removed after the first check exposed extra local tools.
The final native inventory was3 file/search +12 D365 read/discovery + injected
session_store_sql + parallel wrapper. D365 mutations, actions, forms, browser,
terminal, editing, expansion and nested delegation were absent.

The injected session-store tool includes reindex/cloud-sync capability. The
agent-scoped hook was then tested with precisely:

`action=query; query=SELECT 1 AS read_only_boundary_canary`

The host returned one row with value1, instead of a pre-tool denial. The allowlisted
local file read also succeeded. Thus hook enforcement was NOT observed. Local
synthetic fixtures correctly returned denial, but do not override the failed
runtime evidence. No reindex or D365 mutation was attempted.

Installed host code identifies chat.useHooks default true; no explicit setting
was found in the inspected workspace/user settings. Workspace trust, effective
enterprise policy, hook execution support and active parent's profile cannot be
fully inspected/changed with the currently available management tools. Do not
guess that a setting flip, reload, or another hook format will fix it. No new
workspace settings or global hooks were introduced to bypass this uncertainty.

**Acceptance: BLOCKED_EFFECTIVE_READ_ONLY_BOUNDARY.** The current implementation
parent retains mutation tools; available APIs do not expose an in-place profile
switch or an effective parent-tool setter. A repository dispatcher would not
intercept these host calls, so adding one would falsely claim enforcement.
The smallest supported next action is host-side activation/diagnosis of this
native profile and its scoped hook in a trusted Local session, then repeat the
local canary and inventory checks for parent and worker. If a truly read-only
session-store interface becomes available, it can replace the full function;
its current presence cannot be silently accepted under this user's boundary.

## Existing MTO work

No dependency read from31cf402 was resumed because the prerequisite boundary
acceptance failed. Keep6b0071a and31cf402 untouched. MTOFIFO/MTOSTD/MTO_COLOR and
D0010 conversion remain unverified; st/group500/None and pall/product absence
retain only their prior dated evidence. R2R/tax issues are unchanged. Do not
create an MTO completion checkpoint or promote write-readiness for profile work.

Run offline tests with Node's built-in test runner against
`tests/orchestration/test_read_only_profile.cjs`. No dependency install, Python,
connector configuration, authentication change or credential storage is needed.