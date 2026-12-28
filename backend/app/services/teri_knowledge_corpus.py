"""TF-IDF & Bigram Semantic Retrieval Corpus for Profibuis Teri™.

Provides sub-5ms grounded semantic retrieval across Business OS capabilities,
40+ sector workflows, compliance, billing/accounting, OLAP BI, and zero-trust rules
so Teri™ responds with authoritative precision even with zero cloud API keys.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List, Optional, Tuple


CORPUS_ENTRIES: List[Dict[str, str]] = [
    {
        "id": "cat_overview",
        "intent": "Platform Overview",
        "tags": "what is profibuis autonomous business operating system crm erp overview platform",
        "answer": "{brand} is an Autonomous Business Operating System unifying 12 autonomous AI engines across 16 workspace modules—adapting to any industry in 60 seconds, replying to buyers in <2s, and issuing {prefix} GST/VAT invoices with Flat Tier Pricing — No Per-User Tax (Unlimited Users on Ultra Pro).",
    },
    {
        "id": "cat_zero_voice",
        "intent": "Zero-Voice Privacy Policy",
        "tags": "voice microphone speech audio call recording privacy zero voice policy",
        "answer": "{brand} enforces a strict Zero-Voice UI policy: there are no microphone buttons, voice capture hooks, or Web Speech listeners anywhere in the platform—keeping workspaces fast, quiet, and privacy-safe.",
    },
    {
        "id": "cat_evidence_receipts",
        "intent": "Evidence Receipts & 0% Hallucination",
        "tags": "hallucination proof evidence receipt dotted underline price accuracy quote verified",
        "answer": "Every AI quote, BANT score, and ROI figure attaches a dotted-underline Evidence Receipt ({source_field, quote_snippet, confidence, verified_price}) backed by your catalog—guaranteeing 0% price hallucination.",
    },
    {
        "id": "cat_human_takeover",
        "intent": "2-Hour Human Takeover",
        "tags": "human takeover pause ai manual override stop bot reply conversation lock 2 hour",
        "answer": "Clicking the 2-Hour Human Takeover ('H') button on any lead immediately pauses all autonomous messaging for 120 minutes with a live countdown and audit trail so your team can speak 1-on-1.",
    },
    {
        "id": "cat_accounting",
        "intent": "Tally, QuickBooks & Xero Accounting",
        "tags": "tally quickbooks xero xml iif csv export accounting gst vat tax invoice",
        "answer": "{brand} Ledger™ generates {prefix} GST/VAT PDF quotes & invoices, reconciles Razorpay/UPI and Stripe webhooks automatically, and exports double-entry journals cleanly to Tally (XML), QuickBooks (IIF), and Xero (CSV).",
    },
    {
        "id": "cat_pilot_credit",
        "intent": "14-Day Pilot Credit",
        "tags": "pilot trial 999 19 credit upgrade refund risk free guarantee 14 day",
        "answer": "Start with the 14-day Live Pilot Trial for ₹999 ($19). 100% of your pilot fee is automatically credited toward your chosen tier when you upgrade—plus we back it with a risk-free pilot guarantee.",
    },
    {
        "id": "cat_themes",
        "intent": "4-Palette Luxury Themes",
        "tags": "theme dark mode light mode palette daylight alabaster midnight indigo obsidian mint forest gold",
        "answer": "{brand} includes 4 precision-crafted themes using our 60/25/10/5 color system: Daylight Alabaster (default), Midnight Indigo, Obsidian & Mint, and Forest Night & Gold—switchable anytime from the top header.",
    },
    {
        "id": "cat_security_poaching",
        "intent": "Anti-Poaching & Data Masking",
        "tags": "anti poaching phone masking export lock junior rep steal data leak dlp security",
        "answer": "{brand} Aegis™ protects client lists with role-based PII masking (+91 98XXX XX412 for non-owners), audited unmask logs, bulk-export DLP blocks, and tenant-isolated SQLite WAL/PostgreSQL storage.",
    },
    {
        "id": "cat_compliance",
        "intent": "DPDP, GDPR & TRAI Compliance",
        "tags": "dpdp 2023 gdpr trai dnd can spam consent opt out stop suppression legal",
        "answer": "Compliance is built into every message: {brand} enforces DPDP Act 2023, GDPR, TRAI DND quiet hours, and CAN-SPAM, honoring instant 'STOP' opt-out suppression across WhatsApp and email.",
    },
    {
        "id": "cat_migration",
        "intent": "2-Minute Spreadsheet Migration",
        "tags": "migrate import csv excel spreadsheet deduplicate clean data bridge old crm",
        "answer": "{brand} Bridge™ cleans, normalizes, and deduplicates messy CSV/Excel exports in under 2 minutes—mapping phone numbers, deal values, and stages straight into your locked workspace.",
    },
    {
        "id": "cat_b2b_outreach",
        "intent": "Dignified B2B Discovery (Scout™)",
        "tags": "b2b outreach cold email discovery icp 85 cooldown 90 day spam waterfall",
        "answer": "{brand} Scout™ filters for high-intent B2B buyers (ICP >= 85), runs a 4-stage waterfall + Website X-Ray audit, and enforces a dignified 3-touch maximum with a strict 90-day cool-down.",
    },
    {
        "id": "cat_olap_bi",
        "intent": "Open-Source OLAP & CEO Digest",
        "tags": "power bi olap pivot sql sqlglot chart analytics weekly digest monday pdf report",
        "answer": "{brand} Analyst™ runs read-only sqlglot AST-validated NL-to-SQL queries with interactive OLAP pivots, while Pulse™ emails a Boardroom CEO Weekly Digest PDF every Monday at 8:00 AM.",
    },
    {
        "id": "cat_csat_retain",
        "intent": "Day-10 CSAT & Retention",
        "tags": "csat feedback rating retain churn renewal emi post sale escalation ashwin",
        "answer": "{brand} Retain™ runs 2-hour post-sale check-ins, Day-10 CSAT surveys (escalating any <=3★ score immediately to Founder Ashwin G), and automated EMI/renewal reminders.",
    },
    {
        "id": "cat_integrations_api",
        "intent": "API Keys, HMAC Webhooks & SSO",
        "tags": "api key prf_live webhook hmac sso saml oidc magic link whatsapp razorpay stripe",
        "answer": "Under Integrations & Settings, you can issue scoped prf_live_... API keys, configure HMAC-SHA256 outbound webhooks, enable OIDC/SAML SSO + magic-link login, and monitor 48-hour token health.",
    },
    {
        "id": "cat_deployment",
        "intent": "Permanent Cloud & Low-Disk Deployment",
        "tags": "deploy docker hugging face render vps caddy https custom domain sqlite wal",
        "answer": "{brand} ships as a single-container multi-stage Docker kit (<1.5 GB footprint) ready for Hugging Face Spaces (port 7860), Render (render.yaml), or Ubuntu VPS behind Caddy automatic HTTPS.",
    },
    {
        "id": "cat_languages",
        "intent": "10-Language Concierge Scripts",
        "tags": "languages hindi tamil malayalam telugu kannada arabic spanish french german english multilingual",
        "answer": "{brand} Morph™ & Concierge™ automatically generate localized buyer scripts in 10 languages: English, Tamil, Hindi, Malayalam, Telugu, Kannada, Arabic, Spanish, French, and German.",
    },
    {
        "id": "cat_whatsapp_qr",
        "intent": "Instant QR Pamphlets & Flyers",
        "tags": "qr code flyer pamphlet brochure pdf png whatsapp scan studio offer",
        "answer": "{brand} Studio™ renders high-DPI print PDF and WhatsApp-ready PNG QR flyers in under 1 second using verified catalog pricing and direct booking links.",
    },
    {
        "id": "cat_sandbox_playbooks",
        "intent": "Isolated Sandbox & Compounding Playbooks",
        "tags": "sandbox staging test workflow playbook closed won learning isolate",
        "answer": "{brand} Sandbox™ lets you rehearse automation changes safely before going live and automatically compounds winning deal patterns into tenant-isolated playbooks on every Closed Won deal.",
    },
    {
        "id": "cat_refund_cancel",
        "intent": "Pilot Guarantee & Cancellation",
        "tags": "refund cancel cancellation credit back money guarantee pilot risk free",
        "answer": "Every {brand} 14-day Pilot includes a risk-free guarantee: cancel anytime within 14 days with zero lock-in, or upgrade and your entire pilot fee is 100% credited toward your chosen flat tier.",
    },
    {
        "id": "cat_whatsapp_api",
        "intent": "WhatsApp Business & Omnichannel",
        "tags": "whatsapp api meta waba green tick business inbox email webchat qr",
        "answer": "{brand} Concierge™ connects seamlessly with WhatsApp Business, Webchat, Email, and dynamic QR flyers to respond to inbound prospects in <2s using verified catalog pricing and 10-language scripts.",
    },
    {
        "id": "cat_multibranch",
        "intent": "Multi-Branch & Franchise Control",
        "tags": "branch multi branch franchise multiple location store showroom outlet territory",
        "answer": "{brand} manages single storefronts up to multi-branch franchises inside one unified Command Centre—supporting branch-level lead routing, SLA timers, and localized GST/VAT invoices.",
    },
    {
        "id": "cat_mobile_responsive",
        "intent": "Mobile, Tablet & Executive Portability",
        "tags": "mobile phone android iphone ios tablet ipad responsive app on the go",
        "answer": "{brand} is engineered mobile-first across phones, tablets, and desktops with sticky quick actions, 1-click Focus Approvals, and sub-second KPI dashboards anywhere you work.",
    },
    {
        "id": "cat_rbac_roles",
        "intent": "Role-Based Access & Poaching Protection",
        "tags": "role permission rbac admin manager agent rep access control sso oidc saml",
        "answer": "{brand} Aegis™ enforces fine-grained role permissions (Workspace Owner, Branch Head, Manager, Sales Rep), OIDC/SAML SSO, scoped API keys (`{prefix}`), masked phone numbers, and bulk-export locks.",
    },
    {
        "id": "cat_custom_domain",
        "intent": "Custom Domain & White-Label Brand",
        "tags": "custom domain com website url cname ssl https branding logo config",
        "answer": "You can connect your own `.com` domain in 3 steps via DNS CNAME and customize brand colors, logo SVG, and `{prefix}` invoice prefixes centrally in Settings.",
    },
    {
        "id": "cat_bant_scoring",
        "intent": "BANT Qualification & Lead Scoring",
        "tags": "bant score scoring budget authority need timeline qualify hot warm cold",
        "answer": "{brand} automatically scores inbound leads from 0–100 across Budget, Authority, Need, and Timeline (e.g., 85+ ICP priority routing), surfacing Dotted-Underline Evidence Receipts for every score.",
    },
    {
        "id": "cat_deal_decay",
        "intent": "Deal Decay & SLA Stalled Alerts",
        "tags": "rot rotting stalled decay sla timeout idle deal alert command revive",
        "answer": "{brand} Command™ monitors stage-level SLA thresholds continuously, flagging idle or rotting deals early and triggering one-click revival playbooks before pipeline revenue leaks.",
    },
    {
        "id": "cat_team_limits",
        "intent": "Flat Tier Team Seat Caps",
        "tags": "users seats team limit how many starter growth scale ultra pro",
        "answer": "All {brand} plans use Flat Tier Pricing — No Per-User Tax: Basic Starter supports 3 users, Growth supports 8 users, Scale Pro supports 20 users, and Ultra Pro unlocks Unlimited Users.",
    },
    {
        "id": "cat_open_weights_llm",
        "intent": "Open-Weights AI Routing & Zero Hallucination",
        "tags": "llm ai model llama qwen groq open weights fallback latency accuracy speed",
        "answer": "{brand} routes complex reasoning across tiered open-weights models (Llama-3.3-70B-Instruct and Qwen2.5-72B-Instruct) backed by deterministic catalog guardrails so quoted prices never hallucinate.",
    },
    {
        "id": "cat_onboarding_time",
        "intent": "60-Second Sector Setup",
        "tags": "how long setup time onboard configure fast quick start 60 seconds migrate",
        "answer": "{brand} Morph™ builds your industry pipeline, tracked fields, and 10-language sales scripts in 60 seconds, while Bridge™ cleans and migrates existing spreadsheets in under 2 minutes.",
    },
    {
        "id": "cat_human_takeover",
        "intent": "2-Hour Human Takeover & Escalation",
        "tags": "human takeover pause bot agent chat agent escalate manager support",
        "answer": "Click Takeover in Conversations at any time to enforce a strict 2-Hour Human Takeover lock—instantly pausing AI auto-replies while your team handles delicate negotiations directly.",
    },
    {
        "id": "cat_invoices_tax",
        "intent": "GST/VAT Invoices & Accounting Sync",
        "tags": "invoice gst vat tax tally quickbooks xero razorpay stripe upi billing",
        "answer": "{brand} Ledger™ generates HITL-approved `{prefix}` GST/VAT quotes and invoices, reconciles UPI/Razorpay and Stripe payments, and exports clean ledger entries to Tally, QuickBooks, and Xero.",
    },
    {
        "id": "cat_analytics_olap",
        "intent": "NL-to-SQL & Boardroom Reports",
        "tags": "analytics bi sql olap report dashboard pdf export chart pivot forecast",
        "answer": "{brand} Analyst™ translates plain-English questions into AST-validated read-only SELECT queries with strict tenant isolation, live pivot charts, and one-click Monday 8:00 AM CEO Boardroom Digest PDFs.",
    },
    {
        "id": "cat_csat_retention",
        "intent": "Post-Sale Check-Ins & Day-10 CSAT",
        "tags": "retain churn csat survey review onboarding check in emi renewal feedback",
        "answer": "{brand} Retain™ automates 2-hour post-sale check-ins, EMI/renewal reminders, and Day-10 CSAT surveys—escalating any score <=3 stars directly to your Workspace Owner & Branch Head.",
    },
    {
        "id": "cat_poaching_dlp",
        "intent": "Anti-Poaching & Data Leakage Defense",
        "tags": "poach poaching steal stealing export csv phone mask masking dlp rep employee leaving lock",
        "answer": "{brand} Aegis™ blocks database poaching automatically by masking phone numbers (+91 98XXX XX412) for junior reps, disabling bulk CSV exports, and logging audit trails on every CRM query.",
    },
    {
        "id": "cat_hitl_approval",
        "intent": "Human-in-the-Loop Billing & Broadcast Guard",
        "tags": "approval hitl approve pending review invoice draft broadcast campaign safeguard human check",
        "answer": "Every {brand} `{prefix}` invoice and outbound broadcast enters `PENDING_APPROVAL` first so an owner or manager moves it through `APPROVED` -> `SENT`, preventing accidental billing or spam.",
    },
    {
        "id": "cat_live_sandbox",
        "intent": "Free Live Sandbox & 14-Day Pilot",
        "tags": "sandbox free try demo no payment test workspace explore risk free pilot upgrade credit",
        "answer": "Visitors can explore the pre-seeded ₹39,10,000 demo immediately via `/sandbox/` with zero card required, or launch a 14-Day Live Pilot (`₹999 / $19`) that credits 100% toward any flat tier.",
    },
    {
        "id": "cat_multi_currency",
        "intent": "Multi-Currency Global Sync",
        "tags": "currency inr usd eur gbp aed rupee dollar euro pound dirham switch global",
        "answer": "{brand} syncs `INR ₹`, `USD $`, `EUR €`, `GBP £`, and `AED` dynamically across every tier card, ROI Leakage Calculator slider, Pilot Guarantee badge, and `{prefix}` client quote.",
    },
    {
        "id": "cat_weekly_digest",
        "intent": "Monday CEO Weekly Digest & Focus Alerts",
        "tags": "monday digest executive summary ceo pdf report pulse alert focus briefing",
        "answer": "{brand} Pulse™ generates Monday 8:00 AM CEO Boardroom Digest PDFs alongside 1-click Focus Approval cards so leadership spots revenue risks and stalled quotes in seconds.",
    },
    {
        "id": "cat_qr_flyer",
        "intent": "Print & WhatsApp QR Studio",
        "tags": "qr code flyer pamphlet poster print png pdf brochure marketing studio scan",
        "answer": "{brand} Studio™ generates verified-pricing WhatsApp PNG and print-ready PDF QR flyers in under 1 second so walk-in buyers scan and enter your instant Concierge™ funnel.",
    },
    {
        "id": "cat_scout_outreach",
        "intent": "ICP >= 85 Discovery & Website X-Ray",
        "tags": "scout prospect discovery website xray gap cold email outreach 90 day cooldown",
        "answer": "{brand} Scout™ finds `ICP >= 85` buyers via 4-stage enrichment, audits prospect websites with X-Ray gap scoring, and sends dignified 3-touch outreach with a 90-day anti-spam cool-down.",
    },
    {
        "id": "cat_deploy_https",
        "intent": "Production Docker, HTTPS & Speed",
        "tags": "deploy production docker huggingface render https ssl fast performance latency sqlite",
        "answer": "{brand} ships as a single-container Docker image ready for Hugging Face Spaces (`7860`) and Render (`render.yaml`) with sub-20ms OLAP queries, GZip compression, and 90-day encrypted backups.",
    },
    {
        "id": "cat_competitor_switch",
        "intent": "Replacing Spreadsheets & Legacy Tools",
        "tags": "why switch better spreadsheet excel legacy per seat comparison advantage",
        "answer": "Instead of cobbling together Manual Spreadsheets & Fragmented Tools or paying Legacy Per-Seat Software penalties, {brand} unifies 12 autonomous engines in one flat-priced system with 18–32% stalled-deal recovery.",
    },
]


_CORPUS_STOPWORDS = {
    "the", "and", "for", "with", "can", "get", "you", "your", "have", "does", "do",
    "is", "are", "was", "were", "how", "what", "why", "when", "where", "which", "who",
    "tell", "me", "about", "this", "that", "there", "their", "from", "into", "will",
    "would", "could", "should", "any", "all", "our", "we", "use", "using", "my", "an",
    "in", "on", "to", "of", "by", "or", "if", "at", "be", "it", "as", "so", "up",
}


def _tokenize(text: str) -> List[str]:
    words = [w for w in re.findall(r"[a-z0-9]{2,}", (text or "").lower()) if w not in _CORPUS_STOPWORDS]
    bigrams = [f"{words[i]}_{words[i+1]}" for i in range(len(words) - 1)]
    return words + bigrams


class _TFIDFRetriever:
    def __init__(self, entries: List[Dict[str, str]]) -> None:
        self.entries = entries
        self.doc_tfs: List[Counter[str]] = []
        df: Counter[str] = Counter()
        for e in entries:
            # Weight curated intent & topic tags 2x so single-keyword user questions match reliably
            tokens = _tokenize(f"{e['intent']} {e['tags']} {e['tags']} {e['answer']}")
            tf = Counter(tokens)
            self.doc_tfs.append(tf)
            for term in tf:
                df[term] += 1
        n_docs = max(len(entries), 1)
        self.idf: Dict[str, float] = {
            term: math.log((n_docs + 1) / (count + 1)) + 1.0 for term, count in df.items()
        }
        self.doc_norms: List[float] = []
        for tf in self.doc_tfs:
            norm = math.sqrt(sum((cnt * self.idf.get(t, 1.0)) ** 2 for t, cnt in tf.items()))
            self.doc_norms.append(norm or 1.0)

    def query(self, text: str, min_score: float = 0.20) -> Optional[Tuple[Dict[str, str], float]]:
        q_tokens = _tokenize(text)
        if not q_tokens:
            return None
        q_tf = Counter(q_tokens)
        q_norm = math.sqrt(sum((cnt * self.idf.get(t, 1.0)) ** 2 for t, cnt in q_tf.items())) or 1.0

        best_idx = -1
        best_score = 0.0
        for idx, d_tf in enumerate(self.doc_tfs):
            dot = 0.0
            for term, q_cnt in q_tf.items():
                if term in d_tf:
                    w = self.idf.get(term, 1.0)
                    dot += (q_cnt * w) * (d_tf[term] * w)
            score = dot / (q_norm * self.doc_norms[idx])
            if score > best_score:
                best_score = score
                best_idx = idx

        if best_idx >= 0 and best_score >= min_score:
            return self.entries[best_idx], best_score
        return None


from .nlp_normalizer import autocorrect_query

_RETRIEVER = _TFIDFRetriever(CORPUS_ENTRIES)


def retrieve_best_knowledge(query: str, brand_name: str, invoice_prefix: str) -> Optional[Tuple[str, str, float]]:
    """Returns (formatted_answer, intent_label, confidence_score) when TF-IDF similarity passes threshold."""
    corrected, _ = autocorrect_query(query or "")
    hit = _RETRIEVER.query(corrected, min_score=0.12)
    if not hit:
        return None
    entry, score = hit
    formatted = entry["answer"].replace("{brand}", brand_name).replace("{prefix}", invoice_prefix)
    return formatted, entry["intent"], round(min(0.99, 0.72 + score * 0.4), 2)


def retrieve_compound_knowledge(
    query: str, brand_name: str, invoice_prefix: str, top_k: int = 2
) -> Optional[Tuple[str, str, float]]:
    """Synthesizes top 1-2 distinct verified domain entries when a question spans multiple executive topics."""
    corrected, _ = autocorrect_query(query or "")
    q_tokens = _tokenize(corrected)
    if not q_tokens:
        return None
    q_tf = Counter(q_tokens)
    q_norm = math.sqrt(sum((cnt * _RETRIEVER.idf.get(t, 1.0)) ** 2 for t, cnt in q_tf.items())) or 1.0

    scored: List[Tuple[float, int, Dict[str, str]]] = []
    for idx, d_tf in enumerate(_RETRIEVER.doc_tfs):
        dot = sum((q_cnt * _RETRIEVER.idf.get(term, 1.0)) * (d_tf[term] * _RETRIEVER.idf.get(term, 1.0)) for term, q_cnt in q_tf.items() if term in d_tf)
        score = dot / (q_norm * _RETRIEVER.doc_norms[idx])
        if score >= 0.12:
            scored.append((score, idx, _RETRIEVER.entries[idx]))

    if not scored:
        return None
    scored.sort(key=lambda pair: pair[0], reverse=True)
    top_score, top_idx, top_entry = scored[0]
    first_ans = top_entry["answer"].replace("{brand}", brand_name).replace("{prefix}", invoice_prefix)

    # Residual matching: look for a distinct second entry answering uncovered parts of the question
    if top_k >= 2:
        top_terms = set(_RETRIEVER.doc_tfs[top_idx].keys())
        residual_tokens = [t for t in q_tokens if t not in top_terms and "_" not in t and t in _RETRIEVER.idf]
        if residual_tokens:
            res_tf = Counter(residual_tokens)
            res_norm = math.sqrt(sum((cnt * _RETRIEVER.idf.get(t, 1.0)) ** 2 for t, cnt in res_tf.items())) or 1.0
            best_res = (0.0, None)
            for idx, d_tf in enumerate(_RETRIEVER.doc_tfs):
                if idx == top_idx:
                    continue
                dot = sum((q_cnt * _RETRIEVER.idf.get(term, 1.0)) * (d_tf[term] * _RETRIEVER.idf.get(term, 1.0)) for term, q_cnt in res_tf.items() if term in d_tf)
                r_score = dot / (res_norm * _RETRIEVER.doc_norms[idx])
                if r_score > best_res[0]:
                    best_res = (r_score, _RETRIEVER.entries[idx])
            if best_res[1] is not None and best_res[0] >= 0.11:
                second_ans = best_res[1]["answer"].replace("{brand}", brand_name).replace("{prefix}", invoice_prefix)
                combined = f"{first_ans} {second_ans}"
                intent = f"{top_entry['intent']} + {best_res[1]['intent']}"
                return combined.strip(), intent, round(min(0.99, 0.72 + top_score * 0.4), 2)

    return first_ans, top_entry["intent"], round(min(0.99, 0.72 + top_score * 0.4), 2)
