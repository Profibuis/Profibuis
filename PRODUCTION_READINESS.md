# Profibuis production readiness

This document describes the verified code posture of the current deployment branch. It is intentionally conservative: a green unit-test run is not the same as a production launch certification.

## What this hardening branch changes

- JWT validation distinguishes access tokens from refresh tokens and rejects a refresh token presented as a bearer access token.
- Refresh sessions are recorded in SQLite, rotated once under a write transaction, revalidated against the current user row, and revoked on logout.
- Refresh credentials are only returned as an HttpOnly cookie, not in the login JSON response. The browser client uses a CSRF header for cookie-authenticated mutations, automatically refreshes expired sessions once per tab, and no longer reads a bearer token from localStorage.
- Production startup replaces weak or placeholder JWT/admin secrets with persistent generated values and refuses to fall back to ephemeral secrets if the data directory cannot be written.
- New database backups use authenticated AES-256-GCM encryption with a per-backup salt and nonce; the verifier retains read compatibility for existing v1 backup envelopes.
- Public pricing IDs and amounts match the website catalogue: Basic ₹599, Growth ₹999, Professional ₹1,999, Business ₹2,999 and quote-only Enterprise. Historical plan identifiers are mapped to canonical IDs.
- Enterprise cannot be purchased through the ordinary self-service checkout route.
- Payment settlement stays disabled. The current checkout does not create a provider order/payment URL, so a signed webhook cannot be safely bound to a real invoice payment.
- Firebase Hosting is restricted to the built frontend output directory; repository source and local data are not the hosting root.
- Docker Compose reflects the actual SQLite runtime and routes Caddy to the API container over Docker DNS. A separate worker service is supervised in the container and VPS deployment paths.
- Runtime and development/test Python dependencies are split. CI runs compile/tests, a frontend build, and a Firebase hosting-root check.

## Current architecture limits — do not ignore

1. **Database:** the application code in `backend/app/db.py` uses SQLite WAL. The PostgreSQL schema and `DATABASE_URL` configuration are not a PostgreSQL application adapter. The bundled Docker stack is therefore a single-host SQLite deployment. Do not run multiple API replicas against separate local files or treat this as horizontally scalable.
2. **Queue/agents:** the worker is a real process and can process the currently implemented `system.ping` job. Morph image jobs still fail honestly until a verified model adapter/GPU worker is implemented. Other job types still need registered, tested handlers. The 12 agent identities are not proof that all 12 agents are autonomous production services.
3. **Flutter + Supabase:** the repository contains a Flutter/Supabase path, but it is not the same execution/data path as the Next.js + FastAPI + SQLite production container. The Flutter Supabase `agent_executions` records are not consumed by the SQLite durable-job worker. Choose and complete one canonical frontend, authentication, database and queue path before claiming unified production behavior.
4. **Payments:** live checkout and invoice settlement remain disabled. Before enabling, implement provider order creation, store provider order/payment identifiers, verify signed webhook payloads against the exact order and invoice, validate amount/currency/event type, and perform event deduplication plus invoice settlement atomically.
5. **Operations:** the rate limiter and quarantine state are in process memory. They reset on restart and are not shared across replicas. Add a shared limiter (e.g. Redis) before multi-instance deployment. Add tested backups, restore drills, monitoring/alerting, migration management and incident runbooks before accepting critical customer data.
6. **Security verification:** run an external security review and production configuration check, including trusted proxy ranges, cookie flags/domains, CORS allowlists, secret rotation, dependency/image scans, tenant-boundary tests and backup access controls. Do not expose SQLite data volumes or admin secrets.

## Deployment posture

- Suitable for a controlled, single-node pilot only after the branch's CI passes and the operator supplies secure secrets, DNS/TLS, persistent storage and verified backups.
- Not yet certified for a public multi-tenant SaaS launch, high availability, horizontal scaling, regulated workloads or unattended autonomous AI workflows.
- Never enable live payment settlement or advertise an AI worker as active until the corresponding real provider/model adapter has been integrated and end-to-end tested.

## Pre-launch checklist

- [ ] Run the complete GitHub Actions workflow on this branch and resolve every failure.
- [ ] Decide whether the canonical production stack is Next.js + FastAPI + SQLite or Flutter + Supabase; remove/disconnect the duplicate execution path only after a migration plan exists.
- [ ] Complete PostgreSQL adapter + migrations + row-level tenant isolation tests if multi-tenant scaling is required.
- [ ] Complete and load-test each worker handler, with idempotency, bounded retries, dead-letter review and graceful shutdown tests.
- [ ] Complete payment provider adapter and atomic webhook settlement tests before switching payments on.
- [ ] Validate deploy/restore from backup on a clean host and verify health alerts.
- [ ] Run an independent penetration test and privacy/data-retention review.
- [ ] Perform a staged release with test tenants, audit logs and a rollback procedure.
