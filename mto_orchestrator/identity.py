"""Connector identity records and fixture-only verifier interface."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from typing import Protocol
from urllib.parse import urlsplit, urlunsplit


class ConnectorVerifier(Protocol):
    def verify(self, declared: dict, observed: dict) -> dict: ...


def _fingerprint(value: dict) -> str:
    body = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def _normalize_environment_url(value: str | None) -> str | None:
    if not value:
        return None
    parts = urlsplit(value)
    path = parts.path.rstrip("/")
    if path.endswith("/mcp"):
        path = path[:-4]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, "", "")).rstrip("/")


class FixtureConnectorVerifier:
    """Deterministic test/demo verifier; never contacts an MCP or network."""
    def verify(self, declared: dict, observed: dict) -> dict:
        fields = ("server_identity", "environment_role")
        mismatches = [field for field in fields if declared.get(field) != observed.get(field)]
        if _normalize_environment_url(declared.get("environment_url")) != _normalize_environment_url(observed.get("environment_url")):
            mismatches.append("environment_url")
        expected_entities = set(declared.get("legal_entities", []))
        observed_entities = set(observed.get("legal_entities", []))
        if not expected_entities or not observed_entities or not expected_entities.issubset(observed_entities):
            mismatches.append("legal_entities")
        verified = not mismatches
        evidence = [{"kind": "fixture_observation", "fields": sorted(observed.keys()), "fixture_only": True}]
        if mismatches:
            evidence.append({"kind": "mismatch", "fields": mismatches, "fixture_only": True})
        return {
            "status": "VERIFIED" if verified else "FAILED",
            "evidence": evidence,
            "verified_at": datetime.now(timezone.utc).isoformat(),
            "configuration_fingerprint": _fingerprint({"declared": declared, "observed": observed}),
            "fixture_only": True,
        }


def record_verification(manifest: dict, connector_id: str, observed: dict,
                        verifier: ConnectorVerifier) -> dict:
    connector = next((item for item in manifest.get("connectors", [])
                      if item.get("connector_id") == connector_id), None)
    if connector is None:
        raise KeyError(f"Unknown connector: {connector_id}")
    result = verifier.verify(connector, observed)
    connector["verification"] = {key: result[key] for key in
                                  ("status", "evidence", "verified_at", "configuration_fingerprint")}
    connector["verification"]["mode"] = "FIXTURE" if result.get("fixture_only") else "LIVE"
    connector["read_capability"]["verified"] = (result["status"] == "VERIFIED" and
                                                 not result.get("fixture_only") and
                                                 connector["read_capability"].get("declared", False))
    # This Phase 1 verifier never verifies write permissions.
    connector["write_capability"]["verified"] = False
    return result


def can_move_between(source: dict, target: dict) -> tuple[bool, str]:
    """Require independent source and target identity verification."""
    if source.get("environment_role") not in {"SOURCE", "REFERENCE"}:
        return False, "source connector role is not SOURCE or REFERENCE"
    if target.get("environment_role") != "TARGET":
        return False, "target connector role is not TARGET"
    for label, connector in (("source", source), ("target", target)):
        if connector.get("verification", {}).get("status") != "VERIFIED":
            return False, f"{label} connector is not independently VERIFIED"
        if connector.get("verification", {}).get("mode") == "FIXTURE":
            return False, f"{label} connector verification is fixture-only"
        if not connector.get("legal_entities"):
            return False, f"{label} legal entity is unresolved"
    return True, "source and target identities independently verified"
