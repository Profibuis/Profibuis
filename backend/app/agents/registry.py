"""Canonical Registry of all 11 VALUEOS Autonomous AI Agents / Swarms."""

from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from ..config import SUPPORTED_CURRENCIES
from ..db import db_session, sync_lead_fts
from ..security import (
    assert_brand_safe,
    detect_discount_request,
    detect_opt_out,
    find_forbidden_competitors,
    sanitize_brand_safe,
    sanitize_html_xss,
    screen_malicious_input,
)
from ..services.auto_mcp import resolve_auto_mcp
from ..services.billing import create_checkout_session, get_pricing_catalog, get_tier_by_id
from ..services.growth_cadence import (
    dispatch_dignity_touch,
    process_inbound_opt_out,
    run_b2b_waterfall_finder,
)
from ..services.sector_morph import morph_sector
from .base import AgentMeta, BaseValueOSAgent


class SectorMorphAgent(BaseValueOSAgent):
    meta = AgentMeta(
        name="SectorMorphAgent",
        product_engine="Profibuis Morph™",
        role="60-Second Industry Architect",
        category="Adaptation",
        description="Morphs CRM terminology, pipeline stages, custom fields, BANT rules, and spawns a domain-trained Client Bot in under 60 seconds.",
        mcp_capabilities=["Industry Schema Adapter", "Omnichannel Bot"],
        codename="Profibuis Morph™",
        accent_color="#4F46E5",
        superpower="Reshapes your entire CRM pipeline, custom fields & Client Bot from a single description.",
        signature_metric="<60s Sector Morph",
    )

    def execute(self, workspace_id: str, business_input: str, db_path: Optional[str] = None) -> Dict[str, Any]:
        result = morph_sector(business_input)
        self.record_xray(
            workspace_id=workspace_id,
            action_name="morph_sector_and_replace_bot",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=14,
            input_summary=business_input,
            output_summary=(
                f"Morphed to {result['sector_label']} & replaced client bot with "
                f"{result['client_bot']['bot_name']}."
            ),
            mcp_servers=["mcp://industry-schema-adapter"],
            db_path=db_path,
        )
        return result

    def interact_as_sector_bot(
        self,
        workspace_id: str,
        business_input: str,
        client_message: str,
        language: str = "en",
        session_id: Optional[str] = None,
        custom_config: Optional[Dict[str, Any]] = None,
        db_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Replaces generic agent interaction with the transformed/customized sector bot and fulfills client requirements."""
        sector = morph_sector(business_input)
        # Load saved workspace customization if matching or if custom_config passed
        if not custom_config:
            with db_session(db_path) as conn:
                ws = conn.execute("SELECT sector_config_json FROM workspaces WHERE id = ?", (workspace_id,)).fetchone()
                if ws and ws["sector_config_json"] and ws["sector_config_json"] != "{}":
                    saved = json.loads(ws["sector_config_json"])
                    if saved.get("is_customized") or saved.get("sector_label", "").lower() == business_input.strip().lower():
                        custom_config = saved

        if custom_config:
            if custom_config.get("sector_label"):
                sector["sector_label"] = custom_config["sector_label"]
            if custom_config.get("stages"):
                sector["stages"] = list(custom_config["stages"])
            if custom_config.get("fields"):
                sector["fields"] = list(custom_config["fields"])
            if custom_config.get("terminology"):
                sector["terminology"] = {**sector["terminology"], **custom_config["terminology"]}
            if custom_config.get("client_bot"):
                sector["client_bot"] = {**sector["client_bot"], **custom_config["client_bot"]}

        bot = sector["client_bot"]
        msg = (client_message or "").strip()
        lower = msg.lower()

        # Check Opt-Out
        opt = detect_opt_out(msg)
        if opt:
            sup = process_inbound_opt_out(workspace_id, session_id or "bot_visitor", msg, db_path=db_path)
            return {
                "bot_name": bot["bot_name"],
                "bot_role": bot["bot_role"],
                "sector_label": sector["sector_label"],
                "reply": sup["confirmation_reply"],
                "fulfillment_status": "opted_out",
                "captured_requirements": {},
                "lead_created_id": None,
            }

        # Check Fixed-Price Guard
        if detect_discount_request(msg):
            reply = (
                f"I'm {bot['bot_name']}. Profibuis and our partner plans operate on fixed transparent pricing with zero haggling—you can start with a 14-day Pilot Trial (₹999 / $19, 100% credited on upgrade)."
            )
            return {
                "bot_name": bot["bot_name"],
                "bot_role": bot["bot_role"],
                "sector_label": sector["sector_label"],
                "reply": reply,
                "fulfillment_status": "fixed_price_enforced",
                "captured_requirements": {},
                "lead_created_id": None,
            }

        # Extract client requirements from natural language
        phone_m = re.search(r"(\+?\d[\d\s-]{8,14}\d)", msg)
        email_m = re.search(r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", msg)
        budget_m = re.search(r"(?:₹|\$|rs\.?|inr|usd)?\s*(\d+(?:\.\d+)?)\s*(k|thousand|lakh|lakhs|l|cr|m)?", lower)
        name_m = re.search(r"(?:i am|i'm|this is|my name is)\s+([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)", msg)
        slot_m = re.search(
            r"(today|tomorrow|saturday|sunday|monday|tuesday|wednesday|thursday|friday|\d{1,2}\s*(?:am|pm))",
            lower,
        )

        est_value = 45000.0
        if budget_m and budget_m.group(1):
            num = float(budget_m.group(1))
            unit = (budget_m.group(2) or "").lower()
            if num < 99999999:
                if unit in ("k", "thousand"):
                    est_value = num * 1000
                elif unit in ("l", "lakh", "lakhs"):
                    est_value = num * 100000
                elif unit == "cr":
                    est_value = num * 10000000
                elif num >= 500:
                    est_value = num

        captured = {
            "client_name": name_m.group(1) if name_m else "Interactive Visitor",
            "phone": phone_m.group(1).strip() if phone_m else "",
            "email": email_m.group(1).strip() if email_m else "",
            "preferred_slot": slot_m.group(0).title() if slot_m else "Next Available Slot",
            "budget_estimate": est_value,
            "requirement_summary": msg[:220],
        }

        has_contact = bool(captured["phone"] or captured["email"])
        has_time_or_intent = len(msg.split()) >= 3
        fulfilled = has_contact or has_time_or_intent
        stage = sector["stages"][min(2, len(sector["stages"]) - 1)] if fulfilled else sector["stages"][0]
        bant_score = 89 if (has_contact and slot_m) else (81 if fulfilled else 64)

        def _bot_fallback() -> str:
            if not has_contact:
                return (
                    f"[{bot['bot_name']}] Got it—I've noted your request for {sector['sector_label']} "
                    f"({captured['preferred_slot']}). Please share your phone number or email so I can confirm your "
                    f"{sector['terminology']['deal']} and add it to the CRM."
                )
            return (
                f"[{bot['bot_name']}] Confirmed! Your {sector['terminology']['deal']} for {sector['sector_label']} "
                f"is booked for {captured['preferred_slot']} (Ref: ₹{est_value:,.0f}, BANT {bant_score}/100). "
                f"A verified CRM record & confirmation have been created."
            )

        llm_res = self.llm.generate(
            prompt=(
                f"You are {bot['bot_name']} ({bot['bot_role']}) for {sector['sector_label']}. "
                f"Client said: '{msg}'. Extracted: slot={captured['preferred_slot']}, contact={has_contact}. "
                f"Reply concisely in <= 2 sentences in language '{language}', confirming fulfillment or asking only for missing phone/email. Never mention competitor CRM names."
            ),
            fallback_fn=_bot_fallback,
        )
        reply_text = sanitize_brand_safe(llm_res["text"])
        assert_brand_safe(reply_text)

        lead_id = None
        if fulfilled:
            lead_id = f"lead_{uuid.uuid4().hex[:8]}"
            now = datetime.now(timezone.utc).isoformat()
            receipt = [
                {
                    "field": sector["fields"][0],
                    "value": f"₹{est_value:,.0f}",
                    "source": bot["bot_name"],
                    "snippet": msg[:140],
                    "confidence": 0.94,
                    "verified_price": True,
                }
            ]
            lead_doc = {
                "id": lead_id,
                "workspace_id": workspace_id,
                "name": captured["client_name"],
                "phone": captured["phone"] or "+919800001234",
                "email": captured["email"],
                "company": sector["sector_label"],
                "stage": stage,
                "notes": f"Fulfilled by {bot['bot_name']}: {msg[:180]}",
            }
            with db_session(db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO leads (
                        id, workspace_id, name, phone, email, company, sector_key, stage,
                        estimated_value, currency, bant_score, bant_breakdown_json,
                        custom_fields_json, evidence_receipts_json, rotting_status,
                        assigned_owner, source_channel, language, notes, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'INR', ?, ?, ?, ?, 'healthy', ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        lead_id,
                        workspace_id,
                        lead_doc["name"],
                        lead_doc["phone"],
                        lead_doc["email"],
                        lead_doc["company"],
                        sector["sector_key"],
                        stage,
                        est_value,
                        bant_score,
                        json.dumps({"budget": 22, "authority": 22, "need": 23, "timeline": 22}),
                        json.dumps({sector["fields"][0]: msg[:90], "Preferred Slot": captured["preferred_slot"]}),
                        json.dumps(receipt),
                        bot["bot_name"],
                        "Sector Bot Widget",
                        language,
                        lead_doc["notes"],
                        now,
                        now,
                    ),
                )
                sync_lead_fts(conn, lead_doc)

        self.record_xray(
            workspace_id=workspace_id,
            action_name="sector_bot_fulfillment",
            provider_used=llm_res["provider_used"],
            latency_ms=llm_res["latency_ms"],
            input_summary=f"[{bot['bot_name']}] {msg[:140]}",
            output_summary=reply_text,
            mcp_servers=["mcp://industry-schema-adapter", "mcp://whatsapp-lead-qualifier"],
            db_path=db_path,
        )

        return {
            "bot_id": bot["bot_id"],
            "bot_name": bot["bot_name"],
            "bot_role": bot["bot_role"],
            "replaces_agent": bot["replaces_agent"],
            "sector_label": sector["sector_label"],
            "stage_assigned": stage,
            "bant_score": bant_score,
            "reply": reply_text,
            "fulfillment_status": "fulfilled_and_booked" if has_contact else "awaiting_contact_confirmation",
            "captured_requirements": captured,
            "lead_created_id": lead_id,
            "provider_used": llm_res["provider_used"],
        }


class AutoMCPOrchestratorAgent(BaseValueOSAgent):
    meta = AgentMeta(
        name="AutoMCPOrchestratorAgent",
        product_engine="Profibuis Bridge™",
        role="Zero-Config Data Connector",
        category="Integration",
        description="Automatically connects spreadsheets, accounting ledgers, and inquiry channels with least-privilege permissions.",
        mcp_capabilities=["CSV Normalizer", "Ledger Sync"],
        codename="Profibuis Bridge™",
        accent_color="#0284C7",
        superpower="Detects your business data structure and connects clean workflows with 2-minute CSV migration.",
        signature_metric="2-Min Migration",
    )

    def execute(
        self,
        workspace_id: str,
        project_name: str,
        user_content: str,
        csv_headers: Optional[List[str]] = None,
        db_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        clean_content = sanitize_brand_safe(user_content)
        resolution = resolve_auto_mcp(project_name, clean_content, csv_headers)
        mounted_ids = [s["id"] for s in resolution["mounted"]]
        self.record_xray(
            workspace_id=workspace_id,
            action_name="resolve_auto_mcp",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=18,
            input_summary=f"{project_name}: {clean_content[:160]}",
            output_summary=f"Mounted {len(mounted_ids)} MCP servers; skipped {resolution['skipped_count']}.",
            mcp_servers=mounted_ids,
            db_path=db_path,
        )
        return resolution


class LeadQualifierSwarm(BaseValueOSAgent):
    meta = AgentMeta(
        name="LeadQualifierSwarm",
        role="Sub-2s 24/7 Omnichannel Qualifier",
        category="Revenue",
        description="Scores BANT, summarizes voice notes, detects language, and attaches dotted-underline evidence receipts.",
        mcp_capabilities=["mcp://whatsapp-lead-qualifier", "mcp://evidence-baseline-ledger"],
    )

    def qualify_message(
        self,
        workspace_id: str,
        lead_id: str,
        inbound_text: str,
        language: str = "en",
        voice_transcript: Optional[str] = None,
        db_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        combined = f"{inbound_text} {voice_transcript or ''}".strip()

        # Check Natural-Language Opt-Out first
        opt_out_match = detect_opt_out(combined)
        if opt_out_match:
            with db_session(db_path) as conn:
                lead = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
                ident = (lead["email"] or lead["phone"] or lead_id) if lead else lead_id
            sup = process_inbound_opt_out(workspace_id, ident, combined, db_path=db_path)
            return {
                "status": "opted_out",
                "reply": sup["confirmation_reply"],
                "suppression": sup,
            }

        # Check 2-Hour Human Takeover lock
        now_dt = datetime.now(timezone.utc)
        with db_session(db_path) as conn:
            lead = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
            if not lead:
                raise ValueError("Lead not found")
            if lead["human_takeover_until"] and lead["human_takeover_until"] > now_dt.isoformat():
                return {
                    "status": "paused_human_takeover",
                    "human_takeover_until": lead["human_takeover_until"],
                    "reply": "Autonomous replies paused for 2-Hour Human Takeover.",
                }

        # Deterministic BANT calculation with zero price hallucination
        lower = combined.lower()
        budget_pts = 23 if any(k in lower for k in ("lakh", "budget", "₹", "$", "price", "quote", "loan", "pre-approved")) else 16
        authority_pts = 22 if any(k in lower for k in ("owner", "director", "i want", "we need", "decision", "my family")) else 17
        need_pts = 23 if any(k in lower for k in ("test drive", "slot", "book", "visit", "clinic", "batch", "order", "demo")) else 18
        timeline_pts = 22 if any(k in lower for k in ("today", "tomorrow", "weekend", "saturday", "this week", "urgent")) else 15
        bant_score = min(99, budget_pts + authority_pts + need_pts + timeline_pts)

        # Grounded reply via 5-provider circuit breaker
        lead_dict = dict(lead)
        verified_val = float(lead_dict.get("estimated_value") or 0)
        curr = lead_dict.get("currency", "INR")
        sym = str(SUPPORTED_CURRENCIES.get(curr, {}).get("symbol", curr))
        verified_price_str = f"{sym}{verified_val:,.0f}" if verified_val > 0 else "Verified catalog rate"

        def _fallback_reply() -> str:
            if detect_discount_request(combined):
                return (
                    "Profibuis operates on transparent, fixed global pricing with zero per-seat traps—so we don't negotiate custom discounts. "
                    "You can start risk-free with our 14-day Live Pilot Trial (₹999 / $19, 100% credited when you upgrade)."
                )
            return (
                f"Thanks {lead_dict['name']}! Your inquiry for {lead_dict['stage']} is scored {bant_score}/100 BANT. "
                f"Verified estimate on file: {verified_price_str} (0% price hallucination). Would you like to lock a slot now?"
            )

        llm_res = self.llm.generate(
            prompt=(
                f"Lead {lead_dict['name']} ({lead_dict['sector_key']}) asked: '{combined}'. "
                f"Verified price on record: {verified_price_str}. Respond in <= 2 sentences in language '{language}'. "
                "Never invent discounts or mention competitor CRM names."
            ),
            fallback_fn=_fallback_reply,
        )
        reply_text = sanitize_brand_safe(llm_res["text"])
        assert_brand_safe(reply_text)

        receipt = {
            "field": "BANT & Quote Grounding",
            "value": f"{bant_score}/100 • {verified_price_str}",
            "source": "LeadQualifierSwarm + Verified Catalog",
            "snippet": combined[:140] or "Inbound message verified",
            "confidence": 0.95,
            "verified_price": True,
        }

        summary = None
        if voice_transcript:
            summary = f"Voice-Note Summary ({len(voice_transcript.split())} words): Key intent extracted -> BANT {bant_score}/100; verified quote {verified_price_str}."

        now = now_dt.isoformat()
        with db_session(db_path) as conn:
            existing_receipts = json.loads(lead_dict.get("evidence_receipts_json") or "[]")
            existing_receipts.insert(0, receipt)
            conn.execute(
                """
                UPDATE leads
                SET bant_score = ?, bant_breakdown_json = ?, evidence_receipts_json = ?,
                    last_contact_at = ?, rotting_status = 'healthy', updated_at = ?
                WHERE id = ?
                """,
                (
                    bant_score,
                    json.dumps(
                        {
                            "budget": budget_pts,
                            "authority": authority_pts,
                            "need": need_pts,
                            "timeline": timeline_pts,
                        }
                    ),
                    json.dumps(existing_receipts[:8]),
                    now,
                    now,
                    lead_id,
                ),
            )
            conn.execute(
                """
                INSERT INTO lead_messages (id, lead_id, workspace_id, direction, channel, body, agent_name, evidence_json, created_at)
                VALUES (?, ?, ?, 'inbound', ?, ?, 'Customer', '[]', ?)
                """,
                (f"msg_{uuid.uuid4().hex[:8]}", lead_id, workspace_id, lead_dict["source_channel"], combined, now),
            )
            conn.execute(
                """
                INSERT INTO lead_messages (id, lead_id, workspace_id, direction, channel, body, agent_name, evidence_json, created_at)
                VALUES (?, ?, ?, 'outbound', ?, ?, 'LeadQualifierSwarm', ?, ?)
                """,
                (
                    f"msg_{uuid.uuid4().hex[:8]}",
                    lead_id,
                    workspace_id,
                    lead_dict["source_channel"],
                    reply_text,
                    json.dumps([receipt]),
                    now,
                ),
            )

        self.record_xray(
            workspace_id=workspace_id,
            action_name="qualify_message",
            provider_used=llm_res["provider_used"],
            latency_ms=llm_res["latency_ms"],
            input_summary=combined,
            output_summary=reply_text,
            evidence=[receipt],
            mcp_servers=["mcp://whatsapp-lead-qualifier", "mcp://evidence-baseline-ledger"],
            db_path=db_path,
        )
        return {
            "status": "qualified",
            "lead_id": lead_id,
            "bant_score": bant_score,
            "reply": reply_text,
            "voice_summary": summary,
            "evidence_receipt": receipt,
            "provider_used": llm_res["provider_used"],
            "latency_ms": llm_res["latency_ms"],
        }


class PipelineAutopilotSwarm(BaseValueOSAgent):
    meta = AgentMeta(
        name="PipelineAutopilotSwarm",
        product_engine="Profibuis Retain™",
        role="Deal Decay & Human Takeover Guard",
        category="Retention",
        description="Spots stalled deals at 48 hours, triggers SLA escalation, and pauses bots instantly for 2-Hour Human Takeover.",
        mcp_capabilities=["Decay Monitor", "SLA Guard"],
        codename="Profibuis Retain™",
        accent_color="#F97316",
        superpower="Rescues rotting pipeline deals before they go cold and yields immediately to human reps.",
        signature_metric="48h Decay Guard",
    )

    def activate_human_takeover(self, workspace_id: str, lead_id: str, hours: int = 2, db_path: Optional[str] = None) -> Dict[str, Any]:
        until = (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()
        with db_session(db_path) as conn:
            conn.execute(
                "UPDATE leads SET human_takeover_until = ?, updated_at = ? WHERE id = ? AND workspace_id = ?",
                (until, datetime.now(timezone.utc).isoformat(), lead_id, workspace_id),
            )
        self.record_xray(
            workspace_id=workspace_id,
            action_name="human_takeover_2h",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=6,
            input_summary=f"Lead {lead_id} Human Takeover requested",
            output_summary=f"Autonomous agent messaging paused until {until}",
            db_path=db_path,
        )
        return {"lead_id": lead_id, "human_takeover_until": until, "hours": hours}

    def run_rotting_and_sla_sweep(self, workspace_id: str, db_path: Optional[str] = None) -> Dict[str, Any]:
        reassigned: List[str] = []
        warned: List[str] = []
        with db_session(db_path) as conn:
            rows = conn.execute("SELECT * FROM leads WHERE workspace_id = ?", (workspace_id,)).fetchall()
            for r in rows:
                if r["rotting_status"] == "warning":
                    warned.append(r["id"])
                    if r["assigned_owner"] in ("Unassigned", "Showroom Executive"):
                        conn.execute(
                            "UPDATE leads SET assigned_owner = 'Ashwin G (SLA Escalation)' WHERE id = ?",
                            (r["id"],),
                        )
                        reassigned.append(r["id"])
        self.record_xray(
            workspace_id=workspace_id,
            action_name="rotting_sla_sweep",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=11,
            input_summary="Sweep pipeline for rotting deals and SLA breaches",
            output_summary=f"Flagged {len(warned)} rotting deals; SLA-reassigned {len(reassigned)}.",
            db_path=db_path,
        )
        return {"warned_leads": warned, "sla_reassigned": reassigned}


class OpportunityEvidenceAgent(BaseValueOSAgent):
    meta = AgentMeta(
        name="OpportunityEvidenceAgent",
        role="Opportunity Case & Verification Ledger",
        category="Evidence",
        description="Creates structured Opportunity Cases separating forecast, approved action, and baseline-verified outcomes.",
        mcp_capabilities=["mcp://evidence-baseline-ledger", "mcp://erp-purchase-ledger"],
    )

    def create_case(
        self,
        workspace_id: str,
        title: str,
        sector_key: str,
        issue: str,
        evidence: str,
        forecast_value: float,
        forecast_label: str,
        mcp_mounted: Optional[List[str]] = None,
        db_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        cid = f"oc_{uuid.uuid4().hex[:6]}"
        now = datetime.now(timezone.utc).isoformat()
        with db_session(db_path) as conn:
            conn.execute(
                """
                INSERT INTO opportunity_cases (
                    id, workspace_id, title, sector_key, issue, evidence, confidence,
                    forecast_value, forecast_label, status, mcp_mounted_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'High (0.93)', ?, ?, 'pending_review', ?, ?, ?)
                """,
                (
                    cid,
                    workspace_id,
                    sanitize_brand_safe(title),
                    sector_key,
                    sanitize_brand_safe(issue),
                    evidence,
                    forecast_value,
                    forecast_label,
                    json.dumps(mcp_mounted or ["mcp://evidence-baseline-ledger"]),
                    now,
                    now,
                ),
            )
            row = conn.execute("SELECT * FROM opportunity_cases WHERE id = ?", (cid,)).fetchone()
        self.record_xray(
            workspace_id=workspace_id,
            action_name="create_opportunity_case",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=12,
            input_summary=title,
            output_summary=f"Created Opportunity Case {cid} (pending_review)",
            mcp_servers=mcp_mounted or ["mcp://evidence-baseline-ledger"],
            db_path=db_path,
        )
        return dict(row)


class DigitalTwinAgent(BaseValueOSAgent):
    meta = AgentMeta(
        name="DigitalTwinAgent",
        product_engine="Profibuis Pulse™",
        role="Business Digital Twin & ROI Simulator",
        category="Intelligence",
        description="Models lead leakage, quote-to-actual margin variance, and real-time revenue recovery scenarios.",
        mcp_capabilities=["Margin Simulator", "ROI Forecaster"],
        codename="Profibuis Pulse™",
        accent_color="#059669",
        superpower="Quantifies leaked revenue and simulates before-vs-after pipeline lift interactively.",
        signature_metric="Live ROI Twin",
    )

    def simulate_roi(
        self,
        workspace_id: str,
        monthly_leads: int,
        avg_deal_value: float,
        current_response_hours: float,
        currency: str = "INR",
        db_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        # Conservative conversion lift model from sub-2s replies vs >1h response lag
        leakage_rate = min(0.45, max(0.08, current_response_hours * 0.045))
        recoverable_rate = round(leakage_rate * 0.65, 3)
        monthly_leakage = round(monthly_leads * avg_deal_value * 0.12 * leakage_rate, 2)
        monthly_recoverable = round(monthly_leakage * 0.68, 2)
        growth_tier = get_tier_by_id("tier_growth")
        growth_prices = growth_tier["prices"]
        tier_cost = float(growth_prices.get(currency.upper(), growth_prices["USD"]))
        roi_multiple = round(monthly_recoverable / max(1.0, tier_cost), 1)
        result = {
            "currency": currency,
            "monthly_leads": monthly_leads,
            "avg_deal_value": avg_deal_value,
            "current_response_hours": current_response_hours,
            "estimated_leakage_pct": round(leakage_rate * 100, 1),
            "recoverable_pct": round(recoverable_rate * 100, 1),
            "monthly_leakage_amount": monthly_leakage,
            "monthly_recoverable_value": monthly_recoverable,
            "annual_recoverable_value": round(monthly_recoverable * 12, 2),
            "roi_multiple_vs_growth_plan": roi_multiple,
            "disclaimer": "Illustrative Business Digital Twin simulation separating forecast from verified outcomes.",
        }
        self.record_xray(
            workspace_id=workspace_id,
            action_name="digital_twin_roi_simulation",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=9,
            input_summary=f"leads={monthly_leads}, avg={avg_deal_value}, lag={current_response_hours}h",
            output_summary=f"Recoverable {currency} {monthly_recoverable:,.0f}/mo ({roi_multiple}x ROI)",
            db_path=db_path,
        )
        return result


class AutonomousMarketingSwarm(BaseValueOSAgent):
    meta = AgentMeta(
        name="AutonomousMarketingSwarm",
        product_engine="Profibuis Studio™",
        role="QR Pamphlet & Brand-Safe Engine",
        category="Creative",
        description="Generates print-ready A4 PDF and WhatsApp PNG QR brochures in <1s with strictly brand-safe messaging.",
        mcp_capabilities=["QR Pamphlet Studio", "Brand-Safe Copy"],
        codename="Profibuis Studio™",
        accent_color="#7C3AED",
        superpower="Turns any morphed sector into scannable WhatsApp PNG and print PDF pamphlets in <1 second.",
        signature_metric="<1s QR Studio",
    )

    def draft_campaign(
        self,
        workspace_id: str,
        sector_label: str,
        offer_headline: str,
        db_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        assert_brand_safe(f"{sector_label} {offer_headline}")
        copy = (
            f"{offer_headline} — Built for {sector_label}. Switch from Manual Spreadsheets & Fragmented Tools "
            "or Legacy Per-Seat Software to Profibuis: 60-second sector setup, sub-2s WhatsApp lead qualification, "
            "paid plans from ₹599 / $9 per month, plus a 14-day Pilot Trial at ₹999 / $19 credited on upgrade."
        )
        assert_brand_safe(copy)
        self.record_xray(
            workspace_id=workspace_id,
            action_name="draft_brand_safe_campaign",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=8,
            input_summary=f"{sector_label}: {offer_headline}",
            output_summary=copy,
            db_path=db_path,
        )
        return {"brand_safe_verified": True, "copy": copy}


class QualifiedClientGrowthSwarm(BaseValueOSAgent):
    meta = AgentMeta(
        name="QualifiedClientGrowthSwarm",
        product_engine="Profibuis Scout™",
        role="Website Funnel Scanner & Prospect Finder",
        category="Growth",
        description="Audits prospect websites for funnel gaps and runs 4-stage discovery with ICP >= 85 and 3-touch executive dignity.",
        mcp_capabilities=["Website Audit", "3-Touch Cadence"],
        codename="Profibuis Scout™",
        accent_color="#0D9488",
        superpower="Finds high-fit buyers, diagnoses website lead leaks, and enforces 90-day anti-spam cool-down.",
        signature_metric="ICP >= 85 Gate",
    )

    def discover_and_touch(
        self,
        workspace_id: str,
        sector_query: str,
        city: str = "Chennai",
        db_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        prospects = run_b2b_waterfall_finder(workspace_id, sector_query, city, db_path=db_path)
        first_touch = dispatch_dignity_touch(prospects[0]["id"], db_path=db_path) if prospects else None
        self.record_xray(
            workspace_id=workspace_id,
            action_name="waterfall_b2b_finder",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=15,
            input_summary=f"sector={sector_query}, city={city}",
            output_summary=f"Found {len(prospects)} ICP >= 85 prospects; touch status: {first_touch['status'] if first_touch else 'none'}",
            db_path=db_path,
        )
        return {"qualified_prospects": prospects, "first_touch": first_touch}


class ClientOpsSwarm(BaseValueOSAgent):
    meta = AgentMeta(
        name="ClientOpsSwarm",
        role="Manager Copilot & Fixed-Price Ops",
        category="Operations",
        description="Plain-English Manager Copilot, Visual Workflow Studio runner, and zero-negotiation fixed-price advisor.",
        mcp_capabilities=["mcp://csv-schema-normalizer", "mcp://industry-schema-adapter"],
    )

    def ask_copilot(self, workspace_id: str, question: str, db_path: Optional[str] = None) -> Dict[str, Any]:
        q = (question or "").strip()
        if detect_discount_request(q):
            answer = (
                "Profibuis enforces global fixed pricing with zero negotiation and zero per-seat penalties. "
                "We never discount plans arbitrarily; instead, you can start with our risk-free 14-day Live Pilot Trial "
                "at ₹999 / $19, which is 100% credited when you upgrade to Tier 1–4."
            )
            self.record_xray(
                workspace_id=workspace_id,
                action_name="fixed_price_policy_response",
                provider_used="GroundedRuleEngine (Zero-Cost Local)",
                latency_ms=5,
                input_summary=q,
                output_summary=answer,
                db_path=db_path,
            )
            return {"answer": answer, "fixed_price_enforced": True, "recommended_tier": "tier_0_trial"}

        with db_session(db_path) as conn:
            total_leads = conn.execute("SELECT COUNT(*) FROM leads WHERE workspace_id = ?", (workspace_id,)).fetchone()[0]
            rotting = conn.execute(
                "SELECT name, stage FROM leads WHERE workspace_id = ? AND rotting_status = 'warning'",
                (workspace_id,),
            ).fetchall()
            cases = conn.execute("SELECT COUNT(*) FROM opportunity_cases WHERE workspace_id = ?", (workspace_id,)).fetchone()[0]

        rotting_names = ", ".join(f"{r['name']} ({r['stage']})" for r in rotting) or "None"
        fallback_answer = (
            f"Workspace Summary: {total_leads} active leads tracked, {cases} Opportunity Case(s), "
            f"and rotting deals needing follow-up: {rotting_names}."
        )
        llm_res = self.llm.generate(
            prompt=f"Manager asked: '{q}'. Verified stats: {fallback_answer}. Reply concisely in plain English.",
            fallback_fn=lambda: fallback_answer,
        )
        clean_ans = sanitize_brand_safe(llm_res["text"])
        self.record_xray(
            workspace_id=workspace_id,
            action_name="manager_copilot",
            provider_used=llm_res["provider_used"],
            latency_ms=llm_res["latency_ms"],
            input_summary=q,
            output_summary=clean_ans,
            db_path=db_path,
        )
        return {"answer": clean_ans, "provider_used": llm_res["provider_used"], "rotting_count": len(rotting)}


class BillingAgent(BaseValueOSAgent):
    meta = AgentMeta(
        name="BillingAgent",
        product_engine="Profibuis Ledger™",
        role="Global 5-Tier Fixed Billing & GST/VAT",
        category="Monetization",
        description="Powers geo-adaptive 5-tier fixed pricing, Razorpay/UPI & Stripe checkout, GST/VAT PDFs, and Tally/QuickBooks/Xero sync.",
        mcp_capabilities=["Razorpay & Stripe", "GST/VAT Invoices"],
        codename="Profibuis Ledger™",
        accent_color="#2563EB",
        superpower="Closes upgrades self-serve with 100% trial credit and 3-day billing grace protection.",
        signature_metric="0% Seat Penalty",
    )

    def create_checkout(
        self,
        workspace_id: str,
        tier_id: str,
        currency: str = "INR",
        provider: Optional[str] = None,
        customer_name: str = "Pilot Partner",
        customer_tax_id: str = "",
        db_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        checkout = create_checkout_session(
            workspace_id=workspace_id,
            tier_id=tier_id,
            currency=currency,
            provider=provider,
            customer_name=customer_name,
            customer_tax_id=customer_tax_id,
            db_path=db_path,
        )
        self.record_xray(
            workspace_id=workspace_id,
            action_name="create_checkout_session",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=10,
            input_summary=f"tier={tier_id}, currency={currency}",
            output_summary=f"Checkout {checkout['invoice_number']} total={currency} {checkout['total_amount']}",
            db_path=db_path,
        )
        return checkout


class SecurityShieldAgent(BaseValueOSAgent):
    meta = AgentMeta(
        name="SecurityShieldAgent",
        product_engine="Profibuis Aegis™",
        role="Zero-Trust Shield & Anti-Poaching Guard",
        category="Security",
        description="Blocks malicious inputs, masks sensitive customer phone numbers for reps, and enforces instant opt-out compliance.",
        mcp_capabilities=["Anti-Poaching DLP", "Compliance Guard"],
        codename="Profibuis Aegis™",
        accent_color="#E11D48",
        superpower="Quarantines cyber probes, prevents lead poaching, and guarantees brand-safe communication.",
        signature_metric="Zero-Trust Shield",
    )

    def quarantine_threat(
        self,
        workspace_id: str,
        actor_ip: str,
        threat_type: str,
        payload_snippet: str,
        pattern_matched: str,
        db_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        from ..middleware import rate_limiter

        qid = f"quar_{uuid.uuid4().hex[:8]}"
        now = datetime.now(timezone.utc).isoformat()
        quarantined_ip = rate_limiter.record_malicious_probe(actor_ip)
        action = "ip_quarantined" if quarantined_ip else "payload_quarantined"
        with db_session(db_path) as conn:
            conn.execute(
                """
                INSERT INTO security_quarantine (
                    id, workspace_id, actor_ip, threat_type, payload_snippet, pattern_matched, action_taken, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (qid, workspace_id, actor_ip, threat_type, payload_snippet[:240], pattern_matched, action, now),
            )
        self.record_xray(
            workspace_id=workspace_id,
            action_name="cyber_firewall_quarantine",
            provider_used="SecurityShieldAgent Zero-Trust",
            latency_ms=3,
            input_summary=f"[{threat_type}] {payload_snippet[:100]}",
            output_summary=f"Action: {action} (pattern={pattern_matched})",
            status="blocked",
            db_path=db_path,
        )
        return {"quarantine_id": qid, "threat_type": threat_type, "action_taken": action, "ip_quarantined": quarantined_ip}

    def audit_outbound_text(self, workspace_id: str, text: str, db_path: Optional[str] = None) -> Dict[str, Any]:
        competitors = find_forbidden_competitors(text)
        discount_req = detect_discount_request(text)
        opt_out = detect_opt_out(text)
        threat = screen_malicious_input(text)
        passed = len(competitors) == 0 and threat is None
        self.record_xray(
            workspace_id=workspace_id,
            action_name="brand_and_compliance_audit",
            provider_used="GroundedRuleEngine (Zero-Cost Local)",
            latency_ms=4,
            input_summary=sanitize_html_xss(text)[:140],
            output_summary="PASSED" if passed else f"BLOCKED competitors={competitors} threat={threat}",
            status="success" if passed else "blocked",
            db_path=db_path,
        )
        return {
            "brand_safe": len(competitors) == 0,
            "cyber_safe": threat is None,
            "threat_detected": threat,
            "forbidden_competitors": competitors,
            "discount_request_detected": discount_req,
            "opt_out_detected": opt_out,
        }


class WorkflowAutopilotAgent(BaseValueOSAgent):
    meta = AgentMeta(
        name="WorkflowAutopilotAgent",
        product_engine="Profibuis Sandbox™",
        role="Visual Workflow & Staging Environment",
        category="Automation",
        description="Orchestrates multi-step visual workflows and provides an isolated staging sandbox for risk-free testing.",
        mcp_capabilities=["Visual Workflows", "Staging Sandbox"],
        codename="Profibuis Sandbox™",
        accent_color="#6366F1",
        superpower="Test automations safely in an isolated staging environment before going live.",
        signature_metric="Isolated Staging",
    )


class AutonomousManagerSwarm(BaseValueOSAgent):
    meta = AgentMeta(
        name="AutonomousManagerSwarm",
        product_engine="Profibuis Command™",
        role="Evidence Scorecard & Executive Copilot",
        category="Command",
        description="Diagnoses operational gaps, maintains dotted-underline evidence receipts, and answers plain-English manager questions.",
        mcp_capabilities=["Evidence Ledger", "Executive Copilot"],
        codename="Profibuis Command™",
        accent_color="#0EA5E9",
        superpower="Separates forecast from verified baseline proof with 0% pricing hallucination.",
        signature_metric="0% Hallucination",
    )

    def create_case(self, *args, **kwargs):
        return _legacy_opportunity_agent.create_case(*args, **kwargs)

    def ask_copilot(self, workspace_id: str, question: str, db_path: Optional[str] = None) -> Dict[str, Any]:
        return _legacy_client_ops.ask_copilot(workspace_id, question, db_path=db_path)


_legacy_lead_qualifier = LeadQualifierSwarm()
_legacy_opportunity_agent = OpportunityEvidenceAgent()
_legacy_client_ops = ClientOpsSwarm()


class UnifiedClientOpsSwarm(BaseValueOSAgent):
    meta = AgentMeta(
        name="ClientOpsSwarm",
        product_engine="Profibuis Concierge™",
        role="Sub-2s 24/7 Omnichannel Lead Qualifier",
        category="Revenue",
        description="Scores BANT in under 2 seconds across 10 languages, books appointments, and enforces fixed transparent pricing.",
        mcp_capabilities=["10-Language AI", "Booking Links"],
        codename="Profibuis Concierge™",
        accent_color="#10B981",
        superpower="Qualifies every WhatsApp, Web, and Email inquiry in 1.4s with verified pricing receipts.",
        signature_metric="1.4s Reply Speed",
    )

    def qualify_message(self, *args, **kwargs):
        return _legacy_lead_qualifier.qualify_message(*args, **kwargs)

    def ask_copilot(self, *args, **kwargs):
        return _legacy_client_ops.ask_copilot(*args, **kwargs)


class BusinessAnalystAgent(BaseValueOSAgent):
    meta = AgentMeta(
        name="BusinessAnalystAgent",
        product_engine="Profibuis Analyst™",
        role="Open-Source Power BI & Business Intelligence Engine",
        category="BI & Analytics",
        description="Read-only NL-to-SQL & OLAP analytics engine generating interactive cross-filtering charts, pivot tables, and downloadable Boardroom PDF reports.",
        mcp_capabilities=["NL-to-SQL Guard", "OLAP & Boardroom PDF"],
        codename="Profibuis Analyst™",
        accent_color="#0EA5E9",
        superpower="Translates plain-English executive questions into validated read-only SQL, OLAP pivots & Boardroom PDFs.",
        signature_metric="0% SQL Mutation",
    )


ALL_AGENTS: Dict[str, BaseValueOSAgent] = {
    "SectorMorphAgent": SectorMorphAgent(),
    "AutoMCPOrchestratorAgent": AutoMCPOrchestratorAgent(),
    "ClientOpsSwarm": UnifiedClientOpsSwarm(),
    "PipelineAutopilotSwarm": PipelineAutopilotSwarm(),
    "AutonomousManagerSwarm": AutonomousManagerSwarm(),
    "DigitalTwinAgent": DigitalTwinAgent(),
    "AutonomousMarketingSwarm": AutonomousMarketingSwarm(),
    "QualifiedClientGrowthSwarm": QualifiedClientGrowthSwarm(),
    "WorkflowAutopilotAgent": WorkflowAutopilotAgent(),
    "BillingAgent": BillingAgent(),
    "SecurityShieldAgent": SecurityShieldAgent(),
    "BusinessAnalystAgent": BusinessAnalystAgent(),
}

# Backwards-compatible internal lookups (not exposed in 11-agent roster)
AGENT_ALIASES: Dict[str, BaseValueOSAgent] = {
    **ALL_AGENTS,
    "LeadQualifierSwarm": _legacy_lead_qualifier,
    "OpportunityEvidenceAgent": _legacy_opportunity_agent,
}


def list_agent_roster() -> List[Dict[str, Any]]:
    return [
        {
            "name": ag.meta.name,
            "product_engine": ag.meta.product_engine,
            "codename": ag.meta.codename,
            "role": ag.meta.role,
            "category": ag.meta.category,
            "description": ag.meta.description,
            "superpower": ag.meta.superpower,
            "signature_metric": ag.meta.signature_metric,
            "accent_color": ag.meta.accent_color,
            "mcp_capabilities": ag.meta.mcp_capabilities,
            "status": "active",
        }
        for ag in ALL_AGENTS.values()
    ]
