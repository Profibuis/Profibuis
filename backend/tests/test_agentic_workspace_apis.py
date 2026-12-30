from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.db import init_db, db_session
from backend.app.main import app
from backend.app.security import create_access_token


@pytest.fixture
def api_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "agentic-workspace.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    import backend.app.config as config_module
    import backend.app.db as db_module
    original = config_module.get_settings

    def patched_settings():
        settings = original()
        settings.database_path = str(db_file)
        return settings

    monkeypatch.setattr(config_module, "get_settings", patched_settings)
    monkeypatch.setattr(db_module, "get_settings", patched_settings)
    init_db(str(db_file))

    client = TestClient(app)
    access = create_access_token({
        "sub": "usr_ashwin",
        "workspace_id": "ws_demo",
        "role": "owner",
        "full_name": "Ashwin G",
        "email": "ashwin@example.invalid",
    })
    client.headers.update({"Authorization": "Bearer " + access})
    yield client, db_file
    client.close()


def test_workspace_pagination_routes_are_authenticated_and_workspace_scoped(api_client):
    client, _ = api_client
    leads = client.get("/api/v1/leads?limit=1&offset=0")
    assert leads.status_code == 200, leads.text
    assert isinstance(leads.json(), list)
    assert len(leads.json()) <= 1

    deals = client.get("/api/v1/deals?limit=2&offset=0")
    assert deals.status_code == 200, deals.text
    assert deals.json()["limit"] == 2
    assert isinstance(deals.json()["items"], list)

    approvals = client.get("/api/v1/approvals?limit=5")
    assert approvals.status_code == 200, approvals.text
    assert approvals.json()["limit"] == 5

    audit = client.get("/api/v1/audit-logs?limit=5")
    assert audit.status_code == 200, audit.text
    assert audit.json()["limit"] == 5

    blueprint = client.get("/api/v1/blueprints/active")
    assert blueprint.status_code == 200, blueprint.text
    assert blueprint.json().get("sector_key")


def test_reveal_contact_requires_workspace_lead_and_records_non_pii_audit(api_client):
    client, db_file = api_client
    with db_session(str(db_file)) as conn:
        conn.execute(
            "UPDATE leads SET assigned_owner = 'Ashwin G' WHERE id = 'lead_01' AND workspace_id = 'ws_demo'"
        )
        row = conn.execute(
            "SELECT phone, email FROM leads WHERE id = 'lead_01' AND workspace_id = 'ws_demo'"
        ).fetchone()
    assert row is not None

    response = client.post("/api/v1/leads/lead_01/reveal-contact")
    assert response.status_code == 200, response.text
    assert response.json()["revealed"] is True
    assert response.json()["phone"] == row["phone"]
    assert response.json()["email"] == row["email"]

    with db_session(str(db_file)) as conn:
        event = conn.execute(
            """
            SELECT field_name, old_value, new_value
            FROM lead_audit_history
            WHERE workspace_id = 'ws_demo' AND lead_id = 'lead_01'
            ORDER BY changed_at DESC LIMIT 1
            """
        ).fetchone()
    assert event is not None
    assert event["field_name"] == "contact_revealed"
    assert event["old_value"] == "masked"
    assert event["new_value"] == "revealed"
    assert row["phone"] not in event["old_value"]
    assert row["phone"] not in event["new_value"]


def test_message_draft_is_versioned_and_human_approval_controls_release(api_client):
    client, _ = api_client
    created = client.post(
        "/api/v1/approvals/drafts",
        json={
            "lead_id": "lead_01",
            "channel": "whatsapp",
            "subject": "",
            "body": "Hello, this is a review-ready follow-up draft.",
        },
    )
    assert created.status_code == 200, created.text
    item = created.json()
    assert item["entity_type"] == "message"
    assert item["status"] == "PENDING_APPROVAL"
    assert item["version"] == 1
    assert item["draft_body"] == "Hello, this is a review-ready follow-up draft."

    changed = client.patch(
        "/api/v1/approvals/" + item["id"],
        json={"summary": "Updated draft summary", "expected_version": 1},
    )
    assert changed.status_code == 200, changed.text
    assert changed.json()["version"] == 2
    assert changed.json()["summary"] == "Updated draft summary"

    stale = client.patch(
        "/api/v1/approvals/" + item["id"],
        json={"summary": "Stale update", "expected_version": 1},
    )
    assert stale.status_code == 409

    queue = client.get("/api/v1/approvals?limit=20")
    assert queue.status_code == 200
    assert queue.json()["pending_total"] >= 1
    assert any(row["id"] == item["id"] and row["draft_body"] == item["draft_body"] for row in queue.json()["items"])

    approved = client.post(
        "/api/v1/hitl/approve",
        json={"entity_type": "message", "entity_id": item["entity_id"]},
    )
    assert approved.status_code == 200, approved.text
    assert approved.json()["status"] == "APPROVED"

    # Approval is intentionally separate from outbound delivery.
    sent = client.post(
        "/api/v1/hitl/send",
        json={"entity_type": "message", "entity_id": item["entity_id"]},
    )
    assert sent.status_code == 409


def test_message_draft_can_be_rejected_without_delivery(api_client):
    client, _ = api_client
    created = client.post(
        "/api/v1/approvals/drafts",
        json={"lead_id": "lead_01", "channel": "whatsapp", "body": "Review then decide."},
    )
    assert created.status_code == 200
    item = created.json()
    rejected = client.post(
        "/api/v1/hitl/reject",
        json={"entity_type": "message", "entity_id": item["entity_id"]},
    )
    assert rejected.status_code == 200, rejected.text
    assert rejected.json()["status"] == "REJECTED"


def test_sales_rep_cannot_escalate_role_override_to_reveal_pii(api_client):
    client, _ = api_client
    rep_token = create_access_token({
        "sub": "usr_rep",
        "workspace_id": "ws_demo",
        "role": "rep",
        "full_name": "Sales Representative",
        "email": "rep@example.invalid",
    })
    client.headers.update({"Authorization": "Bearer " + rep_token})

    masked = client.get("/api/v1/leads?limit=1")
    assert masked.status_code == 200, masked.text
    assert masked.json()
    assert masked.json()[0]["pii_masked"] is True

    escalated = client.get("/api/v1/leads?limit=1&role_override=owner")
    assert escalated.status_code == 403

    # An unaffiliated rep cannot reveal a lead assigned to another team member.
    reveal = client.post("/api/v1/leads/lead_01/reveal-contact")
    assert reveal.status_code == 403


def test_workflow_list_toggle_and_run_support_browser_cookie_session(api_client):
    client, _ = api_client
    access = client.headers.pop("Authorization").split(" ", 1)[1]
    client.cookies.set("valueos_access", access)
    client.cookies.set("valueos_csrf", "workflow-csrf")
    listed = client.get("/api/v1/enterprise/workflows")
    assert listed.status_code == 200, listed.text
    assert listed.json()
    workflow_id = listed.json()[0]["id"]

    toggled = client.patch(
        f"/api/v1/enterprise/workflows/{workflow_id}/active",
        json={"active": False},
        headers={"X-CSRF-Token": "workflow-csrf"},
    )
    assert toggled.status_code == 200, toggled.text
    assert int(toggled.json()["active"]) == 0

    run = client.post(
        f"/api/v1/enterprise/workflows/{workflow_id}/run",
        headers={"X-CSRF-Token": "workflow-csrf"},
    )
    assert run.status_code == 200, run.text
    assert run.json()["status"] == "completed"

    # Restore the workflow to its original enabled state for other tests.
    restored = client.patch(
        f"/api/v1/enterprise/workflows/{workflow_id}/active",
        json={"active": True},
        headers={"X-CSRF-Token": "workflow-csrf"},
    )
    assert restored.status_code == 200, restored.text


def test_deal_quote_preview_calculates_discount_and_gst_server_side(api_client):
    client, _ = api_client
    quote = client.post(
        "/api/v1/deals/lead_01/quote-preview",
        json={"discount_percent": 10, "currency": "INR"},
    )
    assert quote.status_code == 200, quote.text
    result = quote.json()
    assert result["quote_preview_only"] is True
    assert result["invoice_created"] is False
    assert result["payment_initiated"] is False
    assert result["subtotal"] >= 0
    assert result["discount_amount"] == round(result["subtotal"] * 0.10, 2)
    assert result["taxable_amount"] == round(result["subtotal"] - result["discount_amount"], 2)
    assert result["tax_amount"] == round(result["taxable_amount"] * result["tax_rate"], 2)
    assert result["total_amount"] == round(result["taxable_amount"] + result["tax_amount"], 2)


def test_httponly_cookie_authenticates_legacy_header_only_routes(api_client):
    from fastapi.testclient import TestClient

    original_client, _ = api_client
    bearer = original_client.headers["Authorization"]
    token = bearer.split(" ", 1)[1]
    cookie_client = TestClient(app)
    cookie_client.cookies.set("valueos_access", token)

    # These enterprise routes accept Authorization but do not declare a Cookie parameter.
    # The security middleware must bridge the HttpOnly browser session consistently.
    prospects = cookie_client.get("/api/v1/enterprise/growth/prospects")
    suppressions = cookie_client.get("/api/v1/enterprise/growth/suppressions")

    assert prospects.status_code == 200, prospects.text
    assert isinstance(prospects.json(), list)
    assert suppressions.status_code == 200, suppressions.text
    assert isinstance(suppressions.json(), list)
    cookie_client.close()


def test_cookie_session_requires_double_submit_csrf_for_state_changes():
    from fastapi.testclient import TestClient

    client = TestClient(app)
    client.cookies.set("valueos_access", "test-session-token")
    client.cookies.set("valueos_csrf", "known-csrf-token")

    blocked = client.post("/api/v1/auth/logout")
    assert blocked.status_code == 403
    assert blocked.json()["code"] == "csrf_validation_failed"

    allowed = client.post(
        "/api/v1/auth/logout",
        headers={"X-CSRF-Token": "known-csrf-token"},
    )
    assert allowed.status_code == 200
    assert allowed.json()["status"] == "logged_out"
    client.close()


def test_query_parameters_cannot_elevate_lead_pii_or_bulk_export_permissions(api_client):
    from fastapi.testclient import TestClient

    owner_client, db_file = api_client
    with db_session(str(db_file)) as conn:
        original = conn.execute(
            "SELECT phone, email FROM leads WHERE id = 'lead_01' AND workspace_id = 'ws_demo'"
        ).fetchone()
    assert original is not None

    rep_token = create_access_token({
        "sub": "usr_test_rep",
        "workspace_id": "ws_demo",
        "role": "rep",
        "full_name": "Test Sales Rep",
        "email": "rep@example.invalid",
    })
    rep_client = TestClient(app)
    rep_client.headers.update({"Authorization": "Bearer " + rep_token})

    # User-controlled role_override query parameters must never grant owner privileges.
    detail = rep_client.get("/api/v1/leads/lead_01?role_override=owner")
    assert detail.status_code == 200, detail.text
    assert detail.json()["pii_masked"] is True
    assert detail.json()["phone"] != original["phone"]
    assert detail.json()["email"] != original["email"]

    export = rep_client.get("/api/v1/leads/export-csv?role_override=owner")
    assert export.status_code == 403, export.text

    # An authenticated owner can export without supplying a role override.
    owner_export = owner_client.get("/api/v1/leads/export-csv")
    assert owner_export.status_code == 200, owner_export.text
    assert owner_export.json()["count"] >= 0
    rep_client.close()
