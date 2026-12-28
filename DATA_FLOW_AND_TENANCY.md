# DATA_FLOW_AND_TENANCY.md — Profibuis Phase 0 Audit

**Audit date:** 2026-12-28  
**Mode:** Read-only (no source files edited during Phase 0)

---

## 1. Data Stores Found

### A. FastAPI Backend — SQLite WAL + FTS5 (`backend/app/db.py`)
Default path: `data/valueos.db` (dev) or `/app/data/profibuis.db` (Docker). Local database file `data/valueos.db` exists on disk (gitignored).

**Tables verified (`CREATE TABLE` / `CREATE VIRTUAL TABLE`):**
- `workspaces`, `users`, `security_quarantine`
- `leads`, `leads_fts` (FTS5 virtual table), `lead_messages`, `lead_audit_history` (in `crm.py:69`)
- `opportunity_cases`, `agent_xray_logs`
- `outreach_prospects`, `suppression_list`
- `billing_invoices`, `hitl_approval_queue`
- `workflows`, `booking_links`, `pilot_requests`
- `companies`, `tasks`, `autopilot_objectives`, `integrations`
- `csat_feedback`, `tenant_playbooks`, `api_keys`, `outbound_webhooks`
- `sso_configs`, `magic_links`, `token_watchdog`, `teri_learning_memory`

**Missing tables required by Blueprint:**
- No durable `jobs` table (lease, `attempt_count`, `next_attempt_at`, `lease_until`, `idempotency_key`, dead-letter state).
- No `webhook_events` / idempotency deduplication table for inbound payment or WhatsApp webhooks.
- No `subscription` state-machine table (`trial/test`, `active`, `past_due`, `cancelled`, `expired`, `suspended`).
- No `idempotency_keys` table for mutation endpoints.

### B. Flutter Web — Supabase (`flutter_web/lib/core/services/profibuis_service.dart`)
Hardcoded default Supabase project URL in `flutter_web/lib/core/config/app_config.dart:4-12` (project ref `yqwfcbsybmcrqorqxwvd`).

**Tables & bucket referenced directly from client Dart code:**
- `organization_memberships`, `workspaces`, `agents`, `agent_executions`, `leads`, `opportunities`, `workflows`, `demo_leads`
- Storage bucket: `profibuis-uploads`

**Critical gap:** **Zero `.sql` migration files or Row Level Security (RLS) definitions exist in this repository.** Remote RLS enforcement cannot be verified from Git (`UNVERIFIED`).

---

## 2. Authentication & Session Flow

### FastAPI Flow (`backend/app/routers/core.py`, `backend/app/security.py`)
1. `POST /api/v1/auth/login` verifies password via **PBKDF2-HMAC-SHA256 (160,000 iterations)** (not Argon2id as stated in `AGENTS.md`).
2. Issues HS256 JWT access token (default 900s) + refresh token (default 604800s).
3. `resolve_user_from_auth()` (`core.py:78-114`) accepts:
   - `Authorization: Bearer prf_live_...` (scoped API key checked via `verify_scoped_api_key`), OR
   - `Authorization: Bearer <jwt>` or cookie `valueos_access`.
4. **Next.js client caveat:** `frontend/src/lib/api.ts:18` reads `window.localStorage.getItem('valueos_token')` and attaches it as a Bearer header — storing auth tokens in `localStorage` exposes them to any XSS script.
5. Missing auth features vs `AGENTS.md`: no TOTP 2FA / recovery codes implementation verified, and no persistent login lockout counter (only IP-level rate limit of 20/min on `/api/v1/auth/login`).

### Flutter Flow (`flutter_web/lib/core/services/profibuis_service.dart`)
- Uses `Supabase.instance.client.auth` (`signInWithPassword`, `signUp`, `resetPasswordForEmail`, `signOut`).
- Queries `organization_memberships` and `workspaces` directly from the browser using the publishable key.

---

## 3. Tenant Isolation Analysis

### FastAPI (Application-Layer Only — No DB RLS)
- Edge middleware (`middleware.py:80-93`) compares `X-Tenant-Id` header against JWT `workspace_id` and returns `403` on mismatch.
- `resolve_user_from_auth()` (`core.py:100-103`) checks `x_tenant_id != ws_id` and returns `403`.
- Most SQL queries include `WHERE workspace_id = ?` using `user["workspace_id"]`.
- **Gaps & risks:**
  1. `core.py:100` defaults missing JWT claim `workspace_id` to `"ws_demo"` (`payload.get("workspace_id", "ws_demo")`) — fail-open fallback!
  2. `core.py:105-108` defaults missing JWT claims `sub` → `"usr_ashwin"`, `role` → `"owner"`, `full_name` → `"Ashwin G"` — fail-open privilege escalation if a token ever omits `role`!
  3. `core.py:212-218` (`GET /api/v1/meta`) queries `ws_demo` counts publicly without auth.
  4. `core.py:244`, `core.py:417`, `core.py:1022` attribute public firewall events and pilot requests to hardcoded `"ws_demo"`.
  5. `complete_checkout_payment(inv_id)` (`billing.py:222-266`) when called from `payment_webhook` passes `workspace_id=None`, allowing lookup by `invoice_id` alone across tenants.
  6. `flutter_web/lib/core/services/profibuis_service.dart:141-147` (`updateLeadStage`, `updateLeadNotes`) and `181-186` (`approveOpportunity`) filter only by `.eq('id', ...)` without `.eq('organization_id', orgId)` — relies entirely on unverified remote Supabase RLS.

### Negative Tenant Tests Status
- `backend/tests/test_phase0_security.py`, `test_production_hardening.py`, and `test_valueos.py` exist in Git, **but could not be executed locally** (`pytest` not installed in `C:\Python314\python.exe` and no `.venv` found) → `UNVERIFIED`.
- No Supabase RLS negative tests exist in the repository (`NOT IMPLEMENTED`).

---

## 4. Data Flows Summary

```text
Next.js (frontend/)  ──► Bearer JWT / cookie ──► FastAPI (backend/app/) ──► SQLite WAL (data/valueos.db)
                                                        │
                                                        ├──► LiteLLM Router (Groq/Gemini/Cerebras/HF/OpenRouter/Fallback)
                                                        └──► BackgroundTasks (in-memory outbound webhooks)

Flutter Web (flutter_web/) ──► Supabase Auth/PostgREST/Storage (RLS UNVERIFIED — no .sql in repo)
                           └──► FastAPI public endpoints (/blueprint-preview, /custom-image, /billing/pricing)
```
