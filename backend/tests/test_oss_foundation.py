"""Tests for open-source foundation: durable jobs, tenant isolation, Morph queue, model registry & worker."""

from __future__ import annotations

import os
import pytest
from fastapi.testclient import TestClient

from backend.app.jobs import cancel_job, claim_next_job, complete_job, enqueue_job, fail_job, get_job
from backend.app.main import app
from backend.app.security import create_access_token
from backend.worker import process_one_job


def _auth_header(workspace_id: str, user_id: str, role: str = "owner") -> dict[str, str]:
    tok = create_access_token({"sub": user_id, "workspace_id": workspace_id, "role": role, "full_name": user_id})
    return {"Authorization": f"Bearer {tok}"}


def test_durable_job_lifecycle_idempotency_and_dead_letter(tmp_path):
    db = str(tmp_path / "jobs.db")
    j1 = enqueue_job("ws_a", "system.ping", {"n": 1}, created_by="u1", idempotency_key="idem-1", max_attempts=2, db_path=db)
    j2 = enqueue_job("ws_a", "system.ping", {"n": 1}, created_by="u1", idempotency_key="idem-1", max_attempts=2, db_path=db)
    assert j1["id"] == j2["id"]
    assert j2["deduplicated"] is True

    # Tenant B cannot read or cancel Tenant A's job
    assert get_job("ws_b", j1["id"], db_path=db) is None
    assert cancel_job("ws_b", j1["id"], db_path=db) is None

    claimed = claim_next_job("worker-test", lease_seconds=30, db_path=db)
    assert claimed is not None and claimed["id"] == j1["id"]
    assert claimed["status"] == "RUNNING"
    assert claimed["attempt_count"] == 1

    # Complete succeeds and persists result
    done = complete_job(j1["id"], {"ok": True}, db_path=db)
    assert done["status"] == "COMPLETED"
    assert done["result"]["ok"] is True

    # Non-retryable failure goes directly to FAILED_FINAL dead-letter
    j3 = enqueue_job("ws_a", "morph.generate", {"prompt": "test"}, created_by="u1", max_attempts=2, db_path=db)
    c3 = claim_next_job("worker-test", db_path=db)
    assert c3["id"] == j3["id"]
    f3 = fail_job(j3["id"], "hardware_required", "No GPU worker", retryable=False, db_path=db)
    assert f3["status"] == "FAILED_FINAL"
    assert f3["error_code"] == "hardware_required"


def test_worker_refuses_fake_morph_image(tmp_path, monkeypatch):
    db = str(tmp_path / "worker.db")
    monkeypatch.delenv("MORPH_WORKER_URL", raising=False)
    job = enqueue_job("ws_a", "morph.generate", {"prompt": "Modern clinic banner"}, created_by="u1", db_path=db)
    result = process_one_job("worker-ci", db_path=db)
    assert result is not None
    assert result["id"] == job["id"]
    assert result["status"] == "FAILED_FINAL"
    assert result["error_code"] == "hardware_required"


def test_oss_platform_routes_and_tenant_isolation():
    with TestClient(app) as client:
        # Public workforce endpoint exposes all 12 canonical identities
        wf = client.get("/api/v1/agents/workforce")
        assert wf.status_code == 200
        names = {a["name"] for a in wf.json()["agents"]}
        assert len(names) == 12
        assert {"Morph", "Scout", "Concierge", "Studio", "Command", "Bridge", "Aegis", "Ledger", "Retain", "Pulse", "Sandbox", "Analyst"} == names

        # Capacity & registry require authentication
        assert client.get("/api/v1/system/capacity").status_code == 401
        assert client.get("/api/v1/models/registry").status_code == 401

        hdr_a = _auth_header("ws_oss_a", "usr_a")
        hdr_b = _auth_header("ws_oss_b", "usr_b")

        cap = client.get("/api/v1/system/capacity", headers=hdr_a)
        assert cap.status_code == 200
        assert cap.json()["cpu_cores"] >= 1
        assert cap.json()["paid_apis_blocked"] is True

        reg = client.get("/api/v1/models/registry", headers=hdr_a)
        assert reg.status_code == 200
        assert reg.json()["paid_inference_apis_allowed"] is False

        # Held license model (Qwen/Qwen-Image) must be rejected cleanly
        held = client.post(
            "/api/v1/morph/jobs",
            headers=hdr_a,
            json={"prompt": "Solar roof flyer", "model_id": "morph-qwen-review"},
        )
        assert held.status_code == 400

        # Valid Morph job stays honestly QUEUED and isolated from tenant B
        created = client.post(
            "/api/v1/morph/jobs",
            headers=hdr_a,
            json={"prompt": "Solar roof banner design", "width": 1024, "height": 1024, "idempotency_key": "morph-ci-1"},
        )
        assert created.status_code == 200
        jid = created.json()["id"]
        assert created.json()["status"] == "QUEUED"

        assert client.get(f"/api/v1/jobs/{jid}", headers=hdr_b).status_code == 404
        assert client.post(f"/api/v1/jobs/{jid}/cancel", headers=hdr_b).status_code == 404
        assert client.post(f"/api/v1/jobs/{jid}/cancel", headers=hdr_a).json()["status"] == "CANCELLED"
