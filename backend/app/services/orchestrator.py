"""Governed AI Orchestration Engine, Tiered Model Routing & 300s Semantic/Hash Cache."""

from __future__ import annotations

import hashlib
import json
import re
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class SemanticCache:
    """Thread-safe in-memory 300s TTL cache for normalized catalog FAQs, NL-to-SQL plans & prompts."""

    def __init__(self, ttl_seconds: int = 300) -> None:
        self.ttl_seconds = ttl_seconds
        self._store: Dict[str, tuple[float, Any]] = {}
        self._lock = threading.Lock()
        self.hits = 0
        self.misses = 0

    @staticmethod
    def _normalize_key(namespace: str, workspace_id: str, text: str) -> str:
        norm = re.sub(r"\s+", " ", (text or "").strip().lower())
        digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()[:24]
        return f"{namespace}:{workspace_id}:{digest}"

    def get(self, namespace: str, workspace_id: str, text: str) -> Optional[Any]:
        key = self._normalize_key(namespace, workspace_id, text)
        now = time.time()
        with self._lock:
            item = self._store.get(key)
            if not item:
                self.misses += 1
                return None
            expires_at, val = item
            if now > expires_at:
                del self._store[key]
                self.misses += 1
                return None
            self.hits += 1
            return val

    def set(self, namespace: str, workspace_id: str, text: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        key = self._normalize_key(namespace, workspace_id, text)
        ttl = self.ttl_seconds if ttl_seconds is None else ttl_seconds
        expires_at = time.time() + max(1, ttl)
        with self._lock:
            self._store[key] = (expires_at, value)

    def prune_expired(self) -> int:
        now = time.time()
        removed = 0
        with self._lock:
            expired = [k for k, (exp, _) in self._store.items() if now > exp]
            for k in expired:
                del self._store[k]
                removed += 1
        return removed


semantic_cache = SemanticCache(ttl_seconds=300)

FAST_TIER_MODELS: Dict[str, str] = {
    "Groq": "groq/llama-3.1-8b-instant",
    "Google AI Studio": "gemini/gemini-2.0-flash-lite",
    "Cerebras": "cerebras/llama3.1-8b",
    "Hugging Face": "huggingface/Qwen/Qwen2.5-7B-Instruct",
    "OpenRouter": "openrouter/qwen/qwen-2.5-7b-instruct:free",
}

SQL_CODE_TIER_MODELS: Dict[str, str] = {
    "Groq": "groq/llama-3.3-70b-versatile",
    "Google AI Studio": "gemini/gemini-2.0-flash",
    "Cerebras": "cerebras/llama-3.3-70b",
    "Hugging Face": "huggingface/Qwen/Qwen2.5-Coder-32B-Instruct",
    "OpenRouter": "openrouter/qwen/qwen-2.5-coder-32b-instruct:free",
}

SYNTHESIS_TIER_MODELS: Dict[str, str] = {
    "Groq": "groq/llama-3.3-70b-versatile",
    "Google AI Studio": "gemini/gemini-2.0-flash",
    "Cerebras": "cerebras/llama-3.3-70b",
    "Hugging Face": "huggingface/Qwen/Qwen2.5-72B-Instruct",
    "OpenRouter": "openrouter/meta-llama/llama-3.3-70b-instruct:free",
}


def resolve_tiered_model(provider_name: str, default_model: str, task_tier: str = "fast") -> tuple[str, int]:
    """Routes triage/FAQ -> Qwen-7B/Llama-8B, NL-to-SQL/workflow -> Qwen-Coder-32B, reasoning -> Qwen-72B/Llama-70B."""
    tier = (task_tier or "fast").lower()
    if tier in {"fast", "triage", "classification", "bant", "faq"}:
        return FAST_TIER_MODELS.get(provider_name, default_model), 256
    if tier in {"sql", "code", "workflow", "automation"}:
        return SQL_CODE_TIER_MODELS.get(provider_name, default_model), 640
    return SYNTHESIS_TIER_MODELS.get(provider_name, default_model), 900


def decompose_objective(objective_text: str) -> Dict[str, Any]:
    """Decomposes a natural-language business objective into explicit governed steps with tool permissions."""
    cached = semantic_cache.get("objective_plan", "global", objective_text)
    if cached is not None:
        return {**cached, "execution_id": f"exec_{uuid.uuid4().hex[:10]}", "cached": True}

    lower = (objective_text or "").lower()
    steps: List[Dict[str, Any]] = []
    tools = ["crm.leads.read", "security.suppression.read"]

    if any(k in lower for k in ("rotting", "stalled", "follow", "quote", "recover")):
        steps.append({"step": 1, "title": "Scan Stalled Pipeline Deals", "engine": "Lifecycle Retain", "tool": "crm.leads.query_rotting", "requires_approval": False, "status": "ready"})
        steps.append({"step": 2, "title": "Verify Human Takeover & Opt-Out Shield", "engine": "Aegis Shield", "tool": "security.check_takeover_and_dnd", "requires_approval": False, "status": "ready"})
        steps.append({"step": 3, "title": "Dispatch Approved Follow-Ups", "engine": "Sales Concierge", "tool": "comms.send_approved_drafts", "requires_approval": True, "status": "gated"})
        tools.extend(["crm.leads.query_rotting", "comms.draft_only"])
    elif any(k in lower for k in ("prospect", "discover", "lead", "find", "outreach")):
        steps.append({"step": 1, "title": "Run High-Fit Public Directory Scan", "engine": "Growth Scout", "tool": "scout.waterfall_discover", "requires_approval": False, "status": "ready"})
        steps.append({"step": 2, "title": "Score ICP >= 85 & Suppression Gate", "engine": "Aegis Shield", "tool": "security.brand_and_dnd_audit", "requires_approval": False, "status": "ready"})
        steps.append({"step": 3, "title": "Initiate Touch 1 Consultative Audit", "engine": "Growth Scout", "tool": "outreach.dispatch_touch_1", "requires_approval": True, "status": "gated"})
        tools.extend(["scout.waterfall_discover", "outreach.draft_only"])
    elif any(k in lower for k in ("invoice", "gst", "vat", "tally", "bill", "export")):
        steps.append({"step": 1, "title": "Aggregate Closed & Pilot Invoices", "engine": "Tax & Billing Ledger", "tool": "billing.invoices.read", "requires_approval": False, "status": "ready"})
        steps.append({"step": 2, "title": "Validate Tax Rates & Trial Credits", "engine": "Tax & Billing Ledger", "tool": "billing.verify_gst_vat", "requires_approval": False, "status": "ready"})
        steps.append({"step": 3, "title": "Generate Accounting Ledger Export", "engine": "Data Bridge", "tool": "billing.export_tally_xml", "requires_approval": True, "status": "gated"})
        tools.extend(["billing.invoices.read", "billing.export"])
    else:
        steps.append({"step": 1, "title": "Inspect Relevant Workspace Entities", "engine": "Revenue Command", "tool": "crm.summary.read", "requires_approval": False, "status": "ready"})
        steps.append({"step": 2, "title": "Evaluate Constraints & Privacy Policies", "engine": "Aegis Shield", "tool": "security.policy_check", "requires_approval": False, "status": "ready"})
        steps.append({"step": 3, "title": "Stage Recommended Action for Approval", "engine": "Pulse Dispatcher", "tool": "tasks.create_followup", "requires_approval": True, "status": "gated"})

    result = {
        "execution_id": f"exec_{uuid.uuid4().hex[:10]}",
        "plan": steps,
        "tool_permissions": sorted(set(tools)),
        "memory_scope": "tenant_isolated_workspace",
        "retry_budget": 2,
        "timeout_seconds": 30,
    }
    semantic_cache.set("objective_plan", "global", objective_text, result)
    return result


def generate_visual_workflow(prompt_text: str) -> Dict[str, Any]:
    """Generates an editable visual node graph (Trigger -> Condition -> AI Engine -> Delay/Gate -> Action)."""
    clean = (prompt_text or "Inbound WhatsApp qualification with human approval").strip()
    cached = semantic_cache.get("visual_workflow", "global", clean)
    if cached is not None:
        return {**cached, "cached": True}

    lower = clean.lower()

    trigger_label = "Inbound Inquiry Received"
    trigger_event = "lead.inbound"
    if "rotting" in lower or "stall" in lower or "48" in lower:
        trigger_label = "Deal Inactive 48 Hours"
        trigger_event = "lead.rotting_48h"
    elif "invoice" in lower or "pay" in lower:
        trigger_label = "Checkout Completed"
        trigger_event = "billing.paid"
    elif "webhook" in lower or "indiamart" in lower or "justdial" in lower:
        trigger_label = "Directory Webhook Lead"
        trigger_event = "lead.webhook"

    nodes = [
        {"id": "n1", "type": "trigger", "label": trigger_label, "engine": "Pulse Dispatcher", "config": trigger_event, "x": 40, "y": 90},
        {"id": "n2", "type": "condition", "label": "Check Human Takeover & Opt-Out", "engine": "Aegis Shield", "config": "opt_out == false AND human_takeover == false", "x": 270, "y": 90},
        {"id": "n3", "type": "ai_agent", "label": "Score BANT & Draft Catalog Quote", "engine": "Sales Concierge", "config": "max_latency=2000ms, verify_price=true", "x": 500, "y": 90},
        {"id": "n4", "type": "delay", "label": "Wait / SLA Timer", "engine": "Lifecycle Retain", "config": "delay=24h if unanswered", "x": 730, "y": 40},
        {"id": "n5", "type": "approval_gate", "label": "Owner Approval Gate", "engine": "Revenue Command", "config": "require_human_approval=true", "x": 730, "y": 150},
        {"id": "n6", "type": "webhook", "label": "Sync Ledger & Booking Slot", "engine": "Data Bridge", "config": "notify_booking + export_log", "x": 960, "y": 90},
    ]
    edges = [
        {"from": "n1", "to": "n2"},
        {"from": "n2", "to": "n3"},
        {"from": "n3", "to": "n4"},
        {"from": "n3", "to": "n5"},
        {"from": "n5", "to": "n6"},
    ]
    steps_legacy = [
        {"step": 1, "agent": "Pulse Dispatcher", "action": trigger_label},
        {"step": 2, "agent": "Aegis Shield", "action": "Check Human Takeover & Opt-Out"},
        {"step": 3, "agent": "Sales Concierge", "action": "Score BANT & Draft Catalog Quote"},
        {"step": 4, "agent": "Revenue Command", "action": "Owner Approval Gate"},
    ]
    flow = {
        "name": clean[:64] if len(clean) > 6 else f"Autonomous Flow: {trigger_label}",
        "trigger_event": trigger_event,
        "nodes": nodes,
        "edges": edges,
        "steps": steps_legacy,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    semantic_cache.set("visual_workflow", "global", clean, flow)
    return flow
