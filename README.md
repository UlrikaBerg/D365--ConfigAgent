# D365 Configuration Agent Instructions

This repository is used to generate and execute Dynamics 365 Finance and Supply Chain implementation plans using prompts and specialized agents.

## 1. First-Time Setup After Install

### Step 1: Configure the Dynamics 365 MCP server URL

Update `.vscode/mcp.json` so the Dynamics 365 MCP server points to your environment URL.

Example shape:

```json
{
  "servers": {
    "dynamics365": {
      "url": "https://your-org.sandbox.operations.dynamics.com/mcp"
    }
  }
}
```

Use your actual tenant URL. Do not leave sample URLs in place.

### Step 2: Enable MCP support in Dynamics 365

In Dynamics 365, search for `MCP` and enable the Copilot/Chat MCP feature flag required in your environment.


## 2. Working Folders

- `Transcripts/`: discovery input files (meeting transcripts, notes)
- `Processes/`: generated process implementation markdown workbooks
- `Output/`: generated deliverables (readiness reports, logs, summaries, dashboards)
- `Sample/`: reference examples only

## 3. Main Workflow

### Step 1: Generate the process workbook

Run the prompt named `Process Markdown`.

- With transcript: provide a transcript in `Transcripts/` and run the prompt to extract requirements.
- Without transcript: run the same prompt and fill the process workbook manually.

Output target:
- `Processes/Implement_<Process>.template.md`

### Step 2: Review and adjust the workbook

Open the generated process file in `Processes/` and make any needed business or configuration adjustments before implementation starts.

### Step 3: Switch to Project Manager agent

After the process workbook is ready, switch to `Project Manager` agent.

The Project Manager agent orchestrates execution by delegating to supporting agents, including:
- `Solution Architect`
- `Solution Consultant`

These agents validate readiness and implement the configuration plan based on the approved process workbook.

## 4. Practical Notes

- The project manager agent will create an html dashboard that it will update throughout the process to monitor progress.
- Always verify legal entity context before any configuration activity.
- Use `Output/` as the active destination for generated deliverables.
- Data import execution remains manual outside agent automation; agents prepare configuration and data-load readiness.

## 5. Phase 1 mission orchestrator (local/read-only MVP)

The repository includes a CLI for guided intake, validated mission persistence, local worker scheduling, resume, and a capability-level cockpit. It does not call live MCP or Azure DevOps services and cannot write D365 configuration.

From the repository root:

- `python -m mto_orchestrator new` — guided mission intake and draft persistence
- `python -m mto_orchestrator validate <mission-id>` — schema and readiness validation
- `python -m mto_orchestrator run <mission-id>` — local read-only worker lanes only
- `python -m mto_orchestrator cockpit <mission-id>` — render cockpit
- `python -m mto_orchestrator list` — list saved local missions
- `python -m mto_orchestrator resume <mission-id>` — resume unfinished workers
- `python -m mto_orchestrator pause <mission-id>` — preserve state for later resume
- `python -m mto_orchestrator cancel <mission-id>` — cancel queued work and preserve completed evidence
- `python -m mto_orchestrator resolve-decision <mission-id> <decision-id> --status answered --response "..." --recorded-by "..."` — record a local read-only decision response; not an authenticated execution approval
- `python -m mto_orchestrator demo` — run the MTO migration-summary fixture demonstration; no live system access
- `python -m mto_orchestrator demo-efficiency` — demonstrate the `AUTOMATION NOT ECONOMIC` stop using a local fixture

Local mission and demonstration state is stored under the ignored `.orchestrator/` directory. See `.github/orchestration/ORCHESTRATOR_CONTRACT.md`. Phase 1 connector checks are stubs and are explicitly fixture-only; they do not prove live environment identity or authorize execution.

## Connector-wave handoff (Phase 2 contract)

The CLI can group explicitly defined dependency-ready workers into durable connector waves, render one cockpit activation action, verify host-produced connector identity evidence on `continue`, and import one complete read-only result package:

- `python -m mto_orchestrator plan-waves <mission-id>`
- `python -m mto_orchestrator continue <mission-id>`
- `python -m mto_orchestrator import-wave-result <mission-id> <package.yaml>`

This repository still cannot invoke MCP or automatically persist results from the Super Agent host. The handoff/import contracts are not evidence of live execution; the host must execute the entire batch and persist one package. If host-side persistence is unavailable, live Phase 2 remains blocked. See `.github/orchestration/HOST_CONNECTOR_WAVE_CONTRACT.md`.
