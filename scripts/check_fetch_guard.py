#!/usr/bin/env python3
"""Reject unmediated network and command-line fetches in every Python file, and any Python file outside the
registry release pipeline (tools/registry-release/) that imports from it or loads code from it."""

from __future__ import annotations

import argparse
import ast
import re
import sys
from collections import defaultdict
from pathlib import Path


APPROVED_MODULE = Path("scripts/safe_fetch.py")
# tools/registry-release/ holds the registry release pipeline as it ran (tools/registry-release/README.md). Its
# scripts read chains, read and write IPFS, and run simulations and verification against a local Anvil node and a
# local IPFS gateway. They handle files larger than the 1 MiB (1,048,576 bytes) request and response caps of
# scripts/safe_fetch.py, whose policy also admits only HTTPS on port 443 and rejects local hosts. These tools never
# run in CI or in the record checks. The exemption is that directory, compared by exact path parts, and
# scripts/safe_fetch.py, and nothing else: tests/test_fetch_guard_exemption.py fails if EXEMPT_PATHS changes.
# reach_back_violations() fails any Python file outside the directory that imports from it or loads code from it.
EXEMPT_DIRECTORY = Path("tools/registry-release")
EXEMPT_PATHS = (APPROVED_MODULE, EXEMPT_DIRECTORY)
# The pipeline's module names as published for release 6; pipeline_modules() adds the stem of every .py file in
# the directory, so a later release's scripts are covered too.
PIPELINE_MODULES = frozenset({
    "batches_r6", "build_b3", "build_r4", "build_rel6", "build_v12", "check055", "current", "fieldmap",
    "fork_sim_r6", "full_sim_r6", "ipfs_fetch", "make_rel7", "needed_commits", "pin_r6", "plan_r6",
    "rel6_checks", "review_checks", "sha_check", "sim_r6", "unixfs", "verify_release",
})
# The directory's name and its release folders (museum-b3r6, museum-b3r6-chain, a later museum-b3r7), with "-" or
# "_", in any case, as a whole path part.
PIPELINE_FOLDER = re.compile(r"(?i)(?<![a-z0-9_.-])(?:registry[-_]release|museum[-_]b3r\d+(?:[-_]chain)?)(?![a-z0-9_-])")
# Calls that change the import path, load code, or start a process; a reach-back is one whose arguments name the
# directory, a release folder or a pipeline module.
LOADING_CALLS = {
    "sys.path.insert", "sys.path.append", "sys.path.extend", "sys.path.__setitem__", "sys.path.__iadd__",
    "site.addsitedir", "importlib.import_module", "importlib.__import__", "importlib.util.spec_from_file_location",
    "importlib.util.spec_from_loader", "importlib.util.find_spec", "importlib.machinery.SourceFileLoader",
    "importlib.machinery.SourcelessFileLoader", "importlib.machinery.FileFinder", "importlib.machinery.PathFinder.find_spec",
    "imp.load_source", "imp.load_compiled", "imp.load_module", "imp.find_module", "runpy.run_path", "runpy.run_module",
    "zipimport.zipimporter", "pkgutil.extend_path", "__import__", "builtins.__import__", "exec", "builtins.exec",
    "compile", "builtins.compile", "eval", "builtins.eval", "os.putenv", "os.environ.update", "os.environ.setdefault",
    "os.environ.__setitem__", "os.system", "os.popen", "os.startfile",
}
LOADING_PREFIXES = ("subprocess.", "os.exec", "os.spawn", "os.posix_spawn")
NETWORK_IMPORT_ROOTS = {"requests", "httpx", "aiohttp"}
NETWORK_IMPORTS = {"socket", "urllib.request", "http.client"}
SOCKET_ATTRIBUTES = {
    "accept",
    "connect",
    "connect_ex",
    "create_connection",
    "create_server",
    "fromfd",
    "getaddrinfo",
    "gethostbyname",
    "gethostbyname_ex",
    "getnameinfo",
    "socket",
}
SUBPROCESS_CALLS = {"run", "call", "check_call", "check_output", "Popen"}
SENSITIVE_DYNAMIC_ROOTS = NETWORK_IMPORT_ROOTS | {"socket", "urllib", "http", "subprocess", "os", "importlib"}
COMMAND_FETCH_WORDS = re.compile(
    r"(?i)(?:^|[^a-z0-9])(?:curl|wget|powershell|pwsh|invoke-webrequest|invoke-restmethod|bitsadmin|certutil)(?:[^a-z0-9]|$)"
)


def dotted_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = dotted_name(node.value)
        return f"{parent}.{node.attr}" if parent else node.attr
    return None


def resolve_alias(name: str | None, aliases: dict[str, str]) -> str:
    if not name:
        return ""
    root, separator, rest = name.partition(".")
    mapped = aliases.get(root, root)
    return mapped + (separator + rest if separator else "")


def _network_import(module: str) -> bool:
    return module in NETWORK_IMPORTS or module.split(".", 1)[0] in NETWORK_IMPORT_ROOTS


def _string_literals(node: ast.AST) -> list[str]:
    return [child.value for child in ast.walk(node) if isinstance(child, ast.Constant) and isinstance(child.value, str)]


def _safe_static_subprocess_call(node: ast.Call) -> bool:
    if not node.args:
        return False
    command = node.args[0]
    if not isinstance(command, (ast.List, ast.Tuple)):
        return False
    literals = _string_literals(command)
    if any(COMMAND_FETCH_WORDS.search(value) for value in literals):
        return False
    # A list/tuple with a statically visible interpreter or ordinary command
    # is inspectable. Dynamic command objects are fail-closed above.
    return bool(literals or any(dotted_name(child) == "sys.executable" for child in ast.walk(command)))


def is_exempt_directory(relative: Path) -> bool:
    """True for a path inside tools/registry-release/, compared part by part, case included."""
    return relative.parts[: len(EXEMPT_DIRECTORY.parts)] == EXEMPT_DIRECTORY.parts


def is_exempt(relative: Path) -> bool:
    """True only for scripts/safe_fetch.py and paths inside tools/registry-release/."""
    return relative.parts == APPROVED_MODULE.parts or is_exempt_directory(relative)


def pipeline_modules(root: Path) -> frozenset[str]:
    """PIPELINE_MODULES and the stem of every .py file in root/tools/registry-release/."""
    found = set(PIPELINE_MODULES)
    directory = root.joinpath(*EXEMPT_DIRECTORY.parts)
    if directory.is_dir():
        found.update(path.stem for path in directory.rglob("*.py") if "__pycache__" not in path.parts)
    return frozenset(found)


def _import_aliases(tree: ast.AST) -> dict[str, str]:
    aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for imported in node.names:
                if imported.asname:
                    aliases[imported.asname] = imported.name
                else:
                    top = imported.name.split(".", 1)[0]
                    aliases[top] = top
        elif isinstance(node, ast.ImportFrom) and node.module:
            for imported in node.names:
                if imported.name != "*":
                    aliases[imported.asname or imported.name] = f"{node.module}.{imported.name}"
    return aliases


def _target_keys(target: ast.AST) -> list[str]:
    if isinstance(target, (ast.Tuple, ast.List)):
        return [key for element in target.elts for key in _target_keys(element)]
    if isinstance(target, ast.Starred):
        return _target_keys(target.value)
    key = dotted_name(target)
    return [key] if key else []


def _assigned_values(tree: ast.AST) -> dict[str, list[ast.AST]]:
    """Every expression assigned to a name or attribute in the module, by that name."""
    values: dict[str, list[ast.AST]] = defaultdict(list)
    for node in ast.walk(tree):
        pairs: list[tuple[ast.AST, ast.AST]] = []
        if isinstance(node, ast.Assign):
            pairs = [(target, node.value) for target in node.targets]
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)) and node.value is not None:
            pairs = [(node.target, node.value)]
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
            pairs = [(node.target, node.iter)]
        elif isinstance(node, ast.withitem) and node.optional_vars is not None:
            pairs = [(node.optional_vars, node.context_expr)]
        elif isinstance(node, ast.NamedExpr):
            pairs = [(node.target, node.value)]
        for target, value in pairs:
            for key in _target_keys(target):
                values[key].append(value)
    return values


def _reachable_literals(node: ast.AST, values: dict[str, list[ast.AST]], seen: set[str] | None = None) -> list[str]:
    """String literals in node and, through assignments in the same module, in every name node uses."""
    seen = set() if seen is None else seen
    literals: list[str] = []
    for child in ast.walk(node):
        if isinstance(child, ast.Constant) and isinstance(child.value, str):
            literals.append(child.value)
        elif isinstance(child, (ast.Name, ast.Attribute)):
            key = dotted_name(child)
            if key and key in values and key not in seen:
                seen.add(key)
                for value in values[key]:
                    literals.extend(_reachable_literals(value, values, seen))
    return literals


def _names_pipeline(literal: str, modules: frozenset[str]) -> bool:
    """A literal that names the directory or a release folder as a path part, or a pipeline module by its name,
    its file name, or a dotted import path."""
    if PIPELINE_FOLDER.search(literal):
        return True
    text = literal.strip()
    tail = re.split(r"[\\/]", text)[-1]
    if tail.endswith(".py") and tail[:-3] in modules:
        return True
    if text in modules:
        return True
    return bool(re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+", text)) and any(part in modules for part in text.split("."))


def _imports_pipeline(name: str, modules: frozenset[str]) -> bool:
    parts = name.split(".")
    return parts[0] == "tools" or any(part in modules or PIPELINE_FOLDER.fullmatch(part) for part in parts)


def reach_back_violations(tree: ast.AST, relative: Path, modules: frozenset[str]) -> list[str]:
    """Imports from tools/registry-release/, and code loading or processes whose arguments name it, in a file
    outside it: an import of a pipeline module, of a release folder or of a top-level `tools` package; and a call
    that changes sys.path or PYTHONPATH, loads a module or file (importlib, imp, runpy, site, __import__, exec,
    compile, eval) or starts a process, whose arguments name the directory, a release folder or a pipeline module,
    directly or through a name assigned in the same module."""
    aliases = _import_aliases(tree)
    values = _assigned_values(tree)
    violations: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for imported in node.names:
                if _imports_pipeline(imported.name, modules):
                    violations.append(f"{relative}:{node.lineno}: imports from {EXEMPT_DIRECTORY.as_posix()}/: {imported.name}")
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            names = [module] if module else []
            names += [f"{module}.{imported.name}" if module else imported.name for imported in node.names if imported.name != "*"]
            if any(_imports_pipeline(name, modules) for name in names):
                violations.append(f"{relative}:{node.lineno}: imports from {EXEMPT_DIRECTORY.as_posix()}/: "
                                  f"{'.' * node.level}{module} {', '.join(imported.name for imported in node.names)}")
        elif isinstance(node, ast.Call):
            qualified = resolve_alias(dotted_name(node.func), aliases)
            if qualified in LOADING_CALLS or qualified.startswith(LOADING_PREFIXES):
                arguments = ast.Tuple(elts=[*node.args, *(keyword.value for keyword in node.keywords)], ctx=ast.Load())
                if any(_names_pipeline(literal, modules) for literal in _reachable_literals(arguments, values)):
                    violations.append(f"{relative}:{node.lineno}: loads code from {EXEMPT_DIRECTORY.as_posix()}/: {qualified}")
        elif isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)) and node.value is not None:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                base = target.value if isinstance(target, ast.Subscript) else target
                if resolve_alias(dotted_name(base), aliases) in {"sys.path", "os.environ"} and any(
                    _names_pipeline(literal, modules) for literal in _reachable_literals(node.value, values)
                ):
                    violations.append(f"{relative}:{node.lineno}: adds {EXEMPT_DIRECTORY.as_posix()}/ to the import path")
    return violations


def scan_file(path: Path, root: Path, modules: frozenset[str] | None = None) -> list[str]:
    relative = path.relative_to(root)
    if is_exempt_directory(relative):
        return []
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(relative))
    except (OSError, SyntaxError, UnicodeDecodeError) as exc:
        return [f"{relative}: cannot parse Python source: {exc}"]

    reach_back = reach_back_violations(tree, relative, pipeline_modules(root) if modules is None else modules)
    if is_exempt(relative):
        return reach_back

    aliases: dict[str, str] = {}
    violations: list[str] = reach_back

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for imported in node.names:
                local = imported.asname or imported.name.split(".", 1)[0]
                aliases[local] = imported.name
                if _network_import(imported.name):
                    violations.append(f"{relative}:{node.lineno}: unmediated network import {imported.name}")
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for imported in node.names:
                if imported.name == "*":
                    if _network_import(module):
                        violations.append(f"{relative}:{node.lineno}: wildcard network import {module}")
                    continue
                local = imported.asname or imported.name
                qualified = f"{module}.{imported.name}" if module else imported.name
                aliases[local] = qualified
                if _network_import(module) or _network_import(qualified):
                    violations.append(f"{relative}:{node.lineno}: unmediated network import {qualified}")

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        qualified = resolve_alias(dotted_name(node.func), aliases)
        root = qualified.split(".", 1)[0]
        if qualified in {"importlib.import_module", "builtins.__import__", "__import__"}:
            literals = _string_literals(node)
            if not literals or any(_network_import(value) for value in literals) or qualified in {"builtins.__import__", "__import__"}:
                violations.append(f"{relative}:{node.lineno}: dynamic module loading is not allowed: {qualified}")
        elif qualified in {"getattr", "builtins.getattr"}:
            if not node.args:
                violations.append(f"{relative}:{node.lineno}: dynamic attribute access is not allowed")
                continue
            receiver = resolve_alias(dotted_name(node.args[0]), aliases)
            receiver_root = receiver.split(".", 1)[0]
            if receiver_root in SENSITIVE_DYNAMIC_ROOTS:
                violations.append(f"{relative}:{node.lineno}: dynamic sensitive attribute access is not allowed: {receiver}")
        elif root in NETWORK_IMPORT_ROOTS:
            violations.append(f"{relative}:{node.lineno}: unmediated HTTP client call {qualified}")
        elif qualified in {"urllib.urlopen", "urllib.request.urlopen", "urllib.request.urlretrieve"} or qualified.endswith(".urlopen"):
            violations.append(f"{relative}:{node.lineno}: unmediated URL opener {qualified}")
        elif qualified in {"http.client.HTTPConnection", "http.client.HTTPSConnection"}:
            violations.append(f"{relative}:{node.lineno}: unmediated HTTP connection {qualified}")
        elif root == "socket" and qualified.rsplit(".", 1)[-1] in SOCKET_ATTRIBUTES:
            violations.append(f"{relative}:{node.lineno}: unmediated raw socket call {qualified}")
        elif qualified in {"os.system", "os.popen", "os.spawnl", "os.spawnle", "os.spawnlp", "os.spawnlpe", "os.spawnv", "os.spawnve", "os.spawnvp", "os.spawnvpe"}:
            violations.append(f"{relative}:{node.lineno}: shell/process invocation is not allowed: {qualified}")
        elif root == "subprocess" and qualified.rsplit(".", 1)[-1] in SUBPROCESS_CALLS:
            if not _safe_static_subprocess_call(node):
                violations.append(f"{relative}:{node.lineno}: dynamic or network subprocess command is not allowed: {qualified}")
    return violations


def scan_tree(root: Path) -> list[str]:
    violations: list[str] = []
    modules = pipeline_modules(root)
    for path in sorted(root.rglob("*.py")):
        if ".git" in path.parts or any(part in {"__pycache__", ".venv", "venv"} for part in path.parts):
            continue
        violations.extend(scan_file(path, root, modules))
    return violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    violations = scan_tree(args.root.resolve())
    if violations:
        for violation in violations:
            print(f"ERROR: {violation}", file=sys.stderr)
        return 1
    print("Network fetch guard passed: only scripts/safe_fetch.py may use approved fetch primitives; "
          "tools/registry-release/ is exempt, and no Python file outside it imports from it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
