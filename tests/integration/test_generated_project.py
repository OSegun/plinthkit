"""Contents of a project generated from the bundled templates.

The fast tests inspect files. The ``slow`` test installs the generated project
with uv and runs its own test suite, linter and formatter check.
"""

import json
import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest
import yaml

from plinthkit.core.constants import MAX_NAME_LENGTH
from plinthkit.core.modules import ALL_MODULES
from plinthkit.generator.engine import ProjectGenerator
from plinthkit.utils.naming import normalize_project_name

PACKAGE = "customer_intelligence_platform"

REQUIRED_PATHS = [
    # Foundation
    "configs/base.yaml",
    "configs/development.yaml",
    "configs/staging.yaml",
    "configs/production.yaml",
    "configs/logging.yaml",
    "configs/model.yaml",
    *(f"data/{layer}/.gitkeep" for layer in ("raw", "external", "interim", "processed", "curated")),
    "docs/README.md",
    "docs/architecture/overview.md",
    "docs/development/getting-started.md",
    "docs/deployment/deployment-guide.md",
    "docs/deployment/runbook.md",
    "docs/decisions/0001-record-architecture-decisions.md",
    "experiments/README.md",
    *(f"models/{d}/.gitkeep" for d in ("artifacts", "checkpoints", "metadata")),
    *(
        f"pipelines/{d}/.gitkeep"
        for d in (
            "ingestion",
            "transformation",
            "training",
            "evaluation",
            "inference",
            "orchestration",
        )
    ),
    "scripts/setup.sh",
    "scripts/health_check.py",
    f"src/{PACKAGE}/__init__.py",
    f"src/{PACKAGE}/main.py",
    *(
        f"src/{PACKAGE}/core/{m}.py"
        for m in ("__init__", "config", "logging", "exceptions", "constants")
    ),
    *(
        f"src/{PACKAGE}/domain/{d}/__init__.py"
        for d in ("entities", "interfaces", "schemas", "services")
    ),
    *(
        f"src/{PACKAGE}/application/{d}/__init__.py"
        for d in ("services", "use_cases", "orchestration")
    ),
    *(
        f"src/{PACKAGE}/infrastructure/{d}/__init__.py"
        for d in ("database", "storage", "cloud", "messaging", "external_apis")
    ),
    *(f"src/{PACKAGE}/interfaces/{d}/__init__.py" for d in ("api", "cli", "consumers")),
    "tests/unit/test_config.py",
    "tests/integration/test_entrypoint.py",
    "tests/e2e/test_http_server.py",
    *(f"deployments/{d}/README.md" for d in ("docker", "kubernetes", "terraform", "ci_cd")),
    *(f"monitoring/{d}/README.md" for d in ("logging", "tracing")),
    "monitoring/metrics/prometheus.yaml",
    ".github/workflows/ci.yaml",
    ".github/workflows/tests.yaml",
    ".github/workflows/lint.yaml",
    ".env.example",
    ".gitignore",
    ".dockerignore",
    "Dockerfile",
    "docker-compose.yaml",
    "Makefile",
    "pyproject.toml",
    "README.md",
    "LICENSE",
    # Data engineering
    *(
        f"src/{PACKAGE}/data_engineering/{d}/__init__.py"
        for d in (
            "ingestion/batch",
            "ingestion/streaming",
            "ingestion/connectors",
            "transformation/staging",
            "transformation/intermediate",
            "transformation/marts",
            "extraction",
            "loading",
            "quality",
            "validation",
        )
    ),
    *(f"sql/{d}/" for d in ("ddl", "dml", "transformations", "analytics")),
    # Data science
    *(
        f"src/{PACKAGE}/data_science/{d}/__init__.py"
        for d in (
            "preprocessing",
            "exploratory_analysis",
            "feature_engineering",
            "statistics",
            "visualization",
            "reporting",
        )
    ),
    # MLOps
    *(
        f"src/{PACKAGE}/mlops/{d}/__init__.py"
        for d in (
            "training",
            "evaluation",
            "inference",
            "feature_store",
            "model_registry",
            "model_serving",
            "model_monitoring",
            "drift_detection",
        )
    ),
    # AI engineering
    *(
        f"src/{PACKAGE}/ai/{d}/__init__.py"
        for d in (
            "llm/providers",
            "llm/clients",
            "llm/prompts",
            "rag/ingestion",
            "rag/chunking",
            "rag/embeddings",
            "rag/retrieval",
            "rag/reranking",
            "agents/tools",
            "agents/workflows",
            "agents/memory",
            "agents/orchestration",
            "evaluation",
            "guardrails",
            "observability",
        )
    ),
    *(f"prompts/{d}/" for d in ("system", "user", "templates")),
    *(f"knowledge_base/{d}/.gitkeep" for d in ("documents", "processed", "metadata")),
    *(f"evaluations/{d}/.gitkeep" for d in ("datasets", "benchmarks", "reports")),
    # Streaming
    *(
        f"src/{PACKAGE}/streaming/{d}/__init__.py"
        for d in ("producers", "consumers", "processors", "schemas", "connectors")
    ),
]


@pytest.mark.parametrize("relative", REQUIRED_PATHS)
def test_required_path_exists(generated_project: Path, relative: str) -> None:
    path = generated_project / relative
    assert path.is_dir() if relative.endswith("/") else path.is_file(), relative


def test_no_template_artefacts_remain(generated_project: Path) -> None:
    leftovers = re.compile(r"\{\{\s*(project_name|package_name|display_name|env_prefix|year)")
    for path in generated_project.rglob("*"):
        relative = path.relative_to(generated_project).as_posix()
        assert "__package__" not in relative
        assert not relative.endswith(".j2")
        assert not any(part.startswith("dot-") for part in Path(relative).parts)
        if path.is_file():
            assert not leftovers.search(path.read_text(encoding="utf-8")), relative


def test_pyproject_metadata_and_entry_point(generated_project: Path) -> None:
    data = tomllib.loads((generated_project / "pyproject.toml").read_text(encoding="utf-8"))
    assert data["project"]["name"] == "customer-intelligence-platform"
    assert data["project"]["requires-python"] == ">=3.11"
    assert data["project"]["scripts"] == {"customer-intelligence-platform": f"{PACKAGE}.main:run"}
    assert data["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"] == [f"src/{PACKAGE}"]
    assert "Private :: Do Not Upload" in data["project"]["classifiers"]
    assert {"data", "ml", "ai", "streaming", "api"} <= set(data["project"]["optional-dependencies"])


def test_configuration_files_are_valid_and_consistent(generated_project: Path) -> None:
    configs = generated_project / "configs"
    base = yaml.safe_load((configs / "base.yaml").read_text(encoding="utf-8"))
    assert base["app_name"] == "customer-intelligence-platform"
    for env in ("development", "staging", "production"):
        assert yaml.safe_load((configs / f"{env}.yaml").read_text())["environment"] == env
    logging_config = yaml.safe_load((configs / "logging.yaml").read_text(encoding="utf-8"))
    assert logging_config["formatters"]["json"]["()"] == f"{PACKAGE}.core.logging.JsonFormatter"


def test_env_example_contains_no_secret_values(generated_project: Path) -> None:
    lines = (generated_project / ".env.example").read_text(encoding="utf-8").splitlines()
    settings = dict(line.split("=", 1) for line in lines if line and not line.startswith("#"))
    assert settings["APP_LLM_API_KEY"] == ""
    assert settings["APP_DATABASE_URL"] == ""


def test_gitignore_protects_secrets_and_data(generated_project: Path) -> None:
    gitignore = (generated_project / ".gitignore").read_text(encoding="utf-8")
    for pattern in (".env", "/data/*/*", "!/data/*/.gitkeep", "/models/*/*", ".venv/"):
        assert pattern in gitignore.splitlines()
    assert ".env" in (generated_project / ".dockerignore").read_text(encoding="utf-8").splitlines()


def test_license_is_proprietary(generated_project: Path) -> None:
    text = (generated_project / "LICENSE").read_text(encoding="utf-8")
    assert "Copyright (c) 2026 The Customer Intelligence Platform project owners" in text
    assert "All rights reserved" in text


def test_makefile_recipes_use_tabs(generated_project: Path) -> None:
    lines = (generated_project / "Makefile").read_text(encoding="utf-8").splitlines()
    recipes = [line for line in lines if line.startswith(("\t", "    "))]
    assert recipes
    assert all(line.startswith("\t") for line in recipes)


def test_text_files_use_lf_line_endings(generated_project: Path) -> None:
    for path in generated_project.rglob("*"):
        if path.is_file():
            assert b"\r\n" not in path.read_bytes(), path


def test_dockerfile_and_compose_are_coherent(generated_project: Path) -> None:
    dockerfile = (generated_project / "Dockerfile").read_text(encoding="utf-8")
    assert f'CMD ["python", "-m", "{PACKAGE}", "serve"]' in dockerfile
    assert "USER 10001" in dockerfile
    assert "EXPOSE 8000" in dockerfile
    compose = yaml.safe_load((generated_project / "docker-compose.yaml").read_text())
    assert compose["services"]["app"]["ports"] == ["8000:8000"]
    assert compose["services"]["app"]["environment"]["APP_API__HOST"] == "0.0.0.0"


def test_kubernetes_manifests_reference_each_other(generated_project: Path) -> None:
    folder = generated_project / "deployments" / "kubernetes"
    kustomization = yaml.safe_load((folder / "kustomization.yaml").read_text())
    for resource in kustomization["resources"]:
        assert (folder / resource).is_file()
    deployment = yaml.safe_load((folder / "deployment.yaml").read_text())
    container = deployment["spec"]["template"]["spec"]["containers"][0]
    configmap = yaml.safe_load((folder / "configmap.yaml").read_text())
    assert container["envFrom"][0]["configMapRef"]["name"] == configmap["metadata"]["name"]
    assert container["livenessProbe"]["httpGet"]["path"] == "/health"
    assert container["image"].startswith("registry.example.com/")


def test_workflows_reference_existing_reusable_workflows(generated_project: Path) -> None:
    workflows = generated_project / ".github" / "workflows"
    ci = yaml.safe_load((workflows / "ci.yaml").read_text(encoding="utf-8"))
    assert ci["concurrency"]["group"] == "ci-${{ github.ref }}"
    for job in ("lint", "tests"):
        target = ci["jobs"][job]["uses"].removeprefix("./.github/workflows/")
        assert (workflows / target).is_file()
    assert f"python -m {PACKAGE} health" in json.dumps(ci["jobs"]["docker"])


# Paths that exist only when a module is selected, relative to the project root.
MODULE_PATHS = {
    "data-engineering": ["src/{pkg}/data_engineering/quality/checks.py", "sql/README.md"],
    "data-science": ["src/{pkg}/data_science/statistics/descriptive.py"],
    "mlops": ["src/{pkg}/mlops/drift_detection/psi.py"],
    "streaming": ["src/{pkg}/streaming/schemas/event.py"],
    "genai": ["src/{pkg}/ai/llm/providers/base.py", "prompts/system/assistant.md"],
    "rag": ["src/{pkg}/ai/rag/chunking/text_chunker.py", "knowledge_base/README.md"],
    "agentic": ["src/{pkg}/ai/agents/tools/registry.py"],
}
# What each selection implies: RAG and agentic projects also get the AI core.
IMPLIED = {"rag": {"genai"}, "agentic": {"genai"}}


@pytest.mark.parametrize(
    "selection",
    [(key,) for key in MODULE_PATHS] + [("rag", "agentic"), ("data-engineering", "mlops")],
    ids=lambda s: "+".join(s),
)
def test_selected_modules_only(tmp_path: Path, selection: tuple[str, ...]) -> None:
    names = normalize_project_name("selected-app")
    project = ProjectGenerator().generate(names, tmp_path, modules=selection).target
    expected = set(selection).union(*(IMPLIED.get(key, set()) for key in selection))

    for key, paths in MODULE_PATHS.items():
        for relative in paths:
            path = project / relative.format(pkg=names.package_name)
            assert path.is_file() == (key in expected), f"{key}: {relative}"

    # The foundation is always present.
    for relative in ("Dockerfile", "configs/base.yaml", "src/selected_app/main.py"):
        assert (project / relative).is_file()

    uses_ai = bool(expected & {"genai", "rag", "agentic"})
    dockerfile = (project / "Dockerfile").read_text(encoding="utf-8")
    assert ("COPY --chown=app:app prompts ./prompts" in dockerfile) == uses_ai
    extras = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "optional-dependencies"
    ]
    assert ("ai" in extras) == uses_ai
    assert ("streaming" in extras) == ("streaming" in expected)
    assert "api" in extras
    readme = (project / "README.md").read_text(encoding="utf-8")
    assert f"Modules included: `{'`, `'.join(names_in_order(selection))}`." in readme


def names_in_order(selection: tuple[str, ...]) -> list[str]:
    """Selected keys in the canonical order used by plinthkit."""
    return [key for key in ALL_MODULES if key in selection]


@pytest.mark.slow
@pytest.mark.skipif(shutil.which("uv") is None, reason="uv is not installed")
@pytest.mark.parametrize(
    ("raw_name", "selection"),
    [
        # The longest allowed name proves formatting holds for long package names.
        ("enterprise-knowledge-retrieval-augmented-platform", ()),
        ("pipeline-only", ("data-engineering",)),
        ("model-ops", ("mlops",)),
        ("assistant", ("rag", "agentic")),
    ],
    ids=["all-modules", "data-engineering", "mlops", "rag+agentic"],
)
def test_generated_project_passes_its_own_checks(
    tmp_path: Path, raw_name: str, selection: tuple[str, ...]
) -> None:
    """Install a generated project and run its tests, linter and formatter check."""
    names = normalize_project_name(raw_name[:MAX_NAME_LENGTH])
    project = ProjectGenerator().generate(names, tmp_path, modules=selection).target

    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["uv", *args], cwd=project, capture_output=True, text=True, timeout=900, check=False
        )

    for command in (
        ("sync",),
        ("run", "pytest", "-q"),
        ("run", "ruff", "check", "."),
        ("run", "ruff", "format", "--check", "."),
        ("run", "python", "-m", names.package_name, "health"),
        ("run", "python", "scripts/health_check.py"),
    ):
        result = run(*command)
        assert result.returncode == 0, f"uv {' '.join(command)}\n{result.stdout}\n{result.stderr}"

    info = run("run", "python", "-m", names.package_name)
    assert json.loads(info.stdout)["app_name"] == names.directory_name
