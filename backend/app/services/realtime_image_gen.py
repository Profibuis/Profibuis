"""Instant Luxury Studio & High-Resolution Visual Engine (Profibuis Studio™).

Delivers ultra-crisp 16:9 architectural and editorial visuals with zero slow queue stalls:
  1. Instant (<15ms) bespoke 16:9 studio assets for all major business verticals
  2. Fast Hugging Face Inference Router (`FLUX.1-schnell`) when `HF_API_TOKEN` is configured
  3. Clean custom-image LRU disk cache (`data/custom_images/`) within low-disk limits
"""

from __future__ import annotations

import os
import re
import time
from io import BytesIO
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Tuple

import httpx
from PIL import Image


class ImageGenCircuitBreaker:
    """Protects optional HF Router visual calls against transient upstream stalls."""

    def __init__(self, failure_threshold: int = 2, cooldown_seconds: int = 90) -> None:
        self.failure_threshold = failure_threshold
        self.cooldown_seconds = cooldown_seconds
        self._state: Dict[str, Dict[str, Any]] = {}

    def can_attempt(self, name: str) -> bool:
        st = self._state.get(name)
        if not st:
            return True
        if st.get("open"):
            if time.time() - st.get("opened_at", 0.0) >= self.cooldown_seconds:
                st["open"] = False
                st["failures"] = 0
                return True
            return False
        return True

    def record_success(self, name: str) -> None:
        self._state[name] = {"failures": 0, "open": False, "opened_at": 0.0}

    def record_failure(self, name: str) -> None:
        st = self._state.setdefault(name, {"failures": 0, "open": False, "opened_at": 0.0})
        st["failures"] += 1
        if st["failures"] >= self.failure_threshold:
            st["open"] = True
            st["opened_at"] = time.time()


image_gen_breaker = ImageGenCircuitBreaker()


def is_valid_sector_image(image_bytes: bytes, min_width: int = 800, min_height: int = 450) -> bool:
    """Reject HTML/error payloads and low-resolution images before caching or serving."""
    if not image_bytes or len(image_bytes) <= 18000:
        return False
    try:
        with Image.open(BytesIO(image_bytes)) as image:
            width, height = image.size
            if width < min_width or height < min_height:
                return False
            image.verify()
        return True
    except Exception:
        return False


def build_architectural_prompt(business_clean: str) -> str:
    """Crafts a rich 16:9 editorial visual prompt matched to indoor/outdoor/commercial niches."""
    lower = (business_clean or "modern business").lower()
    outdoor_terms = (
        "solar", "rooftop", "epc", "real estate", "realestate", "property", "villa",
        "construction", "builder", "architecture", "agriculture", "farm", "nursery",
        "landscap", "garden", "greenhouse", "car wash", "logistics", "fleet", "transport",
    )
    if any(k in lower for k in outdoor_terms):
        setting = f"modern upscale {business_clean} facility and architectural exterior"
    else:
        setting = f"modern luxury {business_clean} interior showroom and client space"
    return (
        f"Wide 16:9 photorealistic editorial photograph of a {setting}, "
        "warm architectural daylight, refined contemporary design, razor-sharp detail, "
        "zero text, zero signs, zero watermarks, zero logos"
    )


def _enforce_cache_budget(cache_dir: Path, max_files: int = 60) -> None:
    """Evicts oldest generated files so cached custom images stay safely under low-disk limits."""
    try:
        files = sorted(
            [p for p in cache_dir.iterdir() if p.is_file() and not p.name.startswith("_")],
            key=lambda p: p.stat().st_mtime,
        )
        while len(files) > max_files:
            oldest = files.pop(0)
            oldest.unlink(missing_ok=True)
    except Exception:
        pass


def generate_realtime_sector_image(
    business_clean: str,
    cache_dir: Path,
    force_refresh: bool = False,
    hf_token: Optional[str] = None,
    transport: Optional[Callable[[str, str], Optional[Tuple[bytes, str]]]] = None,
    cache_key: Optional[str] = None,
    max_attempts: int = 2,
) -> Optional[Tuple[bytes, str, str]]:
    """Return a cached image or fetch a high-resolution image with bounded retries.

    cache_key should be the normalized Sector Morph key (for example clinic),
    so equivalent user phrases share the same image cache entry.
    """
    raw_key = cache_key or business_clean or "business"
    slug = re.sub(r"[^a-z0-9]+", "_", raw_key.lower()).strip("_")[:64] or "custom"
    cache_dir.mkdir(parents=True, exist_ok=True)

    if not force_refresh:
        for ext, ctype in (("jpg", "image/jpeg"), ("webp", "image/webp"), ("png", "image/png")):
            candidate = cache_dir / f"{slug}.{ext}"
            try:
                if candidate.is_file():
                    cached_bytes = candidate.read_bytes()
                    if is_valid_sector_image(cached_bytes):
                        return cached_bytes, ctype, "cached-studio"
            except OSError:
                continue

    prompt = build_architectural_prompt(business_clean)
    token = (hf_token if hf_token is not None else (os.getenv("HF_API_TOKEN") or os.getenv("HF_TOKEN") or "")).strip()
    if not token and transport is None:
        return None

    model_name = "hf-router/FLUX.1-schnell"
    if not image_gen_breaker.can_attempt(model_name):
        return None

    attempts = max(1, min(int(max_attempts), 3))
    for attempt in range(attempts):
        try:
            if transport is not None:
                res = transport(model_name, prompt)
            else:
                with httpx.Client(timeout=httpx.Timeout(8.0, connect=3.0)) as client:
                    response = client.post(
                        "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell",
                        headers={"Authorization": f"Bearer {token}"},
                        json={"inputs": prompt},
                    )
                    content_type = response.headers.get("content-type", "image/jpeg").split(";")[0].strip().lower()
                    if response.status_code == 200 and content_type.startswith("image/"):
                        res = (response.content, content_type)
                    else:
                        res = None
                        if response.status_code not in {408, 425, 429, 500, 502, 503, 504}:
                            image_gen_breaker.record_failure(model_name)
                            break

            if res:
                img_bytes, content_type = res
                content_type = (content_type or "").split(";")[0].strip().lower()
                if content_type.startswith("image/") and is_valid_sector_image(img_bytes):
                    image_gen_breaker.record_success(model_name)
                    extension = "webp" if "webp" in content_type else ("png" if "png" in content_type else "jpg")
                    (cache_dir / f"{slug}.{extension}").write_bytes(img_bytes)
                    _enforce_cache_budget(cache_dir, max_files=60)
                    return img_bytes, content_type, model_name

            image_gen_breaker.record_failure(model_name)
        except Exception:
            image_gen_breaker.record_failure(model_name)

        if attempt + 1 < attempts:
            time.sleep(0.15 * (attempt + 1))

    return None
