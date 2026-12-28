# docs/TEST_REPORT.md

## Executed & Verified Runs (GitHub Actions CI)
- **Workflow:** `.github/workflows/ci.yml`
- **Previous green run (before this commit):** `https://github.com/Profibuis/Profibuis/actions/runs/52301133693` (commit `f159e50`) — **Backend Syntax & Tests: `success`**, **Frontend Static Build: `success`**.
- **Current commit run:** Link reported directly in chat after push completes.

## Test Suites Included
1. `backend/tests/test_phase0_security.py` — Deny-by-default 401 checks, invalid tokens, public endpoints, magic-link non-enumeration.
2. `backend/tests/test_production_hardening.py` — Production environment hardening checks.
3. `backend/tests/test_valueos.py` — End-to-end CRM, billing block (`403`), webhook secret fail-closed (`503`/`401`/`200`), backup script (`backend.scripts.backup_and_watchdog`).
4. `backend/tests/test_oss_foundation.py` — Durable job lifecycle, idempotency deduplication, dead-letter `FAILED_FINAL`, worker refusing fake Morph images (`hardware_required`), tenant isolation on `/api/v1/jobs` & `/api/v1/morph/jobs`, held-license rejection (`Qwen/Qwen-Image`), 12 canonical agents check.

## Not Executed (Requires Missing Server / Hardware / Credentials)
- Live PostgreSQL 16 + `pgvector` RLS migration & negative tests (`NOT_EXECUTED`).
- Open-weight LLM, embedding, reranker, STT, TTS, and Morph GPU inference benchmarks (`NOT_EXECUTED`).
- Flutter Web `flutter analyze` / `flutter test` (`NOT_EXECUTED` in CI/local sandbox).
- Off-site backup restore drill (`NOT_EXECUTED`).
