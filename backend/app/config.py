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

# Section 2.1: Global Geo-Adaptive 5-Tier Fixed-Price Ladder
PRICING_TIERS: List[Dict[str, object]] = [
    {
        "id": "tier_0_trial",
        "code": "Tier 0",
        "name": "Live Pilot Trial (14 Days)",
        "billing_cycle": "14-day trial (100% credited on upgrade)",
        "max_users": 5,
        "prices": {"INR": 999, "USD": 19, "EUR": 18, "GBP": 15, "AED": 70},
        "badge": "100% Credited on Upgrade",
        "highlights": [
            "Up to 5 team members included",
            "60-Second Sector Architect industry setup",
            "2-Minute spreadsheet lead migration",
            "100% fee credited toward any monthly plan",
        ],
    },
    {
        "id": "tier_1_starter",
        "code": "Tier 1",
        "name": "Basic Starter",
        "billing_cycle": "monthly",
        "max_users": 3,
        "prices": {"INR": 2500, "USD": 49, "EUR": 45, "GBP": 39, "AED": 180},
        "badge": "Flat Tier Pricing — No Per-User Tax",
        "highlights": [
            "Up to 3 team members included",
            "Sub-2s 24/7 Concierge™ inquiry replies",
            "Booking links & GST/VAT PDF quotes",
            "Aegis™ privacy & consent protection",
        ],
    },
    {
        "id": "tier_2_growth",
        "code": "Tier 2",
        "name": "Growth",
        "billing_cycle": "monthly",
        "max_users": 8,
        "prices": {"INR": 3500, "USD": 79, "EUR": 73, "GBP": 62, "AED": 290},
        "badge": "High-Velocity SMBs",
        "highlights": [
            "Up to 8 team members included",
            "Instant Studio™ QR brochures (PDF & PNG)",
            "Stalled deal alerts & automated follow-ups",
            "2-Hour Human Takeover pause control",
        ],
    },
    {
        "id": "tier_3_scale_pro",
        "code": "Tier 3",
        "name": "Scale Pro",
        "billing_cycle": "monthly",
        "max_users": 20,
        "prices": {"INR": 6500, "USD": 149, "EUR": 137, "GBP": 118, "AED": 545},
        "badge": "Most Popular",
        "highlights": [
            "Up to 20 team members included",
            "Scout™ high-fit prospect discovery",
            "Anti-poaching phone & email masking",
            "Tally, QuickBooks & Xero ledger exports",
        ],
    },
    {
        "id": "tier_4_ultra_pro",
        "code": "Tier 4",
        "name": "Ultra Pro",
        "billing_cycle": "monthly",
        "max_users": -1,  # Unlimited
        "prices": {"INR": 19500, "USD": 349, "EUR": 321, "GBP": 276, "AED": 1280},
        "badge": "Full Autonomous Enterprise",
        "highlights": [
            "Unlimited Users (Flat Enterprise Tier)",
            "All 12 iconic autonomous engines active",
            "Pulse™ revenue forecasting & workflow control",
            "Isolated Sandbox™ & 3-day grace protection",
        ],
    },
]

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
        if self.jwt_secret in _DEV_SECRETS:
            self.jwt_secret = _persisted_secret(".jwt_secret", 48)
        if self.admin_password in _DEV_PASSWORDS:
            self.admin_password = _persisted_secret(".admin_initial_password", 18, announce=True)


_DEV_SECRETS = {"valueos-dev-change-this-secret-in-production-2026", "changeme", "secret", ""}
_DEV_PASSWORDS = {"ValueOS@2026!", "changeme", "password", "admin", ""}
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
            if existing:
                _SECRET_CACHE[filename] = existing
                return existing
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
    except OSError:
        return _SECRET_CACHE.setdefault(filename, secrets.token_urlsafe(nbytes))


def demo_account_password(dev_default: str) -> str:
    """Seeded demo accounts keep their documented password locally, but are unguessable in production."""
    import secrets

    return secrets.token_urlsafe(18) if get_settings().is_production else dev_default


def get_settings() -> Settings:
    return Settings()
