"""Command-line argument parser for ``python -m <package>``."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    """Build the parser for the info, health and serve commands."""
    parser = argparse.ArgumentParser(description="Application command-line interface.")
    commands = parser.add_subparsers(dest="command")

    commands.add_parser("info", help="Show application information (default).")
    commands.add_parser("health", help="Run health checks; exit code 1 if unhealthy.")

    serve = commands.add_parser("serve", help="Start the HTTP server.")
    serve.add_argument("--host", help="Interface to bind (default: from settings).")
    serve.add_argument("--port", type=int, help="Port to listen on (default: from settings).")
    return parser
