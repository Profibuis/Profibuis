"""Phase 0 Security Hotfix tests: deny-by-default auth, magic-link non-enumeration, and role/tenant isolation."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.security import create_access_token, create_refresh_token, decode_access_token


@pytest.fixture
def anon_client():
    with TestClient(app) as c:
        yield c


@pytest.mark.parametrize(
    "method,path,payload",
    [
        ("GET", "/api/v1/auth/me", None),
        ("GET", "/api/v1/auth/sso/config", None),
        ("GET", "/api/v1/onboarding/status", None),
        ("GET", "/api/v1/leads", None),
        ("GET", "/api/v1/cases", None),
        ("GET", "/api/v1/billing/invoices", None),
        ("POST", "/api/v1/documents/qr-pamphlet/png", {"business_name": "Test"}),
        ("POST", "/api/v1/documents/qr-pamphlet/pdf", {"business_name": "Test"}),
        ("GET", "/api/v1/enterprise/xray", None),
        ("GET", "/api/v1/enterprise/llm-circuit-breaker", None),
        ("GET", "/api/v1/os/analytics", None),
        ("PUT", "/api/v1/brand", {"name": "Hijacked"}),
    ],
)
def test_anonymous_access_denied_401(anon_client, method, path, payload):
    kwargs = {"json": payload} if payload is not None else {}
    res = anon_client.request(method, path, **kwargs)
    assert res.status_code == 401, f"{method} {path} returned {res.status_code}"


def test_invalid_bearer_token_returns_401(anon_client):
    res = anon_client.get("/api/v1/leads", headers={"Authorization": "Bearer invalid.jwt.token"})
    assert res.status_code == 401


def test_public_endpoints_remain_accessible(anon_client):
    assert anon_client.get("/health").status_code == 200
    assert anon_client.get("/api/v1/meta").status_code == 200
    assert anon_client.get("/api/v1/billing/pricing").status_code == 200
    assert anon_client.get("/api/v1/enterprise/agents").status_code == 200
    assert anon_client.get("/api/v1/brand").status_code == 200
    pilot = anon_client.post(
        "/api/v1/pilot-requests",
        json={
            "name": "Test User",
            "company": "Test Co",
            "role": "Founder",
            "package_choice": "Tier 0",
            "workflow_note": "Testing public demo form",
        },
    )
    assert pilot.status_code == 200


def test_magic_link_never_leaks_token_or_user_existence(anon_client):
    known = anon_client.post("/api/v1/auth/magic-link/request", json={"email": "ashwin@valueos.ai"})
    unknown = anon_client.post("/api/v1/auth/magic-link/request", json={"email": "nobody@unknown.example"})
    assert known.status_code == 200
    assert unknown.status_code == 200
    assert known.json() == unknown.json()
    assert "verification_token" not in known.json()
    assert "pml_" not in known.text


def test_cross_tenant_header_blocked_403(anon_client):
    token = create_access_token(
        {"sub": "usr_ashwin", "workspace_id": "ws_demo", "role": "owner", "full_name": "Ashwin G"}
    )
    res = anon_client.get(
        "/api/v1/leads",
        headers={"Authorization": f"Bearer {token}", "X-Tenant-Id": "ws_other_tenant"},
    )
    assert res.status_code == 403


def test_rep_cannot_modify_brand_403(anon_client):
    token = create_access_token(
        {"sub": "usr_rep", "workspace_id": "ws_demo", "role": "rep", "full_name": "Sales Rep"}
    )
    res = anon_client.put(
        "/api/v1/brand",
        json={"name": "Unauthorized"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


def test_refresh_token_is_never_accepted_as_api_access_token(anon_client):
    refresh = create_refresh_token(
        {"sub": "usr_ashwin", "workspace_id": "ws_demo", "role": "owner", "full_name": "Owner"}
    )
    assert decode_access_token(refresh) is None
    assert decode_access_token(refresh, expected_type="refresh") is not None
    res = anon_client.get(
        "/api/v1/leads",
        headers={"Authorization": f"Bearer {refresh}"},
    )
    assert res.status_code == 401
