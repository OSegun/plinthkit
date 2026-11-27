# CI/CD

CI (continuous integration) checks every change automatically. CD
(continuous delivery) packages and releases changes that pass.

## What runs today

The workflows live in `.github/workflows/`, where GitHub Actions expects them.

| Workflow | Trigger | What it does |
|---|---|---|
| `ci.yaml` | Push to `main`, pull requests, manual | Runs lint and tests, then builds the image and runs its health check |
| `lint.yaml` | Called by `ci.yaml`, manual | `ruff check` and `ruff format --check` |
| `tests.yaml` | Called by `ci.yaml`, manual | `pytest` with coverage on Python 3.11, 3.12 and 3.13 |

The workflows use `uv sync --locked`, so `uv.lock` must be committed.
Nothing is pushed or deployed, so no secrets are required.

## Adding delivery

When a container registry and a target environment are chosen:

1. Store credentials as GitHub Actions secrets (never in the repository).
2. Add a job to `ci.yaml` that runs only on `main`, logs in to the registry,
   and pushes the image tagged with the commit SHA (the commit's unique ID).
3. Add a deploy job that updates the image in `deployments/kubernetes/` (or
   runs `terraform apply`), protected by a GitHub environment that requires
   approval for production.
