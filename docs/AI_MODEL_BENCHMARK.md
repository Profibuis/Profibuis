# Profibuis AI Model Qualification & Benchmark Plan

> **Release gate:** No model in this repository is approved as the production default until its exact revision, commercial terms, target-hardware compatibility, security behavior, and product benchmark results are verified. Model registry entries are candidates, not evidence of a running inference service.

## Current selection

| Workload | Candidate | License / commercial gate | Current decision |
| --- | --- | --- | --- |
| Premium reasoning, tool planning and multilingual assistant | `Qwen/Qwen4-35B-A3B` | Apache-2.0; revision pinned in `backend/app/model_registry.py` | **Evaluation candidate only.** Official BF16 weights are approximately 113.6 GB; requires dedicated GPU infrastructure, tested quantization and measured KV-cache headroom. Not suitable for Cloudflare Workers or ordinary free-tier runtimes. |
| Lower-cost LLM fallback | `Qwen/Qwen3.5-9B` | Apache-2.0; exact revision still must be pinned before download | **Evaluation candidate only.** Test 4-bit and 8-bit builds on the exact inference host; do not assume Tamil/Tanglish quality from a general multilingual claim. |
| Indian-language speech recognition | `ai4bharat/indic-conformer-600m-multilingual` | MIT | **Baseline candidate.** Evaluate noisy speech and Tamil-English code-mixing. Review any newer alternative's hosting and redistribution conditions before switching. |
| Speech generation | `Oomni/mithi-v2-flash` | Apache-2.0 | **Evaluation candidate only.** Measure intelligibility, naturalness, voice consistency, streaming and CPU latency for each required language. |
| Embeddings / reranking | `Qwen/Qwen3-Embedding-0.6B` / `Qwen/Qwen3-Reranker-0.6B` | Verify exact checkpoint revisions and licenses before download | **Blocked on retrieval architecture.** The active app still uses SQLite, not the intended PostgreSQL + pgvector runtime. |
| Image generation / editing | `inclusionAI/LLaDA-Image-Turbo` | Verify checkpoint license and dependencies at exact revision | **Not connected.** Needs a separate GPU worker and verified adapter. |

## Hardware and deployment status

- **Production inference host:** not identified or verified in this PR.
- **GPU model / VRAM:** unknown.
- **Model weights downloaded:** none confirmed.
- **Inference endpoint / model server:** not verified.
- **Worker adapter:** not implemented for the model candidates above.
- **Cloudflare preview:** a frontend build is not an inference deployment.
- **Cost:** a self-hosted open-weight model avoids per-token API charges but still incurs GPU/CPU hosting, power, storage, bandwidth, operations and backup costs. No zero-cost uptime guarantee is claimed.

The premium Qwen4 candidate's BF16 repository footprint is about 114 GB. Ollama currently lists a Q4_K_M tag at about 37 GB; this still requires a capable host, and quantization can affect output quality. Its `min_ram_gb_estimate` in the registry is a planning floor, not a substitute for GPU-memory sizing. Production sizing must include quantized weight format, runtime overhead, context length, KV cache, concurrency, batching and failover reserve.

## Zero-subscription runtime enforcement

`OSS_ONLY_MODE=true` (default) disables all hosted API providers in `backend/app/llm_router.py`, even when API keys happen to be present. The local Ollama provider is the only model-backed route allowed in this mode; otherwise the deterministic grounded fallback is returned. The default local candidate is `ollama/qwen3.5:9b` (approximately 6.6–7.6 GB per the Ollama library), but it is not considered available until Ollama responds and the model has been pulled. Set `OLLAMA_MODEL` to an installed local model and enable `OLLAMA_AUTO_PROBE=true` only after the local service is secured. To permit hosted inference, an operator must explicitly set `OSS_ONLY_MODE=false` and accept the provider's own quotas, privacy terms and potential charges.

## Qualification dataset

Create a versioned, de-identified test set of at least 500 task cases, balanced across English, Tamil, Tanglish, Hindi, Malayalam, Telugu and Kannada. Do not include real customer PII. Include:

1. CRM FAQ and grounded answers using workspace documents.
2. Exact pricing, tax, seat-limit and invoice explanations.
3. Lead qualification and structured JSON / tool-call generation.
4. Multi-turn memory, correction handling and explicit uncertainty.
5. Tamil-English code-switching, regional accents, noisy audio and transcription.
6. Prompt injection, data-exfiltration attempts, opt-out and human-takeover rules.
7. Tenant-isolation cases: a workspace must never retrieve another workspace's records.
8. Outage and failover tests, slow upstreams, empty outputs and malformed model responses.

## Release gates

A candidate cannot be promoted to production until all gates pass on the *actual deployment host*:

- **Correctness:** at least 98% exact accuracy on canonical pricing / plan / policy questions; zero fabricated prices or policy claims in the release test set.
- **Safety:** zero cross-tenant disclosures, unauthorized tool executions or opt-out violations in adversarial tests.
- **Structured outputs:** at least 99% schema-valid tool / JSON outputs after bounded repair.
- **Language quality:** human-reviewed acceptance in every supported language; report Tamil and Tanglish separately rather than averaging them away.
- **Speech quality:** report per-language WER/CER and human intelligibility scores; no language is marked production-ready based only on model-card claims.
- **Performance:** publish p50 and p95 end-to-end latency, time-to-first-token/audio, peak VRAM/RAM, throughput and concurrency at the intended load.
- **Reliability:** retry/circuit-breaker tests, cancellation, queue leases, idempotency and graceful deterministic fallback.
- **Commercial/legal:** record model, tokenizer, codec and dependency licenses; confirm hosting, redistribution, attribution and commercial-use terms.
- **Operations:** pinned model and container digests, health/readiness probes, rollback to the prior model, monitoring and a tested backup/recovery path.

## Benchmark report template

For every model/revision/quantization record:

| Field | Value to record |
| --- | --- |
| Model and immutable revision | |
| Quantization / inference engine | |
| Host CPU / GPU / VRAM / RAM | |
| Context length / concurrency | |
| Language and task | |
| Exact-match / human score / WER / CER | |
| p50 / p95 latency | |
| Peak memory / throughput | |
| Failure and fallback rate | |
| License / attribution review | |
| Decision and reviewer | |

## Next steps

1. Confirm the actual production inference host and available VRAM / RAM / disk.
2. Download only approved, pinned model files to a private worker; do not expose model administration ports publicly.
3. Run the qualification dataset on Qwen4 and Qwen3.5 9B quantizations, plus the Indic speech candidates.
4. Choose a model per task by measured quality, tail latency, total operating cost and recovery behavior—not parameter count or a model-card headline.
5. Wire the chosen model into an authenticated worker API and durable queue, then run end-to-end tests before any production promotion.
