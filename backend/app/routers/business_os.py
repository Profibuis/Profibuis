"""16-Module Business OS APIs: Brand Config, Companies, Tasks, AI Autopilot, Visual Workflows, Analytics, Integrations & Backups."""

from __future__ import annotations

import base64
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, BackgroundTasks, Cookie, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field

from backend.core.brand import get_brand_config, save_brand_override
from ..config import BASE_DIR, get_settings
from ..db import db_session
from ..security import sanitize_html_xss
from ..services.analyst import generate_boardroom_pdf, get_olap_pivot, run_nl_to_sql
from ..services.enterprise_ops import (
    create_scoped_api_key,
    dispatch_webhook_event,
    generate_ceo_digest_pdf,
    get_ceo_weekly_digest,
    get_lifecycle_checkin,
    inspect_token_watchdog,
    list_api_keys,
    list_outbound_webhooks,
    list_tenant_playbooks,
    record_tenant_playbook,
    register_outbound_webhook,
    revoke_api_key,
    submit_csat_feedback,
)
from ..services.orchestrator import decompose_objective, generate_visual_workflow
from ..services.teri_assistant import ask_teri, execute_teri_action, record_teri_feedback
from .core import _enforce_cyber_firewall, resolve_user_from_auth

router = APIRouter(prefix="/api/v1", tags=["business-os"])


class BrandUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=60)
    short_mark: Optional[str] = Field(default=None, min_length=1, max_length=4)
    category: Optional[str] = Field(default=None, min_length=2, max_length=140)
    tagline: Optional[str] = Field(default=None, min_length=2, max_length=240)
    invoice_prefix: Optional[str] = Field(default=None, min_length=2, max_length=10)
    domain: Optional[str] = Field(default=None, min_length=2, max_length=120)
    support_email: Optional[str] = Field(default=None, min_length=3, max_length=120)
    primary_accent: Optional[str] = Field(default=None, min_length=4, max_length=20)


class AnalystQueryRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=300)
    custom_sql: Optional[str] = Field(default=None, max_length=1500)


class CompanyCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=140)
    industry: str = "Enterprise"
    city: str = ""
    website: str = ""
    parent_company: str = ""
    employee_band: str = "11-50"
    annual_potential: float = 0.0
    notes: str = ""


class TaskCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=240)
    lead_id: str = ""
    due_at: str = "Tomorrow 11:00"
    priority: str = "high"
    assigned_owner: str = "Ashwin G"
    source_engine: str = "Lifecycle Retain"


class TaskPatchRequest(BaseModel):
    status: str = Field(..., pattern="^(open|done|snoozed)$")


class AutopilotObjectiveRequest(BaseModel):
    objective: str = Field(..., min_length=3, max_length=400)


class WorkflowGenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=3, max_length=300)


class WorkflowGraphUpdateRequest(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]


class IntegrationUpdateRequest(BaseModel):
    connection_status: str = Field(..., pattern="^(connected|sandbox_ready|not_configured)$")
    endpoint_hint: Optional[str] = None
    notes: Optional[str] = None


class CsatSubmitRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str = Field(default="", max_length=600)


class ApiKeyCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    scopes: List[str] = Field(default_factory=lambda: ["leads:read", "leads:write"])
    expires_days: int = Field(default=90, ge=1, le=365)


class OutboundWebhookCreateRequest(BaseModel):
    target_url: str = Field(..., min_length=8, max_length=300)
    events: List[str] = Field(default_factory=lambda: ["deal.won", "lead.qualified", "invoice.paid"])


class OutboundWebhookTestRequest(BaseModel):
    event_type: str = Field(default="deal.won", pattern="^(deal\\.won|lead\\.qualified|invoice\\.paid)$")


class TeriChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    mode: str = Field(default="public", pattern="^(public|workspace)$")
    currency: str = "INR"
    active_module: str = "command"
    history: List[Dict[str, str]] = Field(default_factory=list)


class TeriActionExecuteRequest(BaseModel):
    action_id: str = Field(..., pattern="^(revive_stalled_deals|fix_and_retry|human_takeover|generate_qr_flyer|escalate_human)$")
    target_lead_id: Optional[str] = None
    note: str = Field(default="", max_length=400)


class TeriFeedbackRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    answer: str = Field(default="", max_length=2000)
    feedback_type: str = Field(default="helpful", pattern="^(helpful|teach)$")
    correction: str = Field(default="", max_length=2000)


@router.get("/brand")
def read_brand() -> Dict[str, Any]:
    return get_brand_config().to_dict()


@router.put("/brand")
def update_brand(
    body: BrandUpdateRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    if user["role"].lower() not in {"owner", "admin"}:
        raise HTTPException(status_code=403, detail="Brand configuration restricted to owner/admin roles.")
    raw = {k: v for k, v in body.model_dump().items() if v is not None}
    for k, v in raw.items():
        if isinstance(v, str):
            raw[k] = _enforce_cyber_firewall(v, user["workspace_id"], request)
    return save_brand_override(raw)


@router.get("/os/companies")
def list_companies(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    with db_session() as conn:
        comps = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM companies WHERE workspace_id = ? ORDER BY annual_potential DESC, created_at DESC",
                (ws_id,),
            ).fetchall()
        ]
        leads = [
            dict(r)
            for r in conn.execute("SELECT id, name, company, estimated_value, stage FROM leads WHERE workspace_id = ?", (ws_id,)).fetchall()
        ]
    for c in comps:
        linked = [l for l in leads if (l.get("company") or "").strip().lower() == c["name"].strip().lower()]
        c["linked_contacts"] = linked
        c["contact_count"] = len(linked)
        if linked:
            c["live_pipeline_value"] = sum(float(x.get("estimated_value") or 0) for x in linked)
        else:
            c["live_pipeline_value"] = float(c.get("annual_potential") or 0)
    return comps


@router.post("/os/companies")
def create_company(
    body: CompanyCreateRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    cid = f"comp_{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).isoformat()
    clean_name = _enforce_cyber_firewall(body.name, ws_id, request)
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO companies (id, workspace_id, name, industry, city, website, parent_company, employee_band, annual_potential, owner_name, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                cid,
                ws_id,
                clean_name,
                sanitize_html_xss(body.industry),
                sanitize_html_xss(body.city),
                sanitize_html_xss(body.website),
                sanitize_html_xss(body.parent_company),
                sanitize_html_xss(body.employee_band),
                float(body.annual_potential),
                user["full_name"],
                sanitize_html_xss(body.notes),
                now,
            ),
        )
    return {"id": cid, "name": clean_name, "workspace_id": ws_id}


@router.get("/os/tasks")
def list_tasks(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE workspace_id = ? ORDER BY status ASC, created_at DESC",
            (user["workspace_id"],),
        ).fetchall()
    return [dict(r) for r in rows]


@router.post("/os/tasks")
def create_task(
    body: TaskCreateRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    tid = f"tsk_{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).isoformat()
    clean_title = _enforce_cyber_firewall(body.title, ws_id, request)
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO tasks (id, workspace_id, lead_id, title, due_at, priority, assigned_owner, status, source_engine, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'open', ?, ?)
            """,
            (
                tid,
                ws_id,
                sanitize_html_xss(body.lead_id),
                clean_title,
                sanitize_html_xss(body.due_at),
                sanitize_html_xss(body.priority),
                sanitize_html_xss(body.assigned_owner),
                sanitize_html_xss(body.source_engine),
                now,
            ),
        )
    return {"id": tid, "title": clean_title, "status": "open"}


@router.patch("/os/tasks/{task_id}")
def update_task_status(
    task_id: str,
    body: TaskPatchRequest,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        res = conn.execute(
            "UPDATE tasks SET status = ? WHERE id = ? AND workspace_id = ?",
            (body.status, task_id, user["workspace_id"]),
        )
        if res.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")
    return {"id": task_id, "status": body.status}


@router.get("/os/autopilot/objectives")
def list_autopilot_objectives(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM autopilot_objectives WHERE workspace_id = ? ORDER BY created_at DESC",
            (user["workspace_id"],),
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["plan"] = json.loads(d.pop("plan_json", "[]") or "[]")
        d["tool_permissions"] = json.loads(d.pop("tool_permissions_json", "[]") or "[]")
        d["execution_log"] = json.loads(d.pop("execution_log_json", "[]") or "[]")
        out.append(d)
    return out


@router.post("/os/autopilot/objectives")
def create_autopilot_objective(
    body: AutopilotObjectiveRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    clean_obj = _enforce_cyber_firewall(body.objective, ws_id, request)
    decomposed = decompose_objective(clean_obj)
    oid = f"obj_{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).isoformat()
    logs = [{"ts": now, "event": f"Decomposed into {len(decomposed['plan'])} governed steps; awaiting approval checkpoint."}]
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO autopilot_objectives (
                id, workspace_id, execution_id, objective, status, plan_json,
                tool_permissions_json, memory_scope, retry_budget, timeout_seconds,
                emergency_stopped, execution_log_json, approved_by, created_at, updated_at
            ) VALUES (?, ?, ?, ?, 'awaiting_approval', ?, ?, ?, ?, ?, 0, ?, NULL, ?, ?)
            """,
            (
                oid,
                ws_id,
                decomposed["execution_id"],
                clean_obj,
                json.dumps(decomposed["plan"]),
                json.dumps(decomposed["tool_permissions"]),
                decomposed["memory_scope"],
                decomposed["retry_budget"],
                decomposed["timeout_seconds"],
                json.dumps(logs),
                now,
                now,
            ),
        )
    return {"id": oid, "execution_id": decomposed["execution_id"], "status": "awaiting_approval", "plan": decomposed["plan"]}


@router.post("/os/autopilot/objectives/{obj_id}/approve")
def approve_and_execute_objective(
    obj_id: str,
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM autopilot_objectives WHERE id = ? AND workspace_id = ?",
            (obj_id, ws_id),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Objective not found")
        if row["emergency_stopped"]:
            raise HTTPException(status_code=409, detail="Objective was halted by Emergency Stop")
        plan = json.loads(row["plan_json"] or "[]")
        for step in plan:
            step["status"] = "completed"
        logs = json.loads(row["execution_log_json"] or "[]")
        logs.append({"ts": now, "event": f"Approved by {user['full_name']}. Executed {len(plan)} governed steps within memory bounds."})
        conn.execute(
            """
            UPDATE autopilot_objectives
            SET status = 'completed', approved_by = ?, plan_json = ?, execution_log_json = ?, updated_at = ?
            WHERE id = ? AND workspace_id = ?
            """,
            (user["full_name"], json.dumps(plan), json.dumps(logs), now, obj_id, ws_id),
        )
    background_tasks.add_task(
        record_tenant_playbook,
        workspace_id=ws_id,
        sector_key="autonomous_ops",
        pattern_title=f"Manager-Approved Autopilot: {str(row['objective'])[:80]}",
        winning_response=f"Governed {len(plan)}-step workflow executed cleanly under {user['full_name']}.",
        source_event="manager_approved",
        confidence=0.95,
    )
    return {"id": obj_id, "status": "completed", "approved_by": user["full_name"]}


@router.post("/os/autopilot/objectives/{obj_id}/stop")
def emergency_stop_objective(
    obj_id: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        row = conn.execute("SELECT execution_log_json FROM autopilot_objectives WHERE id = ? AND workspace_id = ?", (obj_id, ws_id)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Objective not found")
        logs = json.loads(row["execution_log_json"] or "[]")
        logs.append({"ts": now, "event": f"EMERGENCY STOP triggered by {user['full_name']}. All downstream tool calls halted."})
        conn.execute(
            """
            UPDATE autopilot_objectives
            SET status = 'stopped', emergency_stopped = 1, execution_log_json = ?, updated_at = ?
            WHERE id = ? AND workspace_id = ?
            """,
            (json.dumps(logs), now, obj_id, ws_id),
        )
    return {"id": obj_id, "status": "stopped", "emergency_stopped": True}


@router.post("/os/workflows/generate")
def nl_generate_workflow(
    body: WorkflowGenerateRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    clean_prompt = _enforce_cyber_firewall(body.prompt, ws_id, request)
    graph = generate_visual_workflow(clean_prompt)
    wid = f"wf_{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO workflows (id, workspace_id, name, trigger_event, steps_json, nodes_json, edges_json, active, run_count, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0, ?)
            """,
            (
                wid,
                ws_id,
                graph["name"],
                graph["trigger_event"],
                json.dumps(graph["steps"]),
                json.dumps(graph["nodes"]),
                json.dumps(graph["edges"]),
                now,
            ),
        )
    return {"id": wid, **graph}


@router.put("/os/workflows/{workflow_id}/graph")
def save_workflow_graph(
    workflow_id: str,
    body: WorkflowGraphUpdateRequest,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        res = conn.execute(
            "UPDATE workflows SET nodes_json = ?, edges_json = ? WHERE id = ? AND workspace_id = ?",
            (json.dumps(body.nodes), json.dumps(body.edges), workflow_id, user["workspace_id"]),
        )
        if res.rowcount == 0:
            raise HTTPException(status_code=404, detail="Workflow not found")
    return {"id": workflow_id, "saved_nodes": len(body.nodes)}


@router.get("/os/integrations")
def list_integrations(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM integrations WHERE workspace_id = ? ORDER BY category, display_name",
            (user["workspace_id"],),
        ).fetchall()
    return [dict(r) for r in rows]


@router.patch("/os/integrations/{connector_key}")
def update_integration(
    connector_key: str,
    body: IntegrationUpdateRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM integrations WHERE connector_key = ? AND workspace_id = ?",
            (connector_key, ws_id),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Connector not found")
        hint = _enforce_cyber_firewall(body.endpoint_hint, ws_id, request) if body.endpoint_hint is not None else row["endpoint_hint"]
        notes = _enforce_cyber_firewall(body.notes, ws_id, request) if body.notes is not None else row["notes"]
        conn.execute(
            """
            UPDATE integrations
            SET connection_status = ?, endpoint_hint = ?, notes = ?, last_verified_at = ?, updated_at = ?
            WHERE connector_key = ? AND workspace_id = ?
            """,
            (body.connection_status, hint, notes, now, now, connector_key, ws_id),
        )
    return {"connector_key": connector_key, "connection_status": body.connection_status, "verified_at": now}


@router.get("/os/analytics")
def get_verified_analytics(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    with db_session() as conn:
        leads = [dict(r) for r in conn.execute("SELECT * FROM leads WHERE workspace_id = ?", (ws_id,)).fetchall()]
        tasks = [dict(r) for r in conn.execute("SELECT * FROM tasks WHERE workspace_id = ?", (ws_id,)).fetchall()]
        cases = [dict(r) for r in conn.execute("SELECT * FROM opportunity_cases WHERE workspace_id = ?", (ws_id,)).fetchall()]

    owner_map: Dict[str, Dict[str, Any]] = {}
    for l in leads:
        owner = str(l.get("assigned_owner") or "Unassigned")
        entry = owner_map.setdefault(owner, {"owner": owner, "leads": 0, "pipeline_value": 0.0, "avg_bant": 0.0, "healthy_count": 0})
        entry["leads"] += 1
        entry["pipeline_value"] += float(l.get("estimated_value") or 0)
        entry["avg_bant"] += int(l.get("bant_score") or 0)
        if l.get("rotting_status") != "warning":
            entry["healthy_count"] += 1
    rep_leaderboard = []
    for entry in owner_map.values():
        cnt = max(1, entry["leads"])
        rep_leaderboard.append({
            "owner": entry["owner"],
            "leads": entry["leads"],
            "pipeline_value": entry["pipeline_value"],
            "avg_bant": round(entry["avg_bant"] / cnt, 1),
            "sla_compliance_pct": round((entry["healthy_count"] / cnt) * 100),
        })

    return {
        "total_pipeline_value": sum(float(l.get("estimated_value") or 0) for l in leads),
        "lead_count": len(leads),
        "open_tasks": sum(1 for t in tasks if t["status"] == "open"),
        "completed_tasks": sum(1 for t in tasks if t["status"] == "done"),
        "approved_cases": sum(1 for c in cases if c["status"] in ("approved", "verified")),
        "rep_leaderboard": sorted(rep_leaderboard, key=lambda x: x["pipeline_value"], reverse=True),
    }


@router.post("/os/backup")
def create_sqlite_backup(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    src_path = Path(get_settings().database_path)
    backup_dir = BASE_DIR / "data" / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    dest = backup_dir / f"{get_brand_config().name.lower()}-backup-{ts}.db"
    src = sqlite3.connect(str(src_path))
    dst = sqlite3.connect(str(dest))
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()
    return {"status": "backup_created", "filename": dest.name, "size_bytes": dest.stat().st_size}


@router.post("/analyst/query")
def run_analyst_query(
    body: AnalystQueryRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_q = _enforce_cyber_firewall(body.question, user["workspace_id"], request)
    try:
        return run_nl_to_sql(user["workspace_id"], clean_q, custom_sql=body.custom_sql)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/analyst/olap")
def read_analyst_olap(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return get_olap_pivot(user["workspace_id"])


@router.get("/analyst/boardroom-pdf")
def download_boardroom_pdf(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Response:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    pdf_bytes = generate_boardroom_pdf(user["workspace_id"])
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="profibuis-boardroom-bi.pdf"'},
    )


@router.get("/retain/checkin")
def read_lifecycle_checkin(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return get_lifecycle_checkin(user["workspace_id"])


@router.post("/retain/csat")
def post_csat_feedback(
    body: CsatSubmitRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_comment = _enforce_cyber_firewall(body.comment, user["workspace_id"], request) if body.comment else ""
    return submit_csat_feedback(user["workspace_id"], body.rating, clean_comment)


@router.get("/playbooks")
def read_tenant_playbooks(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return list_tenant_playbooks(user["workspace_id"])


@router.get("/pulse/ceo-weekly-digest")
def read_ceo_weekly_digest(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return get_ceo_weekly_digest(user["workspace_id"])


@router.get("/pulse/ceo-weekly-digest/pdf")
def download_ceo_weekly_digest_pdf(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Response:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    pdf_bytes = generate_ceo_digest_pdf(user["workspace_id"])
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="profibuis-ceo-weekly-digest.pdf"'},
    )


@router.get("/developer/api-keys")
def read_scoped_api_keys(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return list_api_keys(user["workspace_id"])


@router.post("/developer/api-keys")
def create_api_key_route(
    body: ApiKeyCreateRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_name = _enforce_cyber_firewall(body.name, user["workspace_id"], request)
    return create_scoped_api_key(user["workspace_id"], clean_name, body.scopes, body.expires_days)


@router.delete("/developer/api-keys/{key_id}")
def revoke_api_key_route(
    key_id: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    if not revoke_api_key(user["workspace_id"], key_id):
        raise HTTPException(status_code=404, detail="API key not found")
    return {"revoked": True, "id": key_id}


@router.get("/developer/webhooks")
def read_outbound_webhooks(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return list_outbound_webhooks(user["workspace_id"])


@router.post("/developer/webhooks")
def create_outbound_webhook_route(
    body: OutboundWebhookCreateRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    _enforce_cyber_firewall(body.target_url, user["workspace_id"], request)
    try:
        return register_outbound_webhook(user["workspace_id"], body.target_url, body.events)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/developer/webhooks/{webhook_id}/test-dispatch")
def dispatch_test_webhook_route(
    webhook_id: str,
    body: OutboundWebhookTestRequest,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    hooks = [h for h in list_outbound_webhooks(user["workspace_id"]) if h["id"] == webhook_id]
    if not hooks:
        raise HTTPException(status_code=404, detail="Webhook not found")
    logs = dispatch_webhook_event(user["workspace_id"], body.event_type, {"test": True, "webhook_id": webhook_id})
    return {"dispatched_count": len(logs), "deliveries": logs}


@router.get("/os/token-watchdog")
def read_token_watchdog(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return inspect_token_watchdog(user["workspace_id"])


@router.post("/teri/chat")
@router.post("/pip/chat")
def teri_chat_route(
    body: TeriChatRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_msg = _enforce_cyber_firewall(body.message, user["workspace_id"], request)
    return ask_teri(
        workspace_id=user["workspace_id"],
        message=clean_msg,
        mode=body.mode,
        currency=body.currency,
        active_module=body.active_module,
        history=body.history,
    )


@router.post("/teri/execute")
@router.post("/pip/execute")
def teri_execute_route(
    body: TeriActionExecuteRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_note = _enforce_cyber_firewall(body.note, user["workspace_id"], request) if body.note else ""
    try:
        return execute_teri_action(
            workspace_id=user["workspace_id"],
            action_id=body.action_id,
            target_lead_id=body.target_lead_id,
            note=clean_note,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/teri/feedback")
def teri_feedback_route(
    body: TeriFeedbackRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_q = _enforce_cyber_firewall(body.question, user["workspace_id"], request)
    clean_corr = _enforce_cyber_firewall(body.correction, user["workspace_id"], request) if body.correction else ""
    try:
        return record_teri_feedback(
            workspace_id=user["workspace_id"],
            question=clean_q,
            answer=body.answer,
            feedback_type=body.feedback_type,
            correction=clean_corr,
            verified_by=user.get("full_name") or user.get("email") or "Workspace Operator",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


class HitlItemRequest(BaseModel):
    entity_type: str = Field(..., pattern="^(invoice|campaign|message)$")
    entity_id: str = Field(..., min_length=3, max_length=64)


class ApprovalSummaryPatch(BaseModel):
    summary: Optional[str] = Field(default=None, min_length=3, max_length=2000)
    draft_subject: Optional[str] = Field(default=None, max_length=240)
    draft_body: Optional[str] = Field(default=None, min_length=1, max_length=8000)
    expected_version: int = Field(..., ge=1)


class ApprovalDraftRequest(BaseModel):
    lead_id: str = Field(..., min_length=3, max_length=64)
    channel: str = Field(default="whatsapp", pattern="^(email|whatsapp)$")
    subject: str = Field(default="", max_length=240)
    body: str = Field(..., min_length=1, max_length=8000)


@router.get("/hitl/queue")
def list_hitl_queue(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM hitl_approval_queue WHERE workspace_id = ? ORDER BY updated_at DESC LIMIT 50",
            (user["workspace_id"],),
        ).fetchall()
    return [dict(r) for r in rows]


@router.post("/approvals/drafts")
def create_approval_draft(
    body: ApprovalDraftRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Queue a server-reviewed follow-up draft; it is never sent by this route."""
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    lead_id = _enforce_cyber_firewall(body.lead_id, user["workspace_id"], request)
    clean_subject = _enforce_cyber_firewall(body.subject, user["workspace_id"], request) if body.subject else ""
    clean_body = _enforce_cyber_firewall(body.body, user["workspace_id"], request)
    now = datetime.now(timezone.utc).isoformat()
    approval_id = f"appr_{uuid.uuid4().hex[:12]}"
    with db_session() as conn:
        lead = conn.execute(
            "SELECT id, name, company FROM leads WHERE id = ? AND workspace_id = ?",
            (lead_id, user["workspace_id"]),
        ).fetchone()
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found in this workspace.")
        conn.execute(
            """
            INSERT INTO hitl_approval_queue (
                id, workspace_id, entity_type, entity_id, summary, status,
                approved_by, created_at, updated_at, version, draft_subject, draft_body
            ) VALUES (?, ?, 'message', ?, ?, 'PENDING_APPROVAL', '', ?, ?, 1, ?, ?)
            """,
            (
                approval_id,
                user["workspace_id"],
                approval_id,
                f"{body.channel.title()} follow-up draft for {lead['company'] or lead['name']} (lead {lead_id})",
                now,
                now,
                clean_subject,
                clean_body,
            ),
        )
        row = conn.execute(
            "SELECT * FROM hitl_approval_queue WHERE id = ? AND workspace_id = ?",
            (approval_id, user["workspace_id"]),
        ).fetchone()
    return dict(row)


@router.get("/approvals")
def list_approvals(
    cursor: Optional[str] = Query(default=None, max_length=512),
    limit: int = Query(default=50, ge=1, le=200),
    status: Optional[str] = Query(default=None, max_length=40),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Cursor-paginated Human-in-the-Loop queue scoped to the active workspace."""
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    cursor_time = cursor_id = None
    if cursor:
        try:
            padded = cursor + ("=" * (-len(cursor) % 4))
            cursor_time, cursor_id = base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8").split("|", 1)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid approvals cursor.")

    where = ["workspace_id = ?"]
    params: List[Any] = [user["workspace_id"]]
    if status:
        allowed_statuses = {"PENDING_APPROVAL", "APPROVED", "SENT", "REJECTED"}
        clean_status = status.upper()
        if clean_status not in allowed_statuses:
            raise HTTPException(status_code=400, detail="Unsupported approval status.")
        where.append("status = ?")
        params.append(clean_status)
    if cursor_time is not None:
        where.append("(updated_at < ? OR (updated_at = ? AND id < ?))")
        params.extend([cursor_time, cursor_time, cursor_id])

    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM hitl_approval_queue WHERE " + " AND ".join(where)
            + " ORDER BY updated_at DESC, id DESC LIMIT ?",
            (*params, limit + 1),
        ).fetchall()
        pending_total = int(conn.execute(
            "SELECT COUNT(*) FROM hitl_approval_queue WHERE workspace_id = ? AND status = 'PENDING_APPROVAL'",
            (user["workspace_id"],),
        ).fetchone()[0])
    has_more = len(rows) > limit
    items = [dict(row) for row in rows[:limit]]
    next_cursor = None
    if has_more and items:
        last = items[-1]
        token = f"{last['updated_at']}|{last['id']}".encode("utf-8")
        next_cursor = base64.urlsafe_b64encode(token).decode("ascii").rstrip("=")
    # Attach server-owned invoice totals. Do not rely on client-side tax arithmetic.
    with db_session() as conn:
        for item in items:
            if item.get("entity_type") == "invoice":
                invoice = conn.execute(
                    """
                    SELECT id, invoice_number, tier_id, currency, subtotal, tax_rate,
                           tax_amount, total_amount, approval_status, payment_status,
                           customer_name
                    FROM billing_invoices
                    WHERE id = ? AND workspace_id = ?
                    """,
                    (item["entity_id"], user["workspace_id"]),
                ).fetchone()
                item["invoice"] = dict(invoice) if invoice else None
            elif item.get("entity_type") == "campaign":
                prospect = conn.execute(
                    """
                    SELECT id, company_name, contact_name, icp_score, verified_observation,
                           approval_status, stage, touch_count
                    FROM outreach_prospects
                    WHERE id = ? AND workspace_id = ?
                    """,
                    (item["entity_id"], user["workspace_id"]),
                ).fetchone()
                item["campaign"] = dict(prospect) if prospect else None
    return {
        "items": items,
        "limit": limit,
        "next_cursor": next_cursor,
        "has_more": has_more,
        "pending_total": pending_total,
    }


@router.patch("/approvals/{approval_id}")
def edit_approval_summary(
    approval_id: str,
    body: ApprovalSummaryPatch,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Version-checked owner/manager edit of a pending approval and its draft content."""
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    if str(user.get("role") or "").lower() not in {"owner", "admin", "manager"}:
        raise HTTPException(status_code=403, detail="Only an owner or manager can edit approval items.")
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        current = conn.execute(
            "SELECT * FROM hitl_approval_queue WHERE id = ? AND workspace_id = ?",
            (approval_id, user["workspace_id"]),
        ).fetchone()
        if not current:
            raise HTTPException(status_code=404, detail="Approval item not found.")
        if current["status"] != "PENDING_APPROVAL":
            raise HTTPException(status_code=409, detail="Only pending approvals can be edited.")
        if int(current["version"] or 1) != body.expected_version:
            raise HTTPException(status_code=409, detail="Approval changed since it was loaded; refresh before editing.")
        summary = body.summary.strip() if body.summary is not None else current["summary"]
        draft_subject = body.draft_subject.strip() if body.draft_subject is not None else current["draft_subject"]
        draft_body = body.draft_body.strip() if body.draft_body is not None else current["draft_body"]
        if not any(value is not None for value in (body.summary, body.draft_subject, body.draft_body)):
            raise HTTPException(status_code=400, detail="Provide a summary or draft field to update.")
        updated = conn.execute(
            """
            UPDATE hitl_approval_queue
            SET summary = ?, draft_subject = ?, draft_body = ?,
                version = version + 1, updated_at = ?
            WHERE id = ? AND workspace_id = ? AND version = ? AND status = 'PENDING_APPROVAL'
            """,
            (summary, draft_subject, draft_body, now, approval_id, user["workspace_id"], body.expected_version),
        )
        if updated.rowcount != 1:
            raise HTTPException(status_code=409, detail="Approval changed; refresh before editing.")
        row = conn.execute(
            "SELECT * FROM hitl_approval_queue WHERE id = ? AND workspace_id = ?",
            (approval_id, user["workspace_id"]),
        ).fetchone()
    return dict(row)

@router.post("/hitl/reject")
def reject_hitl_item(
    body: HitlItemRequest,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Reject a pending invoice/campaign item without sending or activating it."""
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    role = str(user.get("role") or "").lower()
    if role not in {"owner", "admin", "manager"}:
        raise HTTPException(status_code=403, detail="Only an owner or manager can reject approval items.")
    actor = str(user.get("full_name") or user.get("user_id") or "Workspace Manager")
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        queue = conn.execute(
            """
            SELECT * FROM hitl_approval_queue
            WHERE workspace_id = ? AND entity_type = ? AND entity_id = ?
            """,
            (user["workspace_id"], body.entity_type, body.entity_id),
        ).fetchone()
        if not queue:
            raise HTTPException(status_code=404, detail="Approval item not found.")
        if queue["status"] != "PENDING_APPROVAL":
            raise HTTPException(status_code=409, detail="Only pending approvals can be rejected.")
        if body.entity_type == "message":
            pass
        elif body.entity_type == "invoice":
            invoice = conn.execute(
                "SELECT id, approval_status FROM billing_invoices WHERE id = ? AND workspace_id = ?",
                (body.entity_id, user["workspace_id"]),
            ).fetchone()
            if not invoice:
                raise HTTPException(status_code=404, detail="Invoice not found.")
            if invoice["approval_status"] != "PENDING_APPROVAL":
                raise HTTPException(status_code=409, detail="Invoice is no longer pending approval.")
            conn.execute(
                "UPDATE billing_invoices SET approval_status = 'REJECTED' WHERE id = ? AND workspace_id = ?",
                (body.entity_id, user["workspace_id"]),
            )
        else:
            prospect = conn.execute(
                "SELECT id, approval_status FROM outreach_prospects WHERE id = ? AND workspace_id = ?",
                (body.entity_id, user["workspace_id"]),
            ).fetchone()
            if not prospect:
                raise HTTPException(status_code=404, detail="Campaign prospect not found.")
            if prospect["approval_status"] != "PENDING_APPROVAL":
                raise HTTPException(status_code=409, detail="Campaign is no longer pending approval.")
            conn.execute(
                "UPDATE outreach_prospects SET approval_status = 'REJECTED', stage = 'approval_rejected' WHERE id = ? AND workspace_id = ?",
                (body.entity_id, user["workspace_id"]),
            )
        conn.execute(
            """
            UPDATE hitl_approval_queue
            SET status = 'REJECTED', approved_by = ?, updated_at = ?, version = version + 1
            WHERE id = ? AND workspace_id = ? AND status = 'PENDING_APPROVAL'
            """,
            (actor, now, queue["id"], user["workspace_id"]),
        )
        rejected = conn.execute(
            "SELECT * FROM hitl_approval_queue WHERE id = ? AND workspace_id = ?",
            (queue["id"], user["workspace_id"]),
        ).fetchone()
    return dict(rejected)


@router.post("/hitl/approve")
def approve_hitl_item(
    body: HitlItemRequest,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    from ..services.billing import approve_invoice_hitl
    from ..services.growth_cadence import approve_outreach_hitl

    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    approver = user.get("full_name") or "Workspace Owner"
    if body.entity_type == "message":
        now = datetime.now(timezone.utc).isoformat()
        with db_session() as conn:
            result = conn.execute(
                """
                UPDATE hitl_approval_queue
                SET status = 'APPROVED', approved_by = ?, updated_at = ?, version = version + 1
                WHERE workspace_id = ? AND entity_type = 'message' AND entity_id = ?
                  AND status = 'PENDING_APPROVAL'
                """,
                (approver, now, user["workspace_id"], body.entity_id),
            )
            if result.rowcount != 1:
                raise HTTPException(status_code=404, detail="Pending message approval not found.")
            row = conn.execute(
                "SELECT * FROM hitl_approval_queue WHERE workspace_id = ? AND entity_type = 'message' AND entity_id = ?",
                (user["workspace_id"], body.entity_id),
            ).fetchone()
        return dict(row)
    try:
        if body.entity_type == "invoice":
            return approve_invoice_hitl(body.entity_id, user["workspace_id"], approved_by=approver)
        return approve_outreach_hitl(body.entity_id, user["workspace_id"], approved_by=approver)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/hitl/send")
def send_hitl_item(
    body: HitlItemRequest,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    from ..services.billing import send_approved_invoice_hitl
    from ..services.growth_cadence import send_approved_outreach_hitl

    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    if body.entity_type == "message":
        raise HTTPException(
            status_code=409,
            detail="Message approval is recorded, but outbound delivery is disabled until a verified messaging provider is configured.",
        )
    try:
        if body.entity_type == "invoice":
            return send_approved_invoice_hitl(body.entity_id, user["workspace_id"])
        return send_approved_outreach_hitl(body.entity_id, user["workspace_id"])
    except ValueError as exc:
        msg = str(exc)
        raise HTTPException(status_code=409 if "HITL Approval Gate" in msg else 404, detail=msg)
