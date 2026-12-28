"""Open-Source Platform Routes: Hardware Capacity, Model Registry, Durable Jobs, Morph Queue & 12 Agents."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Cookie, Header, HTTPException, Query
from pydantic import BaseModel, Field

from ..jobs import cancel_job, enqueue_job, get_job, list_jobs
from ..model_registry import CANONICAL_AGENTS, get_hardware_capacity, list_model_manifest
from .core import resolve_user_from_auth

router = APIRouter(prefix="/api/v1", tags=["Open-Source Platform"])


class MorphJobCreateRequest(BaseModel):
    prompt: str = Field(..., min_length=4, max_length=1200)
    mode: str = Field(default="generate", pattern="^(generate|edit)$")
    width: int = Field(default=1024, ge=256, le=2048)
    height: int = Field(default=1024, ge=256, le=2048)
    overlay_text: str = Field(default="", max_length=300)
    model_id: str = Field(default="morph-primary", max_length=80)
    idempotency_key: Optional[str] = Field(default=None, max_length=120)


@router.get("/system/capacity")
def system_capacity(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return get_hardware_capacity()


@router.get("/models/registry")
def models_registry(
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return {
        "policy": "self_hosted_open_weights_only",
        "paid_inference_apis_allowed": False,
        "models": list_model_manifest(),
    }


@router.get("/agents/workforce")
def agents_workforce() -> Dict[str, Any]:
    return {
        "count": len(CANONICAL_AGENTS),
        "agents": list(CANONICAL_AGENTS),
    }


@router.get("/jobs")
def api_list_jobs(
    job_type: Optional[str] = Query(default=None, max_length=80),
    limit: int = Query(default=50, ge=1, le=200),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    return list_jobs(user["workspace_id"], job_type=job_type, limit=limit)


@router.get("/jobs/{job_id}")
def api_get_job(
    job_id: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    job = get_job(user["workspace_id"], job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found in workspace.")
    return job


@router.post("/jobs/{job_id}/cancel")
def api_cancel_job(
    job_id: str,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    job = cancel_job(user["workspace_id"], job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found in workspace.")
    return job


@router.post("/morph/jobs")
def create_morph_job(
    body: MorphJobCreateRequest,
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    capacity = get_hardware_capacity()
    job_type = f"morph.{body.mode}"
    allowed_models = {m["id"]: m for m in list_model_manifest() if m["role"].startswith("image_generation")}
    model = allowed_models.get(body.model_id)
    if not model:
        raise HTTPException(status_code=400, detail="Unknown Morph model_id.")
    if model["status"] == "HELD_LICENSE_REVIEW":
        raise HTTPException(status_code=400, detail="Selected model is held pending commercial license verification.")

    job = enqueue_job(
        workspace_id=user["workspace_id"],
        job_type=job_type,
        payload={
            "prompt": body.prompt.strip(),
            "width": body.width,
            "height": body.height,
            "overlay_text": body.overlay_text.strip(),
            "model_id": body.model_id,
            "model_repo": model["repo_id"],
        },
        created_by=user["user_id"],
        idempotency_key=body.idempotency_key,
        max_attempts=2,
    )
    job["worker_available"] = bool(capacity["morph_gpu_worker_configured"])
    job["capacity_notice"] = (
        "Queued for self-hosted GPU worker."
        if capacity["morph_gpu_worker_configured"]
        else "No self-hosted Morph GPU worker is attached yet; job remains honestly QUEUED (no fake image returned)."
    )
    return job


@router.get("/morph/jobs")
def list_morph_jobs(
    limit: int = Query(default=30, ge=1, le=100),
    authorization: Optional[str] = Header(default=None),
    valueos_access: Optional[str] = Cookie(default=None),
    x_tenant_id: Optional[str] = Header(default=None),
) -> List[Dict[str, Any]]:
    user = resolve_user_from_auth(authorization, valueos_access, x_tenant_id)
    rows = list_jobs(user["workspace_id"], limit=limit)
    return [r for r in rows if r["job_type"].startswith("morph.")]
