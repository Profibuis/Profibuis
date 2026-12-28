"""Single Source of Truth for Configurable Brand Identity (backend/core/brand.py)."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(__file__).resolve().parents[2]
BRAND_OVERRIDE_PATH = BASE_DIR / "data" / "brand_config.json"


@dataclass
class BrandIdentity:
    name: str = os.getenv("PROFIBUIS_BRAND_NAME", "Profibuis")
    short_mark: str = "P"
    category: str = "Autonomous Business Operating System"
    tagline: str = "Profibuis — The Autonomous Business Operating System That Moves Your Business Forward."
    invoice_prefix: str = "PRF-"
    domain: str = os.getenv("PROFIBUIS_BRAND_DOMAIN", "profibuis.com")
    support_email: str = "support@profibuis.com"
    primary_accent: str = "#4F46E5"
    booking_base_url: str = "https://profibuis.com/book"
    tax_entity_name: str = "Profibuis Technologies Pvt. Ltd."
    gstin_vat_id: str = "33AABCP8812K1Z9"
    founders: List[Dict[str, str]] | None = None

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["founders"] = self.founders or DEFAULT_FOUNDERS
        data["full_title"] = f"{self.name} — {self.category}"
        data["full_positioning"] = self.tagline if self.tagline.startswith(self.name) else f"{self.name} — {self.tagline}"
        return data


DEFAULT_FOUNDERS: List[Dict[str, str]] = [
    {
        "name": "Ashwin G",
        "initials": "AG",
        "title": "Founder, Chairman and CEO",
        "focus": "Vision, customer discovery, industry relationships, commercial pricing standards, and verified customer outcomes.",
    },
    {
        "name": "Karthick V",
        "initials": "KV",
        "title": "Co-Founder, Executive Director and Managerial HR",
        "focus": "Executive operations, organizational governance, managerial human resources, engineering alignment, and delivery accountability.",
    },
]


def get_brand_config() -> BrandIdentity:
    cfg = BrandIdentity(founders=DEFAULT_FOUNDERS)
    if BRAND_OVERRIDE_PATH.exists():
        try:
            raw = json.loads(BRAND_OVERRIDE_PATH.read_text(encoding="utf-8"))
            for key in (
                "name",
                "short_mark",
                "category",
                "tagline",
                "invoice_prefix",
                "domain",
                "support_email",
                "primary_accent",
                "booking_base_url",
                "tax_entity_name",
                "gstin_vat_id",
            ):
                val = raw.get(key)
                if isinstance(val, str) and val.strip():
                    setattr(cfg, key, val.strip())
        except Exception:
            pass
    return cfg


def save_brand_override(updates: Dict[str, Any]) -> Dict[str, Any]:
    cfg = get_brand_config()
    allowed = {
        "name",
        "short_mark",
        "category",
        "tagline",
        "invoice_prefix",
        "domain",
        "support_email",
        "primary_accent",
        "booking_base_url",
        "tax_entity_name",
        "gstin_vat_id",
    }
    for key in allowed:
        val = updates.get(key)
        if isinstance(val, str) and val.strip():
            setattr(cfg, key, val.strip())
    BRAND_OVERRIDE_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {k: getattr(cfg, k) for k in allowed}
    BRAND_OVERRIDE_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return cfg.to_dict()
