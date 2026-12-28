"""Open-Source Model Registry, Hardware Capacity Inspector & Zero-Subscription Guard."""

from __future__ import annotations

import os
import platform
import shutil
from dataclasses import asdict, dataclass
from typing import Any, Dict, List


@dataclass(frozen=True)
class ModelEntry:
    id: str
    role: str
    repo_id: str
    revision: str
    license: str
    commercial_use: str
    runtime_options: tuple[str, ...]
    min_ram_gb_estimate: int
    gpu_recommended: bool
    languages: str
    status: str
    notes: str


# Official open-weight candidates (no paid inference APIs; pin exact commit SHA before production download).
OPEN_SOURCE_MODEL_MANIFEST: tuple[ModelEntry, ...] = (
    ModelEntry(
        id="llm-primary-moe",
        role="primary_llm",
        repo_id="Qwen/Qwen4-35B-A3B",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="Apache-2.0",
        commercial_use="permitted",
        runtime_options=("vLLM", "SGLang", "llama.cpp"),
        min_ram_gb_estimate=24,
        gpu_recommended=True,
        languages="Multilingual incl. English, Tamil, Hindi, Malayalam, Telugu, Kannada",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="MoE (~3B active / 35B total params). Full weights still require substantial memory/disk.",
    ),
    ModelEntry(
        id="llm-compact",
        role="fallback_llm",
        repo_id="Qwen/Qwen3.5-9B",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="Apache-2.0",
        commercial_use="permitted",
        runtime_options=("llama.cpp", "vLLM", "Ollama"),
        min_ram_gb_estimate=12,
        gpu_recommended=True,
        languages="Multilingual",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="Compact fallback candidate for self-hosted CPU-quantised or mid-GPU inference.",
    ),
    ModelEntry(
        id="embed-small",
        role="embedding",
        repo_id="Qwen/Qwen3-Embedding-0.6B",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="Apache-2.0",
        commercial_use="permitted",
        runtime_options=("sentence-transformers", "vLLM", "llama.cpp"),
        min_ram_gb_estimate=2,
        gpu_recommended=False,
        languages="Multilingual",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="Lightweight semantic retrieval model compatible with pgvector.",
    ),
    ModelEntry(
        id="rerank-small",
        role="reranker",
        repo_id="Qwen/Qwen3-Reranker-0.6B",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="Apache-2.0",
        commercial_use="permitted",
        runtime_options=("transformers", "vLLM"),
        min_ram_gb_estimate=2,
        gpu_recommended=False,
        languages="Multilingual",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="Verify exact model card revision and tokenizer license prior to download.",
    ),
    ModelEntry(
        id="stt-indic",
        role="speech_to_text",
        repo_id="ai4bharat/indic-conformer-600m-multilingual",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="MIT",
        commercial_use="permitted",
        runtime_options=("ONNX", "PyTorch"),
        min_ram_gb_estimate=4,
        gpu_recommended=False,
        languages="22 official Indian languages incl. Tamil, Hindi, Malayalam, Telugu, Kannada",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="Primary Indian-language ASR candidate; evaluate code-mixing accuracy on real audio.",
    ),
    ModelEntry(
        id="stt-global",
        role="speech_to_text_fallback",
        repo_id="openai/whisper-large-v3",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="MIT",
        commercial_use="permitted",
        runtime_options=("whisper.cpp", "faster-whisper", "PyTorch"),
        min_ram_gb_estimate=6,
        gpu_recommended=True,
        languages="Multilingual (English + Indic fallback)",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="Global multilingual ASR fallback (1.55B params).",
    ),
    ModelEntry(
        id="tts-indic-fast",
        role="text_to_speech",
        repo_id="Oomni/mithi-v2-flash",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="Apache-2.0",
        commercial_use="permitted",
        runtime_options=("PyTorch", "ONNX"),
        min_ram_gb_estimate=2,
        gpu_recommended=False,
        languages="11 Indian languages + English (99.1M params)",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="Small-footprint Indic TTS candidate. Disable voice cloning unless explicit consent recorded.",
    ),
    ModelEntry(
        id="tts-indic-native",
        role="text_to_speech_fallback",
        repo_id="maya-research/maya2-native",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="Apache-2.0 (bundled Mimi codec: CC-BY-4.0)",
        commercial_use="permitted_with_attribution",
        runtime_options=("PyTorch",),
        min_ram_gb_estimate=8,
        gpu_recommended=True,
        languages="11 Indian languages + English (2.5B params)",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="Requires CC-BY-4.0 attribution for bundled Kyutai Mimi audio codec.",
    ),
    ModelEntry(
        id="morph-primary",
        role="image_generation_edit",
        repo_id="inclusionAI/LLaDA-Image-Turbo",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="Apache-2.0",
        commercial_use="permitted",
        runtime_options=("Diffusers",),
        min_ram_gb_estimate=16,
        gpu_recommended=True,
        languages="Visual + separate open-font typography overlay layer for Tamil/English text",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="4-step distilled generation/editing candidate; requires dedicated GPU worker.",
    ),
    ModelEntry(
        id="morph-alt-flux",
        role="image_generation_fallback",
        repo_id="black-forest-labs/FLUX.1-schnell",
        revision="PIN_COMMIT_SHA_BEFORE_DOWNLOAD",
        license="Apache-2.0",
        commercial_use="permitted",
        runtime_options=("Diffusers",),
        min_ram_gb_estimate=24,
        gpu_recommended=True,
        languages="Visual (use separate typography layer for exact text)",
        status="CANDIDATE_NOT_DOWNLOADED",
        notes="12B params. Strictly use FLUX.1-schnell (Apache-2.0), never non-commercial FLUX.1-dev.",
    ),
    ModelEntry(
        id="morph-qwen-review",
        role="image_generation_hold",
        repo_id="Qwen/Qwen-Image",
        revision="UNPINNED_LICENSE_HOLD",
        license="VERIFY_EXACT_CHECKPOINT",
        commercial_use="review_required",
        runtime_options=("Diffusers",),
        min_ram_gb_estimate=24,
        gpu_recommended=True,
        languages="Visual",
        status="HELD_LICENSE_REVIEW",
        notes="Held until exact checkpoint commercial license and attribution terms are verified.",
    ),
)


CANONICAL_AGENTS: tuple[Dict[str, str], ...] = (
    {"name": "Morph", "domain": "Image Generation & Editing", "implementation": "durable_job_queue_ready_needs_gpu_worker"},
    {"name": "Scout", "domain": "Lead Discovery & Website Audit", "implementation": "deterministic_sql_backed_untested_live"},
    {"name": "Concierge", "domain": "24/7 Inquiry Qualification", "implementation": "deterministic_plus_optional_llm"},
    {"name": "Studio", "domain": "QR Pamphlet & Layout Composition", "implementation": "deterministic_pillow_reportlab"},
    {"name": "Command", "domain": "Executive Command Centre", "implementation": "sql_backed_dashboard_api"},
    {"name": "Bridge", "domain": "CSV Migration & Integrations", "implementation": "deterministic_csv_normalizer"},
    {"name": "Aegis", "domain": "Security, Consent & Privacy Shield", "implementation": "middleware_plus_regex_guard"},
    {"name": "Ledger", "domain": "Flat-Tier Billing & Tax PDFs", "implementation": "checkout_disabled_pending_provider"},
    {"name": "Retain", "domain": "Deal Decay & Human Takeover", "implementation": "sql_backed_takeover_and_sweep"},
    {"name": "Pulse", "domain": "Digital Twin & Revenue Signals", "implementation": "illustrative_simulation_disclosed"},
    {"name": "Sandbox", "domain": "Isolated Staging & QA Mode", "implementation": "workspace_flag_backed"},
    {"name": "Analyst", "domain": "OLAP & Guarded NL-to-SQL Reports", "implementation": "sql_backed_read_only_guarded"},
)


def is_oss_only_mode() -> bool:
    return os.getenv("OSS_ONLY_MODE", "true").strip().lower() not in {"0", "false", "no"}


def get_hardware_capacity() -> Dict[str, Any]:
    disk = shutil.disk_usage(".")
    local_inference_url = os.getenv("LOCAL_LLM_BASE_URL", "").strip()
    morph_worker_url = os.getenv("MORPH_WORKER_URL", "").strip()
    has_gpu_hint = bool(shutil.which("nvidia-smi"))
    return {
        "os": platform.platform(),
        "arch": platform.machine(),
        "cpu_cores": os.cpu_count() or 1,
        "disk_free_gb": round(disk.free / 1_000_000_000, 2),
        "disk_total_gb": round(disk.total / 1_000_000_000, 2),
        "gpu_detected_via_nvidia_smi": has_gpu_hint,
        "oss_only_mode": is_oss_only_mode(),
        "local_llm_configured": bool(local_inference_url),
        "morph_gpu_worker_configured": bool(morph_worker_url),
        "paid_apis_blocked": is_oss_only_mode(),
        "note": (
            "Core CRM operates independently of AI models. "
            "Morph image generation and large local LLMs require a self-hosted GPU worker."
        ),
    }


def list_model_manifest() -> List[Dict[str, Any]]:
    return [asdict(m) for m in OPEN_SOURCE_MODEL_MANIFEST]
