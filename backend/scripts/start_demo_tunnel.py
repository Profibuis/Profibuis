"""Lightweight Cloudflared Demo Tunnel Launcher + QR Badge Generator (₹0 CapEx)."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import qrcode

DEFAULT_CLOUDFLARED = r"C:\Program Files (x86)\cloudflared\cloudflared.exe"


def find_cloudflared() -> str | None:
    found = shutil.which("cloudflared")
    if found:
        return found
    if Path(DEFAULT_CLOUDFLARED).exists():
        return DEFAULT_CLOUDFLARED
    return None


def generate_tunnel_qr_badge(url: str, output_path: Path) -> Path:
    qr = qrcode.QRCode(border=2, box_size=8)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0F172A", back_color="#FFFFFF")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path))
    return output_path


def launch_tunnel(local_port: int = 8000, qr_output: str = "data/demo_tunnel_qr.png") -> None:
    exe = find_cloudflared()
    if not exe:
        print("cloudflared executable not found. Install cloudflared or set PATH.", file=sys.stderr)
        sys.exit(1)

    target = f"http://127.0.0.1:{local_port}"
    print(f"Starting Profibuis Cloudflare TryCloudflare tunnel -> {target}")
    proc = subprocess.Popen(
        [exe, "tunnel", "--url", target],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    url_pattern = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")
    assert proc.stdout is not None
    try:
        for line in proc.stdout:
            print(line.rstrip())
            match = url_pattern.search(line)
            if match:
                public_url = match.group(0)
                badge_path = generate_tunnel_qr_badge(public_url, Path(qr_output))
                print(f"\n[PROFIBUIS LIVE DEMO URL] {public_url}")
                print(f"[PROFIBUIS QR BADGE SAVED] {badge_path.resolve()}\n")
    except KeyboardInterrupt:
        proc.terminate()
        time.sleep(0.5)


if __name__ == "__main__":
    port = int(os.getenv("VALUEOS_PORT", "8000"))
    launch_tunnel(local_port=port)
