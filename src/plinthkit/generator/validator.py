"""Checks run before and after generation.

* Before: the target must not exist, and template groups must not conflict.
* After: every generated Python, YAML, TOML and JSON file must parse, every
  Python module under ``src/<package>`` must sit inside a package that has an
  ``__init__.py``, and every relative import must resolve, so imports work.
"""

import ast
import json
import tomllib
from collections.abc import Iterable
from pathlib import Path, PurePosixPath

import yaml

from plinthkit.core.exceptions import OutputValidationError, TargetExistsError, TemplateError


def ensure_target_available(target: Path) -> None:
    """Raise :class:`TargetExistsError` if ``target`` already exists."""
    if target.exists() or target.is_symlink():
        raise TargetExistsError(
            f"Directory '{target.name}' already exists in {target.parent}. "
            "plinthkit never overwrites existing directories. Choose another name or "
            "move the existing directory first."
        )


def ensure_no_collisions(owner: dict[PurePosixPath, str], path: PurePosixPath, group: str) -> None:
    """Record that ``group`` produces ``path``; raise if another group already does."""
    if path in owner:
        raise TemplateError(
            f"Template groups '{owner[path]}' and '{group}' both produce {path}. "
            "Each output file must come from exactly one group."
        )
    owner[path] = group


def ensure_kept_directories_are_empty(
    kept: Iterable[PurePosixPath], produced: Iterable[PurePosixPath]
) -> None:
    """Raise if a directory listed for ``.gitkeep`` also receives template files.

    Listing a directory in ``directories`` means "create it empty". If templates
    also put files there the ``.gitkeep`` is pointless, which signals a manifest
    mistake.
    """
    produced_parents = {parent for path in produced for parent in path.parents}
    clashes = sorted(str(directory) for directory in kept if directory in produced_parents)
    if clashes:
        raise TemplateError(
            "These directories are listed under 'directories' but also receive template "
            f"files; remove them from 'directories': {', '.join(clashes)}"
        )


def validate_output(root: Path, package_name: str) -> None:
    """Parse every generated config and source file and check package structure.

    Raises:
        OutputValidationError: Listing every problem found.
    """
    problems: list[str] = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        relative = path.relative_to(root).as_posix()
        problem = _check_file(path)
        if problem:
            problems.append(f"{relative}: {problem}")

    problems.extend(_check_packages(root, package_name))
    problems.extend(_check_relative_imports(root, package_name))
    if problems:
        raise OutputValidationError(
            "Generated files failed validation:\n  " + "\n  ".join(problems)
        )


def _check_file(path: Path) -> str | None:
    suffix = path.suffix.lower()
    try:
        if suffix == ".py":
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        elif suffix in {".yaml", ".yml"}:
            list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
        elif suffix == ".toml":
            tomllib.loads(path.read_text(encoding="utf-8"))
        elif suffix == ".json":
            json.loads(path.read_text(encoding="utf-8"))
    except (SyntaxError, yaml.YAMLError, tomllib.TOMLDecodeError, json.JSONDecodeError) as exc:
        return f"{type(exc).__name__}: {exc}"
    except UnicodeDecodeError:
        return "not valid UTF-8 text"
    return None


def _check_packages(root: Path, package_name: str) -> list[str]:
    package_root = root / "src" / package_name
    if not (package_root / "__init__.py").is_file():
        return [f"src/{package_name}/__init__.py is missing"]

    problems: list[str] = []
    for module in sorted(package_root.rglob("*.py")):
        directory = module.parent
        while directory != package_root:
            if not (directory / "__init__.py").is_file():
                relative = directory.relative_to(root).as_posix()
                problems.append(f"{relative}/__init__.py is missing (needed by {module.name})")
                break
            directory = directory.parent
    return sorted(set(problems))


def _check_relative_imports(root: Path, package_name: str) -> list[str]:
    """Check that every ``from .x import y`` resolves to a module inside the package.

    Compiling a file does not resolve imports, so a wrong number of dots would
    otherwise only fail when the generated code runs.
    """
    src_root = root / "src"
    package_root = src_root / package_name
    if not package_root.is_dir():
        return []

    problems: list[str] = []
    for module in sorted(package_root.rglob("*.py")):
        try:
            tree = ast.parse(module.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue  # already reported by _check_file
        relative = module.relative_to(root).as_posix()
        containing_package = module.relative_to(src_root).parts[:-1]
        for node in ast.walk(tree):
            if not isinstance(node, ast.ImportFrom) or not node.level:
                continue
            spec = "." * node.level + (node.module or "")
            if node.level > len(containing_package):
                problems.append(
                    f"{relative}:{node.lineno}: 'from {spec} import' "
                    "goes above the top-level package"
                )
                continue
            base = containing_package[: len(containing_package) - node.level + 1]
            target = src_root.joinpath(*base, *(node.module.split(".") if node.module else ()))
            if not (target.with_suffix(".py").is_file() or (target / "__init__.py").is_file()):
                problems.append(f"{relative}:{node.lineno}: cannot resolve 'from {spec} import'")
    return problems
