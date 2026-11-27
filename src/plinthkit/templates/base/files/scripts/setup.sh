#!/usr/bin/env bash
# One-time local setup: checks for uv, installs dependencies, creates .env
# from .env.example and runs the health check.
set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is not installed. Install it from https://docs.astral.sh/uv/getting-started/installation/" >&2
  exit 1
fi

echo "Installing dependencies..."
uv sync

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example. Edit it to set local values."
fi

echo "Running health check..."
uv run python scripts/health_check.py

echo "Setup complete."
