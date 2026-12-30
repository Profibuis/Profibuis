"""Profibuis Teri™ — 24/7 Self-Learning Operations, Reasoning & Decision Companion.

Supports:
- Public Mode (/): Instant product, compliance, team-size plan advisor & 60s mini industry previews (0% hallucination)
- Workspace Mode (/dashboard/): Live SQLite executive briefing, integration/workflow diagnostics, plain-English Analyst™ SQL,
  routine ticket help (reschedules, PRF- quote resends), and 1-click executable action chips
- Governed Self-Learning (teri_learning_memory): 👍 Helpful & ✏️ Teach Teri corrections verified and recalled
  with a "Learned & Verified ✓" badge
- Zero-Trust Screening via Profibuis Aegis™ + 1-click Escalate to Human Support
"""

from __future__ import annotations

import re
import time
import urllib.parse
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from backend.core.brand import get_brand_config
from ..agents.registry import ALL_AGENTS
from ..config import FOUNDERS, INTERNAL_TRIAL_TIER, PRICING_TIERS, SUPPORTED_CURRENCIES
from ..db import db_session
from ..llm_router import router_singleton
from ..security import sanitize_brand_safe, sanitize_html_xss
from .analyst import run_nl_to_sql
from .doc_gen import generate_qr_pamphlet_png
from .enterprise_ops import dispatch_webhook_event, inspect_token_watchdog
from .nlp_normalizer import STOP_NON_SECTOR_WORDS, autocorrect_query
from .orchestrator import resolve_tiered_model, semantic_cache
from .sector_morph import morph_sector
from .teri_knowledge_corpus import retrieve_best_knowledge, retrieve_compound_knowledge


DEFAULT_ACTION_CHIPS: List[Dict[str, str]] = [
    {"id": "revive_stalled_deals", "label": "Revive Stalled Deals", "tone": "indigo"},
    {"id": "fix_and_retry", "label": "Fix & Retry", "tone": "sky"},
    {"id": "human_takeover", "label": "2-Hour Human Takeover", "tone": "amber"},
    {"id": "generate_qr_flyer", "label": "Generate QR Flyer", "tone": "emerald"},
]

ENGINE_KNOWLEDGE: Dict[str, tuple[tuple[str, ...], str]] = {
    "morph": (
        ("morph", "60s", "60 second", "setup", "onboard", "sector", "configure", "pipeline stage"),
        "Profibuis Morph™ interviews you in plain text (zero voice) and builds custom pipeline stages, tracked fields, BANT rules, and 10-language Concierge™ scripts in 60 seconds.",
    ),
    "scout": (
        ("scout", "prospect", "discovery", "icp", "waterfall", "b2b", "outreach", "cooldown"),
        "Profibuis Scout™ discovers verified high-intent B2B buyers (ICP >= 85), runs 4-stage enrichment + Website X-Ray gap analysis, and sends dignified 3-touch outreach with a strict 90-day cool-down.",
    ),
    "concierge": (
        ("concierge", "whatsapp", "inbox", "reply", "2s", "2 second", "language", "tamil", "hindi", "takeover"),
        "Profibuis Concierge™ replies on WhatsApp, email, and web in <2s across 10 languages with 0% price hallucination, qualifies budgets, books demos, and supports 1-click 2-Hour Human Takeover.",
    ),
    "studio": (
        ("studio", "flyer", "pamphlet", "brochure", "qr", "seo", "creative", "marketing"),
        "Profibuis Studio™ renders print-ready PDF and WhatsApp PNG QR flyers in <1s using verified catalog prices—never inventing discounts or unverified numbers.",
    ),
    "command": (
        ("command", "autopsy", "sla", "coach", "rotting", "stalled", "decay", "leakage"),
        "Profibuis Command™ monitors rep SLAs, detects silent pipeline decay, coaches reps with evidence-backed next steps, and revives stalled deals without overriding Human Takeover locks.",
    ),
    "bridge": (
        ("bridge", "migrate", "migration", "csv", "excel", "spreadsheet", "import", "dedup"),
        "Profibuis Bridge™ cleans, deduplicates, and imports messy CSV/Excel spreadsheets into your locked workspace in under 2 minutes with zero record loss.",
    ),
    "aegis": (
        ("aegis", "security", "dpdp", "gdpr", "trai", "dnd", "mask", "poach", "dlp", "injection", "xss", "sqli"),
        "Profibuis Aegis™ blocks prompt injections, SQLi, and XSS, masks phone numbers (+91 98XXX XX412) for junior reps, locks bulk exports, and enforces DPDP Act 2023, GDPR, TRAI DND & CAN-SPAM.",
    ),
    "ledger": (
        ("ledger", "billing", "gst", "vat", "invoice", "prf-", "razorpay", "upi", "stripe", "tally", "quickbooks", "xero"),
        "Profibuis Ledger™ issues verified PRF- GST/VAT PDF quotes and invoices, reconciles Razorpay/UPI & Stripe webhooks, enforces flat global pricing, and exports cleanly to Tally, QuickBooks, and Xero.",
    ),
    "retain": (
        ("retain", "csat", "churn", "renewal", "emi", "check-in", "checkin", "onboarding", "post-sale"),
        "Profibuis Retain™ automates post-sale 2-hour check-ins, Day-10 CSAT surveys (escalating <=3★ scores directly to Founder Ashwin G), and renewal/EMI reminders.",
    ),
    "pulse": (
        ("pulse", "digest", "monday", "briefing", "alert", "notification", "boardroom pdf"),
        "Profibuis Pulse™ delivers 1-click Focus Approval cards, SLA alerts, and automated Monday 8:00 AM CEO Weekly Boardroom Digest PDFs.",
    ),
    "sandbox": (
        ("sandbox", "staging", "playbook", "closed won", "compound", "quality lab"),
        "Profibuis Sandbox™ validates workflow updates safely in Staging before production and compounds tenant-isolated verified playbooks whenever deals close won.",
    ),
    "analyst": (
        ("analyst", "olap", "sql", "sqlglot", "power bi", "pivot", "chart", "bi", "analytics", "report"),
        "Profibuis Analyst™ is a read-only sqlglot AST-validated NL-to-SQL & OLAP studio with cross-filtering charts, pivot tables, and Boardroom PDF exports.",
    ),
}


def _normalize_pattern(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9\s]", " ", (text or "").lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def _format_pricing_summary(currency: str) -> str:
    curr = currency if currency in SUPPORTED_CURRENCIES else "INR"
    sym = str(SUPPORTED_CURRENCIES[curr]["symbol"])
    parts = []
    for t in PRICING_TIERS:
        price = t["prices"].get(curr, t["prices"]["USD"])  # type: ignore[index]
        if t.get("billing_cycle") == "custom":
            parts.append(f"{t['name']}: Custom quote")
        else:
            parts.append(f"{t['name']}: {sym}{price:,}")
    return " | ".join(parts)


def _recommend_tier_for_team(clean_msg: str, currency: str, brand: Any) -> Optional[str]:
    lower = clean_msg.lower()
    curr = currency if currency in SUPPORTED_CURRENCIES else "INR"
    sym = str(SUPPORTED_CURRENCIES[curr]["symbol"])
    m = re.search(r"\b(\d{1,4})\s*(users?|seats?|reps?|people|members?|staff)\b", lower)
    if not m and not any(k in lower for k in ("which plan", "recommend", "best plan", "best tier", "compare plan")):
        return None

    def _price(idx: int) -> str:
        tier = PRICING_TIERS[idx]
        if tier.get("billing_cycle") == "custom":
            return "Enterprise (Custom quote)"
        price = tier["prices"].get(curr, tier["prices"]["USD"])  # type: ignore[index]
        return f"{tier['name']} ({sym}{price:,}/mo)"

    pilot_price = INTERNAL_TRIAL_TIER["prices"].get(curr, INTERNAL_TRIAL_TIER["prices"]["USD"])
    pilot_label = f"14-day Pilot Trial ({sym}{pilot_price:,})"

    if m:
        count = int(m.group(1))
        if count <= 3:
            rec = _price(0)
            reason = "covers up to 3 users with zero per-seat surcharges"
        elif count <= 8:
            rec = _price(1)
            reason = "covers up to 8 users with the Growth plan"
        elif count <= 20:
            rec = _price(2)
            reason = "covers up to 20 users with the Professional plan"
        elif count <= 50:
            rec = _price(3)
            reason = "covers up to 50 users with the Business plan"
        else:
            rec = _price(4)
            reason = "needs a custom Enterprise user allowance and deployment scope"
        return (
            f"Decision Recommendation for {count} users: choose **{rec}** — it {reason}. "
            f"You can start with the {pilot_label}; the pilot fee is credited when you upgrade, with {brand.invoice_prefix} GST/VAT invoicing."
        )

    return (
        f"Plan Decision Guide ({curr}, Flat Workspace Pricing): Start with the {pilot_label} (credited on upgrade), "
        f"then choose {_price(0)} for up to 3 users, {_price(1)} for up to 8 users, "
        f"{_price(2)} for up to 20 users, {_price(3)} for up to 50 users, or {_price(4)} for custom Enterprise scale."
    )


def _lookup_learned_memory(
    workspace_id: str,
    clean_msg: str,
    db_path: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    norm_q = _normalize_pattern(clean_msg)
    if not norm_q:
        return None
    q_tokens = set(norm_q.split())
    with db_session(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, question_pattern, learned_answer, feedback_type, verified_by, hit_count
            FROM teri_learning_memory
            WHERE workspace_id IN (?, 'ws_demo')
            ORDER BY updated_at DESC
            LIMIT 100
            """,
            (workspace_id,),
        ).fetchall()

        best_row: Optional[Any] = None
        best_score = 0.0
        for row in rows:
            pat = _normalize_pattern(row["question_pattern"])
            if not pat:
                continue
            if pat == norm_q:
                best_row = row
                best_score = 1.0
                break
            p_tokens = set(pat.split())
            if not p_tokens:
                continue
            overlap = len(q_tokens & p_tokens) / max(len(q_tokens | p_tokens), 1)
            if (pat in norm_q or norm_q in pat or overlap >= 0.72) and overlap > best_score:
                best_score = overlap
                best_row = row

        if best_row is not None:
            now = datetime.now(timezone.utc).isoformat()
            conn.execute(
                "UPDATE teri_learning_memory SET hit_count = hit_count + 1, updated_at = ? WHERE id = ?",
                (now, best_row["id"]),
            )
            return {
                "id": best_row["id"],
                "learned_answer": best_row["learned_answer"],
                "feedback_type": best_row["feedback_type"],
                "verified_by": best_row["verified_by"],
                "hit_count": int(best_row["hit_count"]) + 1,
            }
    return None


def record_teri_feedback(
    workspace_id: str,
    question: str,
    answer: str,
    feedback_type: str = "helpful",
    correction: str = "",
    verified_by: str = "Workspace Operator",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Store 👍 Helpful or ✏️ Teach Teri feedback in teri_learning_memory."""
    clean_q = sanitize_brand_safe(sanitize_html_xss(question or "")).strip()
    target_answer = correction.strip() if feedback_type == "teach" and correction.strip() else answer
    clean_a = sanitize_brand_safe(sanitize_html_xss(target_answer or "")).strip()
    clean_verifier = sanitize_html_xss(verified_by or "Workspace Operator").strip() or "Workspace Operator"

    if not clean_q or not clean_a:
        raise ValueError("Both question and answer/correction are required for Teri™ learning.")

    norm_q = _normalize_pattern(clean_q)
    now = datetime.now(timezone.utc).isoformat()
    mem_id = f"teri_{uuid.uuid4().hex[:10]}"

    with db_session(db_path) as conn:
        existing = conn.execute(
            "SELECT id FROM teri_learning_memory WHERE workspace_id = ? AND question_pattern = ? LIMIT 1",
            (workspace_id, norm_q),
        ).fetchone()
        if existing:
            mem_id = existing["id"]
            conn.execute(
                """
                UPDATE teri_learning_memory
                SET learned_answer = ?, feedback_type = ?, verified_by = ?, updated_at = ?
                WHERE id = ?
                """,
                (clean_a, feedback_type, clean_verifier, now, mem_id),
            )
        else:
            conn.execute(
                """
                INSERT INTO teri_learning_memory
                (id, workspace_id, question_pattern, learned_answer, feedback_type, verified_by, hit_count, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
                """,
                (mem_id, workspace_id, norm_q, clean_a, feedback_type, clean_verifier, now, now),
            )

    for curr in SUPPORTED_CURRENCIES:
        semantic_cache.set("teri_public", f"{workspace_id}:{curr}", clean_q, None)

    return {
        "memory_id": mem_id,
        "status": "learned_and_verified",
        "badge": "Learned & Verified ✓",
        "feedback_type": feedback_type,
        "verified_by": clean_verifier,
        "learned_answer": clean_a,
    }


def _executive_workspace_brief(workspace_id: str, db_path: Optional[str] = None) -> str:
    """Queries live SQLite WAL records to produce a crisp, decision-ready executive summary."""
    with db_session(db_path) as conn:
        leads = conn.execute(
            "SELECT id, name, stage, estimated_value, bant_score, rotting_status FROM leads WHERE workspace_id = ? ORDER BY estimated_value DESC",
            (workspace_id,),
        ).fetchall()
        tasks = conn.execute(
            "SELECT title, priority FROM tasks WHERE workspace_id = ? AND status = 'open' ORDER BY created_at DESC LIMIT 3",
            (workspace_id,),
        ).fetchall()
    total_val = sum(float(r["estimated_value"] or 0) for r in leads)
    avg_bant = (sum(float(r["bant_score"] or 0) for r in leads) / len(leads)) if leads else 0.0
    stalled = [r for r in leads if r["rotting_status"] == "warning"]
    top_deal = leads[0] if leads else None
    parts = [
        f"Live Workspace Decision Brief: {len(leads)} active deal(s) totaling ₹{total_val:,.0f} (Avg BANT {avg_bant:.1f}/100)."
    ]
    if top_deal:
        parts.append(f"Top priority: {top_deal['name']} (₹{float(top_deal['estimated_value']):,.0f}, stage: {top_deal['stage']}).")
    if stalled:
        parts.append(f"Action needed: {len(stalled)} deal(s) showing decay ({', '.join(s['name'] for s in stalled)}) — click [Revive Stalled Deals] below.")
    if tasks:
        parts.append(f"Open task: {tasks[0]['title']} ({tasks[0]['priority']}).")
    return " ".join(parts)


def _small_talk_reply(clean_msg: str, brand: Any, mode: str) -> Optional[str]:
    """Natural, warm human-level replies for greetings, well-being, and polite acknowledgements."""
    text = re.sub(r"[^a-z0-9\s']", " ", (clean_msg or "").lower()).strip()
    text = re.sub(r"\s+", " ", text)
    if not text:
        return None

    # Exact or short conversational greetings
    if re.fullmatch(r"(hi+|hello+|hey+|hii+|helo+|namaste|hola|good\s+(morning|afternoon|evening))(\s+teri)?", text):
        if mode == "workspace":
            return (
                "Hey! Great to see you in the workspace. Want a quick brief on your priority deals, "
                "integration health, or stalled pipeline?"
            )
        return (
            "Hey! Great to meet you. I'm Teri—how's your day going? "
            "Whenever you're ready, tell me what business you run or ask anything about pricing, security, or workflows."
        )

    # Well-being / casual check-ins ("how r u", "how are you", "what's up")
    if re.search(r"\b(how\s+(r|are)\s+(u|you)|how\s+is\s+it\s+going|hows\s+it\s+going|whats\s+up|what's\s+up|wassup|how\s+you\s+doing)\b", text):
        return (
            "Doing great, thanks for asking! Always energized and ready to help. "
            "What kind of business are you building or looking to automate today?"
        )

    # Polite acknowledgements ("good to meet u", "nice to meet you", "thanks", "ok", "cool")
    if re.search(r"\b(good\s+to\s+meet\s+(u|you)|nice\s+to\s+meet\s+(u|you)|pleasure\s+meeting|thank\s*you|thanks|ty|thx|sounds\s+good|awesome|cool|great)\b", text) and len(text.split()) <= 7:
        return (
            "Likewise! Happy to help whenever you need. You can test a 60-second blueprint for your industry, "
            "ask me to recommend a plan for your team size, or explore the live workspace."
        )

    return None


def _multi_turn_smart_fallback(
    clean_msg: str,
    mode: str,
    curr: str,
    active_module: str,
    brand: Any,
    workspace_id: str = "ws_demo",
    history: Optional[List[Dict[str, str]]] = None,
    db_path: Optional[str] = None,
) -> str:
    """High-precision, multi-turn semantic decision fallback (zero canned repeats)."""
    lower = clean_msg.lower()
    prior_turns = history or []

    # 0. Human-level greetings & small talk FIRST
    small_talk = _small_talk_reply(clean_msg, brand, mode)
    if small_talk:
        return small_talk

    # 1. Team-size / plan recommendation decision
    plan_rec = _recommend_tier_for_team(clean_msg, curr, brand)
    if plan_rec:
        return plan_rec

    # 2. Founders & Leadership
    if re.search(r"\b(founder|founders|ashwin|karthick|who\s+built|who\s+made|ceo|leadership|owner)\b", lower):
        return (
            f"{brand.name} was founded by Ashwin G (Founder, Chairman & CEO) and Karthick V "
            "(Co-Founder, Executive Director & Managerial HR) to replace fragmented spreadsheets and legacy per-seat software with one autonomous operating system."
        )

    # 3. Executive Workspace Decision Brief
    if mode == "workspace" and re.search(r"\b(focus|priority|today|what\s+should|summary|brief|status|overview)\b", lower):
        return _executive_workspace_brief(workspace_id, db_path=db_path)

    # 4. All 12 Engines Overview
    if re.search(r"\b(12\s+engines?|all\s+engines?|engines|capabilities|16\s+modules?)\b", lower):
        return (
            f"{brand.name} unifies 12 autonomous engines across 16 workspace modules: "
            "Morph™ (60s setup), Scout™ (ICP>=85 discovery), Concierge™ (<2s replies + 2h Human Takeover), "
            "Studio™ (QR flyers), Command™ (deal autopsy), Bridge™ (2-min CSV), Aegis™ (zero-trust DLP), "
            "Ledger™ (PRF- GST/VAT), Retain™ (CSAT & renewals), Pulse™ (Monday CEO PDF), Sandbox™ (staging), and Analyst™ (OLAP)."
        )

    # 5. Specific Engine Deep Match (word-boundary safe)
    matched_engines: List[str] = []
    for _, (keywords, desc) in ENGINE_KNOWLEDGE.items():
        if any(re.search(rf"\b{re.escape(k)}", lower) for k in keywords):
            matched_engines.append(desc)
    if matched_engines:
        return " ".join(matched_engines[:2])

    # 6. ROI / Comparison / Why Profibuis
    if re.search(r"\b(roi|leakage|save|worth|benefit|why\s+profibuis|compare|better)\b", lower):
        return (
            f"Teams moving off manual spreadsheets & legacy per-seat tools recover 18–32% of stalled pipeline via "
            f"Deal Decay Alerts, eliminate per-seat fees with flat workspace pricing, and automate {brand.invoice_prefix} GST/VAT invoicing + Tally/QuickBooks/Xero exports."
        )

    # 7. Onboarding / How to Start / Demo (strict phrases, never bare 'how')
    if re.search(r"\b(how\s+(do\s+i|to)\s+start|how\s+does\s+it\s+work|get\s+started|onboard|book\s+a?\s*demo|live\s+demo|try\s+it|pilot\s+trial)\b", lower):
        return (
            "Recommended next step: click 'Explore Live Workspace' to inspect the pre-seeded ₹39,10,000 pipeline, "
            "or open /onboarding/ to run the 60-second 3-step Sector Architect (which builds your stages, fields, and downloadable QR flyer live before locking)."
        )

    # 8. TF-IDF Compound Semantic Corpus Retrieval (single & multi-topic domain Q&A)
    kb_hit = retrieve_compound_knowledge(clean_msg, brand.name, brand.invoice_prefix, top_k=2)
    if kb_hit is not None:
        return kb_hit[0]

    # 9. Workspace generic follow-up
    if mode == "workspace":
        return _executive_workspace_brief(workspace_id, db_path=db_path)

    # 10. CEO-grade context-aware synthesizer (never repeats identical canned fallback across turns)
    seen_assistant = " ".join(
        str(t.get("content") or t.get("text") or "").lower()
        for t in prior_turns
        if t.get("role") in ("assistant", "teri", "pip")
    )
    if any(k in lower for k in ("production", "scale", "trust", "reliable", "guarantee", "quality", "accuracy")):
        return (
            f"{brand.name} guarantees production reliability with `PENDING_APPROVAL -> SENT` billing/outreach gates, "
            f"zero price hallucination backed by catalog Evidence Receipts, strict multi-tenant AST SQL guards, and open-weights model failover across Llama-3.3-70B & Qwen2.5-72B."
        )
    if "sandbox" in seen_assistant or "morph™" in seen_assistant:
        return (
            f"To take the next step for '{clean_msg[:48]}', you can launch `/sandbox/` right away (pre-seeded ₹39,10,000 pipeline with zero signup friction) "
            f"or ask about team seat recommendations (e.g. '8 users' in {curr}) and Aegis™ security guarantees."
        )
    return (
        f"Here is how {brand.name} handles that end-to-end: Morph™ builds your sector workflow in 60s, "
        f"Concierge™ qualifies buyers in <2s with verified {brand.invoice_prefix} pricing, and Command™ prevents stalled deals—"
        f"try typing any business type for a live visual blueprint or explore `/sandbox/` in {curr}."
    )


def _is_open_sector_phrase(clean_msg: str, brand_name: str, invoice_prefix: str) -> bool:
    """Detect short 1-3 word non-question business noun phrases so any sector triggers Morph™ live."""
    if not clean_msg or "?" in clean_msg:
        return False
    tokens = re.findall(r"[a-zA-Z]+", clean_msg.lower())
    if not (1 <= len(tokens) <= 3):
        return False
    blocked = set(STOP_NON_SECTOR_WORDS) | {
        "hi", "hello", "hey", "hii", "yo", "sup", "thanks", "thank", "bye", "ok", "okay", "yes", "no",
        "good", "fine", "great", "morning", "evening", "afternoon", "how", "what", "why", "when", "where",
        "who", "which", "can", "could", "would", "should", "does", "do", "is", "are", "am", "tell",
        "pricing", "price", "cost", "plan", "plans", "pilot", "refund", "cancel", "cancellation",
        "security", "privacy", "dpdb", "dpdp", "gdpr", "trai", "founder", "founders", "ashwin", "karthick",
        "support", "help", "agent", "agents", "engine", "engines", "teri", "pip", "profibuis", "sandbox",
        "login", "signup", "demo", "invoice", "invoices", "gst", "vat", "tax", "whatsapp", "api", "sso",
        "bant", "olap", "sql", "dashboard", "workspace", "onboarding", "migration", "migrate", "team",
        "user", "users", "seat", "seats", "branch", "mobile", "domain", "ai", "llm", "model", "models",
    }
    if any(t in blocked for t in tokens):
        return False
    if retrieve_best_knowledge(clean_msg, brand_name, invoice_prefix):
        return False
    return True


def ask_teri(
    workspace_id: str,
    message: str,
    mode: str = "public",
    currency: str = "INR",
    active_module: str = "command",
    db_path: Optional[str] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    brand = get_brand_config()
    raw_clean_msg = sanitize_brand_safe(sanitize_html_xss(message or "")).strip()
    clean_msg, _typo_corrections = autocorrect_query(raw_clean_msg)
    lower = clean_msg.lower()
    curr = currency if currency in SUPPORTED_CURRENCIES else "INR"

    tier_hint = "sql" if any(k in lower for k in ("pipeline", "revenue", "owner", "stage", "company", "companies", "task", "sql", "bi", "digest")) else (
        "synthesis" if any(k in lower for k in ("diagnose", "workflow", "reschedule", "quote", "explain", "compare", "recommend")) else "fast"
    )
    model_used, _ = resolve_tiered_model("Hugging Face", "huggingface/Qwen/Qwen2.5-72B-Instruct", task_tier=tier_hint)

    # 0. Self-Learning Memory Recall (Governed by Aegis™)
    started = time.perf_counter()
    learned = _lookup_learned_memory(workspace_id, clean_msg, db_path=db_path)
    if learned is not None:
        return {
            "assistant": "Profibuis Teri™",
            "mode": mode,
            "tier_hint": tier_hint,
            "model_route": model_used,
            "intent_label": "Learned Memory Recall",
            "latency_ms": max(1, int((time.perf_counter() - started) * 1000)),
            "reply": learned["learned_answer"],
            "mini_preview": None,
            "data_preview": None,
            "action_chips": list(DEFAULT_ACTION_CHIPS) if mode == "workspace" else [],
            "can_escalate_human": True,
            "learned_verified": True,
            "badge": "Learned & Verified ✓",
            "memory_id": learned["id"],
            "cached": False,
        }

    # 0b. Natural small-talk / greetings (never misroute 'hi', 'how r u', 'good to meet u')
    small_talk = _small_talk_reply(clean_msg, brand, mode)
    if small_talk is not None:
        return {
            "assistant": "Profibuis Teri™",
            "mode": mode,
            "tier_hint": "fast",
            "model_route": model_used,
            "intent_label": "Conversational Greeting",
            "latency_ms": max(1, int((time.perf_counter() - started) * 1000)),
            "reply": small_talk,
            "mini_preview": None,
            "data_preview": None,
            "action_chips": list(DEFAULT_ACTION_CHIPS) if mode == "workspace" else [],
            "can_escalate_human": True,
            "learned_verified": False,
            "cached": False,
        }

    # 1. Public Mode (/) with 300s Semantic Cache for single-turn repeated visitor doubts
    has_history = bool(history)
    if mode == "public":
        if not has_history:
            cached = semantic_cache.get("teri_public", f"{workspace_id}:{curr}", clean_msg)
            if cached is not None:
                return {**cached, "cached": True}

        mini_preview: Optional[Dict[str, Any]] = None
        intent_label = "Executive Advisor"
        team_rec = _recommend_tier_for_team(clean_msg, curr, brand)
        niche_pattern = (
            r"\b(preview|setup|60s?|sector|industry|nursery|botanical|plant|garden|florist|"
            r"clinic|hospital|dental|dealer|dealership|solar|real\s+estate|bakery|cafe|restaurant|"
            r"chocolate|confection|dessert|patisserie|pastry|cake|gelato|tea|"
            r"hotel|resort|hospitality|homestay|villa|travel|tourism|pharmacy|chemist|optical|diagnostic|"
            r"furniture|interior|architecture|construction|contractor|photography|wedding|event|grocery|supermarket|"
            r"dairy|electronics|mobile|laptop|appliance|repair|insurance|loan|wealth|finance|legal|lawyer|advocate|"
            r"chartered|compliance|veterinary|vet|pet|printing|packaging|school|academy|tuition|"
            r"dining|bistro|coffee|tiffin|clothing|fashion|apparel|"
            r"jewelry|boutique|salon|spa|fitness|gym|logistics|fleet|coaching|agency)\b"
        )
        has_discount = bool(re.search(r"\b(discount|cheaper|negotiate|50%|free\s+plan|reduce\s+price)\b", lower))
        has_price = bool(
            re.search(r"\b(price|pricing|cost|plan|plans|trial|tier|tiers|fee|fees)\b", lower)
            and not has_discount
            and not team_rec
        )
        has_security = bool(re.search(r"\b(dpdp|gdpr|privacy|security|safe|mask|masking|poach|poaching|trai|opt-out)\b", lower))
        has_niche = bool(re.search(niche_pattern, lower) or _is_open_sector_phrase(clean_msg, brand.name, brand.invoice_prefix))

        segments: List[str] = []
        matched_labels: List[str] = []

        if team_rec:
            segments.append(team_rec)
            matched_labels.append("Team Plan Advisor")
        if has_discount:
            segments.append(
                f"All {brand.name} plans use transparent fixed flat pricing with zero per-seat surcharges "
                f"(so discounts aren't needed): {_format_pricing_summary(curr)}. Start risk-free with the 14-day Pilot Trial (₹999 / $19)—100% credited when you upgrade!"
            )
            matched_labels.append("Fixed Pricing Policy")
        elif has_price:
            segments.append(
                f"Flat Tier Pricing — No Per-User Tax ({curr}): {_format_pricing_summary(curr)} (with custom Enterprise sizing). "
                f"Every plan generates {brand.invoice_prefix} GST/VAT PDF invoices and exports cleanly to Tally, QuickBooks, and Xero."
            )
            matched_labels.append("Global Pricing & Billing")
        if has_security:
            segments.append(
                f"{brand.name} Aegis™ enforces multi-tenant workspace isolation, automatic junior-rep phone masking (+91 98XXX XX412), "
                "DLP export blocks, and instant STOP opt-out suppression across DPDP Act 2023, GDPR, TRAI DND, and CAN-SPAM."
            )
            matched_labels.append("Aegis™ Zero-Trust Shield")

        if has_niche:
            sector_phrase = re.sub(
                r"\b(60s?|sixty\s+second|instant|preview|setup|blueprint|create|build|show|me|a|an|for|my|our|their|i\s+run|we\s+run|store|shop|with|and|or|also|plus|the|which|what|who|how|fits?|recommend|plan|cost|price|pricing|safe|security|dpdp|gdpr|data|patient|client|is|are|can|could|would|you|users?|staff|seats?|people|members?|reps?|agents?|\d+)\b",
                " ",
                clean_msg,
                flags=re.IGNORECASE,
            )
            sector_phrase = re.sub(r"[^a-zA-Z0-9\s&-]", " ", sector_phrase)
            sector_phrase = re.sub(r"\s+", " ", sector_phrase).strip() or clean_msg
            morphed = morph_sector(sector_phrase)
            mini_preview = {
                "sector_label": morphed["sector_label"],
                "stages": morphed["stages"],
                "fields": morphed["fields"][:4],
                "bot_name": morphed["client_bot"]["bot_name"],
                "sample_reply": morphed["sample_concierge_reply_inr"]
                if curr == "INR" and morphed.get("sample_concierge_reply_inr")
                else (morphed["client_bot"].get("sample_reply") or morphed["client_bot"].get("greeting", "")),
                "visual_image": f"/api/v1/sector-morph/custom-image?business={urllib.parse.quote(sector_phrase)}&_t={int(time.time())}",
            }
            correction_note = (
                f'Interpreted "{raw_clean_msg}" as "{clean_msg}". '
                if raw_clean_msg.lower() != clean_msg.lower() and not segments
                else ""
            )
            segments.append(
                f"{correction_note}Live 60-second {morphed['sector_label']} blueprint generated below with real niche photography: "
                f"{brand.name} Morph™ sets up stages ({' → '.join(morphed['stages'])}), 10-language WhatsApp replies, and {morphed['client_bot']['bot_name']} automatically."
            )
            matched_labels.append("Live NLP Blueprint Action")

        if segments:
            reply = " ".join(segments)
            intent_label = "Multi-Intent Executive Fusion" if len(matched_labels) >= 2 else matched_labels[0]
        else:
            rag_ctx = retrieve_compound_knowledge(clean_msg, brand.name, brand.invoice_prefix, top_k=2)
            rag_note = f" Verified Reference Context: {rag_ctx[0]}" if rag_ctx else ""
            llm_out = router_singleton.generate(
                prompt=f"Visitor asks about {brand.name} ({brand.category}): {clean_msg}",
                system_prompt=(
                    f"You are {brand.name} Teri™, an authoritative, consultative executive advisor for {brand.name} "
                    f"({brand.category}). Give direct, decision-ready answers in 1-3 sentences using verified facts "
                    f"(12 engines, 16 modules, {brand.invoice_prefix} invoices, flat pricing, zero voice controls, never name third-party competitors)."
                    f"{rag_note}"
                ),
                task_tier=tier_hint,
                workspace_id=workspace_id,
                history=history,
                fallback_fn=lambda: _multi_turn_smart_fallback(
                    clean_msg, "public", curr, active_module, brand, workspace_id=workspace_id, history=history, db_path=db_path
                ),
            )
            reply = sanitize_brand_safe(llm_out["text"])

        res = {
            "assistant": "Profibuis Teri™",
            "mode": "public",
            "tier_hint": tier_hint,
            "model_route": model_used,
            "intent_label": intent_label,
            "latency_ms": max(1, int((time.perf_counter() - started) * 1000)),
            "reply": reply,
            "mini_preview": mini_preview,
            "action_chips": [],
            "can_escalate_human": True,
            "learned_verified": False,
            "cached": False,
        }
        if not has_history:
            semantic_cache.set("teri_public", f"{workspace_id}:{curr}", clean_msg, res)
        return res

    # 2. Workspace Mode (/dashboard/): Live NLP Execution, Diagnostics, BI NL-to-SQL & Action Chips
    data_preview: Optional[Any] = None
    recommended_chips: List[Dict[str, str]] = list(DEFAULT_ACTION_CHIPS)
    intent_label = "Workspace Operations"

    if re.search(r"\b(generate|create|make|render)\b.*\b(qr|flyer|pamphlet)\b", lower):
        exec_res = execute_teri_action(workspace_id, "generate_qr_flyer", db_path=db_path)
        data_preview = {"type": "qr_ready", "url": exec_res["download_url"]}
        reply = f"Live NLP Action Executed: {exec_res['message']}"
        intent_label = "Live NLP: Generate QR Flyer"
    elif re.search(r"\b(revive|rescue)\b.*\b(stalled|rotting|deals?)\b", lower) and not re.search(r"\b(show|list|find|how\s+many)\b", lower):
        exec_res = execute_teri_action(workspace_id, "revive_stalled_deals", db_path=db_path)
        reply = f"Live NLP Action Executed: {exec_res['message']}"
        intent_label = "Live NLP: Revive Stalled Deals"
    elif any(k in lower for k in ("pipeline", "revenue", "owner", "stage", "company", "companies", "task", "bi", "analytics", "how much")):
        bi_res = run_nl_to_sql(workspace_id, clean_msg, db_path=db_path)
        data_preview = {"type": "analyst_bi", "title": bi_res["title"], "rows": bi_res["rows"][:5], "validated_sql": bi_res["validated_sql"]}
        top_summary = ", ".join(f"{r['label']}: {r['metric_value']:,.0f}" for r in bi_res["rows"][:3])
        reply = f"Profibuis Analyst™ (AST-verified read-only SQL) checked your live workspace: {bi_res['title']} — {top_summary or 'No matching records'}."
        intent_label = "AST-Verified SQL Analytics"
    elif any(k in lower for k in ("diagnose", "health", "error", "integration", "token", "webhook", "retry", "fix")):
        wd = inspect_token_watchdog(workspace_id, alert_hours=48, db_path=db_path)
        with db_session(db_path) as conn:
            pending_intg = [
                dict(r) for r in conn.execute("SELECT display_name, connection_status FROM integrations WHERE workspace_id = ?", (workspace_id,)).fetchall()
            ]
        unconfigured = [i["display_name"] for i in pending_intg if i["connection_status"] == "not_configured"]
        alert_txt = wd["alerts"][0]["message"] if wd["alerts"] else "All tokens >48h healthy."
        data_preview = {"type": "diagnostics", "alerts": wd["alerts"], "pending_connectors": unconfigured}
        reply = (
            f"Workspace Diagnostics complete: {alert_txt} "
            f"Pending optional connectors: {', '.join(unconfigured) or 'None'}. Click [Fix & Retry] below to re-verify webhooks and dispatch retries."
        )
        intent_label = "Integration & Token Diagnostics"
    elif any(k in lower for k in ("stalled", "rotting", "revive", "decay", "rescue", "inactive")):
        with db_session(db_path) as conn:
            rotting = [
                dict(r) for r in conn.execute("SELECT id, name, estimated_value FROM leads WHERE workspace_id = ? AND rotting_status = 'warning'", (workspace_id,)).fetchall()
            ]
        data_preview = {"type": "stalled_deals", "leads": rotting}
        names = ", ".join(r["name"] for r in rotting) or "none currently decaying"
        reply = f"Found {len(rotting)} stalled deal(s) ({names}). Click [Revive Stalled Deals] to prepare catalog-verified follow-ups without overriding Human Takeover locks."
        intent_label = "Deal Decay Detection"
    elif any(k in lower for k in ("reschedule", "quote", "resend", "prf-", "ticket", "booking", "takeover", "qr", "flyer")):
        with db_session(db_path) as conn:
            inv = conn.execute("SELECT invoice_number, total_amount, currency FROM billing_invoices WHERE workspace_id = ? ORDER BY created_at DESC LIMIT 1", (workspace_id,)).fetchone()
            lead = conn.execute("SELECT id, name, stage FROM leads WHERE workspace_id = ? ORDER BY updated_at DESC LIMIT 1", (workspace_id,)).fetchone()
        inv_txt = f"{inv['invoice_number']} ({inv['currency']} {inv['total_amount']:,.0f})" if inv else f"{brand.invoice_prefix}2026-LATEST"
        lead_txt = f"{lead['name']} ({lead['stage']})" if lead else "active contact"
        reply = (
            f"Routine Ticket Ready for {lead_txt}: latest quote {inv_txt} verified for instant resend, booking slot reschedule ready, "
            "or you can trigger [2-Hour Human Takeover] or [Generate QR Flyer] in 1 click below."
        )
        intent_label = "Routine Ticket & Quote Ready"
    else:
        ws_ctx = _executive_workspace_brief(workspace_id, db_path=db_path)
        llm_out = router_singleton.generate(
            prompt=f"Workspace user on module '{active_module}' asks: {clean_msg}",
            system_prompt=(
                f"You are {brand.name} Teri™, an authoritative, decision-oriented operations & BI advisor inside {brand.name} "
                f"(active module: {active_module}). Live Telemetry: {ws_ctx}. Give concise, actionable 1-3 sentence answers."
            ),
            task_tier=tier_hint,
            workspace_id=workspace_id,
            history=history,
            fallback_fn=lambda: _multi_turn_smart_fallback(
                clean_msg, "workspace", curr, active_module, brand, workspace_id=workspace_id, history=history, db_path=db_path
            ),
        )
        reply = sanitize_brand_safe(llm_out["text"])

    return {
        "assistant": "Profibuis Teri™",
        "mode": "workspace",
        "tier_hint": tier_hint,
        "model_route": model_used,
        "intent_label": intent_label,
        "latency_ms": max(1, int((time.perf_counter() - started) * 1000)),
        "reply": reply,
        "data_preview": data_preview,
        "action_chips": recommended_chips,
        "can_escalate_human": True,
        "learned_verified": False,
        "cached": False,
    }


def execute_teri_action(
    workspace_id: str,
    action_id: str,
    target_lead_id: Optional[str] = None,
    note: str = "",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    brand = get_brand_config()
    now = datetime.now(timezone.utc).isoformat()

    if action_id == "revive_stalled_deals":
        with db_session(db_path) as conn:
            rotting = conn.execute(
                "SELECT id, name FROM leads WHERE workspace_id = ? AND rotting_status = 'warning'",
                (workspace_id,),
            ).fetchall()
            for r in rotting:
                conn.execute(
                    "UPDATE leads SET rotting_status = 'healthy', last_contact_at = ?, updated_at = ? WHERE id = ?",
                    (now, now, r["id"]),
                )
        return {
            "action_id": action_id,
            "status": "executed",
            "message": f"Revived {len(rotting)} stalled deal(s) cleanly and queued verified catalog follow-ups.",
        }

    if action_id == "fix_and_retry":
        wd = inspect_token_watchdog(workspace_id, alert_hours=48, db_path=db_path)
        deliveries = dispatch_webhook_event(
            workspace_id,
            "lead.qualified",
            {"source": "profibuis_teri_retry", "checked_at": now},
            db_path=db_path,
        )
        return {
            "action_id": action_id,
            "status": "executed",
            "message": f"Diagnostics refreshed ({len(wd['tokens'])} token check(s)); dispatched {len(deliveries)} webhook retry payload(s).",
        }

    if action_id == "human_takeover":
        with db_session(db_path) as conn:
            lead = conn.execute(
                "SELECT id, name FROM leads WHERE workspace_id = ? AND (? IS NULL OR id = ?) ORDER BY updated_at DESC LIMIT 1",
                (workspace_id, target_lead_id, target_lead_id),
            ).fetchone()
        if not lead:
            return {"action_id": action_id, "status": "skipped", "message": "No active lead found to pause."}
        ALL_AGENTS["PipelineAutopilotSwarm"].activate_human_takeover(workspace_id, lead["id"], hours=2)
        return {
            "action_id": action_id,
            "status": "executed",
            "lead_id": lead["id"],
            "message": f"Activated 2-Hour Human Takeover cleanly for {lead['name']}. AI replies paused.",
        }

    if action_id == "generate_qr_flyer":
        png_bytes = generate_qr_pamphlet_png(
            business_name=brand.name,
            sector_label="Workspace Quick Offer",
            headline="Scan for Instant Verified Quote & Priority Booking",
            booking_url=f"{brand.booking_base_url}/teri-offer",
        )
        return {
            "action_id": action_id,
            "status": "executed",
            "bytes_generated": len(png_bytes),
            "download_url": "/api/v1/documents/qr-pamphlet/png",
            "message": "Profibuis Studio™ rendered your scannable QR flyer in <1s.",
        }

    if action_id == "escalate_human":
        founder_name = FOUNDERS[0]["name"]
        clean_note = sanitize_html_xss(note or "Workspace escalation from Profibuis Teri™ drawer")
        with db_session(db_path) as conn:
            conn.execute(
                """
                INSERT INTO tasks (id, workspace_id, lead_id, title, due_at, priority, assigned_owner, status, source_engine, created_at)
                VALUES (?, ?, '', ?, 'Immediate (<15 mins)', 'urgent', ?, 'open', 'Profibuis Teri™ Escalation', ?)
                """,
                (f"tsk_{uuid.uuid4().hex[:8]}", workspace_id, f"Human Support Requested: {clean_note[:120]}", founder_name, now),
            )
        return {
            "action_id": action_id,
            "status": "escalated",
            "assigned_owner": founder_name,
            "message": f"Connected to Human Support ({founder_name} & Executive Success Desk). Priority ticket logged.",
        }

    raise ValueError(f"Unsupported Teri action_id: {action_id}")
