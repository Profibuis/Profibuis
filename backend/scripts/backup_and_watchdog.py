"""Profibuis Automated Encrypted Database Backup (14-Day Retention) & 48h Token Watchdog.

Usage:
    python scripts/backup_and_watchdog.py
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import sqlite3
import sys
import zlib
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app.config import BASE_DIR, get_settings  # noqa: E402
from backend.app.services.enterprise_ops import inspect_token_watchdog  # noqa: E402


_LEGACY_BACKUP_SALT = b"profibuis-backup-salt-v1"
_BACKUP_FORMAT_V2 = "profibuis-aesgcm-v2"
_BACKUP_KDF_ITERATIONS = 600_000


def _derive_encryption_key(secret: str, salt: bytes, iterations: int = _BACKUP_KDF_ITERATIONS) -> bytes:
    if len(salt) != 16 or not 100_000 <= int(iterations) <= 1_000_000:
        raise ValueError("Invalid backup encryption parameters.")
    return hashlib.pbkdf2_hmac("sha256", secret.encode("utf-8"), salt, int(iterations), dklen=32)


def _legacy_derive_encryption_key(secret: str) -> bytes:
    """Read-only compatibility for the old v1 backup envelope."""
    return hashlib.pbkdf2_hmac("sha256", secret.encode("utf-8"), _LEGACY_BACKUP_SALT, 100_000, dklen=32)


def _xor_stream(data: bytes, key: bytes) -> bytes:
    """Legacy v1 decoder only. New backups are encrypted with AES-256-GCM."""
    out = bytearray(len(data))
    counter = 0
    for i in range(0, len(data), 32):
        block = hashlib.sha256(key + counter.to_bytes(4, "big")).digest()
        counter += 1
        chunk = data[i : i + 32]
        for j, b in enumerate(chunk):
            out[i + j] = b ^ block[j]
    return bytes(out)


def _canonical_backup_header(meta: Dict[str, Any]) -> bytes:
    return json.dumps(meta, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _encrypt_backup_envelope(sqlite_bytes: bytes, secret: str) -> bytes:
    """Compress and encrypt a SQLite snapshot with AES-256-GCM and a fresh salt/nonce."""
    if (
        not secret
        or len(secret) < 32
        or len(set(secret)) < 8
        or any(marker in secret.lower() for marker in ("change_me", "change-me", "changeme", "example", "replace"))
    ):
        raise ValueError("PROFIBUIS_BACKUP_SECRET must be a unique random secret of at least 32 characters.")
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = _derive_encryption_key(secret, salt)
    meta = {
        "format": _BACKUP_FORMAT_V2,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "kdf": "PBKDF2-HMAC-SHA256",
        "iterations": _BACKUP_KDF_ITERATIONS,
        "salt_b64": base64.urlsafe_b64encode(salt).decode("ascii"),
        "nonce_b64": base64.urlsafe_b64encode(nonce).decode("ascii"),
        "sqlite_sha256": hashlib.sha256(sqlite_bytes).hexdigest(),
    }
    header = _canonical_backup_header(meta)
    ciphertext = AESGCM(key).encrypt(nonce, zlib.compress(sqlite_bytes, level=6), header)
    return header + b"\n" + ciphertext


def verify_encrypted_backup(envelope_path: Path, secret: str) -> bool:
    """Authenticate and decrypt v2 AES-GCM backups; retain verification for legacy v1 archives."""
    try:
        raw = envelope_path.read_bytes()
        header_end = raw.index(b"\n")
        header = raw[:header_end]
        meta = json.loads(header.decode("utf-8"))
        ciphertext = raw[header_end + 1 :]

        if meta.get("format") == _BACKUP_FORMAT_V2:
            salt = base64.urlsafe_b64decode(meta["salt_b64"].encode("ascii"))
            nonce = base64.urlsafe_b64decode(meta["nonce_b64"].encode("ascii"))
            if len(nonce) != 12 or meta.get("kdf") != "PBKDF2-HMAC-SHA256":
                return False
            key = _derive_encryption_key(secret, salt, int(meta["iterations"]))
            authenticated_header = _canonical_backup_header(meta)
            compressed = AESGCM(key).decrypt(nonce, ciphertext, authenticated_header)
        elif meta.get("format") == "profibuis-enc-v1":
            key = _legacy_derive_encryption_key(secret)
            expected_mac = hmac.new(key, ciphertext, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected_mac, meta.get("hmac_sha256", "")):
                return False
            compressed = _xor_stream(ciphertext, key)
        else:
            return False

        sqlite_bytes = zlib.decompress(compressed)
        return (
            sqlite_bytes[:15] == b"SQLite format 3"
            and hashlib.sha256(sqlite_bytes).hexdigest() == meta["sqlite_sha256"]
        )
    except (OSError, ValueError, KeyError, TypeError, UnicodeDecodeError, zlib.error, InvalidTag):
        return False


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
    os.chmod(temp_plain, 0o600)
    try:
        src_conn.backup(dst_conn)
        integrity_row = dst_conn.execute("PRAGMA integrity_check;").fetchone()
        integrity_ok = bool(integrity_row and integrity_row[0] == "ok")
        if not integrity_ok:
            raise RuntimeError("SQLite PRAGMA integrity_check failed before encryption.")
        plain_bytes = temp_plain.read_bytes()
    finally:
        dst_conn.close()
        src_conn.close()
        # Never leave the temporary plaintext database behind on success or failure.
        temp_plain.unlink(missing_ok=True)

    # 2. Compress + authenticate + encrypt using AES-256-GCM with fresh salt and nonce.
    secret = (os.getenv("PROFIBUIS_BACKUP_SECRET") or "").strip()
    if settings.is_production and (
        len(secret) < 32 or "change_me" in secret.lower() or "changeme" in secret.lower()
    ):
        raise RuntimeError("Set a unique PROFIBUIS_BACKUP_SECRET (at least 32 random characters) before production backups.")
    if not secret:
        secret = settings.jwt_secret  # Local development convenience only.
    enc_path = out_dir / f"profibuis-backup-{ts}.enc"
    enc_path.write_bytes(_encrypt_backup_envelope(plain_bytes, secret))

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
