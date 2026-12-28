# AGENTS.md — Profibuis Autonomous Agentic CRM Engineering & Brand Guidelines

## 1. Non-Negotiable Product Identity
- **Product Name**: `Profibuis` (never revert to `VALUEOS`).
- **Category**: `Universal Sector-Adaptive Autonomous Agentic CRM` (AI CRM / Business Operating System).
- **Official Positioning**: *"Profibuis: the AI CRM that moves your business forward."*
- **Founding Legacy**: Ashwin G (Founder, Chairman & CEO) and Karthick V (Co-Founder, Executive Director & Managerial HR).
- **Core Methodology**: `DISCOVER -> BASELINE -> PRIORITISE -> IMPLEMENT -> VERIFY` via `Opportunity Case` objects and `AI Auto-MCP` orchestration.

## 2. Brand-Safe & Honesty Policy (CRITICAL)
- **NEVER** mention third-party CRM competitor brand names anywhere in public copy, UI comparison tables, brochures, code comments exposed to UI, or outbound messages from `AutonomousMarketingSwarm` / `QualifiedClientGrowthSwarm`.
- Contrast Profibuis exclusively against **"Legacy Per-Seat CRMs"** and **"Manual Spreadsheets & Fragmented Tools"**.
- `SecurityShieldAgent` enforces automated output scanning (`assert_brand_safe()`) to block competitor brand names before any outbound message or brochure is emitted.
- **No Unproven Claims**: Never publish fake numbers, ratings (`4.9/5`), customer counts (`10,000+ businesses`), avatar faces, `Used Globally`, `Bank-Grade Security`, or `0% hallucination`. Use verifiable product facts only (16 modules, flat pricing, human approval before invoices are sent).
- Every button must work or be clearly marked `"Coming soon"`.

## 3. Canonical AI Agents / Swarms & 16 Modules
1. `SectorMorphAgent` — 60s industry adaptation, custom fields, pipeline stages, BANT rules, 10-language scripts.
2. `AutoMCPOrchestratorAgent` — Context-aware AI Auto-MCP server detection & least-privilege mounting.
3. `LeadQualifierSwarm` — Sub-2s 24/7 lead qualification, BANT scoring, booking links, voice-note summarization.
4. `PipelineAutopilotSwarm` — Rotting deal decay, SLA reassignment, 48h follow-ups, 2-hour Human Takeover (`H`).
5. `OpportunityEvidenceAgent` — Dotted-underline evidence receipts, baseline vs. verified outcomes.
6. `DigitalTwinAgent` — Business Digital Twin, margin/leakage diagnostics, 3-slider ROI simulation.
7. `AutonomousMarketingSwarm` — QR Pamphlet Studio, PDF/PNG brochure generation, brand-safe messaging.
8. `QualifiedClientGrowthSwarm` — 4-stage B2B waterfall finder, `ICP >= 85/100` verified observation, 3-touch max + 90-day cool-down.
9. `ClientOpsSwarm` — 2-minute CSV migration, plain-English Manager Copilot, Visual Workflow Studio.
10. `BillingAgent` — Global 5-tier fixed pricing (`INR/USD/EUR/GBP/AED`), Razorpay/UPI & Stripe, GST/VAT PDFs, Tally/QuickBooks/Xero export, 3-day grace guard.
11. `SecurityShieldAgent` — Anti-poaching data masking, DPDP 2023 / TRAI DND / GDPR / CAN-SPAM natural-language opt-out suppression, zero-negotiation fixed-price enforcement.
12. `TeriAssistant` — Multilingual RAG & operational copilot.

**16 Modules**: Command Centre, AI Autopilot, Lead Discovery, Lead Intelligence, Leads & Contacts, Companies, Sales Pipeline, Opportunities, Conversations, Campaigns & QR, Workflow Studio, 12 AI Agents, Tasks & Calendar, Business Intelligence, Analytics & Reports, Integrations & Settings.

## 4. Design System & Frontend Architecture
- **Theme**: Deep navy (`#07081F`) primary background, `#11143A` elevated glass surface, `rgba(255, 255, 255, 0.10)` 1px borders, violet-to-cyan gradients (`#6D28D9` -> `#D946EF` -> `#3B82F6` -> `#22D3EE`), soft ambient glow, with a **dark and light mode toggle**.
- **Typography**: `Plus Jakarta Sans`, large bold headlines (`#F8FAFC` text, `#A5ADCB` muted).
- **Shape & Motion**: `16px` card corners, pill buttons, floating glass navbar, smooth hover lift and scroll fade-up animations (respecting `prefers-reduced-motion`).
- **Responsive & Accessible**: Mobile-first at `380px`, WCAG AA contrast, installable PWA, Lighthouse 90+.
- **Single-Domain Layout**: One `.com` / FastAPI origin serves marketing site (`/`, `/pricing`, `/about`, `/security`, `/privacy`, `/terms`, `/cookies`, `/refunds`), auth (`/signup`, `/login`, `/forgot`, `/verify`), client dashboard (`/dashboard`, `/dashboard/security`, `/dashboard/files`, `/dashboard/tickets`), admin panel (`/admin`), and API (`/api/v1/...`).

## 5. Security & Backend Constraints
- **Deny by Default**: Every API route requires authentication unless explicitly public. Never fall back to `ws_demo` or a default user when credentials are missing.
- **Zero-Trust Auth**: Argon2id passwords, server-side sessions (`HttpOnly`, `Secure`, `SameSite=Lax`, `__Host-` in production), CSRF protection, TOTP 2FA + 10 recovery codes (mandatory for ADMIN), rate limits, 15-min lockout after 5 failures.
- **No Secrets in Code/Logs/Git**: Refuse default secrets and default admin passwords when `ENV=production`.
- **₹0 CapEx & `<1.5 GB` Total Disk Footprint**: Use `LiteLLMModel` 5-provider free cloud circuit breaker (`Groq -> Google AI Studio -> Cerebras -> OpenRouter :free -> Local Ollama optional`).
- **Dual Runtime**: `RUNTIME_MODE=native_lite` (FastAPI + SQLite WAL/FTS5 + Next.js static export) and `RUNTIME_MODE=docker_slim`.

## 6. Development & Verification Commands
- Backend tests: `python -m pytest -q` — must pass 100%.
- Frontend build: `npm run build` inside `frontend/` (Next.js static export to `frontend/out`).
- Run local server: `uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`
- Demo tunnel: `python scripts/start_demo_tunnel.py`
