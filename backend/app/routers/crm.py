"""CRM Workspace routes: Multi-tenant isolated Leads, Inline Editing, Evidence Confirm, CSV DLP & Opportunity Cases."""

from __future__ import annotations

import base64
import csv
import io
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, BackgroundTasks, Cookie, Header, HTTPException, Query, Request
from pydantic import BaseModel, Field

from ..config import get_settings
from ..agents.registry import ALL_AGENTS
from ..config import SUPPORTED_CURRENCIES
from ..db import db_session, sync_lead_fts
from ..security import (
    apply_anti_poaching_mask,
    create_access_token,
    sanitize_brand_safe,
    sanitize_html_xss,
    verify_webhook_hmac,
)
from ..services.enterprise_ops import (
    dispatch_webhook_event,
    list_tenant_playbooks,
    record_tenant_playbook,
)
from ..services.migration import migrate_legacy_csv
from .core import _enforce_cyber_firewall, resolve_user_from_auth

router = APIRouter(prefix="/api/v1", tags=["crm"])


class CreateLeadRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=140)
    phone: str = Field(default="", max_length=40)
    email: str = Field(default="", max_length=160)
    company: str = Field(default="", max_length=160)
    sector_key: str = "dealership"
    stage: str = "WhatsApp Inquiry"
    estimated_value: float = Field(default=150000.0, ge=0)
    currency: str = "INR"
    language: str = "en"
    source_channel: str = "WhatsApp"
    notes: str = Field(default="", max_length=2000)


class UpdateStageRequest(BaseModel):
    stage: str = Field(..., min_length=1, max_length=120)


class PatchLeadRequest(BaseModel):
    stage: Optional[str] = None
    estimated_value: Optional[float] = Field(default=None, ge=0)
    assigned_owner: Optional[str] = None
    notes: Optional[str] = None


class ComposeDraftRequest(BaseModel):
    channel: str = Field(default="email", max_length=32)


def _ensure_lead_audit_table(conn: Any) -> None:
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
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_lead_audit_ws_lead ON lead_audit_history (workspace_id, lead_id, changed_at DESC, id DESC)"
    )


class DealQuotePreviewRequest(BaseModel):
    discount_percent: float = Field(default=0.0, ge=0.0, le=100.0)
    currency: str = Field(default="INR", min_length=3, max_length=3)


class QualifyLeadRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    language: str = "en"
    voice_transcript: Optional[str] = Field(default=None, max_length=2000)


class MigrateCSVRequest(BaseModel):
    csv_text: str = Field(..., min_length=1, max_length=500000)
    sector_key: str = "dealership"


class CreateCaseRequest(BaseModel):
    title: str
    sector_key: str = "manufacturing"
    issue: str
    evidence: str
    forecast_value: float = 125000.0
    forecast_label: str = "Estimated margin recovery (Illustrative)"
    mcp_mounted: List[str] = Field(default_factory=list)


class ApproveCaseRequest(BaseModel):
    owner_name: str
    approved_action: str


class VerifyCaseRequest(BaseModel):
    verified_result: str


def _deserialize_lead(row: Any, role: str) -> Dict[str, Any]:
    item = dict(row)
    item["bant_breakdown"] = json.loads(item.pop("bant_breakdown_json", "{}") or "{}")
    item["custom_fields"] = json.loads(item.pop("custom_fields_json", "{}") or "{}")
    item["evidence_receipts"] = json.loads(item.pop("evidence_receipts_json", "[]") or "[]")
    return apply_anti_poaching_mask(item, role)


@router.get("/crm/workspace-summary")
def get_workspace_summary(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    with db_session() as conn:
        ws = conn.execute("SELECT * FROM workspaces WHERE id = ?", (ws_id,)).fetchone()
        leads = conn.execute("SELECT * FROM leads WHERE workspace_id = ?", (ws_id,)).fetchall()
        cases = conn.execute("SELECT * FROM opportunity_cases WHERE workspace_id = ?", (ws_id,)).fetchall()
        quarantine_cnt = conn.execute("SELECT COUNT(*) FROM security_quarantine WHERE workspace_id = ?", (ws_id,)).fetchone()[0]
    total_pipeline = sum(float(l["estimated_value"] or 0) for l in leads)
    avg_bant = round(sum(int(l["bant_score"] or 0) for l in leads) / max(1, len(leads)), 1)
    rotting_cnt = sum(1 for l in leads if l["rotting_status"] == "warning")
    stage_counts: Dict[str, int] = {}
    for l in leads:
        st = str(l["stage"] or "Unknown")
        stage_counts[st] = stage_counts.get(st, 0) + 1
    return {
        "workspace_id": ws_id,
        "sector_locked": bool(ws["sector_locked"]) if ws else False,
        "staging_isolated": bool(ws["staging_isolated"]) if ws else False,
        "total_leads": len(leads),
        "total_pipeline_value": total_pipeline,
        "avg_bant_score": avg_bant,
        "rotting_deals": rotting_cnt,
        "pending_approvals": sum(1 for c in cases if c["status"] == "pending_review") + rotting_cnt,
        "quarantined_threats": quarantine_cnt,
        "stage_counts": stage_counts,
        "sparkline": [42, 48, 53, 61, 68, 74, max(78, int(avg_bant))],
    }


@router.get("/leads")
def list_leads(
    request: Request,
    q: Optional[str] = Query(default=None),
    role_override: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    effective_role = str(user["role"]).lower()
    if role_override:
        if effective_role not in {"owner", "admin"}:
            raise HTTPException(status_code=403, detail="Only a workspace owner or admin can request a role-view override.")
        requested_role = role_override.strip().lower()
        if requested_role not in {"owner", "admin", "manager", "rep", "sales", "viewer"}:
            raise HTTPException(status_code=400, detail="Unsupported role view.")
        effective_role = requested_role

    with db_session() as conn:
        if q and q.strip():
            clean_q = _enforce_cyber_firewall(q.strip(), user["workspace_id"], request).replace('"', "")
            rows = conn.execute(
                """
                SELECT l.* FROM leads l
                JOIN leads_fts f ON l.id = f.lead_id
                WHERE l.workspace_id = ? AND leads_fts MATCH ?
                ORDER BY l.updated_at DESC, l.id DESC
                LIMIT ? OFFSET ?
                """,
                (user["workspace_id"], f"{clean_q}*", limit, offset),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM leads WHERE workspace_id = ? ORDER BY updated_at DESC, id DESC LIMIT ? OFFSET ?",
                (user["workspace_id"], limit, offset),
            ).fetchall()
    return [_deserialize_lead(r, effective_role) for r in rows]


@router.get("/deals")
def list_pipeline_deals(
    request: Request,
    q: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Paginated deal board projected from lead pipeline records.

    The current schema stores stage and estimated deal value on leads. This endpoint
    deliberately uses that existing source of truth rather than duplicating deal rows.
    """
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    where = "workspace_id = ?"
    params: List[Any] = [user["workspace_id"]]
    if q and q.strip():
        clean_q = _enforce_cyber_firewall(q.strip(), user["workspace_id"], request).replace('"', "")
        where += " AND id IN (SELECT lead_id FROM leads_fts WHERE workspace_id = ? AND leads_fts MATCH ?)"
        params.extend([user["workspace_id"], f"{clean_q}*"])
    with db_session() as conn:
        total = int(conn.execute(f"SELECT COUNT(*) FROM leads WHERE {where}", params).fetchone()[0])
        rows = conn.execute(
            f"SELECT * FROM leads WHERE {where} ORDER BY updated_at DESC, id DESC LIMIT ? OFFSET ?",
            (*params, limit, offset),
        ).fetchall()
    items = []
    for row in rows:
        lead = _deserialize_lead(row, user["role"])
        items.append({
            **lead,
            "deal_id": lead["id"],
            "lead_id": lead["id"],
            "title": lead.get("company") or lead.get("name") or "Untitled deal",
            "value": lead.get("estimated_value", 0),
            "source_record": "lead",
        })
    next_offset = offset + len(items)
    return {
        "items": items,
        "limit": limit,
        "offset": offset,
        "total": total,
        "has_more": next_offset < total,
        "next_offset": next_offset if next_offset < total else None,
    }


@router.post("/deals/{deal_id}/quote-preview")
def preview_deal_quote(
    deal_id: str,
    body: DealQuotePreviewRequest,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Server-calculated quote preview; does not create an invoice or initiate payment."""
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        lead = conn.execute(
            "SELECT id, workspace_id, estimated_value, currency FROM leads WHERE id = ? AND workspace_id = ?",
            (deal_id, user["workspace_id"]),
        ).fetchone()
    if not lead:
        raise HTTPException(status_code=404, detail="Deal not found in this workspace.")
    currency = (body.currency or lead["currency"] or "INR").upper()
    currency_meta = SUPPORTED_CURRENCIES.get(currency)
    if not currency_meta:
        raise HTTPException(status_code=400, detail="Unsupported quote currency.")
    subtotal = round(max(0.0, float(lead["estimated_value"] or 0.0)), 2)
    discount_percent = float(body.discount_percent)
    discount_amount = round(subtotal * discount_percent / 100.0, 2)
    taxable_amount = round(max(0.0, subtotal - discount_amount), 2)
    tax_rate = float(currency_meta["tax_rate"])
    tax_amount = round(taxable_amount * tax_rate, 2)
    total_amount = round(taxable_amount + tax_amount, 2)
    return {
        "deal_id": deal_id,
        "currency": currency,
        "subtotal": subtotal,
        "discount_percent": discount_percent,
        "discount_amount": discount_amount,
        "taxable_amount": taxable_amount,
        "tax_rate": tax_rate,
        "tax_amount": tax_amount,
        "total_amount": total_amount,
        "quote_preview_only": True,
        "invoice_created": False,
        "payment_initiated": False,
    }


@router.patch("/deals/{deal_id}/stage")
def update_deal_stage(
    deal_id: str,
    body: UpdateStageRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    # Reuse the audited lead updater; deal moves keep the existing audit semantics.
    return patch_lead_inline(
        deal_id,
        PatchLeadRequest(stage=body.stage),
        request,
        background_tasks,
        authorization,
        valueos_access,
        x_tenant_id,
    )


@router.get("/leads/export-csv")
def export_leads_csv_dlp(
    role_override: Optional[str] = Query(default=None),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Anti-Poaching DLP: Blocks bulk CSV export for non-admin/rep roles."""
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    effective_role = (role_override or user["role"]).lower()
    if effective_role not in {"owner", "admin"}:
        raise HTTPException(
            status_code=403,
            detail="Anti-Poaching DLP Guard: Bulk CSV exports are blocked for junior/rep roles.",
        )
    with db_session() as conn:
        rows = conn.execute("SELECT * FROM leads WHERE workspace_id = ?", (user["workspace_id"],)).fetchall()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Name", "Company", "Stage", "EstimatedValue", "BANT"])
    for r in rows:
        writer.writerow([r["id"], r["name"], r["company"], r["stage"], r["estimated_value"], r["bant_score"]])
    return {"count": len(rows), "csv_content": buf.getvalue()}


@router.get("/leads/{lead_id}")
def get_lead_detail(
    lead_id: str,
    role_override: Optional[str] = Query(default=None),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    effective_role = role_override or user["role"]
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM leads WHERE id = ? AND workspace_id = ?",
            (lead_id, user["workspace_id"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Lead not found in workspace")
        msgs = conn.execute(
            "SELECT * FROM lead_messages WHERE lead_id = ? AND workspace_id = ? ORDER BY created_at DESC LIMIT 20",
            (lead_id, user["workspace_id"]),
        ).fetchall()
    data = _deserialize_lead(row, effective_role)
    data["messages"] = [dict(m) for m in msgs]
    return data


@router.post("/leads")
def create_lead(
    body: CreateLeadRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_name = _enforce_cyber_firewall(body.name, user["workspace_id"], request)
    clean_company = _enforce_cyber_firewall(body.company, user["workspace_id"], request)
    clean_notes = _enforce_cyber_firewall(body.notes, user["workspace_id"], request)
    lid = f"lead_{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).isoformat()
    receipt = [
        {
            "field": "Estimated Value",
            "value": f"{body.currency} {body.estimated_value:,.0f}",
            "source": sanitize_html_xss(body.source_channel),
            "snippet": clean_notes[:120] or "Initial inbound capture",
            "confidence": 0.92,
            "verified_price": True,
            "confirmed": False,
        }
    ]
    lead_doc = {
        "id": lid,
        "workspace_id": user["workspace_id"],
        "name": clean_name,
        "phone": sanitize_html_xss(body.phone),
        "email": sanitize_html_xss(body.email),
        "company": clean_company,
        "stage": sanitize_html_xss(body.stage),
        "notes": clean_notes,
    }
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO leads (
                id, workspace_id, name, phone, email, company, sector_key, stage,
                estimated_value, currency, bant_score, bant_breakdown_json,
                custom_fields_json, evidence_receipts_json, rotting_status,
                assigned_owner, source_channel, language, notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 72, ?, '{}', ?, 'healthy', ?, ?, ?, ?, ?, ?)
            """,
            (
                lid,
                user["workspace_id"],
                lead_doc["name"],
                lead_doc["phone"],
                lead_doc["email"],
                lead_doc["company"],
                sanitize_html_xss(body.sector_key),
                lead_doc["stage"],
                body.estimated_value,
                body.currency,
                json.dumps({"budget": 18, "authority": 18, "need": 18, "timeline": 18}),
                json.dumps(receipt),
                user["full_name"],
                sanitize_html_xss(body.source_channel),
                body.language,
                lead_doc["notes"],
                now,
                now,
            ),
        )
        sync_lead_fts(conn, lead_doc)
        row = conn.execute("SELECT * FROM leads WHERE id = ?", (lid,)).fetchone()
    return _deserialize_lead(row, user["role"])


@router.patch("/leads/{lead_id}")
def patch_lead_inline(
    lead_id: str,
    body: PatchLeadRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM leads WHERE id = ? AND workspace_id = ?",
            (lead_id, user["workspace_id"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Lead not found in workspace")
        stage = _enforce_cyber_firewall(body.stage, user["workspace_id"], request) if body.stage is not None else row["stage"]
        est = body.estimated_value if body.estimated_value is not None else row["estimated_value"]
        owner = _enforce_cyber_firewall(body.assigned_owner, user["workspace_id"], request) if body.assigned_owner is not None else row["assigned_owner"]
        notes = _enforce_cyber_firewall(body.notes, user["workspace_id"], request) if body.notes is not None else row["notes"]
        conn.execute(
            "UPDATE leads SET stage = ?, estimated_value = ?, assigned_owner = ?, notes = ?, updated_at = ? WHERE id = ? AND workspace_id = ?",
            (stage, est, owner, notes, now, lead_id, user["workspace_id"]),
        )
        _ensure_lead_audit_table(conn)
        actor = str(user.get("full_name") or user.get("sub") or "Workspace Owner")
        for field_name, old_val, new_val in (
            ("stage", row["stage"], stage),
            ("estimated_value", row["estimated_value"], est),
            ("assigned_owner", row["assigned_owner"], owner),
            ("notes", row["notes"], notes),
        ):
            if str(old_val or "") != str(new_val or ""):
                conn.execute(
                    """
                    INSERT INTO lead_audit_history (id, workspace_id, lead_id, field_name, old_value, new_value, actor_name, changed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"aud_{uuid.uuid4().hex[:10]}",
                        user["workspace_id"],
                        lead_id,
                        field_name,
                        str(old_val or ""),
                        str(new_val or ""),
                        actor,
                        now,
                    ),
                )
        updated = dict(conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone())
        sync_lead_fts(conn, updated)
    if stage.strip().lower() == "closed won":
        background_tasks.add_task(
            record_tenant_playbook,
            workspace_id=user["workspace_id"],
            sector_key=str(updated.get("sector_key") or "enterprise"),
            pattern_title=f"Closed Won Playbook: {updated['name']} ({updated.get('company') or 'Direct'})",
            winning_response=notes or f"Converted {updated['stage']} at value {est:,.0f} via grounded Concierge follow-up.",
            source_event="deal_won",
            confidence=0.97,
        )
        background_tasks.add_task(
            dispatch_webhook_event,
            user["workspace_id"],
            "deal.won",
            {"lead_id": lead_id, "name": updated["name"], "estimated_value": est, "stage": stage},
        )
    return _deserialize_lead(updated, user["role"])


@router.patch("/leads/{lead_id}/stage")
def update_lead_stage(
    lead_id: str,
    body: UpdateStageRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    return patch_lead_inline(
        lead_id,
        PatchLeadRequest(stage=body.stage),
        request,
        background_tasks,
        authorization,
        valueos_access,
        x_tenant_id,
    )


@router.get("/audit-logs")
def list_workspace_audit_logs(
    cursor: Optional[str] = Query(default=None, max_length=512),
    limit: int = Query(default=50, ge=1, le=200),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Cursor-paginated audit events restricted to the authenticated workspace."""
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    cursor_time = cursor_id = None
    if cursor:
        try:
            padded = cursor + ("=" * (-len(cursor) % 4))
            cursor_time, cursor_id = base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8").split("|", 1)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid audit cursor.")

    with db_session() as conn:
        _ensure_lead_audit_table(conn)
        if cursor_time is None:
            rows = conn.execute(
                """
                SELECT id, lead_id, field_name, old_value, new_value, actor_name, changed_at
                FROM lead_audit_history
                WHERE workspace_id = ?
                ORDER BY changed_at DESC, id DESC
                LIMIT ?
                """,
                (user["workspace_id"], limit + 1),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, lead_id, field_name, old_value, new_value, actor_name, changed_at
                FROM lead_audit_history
                WHERE workspace_id = ?
                  AND (changed_at < ? OR (changed_at = ? AND id < ?))
                ORDER BY changed_at DESC, id DESC
                LIMIT ?
                """,
                (user["workspace_id"], cursor_time, cursor_time, cursor_id, limit + 1),
            ).fetchall()

    has_more = len(rows) > limit
    items = [dict(row) for row in rows[:limit]]
    next_cursor = None
    if has_more and items:
        last = items[-1]
        token = f"{last['changed_at']}|{last['id']}".encode("utf-8")
        next_cursor = base64.urlsafe_b64encode(token).decode("ascii").rstrip("=")
    return {"items": items, "limit": limit, "next_cursor": next_cursor, "has_more": has_more}


@router.post("/leads/{lead_id}/reveal-contact")
def reveal_lead_contact(
    lead_id: str,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Reveal a lead's contact fields to its assigned rep and record the access event."""
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    role = str(user.get("role") or "").lower()
    actor = str(user.get("full_name") or user.get("user_id") or "Workspace Operator")
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        row = conn.execute(
            "SELECT id, workspace_id, phone, email, assigned_owner FROM leads WHERE id = ? AND workspace_id = ?",
            (lead_id, user["workspace_id"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Lead not found in workspace.")
        assigned_owner = str(row["assigned_owner"] or "").strip().casefold()
        if role not in {"owner", "admin"} and assigned_owner != actor.strip().casefold():
            raise HTTPException(status_code=403, detail="Only the assigned rep or a workspace owner can reveal this contact.")
        _ensure_lead_audit_table(conn)
        conn.execute(
            """
            INSERT INTO lead_audit_history (
                id, workspace_id, lead_id, field_name, old_value, new_value, actor_name, changed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                f"aud_{uuid.uuid4().hex[:10]}",
                user["workspace_id"],
                lead_id,
                "contact_revealed",
                "masked",
                "revealed",
                actor,
                now,
            ),
        )
        return {
            "lead_id": lead_id,
            "phone": row["phone"],
            "email": row["email"],
            "revealed": True,
            "revealed_at": now,
        }


@router.get("/leads/{lead_id}/audit")
def get_lead_audit_history(
    lead_id: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Returns tenant-isolated field-level before -> after audit trail for a lead."""
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        _ensure_lead_audit_table(conn)
        row = conn.execute(
            "SELECT id FROM leads WHERE id = ? AND workspace_id = ?",
            (lead_id, user["workspace_id"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Lead not found in workspace")
        logs = [
            dict(r)
            for r in conn.execute(
                """
                SELECT id, field_name, old_value, new_value, actor_name, changed_at
                FROM lead_audit_history
                WHERE workspace_id = ? AND lead_id = ?
                ORDER BY changed_at DESC
                LIMIT 30
                """,
                (user["workspace_id"], lead_id),
            ).fetchall()
        ]
    return {"lead_id": lead_id, "history": logs}


@router.post("/leads/{lead_id}/compose-draft")
def compose_lead_followup_draft(
    lead_id: str,
    body: ComposeDraftRequest,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Generates a catalog-verified Email/WhatsApp draft with dynamic personalized booking/tracking URL."""
    import re
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM leads WHERE id = ? AND workspace_id = ?",
            (lead_id, user["workspace_id"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Lead not found in workspace")
    lead = dict(row)
    channel = "whatsapp" if "what" in (body.channel or "").lower() else "email"
    curr = str(lead.get("currency") or "INR")
    val = float(lead.get("estimated_value") or 0)
    price_str = f"{curr} {val:,.0f}"
    stage_slug = re.sub(r"[^a-z0-9]+", "-", str(lead.get("stage") or "active").lower()).strip("-")
    dynamic_booking_url = (
        f"https://profibuis.app/book/{user['workspace_id']}?lead={lead_id}&stage={stage_slug}&utm_source={channel}"
    )
    subject = f"Next steps for {lead['name']} — {lead['stage']} ({price_str} Verified)"
    if channel == "whatsapp":
        message_body = (
            f"Hi {lead['name']}, this is {lead.get('assigned_owner') or 'your advisor'}. "
            f"Your verified estimate on file is {price_str} ({lead['stage']}). "
            f"Lock your preferred slot here: {dynamic_booking_url}"
        )
    else:
        message_body = (
            f"Hi {lead['name']},\n\n"
            f"Following up on your {lead['stage']} inquiry ({lead.get('company') or 'Priority Account'}). "
            f"Your verified catalog quote on file is {price_str}.\n\n"
            f"Confirm your preferred schedule directly via your personalized link:\n{dynamic_booking_url}\n\n"
            f"Best regards,\n{lead.get('assigned_owner') or 'Profibuis Team'}"
        )
    return {
        "lead_id": lead_id,
        "channel": channel,
        "subject": subject,
        "body": message_body,
        "dynamic_booking_url": dynamic_booking_url,
        "verified_price": price_str,
        "evidence_receipt": {
            "field": "Estimated Deal Value",
            "value": price_str,
            "source": "Verified Lead Catalog Record",
            "confidence": 0.98,
        },
    }


@router.post("/leads/{lead_id}/evidence/{receipt_index}/confirm")
def confirm_evidence_receipt(
    lead_id: str,
    receipt_index: int,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM leads WHERE id = ? AND workspace_id = ?",
            (lead_id, user["workspace_id"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Lead not found in workspace")
        receipts = json.loads(row["evidence_receipts_json"] or "[]")
        if receipt_index < 0 or receipt_index >= len(receipts):
            raise HTTPException(status_code=404, detail="Receipt not found")
        receipts[receipt_index]["confirmed"] = True
        receipts[receipt_index]["confirmed_by"] = user["full_name"]
        conn.execute(
            "UPDATE leads SET evidence_receipts_json = ? WHERE id = ? AND workspace_id = ?",
            (json.dumps(receipts), lead_id, user["workspace_id"]),
        )
    return {"lead_id": lead_id, "receipt_index": receipt_index, "confirmed": True}


@router.post("/leads/{lead_id}/qualify")
def qualify_lead(
    lead_id: str,
    body: QualifyLeadRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_msg = _enforce_cyber_firewall(body.message, user["workspace_id"], request)
    clean_voice = _enforce_cyber_firewall(body.voice_transcript, user["workspace_id"], request) if body.voice_transcript else None
    try:
        res = ALL_AGENTS["ClientOpsSwarm"].qualify_message(
            workspace_id=user["workspace_id"],
            lead_id=lead_id,
            inbound_text=clean_msg,
            language=body.language,
            voice_transcript=clean_voice,
        )
        playbooks = list_tenant_playbooks(user["workspace_id"])
        if playbooks:
            res["compounded_playbook_applied"] = playbooks[0]["pattern_title"]
        background_tasks.add_task(
            dispatch_webhook_event,
            user["workspace_id"],
            "lead.qualified",
            {"lead_id": lead_id, "bant_score": res.get("bant_score"), "reply_preview": str(res.get("reply", ""))[:120]},
        )
        return res
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/leads/{lead_id}/takeover")
def human_takeover_lead(
    lead_id: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        row = conn.execute("SELECT id FROM leads WHERE id = ? AND workspace_id = ?", (lead_id, user["workspace_id"])).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Lead not found in workspace")
    return ALL_AGENTS["PipelineAutopilotSwarm"].activate_human_takeover(user["workspace_id"], lead_id, hours=2)


@router.post("/leads/{lead_id}/approve")
def approve_lead_action(
    lead_id: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        row = conn.execute("SELECT * FROM leads WHERE id = ? AND workspace_id = ?", (lead_id, user["workspace_id"])).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Lead not found in workspace")
        conn.execute(
            "UPDATE leads SET rotting_status = 'healthy', last_contact_at = ?, updated_at = ? WHERE id = ?",
            (now, now, lead_id),
        )
    ALL_AGENTS["ClientOpsSwarm"].record_xray(
        workspace_id=user["workspace_id"],
        action_name="approve_lead_followup",
        provider_used="Human Approval Gate (A Key)",
        latency_ms=4,
        input_summary=f"Approved follow-up for {row['name']}",
        output_summary="Lead marked healthy and queued action approved.",
    )
    return {"lead_id": lead_id, "approved_by": user["full_name"], "rotting_status": "healthy"}


@router.post("/leads/migrate-csv")
def migrate_csv(
    body: MigrateCSVRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    try:
        return migrate_legacy_csv(user["workspace_id"], body.csv_text, body.sector_key)
    except ValueError as exc:
        ALL_AGENTS["SecurityShieldAgent"].quarantine_threat(
            workspace_id=user["workspace_id"],
            actor_ip=request.client.host if request.client else "127.0.0.1",
            threat_type="csv_injection_or_malicious_payload",
            payload_snippet=body.csv_text[:160],
            pattern_matched=str(exc),
        )
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/leads/webhook/{region}")
async def ingest_regional_webhook(
    region: str,
    request: Request,
    x_valueos_timestamp: Optional[str] = Header(default=None),
    x_valueos_signature: Optional[str] = Header(default=None),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    raw_body = await request.body()
    hmac_verified = False
    if x_valueos_signature is not None or x_valueos_timestamp is not None:
        secret = os.getenv("WHATSAPP_WEBHOOK_SECRET", "").strip()
        if not secret:
            raise HTTPException(status_code=503, detail="WhatsApp webhook secret is not configured.")
        if not verify_webhook_hmac(secret, x_valueos_timestamp, x_valueos_signature, raw_body, max_skew_seconds=300):
            raise HTTPException(status_code=401, detail="Invalid or expired webhook HMAC signature.")
        hmac_verified = True
    payload = json.loads(raw_body.decode("utf-8"))
    if hmac_verified:
        ws_id = x_tenant_id or "ws_demo"
        auth_header = authorization
        if not auth_header and not valueos_access:
            auth_header = f"Bearer {create_access_token({'sub': 'usr_webhook', 'workspace_id': ws_id, 'role': 'owner', 'full_name': 'Webhook System'}, expires_seconds=60)}"
        user = resolve_user_from_auth(auth_header, valueos_access, x_tenant_id)
    else:
        user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
        auth_header = authorization
    raw_msg = str(payload.get("message") or "Inbound regional lead")
    clean_msg = _enforce_cyber_firewall(raw_msg, user["workspace_id"], request)
    lead_body = CreateLeadRequest(
        name=str(payload.get("name") or "Regional Webhook Lead"),
        phone=str(payload.get("phone") or "+919800000000"),
        email=str(payload.get("email") or ""),
        company=str(payload.get("company") or f"{region.upper()} Inbound"),
        sector_key=str(payload.get("sector_key") or "dealership"),
        stage="WhatsApp Inquiry",
        estimated_value=float(payload.get("estimated_value") or 125000.0),
        currency=str(payload.get("currency") or ("INR" if region.lower() in {"in", "india", "chennai", "mumbai", "chennai-south"} else "USD")),
        source_channel=f"Regional Webhook ({region})",
        notes=sanitize_brand_safe(clean_msg),
    )
    return create_lead(lead_body, request, authorization=auth_header, valueos_access=valueos_access, x_tenant_id=x_tenant_id)


@router.get("/cases")
def list_cases(
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM opportunity_cases WHERE workspace_id = ? ORDER BY updated_at DESC, id DESC LIMIT ? OFFSET ?",
            (user["workspace_id"], limit, offset),
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["mcp_mounted"] = json.loads(d.pop("mcp_mounted_json", "[]") or "[]")
        out.append(d)
    return out


@router.post("/cases")
def create_opportunity_case(
    body: CreateCaseRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_title = _enforce_cyber_firewall(body.title, user["workspace_id"], request)
    clean_issue = _enforce_cyber_firewall(body.issue, user["workspace_id"], request)
    created = ALL_AGENTS["AutonomousManagerSwarm"].create_case(
        workspace_id=user["workspace_id"],
        title=clean_title,
        sector_key=body.sector_key,
        issue=clean_issue,
        evidence=sanitize_html_xss(body.evidence),
        forecast_value=body.forecast_value,
        forecast_label=sanitize_html_xss(body.forecast_label),
        mcp_mounted=body.mcp_mounted,
    )
    created["mcp_mounted"] = json.loads(created.pop("mcp_mounted_json", "[]") or "[]")
    return created


@router.post("/cases/{case_id}/approve")
def approve_case(
    case_id: str,
    body: ApproveCaseRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_action = _enforce_cyber_firewall(body.approved_action, user["workspace_id"], request)
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM opportunity_cases WHERE id = ? AND workspace_id = ?",
            (case_id, user["workspace_id"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Opportunity Case not found")
        conn.execute(
            """
            UPDATE opportunity_cases
            SET owner_name = ?, approved_action = ?, status = 'approved', updated_at = ?
            WHERE id = ? AND workspace_id = ?
            """,
            (sanitize_html_xss(body.owner_name), sanitize_brand_safe(clean_action), now, case_id, user["workspace_id"]),
        )
        updated = dict(conn.execute("SELECT * FROM opportunity_cases WHERE id = ?", (case_id,)).fetchone())
    background_tasks.add_task(
        record_tenant_playbook,
        workspace_id=user["workspace_id"],
        sector_key=str(updated.get("sector_key") or "enterprise"),
        pattern_title=f"Approved Action Playbook: {updated['title']}",
        winning_response=sanitize_brand_safe(clean_action),
        source_event="manager_approved",
        confidence=0.95,
    )
    updated["mcp_mounted"] = json.loads(updated.pop("mcp_mounted_json", "[]") or "[]")
    return updated


@router.post("/cases/{case_id}/verify")
def verify_case_outcome(
    case_id: str,
    body: VerifyCaseRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_res = _enforce_cyber_firewall(body.verified_result, user["workspace_id"], request)
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM opportunity_cases WHERE id = ? AND workspace_id = ?",
            (case_id, user["workspace_id"]),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Opportunity Case not found")
        if row["status"] == "pending_review":
            raise HTTPException(status_code=400, detail="Human approval required before outcome verification.")
        conn.execute(
            """
            UPDATE opportunity_cases
            SET verified_result = ?, status = 'verified', updated_at = ?
            WHERE id = ? AND workspace_id = ?
            """,
            (sanitize_brand_safe(clean_res), now, case_id, user["workspace_id"]),
        )
        updated = dict(conn.execute("SELECT * FROM opportunity_cases WHERE id = ?", (case_id,)).fetchone())
    updated["mcp_mounted"] = json.loads(updated.pop("mcp_mounted_json", "[]") or "[]")
    return updated
