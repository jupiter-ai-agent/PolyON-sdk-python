"""Health check handler — works with any Python web framework."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Callable


class HealthChecker:
    """Manages named health checks."""

    def __init__(self):
        self._checks: dict[str, Callable[[], None]] = {}

    def add(self, name: str, fn: Callable[[], None]):
        """Register a health check. fn should raise on failure."""
        self._checks[name] = fn

    def check(self) -> tuple[bool, dict]:
        """Run all checks. Returns (is_healthy, results_dict)."""
        results = {}
        healthy = True
        for name, fn in self._checks.items():
            try:
                fn()
                results[name] = "ok"
            except Exception as e:
                results[name] = str(e)
                healthy = False
        return healthy, results

    def json_response(self) -> tuple[int, str]:
        """Returns (status_code, json_body) for HTTP response."""
        healthy, results = self.check()
        body = {
            "status": "ok" if healthy else "error",
            "checks": results,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        code = 200 if healthy else 503
        return code, json.dumps(body)


def health_response() -> tuple[int, str]:
    """Simple health response with no checks (always 200)."""
    body = {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return 200, json.dumps(body)
