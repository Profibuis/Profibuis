"""SQLite WAL + FTS5 persistence layer (native_lite) and runtime cache."""

from __future__ import annotations

import json
import sqlite3
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, Optional

from .config import demo_account_password, get_settings


class TTLCache:
    """Lightweight in-memory cache for native_lite mode (Redis-compatible interface)."""

    def __init__(self) -> None:
        self._store: Dict[str, tuple[float, Any]] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            item = self._store.get(key)
            if not item:
                return None
            expires_at, value = item
            if expires_at and time.time() > expires_at:
                del self._store[key]
                return None
            return value

    def set(self, key: str, value: Any, ttl_seconds: int = 300) -> None:
        expires_at = time.time() + ttl_seconds if ttl_seconds > 0 else 0.0
        with self._lock:
            self._store[key] = (expires_at, value)

    def delete(self, key: str) -> None:
        with self._lock:
            self._store.pop(key, None)


cache = TTLCache()


def _resolve_db_path(db_path: Optional[str] = None) -> Path:
    path = Path(db_path or get_settings().database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    path = _resolve_db_path(db_path)
    conn = sqlite3.connect(str(path), check_same_thread=False, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    conn.execute("PRAGMA cache_size=-64000;")
    conn.execute("PRAGMA temp_store=MEMORY;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


@contextmanager
def db_session(db_path: Optional[str] = None) -> Iterator[sqlite3.Connection]:
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS workspaces (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    sector_key TEXT NOT NULL DEFAULT 'dealership',
    currency TEXT NOT NULL DEFAULT 'INR',
    tier_id TEXT NOT NULL DEFAULT 'tier_0_trial',
    trial_credit_inr REAL NOT NULL DEFAULT 999.0,
    trial_credit_usd REAL NOT NULL DEFAULT 19.0,
    grace_until TEXT,
    staging_isolated INTEGER NOT NULL DEFAULT 1,
    sector_locked INTEGER NOT NULL DEFAULT 0,
    onboarding_state_json TEXT NOT NULL DEFAULT '{}',
    sector_config_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS security_quarantine (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL,
    actor_ip TEXT NOT NULL DEFAULT '127.0.0.1',
    threat_type TEXT NOT NULL,
    payload_snippet TEXT NOT NULL,
    pattern_matched TEXT NOT NULL,
    action_taken TEXT NOT NULL DEFAULT 'quarantined',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'owner',
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS leads (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT '',
    email TEXT NOT NULL DEFAULT '',
    company TEXT NOT NULL DEFAULT '',
    sector_key TEXT NOT NULL DEFAULT 'dealership',
    stage TEXT NOT NULL DEFAULT 'WhatsApp Inquiry',
    estimated_value REAL NOT NULL DEFAULT 0.0,
    currency TEXT NOT NULL DEFAULT 'INR',
    bant_score INTEGER NOT NULL DEFAULT 50,
    bant_breakdown_json TEXT NOT NULL DEFAULT '{}',
    custom_fields_json TEXT NOT NULL DEFAULT '{}',
    evidence_receipts_json TEXT NOT NULL DEFAULT '[]',
    human_takeover_until TEXT,
    sla_due_at TEXT,
    last_contact_at TEXT,
    rotting_status TEXT NOT NULL DEFAULT 'healthy',
    assigned_owner TEXT NOT NULL DEFAULT 'Unassigned',
    source_channel TEXT NOT NULL DEFAULT 'WhatsApp',
    opt_out INTEGER NOT NULL DEFAULT 0,
    language TEXT NOT NULL DEFAULT 'en',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE VIRTUAL TABLE IF NOT EXISTS leads_fts USING fts5(
    lead_id UNINDEXED,
    workspace_id UNINDEXED,
    name,
    company,
    email,
    stage,
    notes
);

CREATE TABLE IF NOT EXISTS lead_messages (
    id TEXT PRIMARY KEY,
    lead_id TEXT NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    direction TEXT NOT NULL DEFAULT 'outbound',
    channel TEXT NOT NULL DEFAULT 'WhatsApp',
    body TEXT NOT NULL,
    agent_name TEXT NOT NULL DEFAULT 'LeadQualifierSwarm',
    evidence_json TEXT NOT NULL DEFAULT '[]',
    approved_by TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS opportunity_cases (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    sector_key TEXT NOT NULL,
    issue TEXT NOT NULL,
    evidence TEXT NOT NULL,
    confidence TEXT NOT NULL,
    forecast_value REAL NOT NULL DEFAULT 0.0,
    forecast_label TEXT NOT NULL,
    approved_action TEXT,
    owner_name TEXT NOT NULL DEFAULT 'Assigned Owner',
    baseline_rule TEXT NOT NULL DEFAULT '30-day like-for-like window',
    verified_result TEXT,
    status TEXT NOT NULL DEFAULT 'pending_review',
    mcp_mounted_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS agent_xray_logs (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    agent_name TEXT NOT NULL,
    action_name TEXT NOT NULL,
    provider_used TEXT NOT NULL,
    latency_ms INTEGER NOT NULL DEFAULT 120,
    status TEXT NOT NULL DEFAULT 'success',
    input_summary TEXT NOT NULL,
    output_summary TEXT NOT NULL,
    evidence_json TEXT NOT NULL DEFAULT '[]',
    mcp_servers_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS outreach_prospects (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    company_name TEXT NOT NULL,
    domain TEXT NOT NULL,
    contact_name TEXT NOT NULL,
    contact_email TEXT NOT NULL DEFAULT '',
    contact_phone TEXT NOT NULL DEFAULT '',
    icp_score INTEGER NOT NULL DEFAULT 0,
    verified_observation TEXT NOT NULL DEFAULT '',
    touch_count INTEGER NOT NULL DEFAULT 0,
    last_touch_at TEXT,
    cooldown_until TEXT,
    opted_out INTEGER NOT NULL DEFAULT 0,
    opt_out_reason TEXT NOT NULL DEFAULT '',
    stage TEXT NOT NULL DEFAULT 'discovered',
    waterfall_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS suppression_list (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    contact_identifier TEXT NOT NULL,
    channel TEXT NOT NULL DEFAULT 'all',
    reason TEXT NOT NULL,
    law_basis TEXT NOT NULL DEFAULT 'DPDP 2023 / TRAI DND / GDPR / CAN-SPAM',
    suppressed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS billing_invoices (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    invoice_number TEXT UNIQUE NOT NULL,
    tier_id TEXT NOT NULL,
    currency TEXT NOT NULL,
    subtotal REAL NOT NULL,
    tax_rate REAL NOT NULL,
    tax_amount REAL NOT NULL,
    total_amount REAL NOT NULL,
    trial_credit_applied REAL NOT NULL DEFAULT 0.0,
    payment_provider TEXT NOT NULL,
    payment_status TEXT NOT NULL DEFAULT 'pending',
    approval_status TEXT NOT NULL DEFAULT 'PENDING_APPROVAL',
    checkout_url TEXT NOT NULL DEFAULT '',
    customer_name TEXT NOT NULL DEFAULT 'Pilot Partner',
    customer_tax_id TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS workflows (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    trigger_event TEXT NOT NULL,
    steps_json TEXT NOT NULL DEFAULT '[]',
    active INTEGER NOT NULL DEFAULT 1,
    run_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS booking_links (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    slug TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    sector_key TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL DEFAULT 30,
    host_name TEXT NOT NULL DEFAULT 'Ashwin G',
    bookings_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pilot_requests (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    company TEXT NOT NULL,
    role TEXT NOT NULL,
    package_choice TEXT NOT NULL,
    workflow_note TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS companies (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    industry TEXT NOT NULL DEFAULT 'Enterprise',
    city TEXT NOT NULL DEFAULT '',
    website TEXT NOT NULL DEFAULT '',
    parent_company TEXT NOT NULL DEFAULT '',
    employee_band TEXT NOT NULL DEFAULT '11-50',
    annual_potential REAL NOT NULL DEFAULT 0.0,
    owner_name TEXT NOT NULL DEFAULT 'Ashwin G',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    lead_id TEXT DEFAULT '',
    title TEXT NOT NULL,
    due_at TEXT NOT NULL,
    priority TEXT NOT NULL DEFAULT 'high',
    assigned_owner TEXT NOT NULL DEFAULT 'Ashwin G',
    status TEXT NOT NULL DEFAULT 'open',
    source_engine TEXT NOT NULL DEFAULT 'Lifecycle Retain',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS autopilot_objectives (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    execution_id TEXT NOT NULL,
    objective TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'awaiting_approval',
    plan_json TEXT NOT NULL DEFAULT '[]',
    tool_permissions_json TEXT NOT NULL DEFAULT '[]',
    memory_scope TEXT NOT NULL DEFAULT 'workspace_leads_only',
    retry_budget INTEGER NOT NULL DEFAULT 2,
    timeout_seconds INTEGER NOT NULL DEFAULT 30,
    emergency_stopped INTEGER NOT NULL DEFAULT 0,
    execution_log_json TEXT NOT NULL DEFAULT '[]',
    approved_by TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS integrations (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    connector_key TEXT NOT NULL,
    display_name TEXT NOT NULL,
    category TEXT NOT NULL,
    connection_status TEXT NOT NULL DEFAULT 'not_configured',
    endpoint_hint TEXT NOT NULL DEFAULT '',
    last_verified_at TEXT,
    notes TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS csat_feedback (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    rating INTEGER NOT NULL,
    comment TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'acknowledged',
    escalated_to TEXT NOT NULL DEFAULT '',
    checkin_note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tenant_playbooks (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    sector_key TEXT NOT NULL DEFAULT 'dealership',
    pattern_title TEXT NOT NULL,
    winning_response TEXT NOT NULL,
    source_event TEXT NOT NULL DEFAULT 'deal_won',
    confidence REAL NOT NULL DEFAULT 0.94,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS api_keys (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    key_prefix TEXT NOT NULL,
    key_hash TEXT NOT NULL,
    scopes_json TEXT NOT NULL DEFAULT '["leads:read"]',
    last_used_at TEXT,
    expires_at TEXT NOT NULL,
    revoked INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS outbound_webhooks (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    target_url TEXT NOT NULL,
    events_json TEXT NOT NULL DEFAULT '["deal.won"]',
    signing_secret TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1,
    delivery_logs_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sso_configs (
    workspace_id TEXT PRIMARY KEY REFERENCES workspaces(id) ON DELETE CASCADE,
    provider_type TEXT NOT NULL DEFAULT 'oidc',
    entity_id TEXT NOT NULL DEFAULT 'https://profibuis.ai/sso/saml/ws_demo',
    sso_login_url TEXT NOT NULL DEFAULT '',
    metadata_xml_url TEXT NOT NULL DEFAULT '',
    certificate_fingerprint TEXT NOT NULL DEFAULT '',
    magic_link_enabled INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS magic_links (
    token_hash TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    workspace_id TEXT NOT NULL,
    email TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    used INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS token_watchdog (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    provider_name TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'healthy',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS teri_learning_memory (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    question_pattern TEXT NOT NULL,
    learned_answer TEXT NOT NULL,
    feedback_type TEXT NOT NULL DEFAULT 'helpful',
    verified_by TEXT NOT NULL DEFAULT 'Workspace Operator',
    hit_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hitl_approval_queue (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    summary TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING_APPROVAL',
    approved_by TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    draft_subject TEXT NOT NULL DEFAULT '',
    draft_body TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS processed_webhook_events (
    event_id TEXT PRIMARY KEY,
    provider TEXT NOT NULL,
    event_type TEXT NOT NULL,
    invoice_id TEXT NOT NULL DEFAULT '',
    processed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS lead_audit_history (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL,
    lead_id TEXT NOT NULL,
    field_name TEXT NOT NULL,
    old_value TEXT,
    new_value TEXT,
    actor_name TEXT NOT NULL,
    changed_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_lead_audit_ws_changed
    ON lead_audit_history (workspace_id, changed_at DESC, id DESC);
CREATE INDEX IF NOT EXISTS idx_lead_audit_ws_lead
    ON lead_audit_history (workspace_id, lead_id, changed_at DESC, id DESC);

CREATE INDEX IF NOT EXISTS idx_leads_ws_stage ON leads (workspace_id, stage);
CREATE INDEX IF NOT EXISTS idx_leads_ws_created ON leads (workspace_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_leads_ws_updated ON leads (workspace_id, updated_at DESC, id DESC);
CREATE INDEX IF NOT EXISTS idx_teri_memory_ws ON teri_learning_memory (workspace_id, updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_hitl_ws_status ON hitl_approval_queue (workspace_id, status, updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_hitl_ws_updated ON hitl_approval_queue (workspace_id, updated_at DESC, id DESC);
CREATE INDEX IF NOT EXISTS idx_leads_ws_email ON leads (workspace_id, email);
CREATE INDEX IF NOT EXISTS idx_cases_ws_status ON opportunity_cases (workspace_id, status);
CREATE INDEX IF NOT EXISTS idx_cases_ws_created ON opportunity_cases (workspace_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_cases_ws_updated ON opportunity_cases (workspace_id, updated_at DESC, id DESC);
CREATE INDEX IF NOT EXISTS idx_messages_ws_created ON lead_messages (workspace_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_xray_ws_created ON agent_xray_logs (workspace_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_playbooks_ws_created ON tenant_playbooks (workspace_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_invoices_ws_created ON billing_invoices (workspace_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_tasks_ws_status ON tasks (workspace_id, status);
CREATE INDEX IF NOT EXISTS idx_companies_ws_created ON companies (workspace_id, created_at DESC);
"""


def sync_lead_fts(conn: sqlite3.Connection, lead_row: Dict[str, Any]) -> None:
    conn.execute("DELETE FROM leads_fts WHERE lead_id = ?", (lead_row["id"],))
    conn.execute(
        """
        INSERT INTO leads_fts (lead_id, workspace_id, name, company, email, stage, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            lead_row["id"],
            lead_row["workspace_id"],
            lead_row.get("name", ""),
            lead_row.get("company", ""),
            lead_row.get("email", ""),
            lead_row.get("stage", ""),
            lead_row.get("notes", ""),
        ),
    )


def init_db(db_path: Optional[str] = None) -> None:
    with db_session(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        approval_columns = {row["name"] for row in conn.execute("PRAGMA table_info(hitl_approval_queue)").fetchall()}
        if "version" not in approval_columns:
            conn.execute("ALTER TABLE hitl_approval_queue ADD COLUMN version INTEGER NOT NULL DEFAULT 1")
        if "draft_subject" not in approval_columns:
            conn.execute("ALTER TABLE hitl_approval_queue ADD COLUMN draft_subject TEXT NOT NULL DEFAULT ''")
        if "draft_body" not in approval_columns:
            conn.execute("ALTER TABLE hitl_approval_queue ADD COLUMN draft_body TEXT NOT NULL DEFAULT ''")
        # Safe additive migrations for existing DB files
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(workspaces)").fetchall()}
        if "sector_locked" not in cols:
            conn.execute("ALTER TABLE workspaces ADD COLUMN sector_locked INTEGER NOT NULL DEFAULT 0")
        if "onboarding_state_json" not in cols:
            conn.execute("ALTER TABLE workspaces ADD COLUMN onboarding_state_json TEXT NOT NULL DEFAULT '{}'")
        wf_cols = {r["name"] for r in conn.execute("PRAGMA table_info(workflows)").fetchall()}
        if "nodes_json" not in wf_cols:
            conn.execute("ALTER TABLE workflows ADD COLUMN nodes_json TEXT NOT NULL DEFAULT '[]'")
        if "edges_json" not in wf_cols:
            conn.execute("ALTER TABLE workflows ADD COLUMN edges_json TEXT NOT NULL DEFAULT '[]'")
        inv_cols = {r["name"] for r in conn.execute("PRAGMA table_info(billing_invoices)").fetchall()}
        if "approval_status" not in inv_cols:
            conn.execute("ALTER TABLE billing_invoices ADD COLUMN approval_status TEXT NOT NULL DEFAULT 'PENDING_APPROVAL'")
        op_cols = {r["name"] for r in conn.execute("PRAGMA table_info(outreach_prospects)").fetchall()}
        if "approval_status" not in op_cols:
            conn.execute("ALTER TABLE outreach_prospects ADD COLUMN approval_status TEXT NOT NULL DEFAULT 'PENDING_APPROVAL'")

        # Seed default demo workspace and owner if empty
        existing = conn.execute("SELECT id FROM workspaces WHERE id = 'ws_demo'").fetchone()
        if not existing:
            from datetime import datetime, timezone
            from .security import hash_password

            now = datetime.now(timezone.utc).isoformat()
            settings = get_settings()
            conn.execute(
                """
                INSERT INTO workspaces (id, name, sector_key, currency, tier_id, sector_locked, sector_config_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                ("ws_demo", "City Motors & Precision Group", "dealership", "INR", "tier_4_ultra_pro", 1, "{}", now),
            )
            conn.execute(
                """
                INSERT INTO users (id, workspace_id, email, full_name, role, password_hash, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "usr_ashwin",
                    "ws_demo",
                    settings.admin_email,
                    "Ashwin G",
                    "owner",
                    hash_password(settings.admin_password),
                    now,
                ),
            )
            conn.execute(
                """
                INSERT INTO users (id, workspace_id, email, full_name, role, password_hash, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "usr_rep",
                    "ws_demo",
                    "rep@valueos.ai",
                    "Showroom Executive",
                    "rep",
                    hash_password(demo_account_password("RepDemo@2026!")),
                    now,
                ),
            )
            _seed_initial_records(conn, now)

        # Ensure isolated second tenant exists for multi-tenant isolation & pen-testing
        if not conn.execute("SELECT id FROM workspaces WHERE id = 'ws_tenant_b'").fetchone():
            from datetime import datetime, timezone
            from .security import hash_password

            now = datetime.now(timezone.utc).isoformat()
            conn.execute(
                """
                INSERT INTO workspaces (id, name, sector_key, currency, tier_id, sector_locked, sector_config_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                ("ws_tenant_b", "Horizon Realty Tenant B", "realestate", "USD", "tier_2_growth", 0, "{}", now),
            )
            conn.execute(
                """
                INSERT INTO users (id, workspace_id, email, full_name, role, password_hash, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                ("usr_tenant_b", "ws_tenant_b", "tenantb@valueos.ai", "Tenant B Owner", "owner", hash_password(demo_account_password("TenantB@2026!")), now),
            )
            lead_b = {
                "id": "lead_b_01",
                "workspace_id": "ws_tenant_b",
                "name": "Tenant B Secret Client",
                "phone": "+14155550199",
                "email": "secret.client@tenantb.example.com",
                "company": "Tenant B Holdings",
                "stage": "Site Visit Scheduled",
                "notes": "Confidential Tenant B record",
            }
            conn.execute(
                """
                INSERT INTO leads (
                    id, workspace_id, name, phone, email, company, sector_key, stage,
                    estimated_value, currency, bant_score, bant_breakdown_json,
                    custom_fields_json, evidence_receipts_json, rotting_status,
                    assigned_owner, source_channel, language, notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'realestate', ?, 450000, 'USD', 87, '{}', '{}', '[]', 'healthy', 'Tenant B Owner', 'Web', 'en', ?, ?, ?)
                """,
                (lead_b["id"], lead_b["workspace_id"], lead_b["name"], lead_b["phone"], lead_b["email"], lead_b["company"], lead_b["stage"], lead_b["notes"], now, now),
            )
            sync_lead_fts(conn, lead_b)


def _seed_initial_records(conn: sqlite3.Connection, now: str) -> None:
    sample_leads = [
        {
            "id": "lead_01",
            "workspace_id": "ws_demo",
            "name": "Arjun Mehta",
            "phone": "+919840112233",
            "email": "arjun.mehta@example.in",
            "company": "Mehta Logistics",
            "sector_key": "dealership",
            "stage": "Test Drive Booked",
            "estimated_value": 1650000.0,
            "currency": "INR",
            "bant_score": 91,
            "bant_breakdown": {"budget": 24, "authority": 23, "need": 24, "timeline": 20},
            "custom_fields": {
                "Vehicle Model & Variant": "Kushaq Monte Carlo 1.5 TSI",
                "VIN / Stock Number": "VIN-CM-8841",
                "Test-Drive Date & Time": "2026-12-13 11:30 AM",
                "Trade-In / Loan Status": "Pre-Approved HDFC",
                "Budget Range": "₹16L–₹19L",
            },
            "evidence_receipts": [
                {
                    "field": "Estimated Deal Value",
                    "value": "₹16,50,000",
                    "source": "WhatsApp Inquiry #WA-9041",
                    "snippet": "Looking at the 1.5 TSI Monte Carlo on-road around 16.5L with exchange.",
                    "confidence": 0.96,
                    "verified_price": True,
                },
                {
                    "field": "BANT Score",
                    "value": "91/100",
                    "source": "Profibuis Concierge™ Receipt",
                    "snippet": "Confirmed HDFC pre-approval + weekend showroom visit Saturday 11:30 AM.",
                    "confidence": 0.94,
                    "verified_price": True,
                },
            ],
            "rotting_status": "healthy",
            "assigned_owner": "Ashwin G",
            "source_channel": "WhatsApp",
            "language": "en",
            "notes": "Hot SUV buyer requesting Saturday test drive and trade-in appraisal.",
        },
        {
            "id": "lead_02",
            "workspace_id": "ws_demo",
            "name": "Priya Subramanian",
            "phone": "+919884556677",
            "email": "priya.s@example.in",
            "company": "Kaveri Clinics",
            "sector_key": "dealership",
            "stage": "Quote Sent",
            "estimated_value": 1120000.0,
            "currency": "INR",
            "bant_score": 84,
            "bant_breakdown": {"budget": 22, "authority": 22, "need": 21, "timeline": 19},
            "custom_fields": {
                "Vehicle Model & Variant": "Slavia Prestige 1.0 AT",
                "VIN / Stock Number": "VIN-CM-7720",
                "Test-Drive Date & Time": "Completed 2026-12-09",
                "Trade-In / Loan Status": "Corporate Lease",
                "Budget Range": "₹11L–₹14L",
            },
            "evidence_receipts": [
                {
                    "field": "Quoted On-Road Price",
                    "value": "₹11,20,000",
                    "source": "Quote PDF #Q-2026-118",
                    "snippet": "Approved corporate quote valid 7 days; zero price hallucination check passed.",
                    "confidence": 0.99,
                    "verified_price": True,
                }
            ],
            "rotting_status": "warning",
            "assigned_owner": "Karthick V",
            "source_channel": "QR Pamphlet",
            "language": "ta",
            "notes": "No reply for 52 hours after corporate quote sent — rotting-deal alert triggered.",
        },
        {
            "id": "lead_03",
            "workspace_id": "ws_demo",
            "name": "Rohan Deshmukh",
            "phone": "+919765443322",
            "email": "rohan.d@example.in",
            "company": "Apex Sheet Metal",
            "sector_key": "manufacturing",
            "stage": "Qualified Lead",
            "estimated_value": 640000.0,
            "currency": "INR",
            "bant_score": 88,
            "bant_breakdown": {"budget": 22, "authority": 24, "need": 23, "timeline": 19},
            "custom_fields": {
                "Job / Batch ID": "BATCH-SS304-Q4",
                "Material Grade & Quantity": "3mm SS-304 (420 sheets)",
                "Estimated vs Actual Cost": "+11.4% variance detected",
                "Scrap / Rework Notes": "Offcut nesting gap on CNC #2",
                "Delivery Deadline": "2026-12-22",
            },
            "evidence_receipts": [
                {
                    "field": "Detected Leakage",
                    "value": "₹6,40,000 / quarter",
                    "source": "Profibuis Command™ Ledger",
                    "snippet": "14 batches exceeded estimate by 11.4% on 3mm SS-304 sheets.",
                    "confidence": 0.91,
                    "verified_price": True,
                }
            ],
            "rotting_status": "healthy",
            "assigned_owner": "Ashwin G",
            "source_channel": "CSV Upload",
            "language": "hi",
            "notes": "Manufacturing pilot prospect migrating from spreadsheets.",
        },
        {
            "id": "lead_04",
            "workspace_id": "ws_demo",
            "name": "Ananya Narayanan",
            "phone": "+919820334455",
            "email": "ananya.n@example.in",
            "company": "Sterling Infra Group",
            "sector_key": "dealership",
            "stage": "WhatsApp Inquiry",
            "estimated_value": 500000.0,
            "currency": "INR",
            "bant_score": 82,
            "bant_breakdown": {"budget": 20, "authority": 21, "need": 22, "timeline": 19},
            "custom_fields": {
                "Vehicle Model & Variant": "Kylaq Prestige Executive",
                "VIN / Stock Number": "VIN-CM-9104",
                "Test-Drive Date & Time": "Pending Slot Confirmation",
                "Trade-In / Loan Status": "Corporate Fleet Purchase",
                "Budget Range": "₹5L Advance Booking",
            },
            "evidence_receipts": [
                {
                    "field": "Fleet Advance Deposit",
                    "value": "₹5,00,000",
                    "source": "Profibuis Concierge™ Receipt",
                    "snippet": "Requesting proforma GST quote for initial executive fleet allocation.",
                    "confidence": 0.95,
                    "verified_price": True,
                }
            ],
            "rotting_status": "healthy",
            "assigned_owner": "Karthick V",
            "source_channel": "WhatsApp",
            "language": "en",
            "notes": "New corporate fleet inquiry captured on WhatsApp in 1.3 seconds.",
        },
    ]

    for lead in sample_leads:
        conn.execute(
            """
            INSERT INTO leads (
                id, workspace_id, name, phone, email, company, sector_key, stage,
                estimated_value, currency, bant_score, bant_breakdown_json,
                custom_fields_json, evidence_receipts_json, rotting_status,
                assigned_owner, source_channel, language, notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                lead["id"],
                lead["workspace_id"],
                lead["name"],
                lead["phone"],
                lead["email"],
                lead["company"],
                lead["sector_key"],
                lead["stage"],
                lead["estimated_value"],
                lead["currency"],
                lead["bant_score"],
                json.dumps(lead["bant_breakdown"]),
                json.dumps(lead["custom_fields"]),
                json.dumps(lead["evidence_receipts"]),
                lead["rotting_status"],
                lead["assigned_owner"],
                lead["source_channel"],
                lead["language"],
                lead["notes"],
                now,
                now,
            ),
        )
        sync_lead_fts(conn, lead)

    conn.execute(
        """
        INSERT INTO opportunity_cases (
            id, workspace_id, title, sector_key, issue, evidence, confidence,
            forecast_value, forecast_label, approved_action, owner_name,
            baseline_rule, verified_result, status, mcp_mounted_json, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "oc_104",
            "ws_demo",
            "Slow Weekend WhatsApp Replies & Stalled Quote Follow-Ups",
            "dealership",
            "38% of weekend WhatsApp vehicle inquiries waited over 4 hours; 19 test-drive quotes lacked 48h follow-up.",
            "WhatsApp inquiry timestamps + showroom test-drive calendar + quote ledger.",
            "High (0.94) — verified directly from timestamped message logs",
            420000.0,
            "₹4,20,000 / mo forecasted pipeline recovery (Illustrative)",
            "Enable <2s LeadQualifierSwarm + 48h PipelineAutopilotSwarm stalled-quote drafts",
            "Ashwin G",
            "14-day pre-pilot median response time (4.2 hrs) vs post-pilot 14-day window",
            None,
            "approved",
            json.dumps(
                [
                    "mcp://whatsapp-lead-qualifier",
                    "mcp://industry-schema-adapter",
                    "mcp://evidence-baseline-ledger",
                ]
            ),
            now,
            now,
        ),
    )

    conn.execute(
        """
        INSERT INTO workflows (id, workspace_id, name, trigger_event, steps_json, active, run_count, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "wf_01",
            "ws_demo",
            "Sub-2s WhatsApp Lead Qualifier + Booking Link",
            "lead.inbound_whatsapp",
            json.dumps(
                [
                    {"step": 1, "agent": "Profibuis Aegis™", "action": "Verify opt-out & security compliance"},
                    {"step": 2, "agent": "Profibuis Concierge™", "action": "Score BANT & attach evidence receipt"},
                    {"step": 3, "agent": "Profibuis Retain™", "action": "Send booking link unless Human Takeover active"},
                ]
            ),
            1,
            42,
            now,
        ),
    )
    conn.execute(
        """
        INSERT INTO workflows (id, workspace_id, name, trigger_event, steps_json, active, run_count, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "wf_02",
            "ws_demo",
            "48h Rotting Deal Decay & SLA Reassignment",
            "lead.rotting_48h",
            json.dumps(
                [
                    {"step": 1, "agent": "Profibuis Retain™", "action": "Flag 48h deal decay & draft follow-up"},
                    {"step": 2, "agent": "Profibuis Command™", "action": "Await 1-click owner approval"},
                    {"step": 3, "agent": "Profibuis Retain™", "action": "Reassign SLA if untouched > 72h"},
                ]
            ),
            1,
            19,
            now,
        ),
    )

    conn.execute(
        """
        INSERT INTO booking_links (id, workspace_id, slug, title, sector_key, duration_minutes, host_name, bookings_count, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "bk_01",
            "ws_demo",
            "city-motors-test-drive",
            "VIP Showroom Test Drive & Valuation Slot",
            "dealership",
            30,
            "Showroom Concierge",
            14,
            now,
        ),
    )

    conn.execute(
        """
        INSERT INTO outreach_prospects (
            id, workspace_id, company_name, domain, contact_name, contact_email, contact_phone,
            icp_score, verified_observation, touch_count, stage, waterfall_json, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "pros_01",
            "ws_demo",
            "Southern Precision Gears Pvt Ltd",
            "southerngears.example.in",
            "Vikram Natarajan",
            "vikram@southerngears.example.in",
            "+919840998877",
            92,
            "Public product catalog lists 48 CNC turning SKUs with WhatsApp inquiry button lacking automated slot booking.",
            1,
            "touch_1_sent",
            json.dumps(
                {
                    "stage_1_directory": "Verified industrial listing (Chennai Auto Corridor)",
                    "stage_2_website_scan": "Detected 48 CNC SKUs & manual WhatsApp button",
                    "stage_3_contact_enrichment": "Operations Director verified",
                    "stage_4_icp_gate": "92/100 (>= 85 threshold passed)",
                }
            ),
            now,
        ),
    )

    sample_companies = [
        ("comp_01", "ws_demo", "Mehta Logistics", "Automotive Fleet & Transport", "Chennai", "https://mehtalogistics.example.in", "Mehta Holdings Group", "51-200", 1650000.0, "Ashwin G", "Key SUV & commercial fleet buyer"),
        ("comp_02", "ws_demo", "Kaveri Clinics", "Multi-Specialty Healthcare", "Coimbatore", "https://kavericlinics.example.in", "", "51-200", 1120000.0, "Karthick V", "Corporate medical executive vehicle lease"),
        ("comp_03", "ws_demo", "Apex Sheet Metal", "Discrete Precision Manufacturing", "Pune", "https://apexmetal.example.in", "Apex Industrial Corp", "201-500", 640000.0, "Ashwin G", "High-precision SS-304 fabrication partner"),
        ("comp_04", "ws_demo", "Sterling Infra Group", "Infrastructure & Engineering", "Bengaluru", "https://sterlinginfra.example.in", "", "201-500", 500000.0, "Karthick V", "New executive mobility allocation"),
    ]
    for c_row in sample_companies:
        conn.execute(
            """
            INSERT INTO companies (id, workspace_id, name, industry, city, website, parent_company, employee_band, annual_potential, owner_name, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*c_row, now),
        )

    sample_tasks = [
        ("tsk_01", "ws_demo", "lead_01", "Confirm Saturday 11:30 AM Kushaq 1.5 TSI test-drive slot & bay", "2026-12-13 10:00", "high", "Ashwin G", "open", "Sales Concierge"),
        ("tsk_02", "ws_demo", "lead_02", "Follow up on Corporate Slavia Prestige quote #Q-2026-118 (52h decay)", "2026-12-12 16:00", "urgent", "Karthick V", "open", "Lifecycle Retain"),
        ("tsk_03", "ws_demo", "lead_03", "Review SS-304 batch cost ledger & prepare CSV import validation", "2026-12-14 11:00", "medium", "Ashwin G", "open", "Revenue Command"),
    ]
    for t_row in sample_tasks:
        conn.execute(
            """
            INSERT INTO tasks (id, workspace_id, lead_id, title, due_at, priority, assigned_owner, status, source_engine, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*t_row, now),
        )

    conn.execute(
        """
        INSERT INTO autopilot_objectives (
            id, workspace_id, execution_id, objective, status, plan_json,
            tool_permissions_json, memory_scope, retry_budget, timeout_seconds,
            emergency_stopped, execution_log_json, approved_by, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "obj_01",
            "ws_demo",
            "exec_aether_01",
            "Follow up cleanly on quotes stalled over 48 hours while honoring active Human Takeover pauses",
            "awaiting_approval",
            json.dumps([
                {"step": 1, "title": "Inspect Stalled Quotes", "engine": "Profibuis Retain™", "tool": "crm.leads.query_rotting", "requires_approval": False, "status": "ready"},
                {"step": 2, "title": "Verify Human Takeover & Opt-Out Mask", "engine": "Profibuis Aegis™", "tool": "security.check_takeover_and_dnd", "requires_approval": False, "status": "ready"},
                {"step": 3, "title": "Send Grounded Follow-Up Drafts", "engine": "Profibuis Concierge™", "tool": "comms.whatsapp.send_approved", "requires_approval": True, "status": "gated"},
            ]),
            json.dumps(["crm.leads.read", "security.suppression.read", "comms.draft_only"]),
            "workspace_leads_and_cases",
            2,
            30,
            0,
            json.dumps([{"ts": now, "event": "Objective decomposed cleanly; awaiting owner approval before outbound send."}]),
            None,
            now,
            now,
        ),
    )

    sample_integrations = [
        ("int_wa", "ws_demo", "whatsapp_cloud", "WhatsApp Cloud API", "Messaging", "not_configured", "Webhook endpoint ready; add Meta Business Token", None, "Outbound calls pause in safe dry-run until live token verified."),
        ("int_gmail", "ws_demo", "gmail_smtp", "Gmail / Workspace SMTP", "Email", "not_configured", "Configure App Password or OAuth in env", None, "Consultative follow-ups render locally as verified previews until SMTP connected."),
        ("int_rzp", "ws_demo", "razorpay_upi", "Razorpay & UPI Gateway", "Billing", "sandbox_ready", "/api/v1/webhooks/razorpay (HMAC-SHA256 active)", now, "HMAC signature verification & invoice PDF engine online."),
        ("int_stripe", "ws_demo", "stripe_global", "Stripe Global Billing", "Billing", "sandbox_ready", "/api/v1/webhooks/stripe (HMAC-SHA256 active)", now, "USD/EUR/GBP/AED fixed-price checkout flows active."),
        ("int_tally", "ws_demo", "tally_quickbooks", "Tally XML & QuickBooks / Xero", "Accounting", "connected", "/api/v1/billing/exports/{format}", now, "Live structured export endpoint verified."),
        ("int_indiamart", "ws_demo", "indiamart_webhook", "IndiaMART Lead Connector", "Lead Capture", "sandbox_ready", "/api/v1/leads/webhook/indiamart", now, "Accepts signed webhook payloads straight into Pipeline."),
        ("int_justdial", "ws_demo", "justdial_webhook", "Justdial Lead Webhook", "Lead Capture", "sandbox_ready", "/api/v1/leads/webhook/justdial", now, "Maps incoming caller inquiries directly with Aegis validation."),
        ("int_webhooks", "ws_demo", "outbound_webhooks", "Custom Outbound Webhooks", "Automation", "connected", "Signed JSON event dispatcher", now, "Fires only when workflows explicitly execute webhook nodes."),
    ]
    for i_row in sample_integrations:
        conn.execute(
            """
            INSERT INTO integrations (id, workspace_id, connector_key, display_name, category, connection_status, endpoint_hint, last_verified_at, notes, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*i_row, now),
        )

    conn.execute(
        """
        INSERT OR IGNORE INTO sso_configs (workspace_id, provider_type, entity_id, sso_login_url, metadata_xml_url, certificate_fingerprint, magic_link_enabled, updated_at)
        VALUES ('ws_demo', 'oidc', 'https://profibuis.ai/sso/oidc/ws_demo', 'https://idp.partner.example.com/oauth2/authorize', 'https://idp.partner.example.com/saml/metadata.xml', 'SHA256:9F8A:4C11:PROFIBUIS:OIDC', 1, ?)
        """,
        (now,),
    )

    sample_playbooks = [
        ("pb_01", "ws_demo", "dealership", "Weekend SUV Test Drive Conversion", "Share exact on-road estimate with Saturday 11:30 AM bay hold and verified accessory breakdown.", "deal_won", 0.96),
        ("pb_02", "ws_demo", "dealership", "52-Hour Corporate Quote Recovery", "Deliver clean PDF proforma invoice alongside 2-hour human specialist callback option.", "manager_approved", 0.94),
    ]
    for pb_row in sample_playbooks:
        conn.execute(
            """
            INSERT INTO tenant_playbooks (id, workspace_id, sector_key, pattern_title, winning_response, source_event, confidence, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*pb_row, now),
        )

    from datetime import datetime, timedelta, timezone
    exp_soon = (datetime.now(timezone.utc) + timedelta(hours=36)).isoformat()
    exp_ok = (datetime.now(timezone.utc) + timedelta(days=28)).isoformat()
    conn.execute(
        """
        INSERT OR IGNORE INTO token_watchdog (id, workspace_id, provider_name, expires_at, status, updated_at)
        VALUES
            ('tok_wa', 'ws_demo', 'WhatsApp Cloud API Token', ?, 'expiring_soon', ?),
            ('tok_rzp', 'ws_demo', 'Razorpay HMAC Signing Secret', ?, 'healthy', ?)
        """,
        (exp_soon, now, exp_ok, now),
    )
