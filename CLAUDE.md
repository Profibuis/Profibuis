# CLAUDE.md — Profibuis Upgrade Rules

## Role & Goal
Upgrade Profibuis (FastAPI, SQLite WAL, Next.js static export) into a premium, secure web application.

## Non-Negotiable Rules
1. Extend the code. Do not rewrite working modules or delete data.
2. Replace `VALUEOS` with `Profibuis` (UI, config, cookies, `AGENTS.md`) with a safe database and env migration.
3. One domain serves website, client dashboard, admin panel, and API (`/api/v1/...`).
4. The server checks every permission. Deny by default — requests without credentials get `401` unless explicitly public.
5. No secrets in code, logs, or Git. No invented customers, ratings, faces, or unproven claims.
6. Every button must work or be clearly marked `"Coming soon"`.
7. Work one screen / phase at a time: short plan, wait for user OK, build, run tests and build, open in browser (desktop + mobile screenshots for UI screens), report changed files and anything unfinished.
8. Keep `PROGRESS.md` up to date.
