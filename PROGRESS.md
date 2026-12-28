# Profibuis Upgrade Progress

- [x] `AGENTS.md` & `CLAUDE.md` updated to Profibuis
- [x] Phase 0 (FastAPI): Security Hotfix (43/43 pytest passing, CSP configured for Flutter Web + Supabase)
- [x] Phase 3 (Supabase): Project `Profibuis` (`yqwfcbsybmcrqorqxwvd`, `ap-south-1`) created & `ACTIVE_HEALTHY`
  - [x] `001_profibuis_core_schema` (15 normalized tables + indexes)
  - [x] `002_rls_realtime_storage` (RLS on all public tables, Realtime on 4 tables, `profibuis-uploads` & `profibuis-assets` Storage buckets)
  - [x] `003_seed_canonical_agents` (12 canonical AI agents seeded)
  - [x] `004_auto_provision_org_on_signup` (auto-creates profile, organization, workspace, and ADMIN membership on signup)
  - [x] Security Advisors verified: 0 lints
- [x] Phase 2 (Flutter Web): `flutter_web/` built (`flutter test` 1/1 passed, `flutter build web --release` succeeded) and wired into FastAPI `main.py`
  - [x] Home (Navbar, Hero + Live Workspace Preview, 6 Feature Bento Cards, Live Blueprint Creator, 12 AI Agent Characters, 16-Module Tour, 5-Tier Pricing, FAQ, Pilot Form, Cinematic Intro Modal, Floating Teri™ AI Assistant)
  - [x] Auth (`/login`, `/signup` with password reset)
  - [x] Workspace Shell (`Ctrl+K` Command Palette, Responsive Sidebar/Drawer, Dark/Light Theme)
  - [x] Pages: `/dashboard` (Realtime KPIs & Execution Feed), `/agents`, `/leads`, `/workflows`, `/analytics` (HITL approval gate), `/onboarding`, `/learning`, `/settings`
- [x] Phase 11 (Browser Verification): Verified at `1440×900` desktop & `380×844` mobile with 0 console/CSP errors and 0 failed network requests.
