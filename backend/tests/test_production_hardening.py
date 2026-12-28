"""Production lockdown tests: hidden API docs, no client-controlled rate limits, no public default secrets."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

_PROBE = r"""
import json, sys
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.config import get_settings
from backend.app.middleware import rate_limiter

out = {}
with TestClient(app) as c:
    out["docs"] = c.get("/docs").status_code
    out["redoc"] = c.get("/redoc").status_code
    out["openapi"] = c.get("/openapi.json").status_code
    out["health"] = c.get("/health").json()
    rate_limiter.reset()
    codes = []
    for _ in range(25):
        r = c.post("/api/v1/auth/login", json={"email": "x@example.com", "password": "nope"},
                   headers={"X-Test-Rate-Limit": "100000"})
        codes.append(r.status_code)
    out["login_codes"] = codes
    out["csp"] = c.get("/health").headers.get("content-security-policy", "")
    s = get_settings()
    out["jwt_default"] = s.jwt_secret == "valueos-dev-change-this-secret-in-production-2026"
    out["admin_default"] = s.admin_password == "ValueOS@2026!"
    out["origins"] = s.public_origins()
print("@@" + json.dumps(out))
"""


def _run_probe(tmp_path: Path, env_overrides: dict) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in {"ENV", "ENVIRONMENT", "PROFIBUIS_ENV", "VALUEOS_JWT_SECRET", "VALUEOS_ADMIN_PASSWORD"}}
    env.update({"DATABASE_PATH": str(tmp_path / "prod.db"), "PYTHONPATH": str(REPO_ROOT)})
    env.update(env_overrides)
    proc = subprocess.run(
        [sys.executable, "-c", _PROBE], cwd=str(REPO_ROOT), env=env, capture_output=True, text=True, timeout=180
    )
    assert proc.returncode == 0, proc.stderr[-2000:]
    line = next(l for l in proc.stdout.splitlines() if l.startswith("@@"))
    return json.loads(line[2:])


def test_environment_variable_production_hides_docs(tmp_path):
    out = _run_probe(tmp_path, {"ENVIRONMENT": "production"})
    assert out["docs"] == 404
    assert out["redoc"] == 404
    assert out["openapi"] == 404


def test_production_mode_hides_docs_and_hardens_secrets(tmp_path):
    out = _run_probe(tmp_path, {"ENV": "production", "CUSTOM_DOMAIN": "profibuis.com"})
    assert out["docs"] == 404
    assert out["redoc"] == 404
    assert out["openapi"] == 404
    assert out["health"]["status"] == "ok"
    assert out["health"]["environment"] == "production"
    # Client-supplied X-Test-Rate-Limit is ignored: the 20/min login brute-force limit still applies.
    assert 429 in out["login_codes"]
    assert out["login_codes"].index(429) == 20
    # Publicly known development credentials are never used in production.
    assert out["jwt_default"] is False
    assert out["admin_default"] is False
    assert (tmp_path / ".jwt_secret").is_file()
    # One-step custom domain binding flows into CORS/CSP.
    assert "https://profibuis.com" in out["origins"]
    assert "https://www.profibuis.com" in out["origins"]
    assert "https://profibuis.com" in out["csp"]


def test_development_mode_keeps_docs_for_local_engineering(tmp_path):
    out = _run_probe(tmp_path, {})
    assert out["docs"] == 200
    assert out["openapi"] == 200
    assert out["health"]["environment"] == "development"
