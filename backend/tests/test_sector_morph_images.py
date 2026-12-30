from __future__ import annotations

import io
import shutil
import time
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.app.config import BASE_DIR
from backend.app.main import app
from backend.app.services.realtime_image_gen import generate_realtime_sector_image


def _jpeg_bytes() -> bytes:
    image = Image.effect_noise((1024, 768), 95).convert("RGB")
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=92)
    return buffer.getvalue()


def test_sector_image_provider_retry_then_normalized_cache(tmp_path: Path) -> None:
    generated = _jpeg_bytes()
    calls = []

    def transport(model_name: str, prompt: str):
        calls.append((model_name, prompt))
        if len(calls) == 1:
            return None
        return generated, "image/jpeg"

    first = generate_realtime_sector_image(
        "Dental Clinic",
        tmp_path,
        cache_key="clinic",
        transport=transport,
        max_attempts=2,
    )
    assert first is not None
    assert first[1] == "image/jpeg"
    assert first[2] == "hf-router/FLUX.1-schnell"
    assert len(calls) == 2

    started = time.perf_counter()
    warm = generate_realtime_sector_image(
        "Multi Specialty Dental Centre",
        tmp_path,
        cache_key="clinic",
        hf_token="",
    )
    elapsed = time.perf_counter() - started
    assert warm is not None
    assert warm[2] == "cached-studio"
    assert elapsed < 0.05
    assert (tmp_path / "clinic.jpg").is_file()


def test_sector_morph_image_endpoint_always_uses_valid_local_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project_root = Path(__file__).resolve().parents[2]
    public_images = tmp_path / "frontend" / "public" / "images"
    public_images.mkdir(parents=True)
    shutil.copyfile(project_root / "frontend" / "public" / "images" / "niche-solar.jpg", public_images / "niche-solar.jpg")
    shutil.copyfile(project_root / "frontend" / "public" / "images" / "niche-clinic.jpg", public_images / "niche-clinic.jpg")
    monkeypatch.setattr("backend.app.config.BASE_DIR", tmp_path)
    monkeypatch.delenv("HF_API_TOKEN", raising=False)
    monkeypatch.delenv("HF_TOKEN", raising=False)

    class UnavailableOpenverse:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def get(self, *args, **kwargs):
            return type("Response", (), {"status_code": 503, "headers": {}, "content": b"", "json": lambda self: {}})()

    monkeypatch.setattr(httpx, "Client", UnavailableOpenverse)
    client = TestClient(app)

    from backend.app.services.sector_morph import morph_sector

    for business in ("Solar EPC", "Dental Clinic"):
        sector_key = morph_sector(business)["sector_key"]
        response = client.get(
            "/api/v1/sector-morph/custom-image",
            params={"business": business},
        )
        assert response.status_code == 200, response.text
        assert response.headers.get("content-type", "").startswith("image/")
        assert response.headers.get("x-image-source") == "curated-local-fallback"
        cached = tmp_path / "data" / "custom_images" / f"{sector_key}.jpg"
        assert cached.is_file() and cached.stat().st_size > 18000

        # Second hit resolves through the canonical disk cache.
        repeat = client.get("/api/v1/sector-morph/custom-image", params={"business": business})
        assert repeat.status_code == 200
        assert repeat.headers.get("content-type", "").startswith("image/")
        assert repeat.headers.get("x-image-source") == "cached-studio"


def test_public_blueprint_preview_returns_a_working_image_url(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project_root = Path(__file__).resolve().parents[2]
    public_images = tmp_path / "frontend" / "public" / "images"
    public_images.mkdir(parents=True)
    shutil.copyfile(project_root / "frontend" / "public" / "images" / "niche-clinic.jpg", public_images / "niche-clinic.jpg")
    monkeypatch.setattr("backend.app.config.BASE_DIR", tmp_path)
    monkeypatch.delenv("HF_API_TOKEN", raising=False)
    monkeypatch.delenv("HF_TOKEN", raising=False)

    class UnavailableOpenverse:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def get(self, *args, **kwargs):
            return type("Response", (), {"status_code": 503, "headers": {}, "content": b"", "json": lambda self: {}})()

    monkeypatch.setattr(httpx, "Client", UnavailableOpenverse)
    client = TestClient(app)
    blueprint = client.post(
        "/api/v1/public/blueprint-preview",
        json={"business_input": "Dental Clinic", "apply_to_workspace": False},
    )
    assert blueprint.status_code == 200, blueprint.text
    image_url = blueprint.json().get("image_url")
    assert image_url and image_url.startswith("/api/v1/sector-morph/custom-image?")
    image_response = client.get(image_url)
    assert image_response.status_code == 200
    assert image_response.headers.get("content-type", "").startswith("image/")
