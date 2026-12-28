# docs/SECURITY_REPORT.md

**Date:** 2026-12-28  
**Detailed Phase 0 findings:** See root [SECURITY_FINDINGS.md](../SECURITY_FINDINGS.md).

## Hardening Applied & Verified
- **SEC-01 (Fixed):** Client-callable `POST /api/v1/billing/checkout/{invoice_id}/complete` now returns HTTP `403` (`core.py`).
- **SEC-02 (Fixed):** Fabricated `checkout_url` removed; status set to `disabled_pending_provider` (`billing.py`).
- **SEC-03 (Fixed):** Flutter `triggerAgentExecution()` changed from fake `completed` / `verified: true` to `queued` / `verified: false` (`profibuis_service.dart`).
- **SEC-04 (Fixed):** Removed `jwt_secret` fallback on payment & WhatsApp webhooks (fail closed with HTTP `503` when unconfigured).
- **SEC-05 (Fixed):** Added `processed_webhook_events` deduplication table + event type, currency, and amount validation.
- **SEC-06 (Fixed):** Removed fail-open `ws_demo` / `usr_ashwin` / `owner` defaults in `resolve_user_from_auth()` (HTTP `401`).
- **SEC-13 (Improved):** `Dockerfile` proxy header trust changed from `*` to `${FORWARDED_ALLOW_IPS:-127.0.0.1}`.
- **License Gate (Added):** `POST /api/v1/morph/jobs` rejects models marked `HELD_LICENSE_REVIEW` (`Qwen/Qwen-Image`).
- **Tenant Isolation (Tested):** `durable_jobs` & Morph job endpoints enforce strict `workspace_id` scoping (`test_oss_foundation.py`).
- **Edge Security (Live on `profibuis.com`):** Cloudflare Full (Strict) SSL/TLS, Always Use HTTPS, TLS 1.3, HSTS, Browser Integrity Check, Email Routing SPF/DKIM/DMARC.
- **Secrets Scan:** Zero hardcoded `ghp_`, `gho_`, `sk-`, `AIza`, `gsk_`, `AKIA`, or PEM private keys found in source scan.

## Open Security Items (Require Server / Follow-up Phase)
1. Move Next.js auth completely off `localStorage` (`SEC-08`) to `HttpOnly` cookies + CSRF verification once backend domain is live.
2. Replace PBKDF2 with Argon2id (if required) and implement persistent account lockout + TOTP 2FA (`SEC-09`).
3. Enforce PostgreSQL RLS in live production (`deploy/postgres_schema.sql`) and add automated Postgres RLS negative tests.
4. Export and audit Supabase RLS policies for `flutter_web/` (no `.sql` in Git).
5. Replace placeholder `gstin_vat_id` / `tax_entity_name` in `backend/core/brand.py` before invoicing.
6. Pin GitHub Actions third-party steps to commit SHAs and add dependency vulnerability scanning (pip-audit / npm audit).
7. Configure Hostinger account 2FA, Transfer Lock, and DNSSEC DS record (`2371` / `13` / `2` / `FA230BFD6DD7B6ED2DF6DA8CC639C6B3D846AB87FBE1D4B4CCE0DC223B6421E0`).
