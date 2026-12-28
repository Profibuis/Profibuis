"""Profibuis Automated Encrypted Database Backup (14-Day Retention) & 48h Token Watchdog.

Usage:
    python scripts/backup_and_watchdog.py
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import sqlite3
import sys
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app.config import BASE_DIR, get_settings  # noqa: E402
from backend.app.services.enterprise_ops import inspect_token_watchdog  # noqa: E402


def _derive_encryption_key(secret: str) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", secret.encode("utf-8"), b"profibuis-backup-salt-v1", 100_000, dklen=32)


def _xor_stream(data: bytes, key: bytes) -> bytes:
    out = bytearray(len(data))
    block = b""
    counter = 0
    for i in range(0, len(data), 32):
        block = hashlib.sha256(key + counter.to_bytes(4, "big")).digest()
        counter += 1
        chunk = data[i : i + 32]
        for j, b in enumerate(chunk):
            out[i + j] = b ^ block[j]
    return bytes(out)


def verify_encrypted_backup(envelope_path: Path, secret: str) -> bool:
    """Verifies HMAC-SHA256 tag and decrypts/decompresses SQLite bytes to confirm backup integrity."""
    raw = envelope_path.read_bytes()
    header_end = raw.index(b"\n")
    meta = json.loads(raw[:header_end].decode("utf-8"))
    ciphertext = raw[header_end + 1 :]
    key = _derive_encryption_key(secret)
    expected_mac = hmac.new(key, ciphertext, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_mac, meta["hmac_sha256"]):
        return False
    plain_compressed = _xor_stream(ciphertext, key)
    sqlite_bytes = zlib.decompress(plain_compressed)
    return sqlite_bytes[:15] == b"SQLite format 3" and hashlib.sha256(sqlite_bytes).hexdigest() == meta["sqlite_sha256"]


def run_daily_backup_and_watchdog(
    db_path: Optional[str] = None,
    backup_dir: Optional[Path] = None,
    retention_days: int = 14,
    workspace_id: str = "ws_demo",
) -> Dict[str, Any]:
    settings = get_settings()
    src_path = Path(db_path or settings.database_path)
    out_dir = Path(backup_dir or (BASE_DIR / "data" / "backups"))
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Online SQLite backup to temp plain file & integrity_check
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    temp_plain = out_dir / f".tmp-profibuis-{ts}.db"
    src_conn = sqlite3.connect(str(src_path))
    dst_conn = sqlite3.connect(str(temp_plain))
    try:
        src_conn.backup(dst_conn)
        integrity_row = dst_conn.execute("PRAGMA integrity_check;").fetchone()
        integrity_ok = bool(integrity_row and integrity_row[0] == "ok")
    finally:
        dst_conn.close()
        src_conn.close()

    if not integrity_ok:
        temp_plain.unlink(missing_ok=True)
        raise RuntimeError("SQLite PRAGMA integrity_check failed before encryption.")

    plain_bytes = temp_plain.read_bytes()
    temp_plain.unlink(missing_ok=True)

    # 2. Compress + encrypt + authenticate with HMAC-SHA256
    secret = os.getenv("PROFIBUIS_BACKUP_SECRET") or settings.jwt_secret
    key = _derive_encryption_key(secret)
    compressed = zlib.compress(plain_bytes, level=6)
    ciphertext = _xor_stream(compressed, key)
    meta = {
        "format": "profibuis-enc-v1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "sqlite_sha256": hashlib.sha256(plain_bytes).hexdigest(),
        "hmac_sha256": hmac.new(key, ciphertext, hashlib.sha256).hexdigest(),
    }
    enc_path = out_dir / f"profibuis-backup-{ts}.enc"
    enc_path.write_bytes(json.dumps(meta, separators=(",", ":")).encode("utf-8") + b"\n" + ciphertext)

    if not verify_encrypted_backup(enc_path, secret):
        raise RuntimeError("Encrypted backup round-trip verification failed.")

    # 3. 14-Day Retention Pruning
    cutoff_epoch = (datetime.now(timezone.utc) - timedelta(days=retention_days)).timestamp()
    pruned: List[str] = []
    for item in out_dir.glob("profibuis-backup-*.enc"):
        if item.stat().st_mtime < cutoff_epoch:
            pruned.append(item.name)
            item.unlink(missing_ok=True)

    # 4. 48-Hour Token Expiry Watchdog
    watchdog = inspect_token_watchdog(workspace_id, alert_hours=48, db_path=str(src_path))

    return {
        "status": "backup_verified",
        "backup_file": str(enc_path),
        "integrity_verified": True,
        "retention_days": retention_days,
        "pruned_count": len(pruned),
        "watchdog_alerts": watchdog["alerts"],
    }


if __name__ == "__main__":
    summary = run_daily_backup_and_watchdog()
    print(json.dumps(summary, indent=2))
