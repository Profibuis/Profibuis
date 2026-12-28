# docs/EXISTING_ARCHITECTURE.md

## Current Live & Self-Hosted Topology

```text
Live Public Frontend (₹0/mo, no Render)
  https://profibuis.com  ──► Cloudflare Workers Static Assets (Next.js static export: frontend/out)
  https://www.profibuis.com  (HTTPS, TLS 1.3, HSTS, Browser Integrity Check)
  support@profibuis.com  ──► Cloudflare Email Routing ──► profibuis@gmail.com

Self-Hosted Backend Target (Ready in deploy/docker-compose.oss.yml — awaiting Linux server)
  Caddy (automatic TLS)
    └── FastAPI API (`backend/app/main.py`, port 7860 internal)
          ├── PostgreSQL 16 + pgvector (`deploy/postgres_schema.sql`, RLS enabled, internal network only)
          ├── Durable Worker (`python -m backend.worker`, internal network only)
          └── Optional Self-Hosted AI Workers (private network only: `LOCAL_LLM_BASE_URL`, `MORPH_WORKER_URL`)
```

## Preserved Codebases
- `frontend/` — Next.js 15 static export (currently deployed to `https://profibuis.com`, portable to Caddy/Nginx/any static host).
- `backend/` — FastAPI modular monolith (SQLite WAL for local dev/CI; PostgreSQL + pgvector schema prepared in `deploy/postgres_schema.sql`).
- `flutter_web/` — Preserved untouched in Git (Supabase client).
- `backend/app/jobs.py` & `backend/worker.py` — Durable job state machine (`QUEUED`, `RUNNING`, `WAITING_APPROVAL`, `COMPLETED`, `FAILED_RETRYABLE`, `FAILED_FINAL`, `CANCELLED`).
- `backend/app/model_registry.py` — Open-weight model manifest with `OSS_ONLY_MODE=true` guard.

## 12 Canonical Agent Identities
`Morph`, `Scout`, `Concierge`, `Studio`, `Command`, `Bridge`, `Aegis`, `Ledger`, `Retain`, `Pulse`, `Sandbox`, `Analyst`.
