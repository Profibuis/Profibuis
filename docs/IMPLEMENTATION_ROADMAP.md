# docs/IMPLEMENTATION_ROADMAP.md

| Phase | Scope | Status |
| --- | --- | --- |
| 1. Audit | Full repo inspection, hardware check, license register, blocker report | **Complete** |
| 2. Stabilise | Security hotfixes (`SEC-01`..`SEC-06`), `/ready` probe, CI green, proxy hardening | **Complete** |
| 3. Core CRM | Persistent SQLite CRUD/FTS/audit; PostgreSQL + pgvector + RLS schema prepared | **SQLite done; live Postgres pending server** |
| 4. AI Foundation | `model_registry.py`, `OSS_ONLY_MODE=true`, `/api/v1/system/capacity`, `/api/v1/models/registry` | **Foundation complete; local model weights pending GPU/RAM server** |
| 5. Agent Workforce | Canonical 12-agent endpoint (`/api/v1/agents/workforce`), durable job queue, standalone worker | **Foundation complete; full Postgres migration & deep agent wiring pending server** |
| 6. Morph & Speech | Morph durable job API (`POST /api/v1/morph/jobs`), no fake images, honest `hardware_required` | **Queue ready; Diffusers / STT / TTS weights require GPU worker** |
| 7. Workflows & Intelligence | Existing SQL workflow studio, autopilot, digital twin simulation (disclosed) | **Preserved; durable Postgres worker execution pending** |
| 8. UX & Transparency | Live `/status`, `/terms`, `/privacy`, `/refunds`, `robots.txt`, `sitemap.xml`, JSON-LD SEO | **Live on `https://profibuis.com`** |
| 9. Security & Reliability | Tenant isolation tests, webhook dedup, CI workflow, `deploy/docker-compose.oss.yml` | **Automated tests green; off-site backup/restore drill pending server** |
| 10. Deployment | Static frontend live on `profibuis.com`; self-hosted backend stack ready | **Frontend LIVE; Backend BLOCKED by missing always-on server** |
