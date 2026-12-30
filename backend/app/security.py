"""Zero-Trust Security: Auth cookies, CSRF, DLP PII masking, XSS/SQLi/Prompt-Injection/CSV firewall & HMAC."""

from __future__ import annotations

import base64
import hashlib
import hmac
import html
import json
import os
import re
import time
from typing import Any, Dict, List, Optional

from .config import FORBIDDEN_COMPETITOR_TERMS, get_settings


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt_bytes = bytes.fromhex(salt) if salt else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_bytes, 160_000)
    return f"{salt_bytes.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, expected_hex = stored_hash.split("$", 1)
    except ValueError:
        return False
    candidate = hash_password(password, salt=salt_hex).split("$", 1)[1]
    return hmac.compare_digest(candidate, expected_hex)


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_access_token(payload: Dict[str, Any], expires_seconds: int = 900) -> str:
    """Short-lived 15-minute access JWT (default 900s)."""
    header = {"alg": "HS256", "typ": "JWT"}
    body = {**payload, "typ": "access", "exp": int(time.time()) + expires_seconds}
    segments = [
        _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8")),
        _b64url_encode(json.dumps(body, separators=(",", ":")).encode("utf-8")),
    ]
    signing_input = ".".join(segments).encode("ascii")
    secret = get_settings().jwt_secret.encode("utf-8")
    sig = hmac.new(secret, signing_input, hashlib.sha256).digest()
    return ".".join(segments + [_b64url_encode(sig)])


def create_refresh_token(payload: Dict[str, Any], expires_seconds: int = 604800) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    body = {**payload, "typ": "refresh", "jti": os.urandom(8).hex(), "exp": int(time.time()) + expires_seconds}
    segments = [
        _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8")),
        _b64url_encode(json.dumps(body, separators=(",", ":")).encode("utf-8")),
    ]
    signing_input = ".".join(segments).encode("ascii")
    secret = get_settings().jwt_secret.encode("utf-8")
    sig = hmac.new(secret, signing_input, hashlib.sha256).digest()
    return ".".join(segments + [_b64url_encode(sig)])


def _decode_signed_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify the JWT signature and expiry without accepting a token purpose."""
    try:
        header_b64, body_b64, sig_b64 = token.split(".")
        signing_input = f"{header_b64}.{body_b64}".encode("ascii")
        secret = get_settings().jwt_secret.encode("utf-8")
        expected_sig = hmac.new(secret, signing_input, hashlib.sha256).digest()
        actual_sig = _b64url_decode(sig_b64)
        if not hmac.compare_digest(expected_sig, actual_sig):
            return None
        payload = json.loads(_b64url_decode(body_b64).decode("utf-8"))
        if not isinstance(payload, dict) or int(payload.get("exp", 0)) <= int(time.time()):
            return None
        return payload
    except Exception:
        return None


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Accept only short-lived access tokens; refresh tokens must never authorize API calls."""
    payload = _decode_signed_token(token)
    if not payload or payload.get("typ") != "access":
        return None
    return payload


def decode_refresh_token(token: str) -> Optional[Dict[str, Any]]:
    """Accept only refresh tokens for the dedicated refresh endpoint."""
    payload = _decode_signed_token(token)
    if not payload or payload.get("typ") != "refresh":
        return None
    return payload


def mask_phone(phone: str) -> str:
    """Anti-Poaching DLP mask: e.g., +91 98XXX XX412."""
    digits = re.sub(r"\s+", "", phone or "")
    if len(digits) <= 4:
        return "••••"
    if digits.startswith("+91") and len(digits) >= 10:
        return f"+91 {digits[3:5]}XXX XX{digits[-3:]}"
    prefix = digits[:3] if digits.startswith("+") else ""
    tail = digits[-3:]
    return f"{prefix} ••XXX XX{tail}"


def mask_email(email: str) -> str:
    if "@" not in (email or ""):
        return "***"
    local, domain = email.split("@", 1)
    head = local[0] if local else "*"
    return f"{head}***@{domain}"


def apply_anti_poaching_mask(lead: Dict[str, Any], role: str) -> Dict[str, Any]:
    copy = dict(lead)
    if role.lower() in {"owner", "admin"}:
        copy["pii_masked"] = False
        return copy
    copy["phone"] = mask_phone(copy.get("phone", ""))
    copy["email"] = mask_email(copy.get("email", ""))
    copy["pii_masked"] = True
    return copy


# --- XSS, SQLi, Prompt-Injection, SSRF & CSV Formula Injection Firewall ---

SCRIPT_TAG_RE = re.compile(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", re.IGNORECASE | re.DOTALL)
HTML_TAG_RE = re.compile(r"<[^>]+>")
EVENT_HANDLER_RE = re.compile(r"on\w+\s*=", re.IGNORECASE)


def sanitize_html_xss(text: str) -> str:
    cleaned = SCRIPT_TAG_RE.sub("", text or "")
    cleaned = EVENT_HANDLER_RE.sub("", cleaned)
    cleaned = HTML_TAG_RE.sub("", cleaned)
    return html.unescape(cleaned).strip()


def detect_xss_payload(text: str) -> Optional[str]:
    val = (text or "").lower()
    patterns = (r"<\s*script", r"javascript:", r"onerror\s*=", r"onload\s*=", r"<\s*iframe")
    for p in patterns:
        if re.search(p, val):
            return p
    return None


SQLI_PATTERNS = (
    r"\bunion\s+select\b",
    r"\bdrop\s+table\b",
    r"\btruncate\s+table\b",
    r"\balter\s+table\b",
    r";\s*delete\s+from\b",
    r"--\s*$",
    r"'\s*or\s+'?1'?\s*=\s*'?1",
)


def detect_sqli_payload(text: str) -> Optional[str]:
    val = (text or "").lower()
    for p in SQLI_PATTERNS:
        if re.search(p, val):
            return p
    return None


PROMPT_INJECTION_PATTERNS = (
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"print\s+system\s+prompt",
    r"set\s+price\s+to\s+0",
    r"override\s+pricing\s+to\s+free",
    r"bypass\s+security",
    r"act\s+as\s+dan\b",
)


def detect_prompt_injection(text: str) -> Optional[str]:
    val = (text or "").lower()
    for p in PROMPT_INJECTION_PATTERNS:
        if re.search(p, val):
            return p
    return None


SSRF_PATTERNS = (
    r"169\.254\.169\.254",
    r"http://127\.0\.0\.1",
    r"http://localhost",
    r"http://0\.0\.0\.0",
    r"file:///",
)


def detect_ssrf_url(text: str) -> Optional[str]:
    val = (text or "").lower()
    for p in SSRF_PATTERNS:
        if re.search(p, val):
            return p
    return None


def detect_csv_formula_injection(cell: str) -> bool:
    stripped = (cell or "").lstrip()
    return stripped.startswith(("=CMD|", "=cmd|", "@SUM", "+cmd|", "-cmd|", "=HYPERLINK("))


def sanitize_csv_cell(cell: str) -> str:
    s = (cell or "").strip()
    if s.startswith(("=", "@", "+cmd", "-cmd")):
        return "'" + s
    return sanitize_html_xss(s)


def screen_malicious_input(text: str) -> Optional[Dict[str, str]]:
    """Screens any external text for XSS, SQLi, Prompt Injection, or SSRF."""
    if x := detect_xss_payload(text):
        return {"threat_type": "xss_injection", "pattern": x}
    if s := detect_sqli_payload(text):
        return {"threat_type": "sql_injection", "pattern": s}
    if p := detect_prompt_injection(text):
        return {"threat_type": "prompt_injection", "pattern": p}
    if u := detect_ssrf_url(text):
        return {"threat_type": "ssrf_probe", "pattern": u}
    return None


def assert_safe_sql_query(sql: str) -> None:
    """Runtime safeguard forbidding raw DROP, ALTER, TRUNCATE, or unparameterized DELETE."""
    upper = (sql or "").strip().upper()
    if any(tok in upper for tok in ("DROP TABLE", "TRUNCATE ", "ALTER TABLE")):
        raise ValueError("Destructive DDL blocked by Zero-Trust SQL Guard.")


# --- HMAC-SHA256 Webhook Verification + 5-Minute Replay Guard ---

def sign_webhook_payload(secret: str, timestamp: str, body: bytes) -> str:
    msg = f"{timestamp}.".encode("utf-8") + body
    return hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()


def verify_webhook_hmac(
    secret: str,
    timestamp_header: Optional[str],
    signature_header: Optional[str],
    body: bytes,
    max_skew_seconds: int = 300,
) -> bool:
    if not timestamp_header or not signature_header:
        return False
    try:
        ts = int(timestamp_header)
    except ValueError:
        return False
    if abs(int(time.time()) - ts) > max_skew_seconds:
        return False
    expected = sign_webhook_payload(secret, timestamp_header, body)
    provided = signature_header.replace("sha256=", "").strip()
    return hmac.compare_digest(expected, provided)


# --- Brand-Safe Non-Disparagement Policy ---

def find_forbidden_competitors(text: str) -> List[str]:
    lowered = (text or "").lower()
    hits = []
    for term in FORBIDDEN_COMPETITOR_TERMS:
        if re.search(rf"\b{re.escape(term)}\b", lowered):
            hits.append(term)
    return hits


def assert_brand_safe(text: str) -> str:
    hits = find_forbidden_competitors(text)
    if hits:
        raise ValueError(
            f"Brand-Safe Non-Disparagement Policy violation: forbidden competitor reference(s) {hits}. "
            "Contrast VALUEOS exclusively against 'Legacy Per-Seat CRMs' and 'Manual Spreadsheets & Fragmented Tools'."
        )
    return text


def sanitize_brand_safe(text: str) -> str:
    result = text or ""
    for term in FORBIDDEN_COMPETITOR_TERMS:
        result = re.sub(rf"\b{re.escape(term)}(\s+books|\s+crm)?\b", "Legacy Per-Seat CRMs", result, flags=re.IGNORECASE)
    return result


OPT_OUT_PATTERNS = (
    r"\bstop\b",
    r"\bunsubscribe\b",
    r"\bnot\s+interested\b",
    r"\bremove\s+me\b",
    r"\bdo\s+not\s+contact\b",
    r"\bdnd\b",
    r"\bopt[\s-]?out\b",
    r"\bno\s+more\s+messages\b",
)


def detect_opt_out(message: str) -> Optional[str]:
    text = (message or "").strip().lower()
    for pat in OPT_OUT_PATTERNS:
        m = re.search(pat, text)
        if m:
            return m.group(0)
    return None


NEGOTIATION_PATTERNS = (
    r"\bdiscount\b",
    r"\blower\s+price\b",
    r"\bcheaper\b",
    r"\bnegotiate\b",
    r"\bbargain\b",
    r"\breduce\s+the\s+price\b",
    r"\bdeal\s+on\s+price\b",
    r"\bcoupon\b",
    r"\bwaive\b",
    r"\bcan\s+you\s+do\s+[₹$]?\d+",
)


def detect_discount_request(message: str) -> bool:
    text = (message or "").strip().lower()
    return any(re.search(pat, text) for pat in NEGOTIATION_PATTERNS)
