# FEATURE_REALITY_MATRIX.md — Profibuis Phase 0 Audit

**Audit date:** 2026-12-28  
**Classification legend:**
- `REAL_AND_TESTED` — Implemented with real backend persistence AND test run passed in this session. *(Note: no tests could be run in this session due to missing local `.venv` / `node_modules`, so items with existing test files are honestly marked `REAL_BUT_UNTESTED`.)*
- `REAL_BUT_UNTESTED` — Real backend/DB logic verified by source inspection, but automated tests were **not** executed in this session (`UNVERIFIED`).
- `MOCKED` — Simulated/deterministic output or client-only state presented as completed execution.
- `PLACEHOLDER` — Stubbed URL, config, or incomplete integration.
- `BROKEN` — Verified defect that breaks build, security, or core behavior.

---

| Area / Feature | Classification | Location(s) | Notes & Required Action |
| --- | --- | --- | --- |
| FastAPI health endpoint (`/health`) | `REAL_BUT_UNTESTED` | `backend/app/main.py:98-108` | Returns static liveness JSON (`status`, `runtime_mode`, `environment`); lacks DB readiness probe. |
| FastAPI auth (login/refresh/logout/me) | `REAL_BUT_UNTESTED` | `backend/app/routers/core.py:242-343`, `security.py` | PBKDF2-SHA256 + HS256 JWT; has fail-open default claims (`SEC-06`) and `localStorage` usage (`SEC-08`). |
| TOTP 2FA & 10 recovery codes | `NOT IMPLEMENTED` / `PLACEHOLDER` | Not found in inspected `core.py`/`security.py` | Listed in `AGENTS.md`, not verified implemented in inspected FastAPI auth flow. |
| FastAPI leads CRUD + FTS5 + audit history | `REAL_BUT_UNTESTED` | `backend/app/routers/crm.py:156-420`, `db.py` | Real SQLite WAL + FTS5 persistence with `workspace_id` filtering and `lead_audit_history`. |
| FastAPI companies, tasks, workflows, HITL queue | `REAL_BUT_UNTESTED` | `backend/app/routers/business_os.py`, `enterprise.py` | Real SQLite CRUD and approval state transitions (`PENDING_APPROVAL -> APPROVED -> SENT`). |
| Flutter Web Supabase auth & leads/opps/workflows | `REAL_BUT_UNTESTED` | `flutter_web/lib/core/services/profibuis_service.dart` | Real Supabase client calls, **but** no `.sql` schema/RLS in Git; some updates omit `organization_id` filter. |
| Flutter Web `triggerAgentExecution()` | `MOCKED` | `flutter_web/lib/core/services/profibuis_service.dart:69-91` | Inserts `status: 'completed'` and `verified: true` directly from browser — **no agent actually runs**. |
| `LiteLLMModel` multi-provider router | `REAL_BUT_UNTESTED` | `backend/app/llm_router.py` | Real `litellm.completion` adapter + circuit breaker + deterministic fallback. Falls back silently to rule engine when no keys are configured. |
| `SectorMorphAgent` / `AutoMCPOrchestratorAgent` / `DigitalTwinAgent` / `AutonomousMarketingSwarm` | `MOCKED` / Deterministic rule-based | `backend/app/agents/registry.py` | Deterministic heuristics / rule engine + optional LLM formatting; Digital Twin ROI explicitly carries an illustrative simulation disclaimer. |
| `QualifiedClientGrowthSwarm` B2B waterfall | `REAL_BUT_UNTESTED` | `backend/app/services/growth_cadence.py`, `registry.py` | Persists prospects/suppressions in SQLite; requires deeper Phase 6 audit for live external scraping vs seeded data. |
| Billing checkout URL generation | `PLACEHOLDER` | `backend/app/services/billing.py:112-114` | Fabricates `https://checkout.{domain}/...` URL instead of calling Razorpay/Stripe/Dodo APIs. |
| Billing invoice completion endpoint | `BROKEN` (Security) | `backend/app/routers/core.py:874-888` | Any authenticated tenant user can mark their own invoice `paid` and upgrade tier without payment proof. |
| Payment webhook verification | `BROKEN` (Security) | `backend/app/routers/core.py:891-904` | Falls back to `jwt_secret`; no event ID deduplication or amount/currency/event validation. |
| Durable background job engine | `NOT IMPLEMENTED` | Missing from `db.py` | No `jobs` table, lease/lock, retry backoff, dead-letter queue, or process-kill recovery. |
| Legal pages (Next.js `/terms`, `/privacy`, `/refunds`) | `REAL_BUT_UNTESTED` | `frontend/src/app/{terms,privacy,refunds}/page.tsx` | Created and linked in both footers (commit `43b9f67`); build `UNVERIFIED` locally (no `node_modules`). |
| Next.js `frontend/` build | `UNVERIFIED` | `frontend/` | `node_modules` missing locally; compiled only inside Docker (build not yet executed). |
| Flutter Web `flutter_web/` build & tests | `UNVERIFIED` | `flutter_web/` | Not executed in this session. |
| Backend `pytest` suite | `UNVERIFIED` | `backend/tests/` | Not executed (`C:\Python314\python.exe` lacks `pytest`, no `.venv`). |
| Root `Dockerfile` (Next.js + FastAPI) | `REAL_BUT_UNTESTED` | `Dockerfile` | Fixed in commit `43b9f67` (multi-stage build, removed broken `scripts/` and `flutter_web/build/web` copies); Docker build not yet executed. |
| `deploy/setup_vps.sh` | `REAL_BUT_UNTESTED` | `deploy/setup_vps.sh` | Cron path fixed in commit `43b9f67`; not executed on a live Ubuntu VPS. |
| `DEPLOY_GOOGLE.md`, `app.yaml`, `firebase.json` | `BROKEN` (Stale) | Repo root | Reference deleted static HTML files (`index.html`, `platform.html`, etc.). |
| `render.yaml` | `BROKEN` (Cost constraint) | `render.yaml:5-12` | Requests **paid** `starter` compute and **paid** `1 GB` disk; references unused `SUPABASE_*` vars. |
| CI/CD & automated security scanning | `NOT IMPLEMENTED` | `.github/` | No GitHub Actions workflows exist. |
| Backup & restore drill | `UNVERIFIED` | `backend/scripts/backup_and_watchdog.py` | Script exists; no restore drill evidence recorded. |
