# PROJECT_ARCHITECTURE.md — VALUEOS System Architecture

## 1. High-Level Overview
VALUEOS is a **Universal Sector-Adaptive Autonomous Agentic CRM** structured around a clean dual-runtime Python + Next.js monorepo:

```
ValueOS/
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI entrypoint, CORS, static serving, health & telemetry
│   │   ├── config.py              # Settings (native_lite vs docker_slim, currency rates, 5-provider LLM)
│   │   ├── db.py                  # SQLite WAL + FTS5 / PostgreSQL abstraction + migrations
│   │   ├── security.py            # JWT auth, PBKDF2 hashing, anti-poaching PII masking, brand-safety guard
│   │   ├── llm_router.py          # LiteLLMModel 5-Provider Free Cloud Failover Circuit Breaker
│   │   ├── agents/
│   │   │   ├── base.py            # Agent base class, X-Ray trace recording, EvidenceReceipt model
│   │   │   └── registry.py        # All 11 autonomous agents/swarms & orchestrator
│   │   ├── services/
│   │   │   ├── sector_morph.py    # 60s Sector Morph engine + 10-language script templates
│   │   │   ├── auto_mcp.py        # Context-aware Auto-MCP server matcher & audit logger
│   │   │   ├── doc_gen.py         # Pure-Python <1s PDF/PNG QR pamphlets + GST/VAT invoices (reportlab+qrcode+Pillow)
│   │   │   ├── billing.py         # 5-tier global fixed pricing, Razorpay/UPI & Stripe checkout, 3-day grace guard
│   │   │   ├── growth_cadence.py  # 4-stage B2B waterfall, ICP>=85 gate, 3-touch/90-day cooldown, NL opt-out
│   │   │   └── migration.py       # 2-minute CSV migration + Tally/QuickBooks/Xero accounting exports
│   │   └── routers/               # Modular REST API routers (/api/v1/*)
│   └── tests/                     # Comprehensive pytest suite (100% pass gate)
├── frontend/                      # Next.js 15 App Router (Sunlit 90/8/2 UI, TypeScript, static export)
│   ├── src/app/                   # /, /crm, /agents, /platform, /sandbox, /strategy, /about
│   └── src/components/            # SectorMorphPlayground, PeekDrawer, CommandPalette (Voice-to-CRM), EvidenceReceipt, etc.
├── deploy/                        # docker-compose.slim.yml, Dockerfile.backend, Dockerfile.frontend, nginx, .env.example
├── scripts/                       # start_demo_tunnel.py (cloudflared + QR), seed_demo.py
├── README.md                       # Hugging Face Space header + project overview
├── AGENTS.md
├── PROJECT_ARCHITECTURE.md
└── IMPLEMENTATION_ROADMAP.md
```

## 2. Five-Provider Free Cloud Failover Circuit Breaker
All intelligence calls pass through `CircuitBreakerLLMRouter`:
1. **Provider 1**: `groq/llama-3.3-70b-versatile` (Groq Free Tier)
2. **Provider 2**: `gemini/gemini-2.0-flash` (Google AI Studio Free Tier)
3. **Provider 3**: `cerebras/llama3.1-70b` (Cerebras Free Tier)
4. **Provider 4**: `openrouter/meta-llama/llama-3.3-70b-instruct:free` (OpenRouter `:free`)
5. **Provider 5**: `ollama/llama3.2:3b` (Optional VPS/external Ollama endpoint)
- **Circuit Breaker State**: Tracks consecutive failures per provider (`OPEN` cooldown 60s -> `HALF_OPEN` -> `CLOSED`), records latency and provider used into X-Ray Replay, and falls back to deterministic grounded rule-engine templates (`0%` price hallucination) when no external API keys are present.

## 3. Data & Trust Architecture
- **SQLite WAL + FTS5 (`native_lite`)**: Zero-config local file (`data/valueos.db`) with instant full-text search across leads, transcripts, and opportunity cases.
- **Anti-Poaching Data Masking**: Role-based PII masking (`+91 ••••••4210`, `a***@company.com`) for non-owner reps with audited unmask logs.
- **Evidence Receipts**: Every AI score, quote, or ROI claim attaches `{source_field, quote_snippet, confidence, verified_price}` so the UI renders dotted-underline verification tooltips with `0%` price hallucination.
- **2-Hour Human Takeover (`H`)**: Clicking `H` (or API `/leads/{id}/takeover`) pauses autonomous messaging on that lead for 120 minutes with explicit countdown and audit trail.
