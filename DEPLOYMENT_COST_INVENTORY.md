# DEPLOYMENT_COST_INVENTORY.md — Profibuis Phase 0 Audit

**Audit date:** 2026-12-28  
**Mode:** Read-only (no deployments executed, no paid resources created, no charges incurred)  
**Blueprint cost constraint:** Domain (`.com`) is the **only** planned fixed purchase. Zero silent paid APIs, paid inference, or automatic plan upgrades.

---

## 1. Inventory of Deployment & Infra Files

| File | Target | Paid Risk? | Current Status |
| --- | --- | --- | --- |
| `Dockerfile` | Any Docker host (App Runner, Cloud Run, Render, EC2, VPS) | Depends on host | Updated in commit `43b9f67` to multi-stage Next.js + FastAPI (`PORT=7860`). Build not yet executed (`UNVERIFIED`). |
| `deploy/docker-compose.slim.yml` | Single VPS / local Docker | ₹0 if self-hosted on free VM | Uses root `Dockerfile`, binds `127.0.0.1:8000:7860`, named volume `profibuis-data:/app/data`. |
| `deploy/setup_vps.sh` | Ubuntu 22.04/24.04 VPS | ₹0 on Oracle Always Free (requires intl card) | Builds Next.js + Python venv + Caddy HTTPS + systemd + cron backup (cron path fixed in `43b9f67`). |
| `deploy/Caddyfile` | Caddy reverse proxy | ₹0 | Automatic HTTPS, compression, security headers, proxies to `127.0.0.1:8000`. |
| `deploy/Dockerfile.backend` | Legacy split backend container | Broken (`COPY scripts`) | **BROKEN:** references non-existent root `scripts/` directory. |
| `deploy/Dockerfile.frontend` | Legacy split frontend container | N/A | Builds `frontend/out` into `nginx:1.27-alpine`. |
| `render.yaml` | Render Blueprint | **YES — PAID** | Specifies `plan: starter` (paid compute) + `disk: 1 GB` (paid disk). **Do NOT apply without explicit approval.** |
| `app.yaml` | Google App Engine | **Stale / Broken** | Points to deleted legacy HTML files (`index.html`, `platform.html`, etc.). |
| `firebase.json` | Firebase Hosting | **Stale / Broken** | Publishes repo root (`.`) with legacy static rules; would expose source/config files if run as-is! |
| `DEPLOY_GOOGLE.md` | Docs | **Stale / Outdated** | Instructs deploying deleted legacy static VALUEOS site. |
| `DEPLOYMENT_GUIDE.md` | Docs | Partially outdated | Mentions Render free tier & HF Spaces Docker (`HF PRO` required/paid!). |

---

## 2. External Services & Potential Paid Dependencies

| Service / Package | Where Referenced | Cost / Free-Tier Constraint | Approval Required? |
| --- | --- | --- | --- |
| **Custom `.com` domain** | `CUSTOM_DOMAIN` env, `brand.ts` | ~₹950–₹1,200/yr (Hostinger India accepts UPI; Cloudflare/Porkbun need intl card) | **Planned fixed purchase (user executes)** |
| **Supabase** (`yqwfcbsybmcrqorqxwvd`) | `flutter_web/lib/core/config/app_config.dart` | Free tier: 500 MB DB, 1 GB storage, 5 GB egress, **pauses after 7 days inactivity**, **no automatic backups**. | Verify existing project plan & RLS before pilot |
| **Groq / Google AI Studio / Cerebras / OpenRouter `:free` / HF Router** | `backend/app/llm_router.py` | Free tiers have strict rate limits, changing quotas, and potential outages. Paid overages must stay disabled. | No keys configured in repo; leave disabled or free-only |
| **Local Ollama** | `backend/app/llm_router.py` | ₹0 local compute (never expose dev laptop to public internet). | Local evaluation only |
| **Render (`render.yaml`)** | `render.yaml` | **PAID** (`starter` + 1 GB disk). | **BLOCKED — do not deploy** |
| **Hugging Face Docker Spaces** | `DEPLOYMENT_GUIDE.md` | Requires paid PRO account to create new Docker Spaces (per `DEPLOYMENT_GUIDE.md`). | **BLOCKED — do not use** |
| **Razorpay / Stripe / Dodo Payments** | `config.py`, `billing.py`, `core.py` | Live processing requires KYC, tax/GST verification, and per-transaction fees. | **Keep disabled until Phase 9 webhook fix + KYC** |
| **Cloudflare Free DNS / Tunnel** | Planned launch stack | ₹0 free tier (no card required for DNS; verify Tunnel terms). | Recommended free security layer |
| **Zoho Mail Forever Free** | Planned launch stack | ₹0 up to 5 mailboxes (verify current India free plan terms). | Optional business email |

---

## 3. Prioritized Phase Plan & Items Requiring Explicit Approval

1. **Decision needed (Non-destructive):** Confirm canonical frontend/data path — **Path A: Flutter Web + Supabase** (per PDF Section 2) vs **Path B: Next.js + FastAPI + SQLite** (what Docker & `setup_vps.sh` currently build) — before writing Phase 2 migrations/RLS.
2. **Phase 1 — Reproducible Baseline:** Install/create pinned Python lockfile (separate dev `pytest`), remove duplicate `requirements.txt`, run `pytest`, `npm ci && npm run build`, and `flutter analyze && flutter test` cleanly.
3. **Phase 2 & 9 (CRITICAL Security Hotfix):**
   - Disable/remove client-callable `POST /api/v1/billing/checkout/{invoice_id}/complete` (`SEC-01`).
   - Stop generating fabricated `checkout_url` (`SEC-02`); keep live checkout disabled until real provider + signed webhook + deduplication (`SEC-05`).
   - Remove `jwt_secret` fallback on webhooks (`SEC-04`).
   - Remove fail-open `"ws_demo"` / `"owner"` JWT claim defaults (`SEC-06`).
   - Remove fake `completed`/`verified: true` insert in Flutter `triggerAgentExecution()` (`SEC-03`).
4. **Phase 2 (Tenancy & RLS):** Export/commit Supabase `.sql` schema + RLS policies + negative tests (if keeping Supabase), or harden SQLite migrations + tenant-isolation tests.
5. **Phase 3–4 (Reliability):** Add durable `jobs` table with leases/retries/idempotency + `/ready` DB health endpoint + webhook event dedup table.
6. **Phase 5–7 (AI Gateway & Eval):** Add configurable model versions (evaluate Qwen3-4B/8B/Embedding/Reranker locally), build 100-task multilingual eval set (English, Tamil, Tanglish, Hindi, Malayalam, Telugu, Kannada).
7. **Phase 8–10 (Security, CI, Recovery):** Switch Next.js auth from `localStorage` to `HttpOnly` cookie + CSRF, add GitHub Actions CI/secret scan, execute backup + clean restore drill.

### Risky / Paid / Destructive Actions Requiring Explicit Approval
- Any public cloud deployment (AWS, GCP, Oracle, Render, HF) or attaching billing/cards
- Enabling live payments (Dodo Payments / Razorpay / Stripe)
- Deleting either `flutter_web/` or `frontend/` or stale root HTML/configs
- Running database migrations against any real user data
- Rotating secrets/keys in an active environment
- Fixing `firebase.json` (currently configured to publish `.` which would leak project files if executed!)
