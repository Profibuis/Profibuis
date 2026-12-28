# docs/OPEN_SOURCE_LICENSE_REGISTER.md

> Verify exact Hugging Face repository commit SHA, tokenizer files, and bundled assets **before** downloading or enabling commercial production use.

## A. AI Model Candidates

| Model Repo ID | Role | Verified License | Commercial Use | Status |
| --- | --- | --- | --- | --- |
| `Qwen/Qwen4-35B-A3B` | Primary MoE LLM (35B total / ~3B active) | Apache-2.0 | Permitted | `CANDIDATE_NOT_DOWNLOADED` |
| `Qwen/Qwen3.5-9B` | Compact LLM fallback | Apache-2.0 | Permitted | `CANDIDATE_NOT_DOWNLOADED` |
| `Qwen/Qwen3-Embedding-0.6B` | Multilingual embeddings | Apache-2.0 | Permitted | `CANDIDATE_NOT_DOWNLOADED` |
| `Qwen/Qwen3-Reranker-0.6B` | Reranker | Verify exact card/revision | Review required | `CANDIDATE_NOT_DOWNLOADED` |
| `ai4bharat/indic-conformer-600m-multilingual` | Indian-language STT (22 langs) | MIT | Permitted | `CANDIDATE_NOT_DOWNLOADED` |
| `openai/whisper-large-v3` | Global multilingual STT fallback | MIT | Permitted | `CANDIDATE_NOT_DOWNLOADED` |
| `Oomni/mithi-v2-flash` | Fast Indic TTS (99.1M params) | Apache-2.0 | Permitted | `CANDIDATE_NOT_DOWNLOADED` |
| `maya-research/maya2-native` | Indic TTS fallback (2.5B params) | Apache-2.0 (bundled Mimi codec: **CC-BY-4.0**) | Permitted w/ attribution | `CANDIDATE_NOT_DOWNLOADED` |
| `inclusionAI/LLaDA-Image-Turbo` | Morph image generation/editing | Apache-2.0 | Permitted | `CANDIDATE_NOT_DOWNLOADED` |
| `black-forest-labs/FLUX.1-schnell` | Morph fallback (12B; NOT `-dev`) | Apache-2.0 | Permitted | `CANDIDATE_NOT_DOWNLOADED` |
| `Qwen/Qwen-Image` | Image editing candidate | Custom / checkpoint-dependent | **Review required** | **`HELD_LICENSE_REVIEW`** (blocked in API) |

## B. Application Stack Software

| Component | License | Commercial Use | Notes |
| --- | --- | --- | --- |
| FastAPI / Starlette / Pydantic / Uvicorn | MIT / BSD-3 | Permitted | Core API |
| Next.js / React / Lucide | MIT / ISC | Permitted | Static frontend (`frontend/`) |
| PostgreSQL 16 + pgvector | PostgreSQL License | Permitted | Target multi-tenant production DB |
| Caddy 2 | Apache-2.0 | Permitted | Reverse proxy & automatic TLS |
| ReportLab / Pillow / QRCode | BSD | Permitted | Deterministic PDF & QR rendering |
| LiteLLM | MIT | Permitted | Local/provider-independent adapter |
| `sqlglot` | MIT | Permitted | Guarded read-only SQL parsing |
| `pytest` | MIT | Permitted | Dev/CI testing only |
| `supabase_flutter` / `go_router` | MIT / BSD | Permitted | Preserved inside `flutter_web/` |
