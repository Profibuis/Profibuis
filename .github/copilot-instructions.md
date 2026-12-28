# AetherOS Copilot Workspace Instructions

## Product identity
- The default central brand is `AetherOS`, described as "The Autonomous Business Operating System That Moves Your Company Forward."
- Keep brand name, domain, tagline, and SVG emblem centralized in:
  - `frontend/src/config/brand.ts`
  - `backend/core/brand.py`
- Credit founders as Ashwin G (Founder, Chairman & CEO) and Karthick V (Co-Founder, Executive Director & Managerial HR).
- Preserve existing data, database records, working files, and public routes.

## Brand and UI safety
- Never add microphone icons, Web Speech API hooks, or voice controls.
- Never mention third-party competitor brand names in copy, comparisons, outreach, or tests.
- Contrast only against "Manual Spreadsheets" and "Legacy Per-Seat Software".
- Do not add fake connected states or contradictory zero metrics.

## Footprint and runtime
- Keep the native Lite footprint below 1.5 GB.
- Use SQLite WAL in `native_lite` mode and the in-memory cache.
- Use LiteLLM failover: Groq -> Google AI Studio -> OpenRouter :free -> local fallback.
- Use pure-Python reportlab and qrcode for PDF/PNG documents.
- Never download local multi-gigabyte model weights or heavy Chromium binaries.

## Engineering standards
- FastAPI uses Pydantic v2, parameterized SQLite queries, tenant isolation, and Zero-Trust guards.
- Frontend is Next.js App Router with TypeScript and Lucide icons.
- Add focused tests for behavior changes, and keep existing tests passing.
- Run `pytest` and `npm run build` after implementation changes.
