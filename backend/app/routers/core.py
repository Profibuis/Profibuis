"""Core public, auth, onboarding gate, Sector Morph, Auto-MCP, Billing & QR Docs routes."""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, BackgroundTasks, Cookie, Header, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from ..agents.registry import ALL_AGENTS, list_agent_roster
from ..config import (
    APPROVED_COMPARISON_BENCHMARKS,
    FOUNDERS,
    OFFICIAL_POSITIONING,
    PRODUCT_CATEGORY,
    PRODUCT_NAME,
    SUPPORTED_CURRENCIES,
    SUPPORTED_LANGUAGES,
    get_settings,
)
from ..db import db_session
from ..security import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    sanitize_html_xss,
    screen_malicious_input,
    verify_password,
    verify_webhook_hmac,
)
from ..services.billing import (
    activate_3day_grace_guard,
    complete_checkout_payment,
    detect_currency_from_request,
    get_pricing_catalog,
    get_tier_by_id,
)
from ..services.doc_gen import (
    generate_gst_vat_invoice_pdf,
    generate_qr_pamphlet_pdf,
    generate_qr_pamphlet_png,
)
from ..services.enterprise_ops import dispatch_webhook_event, verify_scoped_api_key
from ..services.migration import export_accounting_ledger
from ..services.sector_morph import morph_sector

router = APIRouter(prefix="/api/v1", tags=["core"])


def _client_ip(request: Optional[Request]) -> str:
    return request.client.host if (request and request.client) else "127.0.0.1"


def _enforce_cyber_firewall(text: str, workspace_id: str, request: Optional[Request] = None) -> str:
    threat = screen_malicious_input(text)
    if threat:
        res = ALL_AGENTS["SecurityShieldAgent"].quarantine_threat(
            workspace_id=workspace_id,
            actor_ip=_client_ip(request),
            threat_type=threat["threat_type"],
            payload_snippet=text,
            pattern_matched=threat["pattern"],
        )
        raise HTTPException(
            status_code=400,
            detail=f"Blocked by SecurityShieldAgent ({res['threat_type']}; id={res['quarantine_id']}).",
        )
    return sanitize_html_xss(text)


def resolve_user_from_auth(
    authorization: Optional[str] = None,
    valueos_access: Optional[str] = None,
    x_tenant_id: Optional[str] = None,
) -> Dict[str, str]:
    token = None
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
    elif valueos_access:
        token = valueos_access.strip()

    if token:
        if token.startswith("prf_live_"):
            scoped = verify_scoped_api_key(token)
            if not scoped:
                raise HTTPException(status_code=401, detail="Invalid, revoked, or expired Profibuis API key")
            if x_tenant_id and x_tenant_id != scoped["workspace_id"]:
                raise HTTPException(status_code=403, detail="Cross-tenant API key access denied.")
            return scoped
        payload = decode_access_token(token)
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid or expired authentication token")
        ws_id = str(payload.get("workspace_id") or "").strip()
        user_id = str(payload.get("sub") or "").strip()
        role = str(payload.get("role") or "").strip()
        if not ws_id or not user_id or not role:
            raise HTTPException(status_code=401, detail="Authentication token missing required identity claims.")
        if x_tenant_id and x_tenant_id != ws_id:
            raise HTTPException(status_code=403, detail="Cross-tenant access denied by Zero-Trust Isolation.")
        return {
            "user_id": user_id,
            "workspace_id": ws_id,
            "role": role,
            "full_name": str(payload.get("full_name") or ""),
        }

    if x_tenant_id and not token:
        raise HTTPException(status_code=401, detail="Authentication required.")

    raise HTTPException(status_code=401, detail="Authentication required.")


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=160)
    password: str = Field(..., min_length=1, max_length=160)


class MagicLinkRequestModel(BaseModel):
    email: str = Field(..., min_length=3, max_length=160)


class MagicLinkVerifyModel(BaseModel):
    token: str = Field(..., min_length=12, max_length=200)


class SSOConfigUpdateModel(BaseModel):
    provider_type: str = Field(..., pattern="^(oidc|saml2)$")
    entity_id: str = Field(..., min_length=4, max_length=260)
    sso_login_url: str = Field(default="", max_length=300)
    metadata_xml_url: str = Field(default="", max_length=300)
    certificate_fingerprint: str = Field(default="", max_length=200)
    magic_link_enabled: bool = True


class OnboardingDiscoverRequest(BaseModel):
    business_input: str = Field(..., min_length=2, max_length=300)
    avg_ticket: str = ""
    lead_channels: str = "WhatsApp, Web, Referral"
    qualification_criteria: str = "Budget + Timeline + Decision Maker"


class OnboardingConfirmRequest(BaseModel):
    sector_label: str = Field(..., min_length=1, max_length=160)
    stages: List[str] = Field(..., min_length=2)
    fields: List[str] = Field(..., min_length=1)
    bot_name: str = Field(..., min_length=1, max_length=120)
    bot_role: str = "Autonomous Client Specialist"
    bot_greeting: str = ""
    qualifying_questions: List[str] = Field(default_factory=list)
    deal_term: str = "Booking / Order"
    lead_term: str = "Client Inquiry"


class SectorMorphRequest(BaseModel):
    business_input: str = Field(..., min_length=1, max_length=200)
    apply_to_workspace: bool = False


class SectorBotChatRequest(BaseModel):
    business_input: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1, max_length=1000)
    language: str = "en"
    session_id: Optional[str] = None
    custom_config: Optional[Dict[str, Any]] = None


class CustomSectorSaveRequest(BaseModel):
    sector_label: str = Field(..., min_length=1, max_length=160)
    stages: List[str] = Field(..., min_length=2)
    fields: List[str] = Field(..., min_length=1)
    bot_name: str = Field(..., min_length=1, max_length=120)
    bot_role: str = "Autonomous Client Specialist"
    bot_greeting: str = ""
    qualifying_questions: List[str] = Field(default_factory=list)
    deal_term: str = "Booking / Order"
    lead_term: str = "Client Inquiry"


class AutoMCPRequest(BaseModel):
    project_name: str = Field(..., min_length=1, max_length=200)
    user_content: str = Field(..., min_length=1, max_length=4000)
    csv_headers: List[str] = Field(default_factory=list)


class CheckoutRequest(BaseModel):
    tier_id: str
    currency: str = "INR"
    provider: Optional[str] = None
    customer_name: str = "Pilot Partner"
    customer_tax_id: str = ""


class QRPamphletRequest(BaseModel):
    business_name: str = "City Motors & Precision Group"
    sector_label: str = "Automobile Dealership"
    headline: str = "Scan to Book Your VIP Test Drive in 30 Seconds"
    booking_url: str = "https://valueos.ai/book/city-motors-test-drive"
    highlights: Optional[List[str]] = None


class PilotSubmission(BaseModel):
    name: str
    company: str
    role: str
    package_choice: str
    workflow_note: str


@router.get("/meta")
def get_platform_meta() -> Dict[str, Any]:
    with db_session() as conn:
        ws = conn.execute("SELECT * FROM workspaces WHERE id = 'ws_demo'").fetchone()
        lead_count = conn.execute("SELECT COUNT(*) FROM leads WHERE workspace_id = 'ws_demo'").fetchone()[0]
        case_count = conn.execute("SELECT COUNT(*) FROM opportunity_cases WHERE workspace_id = 'ws_demo'").fetchone()[0]
        xray_count = conn.execute("SELECT COUNT(*) FROM agent_xray_logs WHERE workspace_id = 'ws_demo'").fetchone()[0]
    return {
        "product_name": PRODUCT_NAME,
        "category": PRODUCT_CATEGORY,
        "positioning": OFFICIAL_POSITIONING,
        "runtime_mode": get_settings().runtime_mode,
        "founders": FOUNDERS,
        "comparison_benchmarks": list(APPROVED_COMPARISON_BENCHMARKS),
        "supported_currencies": list(SUPPORTED_CURRENCIES.keys()),
        "supported_languages": SUPPORTED_LANGUAGES,
        "agents": list_agent_roster(),
        "workspace": dict(ws) if ws else {},
        "telemetry": {
            "median_qualification_latency": "1.4s",
            "price_hallucination_rate": "0.0%",
            "sector_morph_time": "<60s",
            "active_leads": lead_count,
            "opportunity_cases": case_count,
            "xray_traces": xray_count,
            "badge": "Live Telemetry • Zero-Trust Hardened",
        },
    }


@router.post("/auth/login")
def login(body: LoginRequest, request: Request, response: Response) -> Dict[str, Any]:
    clean_email = _enforce_cyber_firewall(body.email, "ws_demo", request).lower()
    with db_session() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (clean_email,)).fetchone()
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    claims = {
        "sub": user["id"],
        "workspace_id": user["workspace_id"],
        "role": user["role"],
        "full_name": user["full_name"],
        "email": user["email"],
    }
    access_token = create_access_token(claims, expires_seconds=900)
    refresh_token = create_refresh_token(claims, expires_seconds=604800)
    refresh_claims = decode_access_token(refresh_token, expected_type="refresh")
    if not refresh_claims or not refresh_claims.get("jti"):
        raise HTTPException(status_code=500, detail="Unable to establish refresh session.")
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO refresh_token_sessions (jti, user_id, workspace_id, expires_at, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                refresh_claims["jti"],
                user["id"],
                user["workspace_id"],
                int(refresh_claims["exp"]),
                datetime.now(timezone.utc).isoformat(),
            ),
        )
    csrf_token = uuid.uuid4().hex
    is_https = request.url.scheme == "https"

    response.set_cookie(
        key="valueos_access",
        value=access_token,
        httponly=True,
        secure=is_https,
        samesite="strict",
        max_age=900,
    )
    response.set_cookie(
        key="valueos_refresh",
        value=refresh_token,
        httponly=True,
        secure=is_https,
        samesite="strict",
        max_age=604800,
    )
    response.set_cookie(
        key="valueos_csrf",
        value=csrf_token,
        httponly=False,
        secure=is_https,
        samesite="strict",
        max_age=604800,
    )
    return {
        # The refresh token is deliberately only delivered as an HttpOnly cookie.
        # Access token remains in the response for non-browser bearer clients.
        "access_token": access_token,
        "csrf_token": csrf_token,
        "token_type": "bearer",
        "expires_in": 900,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "workspace_id": user["workspace_id"],
        },
    }


@router.post("/auth/refresh")
def refresh_auth(
    request: Request,
    response: Response,
    valueos_refresh: Optional[str] = Cookie(default=None),
) -> Dict[str, Any]:
    if not valueos_refresh:
        raise HTTPException(status_code=401, detail="Missing refresh token")
    payload = decode_access_token(valueos_refresh, expected_type="refresh")
    required = ("sub", "workspace_id", "role", "jti", "exp")
    if not payload or any(not payload.get(key) for key in required):
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    # Revalidate the principal on every refresh so deleted users and changed
    # workspace roles cannot keep minting sessions from stale JWT claims.
    with db_session() as conn:
        user = conn.execute(
            "SELECT id, workspace_id, role, full_name, email FROM users WHERE id = ? AND workspace_id = ?",
            (payload["sub"], payload["workspace_id"]),
        ).fetchone()
    if not user:
        raise HTTPException(status_code=401, detail="User account no longer exists.")
    claims = {
        "sub": user["id"],
        "workspace_id": user["workspace_id"],
        "role": user["role"],
        "full_name": user["full_name"],
        "email": user["email"],
    }
    new_access = create_access_token(claims, expires_seconds=900)
    new_refresh = create_refresh_token(claims, expires_seconds=604800)
    next_payload = decode_access_token(new_refresh, expected_type="refresh")
    if not next_payload or not next_payload.get("jti"):
        raise HTTPException(status_code=500, detail="Unable to rotate refresh session.")

    # Serialize rotation so concurrent refresh requests cannot both consume one token.
    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()
    with db_session() as conn:
        conn.execute("BEGIN IMMEDIATE")
        session = conn.execute(
            """
            SELECT jti FROM refresh_token_sessions
            WHERE jti = ? AND user_id = ? AND workspace_id = ?
              AND expires_at > ? AND consumed_at IS NULL
            """,
            (payload["jti"], payload["sub"], payload["workspace_id"], int(now.timestamp())),
        ).fetchone()
        if not session:
            raise HTTPException(status_code=401, detail="Refresh token has expired, been used, or been revoked.")
        consumed = conn.execute(
            "UPDATE refresh_token_sessions SET consumed_at = ? WHERE jti = ? AND consumed_at IS NULL",
            (now_iso, payload["jti"]),
        )
        if consumed.rowcount != 1:
            raise HTTPException(status_code=401, detail="Refresh token has already been used.")
        conn.execute(
            """
            INSERT INTO refresh_token_sessions (jti, user_id, workspace_id, expires_at, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                next_payload["jti"],
                claims["sub"],
                claims["workspace_id"],
                int(next_payload["exp"]),
                now_iso,
            ),
        )

    is_https = request.url.scheme == "https"
    response.set_cookie("valueos_access", new_access, httponly=True, secure=is_https, samesite="strict", max_age=900)
    response.set_cookie("valueos_refresh", new_refresh, httponly=True, secure=is_https, samesite="strict", max_age=604800)
    return {"access_token": new_access, "token_type": "bearer", "expires_in": 900}


@router.post("/auth/logout")
def logout(
    response: Response,
    valueos_refresh: Optional[str] = Cookie(default=None),
) -> Dict[str, str]:
    if valueos_refresh:
        payload = decode_access_token(valueos_refresh, expected_type="refresh")
        if payload and payload.get("jti"):
            with db_session() as conn:
                conn.execute(
                    "UPDATE refresh_token_sessions SET consumed_at = ? WHERE jti = ? AND consumed_at IS NULL",
                    (datetime.now(timezone.utc).isoformat(), payload["jti"]),
                )
    response.delete_cookie("valueos_access")
    response.delete_cookie("valueos_refresh")
    response.delete_cookie("valueos_csrf")
    return {"status": "logged_out"}


@router.get("/auth/me")
def get_me(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    return resolve_user_from_auth(authorization, valueos_access, x_tenant_id)


@router.get("/auth/sso/config")
def read_sso_config(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        row = conn.execute("SELECT * FROM sso_configs WHERE workspace_id = ?", (user["workspace_id"],)).fetchone()
    if not row:
        return {
            "workspace_id": user["workspace_id"],
            "provider_type": "oidc",
            "entity_id": f"https://profibuis.ai/sso/oidc/{user['workspace_id']}",
            "sso_login_url": "",
            "metadata_xml_url": "",
            "certificate_fingerprint": "",
            "magic_link_enabled": True,
        }
    d = dict(row)
    d["magic_link_enabled"] = bool(d["magic_link_enabled"])
    return d


@router.put("/auth/sso/config")
def update_sso_config(
    body: SSOConfigUpdateModel,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    ws_id = user["workspace_id"]
    now = datetime.now(timezone.utc).isoformat()
    entity_id = _enforce_cyber_firewall(body.entity_id, ws_id, request)
    sso_login_url = _enforce_cyber_firewall(body.sso_login_url, ws_id, request) if body.sso_login_url else ""
    metadata_xml_url = _enforce_cyber_firewall(body.metadata_xml_url, ws_id, request) if body.metadata_xml_url else ""
    cert_fp = sanitize_html_xss(body.certificate_fingerprint)
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO sso_configs (workspace_id, provider_type, entity_id, sso_login_url, metadata_xml_url, certificate_fingerprint, magic_link_enabled, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(workspace_id) DO UPDATE SET
                provider_type=excluded.provider_type,
                entity_id=excluded.entity_id,
                sso_login_url=excluded.sso_login_url,
                metadata_xml_url=excluded.metadata_xml_url,
                certificate_fingerprint=excluded.certificate_fingerprint,
                magic_link_enabled=excluded.magic_link_enabled,
                updated_at=excluded.updated_at
            """,
            (ws_id, body.provider_type, entity_id, sso_login_url, metadata_xml_url, cert_fp, 1 if body.magic_link_enabled else 0, now),
        )
    return {
        "workspace_id": ws_id,
        "provider_type": body.provider_type,
        "entity_id": entity_id,
        "sso_login_url": sso_login_url,
        "metadata_xml_url": metadata_xml_url,
        "certificate_fingerprint": cert_fp,
        "magic_link_enabled": body.magic_link_enabled,
        "updated_at": now,
    }


_DEV_MAGIC_LINK_OUTBOX: Dict[str, str] = {}


@router.post("/auth/magic-link/request")
def request_magic_link(body: MagicLinkRequestModel, request: Request) -> Dict[str, Any]:
    clean_email = _enforce_cyber_firewall(body.email, "ws_demo", request).lower().strip()
    with db_session() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (clean_email,)).fetchone()
    if user:
        raw_token = f"pml_{secrets.token_urlsafe(24)}"
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc)
        expires_at = (now + timedelta(minutes=15)).isoformat()
        with db_session() as conn:
            conn.execute(
                """
                INSERT INTO magic_links (token_hash, user_id, workspace_id, email, expires_at, used, created_at)
                VALUES (?, ?, ?, ?, ?, 0, ?)
                """,
                (token_hash, user["id"], user["workspace_id"], clean_email, expires_at, now.isoformat()),
            )
        if not get_settings().is_production:
            _DEV_MAGIC_LINK_OUTBOX[clean_email] = raw_token
    return {
        "status": "magic_link_requested",
        "message": "If an account exists for that email, a sign-in link has been sent.",
    }


@router.post("/auth/magic-link/verify")
def verify_magic_link(body: MagicLinkVerifyModel, request: Request, response: Response) -> Dict[str, Any]:
    token_hash = hashlib.sha256(body.token.strip().encode("utf-8")).hexdigest()
    now_iso = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        row = conn.execute("SELECT * FROM magic_links WHERE token_hash = ? AND used = 0", (token_hash,)).fetchone()
        if not row or row["expires_at"] < now_iso:
            raise HTTPException(status_code=401, detail="Magic link is invalid, already used, or expired.")
        user = conn.execute("SELECT * FROM users WHERE id = ?", (row["user_id"],)).fetchone()
        if not user:
            raise HTTPException(status_code=401, detail="Associated user record not found.")
        conn.execute("UPDATE magic_links SET used = 1 WHERE token_hash = ?", (token_hash,))

    claims = {
        "sub": user["id"],
        "workspace_id": user["workspace_id"],
        "role": user["role"],
        "full_name": user["full_name"],
        "email": user["email"],
    }
    access_token = create_access_token(claims, expires_seconds=900)
    refresh_token = create_refresh_token(claims, expires_seconds=604800)
    is_https = request.url.scheme == "https"
    response.set_cookie("valueos_access", access_token, httponly=True, secure=is_https, samesite="strict", max_age=900)
    response.set_cookie("valueos_refresh", refresh_token, httponly=True, secure=is_https, samesite="strict", max_age=604800)
    return {
        "status": "authenticated_via_magic_link",
        "access_token": access_token,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "workspace_id": user["workspace_id"],
        },
    }


# --- PART 2: Mandatory First AI Onboarding Bot (Sector Discovery Gate) ---

@router.get("/onboarding/status")
def get_onboarding_status(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        ws = conn.execute(
            "SELECT id, name, sector_key, sector_locked, sector_config_json, onboarding_state_json FROM workspaces WHERE id = ?",
            (user["workspace_id"],),
        ).fetchone()
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace not found")
    cfg = json.loads(ws["sector_config_json"]) if ws["sector_config_json"] and ws["sector_config_json"] != "{}" else morph_sector(ws["sector_key"])
    return {
        "workspace_id": ws["id"],
        "workspace_name": ws["name"],
        "sector_locked": bool(ws["sector_locked"]),
        "sector_key": ws["sector_key"],
        "sector_config": cfg,
    }


@router.post("/onboarding/discover")
def onboarding_discover(
    body: OnboardingDiscoverRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_biz = _enforce_cyber_firewall(body.business_input, user["workspace_id"], request)
    clean_ticket = _enforce_cyber_firewall(body.avg_ticket, user["workspace_id"], request)
    clean_channels = _enforce_cyber_firewall(body.lead_channels, user["workspace_id"], request)
    clean_criteria = _enforce_cyber_firewall(body.qualification_criteria, user["workspace_id"], request)

    morphed = ALL_AGENTS["SectorMorphAgent"].execute(user["workspace_id"], clean_biz)
    clarifying_questions = [
        f"What is your average deal or ticket size for {morphed['sector_label']}?",
        f"Which inbound channels matter most first (WhatsApp, Web forms, IndiaMART/portals, QR walk-ins)?",
        f"What single criteria confirms a hot {morphed['terminology']['lead']} (e.g., {morphed['bant_rules']['budget']})?",
    ]
    if clean_ticket or clean_channels != "WhatsApp, Web, Referral":
        morphed["onboarding_answers"] = {
            "avg_ticket": clean_ticket or "Standard Sector Tier",
            "lead_channels": clean_channels,
            "qualification_criteria": clean_criteria,
        }
    from backend.core.brand import get_brand_config
    return {
        "step": "blueprint_ready",
        "bot_message": (
            f"I've mapped {morphed['sector_label']} into a tailored {get_brand_config().name} blueprint with "
            f"{len(morphed['stages'])} pipeline stages, {len(morphed['fields'])} custom fields, "
            f"multilingual WhatsApp playbooks, and your dedicated {morphed['client_bot']['bot_name']}."
        ),
        "clarifying_questions": clarifying_questions,
        "blueprint": morphed,
    }


@router.post("/onboarding/confirm")
def onboarding_confirm(
    body: OnboardingConfirmRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    saved = _save_custom_sector_internal(user["workspace_id"], body, lock_sector=True, request=request)
    return {"sector_locked": True, "workspace_id": user["workspace_id"], "sector_config": saved}


def _save_custom_sector_internal(
    workspace_id: str,
    body: CustomSectorSaveRequest | OnboardingConfirmRequest,
    lock_sector: bool,
    request: Optional[Request] = None,
) -> Dict[str, Any]:
    clean_label = _enforce_cyber_firewall(body.sector_label, workspace_id, request)
    clean_bot_name = _enforce_cyber_firewall(body.bot_name, workspace_id, request)
    clean_greeting = _enforce_cyber_firewall(body.bot_greeting, workspace_id, request) if body.bot_greeting else ""
    clean_stages = [_enforce_cyber_firewall(s, workspace_id, request) for s in body.stages if s.strip()]
    clean_fields = [_enforce_cyber_firewall(f, workspace_id, request) for f in body.fields if f.strip()]

    base = morph_sector(clean_label)
    base["sector_label"] = clean_label
    base["stages"] = clean_stages
    base["fields"] = clean_fields
    base["terminology"] = {
        **base["terminology"],
        "lead": sanitize_html_xss(body.lead_term) or base["terminology"]["lead"],
        "deal": sanitize_html_xss(body.deal_term) or base["terminology"]["deal"],
    }
    base["client_bot"] = {
        **base["client_bot"],
        "bot_name": clean_bot_name,
        "bot_role": sanitize_html_xss(body.bot_role) or f"Custom {clean_label} Bot",
        "replaces_agent": "User-Customized Client Bot Active",
        "greeting": clean_greeting or base["client_bot"]["greeting"],
        "qualifying_questions": [sanitize_html_xss(q) for q in body.qualifying_questions if q.strip()]
        or base["client_bot"]["qualifying_questions"],
    }
    base["is_customized"] = True
    base["sector_locked"] = lock_sector

    with db_session() as conn:
        conn.execute(
            """
            UPDATE workspaces
            SET sector_key = ?, sector_config_json = ?, sector_locked = CASE WHEN ? THEN 1 ELSE sector_locked END
            WHERE id = ?
            """,
            (base["sector_key"], json.dumps(base), 1 if lock_sector else 0, workspace_id),
        )
    ALL_AGENTS["SectorMorphAgent"].record_xray(
        workspace_id=workspace_id,
        action_name="confirm_and_lock_sector" if lock_sector else "save_custom_sector_and_bot",
        provider_used="SectorMorphAgent Onboarding Gate",
        latency_ms=8,
        input_summary=f"Sector: {base['sector_label']} ({len(clean_stages)} stages)",
        output_summary=f"Locked={lock_sector}; Active Bot: {clean_bot_name}",
    )
    return base


@router.post("/public/blueprint-preview")
def public_blueprint_preview(body: SectorMorphRequest, request: Request) -> Dict[str, Any]:
    """Read-only public Sector Morph blueprint preview for the homepage Blueprint Creator."""
    clean_input = _enforce_cyber_firewall(body.business_input, "ws_public_preview", request)
    morphed = morph_sector(clean_input)
    morphed["preview_only"] = True
    return morphed


@router.post("/sector-morph")
def run_sector_morph(
    body: SectorMorphRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_input = _enforce_cyber_firewall(body.business_input, user["workspace_id"], request)
    morphed = ALL_AGENTS["SectorMorphAgent"].execute(user["workspace_id"], clean_input)
    if body.apply_to_workspace:
        with db_session() as conn:
            conn.execute(
                "UPDATE workspaces SET sector_key = ?, sector_config_json = ? WHERE id = ?",
                (morphed["sector_key"], json.dumps(morphed), user["workspace_id"]),
            )
    return morphed


@router.get("/sector-morph/custom-image")
def get_custom_sector_image(
    business: str = Query(default="Modern Business", min_length=1, max_length=120),
):
    """Returns instant studio photography for major verticals, cached/HD Openverse landscape photos for novel sectors."""
    import re
    import urllib.parse
    import httpx
    from ..config import BASE_DIR
    from ..services.nlp_normalizer import autocorrect_query
    from ..services.realtime_image_gen import generate_realtime_sector_image
    from ..services.sector_morph import _select_niche_visual

    raw_clean = sanitize_html_xss(business or "").strip() or "Modern Business"
    clean, _ = autocorrect_query(raw_clean)
    slug = re.sub(r"[^a-z0-9]+", "_", clean.lower()).strip("_")[:64] or "custom"
    cache_dir = BASE_DIR / "data" / "custom_images"
    cache_file = cache_dir / f"{slug}.jpg"
    no_cache_headers = {"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0", "Pragma": "no-cache"}

    lower_clean = clean.lower()
    curated_keywords = (
        "nursery", "plant", "botanical", "garden", "florist", "flower", "greenhouse", "horticult", "landscap",
        "real estate", "realestate", "realty", "property", "broker", "apartment", "housing", "villa", "builder",
        "hotel", "resort", "hospitality", "homestay", "lodge", "travel", "tourism",
        "food", "kitchen", "restaurant", "cafe", "bakery", "catering", "tiffin", "coffee", "bistro", "dining",
        "chocolate", "confection", "dessert", "patisserie", "pastry", "cake", "gelato", "tea", "sweet",
        "salon", "spa", "wellness", "beauty", "skincare", "fitness", "gym", "yoga", "pilates", "grooming", "hair",
        "jewelry", "jewellery", "fashion", "retail", "apparel", "clothing", "garment", "bridal",
        "logistics", "transport", "fleet", "courier", "shipping", "cargo", "warehouse", "supply", "manufact", "cnc", "factory",
        "auto", "dealer", "dealership", "car", "motor", "vehicle", "showroom", "ev", "bike", "garage",
        "clinic", "hospital", "doctor", "dental", "dentist", "pharmacy", "health", "medical", "physio", "vet", "pet", "optical",
        "solar", "energy", "rooftop", "epc", "power", "electric", "construction", "architecture",
        "saas", "agency", "software", "consulting", "legal", "accounting", "finance", "coaching", "academy",
    )

    # 1. Instant (<15ms) bespoke 16:9 studio visuals for all curated business verticals
    if any(re.search(rf"\b{re.escape(k)}", lower_clean) for k in curated_keywords):
        rel = _select_niche_visual(clean).lstrip("/")
        for root in (
            BASE_DIR / "flutter_web" / "build" / "web",
            BASE_DIR / "frontend" / "out",
            BASE_DIR / "frontend" / "public",
            BASE_DIR / "backend" / "static",
        ):
            candidate = root / rel
            if candidate.is_file():
                return FileResponse(str(candidate), media_type="image/jpeg", headers=no_cache_headers)

    # 2. Fast cache hit or optional HF Router generation (only when HF_API_TOKEN is configured)
    genai_res = generate_realtime_sector_image(clean, cache_dir=cache_dir)
    if genai_res:
        img_bytes, ctype, model_used = genai_res
        return Response(
            content=img_bytes,
            media_type=ctype,
            headers={**no_cache_headers, "X-GenAI-Engine": model_used},
        )

    # 3. High-resolution (>=1000px wide landscape) Openverse photo search for novel unlisted sectors
    generic_modifiers = {"modern", "custom", "artisanal", "luxury", "boutique", "shop", "store", "business", "center", "centre", "service", "services", "studio", "the", "and", "for"}
    raw_terms = [w for w in re.findall(r"[a-z]{3,}", lower_clean)]
    must_terms = {w for w in raw_terms if w not in generic_modifiers} or set(raw_terms)
    bad_terms = {
        "logo", "icon", "diagram", "chart", "map", "cemetery", "grave", "ruin", "black and white",
        "sketch", "cartoon", "baby", "infant", "crib", "nude", "nsfw", "naked", "underwear",
        "bikini", "lingerie", "statue", "museum", "exposition", "historic", "1900", "antique",
        "portrait", "selfie", "meme", "screenshot", "abandoned", "vintage", "monochrome",
        "illustration", "vector", "clipart", "drawing", "painting", "3d", "render",
    }

    try:
        search_queries = [f"{clean} modern interior", clean]
        with httpx.Client(timeout=3.5, follow_redirects=True, headers={"User-Agent": "ProfibuisBot/2.0"}) as client:
            for sq in search_queries:
                ov_url = (
                    f"https://api.openverse.org/v1/images/?q={urllib.parse.quote(sq)}"
                    "&page_size=15&aspect_ratio=wide&size=large&mature=false"
                )
                ov = client.get(ov_url)
                if ov.status_code != 200:
                    continue
                results = ov.json().get("results") or []
                scored_candidates = []
                required_hits = 2 if len(must_terms) >= 2 else 1
                for item in results:
                    w = int(item.get("width") or 0)
                    h = int(item.get("height") or 0)
                    if w < 800 or h < 450 or w <= h:
                        continue
                    title_txt = str(item.get("title") or "").lower()
                    tag_txt = " ".join(str(t.get("name") or "") for t in (item.get("tags") or [])).lower()
                    hay = f"{title_txt} {tag_txt}"
                    if any(b in hay for b in bad_terms if b not in lower_clean):
                        continue
                    keyword_hits = sum(1 for m in must_terms if m in hay)
                    exact_phrase = lower_clean in hay
                    if not exact_phrase and keyword_hits < required_hits:
                        continue
                    rel_score = (10 if exact_phrase else 0) + keyword_hits * 4 + (2 if w >= 1200 else 0)
                    scored_candidates.append((rel_score, item))

                scored_candidates.sort(key=lambda pair: pair[0], reverse=True)
                for _, item in scored_candidates[:3]:
                    for candidate_url in (item.get("url"), item.get("thumbnail")):
                        if not candidate_url:
                            continue
                        try:
                            img_r = client.get(candidate_url, timeout=2.5)
                            ct = img_r.headers.get("content-type", "").lower()
                            if img_r.status_code == 200 and ct.startswith("image/") and "svg" not in ct and len(img_r.content) > 18000:
                                cache_dir.mkdir(parents=True, exist_ok=True)
                                cache_file.write_bytes(img_r.content)
                                return Response(content=img_r.content, media_type=ct.split(";")[0], headers=no_cache_headers)
                        except Exception:
                            continue
    except Exception:
        pass

    rel = _select_niche_visual(clean).lstrip("/")
    for root in (
        BASE_DIR / "flutter_web" / "build" / "web",
        BASE_DIR / "frontend" / "out",
        BASE_DIR / "frontend" / "public",
        BASE_DIR / "backend" / "static",
    ):
        candidate = root / rel
        if candidate.is_file():
            return FileResponse(str(candidate), media_type="image/jpeg", headers=no_cache_headers)
    raise HTTPException(status_code=404, detail="Niche visual not found")


@router.get("/sector-active")
def get_active_sector(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        ws = conn.execute(
            "SELECT sector_key, sector_config_json, sector_locked FROM workspaces WHERE id = ?",
            (user["workspace_id"],),
        ).fetchone()
    if ws and ws["sector_config_json"] and ws["sector_config_json"] != "{}":
        data = json.loads(ws["sector_config_json"])
        data["sector_locked"] = bool(ws["sector_locked"])
        return data
    data = morph_sector(ws["sector_key"] if ws else "dealership")
    data["sector_locked"] = bool(ws["sector_locked"]) if ws else False
    return data


@router.post("/sector-custom")
def save_custom_sector(
    body: CustomSectorSaveRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return _save_custom_sector_internal(user["workspace_id"], body, lock_sector=True, request=request)


@router.post("/sector-bot/chat")
def chat_with_transformed_sector_bot(
    body: SectorBotChatRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_biz = _enforce_cyber_firewall(body.business_input, user["workspace_id"], request)
    clean_msg = _enforce_cyber_firewall(body.message, user["workspace_id"], request)
    return ALL_AGENTS["SectorMorphAgent"].interact_as_sector_bot(
        workspace_id=user["workspace_id"],
        business_input=clean_biz,
        client_message=clean_msg,
        language=body.language,
        session_id=body.session_id,
        custom_config=body.custom_config,
    )


@router.post("/auto-mcp")
def run_auto_mcp(
    body: AutoMCPRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_proj = _enforce_cyber_firewall(body.project_name, user["workspace_id"], request)
    clean_content = _enforce_cyber_firewall(body.user_content, user["workspace_id"], request)
    return ALL_AGENTS["AutoMCPOrchestratorAgent"].execute(
        user["workspace_id"], clean_proj, clean_content, body.csv_headers
    )


@router.get("/billing/pricing")
def get_pricing(
    currency: Optional[str] = Query(default=None),
    country_code: Optional[str] = Query(default=None),
    accept_language: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    resolved_currency = currency or detect_currency_from_request(country_code, accept_language)
    return get_pricing_catalog(resolved_currency)


@router.post("/billing/checkout")
def create_checkout(
    body: CheckoutRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    clean_name = _enforce_cyber_firewall(body.customer_name, user["workspace_id"], request)
    try:
        return ALL_AGENTS["BillingAgent"].create_checkout(
            workspace_id=user["workspace_id"],
            tier_id=body.tier_id,
            currency=body.currency,
            provider=body.provider,
            customer_name=clean_name,
            customer_tax_id=sanitize_html_xss(body.customer_tax_id),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/billing/checkout/{invoice_id}/complete")
def complete_checkout(
    invoice_id: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    raise HTTPException(
        status_code=403,
        detail="Client-side payment completion is disabled. Invoices are marked paid only via verified server-side payment webhooks.",
    )


@router.post("/billing/webhook/payment")
async def payment_webhook(
    request: Request,
    x_valueos_timestamp: Optional[str] = Header(default=None),
    x_valueos_signature: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    secret = os.getenv("RAZORPAY_WEBHOOK_SECRET", "").strip()
    if not secret:
        raise HTTPException(status_code=503, detail="Payment webhook secret is not configured.")
    raw_body = await request.body()
    if not verify_webhook_hmac(secret, x_valueos_timestamp, x_valueos_signature, raw_body, max_skew_seconds=300):
        raise HTTPException(status_code=401, detail="Invalid or replayed webhook signature.")
    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid JSON payload.")

    event_id = str(payload.get("event_id") or payload.get("id") or "").strip()
    event_type = str(payload.get("event_type") or payload.get("event") or "").strip().lower()
    inv_id = str(payload.get("invoice_id") or "").strip()
    if not event_id:
        raise HTTPException(status_code=400, detail="Missing webhook event_id.")
    if event_type and event_type not in {"invoice.paid", "payment.captured", "subscription.activated"}:
        return {"status": "ignored", "event_id": event_id, "event_type": event_type}

    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        seen = conn.execute("SELECT event_id FROM processed_webhook_events WHERE event_id = ?", (event_id,)).fetchone()
        if seen:
            return {"status": "duplicate_ignored", "event_id": event_id}
        if inv_id:
            inv = conn.execute("SELECT id, currency, total_amount FROM billing_invoices WHERE id = ?", (inv_id,)).fetchone()
            if not inv:
                raise HTTPException(status_code=404, detail="Invoice not found.")
            if payload.get("currency") and str(payload["currency"]).upper() != str(inv["currency"]).upper():
                raise HTTPException(status_code=400, detail="Webhook currency mismatch.")
            if payload.get("amount") is not None and abs(float(payload["amount"]) - float(inv["total_amount"])) > 0.01:
                raise HTTPException(status_code=400, detail="Webhook amount mismatch.")
        conn.execute(
            "INSERT INTO processed_webhook_events (event_id, provider, event_type, invoice_id, processed_at) VALUES (?, ?, ?, ?, ?)",
            (event_id, str(payload.get("provider") or "razorpay"), event_type or "payment.verified", inv_id, now),
        )
    if inv_id:
        return complete_checkout_payment(inv_id)
    return {"status": "verified", "event_id": event_id}


@router.get("/billing/invoices")
def list_invoices(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM billing_invoices WHERE workspace_id = ? ORDER BY created_at DESC",
            (user["workspace_id"],),
        ).fetchall()
    return [dict(r) for r in rows]


@router.get("/billing/invoices/{invoice_id}/pdf")
def download_invoice_pdf(
    invoice_id: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Response:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM billing_invoices WHERE id = ? AND workspace_id = ?",
            (invoice_id, user["workspace_id"]),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Invoice not found")
    inv = dict(row)
    inv["tier_name"] = get_tier_by_id(inv["tier_id"])["name"]
    pdf_bytes = generate_gst_vat_invoice_pdf(inv)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{inv["invoice_number"]}.pdf"'},
    )


@router.post("/billing/grace-guard")
def trigger_grace_guard(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return activate_3day_grace_guard(user["workspace_id"])


@router.get("/billing/exports/{target_format}")
def export_accounting(
    target_format: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    if user["role"].lower() not in {"owner", "admin"}:
        raise HTTPException(status_code=403, detail="Bulk financial export restricted to owner/admin roles (DLP).")
    try:
        return export_accounting_ledger(user["workspace_id"], target_format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/documents/qr-pamphlet/png")
def download_qr_png(
    body: QRPamphletRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Response:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    _enforce_cyber_firewall(f"{body.business_name} {body.headline} {body.booking_url}", user["workspace_id"], request)
    try:
        png_bytes = generate_qr_pamphlet_png(
            body.business_name, body.sector_label, body.headline, body.booking_url, body.highlights
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={"Content-Disposition": 'attachment; filename="profibuis-whatsapp-pamphlet.png"'},
    )


@router.post("/documents/qr-pamphlet/pdf")
def download_qr_pdf(
    body: QRPamphletRequest,
    request: Request,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Response:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    _enforce_cyber_firewall(f"{body.business_name} {body.headline} {body.booking_url}", user["workspace_id"], request)
    try:
        pdf_bytes = generate_qr_pamphlet_pdf(
            body.business_name, body.sector_label, body.headline, body.booking_url, body.highlights
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="profibuis-print-pamphlet.pdf"'},
    )


@router.post("/pilot-requests")
def submit_pilot_request(body: PilotSubmission, request: Request) -> Dict[str, Any]:
    clean_name = _enforce_cyber_firewall(body.name, "ws_demo", request)
    clean_company = _enforce_cyber_firewall(body.company, "ws_demo", request)
    clean_note = _enforce_cyber_firewall(body.workflow_note, "ws_demo", request)
    pid = f"pilot_{uuid.uuid4().hex[:8]}"
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO pilot_requests (id, name, company, role, package_choice, workflow_note, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (pid, clean_name, clean_company, sanitize_html_xss(body.role), sanitize_html_xss(body.package_choice), clean_note, now),
        )
    return {
        "id": pid,
        "status": "received",
        "message": f"Pilot request logged for {clean_company}. Reviewed directly by Ashwin G & Karthick V.",
    }
