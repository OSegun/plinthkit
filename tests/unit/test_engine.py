"""Generation engine, using the minimal fixture templates."""

from contextlib import contextmanager
from pathlib import Path

import pytest

from plinthkit.core.exceptions import (
    GenerationError,
    InvalidModuleError,
    TargetExistsError,
    TemplateError,
)
from plinthkit.generator import engine, filesystem
from plinthkit.generator.engine import (
    VALIDATION_LABEL,
    ProjectGenerator,
    load_template_groups,
    resolve_year,
)
from plinthkit.utils.naming import ProjectNames, normalize_project_name


@pytest.fixture
def names() -> ProjectNames:
    return normalize_project_name("My-App")


def _files(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_generates_expected_files(
    minimal_templates: Path, names: ProjectNames, tmp_path: Path
) -> None:
    result = ProjectGenerator(minimal_templates).generate(names, tmp_path)
    assert result.target == tmp_path / "my-app"
    assert set(_files(result.target)) == {
        ".gitignore",
        "README.md",
        "configs/app.yaml",
        "data/raw/.gitkeep",
        "src/my_app/__init__.py",
        "src/my_app/core/__init__.py",
        "src/my_app/core/settings.py",
    }
    assert result.files_created == 7


def test_templates_are_rendered_and_copied(
    minimal_templates: Path, names: ProjectNames, tmp_path: Path
) -> None:
    target = ProjectGenerator(minimal_templates).generate(names, tmp_path).target
    assert (target / "README.md").read_text() == "# My App\n\nPackage: my_app\nYear: 2026\n"
    assert (target / "configs/app.yaml").read_text() == 'name: "my-app"\n'
    assert "{{ this is not rendered }}" in (target / "src/my_app/core/settings.py").read_text()
    assert (target / "src/my_app/core/__init__.py").read_text() == '"""Core package."""\n'
    assert (target / "src/my_app/__init__.py").read_text() == '"""My App."""\n'


def test_groups_run_in_manifest_order(
    minimal_templates: Path, names: ProjectNames, tmp_path: Path
) -> None:
    labels: list[str] = []

    @contextmanager
    def record(label: str):  # type: ignore[no-untyped-def]
        labels.append(label)
        yield

    ProjectGenerator(minimal_templates).generate(names, tmp_path, step=record)
    assert labels == ["Beta step", "Alpha step", VALIDATION_LABEL]


def test_existing_directory_is_never_touched(
    minimal_templates: Path, names: ProjectNames, tmp_path: Path
) -> None:
    existing = tmp_path / "my-app"
    existing.mkdir()
    (existing / "notes.txt").write_text("keep me")
    with pytest.raises(TargetExistsError):
        ProjectGenerator(minimal_templates).generate(names, tmp_path)
    assert _files(existing) == {"notes.txt": b"keep me"}
    assert [p.name for p in tmp_path.iterdir()] == ["my-app"]


def test_missing_parent_directory_is_created(
    minimal_templates: Path, names: ProjectNames, tmp_path: Path
) -> None:
    parent = tmp_path / "new" / "nested"
    result = ProjectGenerator(minimal_templates).generate(names, parent)
    assert result.target.is_dir()


def test_render_failure_leaves_nothing_behind(
    template_copy: Path, names: ProjectNames, tmp_path: Path
) -> None:
    (template_copy / "alpha" / "files" / "broken.txt.j2").write_text("{{ no_such_variable }}")
    output = tmp_path / "out"
    with pytest.raises(TemplateError, match=r"broken.txt.j2"):
        ProjectGenerator(template_copy).generate(names, output)
    assert list(output.iterdir()) == []


def test_write_failure_is_wrapped_and_cleaned_up(
    minimal_templates: Path, names: ProjectNames, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = {"count": 0}
    real_write = filesystem.write_bytes

    def flaky_write(path: Path, data: bytes) -> None:
        calls["count"] += 1
        if calls["count"] == 3:
            raise PermissionError(13, "Permission denied", str(path))
        real_write(path, data)

    monkeypatch.setattr(filesystem, "write_bytes", flaky_write)
    with pytest.raises(GenerationError, match="Permission denied"):
        ProjectGenerator(minimal_templates).generate(names, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_invalid_output_is_rejected_and_cleaned_up(
    template_copy: Path, names: ProjectNames, tmp_path: Path
) -> None:
    (template_copy / "beta" / "files" / "configs" / "bad.yaml").write_text("a: [1\n")
    output = tmp_path / "out"
    with pytest.raises(GenerationError, match=r"bad.yaml"):
        ProjectGenerator(template_copy).generate(names, output)
    assert list(output.iterdir()) == []


def test_keyboard_interrupt_cleans_up(
    minimal_templates: Path, names: ProjectNames, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def interrupt(*_args: object) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(filesystem, "promote", interrupt)
    with pytest.raises(KeyboardInterrupt):
        ProjectGenerator(minimal_templates).generate(names, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_generation_is_deterministic(
    minimal_templates: Path, names: ProjectNames, tmp_path: Path
) -> None:
    first = ProjectGenerator(minimal_templates).generate(names, tmp_path / "one").target
    second = ProjectGenerator(minimal_templates).generate(names, tmp_path / "two").target
    assert _files(first) == _files(second)


def test_bundled_generation_is_deterministic(names: ProjectNames, tmp_path: Path) -> None:
    first = ProjectGenerator().generate(names, tmp_path / "one").target
    second = ProjectGenerator().generate(names, tmp_path / "two").target
    assert _files(first) == _files(second)


def test_two_groups_producing_one_file_is_an_error(
    template_copy: Path, names: ProjectNames, tmp_path: Path
) -> None:
    (template_copy / "beta" / "files" / "README.md").write_text("duplicate")
    output = tmp_path / "out"
    with pytest.raises(TemplateError, match="both produce"):
        ProjectGenerator(template_copy).generate(names, output)
    assert list(output.iterdir()) == []


def test_group_without_manifest_is_an_error(template_copy: Path) -> None:
    (template_copy / "gamma").mkdir()
    with pytest.raises(TemplateError, match="gamma"):
        load_template_groups(template_copy)


def test_invalid_manifest_is_an_error(template_copy: Path) -> None:
    (template_copy / "beta" / "manifest.yaml").write_text("label: x\norder: not-a-number\n")
    with pytest.raises(TemplateError, match="beta"):
        load_template_groups(template_copy)


def test_malformed_manifest_yaml_is_an_error(template_copy: Path) -> None:
    (template_copy / "beta" / "manifest.yaml").write_text("label: [unclosed\n")
    with pytest.raises(TemplateError, match="not valid YAML"):
        load_template_groups(template_copy)


def test_empty_template_folder_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(TemplateError, match="No template groups"):
        load_template_groups(tmp_path)


def _add_module_group(templates: Path) -> None:
    group = templates / "gamma"
    (group / "files" / "extras").mkdir(parents=True)
    (group / "manifest.yaml").write_text("label: Gamma step\norder: 30\nmodules: [rag]\n")
    (group / "files" / "extras" / "rag.txt").write_text("rag only\n")
    # An always-generated file that reports what the templates were told.
    (templates / "beta" / "files" / "modules.txt.j2").write_text(
        "{{ modules | join(',') }} ai={{ uses_ai }}\n"
    )


def test_module_groups_are_included_by_default(
    template_copy: Path, names: ProjectNames, tmp_path: Path
) -> None:
    _add_module_group(template_copy)
    result = ProjectGenerator(template_copy).generate(names, tmp_path)
    assert (result.target / "extras" / "rag.txt").is_file()
    assert result.modules == engine.ALL_MODULES
    assert "Gamma step" in result.group_labels


def test_module_groups_follow_the_selection(
    template_copy: Path, names: ProjectNames, tmp_path: Path
) -> None:
    _add_module_group(template_copy)
    generator = ProjectGenerator(template_copy)

    selected = generator.generate(names, tmp_path / "rag", modules=["rag"])
    assert (selected.target / "extras" / "rag.txt").is_file()
    assert (selected.target / "modules.txt").read_text() == "rag ai=True\n"

    other = generator.generate(names, tmp_path / "mlops", modules=["mlops"])
    assert not (other.target / "extras").exists()
    assert (other.target / "modules.txt").read_text() == "mlops ai=False\n"
    assert (other.target / "README.md").is_file()  # untagged groups are always generated
    assert "Gamma step" not in other.group_labels


def test_unknown_module_is_rejected_before_writing(
    minimal_templates: Path, names: ProjectNames, tmp_path: Path
) -> None:
    with pytest.raises(InvalidModuleError):
        ProjectGenerator(minimal_templates).generate(names, tmp_path, modules=["nope"])
    assert list(tmp_path.iterdir()) == []


def test_year_follows_source_date_epoch(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "1767225600")
    assert resolve_year() == 2026
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "not-a-number")
    assert resolve_year() == engine.date.today().year
