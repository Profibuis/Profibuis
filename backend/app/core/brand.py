"""Re-export configurable brand identity from backend/core/brand.py."""

from backend.core.brand import (
    BRAND_OVERRIDE_PATH,
    DEFAULT_FOUNDERS,
    BrandIdentity,
    get_brand_config,
    save_brand_override,
)

__all__ = [
    "BRAND_OVERRIDE_PATH",
    "DEFAULT_FOUNDERS",
    "BrandIdentity",
    "get_brand_config",
    "save_brand_override",
]
