# docs/DEPLOYMENT_BLOCKERS.md

1. **No Always-On ₹0 Backend Server Without International Card**
   - Render was explicitly ruled out.
   - Oracle Cloud Always Free, AWS, GCP, and Koyeb all require an international Visa/Mastercard for verification.
   - Personal Windows PC must **not** be used as a 24/7 production host.
   - **Impact:** `https://profibuis.com` serves the static frontend 24/7, but backend login, DB writes, worker execution, and server AI remain **offline** until an eligible Linux server is provisioned.

2. **No Dedicated GPU Worker for Local Open-Weight Models**
   - `Qwen/Qwen4-35B-A3B` (35B total weights), `Qwen/Qwen3.5-9B`, `LLaDA-Image-Turbo`, and `FLUX.1-schnell` require substantial RAM/VRAM not present in a free/CPU-only host.
   - **Impact:** Morph generation jobs remain honestly `QUEUED` (or `FAILED_FINAL` with `error_code=hardware_required` when processed without `MORPH_WORKER_URL`). Zero fake images or paid inference APIs are substituted.

3. **Payment Provider & Legal Entity Details Deferred**
   - Dodo Payments KYC deferred by owner.
   - Placeholder `tax_entity_name` / `gstin_vat_id` in `backend/core/brand.py:26-27` must be replaced with real legal details before invoicing.

4. **Pricing Ladder Decision Pending Owner Approval**
   - Current codebase holds legacy tiers (`₹999 / ₹2,500 / ₹3,500 / ₹6,500 / ₹19,500`).
   - Intended new ladder (`Basic ₹599 / Growth ₹999 / Professional ₹1,999 / Business ₹2,999 / Enterprise Custom`, no public free trial/demo) is pending explicit owner sign-off before modifying pricing code & tests.

5. **Off-Site Encrypted Backups Not Yet Configured**
   - No independent free external storage destination is configured yet; disaster recovery is **not** certified until a clean off-site restore drill succeeds.

6. **PostgreSQL Runtime Wiring**
   - `deploy/postgres_schema.sql` (with `pgvector` + RLS) and `deploy/docker-compose.oss.yml` are complete and ready, while current Python app queries still target SQLite WAL until migrated/tested against live PostgreSQL on the target server.

7. **Google Search Indexing**
   - `profibuis.com` launched on 2026-12-28. Owner should verify the domain in **Google Search Console** (`google-site-verification` TXT) and submit `https://profibuis.com/sitemap.xml`.
