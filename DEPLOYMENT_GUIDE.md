# Profibuis — Deployment Guide

One container serves everything: the Next.js static site, the FastAPI API, SQLite WAL, and **Profibuis Teri™**.
The same `Dockerfile` runs on Render, Hugging Face Spaces, and any VPS. It boots with `ENV=production`, which:

- serves no `/docs`, `/redoc` or `/openapi.json` (they return 404)
- replaces every development secret and demo password with generated values (stored in `data/`, mode 0600)
- ignores client-supplied rate-limit headers and reads real client IPs from the proxy (`--proxy-headers`)
- keeps OWASP headers (CSP, HSTS, X-Frame-Options), rate limiting and Aegis™ input protection active

> **Data persistence — read this first.** Free hosting tiers have *ephemeral* disks. On Render Free and on
> Hugging Face CPU Basic, the SQLite database resets whenever the service restarts, redeploys or (Render) spins
> down after 15 idle minutes. Use the free tiers for demos and pilots. For real customer data, use a VPS (Option 3)
> or a paid plan with a persistent disk mounted at `/app/data`.

---

## Option 1: Render (Blueprint, free demo)

1. Push this folder to a GitHub repository.
2. In Render: **New + → Blueprint**, then pick the repo. `render.yaml` is detected automatically.
3. When prompted, set `VALUEOS_ADMIN_EMAIL` and `VALUEOS_ADMIN_PASSWORD` (your login), and optionally `HF_API_TOKEN`.
   Render generates `VALUEOS_JWT_SECRET` and `PROFIBUIS_BACKUP_SECRET` for you.
4. Click **Apply**. Your site is live at `https://profibuis.onrender.com` (or the name Render assigns) in a few minutes.

To keep data, upgrade the service to a paid instance and add a disk: **Settings → Disks → mount path `/app/data`**.

## Option 2: Hugging Face Spaces (Docker)

Docker Spaces currently require a Hugging Face PRO (paid) account to create.

1. Create a new Space, choose **Docker**, name it `profibuis`.
2. Push this folder. `README.md` already carries the required header (`sdk: docker`, `app_port: 7860`).
3. Under **Settings → Variables and secrets** add `VALUEOS_ADMIN_EMAIL`, `VALUEOS_ADMIN_PASSWORD`,
   `VALUEOS_JWT_SECRET` (any long random string) and optionally `HF_TOKEN` for Qwen.
4. Live at `https://<username>-profibuis.hf.space` after the build. Attach a storage volume at `/app/data` to keep data.

## Option 3: Your own VPS (persistent, recommended for real customers)

Any Ubuntu 22.04/24.04 server with 1 GB+ RAM:

```bash
sudo mkdir -p /opt/profibuis && sudo cp -r . /opt/profibuis
sudo DOMAIN=profibuis.duckdns.org bash /opt/profibuis/deploy/setup_vps.sh   # free hostname now
```

The script installs Python, Node 20 and Caddy, builds the frontend, writes `/opt/profibuis/.env` with fresh secrets,
starts a hardened systemd service, configures automatic HTTPS, and schedules the nightly encrypted backup and token
watchdog. It prints your initial admin password at the end.

Prefer Docker? `docker compose -f deploy/docker-compose.slim.yml up -d --build` (data lives in a named volume).

---

## Binding your `.com` (one step once you buy it)

Set **one** environment variable, `CUSTOM_DOMAIN=profibuis.com`, on whichever host you use. CORS and the
Content-Security-Policy automatically allow `https://profibuis.com` and `https://www.profibuis.com`.

Then point DNS at the host:

| Host | Where to add the domain | DNS records at your registrar |
| --- | --- | --- |
| Render | Service → Settings → Custom Domains (add both `profibuis.com` and `www.profibuis.com`) | The `A`/`ALIAS` and `CNAME` values Render shows |
| VPS | Re-run `sudo DOMAIN=profibuis.com bash deploy/setup_vps.sh` | `A` record for `@` and `www` → your server IP |
| Hugging Face | Put Cloudflare in front of the Space URL | Cloudflare proxied `CNAME` |

HTTPS certificates are issued automatically.

---

## Environment variables

| Variable | Purpose |
| --- | --- |
| `ENV=production` | Production lockdown (already set in `Dockerfile` and `render.yaml`) |
| `VALUEOS_ADMIN_EMAIL` / `VALUEOS_ADMIN_PASSWORD` | Owner login. If the password is unset, one is generated and written to `data/.admin_initial_password` |
| `VALUEOS_JWT_SECRET` | Session signing key. Generated and persisted in `data/.jwt_secret` if unset |
| `PROFIBUIS_BACKUP_SECRET` | Encryption key for `scripts/backup_and_watchdog.py` backups |
| `CUSTOM_DOMAIN` | Your `.com`, for CORS/CSP |
| `HF_API_TOKEN` (or `HF_TOKEN`) | Free Qwen 2.5 open-weights tiers via Hugging Face's OpenAI-compatible router |
| `GROQ_API_KEY`, `GEMINI_API_KEY`, `CEREBRAS_API_KEY`, `OPENROUTER_API_KEY` | Optional extra providers in the failover circuit breaker |
| `WHATSAPP_WEBHOOK_SECRET`, `RAZORPAY_*`, `STRIPE_*` | Integrations; signed webhooks only verify once their secret is set |

Without any LLM key, Profibuis runs on its deterministic grounded engine at ₹0.

## Verify a deployment

```bash
curl https://YOUR-HOST/health            # {"status":"ok", "environment":"production", ...}
curl -o /dev/null -w '%{http_code}\n' https://YOUR-HOST/docs   # 404
```

## Local development

```bash
python -m venv .venv && .venv/bin/pip install -r backend/requirements.txt
cd frontend && npm ci && npm run build && cd ..
.venv/bin/uvicorn backend.app.main:app --port 8000     # docs at http://127.0.0.1:8000/docs in development
.venv/bin/python -m pytest backend/tests -v
```


## Cloudflare Workers static site and API forwarding

The preferred Cloudflare deployment for this repository is a **Worker with static assets**. The repository-root `wrangler.jsonc` is the source of truth for Cloudflare Workers Builds; it points to `frontend/worker.ts` and serves the Next.js export from `frontend/out`. The Worker runs first on `/api/*`. A matching `frontend/wrangler.jsonc` is retained for deployments whose configured project root is `frontend/`.

For the Cloudflare dashboard under **Workers & Pages → profibuis → Settings → Build**, use:
- **Root directory:** `/` (repository root).
- **Build command:** `npm run build`. Workers Builds must be explicitly told to run the Next.js build here; it does not currently use the custom `build.command` inside Wrangler configuration for its dashboard build step.
- **Deploy command:** `npm run deploy` (uses the repository-pinned Wrangler CLI and root `wrangler.jsonc`).
- **Preview command:** keep the Cloudflare default `npx wrangler preview` only after a Preview-specific API origin and safe preview routing have been configured; otherwise disable preview deployments.

In the Worker **Settings → Variables and Secrets**, set `PROFIBUIS_API_ORIGIN` as a Production variable (and a Preview variable when Preview deployments are enabled):

| Variable | Value |
| --- | --- |
| `PROFIBUIS_API_ORIGIN` | The HTTPS origin of the deployed FastAPI service, for example `https://api.profibuis.com` |

Use the API origin only, without an `/api` suffix. The Worker preserves the incoming path, query string, method, cookies, authorization headers and response cookies. It returns an explicit JSON 503 if the origin is missing or 502 if the upstream cannot be reached. Production API origins must use HTTPS.

**Important frontend build setting:** remove `NEXT_PUBLIC_API_BASE` or leave it empty for the production `profibuis.com` and `www.profibuis.com` domains. The browser client deliberately uses same-origin `/api/*` on those hosts so the Worker proxies requests and the HttpOnly access, refresh and readable CSRF cookies stay on the website's host. Do **not** set `NEXT_PUBLIC_API_BASE=https://api.profibuis.com` for this Worker mode; that bypasses the Worker and creates a cross-subdomain CSRF-cookie problem.

The Worker does **not** create or host the backend. Deploy FastAPI separately and verify `/health` and `/ready` before setting the origin. Do not point `PROFIBUIS_API_ORIGIN` back to the same Worker hostname, as that would create a proxy loop.

For a manual deployment from the repository root, run `npm run build` first and then `npm run deploy`. The Wrangler config intentionally does not define a second custom build command, so Cloudflare Workers Builds does not compile the Next.js app twice.

For a deliberate Cloudflare Pages migration, the separate Pages Function at `frontend/functions/api/[[path]].ts` and `frontend/public/_routes.json` can be used instead. Do not configure both deployment models for the same production hostname.

For self-hosted Nginx, the `/api/` location in the repository's `nginx.conf` must be ordered before the static `try_files` location and its upstream must point at the actual FastAPI service address in that deployment. The Docker/VPS network address may differ from `127.0.0.1:8000`; adjust it to the API service reachable from that Nginx process.
