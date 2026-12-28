# docs/PROJECT_AUDIT.md — Profibuis Open-Source Transformation Audit

**Date:** 2026-12-28  
**Live Frontend:** `https://profibuis.com` (Cloudflare Workers Static Assets, ₹0/mo, no Render)  
**Repository:** `https://github.com/Profibuis/Profibuis`

## 1. Host Hardware Measured (This Workstation)
- **OS:** `Windows-11-10.0.26300-SP0`
- **Architecture:** `AMD64` (`x86_64`)
- **CPU Cores:** `8`
- **Disk:** `301.17 GB` free / `511.21 GB` total
- **RAM / GPU:** `UNVERIFIED` inside sandbox (`Win32_ComputerSystem` / `Win32_VideoController` blocked by CIM sandbox policy).
- **Production rule:** Never rely on this personal Windows PC as a 24/7 production server.

## 2. Capability Classification

| Area | Classification | Evidence |
| --- | --- | --- |
| Public web frontend (`profibuis.com`) | **Working and verified** | Live on Cloudflare Workers Static Assets with HTTPS, TLS 1.3, HSTS, `/terms`, `/privacy`, `/refunds`, `/status`, `robots.txt`, `sitemap.xml`. |
| Email forwarding (`support@profibuis.com`) | **Working and verified** | Cloudflare Email Routing → `profibuis@gmail.com` (receive/forward only; MX, SPF, DKIM, DMARC live). |
| GitHub Actions CI | **Working and verified** | `compileall`, `pytest`, and Next.js static export pass on every push to `main`. |
| Core FastAPI CRM / SQLite API | **Partially implemented** | SQLite WAL + FTS5 CRUD works in CI tests; production **PostgreSQL + pgvector** migration (`deploy/postgres_schema.sql`) prepared, **not yet run against a live PostgreSQL server**. |
| Durable background job queue & worker | **Working and verified (tests)** | `backend/app/jobs.py` + `backend/worker.py` tested in CI with idempotency, atomic lease claiming, dead-letter, and tenant isolation. |
| Open-source model registry & capacity API | **Working and verified (tests)** | `backend/app/model_registry.py` + `GET /api/v1/system/capacity` + `GET /api/v1/models/registry`. |
| Morph image generation | **Requires additional hardware** | Real durable job queue (`POST /api/v1/morph/jobs`) returns honest `QUEUED` / `hardware_required`; no fake stock images returned. Requires self-hosted GPU worker. |
| Speech STT / TTS (Indic languages) | **Requires additional hardware** | Candidates cataloged (`ai4bharat/indic-conformer-600m-multilingual`, `openai/whisper-large-v3`, `Oomni/mithi-v2-flash`, `maya-research/maya2-native`). Model weights **not** downloaded or benchmarked yet. |
| Flutter Web (`flutter_web/`) + Supabase | **Partially implemented** | Preserved untouched in Git; `triggerAgentExecution()` fixed to insert `queued` instead of fake `completed`. No `.sql` Supabase migrations exist in Git. |
| Live subscription billing | **Requires external credentials** | Client-side `/complete` blocked (`403`); fake `checkout_url` removed; webhook requires explicit secret + dedup. Dodo Payments KYC deferred by owner. |
| Pricing alignment | **Owner approval required** | Repo still holds legacy tiers (`₹999 / ₹2,500 / ₹3,500 / ₹6,500 / ₹19,500`). Intended new ladder (`₹599 / ₹999 / ₹1,999 / ₹2,999 / Custom`, no public free trial/demo) is **documented here and NOT silently changed** per Section 17. |
| Live always-on backend compute | **Missing (blocked)** | No card-free, ₹0/mo, always-on server exists; Render explicitly forbidden; paid VPS requires owner approval. |
