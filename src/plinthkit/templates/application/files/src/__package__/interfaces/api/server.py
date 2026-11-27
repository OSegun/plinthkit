"""Minimal HTTP server with health, readiness and metrics endpoints.

Built on the standard library so the project runs without a web framework.
It gives containers and Kubernetes the probes they need:

* ``GET /health``  - 200 when every health check passes, otherwise 503
* ``GET /ready``   - 200 once the server is accepting requests
* ``GET /metrics`` - Prometheus text format (request counts and uptime)

When the project needs a full API, install the ``api`` extra (FastAPI and
Uvicorn) and keep these endpoints.
"""

import json
import logging
import signal
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ...application.services.health import check_health
from ...core.config import Settings

logger = logging.getLogger(__name__)


class Metrics:
    """Thread-safe request counters exported at ``/metrics``."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._started = time.monotonic()
        self._requests: dict[tuple[str, int], int] = {}

    def record(self, path: str, status: int) -> None:
        """Count one request."""
        with self._lock:
            key = (path, status)
            self._requests[key] = self._requests.get(key, 0) + 1

    def render(self) -> str:
        """Return metrics in Prometheus text exposition format."""
        lines = [
            "# HELP app_uptime_seconds Seconds since the server started.",
            "# TYPE app_uptime_seconds gauge",
            f"app_uptime_seconds {time.monotonic() - self._started:.3f}",
            "# HELP app_requests_total HTTP requests by path and status.",
            "# TYPE app_requests_total counter",
        ]
        with self._lock:
            for (path, status), count in sorted(self._requests.items()):
                lines.append(f'app_requests_total{{path="{path}",status="{status}"}} {count}')
        return "\n".join(lines) + "\n"


class _Handler(BaseHTTPRequestHandler):
    settings: Settings
    metrics: Metrics
    known_paths = ("/health", "/ready", "/metrics")

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/health":
            status = check_health(self.settings)
            code = HTTPStatus.OK if status.healthy else HTTPStatus.SERVICE_UNAVAILABLE
            self._send_json(code, status.model_dump())
        elif path == "/ready":
            self._send_json(HTTPStatus.OK, {"status": "ready"})
        elif path == "/metrics":
            self._send(HTTPStatus.OK, self.metrics.render().encode(), "text/plain; version=0.0.4")
        else:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def _send_json(self, code: HTTPStatus, body: dict) -> None:
        self._send(code, json.dumps(body).encode(), "application/json")

    def _send(self, code: HTTPStatus, body: bytes, content_type: str) -> None:
        path = self.path.split("?", 1)[0]
        self.metrics.record(path if path in self.known_paths else "other", int(code))
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        # Route the standard library's access log through logging (signature fixed by stdlib).
        logger.debug("%s - %s", self.address_string(), format % args)


def create_server(
    settings: Settings, host: str | None = None, port: int | None = None
) -> ThreadingHTTPServer:
    """Create (but do not start) the HTTP server. Port 0 picks a free port."""
    handler = type(
        "Handler",
        (_Handler,),
        {"settings": settings, "metrics": Metrics()},
    )
    bind_host = host if host is not None else settings.api.host
    bind_port = port if port is not None else settings.api.port
    return ThreadingHTTPServer((bind_host, bind_port), handler)


def serve(settings: Settings, host: str | None = None, port: int | None = None) -> None:
    """Run the server until interrupted (Ctrl+C or SIGTERM from a container runtime)."""
    server = create_server(settings, host, port)
    bound_host, bound_port = server.server_address[:2]

    if threading.current_thread() is threading.main_thread():

        def _stop(signum: int, _frame: object) -> None:
            raise KeyboardInterrupt

        signal.signal(signal.SIGTERM, _stop)

    logger.info("Serving on http://%s:%s (health: /health)", bound_host, bound_port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Shutting down")
    finally:
        server.server_close()
