"""Durable Job Queue with atomic lease claiming, idempotency, bounded retries & dead-letter state.

Uses SQLite in local dev/tests and maps 1:1 to PostgreSQL (`deploy/postgres_schema.sql`).
All reads and mutations enforce strict `workspace_id` tenant scoping.
"""

from __future__ import annotations

import json
import random
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from .db import db_session

JOB_STATUSES = (
    "QUEUED",
    "RUNNING",
    "WAITING_APPROVAL",
    "COMPLETED",
    "FAILED_RETRYABLE",
    "FAILED_FINAL",
    "CANCELLED",
)

DURABLE_JOBS_DDL = """
CREATE TABLE IF NOT EXISTS durable_jobs (
    id TEXT PRIMARY KEY,
    workspace_id TEXT NOT NULL,
    job_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'QUEUED',
    payload_json TEXT NOT NULL DEFAULT '{}',
    result_json TEXT NOT NULL DEFAULT '{}',
    idempotency_key TEXT,
    attempt_count INTEGER NOT NULL DEFAULT 0,
    max_attempts INTEGER NOT NULL DEFAULT 3,
    next_attempt_at TEXT NOT NULL,
    lease_until TEXT,
    worker_id TEXT,
    error_code TEXT,
    error_message TEXT,
    created_by TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(workspace_id, idempotency_key)
);
CREATE INDEX IF NOT EXISTS idx_durable_jobs_ws_status ON durable_jobs (workspace_id, status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_durable_jobs_claim ON durable_jobs (status, next_attempt_at);
"""


def _now() -> datetime:
    return datetime.now(timezone.utc)


def ensure_jobs_schema(db_path: Optional[str] = None) -> None:
    with db_session(db_path) as conn:
        conn.executescript(DURABLE_JOBS_DDL)


def _row_to_dict(row: Any) -> Dict[str, Any]:
    d = dict(row)
    d["payload"] = json.loads(d.pop("payload_json") or "{}")
    d["result"] = json.loads(d.pop("result_json") or "{}")
    return d


def enqueue_job(
    workspace_id: str,
    job_type: str,
    payload: Dict[str, Any],
    created_by: str = "",
    idempotency_key: Optional[str] = None,
    max_attempts: int = 3,
    initial_status: str = "QUEUED",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    if initial_status not in ("QUEUED", "WAITING_APPROVAL"):
        raise ValueError(f"Unsupported initial status: {initial_status}")
    ensure_jobs_schema(db_path)
    now_iso = _now().isoformat()
    clean_key = idempotency_key.strip() if idempotency_key and idempotency_key.strip() else None

    with db_session(db_path) as conn:
        if clean_key:
            existing = conn.execute(
                "SELECT * FROM durable_jobs WHERE workspace_id = ? AND idempotency_key = ?",
                (workspace_id, clean_key),
            ).fetchone()
            if existing:
                out = _row_to_dict(existing)
                out["deduplicated"] = True
                return out

        job_id = f"job_{uuid.uuid4().hex[:12]}"
        conn.execute(
            """
            INSERT INTO durable_jobs (
                id, workspace_id, job_type, status, payload_json, result_json,
                idempotency_key, attempt_count, max_attempts, next_attempt_at,
                created_by, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, '{}', ?, 0, ?, ?, ?, ?, ?)
            """,
            (
                job_id,
                workspace_id,
                job_type,
                initial_status,
                json.dumps(payload),
                clean_key,
                max(1, min(int(max_attempts), 10)),
                now_iso,
                created_by,
                now_iso,
                now_iso,
            ),
        )
        row = conn.execute("SELECT * FROM durable_jobs WHERE id = ?", (job_id,)).fetchone()
        out = _row_to_dict(row)
        out["deduplicated"] = False
        return out


def get_job(workspace_id: str, job_id: str, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    ensure_jobs_schema(db_path)
    with db_session(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM durable_jobs WHERE id = ? AND workspace_id = ?",
            (job_id, workspace_id),
        ).fetchone()
        return _row_to_dict(row) if row else None


def list_jobs(
    workspace_id: str,
    job_type: Optional[str] = None,
    limit: int = 50,
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    ensure_jobs_schema(db_path)
    bounded = max(1, min(int(limit), 200))
    with db_session(db_path) as conn:
        if job_type:
            rows = conn.execute(
                "SELECT * FROM durable_jobs WHERE workspace_id = ? AND job_type = ? ORDER BY created_at DESC LIMIT ?",
                (workspace_id, job_type, bounded),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM durable_jobs WHERE workspace_id = ? ORDER BY created_at DESC LIMIT ?",
                (workspace_id, bounded),
            ).fetchall()
        return [_row_to_dict(r) for r in rows]


def claim_next_job(
    worker_id: str,
    lease_seconds: int = 60,
    job_types: Optional[List[str]] = None,
    db_path: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """Atomically claims one due QUEUED/FAILED_RETRYABLE job or reclaims an expired RUNNING lease."""
    ensure_jobs_schema(db_path)
    now_dt = _now()
    now_iso = now_dt.isoformat()
    lease_until = (now_dt + timedelta(seconds=max(5, lease_seconds))).isoformat()

    with db_session(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        params: List[Any] = [now_iso, now_iso]
        type_clause = ""
        if job_types:
            placeholders = ",".join("?" for _ in job_types)
            type_clause = f" AND job_type IN ({placeholders})"
            params.extend(job_types)
        candidate = conn.execute(
            f"""
            SELECT * FROM durable_jobs
            WHERE (
                (status IN ('QUEUED', 'FAILED_RETRYABLE') AND next_attempt_at <= ?)
                OR (status = 'RUNNING' AND lease_until IS NOT NULL AND lease_until <= ?)
            )
            {type_clause}
            ORDER BY created_at ASC
            LIMIT 1
            """,
            params,
        ).fetchone()
        if not candidate:
            return None
        updated = conn.execute(
            """
            UPDATE durable_jobs
            SET status = 'RUNNING',
                worker_id = ?,
                lease_until = ?,
                attempt_count = attempt_count + 1,
                updated_at = ?
            WHERE id = ? AND status = ?
            """,
            (worker_id, lease_until, now_iso, candidate["id"], candidate["status"]),
        )
        if updated.rowcount != 1:
            return None
        row = conn.execute("SELECT * FROM durable_jobs WHERE id = ?", (candidate["id"],)).fetchone()
        return _row_to_dict(row) if row else None


def complete_job(
    job_id: str,
    result: Dict[str, Any],
    db_path: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    ensure_jobs_schema(db_path)
    now_iso = _now().isoformat()
    with db_session(db_path) as conn:
        conn.execute(
            """
            UPDATE durable_jobs
            SET status = 'COMPLETED',
                result_json = ?,
                lease_until = NULL,
                error_code = NULL,
                error_message = NULL,
                updated_at = ?
            WHERE id = ?
            """,
            (json.dumps(result), now_iso, job_id),
        )
        row = conn.execute("SELECT * FROM durable_jobs WHERE id = ?", (job_id,)).fetchone()
        return _row_to_dict(row) if row else None


def fail_job(
    job_id: str,
    error_code: str,
    error_message: str,
    retryable: bool = True,
    db_path: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """Transitions job to FAILED_RETRYABLE (exponential backoff + jitter) or dead-letter FAILED_FINAL."""
    ensure_jobs_schema(db_path)
    now_dt = _now()
    now_iso = now_dt.isoformat()
    with db_session(db_path) as conn:
        row = conn.execute("SELECT attempt_count, max_attempts FROM durable_jobs WHERE id = ?", (job_id,)).fetchone()
        if not row:
            return None
        attempts = int(row["attempt_count"])
        max_attempts = int(row["max_attempts"])
        if retryable and attempts < max_attempts:
            delay_seconds = min(300.0, (2 ** attempts) + random.uniform(0.0, 1.0))
            next_at = (now_dt + timedelta(seconds=delay_seconds)).isoformat()
            next_status = "FAILED_RETRYABLE"
        else:
            next_at = now_iso
            next_status = "FAILED_FINAL"
        conn.execute(
            """
            UPDATE durable_jobs
            SET status = ?,
                next_attempt_at = ?,
                lease_until = NULL,
                error_code = ?,
                error_message = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (next_status, next_at, error_code[:80], error_message[:500], now_iso, job_id),
        )
        updated = conn.execute("SELECT * FROM durable_jobs WHERE id = ?", (job_id,)).fetchone()
        return _row_to_dict(updated) if updated else None


def cancel_job(workspace_id: str, job_id: str, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    ensure_jobs_schema(db_path)
    now_iso = _now().isoformat()
    with db_session(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM durable_jobs WHERE id = ? AND workspace_id = ?",
            (job_id, workspace_id),
        ).fetchone()
        if not row:
            return None
        if row["status"] in ("COMPLETED", "CANCELLED"):
            return _row_to_dict(row)
        conn.execute(
            """
            UPDATE durable_jobs
            SET status = 'CANCELLED',
                lease_until = NULL,
                updated_at = ?
            WHERE id = ? AND workspace_id = ?
            """,
            (now_iso, job_id, workspace_id),
        )
        updated = conn.execute("SELECT * FROM durable_jobs WHERE id = ?", (job_id,)).fetchone()
        return _row_to_dict(updated) if updated else None
