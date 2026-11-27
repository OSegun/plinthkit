# plinthkit

**Production-ready project scaffolding.**

plinthkit generates a complete, standardised project for data engineering,
data science, machine learning, MLOps and AI engineering (generative AI,
retrieval-augmented generation (RAG) and agents), including streaming. It asks
for one thing only, the project name, and applies tested conventions for
everything else. An optional `--type` flag narrows the project to the modules
you need, for example only RAG, or MLOps plus data engineering.

A plinth is the solid base a column stands on. plinthkit lays that base so a
project starts from working code, configuration, tests, containers, CI and
deployment templates instead of an empty folder.

## Contents

- [What it generates](#what-it-generates)
- [Installation](#installation)
- [Usage](#usage)
- [Example generated structure](#example-generated-structure)
- [Architecture](#architecture)
- [Development setup](#development-setup)
- [Testing](#testing)
- [Building distributions](#building-distributions)
- [Publishing to PyPI](#publishing-to-pypi)
- [Troubleshooting](#troubleshooting)

## What it generates

Every project contains:

- **A layered Python package** in `src/<package>/`: `core`, `domain`,
  `application`, `infrastructure` and `interfaces`, plus capability packages
  for `data_engineering`, `data_science`, `mlops`, `ai` and `streaming`.
- **Working starter code**: layered YAML settings validated with Pydantic, JSON
  logging, an HTTP server with `/health`, `/ready` and `/metrics`, a CSV source,
  data quality checks, descriptive statistics, classification metrics, drift
  detection (PSI), text chunking, a keyword retriever, an offline LLM provider,
  prompt templates, PII redaction and stream windowing.
- **Tests** that pass on a fresh project: unit, integration and end-to-end.
- **Configuration** for development, staging and production, plus logging and
  model settings.
- **Containers**: a multi-stage, non-root `Dockerfile` and a `docker-compose.yaml`
  with optional Prometheus monitoring.
- **CI**: GitHub Actions for lint, tests on Python 3.11 to 3.13, and an image
  build with a health check.
- **Deployment templates**: Kubernetes (Kustomize) and cloud-neutral Terraform
  with clearly marked placeholders. No cloud provider is assumed and no secrets
  are required.
- **Documentation**: README, architecture overview, development guide,
  deployment guide, runbook and Architecture Decision Records (ADRs).

The generated project depends only on `pydantic`, `pydantic-settings`,
`python-dotenv` and `pyyaml`. Heavier libraries (pandas, scikit-learn, MLflow,
FastAPI, Kafka clients) are optional extras, documented but not installed.

## Installation

plinthkit needs Python 3.11 or newer.

With uv (recommended; installs the command in its own isolated environment):

```bash
uv tool install plinthkit
```

```bash
uv tool install https://github.com/OSegun/plinthkit.git
```

With pip:

```bash
pip install plinthkit
```

From a local checkout of this repository:

```bash
uv tool install .        # or: pip install .
```

> plinthkit is not yet published on PyPI. Until it is, install from a
> checkout or from a built wheel: `uv tool install dist/plinthkit-0.1.0-py3-none-any.whl`.

## Usage

```bash
plinthkit
```

```text
================================================
        PLINTHKIT  -  PROJECT SCAFFOLDER
================================================

Enter your project name: Customer-Intelligence-Platform

Project: customer-intelligence-platform
Package: customer_intelligence_platform
Modules: all (default)

[✓] Creating project structure
[✓] Creating configuration files
[✓] Creating application modules
[✓] Creating tests
[✓] Creating data engineering modules
[✓] Creating data science modules
[✓] Creating MLOps modules
[✓] Creating AI engineering core modules
[✓] Creating RAG modules
[✓] Creating agentic AI modules
[✓] Creating streaming modules
[✓] Creating Docker, CI/CD and deployment templates
[✓] Creating documentation
[✓] Validating generated files

Project successfully created!

Location: ./customer-intelligence-platform
Files created: ...

Next steps:

  cd customer-intelligence-platform
  uv sync
  uv run pytest
  uv run python -m customer_intelligence_platform

Happy building!
```

The project is created in the current directory. The name can also be passed
as an argument, which skips the prompt (useful in scripts):

```bash
plinthkit customer-intelligence-platform
plinthkit --version
```

### Choosing project types (optional)

Without `--type`, every module is generated. With `--type` (short form `-t`),
only the selected modules are generated, on top of the foundation every project
gets: configuration, the layered core package, tests, Docker, CI/CD,
Kubernetes, Terraform, monitoring and documentation.

```bash
plinthkit churn-pipeline --type data-engineering
plinthkit support-bot --type rag --type agentic      # several types: repeat the flag
plinthkit support-bot -t rag,agentic                 # or separate them with commas
plinthkit --type mlops                               # the flag also works with the prompt
```

| Type               | Generates                                                                                             | Aliases  |
| ------------------ | ----------------------------------------------------------------------------------------------------- | -------- |
| `data-engineering` | `data_engineering/` (ingestion, transformation, loading, quality, validation) and `sql/`              | `de`     |
| `data-science`     | `data_science/` (preprocessing, exploration, features, statistics, visualisation, reporting)          | `ds`     |
| `mlops`            | `mlops/` (training, evaluation, inference, registry, serving, monitoring, drift)                      | `ml`     |
| `streaming`        | `streaming/` (producers, consumers, processors, schemas, connectors)                                  |          |
| `genai`            | `ai/` core: LLM providers, prompts, evaluation, guardrails, observability; `prompts/`, `evaluations/` | `llm`    |
| `rag`              | the `ai/` core plus `ai/rag/` (chunking, embeddings, retrieval, reranking) and `knowledge_base/`      |          |
| `agentic`          | the `ai/` core plus `ai/agents/` (tools, workflows, memory, orchestration)                            | `agents` |

Type names ignore case, and underscores or spaces work in place of hyphens
(`Data_Engineering` works). An unknown type stops plinthkit before it asks for
the name, and lists the valid choices. Shared files such as the README,
`pyproject.toml` optional extras and the Dockerfile adapt to the selection.

### Project names

One name produces three forms:

| Input                            | Directory                        | Python package                   | Display name                     |
| -------------------------------- | -------------------------------- | -------------------------------- | -------------------------------- |
| `Customer-Intelligence-Platform` | `customer-intelligence-platform` | `customer_intelligence_platform` | `Customer Intelligence Platform` |
| `rag assistant`                  | `rag-assistant`                  | `rag_assistant`                  | `Rag Assistant`                  |
| `RAG_Assistant`                  | `rag-assistant`                  | `rag_assistant`                  | `RAG Assistant`                  |

Rules: letters, digits, spaces, hyphens, underscores and dots; must start with
a letter; at most 50 characters. Names that would break imports are rejected
with an explanation, for example Python keywords (`class`), standard-library
modules (`json`, `logging`), dependency names (`pydantic`) and Windows device
names (`con`).

### Safety

- An existing directory is never overwritten; plinthkit stops with an error.
- Files are generated in a hidden staging folder and moved into place only
  after every file is written and validated. On any failure the staging folder
  is removed, so no half-generated project is left behind.
- Generated Python, YAML, TOML and JSON files are parsed before the project is
  moved into place.
- No network requests, no `git init`, no secrets written.
- Output is deterministic: the same name produces the same files. Set
  `SOURCE_DATE_EPOCH` (a Unix timestamp) to fix the copyright year as well.

## Example generated structure

```text
customer-intelligence-platform/
├── configs/            base, development, staging, production, logging, model
├── data/               raw, external, interim, processed, curated
├── docs/               architecture, development, deployment, decisions
├── evaluations/        datasets, benchmarks, reports
├── experiments/
├── knowledge_base/     documents, processed, metadata
├── models/             artifacts, checkpoints, metadata
├── monitoring/         logging, metrics (Prometheus), tracing
├── pipelines/          ingestion, transformation, training, evaluation, inference, orchestration
├── prompts/            system, user, templates
├── scripts/            setup.sh, health_check.py
├── sql/                ddl, dml, transformations, analytics
├── src/customer_intelligence_platform/
│   ├── core/           config, logging, exceptions, constants
│   ├── domain/         entities, interfaces, schemas, services
│   ├── application/    services, use_cases, orchestration
│   ├── infrastructure/ database, storage, cloud, messaging, external_apis
│   ├── interfaces/     api, cli, consumers
│   ├── data_engineering/  ingestion (batch, streaming, connectors), transformation
│   │                      (staging, intermediate, marts), extraction, loading, quality, validation
│   ├── data_science/   preprocessing, exploratory_analysis, feature_engineering,
│   │                   statistics, visualization, reporting
│   ├── mlops/          training, evaluation, inference, feature_store, model_registry,
│   │                   model_serving, model_monitoring, drift_detection
│   ├── ai/             llm (providers, clients, prompts), rag (ingestion, chunking,
│   │                   embeddings, retrieval, reranking), agents (tools, workflows,
│   │                   memory, orchestration), evaluation, guardrails, observability
│   └── streaming/      producers, consumers, processors, schemas, connectors
├── tests/              unit, integration, e2e
├── deployments/        docker, kubernetes, terraform, ci_cd
├── .github/workflows/  ci.yaml, tests.yaml, lint.yaml
├── .env.example  .gitignore  .dockerignore  Dockerfile  docker-compose.yaml
└── Makefile  pyproject.toml  README.md  LICENSE
```

## Architecture

```text
src/plinthkit/
├── main.py            console-script entry point (plinthkit = plinthkit.main:app)
├── cli/               Typer app, the create workflow, the single prompt
├── core/              constants, exceptions, logging, Pydantic models, project types
├── generator/         engine (orchestration), renderer (Jinja2), filesystem
│                      (staging, atomic move, cleanup), validator (pre/post checks)
├── utils/             naming, template paths, console output
└── templates/         template groups: everything that is generated
```

The engine contains no knowledge of what a project looks like. Everything that
is generated comes from **template groups** in `src/plinthkit/templates/`.
Each group has a `manifest.yaml` (progress label, order, empty directories,
Python packages) and a `files/` folder mirrored into the project. Adding or
changing a group needs no Python changes; see
[docs/templates.md](docs/templates.md).

Templates live inside the package, not at the repository root, so they are
always included in the wheel and found through `importlib.resources` after
installation, wherever plinthkit is run from. More detail is in
[docs/architecture.md](docs/architecture.md).

## Development setup

```bash
git clone https://github.com/OSegun/plinthkit.git
cd plinthkit
uv sync                     # creates .venv with plinthkit (editable) and dev tools
uv run plinthkit --version
```

## Testing

```bash
uv run pytest                    # everything
uv run pytest -m "not slow"      # skip packaging and generated-project runs
uv run ruff check .
uv run ruff format --check .
```

The `slow` tests build the wheel and source distribution, install the wheel
into a fresh virtual environment, run the installed command from an unrelated
directory, and run a generated project's own test suite and linters. They need
`uv` on `PATH`, and network access the first time dependencies are downloaded.

## Building distributions

```bash
uv build
```

This writes `dist/plinthkit-<version>.tar.gz` (source distribution) and
`dist/plinthkit-<version>-py3-none-any.whl` (wheel). Both include every
template; `tests/integration/test_packaging.py` checks this.

## Publishing to PyPI

1. Update `version` in `pyproject.toml`.
2. Build: `uv build`.
3. Upload to TestPyPI first and install from it to check the release:

   ```bash
   uv publish --publish-url https://test.pypi.org/legacy/ --token <testpypi-token>
   uv tool install --index-url https://test.pypi.org/simple/ \
       --extra-index-url https://pypi.org/simple/ plinthkit
   ```

4. Publish: `uv publish --token <pypi-token>`. Tokens are created in the PyPI
   account settings; never commit them.

## Troubleshooting

| Problem                                        | Cause and fix                                                                               |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------- |
| `plinthkit: command not found`                 | The tool directory is not on `PATH`. Run `uv tool update-shell` and open a new terminal.    |
| `Directory '<name>' already exists`            | plinthkit never overwrites. Choose another name or move the existing folder.                |
| `Project name contains unsupported characters` | Use letters, digits, spaces, hyphens, underscores or dots.                                  |
| `... is a Python standard-library module`      | The package would shadow a built-in module. Make the name more specific, e.g. `json-tools`. |
| `Permission denied`                            | Run plinthkit in a folder you can write to.                                                 |
| `Bundled templates were not found`             | The installation is incomplete. Reinstall: `uv tool install --reinstall plinthkit`.         |
| Generated `docker build` fails on `uv.lock`    | Run `uv lock` in the generated project first; the image installs locked versions.           |
| `make` not found on Windows                    | Use Git Bash or WSL, or run the commands listed in the `Makefile` directly.                 |

Set `PLINTHKIT_LOG_LEVEL=DEBUG` for diagnostic logs.

## Licence

MIT. See [LICENSE](LICENSE). Generated projects carry their own proprietary
licence file, which project owners can replace.
