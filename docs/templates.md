# Adding and changing templates

Everything plinthkit generates comes from **template groups** in
`src/plinthkit/templates/`. Changing what is generated never requires a change
to the engine.

## Anatomy of a template group

```text
src/plinthkit/templates/<group>/
├── manifest.yaml
└── files/
    └── ... mirrored into the generated project
```

### manifest.yaml

```yaml
label: Creating MLOps modules   # progress line shown by the CLI
order: 50                       # groups run in ascending order
modules: [mlops]                # optional: project types that switch this group on
directories:                    # optional: empty folders, kept with .gitkeep
  - models/artifacts
packages:                       # optional: Python packages under src/<package>/
  mlops: MLOps - train, evaluate, register, serve and monitor models
  mlops/training: Model training and reproducibility
```

* `directories` are created empty with a `.gitkeep`. Do not list a folder that
  also receives files from templates; validation rejects it.
* Each entry in `packages` gets an `__init__.py` whose docstring is the
  description, unless the group's `files/` already provides one. Every parent
  package must be listed too; validation reports a missing `__init__.py`.
* `modules` ties the group to project types selected with `--type`. A group
  without `modules` is part of every project. A group with
  `modules: [genai, rag, agentic]` is generated when any of those is selected,
  which is how RAG and agentic projects share the AI core group. Without
  `--type`, every group is generated. Valid keys are defined in
  `src/plinthkit/core/modules.py`.
* Unknown keys, unknown modules, absolute paths, `..` and backslashes are
  rejected.

### Groups and the types that select them

| Group | `modules` |
|---|---|
| `base`, `configuration`, `application`, `tests`, `deployment`, `documentation` | none (always) |
| `data_engineering` | `data-engineering` |
| `data_science` | `data-science` |
| `mlops` | `mlops` |
| `ai_engineering` (AI core) | `genai`, `rag`, `agentic` |
| `rag` | `rag` |
| `agents` | `agentic` |
| `streaming` | `streaming` |

### Adding a project type

1. Add the key and label to `MODULES` in `src/plinthkit/core/modules.py`
   (and an alias in `_ALIASES` if useful).
2. Create a template group whose manifest lists `modules: [<new-key>]`.
3. Make shared templates (README, `pyproject.toml` extras) mention it with
   `{% if "<new-key>" in modules %}` where needed.
4. Add the key to the tests in `tests/integration/test_generated_project.py`.

### files/

Paths under `files/` become paths in the project, with three rules:

| Template path | Output path | Rule |
|---|---|---|
| `src/__package__/main.py.j2` | `src/my_app/main.py` | `__package__` becomes the package name |
| `dot-gitignore` | `.gitignore` | a leading `dot-` becomes `.` |
| `README.md.j2` | `README.md` | `.j2` files are rendered with Jinja2, then the suffix is removed |
| `dot-github/workflows/lint.yaml` | `.github/workflows/lint.yaml` | files without `.j2` are copied unchanged |

Use a plain (non-`.j2`) file whenever no variables are needed. This avoids
clashes with files that use `{{ }}` themselves, such as GitHub Actions
workflows. Inside a `.j2` file, write such syntax as a string expression,
for example `{{ "${{ github.ref }}" }}`, or wrap it in
`{% raw %}...{% endraw %}` in the middle of a line.

Jinja2 runs with `trim_blocks` and `lstrip_blocks`: a line holding only a
block tag such as `{% if uses_ai %}` disappears from the output, including its
newline. Put conditional lines between tags on their own lines:

```text
{% if "streaming" in modules %}
streaming = ["confluent-kafka>=2.4"]
{% endif %}
```

## Template variables

| Variable | Example | Meaning |
|---|---|---|
| `project_name` | `customer-intelligence-platform` | Directory and distribution name |
| `package_name` | `customer_intelligence_platform` | Python import name |
| `display_name` | `Customer Intelligence Platform` | Human-readable title |
| `year` | `2026` | Copyright year (`SOURCE_DATE_EPOCH` aware) |
| `version` | `0.1.0` | Initial project version |
| `min_python` | `3.11` | Lowest supported Python |
| `docker_python` | `3.12` | Python version in the container image |
| `env_prefix` | `APP_` | Prefix for environment variables |
| `modules` | `("rag", "agentic")` | Selected project types; every type when `--type` is not used |
| `uses_ai` | `True` | `genai`, `rag` or `agentic` is selected |
| `uses_data` | `False` | `data-engineering` or `data-science` is selected |

An undefined variable is an error (Jinja2 `StrictUndefined`), so a typo fails
generation instead of producing an empty value. Variables are defined in
`TemplateContext` in `src/plinthkit/core/config.py`.

## Writing Python templates

* Inside `src/__package__/`, use **relative imports** (`from ...core.config
  import Settings`). The code then needs no variables and can usually be a
  plain `.py` file.
* In generated tests and scripts, import the package with an **exploded
  import** and a trailing comma, so `ruff format` leaves it unchanged for any
  name length:

  ```python
  from {{ package_name }}.core.config import (
      load_settings,
  )
  ```

* Target Python 3.11 (no 3.12-only syntax such as `class Box[T]:`).
* Generated code must pass the generated project's `ruff check`,
  `ruff format --check` and `pytest`.

## Adding a group: example

1. Create `src/plinthkit/templates/observability/manifest.yaml`:

   ```yaml
   label: Creating observability modules
   order: 75
   packages:
     observability: Tracing and metrics helpers
   ```

2. Add `src/plinthkit/templates/observability/files/src/__package__/observability/tracing.py`.
3. Add a test under `files/tests/unit/` (as a `.j2` file if it imports the package).
4. Run plinthkit's tests:

   ```bash
   uv run pytest
   ```

   The bundled-template tests generate a project and validate every file. The
   slow test installs a generated project and runs its own suite and linters.

## Checks that protect templates

| Check | Where |
|---|---|
| Manifest schema | `core/config.py` (`TemplateGroupManifest`) |
| Two groups writing the same file | `generator/validator.py` (`ensure_no_collisions`) |
| Undefined template variables | `generator/renderer.py` (`StrictUndefined`) |
| Generated Python, YAML, TOML, JSON parse | `generator/validator.py` (`validate_output`) |
| Missing `__init__.py`, unresolved relative imports | `generator/validator.py` |
| Generated project's own tests, lint and format pass | `tests/integration/test_generated_project.py` (slow) |
| Templates present in wheel and sdist | `tests/integration/test_packaging.py` (slow) |
