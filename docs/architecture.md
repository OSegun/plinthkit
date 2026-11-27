# plinthkit architecture

## Goals

1. **One question.** The user supplies a project name; everything else follows
   conventions.
2. **Templates, not code.** What gets generated is data (template groups), so
   maintainers change templates without touching the engine.
3. **Safe by default.** Never overwrite, never leave partial output, never
   write secrets, never touch the network.
4. **Works after installation.** Templates ship inside the package and are
   found through `importlib.resources`.

## Modules

```text
src/plinthkit/
├── main.py                 entry point: `plinthkit = "plinthkit.main:app"`
├── __main__.py             `python -m plinthkit`
├── cli/
│   ├── app.py              Typer app: optional NAME argument, --type, --version
│   ├── commands.py         create workflow: banner -> types -> name -> generate -> summary
│   └── prompts.py          the single prompt, with up to 3 attempts
├── core/
│   ├── config.py           Pydantic models: TemplateGroupManifest, TemplateContext
│   ├── constants.py        every fixed value (name rules, template layout, defaults)
│   ├── exceptions.py       PlinthkitError and its subclasses
│   ├── logger.py           diagnostic logging (PLINTHKIT_LOG_LEVEL)
│   └── modules.py          project types for --type: keys, labels, aliases, parsing
├── generator/
│   ├── engine.py           loads groups, renders into staging, validates, promotes
│   ├── renderer.py         Jinja2 with StrictUndefined; LF line endings
│   ├── filesystem.py       staging directory, atomic rename, cleanup
│   └── validator.py        target checks, collision checks, output parsing
├── utils/
│   ├── naming.py           raw name -> directory, package and display names
│   ├── paths.py            template root; template path -> output path
│   └── console.py          Rich output: banner, steps, summary, errors
└── templates/              template groups (see docs/templates.md)
```

Dependencies point inwards: `cli` uses `generator` and `utils`; `generator`
uses `core` and `utils`; `core` depends on nothing inside plinthkit. The
engine does not import Rich: progress is reported through a `step` callback
that the CLI supplies, so the engine can be used from tests or other tools.

## Generation sequence

1. **Parse `--type` values** (`core.modules.parse_modules`). Unknown types
   raise `InvalidModuleError` before the name is asked for. No types means
   every module.
2. **Validate the name** (`utils.naming`). Rejected names raise
   `InvalidProjectNameError` with a reason.
3. **Check the target** does not exist (`validator.ensure_target_available`).
4. **Load and validate template groups** (`engine.load_template_groups`):
   each `manifest.yaml` is parsed into a `TemplateGroupManifest`. Every group
   is validated, then only groups whose `modules` match the selection (or that
   have no `modules`) are kept. The selection is passed to templates as
   `modules`, `uses_ai` and `uses_data`.
5. **Create a staging directory** next to the target:
   `.<name>-XXXX.plinthkit-tmp`.
6. **Render each group in order** into staging. For each file, the output
   path is computed (`utils.paths.output_path_for`), checked for collisions
   with other groups, rendered or copied, and written. Then `.gitkeep` files
   are written for empty directories, and `__init__.py` files for declared
   packages.
7. **Validate the output** (`validator.validate_output`): Python compiles,
   YAML, TOML and JSON parse, every module's package has an `__init__.py`,
   and every relative import resolves.
8. **Promote**: rename staging to the target name (one operation on one file
   system), after checking again that the target does not exist.
9. On **any** failure, including Ctrl+C, the staging directory is deleted.

## Error handling

| Exception | Raised when | CLI exit code |
|---|---|---|
| `InvalidProjectNameError` | The name breaks a naming rule | 1 |
| `InvalidModuleError` | A `--type` value is not a known project type | 1 |
| `TargetExistsError` | The target directory exists | 1 |
| `TemplateError` | A manifest is invalid, a template fails to render, two groups produce one file | 1 |
| `GenerationError` | Writing fails (permissions, disk) | 1 |
| `OutputValidationError` | A generated file does not parse | 1 |
| `KeyboardInterrupt` / end of input | The user cancels | 130 |

Unexpected exceptions are not caught, so genuine bugs show a traceback.

## Determinism

Templates are processed in a fixed order (groups by `order` then name, files
by path), and the only time-dependent value is the copyright year. Setting
`SOURCE_DATE_EPOCH` fixes the year, making output byte-for-byte reproducible;
`tests/unit/test_engine.py` checks this.

## Design decisions

* **Templates inside the package** (`src/plinthkit/templates/`) rather than at
  the repository root. Package data is always included in wheels and is found
  with `importlib.resources`, so the installed tool works from any directory.
* **`dot-` prefix for dotfiles.** Hidden files are easy to lose in packaging
  and in file browsers; `dot-gitignore` is unambiguous.
* **`.j2` suffix marks rendered files.** Other files (GitHub Actions
  workflows, Prometheus rules) contain `{{ }}` syntax of their own and are
  copied unchanged.
* **Standard-library HTTP server in generated projects.** Health, readiness
  and metrics endpoints work with no web framework; FastAPI is an optional
  extra.
* **Relative imports inside generated packages and exploded imports in
  generated tests.** Generated code is then formatted identically whatever the
  project name's length.
