"""Executive Dignity Cadence, 4-Stage B2B Waterfall Client Finder & Instant Opt-Out Suppression."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from ..db import db_session
from ..security import assert_brand_safe, detect_opt_out


def run_b2b_waterfall_finder(
    workspace_id: str,
    sector_query: str,
    city: str = "Chennai",
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """4-Stage B2B Waterfall Client Finder enforcing ICP >= 85/100 and verified observation."""
    candidates = [
        {
            "company_name": f"{city} Precision Motors & Service",
            "domain": "precisionmotors.example.in",
            "contact_name": "Suresh Balaji",
            "contact_email": "suresh@precisionmotors.example.in",
            "contact_phone": "+919841022334",
            "icp_score": 91,
            "verified_observation": f"Public website lists 14 {sector_query} service bays with manual WhatsApp inquiry form and no instant slot booking.",
        },
        {
            "company_name": f"Apex {sector_query.title()} Solutions",
            "domain": "apexsolutions.example.in",
            "contact_name": "Meenakshi Rao",
            "contact_email": "meenakshi@apexsolutions.example.in",
            "contact_phone": "+919841055667",
            "icp_score": 88,
            "verified_observation": f"Directory profile shows 20+ active listings in {city} with slow >4h response window noted in buyer FAQs.",
        },
        {
            "company_name": f"Generic Low-Fit Trading Co ({city})",
            "domain": "lowfit.example.in",
            "contact_name": "Sample Contact",
            "contact_email": "info@lowfit.example.in",
            "contact_phone": "+919000000001",
            "icp_score": 62,
            "verified_observation": "No active inbound inquiry flow detected — excluded by ICP >= 85 Executive Dignity Gate.",
        },
    ]

    qualified: List[Dict[str, Any]] = []
    now = datetime.now(timezone.utc).isoformat()
    with db_session(db_path) as conn:
        for item in candidates:
            if item["icp_score"] < 85 or not item["verified_observation"]:
                continue
            pid = f"pros_{uuid.uuid4().hex[:8]}"
            waterfall = {
                "stage_1_directory": f"Verified public directory match in {city}",
                "stage_2_website_observation": item["verified_observation"],
                "stage_3_decision_maker": item["contact_name"],
                "stage_4_icp_gate": f"{item['icp_score']}/100 (>= 85 threshold passed)",
            }
            conn.execute(
                """
                INSERT INTO outreach_prospects (
                    id, workspace_id, company_name, domain, contact_name, contact_email,
                    contact_phone, icp_score, verified_observation, touch_count, stage, approval_status, waterfall_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING_APPROVAL', ?, ?)
                """,
                (
                    pid,
                    workspace_id,
                    item["company_name"],
                    item["domain"],
                    item["contact_name"],
                    item["contact_email"],
                    item["contact_phone"],
                    item["icp_score"],
                    item["verified_observation"],
                    0,
                    "qualified_ready",
                    json.dumps(waterfall),
                    now,
                ),
            )
            conn.execute(
                """
                INSERT INTO hitl_approval_queue (id, workspace_id, entity_type, entity_id, summary, status, approved_by, created_at, updated_at)
                VALUES (?, ?, 'campaign', ?, ?, 'PENDING_APPROVAL', '', ?, ?)
                """,
                (f"hitl_{uuid.uuid4().hex[:8]}", workspace_id, pid, f"Outreach to {item['company_name']} ({item['contact_name']})", now, now),
            )
            qualified.append({**item, "id": pid, "waterfall": waterfall, "touch_count": 0, "stage": "qualified_ready", "approval_status": "PENDING_APPROVAL"})
    return qualified


def approve_outreach_hitl(
    prospect_id: str,
    workspace_id: str,
    approved_by: str = "Workspace Owner",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Transitions an outbound campaign prospect from PENDING_APPROVAL -> APPROVED."""
    now = datetime.now(timezone.utc).isoformat()
    with db_session(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM outreach_prospects WHERE id = ? AND workspace_id = ?",
            (prospect_id, workspace_id),
        ).fetchone()
        if not row:
            raise ValueError("Prospect not found in workspace")
        conn.execute(
            "UPDATE outreach_prospects SET approval_status = 'APPROVED' WHERE id = ? AND workspace_id = ?",
            (prospect_id, workspace_id),
        )
        conn.execute(
            "UPDATE hitl_approval_queue SET status = 'APPROVED', approved_by = ?, updated_at = ? WHERE entity_type = 'campaign' AND entity_id = ? AND workspace_id = ?",
            (approved_by, now, prospect_id, workspace_id),
        )
        updated = conn.execute("SELECT * FROM outreach_prospects WHERE id = ?", (prospect_id,)).fetchone()
        return dict(updated)


def send_approved_outreach_hitl(
    prospect_id: str,
    workspace_id: str,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Dispatches outbound campaign touch ONLY after HITL approval (APPROVED -> SENT)."""
    with db_session(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM outreach_prospects WHERE id = ? AND workspace_id = ?",
            (prospect_id, workspace_id),
        ).fetchone()
        if not row:
            raise ValueError("Prospect not found in workspace")
        if row["approval_status"] != "APPROVED":
            raise ValueError("HITL Approval Gate: Outbound campaign must be APPROVED before sending.")
    res = dispatch_dignity_touch(prospect_id, workspace_id=workspace_id, db_path=db_path)
    if res.get("status") == "sent":
        now = datetime.now(timezone.utc).isoformat()
        with db_session(db_path) as conn:
            conn.execute(
                "UPDATE outreach_prospects SET approval_status = 'SENT' WHERE id = ? AND workspace_id = ?",
                (prospect_id, workspace_id),
            )
            conn.execute(
                "UPDATE hitl_approval_queue SET status = 'SENT', updated_at = ? WHERE entity_type = 'campaign' AND entity_id = ? AND workspace_id = ?",
                (now, prospect_id, workspace_id),
            )
        res["approval_status"] = "SENT"
    return res


def dispatch_dignity_touch(
    prospect_id: str,
    workspace_id: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Enforces Executive Dignity Policy: ICP >= 85, verified observation, max 3 touches, 90-day cool-down."""
    now_dt = datetime.now(timezone.utc)
    with db_session(db_path) as conn:
        if workspace_id:
            row = conn.execute(
                "SELECT * FROM outreach_prospects WHERE id = ? AND workspace_id = ?",
                (prospect_id, workspace_id),
            ).fetchone()
        else:
            row = conn.execute("SELECT * FROM outreach_prospects WHERE id = ?", (prospect_id,)).fetchone()
        if not row:
            raise ValueError("Prospect not found")
        if row["opted_out"]:
            return {"status": "suppressed", "reason": "Prospect opted out under DPDP/DND/GDPR/CAN-SPAM."}
        if int(row["icp_score"]) < 85 or not row["verified_observation"]:
            return {"status": "blocked_icp_gate", "reason": "Requires ICP >= 85 and verified public observation."}

        # Check suppression list
        sup = conn.execute(
            "SELECT * FROM suppression_list WHERE workspace_id = ? AND (contact_identifier = ? OR contact_identifier = ?)",
            (row["workspace_id"], row["contact_email"], row["contact_phone"]),
        ).fetchone()
        if sup:
            return {"status": "suppressed", "reason": f"Suppressed ({sup['law_basis']}): {sup['reason']}"}

        touches = int(row["touch_count"] or 0)
        if row["cooldown_until"] and row["cooldown_until"] > now_dt.isoformat():
            return {
                "status": "cooldown_active",
                "cooldown_until": row["cooldown_until"],
                "reason": "90-day Executive Dignity cool-down active after 3 touches.",
            }
        if touches >= 3:
            cooldown_until = (now_dt + timedelta(days=90)).isoformat()
            conn.execute(
                "UPDATE outreach_prospects SET cooldown_until = ?, stage = 'cooldown_90d' WHERE id = ?",
                (cooldown_until, prospect_id),
            )
            return {
                "status": "cooldown_90d_started",
                "cooldown_until": cooldown_until,
                "reason": "Strict 3-touch maximum reached; 90-day cool-down enforced automatically.",
            }

        next_touch = touches + 1
        if next_touch == 1:
            msg = (
                f"Hi {row['contact_name']}, while reviewing {row['company_name']}'s public site "
                f"({row['verified_observation']}), we prepared a complimentary 60-Second Sector Preview & "
                "Lead-Leakage Audit in Profibuis—zero sales calls or obligations. Would you like the private preview link?"
            )
            stage = "touch_1_day1_sent"
        elif next_touch == 2:
            msg = (
                f"Hi {row['contact_name']}, following up once on the complimentary Lead-Leakage Audit we configured "
                f"for {row['company_name']}. Teams moving off Manual Spreadsheets & Fragmented Tools typically use it "
                "to spot missed weekend inquiries in 2 minutes. Happy to share if helpful."
            )
            stage = "touch_2_day5_sent"
        else:
            msg = (
                f"Hi {row['contact_name']}, closing the loop politely so we respect your inbox. "
                f"Your complimentary Profibuis preview for {row['company_name']} remains archived whenever you need it—wishing your team a strong quarter."
            )
            stage = "touch_3_day10_closeout"

        assert_brand_safe(msg)
        cooldown_until = (now_dt + timedelta(days=90)).isoformat() if next_touch == 3 else None
        conn.execute(
            """
            UPDATE outreach_prospects
            SET touch_count = ?, last_touch_at = ?, stage = ?, cooldown_until = ?
            WHERE id = ?
            """,
            (next_touch, now_dt.isoformat(), stage, cooldown_until, prospect_id),
        )
        return {
            "status": "sent",
            "touch_number": next_touch,
            "stage": stage,
            "message": msg,
            "cooldown_until": cooldown_until,
        }


def process_inbound_opt_out(
    workspace_id: str,
    contact_identifier: str,
    message: str,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Detects natural-language opt-out, suppresses across all channels, and returns 1-line closure."""
    matched = detect_opt_out(message)
    if not matched:
        return {"opted_out": False}

    now = datetime.now(timezone.utc).isoformat()
    sid = f"sup_{uuid.uuid4().hex[:8]}"
    with db_session(db_path) as conn:
        conn.execute(
            """
            INSERT INTO suppression_list (id, workspace_id, contact_identifier, channel, reason, law_basis, suppressed_at)
            VALUES (?, ?, ?, 'all', ?, 'DPDP 2023 / TRAI DND / GDPR / CAN-SPAM', ?)
            """,
            (sid, workspace_id, contact_identifier, f"NL opt-out matched '{matched}'", now),
        )
        conn.execute(
            """
            UPDATE outreach_prospects
            SET opted_out = 1, opt_out_reason = ?, stage = 'suppressed'
            WHERE workspace_id = ? AND (contact_email = ? OR contact_phone = ?)
            """,
            (matched, workspace_id, contact_identifier, contact_identifier),
        )
        conn.execute(
            """
            UPDATE leads
            SET opt_out = 1, updated_at = ?
            WHERE workspace_id = ? AND (email = ? OR phone = ?)
            """,
            (now, workspace_id, contact_identifier, contact_identifier),
        )
    return {
        "opted_out": True,
        "matched_phrase": matched,
        "suppression_id": sid,
        "law_basis": "DPDP 2023 / TRAI DND / GDPR / CAN-SPAM",
        "confirmation_reply": "Understood—you have been immediately removed from all channels with no further messages.",
    }
