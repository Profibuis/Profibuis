# docs/AI_MODEL_BENCHMARK.md

> **Honesty notice:** No model weights have been downloaded or benchmarked on GPU/production hardware yet. Zero fabricated latency, accuracy, or multilingual scores are reported here.

## Measured Environment
- OS: `Windows-11-10.0.26300-SP0`, Arch: `AMD64`, CPU Cores: `8`, Disk Free: `301.17 GB`
- GPU / VRAM: `UNVERIFIED` (CIM query blocked in sandbox; no cloud GPU provisioned)

## Benchmark Execution Status

| Task / Language | Candidate Model | Status | Notes |
| --- | --- | --- | --- |
| Primary LLM (structured JSON, tools, English/Tamil/Hindi/Malayalam/Telugu/Kannada) | `Qwen/Qwen4-35B-A3B` | `NOT_EXECUTED` | 35B total / ~3B active MoE; requires high RAM/VRAM |
| Compact LLM fallback | `Qwen/Qwen3.5-9B` | `NOT_EXECUTED` | First CPU-quantised / single-GPU candidate |
| Embeddings & retrieval | `Qwen/Qwen3-Embedding-0.6B` | `NOT_EXECUTED` | Pending live PostgreSQL + pgvector |
| Reranking | `Qwen/Qwen3-Reranker-0.6B` | `NOT_EXECUTED` | Verify license revision first |
| Indic STT (code-mixing, noise) | `ai4bharat/indic-conformer-600m-multilingual` | `NOT_EXECUTED` | MIT; 22 Indian languages |
| Global STT fallback | `openai/whisper-large-v3` | `NOT_EXECUTED` | MIT; 1.55B params |
| Fast Indic TTS | `Oomni/mithi-v2-flash` | `NOT_EXECUTED` | Apache-2.0; 99.1M params |
| Native Indic TTS fallback | `maya-research/maya2-native` | `NOT_EXECUTED` | Apache-2.0 + CC-BY-4.0 Mimi attribution |
| Morph image gen/edit | `inclusionAI/LLaDA-Image-Turbo` | `NOT_EXECUTED` | Apache-2.0; requires GPU worker |
| Morph fallback | `black-forest-labs/FLUX.1-schnell` | `NOT_EXECUTED` | Apache-2.0; 12B params |

## Next Action When Hardware Is Available
1. Pin exact Hugging Face commit SHAs into `backend/app/model_registry.py`.
2. Download weights on the target Linux host (never expose model admin ports publicly).
3. Run a 100-task de-identified evaluation set across English, Tamil, Tanglish, Hindi, Malayalam, Telugu, and Kannada and record real p50/p95 latency, memory, and groundedness scores.
