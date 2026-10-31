"""Resolve existing project declarations without contacting any environment."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from .yamlio import load_yaml


def _base_url(value: str | None) -> str | None:
    if not value:
        return None
    parts = urlsplit(value)
    path = parts.path.rstrip("/")
    if path.endswith("/mcp"):
        path = path[:-4]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, "", "")).rstrip("/")


def load_trusted_context(repository_root: Path) -> dict:
    """Load only declared facts; all connector verification remains unverified."""
    root = Path(repository_root).resolve(strict=True)
    active = load_yaml(root / "active-project.yaml").get("active_project", {})
    manifest_path = (root / active.get("manifest", "")).resolve(strict=True)
    if not manifest_path.is_relative_to(root):
        raise ValueError("Active project manifest escapes repository")
    project = load_yaml(manifest_path)
    project_id = project.get("project", {}).get("id")
    if not active.get("id") or active.get("id") != project_id:
        raise ValueError("Active project ID does not match project manifest")

    mcp_path = root / ".vscode" / "mcp.json"
    mcp = json.loads(mcp_path.read_text(encoding="utf-8")) if mcp_path.is_file() else {"servers": {}}
    servers = mcp.get("servers", {})
    envs = project.get("environments", {})
    definitions = []
    for key, role, env_key, entity_key in (
        ("target", "TARGET", "target", "base_legal_entity"),
        ("reference", "REFERENCE", "reference", "default_legal_entity"),
        ("product_source", "SOURCE", "product_source", "legal_entity"),
    ):
        env = envs.get(env_key, {})
        server_id = env.get("mcp_server") or env.get("connector")
        if not server_id:
            if key == "target":
                # Target server is derived only when exactly one configured endpoint
                # matches the manifest-declared environment URL.
                expected = _base_url(env.get("environment_name"))
                matches = [sid for sid, config in servers.items()
                           if _base_url(config.get("url")) == expected]
                server_id = matches[0] if len(matches) == 1 else None
            else:
                server_id = None
        server_config = servers.get(server_id, {}) if server_id else {}
        configured_url = server_config.get("url")
        declared_url = env.get("environment_name") or env.get("environment_url")
        if declared_url is None:
            declared_url = _base_url(configured_url)
        aligned = bool(declared_url and configured_url and
                       _base_url(declared_url) == _base_url(configured_url))
        access = env.get("access_mode") or env.get("access")
        definitions.append({
            "connector_id": key,
            "server_identity": server_id,
            "environment_url": _base_url(declared_url) if declared_url else None,
            "environment_role": role,
            "legal_entities": [env[entity_key]] if env.get(entity_key) else [],
            "read_capability": {"declared": bool(server_config), "verified": False},
            # This records manifest access only, never execution authority.
            "write_capability": {"declared": access == "read_write", "verified": False},
            "verification": {"status": "NOT_VERIFIED", "evidence": [], "verified_at": None,
                             "configuration_fingerprint": None},
            "declaration_consistency": "ALIGNED" if aligned else "UNRESOLVED",
            "manifest_access_mode": access,
            "purpose": env.get("purpose"),
        })
    return {
        "project_id": project_id,
        "project_name": project.get("project", {}).get("name"),
        "manifest_path": manifest_path.relative_to(root).as_posix(),
        "connectors": definitions,
        "azure_devops": project.get("azure_devops", {}),
    }
