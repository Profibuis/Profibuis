# SECURITY_FINDINGS.md — Profibuis Phase 0 Security Audit

**Audit date:** 2026-12-28  
**Mode:** Read-only (no source files edited during Phase 0)  
**Secret hygiene:** Secret values are **never** printed here — only variable names and file locations.

---

## 1. Findings by Severity

### CRITICAL

| ID | Finding | Location | Evidence & Risk |
| --- | --- | --- | --- |
| **SEC-01** | **Client-callable payment completion bypass** | `backend/app/routers/core.py:874-888`, `backend/app/services/billing.py:222-266` | `POST /api/v1/billing/checkout/{invoice_id}/complete` lets any authenticated workspace user call `complete_checkout_payment()`, marking their own invoice `paid`, upgrading `workspaces.tier_id`, and modifying `trial_credit_*` with **zero payment verification**. |
| **SEC-02** | **Fabricated placeholder checkout URL** | `backend/app/services/billing.py:112-114` | Generates `https://checkout.{brand.domain}/{chosen_provider}/{inv_id}?amount={total_amount}&currency={curr}` instead of calling a real hosted checkout API. |
| **SEC-03** | **Client-side fabricated agent execution** | `flutter_web/lib/core/services/profibuis_service.dart:69-91` | Directly inserts `status: 'completed'` and `output_payload: {'verified': true}` into Supabase `agent_executions` from the browser without running any backend policy engine or agent. |

### HIGH

| ID | Finding | Location | Evidence & Risk |
| --- | --- | --- | --- |
| **SEC-04** | **Webhook secret falls back to JWT signing secret** | `backend/app/routers/core.py:898`, `backend/app/routers/crm.py:636` | `RAZORPAY_WEBHOOK_SECRET or get_settings().jwt_secret` and `WHATSAPP_WEBHOOK_SECRET or get_settings().jwt_secret`. Reusing the JWT key weakens key separation and accepts forged webhooks if someone obtains the JWT secret or if webhook secrets are left unset. |
| **SEC-05** | **No webhook event deduplication / amount & currency validation** | `backend/app/routers/core.py:891-904`, `backend/app/services/billing.py:222-266` | Payment webhook checks HMAC + 5-min timestamp skew only. It does **not** verify event type, expected amount/currency/customer, or deduplicate event IDs (duplicate or replayed delivery within 300s re-runs entitlement updates). |
| **SEC-06** | **Fail-open default claims in JWT resolution** | `backend/app/routers/core.py:100-108` | Missing JWT claims default to `workspace_id="ws_demo"`, `user_id="usr_ashwin"`, `role="owner"`, `full_name="Ashwin G"`. Any malformed/incomplete signed token fails open to **owner**. |
| **SEC-07** | **Unverified remote Supabase RLS & missing SQL migrations** | `flutter_web/lib/core/config/app_config.dart:4-12`, `profibuis_service.dart` | No `.sql` schema or RLS policy files exist in Git. Flutter client mutations (`updateLeadStage`, `updateLeadNotes`, `approveOpportunity`) filter by `id` only without `organization_id`, relying entirely on unverified remote RLS. |
| **SEC-08** | **Auth token stored in `localStorage`** | `frontend/src/lib/api.ts:18` | Next.js reads `window.localStorage.getItem('valueos_token')`, exposing bearer tokens to XSS. Cookie-only `HttpOnly; Secure; SameSite=Lax` + CSRF is safer. |

### MEDIUM

| ID | Finding | Location | Evidence & Risk |
| --- | --- | --- | --- |
| **SEC-09** | **Password hashing algorithm mismatch vs docs** | `backend/app/security.py:18-21` | Uses PBKDF2-HMAC-SHA256 (160,000 iterations), whereas `AGENTS.md` specifies Argon2id. No TOTP 2FA / recovery codes / persistent account lockout verified in inspected auth code. |
| **SEC-10** | **Development default secrets in config** | `backend/app/config.py:135-138` | Hardcoded dev defaults for `VALUEOS_JWT_SECRET`, `VALUEOS_ADMIN_PASSWORD`, `VALUEOS_ADMIN_EMAIL`. Replaced automatically only when `ENV=production` (`config.py:184-190`). If deployed with default `ENV=development`, dev secrets remain active. |
| **SEC-11** | **Public endpoint exposes `ws_demo` counts** | `backend/app/routers/core.py:212-218` | `GET /api/v1/meta` reads `workspaces`, `leads`, `opportunity_cases`, and `agent_xray_logs` for `'ws_demo'` without authentication. |
| **SEC-12** | **Unpinned Python dependencies + `pytest` in runtime** | `requirements.txt`, `backend/requirements.txt` | All versions use `>=` without a lockfile or hash pinning; `pytest` is installed into production container images. |
| **SEC-13** | **In-memory rate limiter / quarantine** | `backend/app/middleware.py:17-62` | Resets on every restart; ineffective across multiple replicas; ignores proxy forwarding unless `--proxy-headers` is properly locked down to trusted proxies (note `Dockerfile` uses `--forwarded-allow-ips='*'`, which trusts spoofed `X-Forwarded-For` headers if origin is exposed directly!). |
| **SEC-14** | **Regex-only prompt injection / SQLi / XSS screening** | `backend/app/security.py:114-187` | Useful defense-in-depth, but regex blocklists are bypassable; must never be treated as primary protection over parameterized SQL, strict output escaping, and backend tool allowlists. |

### LOW

| ID | Finding | Location | Evidence & Risk |
| --- | --- | --- | --- |
| **SEC-15** | **CSP allows `'unsafe-inline'` and `'wasm-unsafe-eval'`** | `backend/app/middleware.py:138-145` | Broad script/style policy weakens XSS mitigation. |
| **SEC-16** | **No GitHub Actions security/CI workflow** | `.github/` | Only `.github/copilot-instructions.md` exists; no automated pytest, lint, dependency audit, or secret scanning workflows. |
| **SEC-17** | **Legacy hardcoded `valueos` identifiers** | `config.py`, `security.py`, `api.ts`, `core.py` | Cookie `valueos_access`, `localStorage` key `valueos_token`, env vars `VALUEOS_*`, email default `ashwin@valueos.ai` (minor hygiene / consistency issue). |

---

## 2. Secret Locations Inventory (Names Only — No Values Printed)

- Environment variables referenced in `backend/app/config.py`, `llm_router.py`, `core.py`, `crm.py`:
  - `SESSION_SECRET`, `PROFIBUIS_JWT_SECRET`, `VALUEOS_JWT_SECRET`
  - `ADMIN_EMAIL`, `VALUEOS_ADMIN_EMAIL`, `ADMIN_PASSWORD`, `VALUEOS_ADMIN_PASSWORD`
  - `PROFIBUIS_BACKUP_SECRET`
  - `HF_API_TOKEN`, `HF_TOKEN`, `GROQ_API_KEY`, `GEMINI_API_KEY`, `CEREBRAS_API_KEY`, `OPENROUTER_API_KEY`
  - `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`
  - `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `WHATSAPP_WEBHOOK_SECRET`
- Public client config in `flutter_web/lib/core/config/app_config.dart`:
  - `SUPABASE_URL` (project URL default present)
  - `SUPABASE_PUBLISHABLE_KEY` (client publishable key default present — verify RLS immediately; never place a `service_role` key in client code!)
- Local ignored files present: `data/valueos.db` (excluded by `.gitignore`). No `.env` file present in root.
- **Regex scan result (Phase 0 earlier run):** 0 matches for `ghp_`, `gho_`, `sk-`, `AIza`, `gsk_`, `AKIA`, or PEM private keys across source files.
