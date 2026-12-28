# docs/PRODUCTION_READINESS.md

## Honest Completion Status

# **`C. BLOCKED BY A SPECIFIC RESOURCE`**

The public web frontend (`https://profibuis.com`), email forwarding (`support@profibuis.com` → `profibuis@gmail.com`), legal/status pages, security hotfixes, durable job queue/worker, open-source model registry, Morph job API, PostgreSQL + `pgvector` RLS schema, self-hosted Docker Compose package, and automated CI are **built, pushed, and verified**.

Full end-to-end backend SaaS production **cannot** be declared live until the missing resources below are available:
1. **Always-on Linux server** (zero card-free ₹0/mo always-on host exists; Render is forbidden; no paid VPS activated without explicit approval).
2. **Self-hosted GPU worker** for Morph image generation, `Qwen/Qwen4-35B-A3B` / `Qwen3.5-9B`, Whisper/IndicConformer STT, and TTS.
3. **Off-site encrypted backup storage** + verified clean restore drill.
4. **Approved payment provider KYC** (Dodo Payments deferred by owner) + real legal/tax details in `backend/core/brand.py`.
5. **Owner approval** before changing live pricing to `₹599 / ₹999 / ₹1,999 / ₹2,999 / Custom`.

## Exact Commands (When Your Linux Server Is Ready)

```bash
# 1. Clone repo on your x86_64 or ARM64 Linux server
git clone https://github.com/Profibuis/Profibuis.git
cd Profibuis

# 2. Configure secrets (never commit .env.oss)
cp deploy/.env.oss.example deploy/.env.oss
nano deploy/.env.oss

# 3. Start PostgreSQL + pgvector + FastAPI + Durable Worker + Caddy HTTPS
docker compose -f deploy/docker-compose.oss.yml --env-file deploy/.env.oss up -d --build

# 4. Verify liveness & DB readiness
curl -fsS https://profibuis.com/health
curl -fsS https://profibuis.com/ready

# 5. Local development & tests
python -m venv .venv && .venv/bin/pip install -r backend/requirements.txt
.venv/bin/python -m pytest backend/tests -q
.venv/bin/python -m backend.worker
cd frontend && npm ci && npm run build

# 6. PostgreSQL backup & restore test
docker compose -f deploy/docker-compose.oss.yml exec -T postgres pg_dump -U profibuis profibuis > backup.sql
# Restore into a clean test DB:
# docker compose -f deploy/docker-compose.oss.yml exec -T postgres psql -U profibuis profibuis_restore_test < backup.sql

# 7. Rollback application release
git checkout <previous-verified-commit>
docker compose -f deploy/docker-compose.oss.yml --env-file deploy/.env.oss up -d --build api worker
```

## Live Frontend Maintenance
- `https://profibuis.com` auto-deploys from `main` via Cloudflare Workers Static Assets (`frontend/wrangler.jsonc`).
- Once your backend server is live at `https://api.profibuis.com`, add DNS record in Cloudflare and set `NEXT_PUBLIC_API_BASE=https://api.profibuis.com` in Cloudflare Workers build variables.
