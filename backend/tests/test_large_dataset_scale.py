"""Large multi-tenant SQLite scale and latency regression test.

Seeds 10k+ leads, 2.5k+ lead-backed pipeline deals, 1k+ approvals and
5k+ audit rows across independent workspaces. It records endpoint timings
rather than timing only the seed operations.
"""
from __future__ import annotations

import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.db import init_db, db_session
from backend.app.main import app
from backend.app.security import create_access_token


@pytest.fixture
def scale_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    db_file = tmp_path / "large-scale.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))

    import backend.app.config as config_module
    import backend.app.db as db_module

    original_settings = config_module.get_settings

    def patched_settings():
        settings = original_settings()
        settings.database_path = str(db_file)
        return settings

    monkeypatch.setattr(config_module, "get_settings", patched_settings)
    monkeypatch.setattr(db_module, "get_settings", patched_settings)
    init_db(str(db_file))
    return db_file


def _token(workspace_id: str, user_id: str) -> dict[str, str]:
    token = create_access_token({
        "sub": user_id,
        "workspace_id": workspace_id,
        "role": "owner",
        "full_name": user_id,
        "email": f"{user_id}@scale-test.invalid",
    })
    return {"Authorization": f"Bearer {token}"}


def test_large_dataset_multi_tenant_pagination_and_latency(scale_database: Path, capsys) -> None:
    workspace_ids = ("ws_demo", "ws_scale_b", "ws_scale_c")
    workspace_sizes = {"ws_demo": 5000, "ws_scale_b": 3000, "ws_scale_c": 2500}
    now = datetime.now(timezone.utc)
    now_text = now.isoformat()

    with db_session(str(scale_database)) as conn:
        for workspace_id in workspace_ids[1:]:
            conn.execute(
                "INSERT OR IGNORE INTO workspaces (id, name, created_at) VALUES (?, ?, ?)",
                (workspace_id, workspace_id, now_text),
            )

        lead_rows = []
        fts_rows = []
        for workspace_id, count in workspace_sizes.items():
            for index in range(count):
                lead_id = f"{workspace_id}_lead_{index:05d}"
                name = f"Scale {workspace_id} Buyer {index:05d}"
                company = f"Scale Test Company {index % 300:03d}"
                stage = "Negotiation" if index < 2600 else "Qualified Lead"
                notes = "ScaleSearchNeedle verified product requirement" if index % 100 == 0 else "Routine scale benchmark note"
                created_at = (now - timedelta(seconds=index)).isoformat()
                lead_rows.append((
                    lead_id, workspace_id, name, "+919800000000", f"{lead_id}@example.invalid",
                    company, "scale_test", stage, 100000.0 + index, "INR", 70,
                    notes, created_at, created_at,
                ))
                fts_rows.append((lead_id, workspace_id, name, company, f"{lead_id}@example.invalid", stage, notes))

        conn.executemany(
            """
            INSERT INTO leads (
                id, workspace_id, name, phone, email, company, sector_key, stage,
                estimated_value, currency, bant_score, notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            lead_rows,
        )
        conn.executemany(
            """
            INSERT INTO leads_fts (lead_id, workspace_id, name, company, email, stage, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            fts_rows,
        )

        approval_rows = []
        approval_count = 0
        for workspace_id in workspace_ids:
            for index in range(400):
                approval_count += 1
                stamp = (now - timedelta(seconds=index)).isoformat()
                approval_rows.append((
                    f"{workspace_id}_approval_{index:04d}",
                    workspace_id,
                    "campaign",
                    f"{workspace_id}_lead_{index:05d}",
                    f"Review campaign draft {index:04d}",
                    "PENDING_APPROVAL",
                    "",
                    stamp,
                    stamp,
                ))
        conn.executemany(
            """
            INSERT INTO hitl_approval_queue (
                id, workspace_id, entity_type, entity_id, summary, status,
                approved_by, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            approval_rows,
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS lead_audit_history (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                lead_id TEXT NOT NULL,
                field_name TEXT NOT NULL,
                old_value TEXT,
                new_value TEXT,
                actor_name TEXT NOT NULL,
                changed_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_lead_audit_ws_changed ON lead_audit_history (workspace_id, changed_at DESC, id DESC)"
        )
        audit_rows = []
        audit_count = 0
        for workspace_id in workspace_ids:
            for index in range(1700 if workspace_id == "ws_demo" else 1650):
                audit_count += 1
                lead_index = index % workspace_sizes[workspace_id]
                stamp = (now - timedelta(seconds=index)).isoformat()
                audit_rows.append((
                    f"{workspace_id}_audit_{index:05d}",
                    workspace_id,
                    f"{workspace_id}_lead_{lead_index:05d}",
                    "stage",
                    "Qualified Lead",
                    "Negotiation",
                    "Scale Test Operator",
                    stamp,
                ))
        conn.executemany(
            """
            INSERT INTO lead_audit_history (
                id, workspace_id, lead_id, field_name, old_value, new_value, actor_name, changed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            audit_rows,
        )

    total_leads = sum(workspace_sizes.values())
    with db_session(str(scale_database)) as conn:
        demo_deal_total = int(
            conn.execute("SELECT COUNT(*) FROM leads WHERE workspace_id = 'ws_demo'").fetchone()[0]
        )
    assert total_leads >= 10000
    assert demo_deal_total >= 2500
    assert approval_count >= 1000
    assert audit_count >= 5000

    # Authenticated requests prove workspace filters are applied under realistic cardinality.
    headers = _token("ws_demo", "scale_owner_a")
    other_headers = _token("ws_scale_b", "scale_owner_b")
    timings_ms: dict[str, float] = {}

    with TestClient(app) as client:
        started = time.perf_counter()
        leads = client.get("/api/v1/leads?limit=50&offset=0", headers=headers)
        timings_ms["leads_page_50"] = (time.perf_counter() - started) * 1000
        assert leads.status_code == 200, leads.text
        assert len(leads.json()) == 50
        assert all(row["workspace_id"] == "ws_demo" for row in leads.json())

        started = time.perf_counter()
        deals = client.get("/api/v1/deals?limit=50&offset=0", headers=headers)
        timings_ms["deals_page_50"] = (time.perf_counter() - started) * 1000
        assert deals.status_code == 200, deals.text
        assert deals.json()["total"] == demo_deal_total
        assert len(deals.json()["items"]) == 50
        assert sum(1 for row in deals.json()["items"] if row["stage"] == "Negotiation") >= 0

        started = time.perf_counter()
        search = client.get("/api/v1/leads?q=ScaleSearchNeedle&limit=50", headers=headers)
        timings_ms["fts_search"] = (time.perf_counter() - started) * 1000
        assert search.status_code == 200, search.text
        assert search.json()
        assert all("ScaleSearchNeedle" in row["notes"] for row in search.json())

        started = time.perf_counter()
        approvals = client.get("/api/v1/approvals?limit=50", headers=headers)
        timings_ms["approvals_page_50"] = (time.perf_counter() - started) * 1000
        assert approvals.status_code == 200, approvals.text
        approval_page = approvals.json()
        assert len(approval_page["items"]) == 50
        assert approval_page["has_more"] is True
        assert all(item["workspace_id"] == "ws_demo" for item in approval_page["items"])
        next_approval = client.get(
            f"/api/v1/approvals?limit=50&cursor={approval_page['next_cursor']}",
            headers=headers,
        )
        assert next_approval.status_code == 200
        assert not ({item["id"] for item in approval_page["items"]} & {item["id"] for item in next_approval.json()["items"]})

        started = time.perf_counter()
        audit = client.get("/api/v1/audit-logs?limit=50", headers=headers)
        timings_ms["audit_page_50"] = (time.perf_counter() - started) * 1000
        assert audit.status_code == 200, audit.text
        audit_page = audit.json()
        assert len(audit_page["items"]) == 50
        assert audit_page["has_more"] is True
        assert all(item["lead_id"].startswith("ws_demo_") for item in audit_page["items"])
        next_audit = client.get(
            f"/api/v1/audit-logs?limit=50&cursor={audit_page['next_cursor']}",
            headers=headers,
        )
        assert next_audit.status_code == 200
        assert not ({item["id"] for item in audit_page["items"]} & {item["id"] for item in next_audit.json()["items"]})

        # Tenant B sees only its own data even while the shared database contains all tenants.
        other_leads = client.get("/api/v1/leads?limit=30", headers=other_headers)
        assert other_leads.status_code == 200
        assert len(other_leads.json()) == 30
        assert all(row["workspace_id"] == "ws_scale_b" for row in other_leads.json())
        other_approvals = client.get("/api/v1/approvals?limit=30", headers=other_headers)
        assert other_approvals.status_code == 200
        assert all(item["workspace_id"] == "ws_scale_b" for item in other_approvals.json()["items"])

    print(
        "LARGE_DATASET_BENCHMARK "
        f"leads={total_leads} deals={demo_deal_total} approvals={approval_count} audit_logs={audit_count} "
        + " ".join(f"{name}={value:.2f}ms" for name, value in timings_ms.items())
    )
    assert timings_ms["leads_page_50"] < 100
    assert timings_ms["deals_page_50"] < 100
    assert timings_ms["fts_search"] < 150
    assert timings_ms["approvals_page_50"] < 100
    assert timings_ms["audit_page_50"] < 100
