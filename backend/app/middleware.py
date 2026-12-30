"""Zero-Trust Edge Middleware: OWASP Headers, Sliding-Window Rate Limiter & IP Quarantine."""

from __future__ import annotations

import hmac
import threading
import time
from collections import defaultdict, deque
from typing import Deque, Dict, Tuple

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from .config import PRODUCT_NAME, get_settings


class SlidingWindowRateLimiter:
    """In-memory sliding-window rate limiter + auto-quarantine (Redis-compatible semantics)."""

    def __init__(self) -> None:
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)
        self._quarantined_ips: Dict[str, float] = {}
        self._probe_strikes: Dict[str, int] = defaultdict(int)
        self._lock = threading.Lock()

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()
            self._quarantined_ips.clear()
            self._probe_strikes.clear()

    def is_quarantined(self, ip: str) -> bool:
        with self._lock:
            until = self._quarantined_ips.get(ip)
            if not until:
                return False
            if time.time() > until:
                del self._quarantined_ips[ip]
                self._probe_strikes.pop(ip, None)
                return False
            return True

    def record_malicious_probe(self, ip: str, strike_limit: int = 3, quarantine_seconds: int = 300) -> bool:
        with self._lock:
            self._probe_strikes[ip] += 1
            if self._probe_strikes[ip] >= strike_limit:
                self._quarantined_ips[ip] = time.time() + quarantine_seconds
                return True
            return False

    def allow(self, key: str, limit: int = 120, window_seconds: int = 60) -> Tuple[bool, int]:
        now = time.time()
        cutoff = now - window_seconds
        with self._lock:
            dq = self._hits[key]
            while dq and dq[0] < cutoff:
                dq.popleft()
            if len(dq) >= limit:
                return False, 0
            dq.append(now)
            return True, limit - len(dq)


rate_limiter = SlidingWindowRateLimiter()


class ZeroTrustSecurityMiddleware(BaseHTTPMiddleware):
    """Applies OWASP security headers, quarantine check, and per-route sliding-window rate limits."""

    async def dispatch(self, request: Request, call_next) -> Response:
        client_ip = request.client.host if request.client else "127.0.0.1"
        path = request.url.path

        if path.startswith("/api/") and rate_limiter.is_quarantined(client_ip):
            return JSONResponse(
                status_code=403,
                content={"detail": f"Access temporarily quarantined by {PRODUCT_NAME} Aegis™ Zero-Trust Shield."},
            )

        # Strict tenant_id edge isolation when JWT + X-Tenant-Id are both supplied
        if path.startswith("/api/"):
            # Authenticated browser sessions use an HttpOnly access cookie. Adapt it into
            # the Authorization header centrally so older routers that accept only the
            # header continue to enforce the same JWT checks without exposing tokens to JS.
            auth_hdr = request.headers.get("Authorization") or ""
            session_token = request.cookies.get("valueos_access")
            # Cookie-authenticated state changes use a double-submit CSRF token.
            # Bearer-only integrations remain compatible and do not depend on browser cookies.
            if session_token and not auth_hdr and request.method.upper() in {"POST", "PUT", "PATCH", "DELETE"}:
                csrf_cookie = request.cookies.get("valueos_csrf") or ""
                csrf_header = request.headers.get("X-CSRF-Token") or ""
                if not csrf_cookie or not csrf_header or not hmac.compare_digest(csrf_cookie, csrf_header):
                    return JSONResponse(
                        status_code=403,
                        content={"detail": "CSRF token missing or invalid.", "code": "csrf_validation_failed"},
                    )

            if not auth_hdr:
                if session_token:
                    scope_headers = list(request.scope.get("headers", []))
                    scope_headers.append((b"authorization", f"Bearer {session_token}".encode("latin-1")))
                    request.scope["headers"] = scope_headers
                    auth_hdr = f"Bearer {session_token}"

            x_tid = (request.headers.get("X-Tenant-Id") or "").strip()
            if x_tid and auth_hdr.lower().startswith("bearer "):
                tok = auth_hdr.split(" ", 1)[1].strip()
                if not tok.startswith("prf_live_"):
                    from .security import decode_access_token

                    payload = decode_access_token(tok)
                    if payload and payload.get("workspace_id") and str(payload.get("workspace_id")) != x_tid:
                        return JSONResponse(
                            status_code=403,
                            content={"detail": "Cross-tenant access blocked by Zero-Trust Tenant Middleware."},
                        )

        settings = get_settings()
        # X-Test-Rate-Limit lets the test suite shrink limits; it is ignored in production so a
        # client can never raise its own brute-force allowance.
        test_override = None if settings.is_production else request.headers.get("X-Test-Rate-Limit")

        def _limit(default: int) -> int:
            try:
                return max(1, min(int(test_override), default)) if test_override else default
            except ValueError:
                return default

        if path.startswith("/api/"):
            # Tighter brute-force limits on auth/login & LLM chat endpoints
            if path.startswith("/api/v1/auth/login"):
                limit = _limit(20)
                bucket = f"login:{client_ip}"
            elif "/sector-bot/chat" in path or "/qualify" in path or "/webhook/" in path:
                limit = _limit(60)
                bucket = f"edge:{client_ip}:{path}"
            else:
                limit = 240
                bucket = f"api:{client_ip}"

            allowed, remaining = rate_limiter.allow(bucket, limit=limit, window_seconds=60)
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Rate limit exceeded. Please retry shortly."},
                    headers={"Retry-After": "60"},
                )
        else:
            remaining = 240

        response = await call_next(request)

        # Enforce strict OWASP Top-10 security headers
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Permissions-Policy"] = "camera=(), geolocation=(), microphone=()"
        docs_cdn = " https://cdn.jsdelivr.net" if path in ("/docs", "/redoc") and not settings.is_production else ""
        extra_connect = "".join(f" {o}" for o in settings.public_origins())
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            f"script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://www.gstatic.com{docs_cdn}; "
            f"style-src 'self' 'unsafe-inline' https://fonts.googleapis.com{docs_cdn}; "
            "font-src 'self' https://fonts.gstatic.com data:; "
            f"img-src 'self' data: blob:{docs_cdn} https://fastapi.tiangolo.com https://*.supabase.co; "
            f"connect-src 'self'{extra_connect} https://www.gstatic.com https://fonts.gstatic.com https://fonts.googleapis.com https://*.supabase.co wss://*.supabase.co http://127.0.0.1:8000 http://127.0.0.1:7860 http://localhost:3000 https://*.trycloudflare.com https://*.hf.space https://*.onrender.com; "
            "frame-ancestors 'none';"
        )
        if path.startswith("/api/"):
            response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response
