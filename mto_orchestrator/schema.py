"""Small validator for the repository-owned YAML schema subset."""
from __future__ import annotations

from pathlib import Path
from functools import lru_cache
from typing import Any

from .yamlio import load_yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / ".github" / "orchestration" / "schemas"


class SchemaValidationError(ValueError):
    pass


def _type_ok(value: Any, expected: str) -> bool:
    if expected == "null":
        return value is None
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return False


def _validate(value: Any, spec: dict, path: str, errors: list[str]) -> None:
    expected = spec.get("type")
    if expected is not None:
        alternatives = expected if isinstance(expected, list) else [expected]
        if not any(_type_ok(value, str(kind)) for kind in alternatives):
            errors.append(f"{path}: expected {' or '.join(alternatives)}")
            return

    if "enum" in spec and value not in spec["enum"]:
        errors.append(f"{path}: value {value!r} is not in the allowed set")
    if isinstance(value, str):
        if len(value) < spec.get("min_length", 0):
            errors.append(f"{path}: must contain at least {spec['min_length']} characters")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in spec and value < spec["minimum"]:
            errors.append(f"{path}: must be at least {spec['minimum']}")
        if "maximum" in spec and value > spec["maximum"]:
            errors.append(f"{path}: must be at most {spec['maximum']}")
    if isinstance(value, list):
        if len(value) < spec.get("min_items", 0):
            errors.append(f"{path}: requires at least {spec['min_items']} item(s)")
        item_spec = spec.get("items")
        if isinstance(item_spec, dict):
            for index, item in enumerate(value):
                _validate(item, item_spec, f"{path}[{index}]", errors)
    if isinstance(value, dict):
        for key in spec.get("required", []):
            if key not in value:
                errors.append(f"{path}.{key}: required field is missing")
        properties = spec.get("properties", {})
        for key, child in properties.items():
            if key in value:
                _validate(value[key], child, f"{path}.{key}", errors)
        if spec.get("additional_properties") is False:
            for key in value.keys() - properties.keys():
                errors.append(f"{path}.{key}: additional property is not allowed")


@lru_cache(maxsize=32)
def load_schema(name: str) -> dict:
    path = SCHEMA_DIR / f"{name}.schema.yaml"
    doc = load_yaml(path)
    if doc.get("schema_version") != 1 or not isinstance(doc.get("root"), dict):
        raise SchemaValidationError(f"Invalid schema document: {path}")
    return doc


def validate_document(name: str, value: Any) -> None:
    schema = load_schema(name)
    errors: list[str] = []
    _validate(value, schema["root"], "$", errors)
    if errors:
        raise SchemaValidationError(f"{name} validation failed: " + "; ".join(errors))
