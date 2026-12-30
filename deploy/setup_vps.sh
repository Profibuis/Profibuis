#!/usr/bin/env bash
set -euo pipefail

# Profibuis — Zero-Bloat Production VPS Setup (Ubuntu 22.04 / 24.04)
# FastAPI + SQLite WAL + Next.js static export behind Caddy automatic HTTPS.
#
# Usage (run from anywhere, after copying the project to $APP_DIR):
#   sudo DOMAIN=profibuis.com bash deploy/setup_vps.sh
# Before buying a .com you can use a free DuckDNS hostname: DOMAIN=profibuis.duckdns.org

APP_DIR="${APP_DIR:-/opt/profibuis}"
DOMAIN="${DOMAIN:-profibuis.duckdns.org}"
APP_USER="${APP_USER:-profibuis}"

if [ ! -f "$APP_DIR/backend/app/main.py" ]; then
  echo "Project not found in $APP_DIR. Copy the Profibuis folder there first (or set APP_DIR)." >&2
  exit 1
fi

echo "[1/6] Installing prerequisites (Python 3, Node 20, Caddy)..."
apt-get update -y
apt-get install -y python3 python3-venv python3-pip curl gnupg debian-keyring debian-archive-keyring apt-transport-https ca-certificates
if ! command -v node >/dev/null 2>&1 || ! node -v | grep -qE '^v(2[0-9])'; then
  curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
  apt-get install -y nodejs
fi
if ! command -v caddy >/dev/null 2>&1; then
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -y && apt-get install -y caddy
fi

id -u "$APP_USER" >/dev/null 2>&1 || useradd --system --home "$APP_DIR" --shell /usr/sbin/nologin "$APP_USER"
mkdir -p "$APP_DIR/data" "$APP_DIR/logs"

echo "[2/6] Building Python virtualenv..."
cd "$APP_DIR"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r backend/requirements.txt

echo "[3/6] Building static frontend..."
cd "$APP_DIR/frontend"
npm ci --no-audit --no-fund
NEXT_TELEMETRY_DISABLED=1 NODE_OPTIONS="--max-old-space-size=2048" npm run build
cd "$APP_DIR"

echo "[4/6] Writing production environment (.env)..."
if [ ! -f "$APP_DIR/.env" ]; then
  cat > "$APP_DIR/.env" <<ENVEOF
ENV=production
RUNTIME_MODE=native_lite
DATABASE_PATH=$APP_DIR/data/profibuis.db
CUSTOM_DOMAIN=$DOMAIN
PUBLIC_BASE_URL=https://$DOMAIN
PROFIBUIS_BRAND_DOMAIN=$DOMAIN
VALUEOS_JWT_SECRET=$(python3 -c 'import secrets;print(secrets.token_urlsafe(48))')
PROFIBUIS_BACKUP_SECRET=$(python3 -c 'import secrets;print(secrets.token_urlsafe(48))')
# VALUEOS_ADMIN_EMAIL=you@yourcompany.com
# VALUEOS_ADMIN_PASSWORD=choose-a-strong-password
# HF_API_TOKEN=hf_...
ENVEOF
  chmod 600 "$APP_DIR/.env"
fi
chown -R "$APP_USER:$APP_USER" "$APP_DIR"

echo "[5/6] Configuring systemd service & Caddy HTTPS for $DOMAIN..."
WWW_LINE=""
case "$DOMAIN" in
  *.duckdns.org|www.*) ;;
  *) WWW_LINE=", www.$DOMAIN" ;;
esac
sed -e "s|__DOMAINS__|$DOMAIN$WWW_LINE|" "$APP_DIR/deploy/Caddyfile" > /etc/caddy/Caddyfile
systemctl reload caddy || systemctl restart caddy

cat > /etc/systemd/system/profibuis.service <<EOF
[Unit]
Description=Profibuis Autonomous Business Operating System
After=network.target

[Service]
Type=simple
User=$APP_USER
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
# Single worker: rate limiter, quarantine and semantic cache are in-process (SQLite WAL handles concurrency)
ExecStart=$APP_DIR/.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --proxy-headers
Restart=always
RestartSec=3
NoNewPrivileges=true
ProtectSystem=full
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF

cat > /etc/systemd/system/profibuis-worker.service <<EOF
[Unit]
Description=Profibuis Durable Background Job Worker
After=network.target profibuis.service

[Service]
Type=simple
User=$APP_USER
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/.venv/bin/python -m backend.worker
Restart=always
RestartSec=5
NoNewPrivileges=true
ProtectSystem=full
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now profibuis
systemctl restart profibuis
systemctl enable --now profibuis-worker

echo "[6/6] Installing daily encrypted backup & 48h token watchdog cron..."
CRON_LINE="0 2 * * * cd $APP_DIR && set -a && . $APP_DIR/.env && set +a && $APP_DIR/.venv/bin/python backend/scripts/backup_and_watchdog.py >> $APP_DIR/logs/backup.log 2>&1"
(crontab -u "$APP_USER" -l 2>/dev/null | grep -v "backup_and_watchdog.py"; echo "$CRON_LINE") | crontab -u "$APP_USER" -

echo
echo "Profibuis is live at https://$DOMAIN (certificate issues automatically once DNS points here)."
if [ -f "$APP_DIR/data/.admin_initial_password" ]; then
  echo "Initial admin password: $(cat "$APP_DIR/data/.admin_initial_password")  (set VALUEOS_ADMIN_PASSWORD in $APP_DIR/.env to choose your own)"
fi
