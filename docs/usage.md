# Using plinthkit

## Create a project

```bash
cd ~/projects            # the project folder is created here
plinthkit
```

Type the project name when asked. plinthkit asks nothing else.

To skip the prompt (for scripts or CI):

```bash
plinthkit "Customer Intelligence Platform"
```

## Choose project types (optional)

By default every module is generated. `--type` (or `-t`) limits generation to
the selected types. Repeat it or separate values with commas:

```bash
plinthkit support-bot --type rag --type agentic
plinthkit support-bot -t rag,agentic
plinthkit feature-pipeline -t data-engineering,mlops
```

| Type | Adds | Aliases |
|---|---|---|
| `data-engineering` | `src/<package>/data_engineering/`, `sql/` | `de` |
| `data-science` | `src/<package>/data_science/` | `ds` |
| `mlops` | `src/<package>/mlops/` | `ml` |
| `streaming` | `src/<package>/streaming/` | |
| `genai` | AI core: `ai/llm`, `ai/evaluation`, `ai/guardrails`, `ai/observability`, `prompts/`, `evaluations/` | `llm` |
| `rag` | AI core plus `ai/rag/`, `knowledge_base/` | |
| `agentic` | AI core plus `ai/agents/` | `agents` |

Every project, whatever the types, includes the foundation: `configs/`,
`data/`, `models/`, `pipelines/`, the layered package (`core`, `domain`,
`application`, `infrastructure`, `interfaces`), tests, Docker, CI/CD,
Kubernetes, Terraform, monitoring and documentation.

Type names ignore case, and underscores or spaces work in place of hyphens.
An unknown type stops plinthkit before it asks for the name.

## Naming rules

| Rule | Why |
|---|---|
| Letters, digits, spaces, `-`, `_`, `.` only | Safe on every operating system |
| Starts with a letter | Python package names cannot start with a digit |
| At most 50 characters | Keeps Kubernetes names within their 63-character limit |
| Not a Python keyword (`class`, `match`) | The package could not be imported |
| Not a standard-library module (`json`, `logging`) | The package would shadow it |
| Not `src`, `tests`, `pydantic`, `yaml` and similar | Clashes with project folders or dependencies |
| Not a Windows device name (`con`, `nul`, `com1`) | Windows cannot create these folders |

Spaces, underscores and dots become hyphens in the directory name and
underscores in the package name. Capitals are lowered, except in the display
name, where acronyms such as `RAG` are kept.

## After generation

```bash
cd customer-intelligence-platform
uv sync                  # installs dependencies, writes uv.lock
uv run pytest            # all generated tests pass
uv run python -m customer_intelligence_platform
uv run python -m customer_intelligence_platform serve
```

Commit `uv.lock`: the Dockerfile and CI install from it.

## Options

| Option | Effect |
|---|---|
| `NAME` (argument) | Use this name instead of prompting |
| `--type TYPE`, `-t TYPE` | Generate only these project types (repeatable, comma-separated) |
| `--version` | Print the version |
| `--help` | Show help |

| Environment variable | Effect |
|---|---|
| `PLINTHKIT_LOG_LEVEL=DEBUG` | Diagnostic logs on stderr |
| `SOURCE_DATE_EPOCH=<unix time>` | Fix the copyright year for reproducible output |

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Project created |
| 1 | Invalid name or type, existing directory, template or write error (nothing written) |
| 130 | Cancelled (nothing written) |
