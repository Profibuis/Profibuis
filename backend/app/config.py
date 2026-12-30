"""Core configuration and non-negotiable brand/pricing constants for VALUEOS."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from backend.core.brand import DEFAULT_FOUNDERS, get_brand_config

BASE_DIR = Path(__file__).resolve().parents[2]

_BRAND = get_brand_config()
PRODUCT_NAME = _BRAND.name
PRODUCT_CATEGORY = _BRAND.category
OFFICIAL_POSITIONING = _BRAND.to_dict()["full_positioning"]
FOUNDERS = DEFAULT_FOUNDERS

# Section 0.6: Brand-Safe Non-Disparagement Policy (CRITICAL)
FORBIDDEN_COMPETITOR_TERMS: tuple[str, ...] = (
    "zoho",
    "salesforce",
    "hubspot",
    "pipedrive",
    "freshsales",
    "attio",
    "clay",
)

APPROVED_COMPARISON_BENCHMARKS: tuple[str, ...] = (
    "Legacy Per-Seat CRMs",
    "Manual Spreadsheets & Fragmented Tools",
)

SUPPORTED_CURRENCIES: Dict[str, Dict[str, object]] = {
    "INR": {"symbol": "₹", "code": "INR", "rate_from_usd": 52.0, "tax_label": "GST (18%)", "tax_rate": 0.18},
    "USD": {"symbol": "$", "code": "USD", "rate_from_usd": 1.0, "tax_label": "VAT/Tax (0%)", "tax_rate": 0.0},
    "EUR": {"symbol": "€", "code": "EUR", "rate_from_usd": 0.92, "tax_label": "EU VAT (20%)", "tax_rate": 0.20},
    "GBP": {"symbol": "£", "code": "GBP", "rate_from_usd": 0.79, "tax_label": "UK VAT (20%)", "tax_rate": 0.20},
    "AED": {"symbol": "AED ", "code": "AED", "rate_from_usd": 3.67, "tax_label": "UAE VAT (5%)", "tax_rate": 0.05},
}

# Public pricing mirrors frontend/src/lib/catalog.ts. Keep the internal historical
# trial record out of the public catalogue so clients never see it as a sellable plan.
INTERNAL_TRIAL_TIER: Dict[str, object] = {
    "id": "tier_0_trial",
    "code": "Internal Trial",
    "name": "Internal Trial",
    "billing_cycle": "internal",
    "max_users": 5,
    "prices": {"INR": 999, "USD": 19, "EUR": 18, "GBP": 15, "AED": 70},
    "badge": "Internal migration compatibility",
    "highlights": ["Historical trial-credit ledger compatibility"],
}

PRICING_TIERS: List[Dict[str, object]] = [
    {
        "id": "tier_basic",
        "code": "Basic",
        "name": "Basic",
        "billing_cycle": "monthly",
        "max_users": 3,
        "prices": {"INR": 599, "USD": 9, "EUR": 8, "GBP": 7, "AED": 33},
        "badge": "Flat Workspace Plan",
        "highlights": [
            "Up to 3 users included",
            "Core CRM: Leads, Contacts, Companies & Pipeline",
            "Tasks, Notes, Custom Fields & Search",
            "Role-based access and tenant isolation",
        ],
    },
    {
        "id": "tier_growth",
        "code": "Growth",
        "name": "Growth",
        "billing_cycle": "monthly",
        "max_users": 8,
        "prices": {"INR": 999, "USD": 15, "EUR": 14, "GBP": 12, "AED": 55},
        "badge": "Growing Teams",
        "highlights": [
            "Up to 8 users included",
            "Conversations, Campaigns and QR Studio",
            "Pipeline alerts and follow-up reminders",
            "Human-in-the-loop approval gates",
        ],
    },
    {
        "id": "tier_professional",
        "code": "Professional",
        "name": "Professional",
        "billing_cycle": "monthly",
        "max_users": 20,
        "prices": {"INR": 1999, "USD": 29, "EUR": 27, "GBP": 23, "AED": 106},
        "badge": "Most Popular",
        "highlights": [
            "Up to 20 users included",
            "Scout discovery and lead intelligence",
            "Workflow Studio and durable job queues",
            "Aegis privacy masking and audit logs",
        ],
    },
    {
        "id": "tier_business",
        "code": "Business",
        "name": "Business",
        "billing_cycle": "monthly",
        "max_users": 50,
        "prices": {"INR": 2999, "USD": 45, "EUR": 41, "GBP": 35, "AED": 165},
        "badge": "Multi-Team Operations",
        "highlights": [
            "Up to 50 users included",
            "Business Intelligence, Analytics and Reports",
            "API access, integrations and exports",
            "Dedicated Sandbox QA controls",
        ],
    },
    {
        "id": "tier_enterprise",
        "code": "Enterprise",
        "name": "Enterprise",
        "billing_cycle": "custom",
        "max_users": -1,
        "prices": {"INR": 0, "USD": 0, "EUR": 0, "GBP": 0, "AED": 0},
        "badge": "Self-Hosted / Dedicated",
        "highlights": [
            "Custom user allowance and deployment",
            "Isolated workspace, security and audit controls",
            "Optional private GPU worker for Morph and local inference",
            "Custom integration scope and SLA terms",
        ],
    },
]

LEGACY_TIER_ALIASES: Dict[str, str] = {
    "tier_1_starter": "tier_basic",
    "tier_2_growth": "tier_growth",
    "tier_3_scale_pro": "tier_professional",
    "tier_4_ultra_pro": "tier_business",
}

SUPPORTED_LANGUAGES: List[Dict[str, str]] = [
    {"code": "en", "name": "English"},
    {"code": "ta", "name": "Tamil"},
    {"code": "hi", "name": "Hindi"},
    {"code": "ml", "name": "Malayalam"},
    {"code": "te", "name": "Telugu"},
    {"code": "kn", "name": "Kannada"},
    {"code": "ar", "name": "Arabic"},
    {"code": "es", "name": "Spanish"},
    {"code": "fr", "name": "French"},
    {"code": "de", "name": "German"},
]


@dataclass
class Settings:
    runtime_mode: str = os.getenv("RUNTIME_MODE", "native_lite")
    database_path: str = os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "valueos.db"))
    database_url: str = os.getenv("DATABASE_URL", "")
    redis_url: str = os.getenv("REDIS_URL", "")
    jwt_secret: str = os.getenv("SESSION_SECRET") or os.getenv("PROFIBUIS_JWT_SECRET") or os.getenv(
        "VALUEOS_JWT_SECRET", "valueos-dev-change-this-secret-in-production-2026"
    )
    admin_email: str = os.getenv("ADMIN_EMAIL") or os.getenv("VALUEOS_ADMIN_EMAIL", "ashwin@valueos.ai")
    admin_password: str = os.getenv("ADMIN_PASSWORD") or os.getenv("VALUEOS_ADMIN_PASSWORD", "ValueOS@2026!")
    public_base_url: str = os.getenv("PUBLIC_BASE_URL", "http://127.0.0.1:8000")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    cerebras_api_key: str = os.getenv("CEREBRAS_API_KEY", "")
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    ollama_api_base: str = os.getenv("OLLAMA_API_BASE", "http://localhost:11434")
    razorpay_key_id: str = os.getenv("RAZORPAY_KEY_ID", "")
    razorpay_key_secret: str = os.getenv("RAZORPAY_KEY_SECRET", "")
    stripe_secret_key: str = os.getenv("STRIPE_SECRET_KEY", "")


    # Deployment environment: "production" hides /docs, /redoc & /openapi.json, disables test-only
    # headers, and replaces every development default secret with a generated, persisted one.
    env: str = (os.getenv("ENVIRONMENT") or os.getenv("ENV") or os.getenv("PROFIBUIS_ENV") or "development").strip().lower()
    # Custom domain binding (one step once you buy your .com): e.g. CUSTOM_DOMAIN=profibuis.com
    custom_domain: str = os.getenv("CUSTOM_DOMAIN", "").strip().lower()

    @property
    def is_production(self) -> bool:
        return self.env in {"production", "prod"}

    @property
    def docs_url(self) -> str | None:
        return None if self.is_production else "/docs"

    @property
    def redoc_url(self) -> str | None:
        return None if self.is_production else "/redoc"

    @property
    def openapi_url(self) -> str | None:
        return None if self.is_production else "/openapi.json"

    def public_origins(self) -> List[str]:
        """Origins this deployment is served from (used for CORS & CSP)."""
        origins: List[str] = []
        base = (self.public_base_url or "").rstrip("/")
        if base.startswith("http"):
            origins.append(base)
        if self.custom_domain:
            origins.append(f"https://{self.custom_domain}")
            if not self.custom_domain.startswith("www."):
                origins.append(f"https://www.{self.custom_domain}")
        return origins

    def __post_init__(self) -> None:
        if not self.is_production:
            return
        if _is_weak_secret(self.jwt_secret, minimum_length=32):
            self.jwt_secret = _persisted_secret(".jwt_secret", 48)
        if _is_weak_secret(self.admin_password, minimum_length=14):
            self.admin_password = _persisted_secret(".admin_initial_password", 24, announce=True)


_DEV_SECRETS = {"valueos-dev-change-this-secret-in-production-2026", "changeme", "secret", ""}
_DEV_PASSWORDS = {"ValueOS@2026!", "changeme", "password", "admin", ""}


def _is_weak_secret(value: str, minimum_length: int) -> bool:
    """Reject known defaults, obvious placeholders and short production credentials."""
    candidate = (value or "").strip()
    lowered = candidate.lower()
    return (
        len(candidate) < minimum_length
        or lowered in _DEV_SECRETS
        or lowered in _DEV_PASSWORDS
        or len(set(candidate)) < 8
        or "change_me" in lowered
        or "change-me" in lowered
        or "changeme" in lowered
        or "example" in lowered
        or lowered.startswith("replace")
        or lowered.startswith("your_")
    )
_SECRET_CACHE: Dict[str, str] = {}


def _persisted_secret(filename: str, nbytes: int, announce: bool = False) -> str:
    """Generate a strong secret once and persist it under data/ (0600) so it survives restarts."""
    import secrets

    if filename in _SECRET_CACHE:
        return _SECRET_CACHE[filename]
    data_dir = Path(os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "valueos.db"))).parent
    path = data_dir / filename
    try:
        if path.is_file():
            existing = path.read_text(encoding="utf-8").strip()
            if existing and len(existing) >= 32 and not _is_weak_secret(existing, minimum_length=32):
                _SECRET_CACHE[filename] = existing
                return existing
            if existing:
                path.unlink(missing_ok=True)
        data_dir.mkdir(parents=True, exist_ok=True)
        value = secrets.token_urlsafe(nbytes)
        path.write_text(value, encoding="utf-8")
        os.chmod(path, 0o600)
        _SECRET_CACHE[filename] = value
        if announce:
            print(
                f"[{PRODUCT_NAME}] Generated initial admin password (stored in {path}). "
                "Set VALUEOS_ADMIN_PASSWORD to choose your own.",
                flush=True,
            )
        return value
    except OSError as exc:
        current_env = (
            os.getenv("ENVIRONMENT") or os.getenv("ENV") or os.getenv("PROFIBUIS_ENV") or "development"
        ).strip().lower()
        if current_env in {"production", "prod"}:
            raise RuntimeError(
                f"Cannot persist production secret {filename}; mount writable persistent storage at {data_dir}."
            ) from exc
        return _SECRET_CACHE.setdefault(filename, secrets.token_urlsafe(nbytes))


def demo_account_password(dev_default: str) -> str:
    """Seeded demo accounts keep their documented password locally, but are unguessable in production."""
    import secrets

    return secrets.token_urlsafe(18) if get_settings().is_production else dev_default


def get_settings() -> Settings:
    return Settings()
