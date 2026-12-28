"""FastAPI entrypoint for Profibuis — Autonomous Business Operating System."""

from __future__ import annotations

import asyncio
import os
from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .config import BASE_DIR, OFFICIAL_POSITIONING, PRODUCT_CATEGORY, PRODUCT_NAME, get_settings
from .db import init_db
from .middleware import ZeroTrustSecurityMiddleware
from .routers.business_os import router as business_os_router
from .routers.core import router as core_router
from .routers.crm import router as crm_router
from .routers.enterprise import router as enterprise_router
from .routers.oss_platform import router as oss_platform_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()

    async def _periodic_housekeeping() -> None:
        from .services.orchestrator import semantic_cache

        while True:
            try:
                await asyncio.sleep(300)
                semantic_cache.prune_expired()
            except asyncio.CancelledError:
                break
            except Exception:
                pass

    worker_task = asyncio.create_task(_periodic_housekeeping())
    try:
        yield
    finally:
        worker_task.cancel()
        try:
            await worker_task
        except asyncio.CancelledError:
            pass


_settings = get_settings()

# Production lockdown: when ENV=production, /docs, /redoc and the raw /openapi.json schema are not served.
app = FastAPI(
    title=f"{PRODUCT_NAME} — {PRODUCT_CATEGORY}",
    description=OFFICIAL_POSITIONING,
    version="2.0.0",
    lifespan=lifespan,
    docs_url=_settings.docs_url,
    redoc_url=_settings.redoc_url,
    openapi_url=_settings.openapi_url,
)

# Zero-Trust CORS Allowlist (never wildcard '*' with credentials)
default_origins = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "http://127.0.0.1:7860",
    "http://localhost:7860",
    "http://127.0.0.1:3000",
    "http://localhost:3000",
]
env_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
allowed_origins = list(dict.fromkeys((env_origins or default_origins) + _settings.public_origins()))

app.add_middleware(GZipMiddleware, minimum_size=500)
app.add_middleware(ZeroTrustSecurityMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"^https://([a-z0-9-]+\.trycloudflare\.com|[a-z0-9-]+\.hf\.space|[a-z0-9-]+\.onrender\.com)$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token", "X-Tenant-Id", "X-ValueOS-Timestamp", "X-ValueOS-Signature"],
)


@app.exception_handler(Exception)
async def safe_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Never leak stack traces, internal paths, or API keys to clients."""
    return JSONResponse(status_code=500, content={"detail": "Internal service error handled safely."})


app.include_router(core_router)
app.include_router(crm_router)
app.include_router(enterprise_router)
app.include_router(business_os_router)
app.include_router(oss_platform_router)


@app.get("/health")
def health() -> Dict[str, Any]:
    settings = get_settings()
    return {
        "status": "ok",
        "product": PRODUCT_NAME,
        "category": PRODUCT_CATEGORY,
        "runtime_mode": settings.runtime_mode,
        "environment": "production" if settings.is_production else "development",
        "zero_trust_shield": "active",
    }


@app.get("/ready")
def ready():
    from .db import db_session

    try:
        with db_session() as conn:
            conn.execute("SELECT 1").fetchone()
        return {"status": "ready", "database": "ok"}
    except Exception:
        return JSONResponse(status_code=503, content={"status": "not_ready", "database": "unavailable"})


FRONTEND_OUT = next(
    (
        p
        for p in (
            BASE_DIR / "flutter_web" / "build" / "web",
            BASE_DIR / "frontend" / "out",
            BASE_DIR / "backend" / "static",
        )
        if p.exists()
    ),
    BASE_DIR / "frontend" / "out",
)
if FRONTEND_OUT.exists():
    next_assets = FRONTEND_OUT / "_next"
    if next_assets.exists():
        app.mount("/_next", StaticFiles(directory=str(next_assets)), name="next_assets")
    flutter_assets = FRONTEND_OUT / "assets"
    if flutter_assets.exists():
        app.mount("/assets", StaticFiles(directory=str(flutter_assets)), name="flutter_assets")
    canvaskit_dir = FRONTEND_OUT / "canvaskit"
    if canvaskit_dir.exists():
        app.mount("/canvaskit", StaticFiles(directory=str(canvaskit_dir)), name="canvaskit")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_next_spa(full_path: str):
        clean = full_path.strip("/")
        if clean.startswith("api/") or (_settings.is_production and clean in {"docs", "redoc", "openapi.json"}):
            return JSONResponse(status_code=404, content={"detail": "Not Found"})
        candidates = [
            FRONTEND_OUT / (clean or "index.html"),
            FRONTEND_OUT / f"{clean}.html",
            FRONTEND_OUT / clean / "index.html",
            FRONTEND_OUT / "index.html",
        ]
        for cand in candidates:
            if cand.is_file():
                return FileResponse(str(cand))
        return FileResponse(str(FRONTEND_OUT / "index.html"))
