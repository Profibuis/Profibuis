"""Lightweight durable background worker for Profibuis (SQLite dev / PostgreSQL pattern).

Run standalone:
    python -m backend.worker
Honesty rule: Never fakes AI image generation or external actions when required compute/credentials are absent.
"""

from __future__ import annotations

import logging
import os
import signal
import time
from typing import Any, Dict, Optional

from .app.jobs import claim_next_job, complete_job, fail_job

logging.basicConfig(level=logging.INFO, format='{"ts":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}')
logger = logging.getLogger("profibuis.worker")

_STOP = False


def _handle_stop(signum: int, _frame: Any) -> None:
    global _STOP
    _STOP = True
    logger.info("shutdown_requested signal=%s", signum)


def process_one_job(worker_id: str, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    job = claim_next_job(worker_id=worker_id, lease_seconds=60, db_path=db_path)
    if not job:
        return None
    jid = job["id"]
    jtype = job["job_type"]

    if jtype in ("morph.generate", "morph.edit"):
        if not os.getenv("MORPH_WORKER_URL", "").strip():
            return fail_job(
                jid,
                error_code="hardware_required",
                error_message=(
                    "No self-hosted Morph image worker (MORPH_WORKER_URL) is configured. "
                    "Profibuis will never return a stock image as AI-generated output."
                ),
                retryable=False,
                db_path=db_path,
            )
        return fail_job(
            jid,
            error_code="worker_adapter_unverified",
            error_message="Morph GPU worker URL is set, pending verified model weight download and smoke test.",
            retryable=False,
            db_path=db_path,
        )

    if jtype == "system.ping":
        return complete_job(jid, {"pong": True, "worker_id": worker_id}, db_path=db_path)

    return fail_job(
        jid,
        error_code="unsupported_job_type",
        error_message=f"No registered worker handler for job_type={jtype}.",
        retryable=False,
        db_path=db_path,
    )


def main() -> None:
    signal.signal(signal.SIGINT, _handle_stop)
    signal.signal(signal.SIGTERM, _handle_stop)
    worker_id = f"worker-{os.getpid()}"
    logger.info("worker_started id=%s", worker_id)
    while not _STOP:
        processed = process_one_job(worker_id=worker_id)
        if processed is None:
            time.sleep(2.0)
    logger.info("worker_stopped id=%s", worker_id)


if __name__ == "__main__":
    main()
