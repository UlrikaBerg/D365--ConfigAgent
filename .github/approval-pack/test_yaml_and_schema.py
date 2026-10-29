"""Pure offline tests. No project resolution, Excel, generation, installs or MCP.

Run with Python unittest and -B. Installed Python YAML libraries are exercised
when present. Set APPROVAL_YAMLDOTNET_ASSEMBLY to exercise an existing supported
DLL with PowerShell; otherwise .NET integration tests are explicitly skipped.
"""
import ast
from contextlib import contextmanager
import importlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

import local_yaml


SPEC = importlib.util.spec_from_file_location(
    "approval_pack_yaml_schema_test", Path(__file__).with_name("generate-approval-pack.py"))
orchestrator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(orchestrator)


class OfflineYamlTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="approval-yaml-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def document(self, text, suffix=".yaml"):
        path = self.root / ("input" + suffix)
        path.write_text(text, encoding="utf-8")
        return path

    @contextmanager
    def unavailable(self):
        with patch.object(local_yaml, "_python_backend", return_value=(None, None)), \
                patch.object(local_yaml, "_assembly_path", side_effect=ValueError("No offline YAML library")):
            yield

    def test_missing_backend_never_falls_back_to_json(self):
        with self.unavailable():
            for text in ('{"valid_json": true}', 'ordinary_yaml: true'):
                with self.subTest(text=text), self.assertRaisesRegex(ValueError, "No offline YAML library"):
                    local_yaml.load_mapping(self.document(text))
            with self.assertRaisesRegex(ValueError, "No offline YAML library"):
                local_yaml.dump_mapping({"value": True})

    def test_explicit_json_input_requires_no_yaml_backend(self):
        with self.unavailable():
            self.assertEqual(orchestrator._read_document(self.document('{"value": true}', ".json")),
                             {"value": True})
            for suffix in (".yaml", ".yml", ".YAML"):
                with self.subTest(suffix=suffix), self.assertRaises(orchestrator.PackError):
                    orchestrator._read_document(self.document('{"value": true}', suffix))
            with self.assertRaisesRegex(orchestrator.PackError, "explicit"):
                orchestrator._read_document(self.document('{"value": true}', ".txt"))

    def test_yaml_input_uses_shared_loader(self):
        path = self.document("value: true")
        with patch.object(orchestrator, "load_mapping", return_value={"value": True}) as loader:
            self.assertEqual(orchestrator._read_document(path), {"value": True})
            loader.assert_called_once_with(path)

    def test_missing_file_fails_closed(self):
        with self.assertRaises(FileNotFoundError):
            local_yaml.load_mapping(self.root / "missing.yaml")

    def test_explicit_invalid_assembly_does_not_discover_another(self):
        with patch.dict(os.environ, {"APPROVAL_YAMLDOTNET_ASSEMBLY": str(self.root / "absent.dll")}):
            with self.assertRaisesRegex(ValueError, "APPROVAL_YAMLDOTNET_ASSEMBLY"):
                local_yaml._assembly_path()

    def test_portable_program_files_discovery_and_explicit_priority(self):
        dll = self.root / "applications" / "Example App" / "bin" / "YamlDotNet.dll"
        dll.parent.mkdir(parents=True)
        dll.touch()  # Discovery test only; never execute this dummy DLL.
        explicit = self.root / "configured.dll"
        explicit.touch()
        with patch.dict(os.environ, {"ProgramFiles": str(self.root / "applications")}, clear=True), \
                patch.object(sys, "prefix", str(self.root / "python")):
            self.assertEqual(local_yaml._assembly_path(), dll.resolve())
            with patch.dict(os.environ, {"APPROVAL_YAMLDOTNET_ASSEMBLY": str(explicit)}):
                self.assertEqual(local_yaml._assembly_path(), explicit.resolve())

    def test_empty_discovery_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(sys, "prefix", str(self.root)):
            with self.assertRaisesRegex(ValueError, "No offline YAML library"):
                local_yaml._assembly_path()

    def test_python_library_order_and_broken_dependency(self):
        def absent(name):
            raise ModuleNotFoundError(name=name.split(".")[0])
        with patch.object(local_yaml.importlib, "import_module", side_effect=absent):
            self.assertEqual(local_yaml._python_backend(), (None, None))
        marker = object()
        with patch.object(local_yaml.importlib, "import_module", side_effect=[
                ModuleNotFoundError(name="yaml"), marker]) as importer:
            self.assertEqual(local_yaml._python_backend(), ("ruamel.yaml", marker))
            self.assertEqual([call.args[0] for call in importer.call_args_list], ["yaml", "ruamel.yaml"])
        with patch.object(local_yaml.importlib, "import_module",
                          side_effect=ModuleNotFoundError(name="broken_dependency")):
            with self.assertRaisesRegex(ValueError, "Broken installed YAML library"):
                local_yaml._python_backend()

    def exercise_backend(self, backend):
        with patch.object(local_yaml, "_python_backend", return_value=backend):
            value = {"name": "Räksmörgås", "enabled": True, "count": 2,
                     "optional": None, "rows": [{"id": "first"}], "note": "first\nsecond\n"}
            text = ('\ufeffname: Räksmörgås\nenabled: true\ncount: 2\noptional: null\n'
                    'rows:\n  - id: first\nnote: |\n  first\n  second\n')
            self.assertEqual(local_yaml.load_mapping(self.document(text)), value)
            # JSON syntax is valid YAML, but it MUST be parsed by a YAML library.
            self.assertEqual(local_yaml.load_mapping(self.document('{"count": 2}')), {"count": 2})
            for text in ("key: [unterminated", "key: one\nkey: two\n",
                         "outer:\n  key: one\n  key: two\n", '"key": 1\nkey: 2\n',
                         '{"key": 1, "key": 2}', "[]", "plain scalar", "",
                         "---\nkey: one\n---\nkey: two\n",
                         "value: !!python/object/apply:os.system ['not-executed']"):
                with self.subTest(text=text), self.assertRaises(ValueError):
                    local_yaml.load_mapping(self.document(text))
            invalid_utf8 = self.document("value: valid")
            invalid_utf8.write_bytes(b"value: \xff")
            with self.assertRaises(ValueError):
                local_yaml.load_mapping(invalid_utf8)
            path = self.root / "roundtrip.yaml"
            path.write_bytes(local_yaml.dump_mapping(value))
            self.assertEqual(local_yaml.load_mapping(path), value)
            path.write_bytes(local_yaml.dump_mapping({"empty": [], "mapping": {}, "bool_text": "true"}))
            self.assertEqual(local_yaml.load_mapping(path), {"empty": [], "mapping": {}, "bool_text": "true"})

    def test_installed_python_backends(self):
        exercised = False
        for name in ("yaml", "ruamel.yaml"):
            try:
                library = importlib.import_module(name)
            except ModuleNotFoundError:
                continue
            exercised = True
            with self.subTest(backend=name):
                self.exercise_backend((name, library))
        if not exercised:
            self.skipTest("No installed PyYAML or ruamel.yaml; nothing installed by tests")

    def test_dotnet_explicit_assembly(self):
        if not os.environ.get("APPROVAL_YAMLDOTNET_ASSEMBLY"):
            self.skipTest("Set APPROVAL_YAMLDOTNET_ASSEMBLY for read-only .NET library tests")
        if not (shutil.which("powershell.exe") or shutil.which("pwsh")):
            self.skipTest("No existing PowerShell runtime")
        self.exercise_backend((None, None))

    def test_canonical_decision_schema_is_two_and_evidence_independent(self):
        self.assertEqual(orchestrator.CANONICAL_DECISION_SCHEMA_VERSION, 2)
        # Inspect preparation only: do not call the orchestration entry point.
        tree = ast.parse(Path(orchestrator.__file__).read_text(encoding="utf-8"))
        documents = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in {"decisions_doc", "evidence_doc"}:
                        documents[target.id] = dict(zip(
                            (key.value for key in node.value.keys), node.value.values))
        self.assertEqual(documents["decisions_doc"]["schema_version"].id,
                         "CANONICAL_DECISION_SCHEMA_VERSION")
        self.assertEqual(documents["evidence_doc"]["schema_version"].value, 1)
        for removed in ("_yaml_scalar_paths", "_read_yaml_paths", "_read_written_json_yaml", "_json_yaml_bytes"):
            self.assertFalse(hasattr(orchestrator, removed))


if __name__ == "__main__":
    unittest.main()