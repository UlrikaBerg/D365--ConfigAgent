"""CLI-friendly guided intake and conditional question selection."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .schema import validate_document

MISSION_CHOICES = {
    "1": "configure_environment",
    "2": "azure_devops",
    "3": "demo_data",
    "4": "company_copy",
    "5": "compare_environments",
    "7": "something_else",
    "8": "resume",
}
ALL_MISSIONS = ["configure_environment", "azure_devops", "demo_data", "company_copy", "compare_environments"]
MISSION_LABELS = {
    "configure_environment": "Configure an empty or partially configured environment",
    "azure_devops": "Connect to Azure DevOps",
    "demo_data": "Create or update demo data",
    "company_copy": "Copy a company with controlled transformations",
    "compare_environments": "Compare environments and identify or remediate approved gaps",
    "something_else": "Something else",
}


@dataclass(frozen=True)
class Question:
    key: str
    prompt: str
    required: bool = True
    choices: tuple[str, ...] = ()


def parse_selection(raw: str) -> list[str]:
    tokens = [part.strip() for part in raw.replace(";", ",").split(",") if part.strip()]
    if "6" in tokens and len(tokens) != 1:
        raise ValueError("All of the above is a standalone mission selection")
    if "6" in tokens:
        return ALL_MISSIONS.copy()
    if not tokens:
        raise ValueError("Select at least one mission option")
    if "8" in tokens and len(tokens) != 1:
        raise ValueError("Resume existing mission must be selected by itself")
    if "7" in tokens and len(tokens) != 1:
        raise ValueError("Something else is a free-text alternative; select it by itself")
    if len(set(tokens)) != len(tokens):
        raise ValueError("Duplicate mission selection")
    invalid = [token for token in tokens if token not in MISSION_CHOICES]
    if invalid:
        raise ValueError(f"Unknown mission selection: {', '.join(invalid)}")
    selections = [MISSION_CHOICES[token] for token in tokens]
    return selections


def _context_connector(context: dict | None, connector_id: str) -> dict | None:
    if not context:
        return None
    for connector in context.get("connectors", []):
        if connector.get("connector_id") == connector_id:
            return connector
    return None


def conditional_questions(selected: list[str], answers: dict | None = None,
                          trusted_context: dict | None = None) -> list[Question]:
    """Return only questions relevant to selected missions and unresolved inputs."""
    answers = answers or {}
    questions: list[Question] = []
    if not (trusted_context or {}).get("project_id"):
        questions.append(Question("project_id", "Active project ID?"))
    target_needed = bool(set(selected) & {"configure_environment", "demo_data", "company_copy", "compare_environments"})
    if target_needed:
        if not _context_connector(trusted_context, "target"):
            questions.extend([
                Question("target_environment_url", "Target environment URL?"),
                Question("target_server_identity", "Target connector/server identity?"),
                Question("target_legal_entities", "Target legal entity/entities (comma-separated)?"),
            ])
        questions.extend([
            Question("target_state", "Target state: empty, partial, or mature?", choices=("empty", "partial", "mature")),
            Question("target_access_request", "Requested boundary: read-only or request write authorization?", choices=("read_only", "request_write_authorization")),
            Question("approval_requirements", "What approvals are required? Enter none if not applicable."),
        ])

    source_relevant = bool(set(selected) & {"configure_environment", "company_copy", "compare_environments"})
    if source_relevant:
        questions.append(Question("source_needed", "Is a source/reference needed for this mission?", choices=("yes", "no")))
        source_needed = answers.get("source_needed", "").lower()
        if source_needed in {"yes", "y"}:
            questions.append(Question("source_type", "Source type: connector, files, approved_design, or combination?",
                                      choices=("connector", "files", "approved_design", "combination")))
            source_type = answers.get("source_type", "").lower()
            available_sources = [c.get("connector_id") for c in (trusted_context or {}).get("connectors", [])
                                 if c.get("environment_role") in {"SOURCE", "REFERENCE"}]
            if source_type in {"connector", "combination"} and available_sources and not answers.get("source_connector_id"):
                questions.append(Question("source_connector_id", "Select a declared source/reference connector: " + ", ".join(available_sources)))
            if source_type in {"connector", "combination"} and not _context_connector(trusted_context, "reference"):
                questions.extend([
                    Question("source_environment_url", "Source/reference environment URL?"),
                    Question("source_server_identity", "Source/reference connector/server identity?"),
                    Question("source_legal_entities", "Source legal entity/entities?"),
                ])
            if source_type in {"files", "combination"}:
                questions.append(Question("source_files", "Source file/folder/SharePoint/OneDrive URI(s)?"))
            if source_type in {"approved_design", "combination"}:
                questions.append(Question("approved_design_reference", "Approved design reference?"))
            if source_type:
                questions.append(Question("source_read_only", "Must the source remain read-only?", choices=("yes", "no")))

    if "azure_devops" in selected:
        ado = (trusted_context or {}).get("azure_devops", {})
        if not ado.get("organization_url"):
            questions.append(Question("ado_organization_url", "Azure DevOps organization URL?"))
        if not ado.get("project"):
            questions.append(Question("ado_project", "Azure DevOps project?"))
        questions.extend([
            Question("ado_area_path", "Area Path, if applicable?", required=False),
            Question("ado_existing_bpc", "Existing BPC reference or location?", required=False),
            Question("ado_existing_deliverables", "Existing Configuration deliverables/query/file?", required=False),
            Question("ado_scope_source", "Existing scope source (fields/query/file)?", required=False),
            Question("ado_permitted_actions", "Permitted DevOps actions?"),
            Question("process_customization", "Is ADO process customization required?", choices=("yes", "no")),
        ])
        if answers.get("process_customization", "no").lower() in {"yes", "y"}:
            questions.append(Question("ado_permission_preflight", "Permission preflight result/reference?"))

    questions.append(Question("scope_sources", "Scope authority source(s): discovery file, BPC, ADO, SOW, approved design, direct Finanstant decision, or combination?"))
    questions.append(Question("scope_reference", "Scope reference(s), or UNRESOLVED?"))
    questions.append(Question("scope_approval", "Is this scope source explicitly approved by the authorized owner?", choices=("approved", "unresolved")))

    if set(selected) & {"demo_data", "company_copy"}:
        questions.append(Question("data_copy_mode", "Data intent?", choices=("as-is", "structure-only", "selected", "transform", "localize", "anonymize", "Swedishify", "synthetic", "none")))
        mode = answers.get("data_copy_mode", "").lower().replace("-", "_")
        if mode in {"selected", "transform", "localize", "anonymize", "swedishify", "synthetic"}:
            questions.append(Question("data_recipe", "Selected data/transform/localization recipe and source lineage?"))
        questions.extend([
            Question("data_included_domains", "Included data domains? Enter none if not applicable."),
            Question("data_excluded_domains", "Excluded domains and transaction exclusions?"),
        ])

    questions.extend([
        Question("agent_may_derive", "Which decisions may workers derive from approved evidence?"),
        Question("agent_may_recommend", "Which decisions may workers recommend?"),
        Question("human_approval_required", "Which decisions require explicit human approval?"),
        Question("destructive_policy", "Destructive-change policy: prohibited or explicit approval?", choices=("prohibited", "explicit_approval")),
        Question("collision_policy", "Collision policy: stop on conflict, skip identical, or approved replace only?", choices=("stop_on_conflict", "skip_identical", "approved_replace_only")),
        Question("manual_effort", "Estimated expert-manual effort (number or UNRESOLVED)?"),
        Question("automated_effort", "Estimated automated effort (number or UNRESOLVED)?"),
        Question("human_effort", "Estimated user-intervention effort (number or UNRESOLVED)?"),
        Question("efficiency_threshold", "Approved automation materiality multiplier, or UNRESOLVED?"),
    ])
    return questions


def collect_intake(input_fn: Callable[[str], str] = input,
                   output_fn: Callable[[str], None] = print,
                   trusted_context: dict | None = None) -> dict:
    output_fn("Hi! In which areas can I help you?")
    for number, label in (("1", MISSION_LABELS["configure_environment"]),
                          ("2", MISSION_LABELS["azure_devops"]),
                          ("3", MISSION_LABELS["demo_data"]),
                          ("4", MISSION_LABELS["company_copy"]),
                          ("5", MISSION_LABELS["compare_environments"]),
                          ("6", "All of the above"),
                          ("7", MISSION_LABELS["something_else"]),
                          ("8", "Resume an existing mission")):
        output_fn(f"{number}. {label}")
    selected = parse_selection(input_fn("Select one or more options (comma-separated): "))
    if selected == ["resume"]:
        return {"selected_missions": selected, "resume_mission_id": input_fn("Mission ID to resume: ").strip(), "answers": {}, "free_text": None}

    answers: dict[str, str] = {}
    if "something_else" in selected:
        answers["something_else_description"] = input_fn("Describe the mission outcome: ").strip()
    questions = conditional_questions(selected, answers, trusted_context)
    asked: set[str] = set()
    while True:
        pending = [q for q in questions if q.key not in asked]
        if not pending:
            break
        question = pending[0]
        prompt = question.prompt
        if question.choices:
            prompt += " [" + "/".join(question.choices) + "]"
        answer = input_fn(prompt + (" " if question.required else " (optional) "))
        answer = answer.strip()
        if question.required and not answer:
            answer = "UNRESOLVED"
        if answer or question.required:
            answers[question.key] = answer
        asked.add(question.key)
        # Re-evaluate only for branches whose prior answer controls follow-up.
        questions = conditional_questions(selected, answers, trusted_context)

    intake = {"selected_missions": selected, "free_text": answers.get("something_else_description"), "answers": answers}
    validate_document("intake", intake)
    return intake
