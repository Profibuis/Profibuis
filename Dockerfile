# ==============================================================================
# Profibuis — Single-Container Production Dockerfile (Next.js Export + FastAPI)
# Works on AWS App Runner / EC2, Google Cloud Run, Render ($PORT), or any VPS.
# ENV=production hides /docs, /redoc and /openapi.json.
# ==============================================================================

FROM node:24-alpine AS frontend-builder

WORKDIR /app/frontend
ENV NEXT_TELEMETRY_DISABLED=1

COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund

COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RUNTIME_MODE=native_lite \
    ENV=production \
    DATABASE_PATH=/app/data/profibuis.db \
    PORT=7860

WORKDIR /app

# Non-root user (uid 1000)
RUN useradd -m -u 1000 profibuis

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r ./backend/requirements.txt

COPY backend/ ./backend/
COPY --from=frontend-builder /app/frontend/out ./backend/static

RUN rm -rf ./backend/tests && \
    mkdir -p /app/data /app/logs && \
    chown -R 1000:1000 /app

USER 1000

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD python -c "import os,urllib.request;urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\",\"7860\")}/health',timeout=4)" || exit 1

CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-7860} --proxy-headers --forwarded-allow-ips=\"${FORWARDED_ALLOW_IPS:-127.0.0.1}\""]
