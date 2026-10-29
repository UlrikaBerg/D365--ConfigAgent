"""Offline YAML libraries only; JSON is used solely as a .NET transport.

Prefer PyYAML, then ruamel.yaml, then an existing YamlDotNet assembly. Set
APPROVAL_YAMLDOTNET_ASSEMBLY to select an assembly explicitly. No downloads,
policy overrides, handwritten grammar, or JSON-as-YAML parsing fallbacks.
"""
from __future__ import annotations

import base64
import importlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def _python_backend():
    for name in ("yaml", "ruamel.yaml"):
        try:
            return name, importlib.import_module(name)
        except ModuleNotFoundError as exc:
            if exc.name not in {name, name.split(".")[0]}:
                raise ValueError(f"Broken installed YAML library {name}: {exc}") from exc
    return None, None


def _assembly_path() -> Path:
    explicit = os.environ.get("APPROVAL_YAMLDOTNET_ASSEMBLY")
    if explicit is not None:
        path = Path(explicit).expanduser()
        if not explicit.strip() or not path.is_file() or path.suffix.lower() != ".dll":
            raise ValueError("APPROVAL_YAMLDOTNET_ASSEMBLY must name an existing YamlDotNet DLL")
        return path.resolve(strict=True)

    # Bounded searches of existing application roots, not machine/version-specific
    # product locations or an unbounded walk of the disk.
    roots = [Path(os.environ[key]) for key in ("ProgramFiles", "ProgramFiles(x86)")
             if os.environ.get(key)]
    if os.environ.get("LOCALAPPDATA"):
        roots.append(Path(os.environ["LOCALAPPDATA"]) / "Programs")
    roots.append(Path(sys.prefix))
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        if directory:
            candidate = Path(directory) / "YamlDotNet.dll"
            if candidate.is_file():
                return candidate.resolve(strict=True)
    patterns = ("YamlDotNet.dll", "*/YamlDotNet.dll", "*/bin/YamlDotNet.dll",
                "*/*/YamlDotNet.dll", "*/*/bin/YamlDotNet.dll",
                "*/*/*/YamlDotNet.dll")
    for root in dict.fromkeys(roots):
        if root.is_dir():
            for pattern in patterns:
                for candidate in sorted(root.glob(pattern)):
                    if candidate.is_file():
                        return candidate.resolve(strict=True)
    raise ValueError("No offline YAML library available; provide an existing "
                     "PyYAML/ruamel.yaml or set APPROVAL_YAMLDOTNET_ASSEMBLY "
                     "to a supported local YamlDotNet.dll")


_DOTNET_COMMAND = r'''
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=New-Object Text.UTF8Encoding($false)
$reader=$null
function Assert-Keys($value) {
 if ($value -is [Collections.IDictionary]) {
  foreach ($key in $value.Keys) {
   if ($key -isnot [string]) { throw 'YAML mapping keys must be strings' }
   Assert-Keys $value[$key]
  }
 } elseif ($value -is [Collections.IEnumerable] -and $value -isnot [string]) {
  foreach ($item in $value) { Assert-Keys $item }
 }
}
try {
 $null=[Reflection.Assembly]::LoadFrom($env:APPROVAL_YAMLDOTNET_ASSEMBLY)
 if ($env:APPROVAL_YAML_OPERATION -eq 'dump') {
  $text=[Console]::In.ReadToEnd()
 } else {
    $text=[IO.File]::ReadAllText($env:APPROVAL_YAML_PATH, (New-Object Text.UTF8Encoding($false,$true)))
 }
 $reader=New-Object IO.StringReader($text)
 $stream=New-Object YamlDotNet.RepresentationModel.YamlStream
 $stream.Load($reader)
 if($stream.Documents.Count -ne 1 -or $stream.Documents[0].RootNode -isnot [YamlDotNet.RepresentationModel.YamlMappingNode]) { throw 'Expected one mapping YAML document' }
 $reader.Dispose(); $reader=New-Object IO.StringReader($text)
 $builder=New-Object YamlDotNet.Serialization.DeserializerBuilder
 $loader=$builder.WithDuplicateKeyChecking().WithAttemptingUnquotedStringTypeDeserialization().Build()
 $value=$loader.Deserialize($reader)
 Assert-Keys $value
 if ($env:APPROVAL_YAML_OPERATION -eq 'dump') {
    $serializer=(New-Object YamlDotNet.Serialization.SerializerBuilder).WithQuotingNecessaryStrings($true).Build()
  [Console]::Write($serializer.Serialize($value))
 } else {
  [Console]::WriteLine((ConvertTo-Json -Depth 100 -Compress -InputObject $value -WarningAction Stop))
 }
} catch { [Console]::Error.WriteLine($_.Exception.Message); exit 2 }
finally { if($null -ne $reader) {$reader.Dispose()} }
'''


def _dotnet(operation: str, *, path: Path | None = None, value: dict | None = None) -> str:
    assembly = _assembly_path()
    powershell = shutil.which("powershell.exe") or shutil.which("pwsh")
    if not powershell:
        raise ValueError("YamlDotNet requires an existing PowerShell runtime")
    completed = subprocess.run(
        [powershell, "-NoProfile", "-NonInteractive", "-EncodedCommand",
         base64.b64encode(_DOTNET_COMMAND.encode("utf-16-le")).decode("ascii")],
        env=dict(os.environ, APPROVAL_YAMLDOTNET_ASSEMBLY=str(assembly),
                 APPROVAL_YAML_PATH=str(path or ""), APPROVAL_YAML_OPERATION=operation),
        input=json.dumps(value, ensure_ascii=True, allow_nan=False) if operation == "dump" else None,
        capture_output=True, encoding="utf-8", errors="strict", timeout=30,
    )
    if completed.returncode:
        raise ValueError(f"YamlDotNet {operation} failed: {completed.stderr.strip()}")
    return completed.stdout


def _validate_mapping(value: object) -> dict:
    if not isinstance(value, dict):
        raise ValueError("YAML root must be a mapping")
    active: set[int] = set()

    def visit(node):
        if not isinstance(node, (dict, list)):
            return
        if id(node) in active:
            raise ValueError("Recursive YAML aliases are not supported")
        active.add(id(node))
        if isinstance(node, dict):
            if any(not isinstance(key, str) for key in node):
                raise ValueError("YAML mapping keys must be strings")
            children = node.values()
        else:
            children = node
        for child in children:
            visit(child)
        active.remove(id(node))

    visit(value)
    return value


def load_mapping(path: Path) -> dict:
    path = path.resolve(strict=True)
    name, library = _python_backend()
    try:
        if name == "yaml":
            class UniqueSafeLoader(library.SafeLoader):
                pass

            def mapping(loader, node, deep=False):
                loader.flatten_mapping(node)
                result = {}
                for key_node, value_node in node.value:
                    key = loader.construct_object(key_node, deep=deep)
                    if not isinstance(key, str):
                        raise ValueError("YAML mapping keys must be strings")
                    if key in result:
                        raise ValueError(f"Duplicate YAML key: {key!r}")
                    result[key] = loader.construct_object(value_node, deep=deep)
                return result

            UniqueSafeLoader.add_constructor(library.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
            value = library.load(path.read_text(encoding="utf-8-sig", errors="strict"), Loader=UniqueSafeLoader)
        elif name == "ruamel.yaml":
            loader = library.YAML(typ="safe")
            loader.allow_duplicate_keys = False
            value = loader.load(path.read_text(encoding="utf-8-sig", errors="strict"))
        else:
            value = json.loads(_dotnet("load", path=path))
        return _validate_mapping(value)
    except Exception as exc:
        raise ValueError(f"Invalid or unavailable YAML in {path}: {exc}") from exc


def dump_mapping(value: dict) -> bytes:
    """Emit actual library-generated YAML, never relabel JSON as a YAML file."""
    _validate_mapping(value)
    name, library = _python_backend()
    if name == "yaml":
        text = library.safe_dump(value, allow_unicode=True, sort_keys=False)
    elif name == "ruamel.yaml":
        writer = io.StringIO()
        library.YAML(typ="safe").dump(value, writer)
        text = writer.getvalue()
    else:
        text = _dotnet("dump", value=value)
    return text.encode("utf-8", errors="strict")