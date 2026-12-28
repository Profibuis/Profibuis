# ARCHITECTURE_AUDIT.md — Profibuis Phase 0 Read-Only Audit

**Audit date:** 2026-12-28  
**Mode:** Read-only (no source files edited during Phase 0)  
**Basis:** Direct source inspection of `c:\Users\karth\Downloads\Profibuis`. Items requiring runtime execution are marked `UNVERIFIED` because neither `.venv`, `frontend/node_modules`, nor a verified Flutter SDK test run were executed on this host.

---

## 1. Repository Topology (Dual Divergent Architecture)

This repository currently contains **two separate, parallel frontend stacks** backed by **two different persistence/auth models**:

| Layer | Path | Technology | Auth & Primary Data Store | Entry / Build Status |
| --- | --- | --- | --- | --- |
| **Web Frontend A (Flutter Web)** | `flutter_web/` | Flutter (Dart SDK `^3.14.3`), `supabase_flutter ^2.18.5`, `go_router ^18.2.0`, `http ^1.7.0` | **Supabase Auth + Supabase Postgres + Supabase Storage** (plus HTTP calls to FastAPI for blueprint preview, custom image, and pricing) | `flutter_web/pubspec.lock` exists (`VERIFIED`). `flutter_web/build/` is gitignored and **not** in Git. Flutter build/tests: `UNVERIFIED`. |
| **Web Frontend B (Next.js)** | `frontend/` | Next.js `^15.1.0`, React `^19.0.0`, TypeScript `^5.7.2`, `output: 'export'` | **FastAPI custom HS256 JWT** (`localStorage` key `valueos_token` in `frontend/src/lib/api.ts:18`) + FastAPI SQLite REST API | `frontend/package-lock.json` exists (`VERIFIED`). `node_modules` missing locally; build: `UNVERIFIED`. Legal pages (`/terms`, `/privacy`, `/refunds`) added in commit `43b9f67`. |
| **API Backend (FastAPI)** | `backend/app/` | Python `3.12`, FastAPI `>=0.115.0`, Uvicorn `>=0.32.0`, Pydantic `>=2.9.0`, `litellm >=1.52.0`, `sqlglot >=25.0.0` | **SQLite WAL + FTS5** (`data/valueos.db` default; `/app/data/profibuis.db` in Docker). Does **not** integrate Supabase Auth/Postgres. | No Python lockfile (duplicated unpinned `requirements.txt` and `backend/requirements.txt`). Local `.venv` missing; `pytest`: `UNVERIFIED`. |
| **Legacy static files** | Root `404.html`, `assets/`, `app.yaml`, `firebase.json`, `DEPLOY_GOOGLE.md` | Pure HTML/CSS/JS leftovers | None | Stale configs referencing deleted `index.html`, `platform.html`, `demo.html`, `strategy.html`, `about.html`. |

### Frontend Serving Precedence (`backend/app/main.py:113-124`)
FastAPI checks static assets in this exact order:
1. `flutter_web/build/web`
2. `frontend/out`
3. `backend/static`

- **Local discrepancy:** If `flutter_web/build/web` exists locally, FastAPI serves **Flutter Web**.
- **Container discrepancy:** `Dockerfile` (updated in commit `43b9f67`) compiles **Next.js (`frontend/out`)** into `backend/static`, so containerized deploys serve **Next.js**, not Flutter Web.

---

## 2. Backend Module & Route Map

Routers mounted in `backend/app/main.py:92-95`:
- `backend/app/routers/core.py` — Meta, Auth (login/refresh/logout/me/SSO/magic-link), Onboarding, Sector Morph, Sector Bot, Auto-MCP, Billing/Checkout/Webhook/Invoices/Exports, QR Pamphlets, Pilot Requests.
- `backend/app/routers/crm.py` — Workspace Summary, Leads CRUD/FTS/CSV Export/Stage/Audit, Regional Lead Webhook.
- `backend/app/routers/enterprise.py` — Copilot, Quarantine, Digital Twin ROI, Pipeline Rotting Sweep, Growth Discovery/Touch/Opt-Out/Suppressions, Marketing Draft, Security Audit, Workflows CRUD/Run, Booking Links, Staging Sandbox Toggle, Website X-Ray Audit.
- `backend/app/routers/business_os.py` — Brand Config, Companies, Tasks, Autopilot Objectives (create/approve/stop), Workflow Graph Studio, Integrations, Analytics, Backup trigger, Analyst NL-to-SQL/OLAP/PDF, Retain/CSAT, Playbooks, CEO Weekly Digest, Developer API Keys, Outbound Webhooks, Token Watchdog, Teri/Pip Chat/Execute/Feedback, HITL Queue (approve/send).

### Duplicate / Legacy Modules Identified
- `backend/core/brand.py` and `backend/app/core/brand.py` (duplicate brand config namespaces).
- `backend/app/services/pip_assistant.py` alongside `backend/app/services/teri_assistant.py` (`/pip/chat` and `/pip/execute` aliased to `/teri/chat` and `/teri/execute`).
- `requirements.txt` (root) and `backend/requirements.txt` (identical unpinned lists containing `pytest` in runtime deps).
- `flutter_web/lib/features/legal/legal_pages.dart` exists separately from Next.js `frontend/src/app/{terms,privacy,refunds}/page.tsx`.

---

## 3. Background Jobs & Runtime State

- **No durable jobs table or worker queue exists** in `backend/app/db.py`.
- Only in-process housekeeping runs (`_periodic_housekeeping()` in `backend/app/main.py:29-39`, pruning `semantic_cache` every 300s).
- Outbound webhooks (`dispatch_webhook_event`) use FastAPI `BackgroundTasks` (in-memory, lost on process crash/restart).
- Rate limiter (`SlidingWindowRateLimiter` in `backend/app/middleware.py`) and cache (`TTLCache` in `backend/app/db.py`) are single-process in-memory stores.

---

## 4. AI Gateway & Agent Inventory

- **Router:** `backend/app/llm_router.py` (`LiteLLMModel`) implements a circuit breaker across:
  1. Groq (`groq/llama-3.3-70b-versatile`, env `GROQ_API_KEY`)
  2. Google AI Studio (`gemini/gemini-2.0-flash`, env `GEMINI_API_KEY`)
  3. Cerebras (`cerebras/llama-3.3-70b`, env `CEREBRAS_API_KEY`)
  4. Hugging Face router (`openai/Qwen/Qwen2.5-72B-Instruct`, env `HF_API_TOKEN` / `HF_TOKEN`)
  5. OpenRouter (`openrouter/qwen/qwen-2.5-72b-instruct:free`, env `OPENROUTER_API_KEY`)
  6. Optional local Ollama (`ollama/qwen2.5:3b`, disabled unless `OLLAMA_ENABLED=true` or `OLLAMA_AUTO_PROBE=true`)
  7. Deterministic fallback (`GroundedRuleEngine (Zero-Cost Local)`).
- **Mismatch vs PDF Blueprint:** The blueprint targets evaluating **Qwen3-4B / Qwen3-8B / Qwen3-Embedding-0.6B / Qwen3-Reranker-0.6B** via local Ollama and DeepEval; the repo currently references **Qwen2.5 / Llama-3.3 / Gemini-2.0-flash** via cloud APIs and has no DeepEval/benchmark harness.
- **Registry:** `backend/app/agents/registry.py` defines deterministic rule-based + optional LLM-assisted classes (`SectorMorphAgent`, `AutoMCPOrchestratorAgent`, `LeadQualifierSwarm`, `PipelineAutopilotSwarm`, `OpportunityEvidenceAgent`, `DigitalTwinAgent`, `AutonomousMarketingSwarm`, `QualifiedClientGrowthSwarm`, `ClientOpsSwarm`, `BillingAgent`, plus remaining agents below line 800). Note: the registry docstring says `"all 11 VALUEOS Autonomous AI Agents"`, while marketing copy says `"12 AI Agents"`.

---

## 5. Key Assumptions vs. Actual Code

| PDF Assumption | Actual Repository Reality |
| --- | --- |
| Flutter + Supabase preferred direction | `flutter_web/` uses Supabase Auth/Postgres/Storage, **but zero `.sql` migration or RLS policy files exist in Git**. |
| FastAPI backend | Present and rich, **but coupled exclusively to SQLite** (`db.py`), not Supabase Postgres. |
| Single frontend entry point | **Both** `flutter_web/` and `frontend/` (Next.js) exist with overlapping routes and different backends. |
| Placeholder checkout / unsafe invoice completion | **CONFIRMED** (`backend/app/services/billing.py:112-114`, `222-266`; `backend/app/routers/core.py:874-888`). |
| Some agents simulated | **CONFIRMED** in Flutter (`flutter_web/lib/core/services/profibuis_service.dart:69-91` writes fake `completed`/`verified: true` rows directly from the browser). |
| Prior Render paid config | **CONFIRMED** (`render.yaml:5-12` requests paid `plan: starter` and paid `1 GB` disk). |
