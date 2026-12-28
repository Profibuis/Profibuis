"""Base agent infrastructure: X-Ray Replay logging and EvidenceReceipt generation."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from ..db import db_session
from ..llm_router import LiteLLMModel, router_singleton


@dataclass
class AgentMeta:
    name: str
    role: str
    category: str
    description: str
    mcp_capabilities: List[str]
    product_engine: str = "VALUEOS Core™"
    codename: str = "Autonomous Specialist"
    accent_color: str = "#4F46E5"
    superpower: str = "Zero-hallucination execution"
    signature_metric: str = "100% Auditable"


class BaseValueOSAgent:
    meta: AgentMeta

    def __init__(self, llm: Optional[LiteLLMModel] = None) -> None:
        self.llm = llm or router_singleton

    def record_xray(
        self,
        workspace_id: str,
        action_name: str,
        provider_used: str,
        latency_ms: int,
        input_summary: str,
        output_summary: str,
        evidence: Optional[List[Dict[str, Any]]] = None,
        mcp_servers: Optional[List[str]] = None,
        status: str = "success",
        db_path: Optional[str] = None,
    ) -> str:
        log_id = f"xray_{uuid.uuid4().hex[:10]}"
        now = datetime.now(timezone.utc).isoformat()
        with db_session(db_path) as conn:
            conn.execute(
                """
                INSERT INTO agent_xray_logs (
                    id, workspace_id, agent_name, action_name, provider_used,
                    latency_ms, status, input_summary, output_summary,
                    evidence_json, mcp_servers_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    log_id,
                    workspace_id,
                    self.meta.name,
                    action_name,
                    provider_used,
                    latency_ms,
                    status,
                    input_summary[:500],
                    output_summary[:800],
                    json.dumps(evidence or []),
                    json.dumps(mcp_servers or []),
                    now,
                ),
            )
        return log_id
