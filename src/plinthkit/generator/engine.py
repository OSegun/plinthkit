"""Generation engine: turns template groups into a project directory.

The engine knows nothing about data engineering, ML or AI. Everything that is
generated comes from the template groups in ``plinthkit/templates``. Adding,
removing or changing a group never requires a change to this module.

A template group is a folder containing:

* ``manifest.yaml`` - label, order, empty directories and Python packages
* ``files/`` - files mirrored into the project (see ``utils.paths`` for the
  path translation rules)
"""

import os
from collections.abc import Callable, Sequence
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path, PurePosixPath

import yaml
from pydantic import ValidationError

from plinthkit.core.config import TemplateContext, TemplateGroupManifest
from plinthkit.core.constants import FILES_DIRNAME, MANIFEST_FILENAME, SOURCE_DATE_EPOCH_ENV_VAR
from plinthkit.core.exceptions import GenerationError, PlinthkitError, TemplateError
from plinthkit.core.logger import get_logger
from plinthkit.core.modules import ALL_MODULES, parse_modules
from plinthkit.generator import filesystem, validator
from plinthkit.generator.renderer import TemplateRenderer
from plinthkit.utils.naming import ProjectNames
from plinthkit.utils.paths import output_path_for, templates_root

StepFactory = Callable[[str], AbstractContextManager[object]]
VALIDATION_LABEL = "Validating generated files"

_log = get_logger("engine")


@dataclass(frozen=True)
class TemplateGroup:
    """One template group on disk together with its validated manifest."""

    name: str
    path: Path
    manifest: TemplateGroupManifest

    @property
    def files_dir(self) -> Path:
        """Folder whose contents are mirrored into the project."""
        return self.path / FILES_DIRNAME

    def template_files(self) -> list[Path]:
        """All files of the group, in a stable order."""
        if not self.files_dir.is_dir():
            return []
        return sorted(
            (p for p in self.files_dir.rglob("*") if p.is_file() and "__pycache__" not in p.parts),
            key=lambda p: p.relative_to(self.files_dir).as_posix(),
        )


@dataclass(frozen=True)
class GenerationResult:
    """What a generation run produced."""

    target: Path
    files_created: int
    group_labels: tuple[str, ...]
    modules: tuple[str, ...]


def load_template_groups(root: Path) -> list[TemplateGroup]:
    """Read and validate every template group under ``root``.

    Raises:
        TemplateError: If no groups exist or a manifest is missing or invalid.
    """
    groups: list[TemplateGroup] = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        if folder.name == "__pycache__":
            continue
        manifest_path = folder / MANIFEST_FILENAME
        if not manifest_path.is_file():
            raise TemplateError(f"Template group '{folder.name}' has no {MANIFEST_FILENAME}.")
        try:
            data = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
            manifest = TemplateGroupManifest.model_validate(data)
        except yaml.YAMLError as exc:
            where = f"{folder.name}/{MANIFEST_FILENAME}"
            raise TemplateError(f"{where} is not valid YAML: {exc}") from exc
        except ValidationError as exc:
            raise TemplateError(f"{folder.name}/{MANIFEST_FILENAME} is invalid:\n{exc}") from exc
        groups.append(TemplateGroup(name=folder.name, path=folder, manifest=manifest))

    if not groups:
        raise TemplateError(f"No template groups found in {root}.")
    return sorted(groups, key=lambda g: (g.manifest.order, g.name))


def resolve_year() -> int:
    """Return the copyright year, honouring ``SOURCE_DATE_EPOCH`` for reproducible output."""
    raw = os.environ.get(SOURCE_DATE_EPOCH_ENV_VAR)
    if raw:
        try:
            return datetime.fromtimestamp(int(raw), tz=UTC).year
        except (ValueError, OverflowError, OSError):
            _log.warning("Ignoring invalid %s=%r", SOURCE_DATE_EPOCH_ENV_VAR, raw)
    return date.today().year


class ProjectGenerator:
    """Generate a project from the bundled (or a supplied) template directory."""

    def __init__(self, templates_dir: Path | None = None) -> None:
        """Create a generator.

        Args:
            templates_dir: Folder of template groups. Defaults to the templates
                bundled with plinthkit. Tests pass their own fixtures here.
        """
        self._templates_dir = templates_dir
        self._groups: list[TemplateGroup] | None = None

    @property
    def groups(self) -> list[TemplateGroup]:
        """Template groups, loaded and validated on first use."""
        if self._groups is None:
            root = self._templates_dir if self._templates_dir is not None else templates_root()
            self._groups = load_template_groups(root)
        return self._groups

    def generate(
        self,
        names: ProjectNames,
        parent: Path,
        step: StepFactory | None = None,
        modules: Sequence[str] = (),
    ) -> GenerationResult:
        """Generate the project ``parent / names.directory_name``.

        Args:
            names: Validated project names.
            parent: Directory in which the project folder is created. It is
                created if missing.
            step: Optional factory returning a context manager per progress
                step, used by the CLI to display progress.
            modules: Project types to include (canonical keys from
                ``core.modules``). Empty means every module.

        Returns:
            Details of the generated project.

        Raises:
            InvalidModuleError: If ``modules`` contains an unknown key.
            TargetExistsError: If the project directory already exists.
            TemplateError: If templates are invalid.
            GenerationError: If files cannot be written or fail validation.
        """
        step_factory: StepFactory = step or (lambda _label: nullcontext())
        selected = parse_modules(modules) or ALL_MODULES
        target = parent / names.directory_name
        validator.ensure_target_available(target)

        # Validate every template before touching the disk, then keep the selected groups.
        groups = [g for g in self.groups if g.manifest.applies_to(selected)]
        context = TemplateContext(
            project_name=names.directory_name,
            package_name=names.package_name,
            display_name=names.display_name,
            year=resolve_year(),
            modules=selected,
        )
        renderer = TemplateRenderer(context)

        filesystem.ensure_directory(parent)
        staging = filesystem.create_staging_directory(parent, names.directory_name)
        _log.debug("Staging generation in %s", staging)
        try:
            files_created = self._render_all(groups, renderer, staging, names, step_factory)
            with step_factory(VALIDATION_LABEL):
                validator.validate_output(staging, names.package_name)
            filesystem.promote(staging, target)
        except PlinthkitError:
            filesystem.remove_tree(staging)
            raise
        except OSError as exc:
            filesystem.remove_tree(staging)
            reason = exc.strerror or str(exc)
            where = f" ({exc.filename})" if exc.filename else ""
            raise GenerationError(f"Could not write the project: {reason}{where}") from exc
        except BaseException:
            filesystem.remove_tree(staging)
            raise

        return GenerationResult(
            target=target,
            files_created=files_created,
            group_labels=tuple(g.manifest.label for g in groups),
            modules=selected,
        )

    def _render_all(
        self,
        groups: list[TemplateGroup],
        renderer: TemplateRenderer,
        staging: Path,
        names: ProjectNames,
        step_factory: StepFactory,
    ) -> int:
        owner: dict[PurePosixPath, str] = {}
        kept: list[PurePosixPath] = []
        written = 0
        for group in groups:
            with step_factory(group.manifest.label):
                written += self._render_group(group, renderer, staging, names, owner, kept)
        validator.ensure_kept_directories_are_empty(
            kept, (p for p in owner if p.name != ".gitkeep")
        )
        return written

    @staticmethod
    def _render_group(
        group: TemplateGroup,
        renderer: TemplateRenderer,
        staging: Path,
        names: ProjectNames,
        owner: dict[PurePosixPath, str],
        kept: list[PurePosixPath],
    ) -> int:
        written = 0
        for source in group.template_files():
            relative = PurePosixPath(source.relative_to(group.files_dir).as_posix())
            out = output_path_for(relative, names.package_name)
            validator.ensure_no_collisions(owner, out, group.name)
            filesystem.write_bytes(staging / out, renderer.produce(source, relative))
            written += 1

        for directory in group.manifest.directories:
            out_dir = output_path_for(PurePosixPath(directory), names.package_name)
            validator.ensure_no_collisions(owner, out_dir / ".gitkeep", group.name)
            filesystem.create_kept_directory(staging / out_dir)
            kept.append(out_dir)
            written += 1

        package_root = PurePosixPath("src", names.package_name)
        for package, description in group.manifest.packages.items():
            init_path = package_root / package / "__init__.py"
            if init_path in owner:
                continue  # the group's files already provide this __init__.py
            validator.ensure_no_collisions(owner, init_path, group.name)
            docstring = description if description.endswith(".") else f"{description}."
            filesystem.write_bytes(staging / init_path, f'"""{docstring}"""\n'.encode())
            written += 1
        return written
