# Work Breakdown Structure (WBS) — JodaChess (`v0.1.0` + `v0.2.0`)

**Repository:** [`meksico/JodaChess`](https://github.com/meksico/JodaChess)
**GitHub Project (v2):** [JodaChess v0.1 POC](https://github.com/users/meksico/projects/7)
**Milestones:** `v0.1.0` (`65 SP` · Done) + `v0.2.0` (`65 SP` across 3 Epics, 6 Features, 11 Stories · `130 SP` cumulative)

---

<!-- WBS-SUMMARY-CARD:START -->
## 0. Project Executive Summary Card

> **Project:** `JodaChess` · **Archetype:** `fullstack-web` · **Status:** `ACTIVE` · **Milestone:** `v0.2.0`  
> **Navigation:** [Global Portfolio (`PORTFOLIO.md`)](https://github.com/meksico/agentic-library/blob/main/PORTFOLIO.md) · [SRS Baseline](./SRS.md) · [Telemetry Ledger](./.wbs/telemetry.jsonl) · **Last Synced:** `2026-12-05 14:37 UTC`

| Delivery & Velocity | Value | PM / PO Health Score | Value | Band |
| :--- | :--- | :--- | :---: | :---: |
| **Progress (`SP`)** | `██████░░░░` `60.0%` (`78 / 130 SP` · `17/25` stories) | **Value Delivery Ratio (`VDR`)** | `73.6%` | `GREEN` |
| **Active Speed** | `31.4 min/SP` (`1.91 SP/hr`) | **Governance Overhead Tax (`OHT`)** | `17.1%` | `GREEN` |
| **Unit Economics** | Pure `~$0.45/SP` · Loaded TCO `~$0.56/SP` | **Rework Ratio (`RWR`)** | `11.5%` | `GREEN` |
| **Total Spend (TCO)** | `80.74M` tok (`5.88M/74.00M/857k`) · `~$38.86` · Cache `92.6%` | **Cost Perf. Index (`CPI`)** | `1.00` | `GREEN` |
| **Remaining Forecast** | ~27.2h · ~$28.87 | **Calibration Source** | `Local (15 stories)` | `RED` |

| Cost Decomposition Bucket | Absolute Tokens | API-Eq. USD | Share (`%`) | Distribution | Band |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **1. Planning & Discovery** *(SRS, arch, reading, plans)* | `35.33M` | `~$16.61` | `42.7%` | `████▌░░░░░` | `RED` |
| **2. Delivery & Coding** *(production code, UI, first-pass tests)* | `20.53M` | `~$12.00` | `30.9%` | `███░░░░░░░` | `AMBER` |
| **3. Verification & Rework** *(QA runs, test-fix loops, bugs)* | `9.31M` | `~$3.63` | `9.3%` | `█░░░░░░░░░` | `GREEN` |
| **4. Governance & Ops** *(global rules, WBS/GitHub sync, git)* | `15.57M` | `~$6.63` | `17.1%` | `█▌░░░░░░░░` | `GREEN` |
| **Total Project TCO (`Direct + Overhead`)** | **`80.74M`** | **`~$38.86`** | `100.0%` | `██████████` | **`RED`** |
<!-- WBS-SUMMARY-CARD:END -->

---

## 1. Executive Status Board (Cold-Start Fast Track)

1. **Active Target (`READY` — Next Up):**
   - [`#35`](https://github.com/meksico/JodaChess/issues/35) — **`[STORY]` Implement Curriculum Domain Models, Static JSON Catalog Loader, user_module_progress & Idempotent POST /api/curriculum/sessions** (`8 SP`, `P0`, `v0.2.0`)
2. **Queued (`BACKLOG` — `v0.2.0` MVP 1 · `44 SP` remaining after `#35`):**
   - [`#36`](https://github.com/meksico/JodaChess/issues/36) (`5 SP`), [`#38`](https://github.com/meksico/JodaChess/issues/38) (`5 SP`), [`#39`](https://github.com/meksico/JodaChess/issues/39) (`8 SP`), [`#40`](https://github.com/meksico/JodaChess/issues/40) (`8 SP`), [`#43`](https://github.com/meksico/JodaChess/issues/43) (`8 SP`), [`#44`](https://github.com/meksico/JodaChess/issues/44) (`5 SP`), [`#46`](https://github.com/meksico/JodaChess/issues/46) (`5 SP`)
   - *(Phase D — Curriculum Phases 3–6 Endgames, Imbalances, Woodpecker, Yusupov — queued for `v0.3.0`.)*
3. **Last Completed (`DONE`):**
   - [`#32`](https://github.com/meksico/JodaChess/issues/32) — **`[STORY]` Paginate GET /api/admin/feedback with Date Bounds, Cursors & Aggregate Counter Doc** (`5 SP`, `P1` — completes Feature `#31` & Epic `#27` Phase A)

---

## 2. Milestones

| Milestone | Scope | Target Outcome | Total SP | Completed SP |
| --- | --- | --- | --- | --- |
| `v0.1.0` | POC Baseline + Landscape UX Prototype + Playable Core + Gemini Coach + 5D/Feedback + Cloud Run `europe-west1` | Live shareable POC URL collecting real beginner feedback at $0/near-$0 GCP cost | 65 | 65 |
| `v0.2.0` | Platform Hardening + Phase 1–2 Playable Curriculum (Static JSON Catalog + Dual-Rule Engine) + Streaks & 32-Badge Telemetry | MVP 1 vertical slice with 48 playable curriculum modules, `0` Firestore catalog reads, and full `STRK-01..08` / `ACH-*` loop | 65 | 13 |

---

## 3. Master WBS Hierarchy

| Issue | Title & Scope | WBS Level | Priority | SP | Status | Actual Spend | Milestone |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [`#1`](https://github.com/meksico/JodaChess/issues/1) | **[EPIC] JodaChess v0.1 POC Governance, UX Prototype & Foundation** | Epic | P0 - Critical | Σ 16 | DONE | — | v0.1.0 |
| [`#2`](https://github.com/meksico/JodaChess/issues/2) | **[FEAT] Project Baseline, SRS & Clickable Landscape UX Prototype** *(Parent: #1)* | Feature | P0 - Critical | Σ 8 | DONE | — | v0.1.0 |
| [`#3`](https://github.com/meksico/JodaChess/issues/3) | Author SRS v0.1.0, ARCHITECTURE, README, CHANGELOG & GitHub Templates *(Parent: #2)* | Story | P0 - Critical | 3 | DONE | — | v0.1.0 |
| [`#4`](https://github.com/meksico/JodaChess/issues/4) | Build Clickable Landscape UI/UX Prototype & Constraint Validator *(Parent: #2)* | Story | P0 - Critical | 5 | DONE | — | v0.1.0 |
| [`#5`](https://github.com/meksico/JodaChess/issues/5) | **[FEAT] Hexagonal FastAPI + React/TS/Tailwind PWA Scaffold & Quality Gates** *(Parent: #1)* | Feature | P0 - Critical | Σ 8 | DONE | — | v0.1.0 |
| [`#6`](https://github.com/meksico/JodaChess/issues/6) | Scaffold FastAPI Backend, Hexagonal Ports, Local Adapters & `/api/health` Diagnostics *(Parent: #5)* | Story | P0 - Critical | 3 | DONE | — | v0.1.0 |
| [`#7`](https://github.com/meksico/JodaChess/issues/7) | Scaffold React/TS/Tailwind PWA, BEM Anchors, Deep-Link Routes & Landscape Guard *(Parent: #5)* | Story | P0 - Critical | 5 | DONE | — | v0.1.0 |
| [`#8`](https://github.com/meksico/JodaChess/issues/8) | **[EPIC] Playable Chess Arena, Beginner Visual Aids & Curated Academy Etudes** | Epic | P0 - Critical | Σ 21 | DONE | — | v0.1.0 |
| [`#9`](https://github.com/meksico/JodaChess/issues/9) | **[FEAT] Client-Side Chess Engine & Beginner-Friendly Sparring Calibrator** *(Parent: #8)* | Feature | P0 - Critical | Σ 8 | DONE | — | v0.1.0 |
| [`#10`](https://github.com/meksico/JodaChess/issues/10) | Integrate `chess.js` + `stockfish.wasm` Web Worker & Structured Tactical Analyzer *(Parent: #9)* | Story | P0 - Critical | 5 | DONE | — | v0.1.0 |
| [`#11`](https://github.com/meksico/JodaChess/issues/11) | Implement 3-Level Beginner Move Calibrator & Blunder Takeback Flow *(Parent: #9)* | Story | P0 - Critical | 3 | DONE | — | v0.1.0 |
| [`#12`](https://github.com/meksico/JodaChess/issues/12) | **[FEAT] Full Beginner Assist Pack & 5 Curated Academy Etudes** *(Parent: #8)* | Feature | P0 - Critical | Σ 13 | DONE | — | v0.1.0 |
| [`#13`](https://github.com/meksico/JodaChess/issues/13) | Build Landscape Board UI with Piece Values, Danger Halos, SVG Arrows & A/D Pill *(Parent: #12)* | Story | P0 - Critical | 8 | DONE | — | v0.1.0 |
| [`#14`](https://github.com/meksico/JodaChess/issues/14) | Implement 5 Curated Academy Taste-Test Etudes & Web Audio Feedback *(Parent: #12)* | Story | P1 - High | 5 | DONE | — | v0.1.0 |
| [`#15`](https://github.com/meksico/JodaChess/issues/15) | **[EPIC] Open-Mind Gemini Coach, 5D Scorecard & Tester Feedback Loop** | Epic | P0 - Critical | Σ 18 | DONE | — | v0.1.0 |
| [`#16`](https://github.com/meksico/JodaChess/issues/16) | **[FEAT] Grounded Neuro-Symbolic Coach (Gemini Flash + EN/UK + 2 Personas)** *(Parent: #15)* | Feature | P0 - Critical | Σ 10 | DONE | — | v0.1.0 |
| [`#17`](https://github.com/meksico/JodaChess/issues/17) | Build Grounded Gemini Flash Coach Proxy, Selective Triggers & Deterministic Fallback *(Parent: #16)* | Story | P0 - Critical | 5 | DONE | — | v0.1.0 |
| [`#18`](https://github.com/meksico/JodaChess/issues/18) | Build Coach's Corner UI with EN/UK Toggle, 2 Personas & Micro-Feedback Chips *(Parent: #16)* | Story | P0 - Critical | 5 | DONE | — | v0.1.0 |
| [`#19`](https://github.com/meksico/JodaChess/issues/19) | **[FEAT] Deterministic 5D Skill Scorecard & Admin Feedback Dashboard** *(Parent: #15)* | Feature | P1 - High | Σ 8 | DONE | — | v0.1.0 |
| [`#20`](https://github.com/meksico/JodaChess/issues/20) | Implement Deterministic Post-Game 5D Scorecard, Highlight Move & 5s Feedback Pulse *(Parent: #19)* | Story | P1 - High | 5 | DONE | — | v0.1.0 |
| [`#21`](https://github.com/meksico/JodaChess/issues/21) | Build Admin Feedback & Game Transcript Review Dashboard *(Parent: #19)* | Story | P1 - High | 3 | DONE | — | v0.1.0 |
| [`#22`](https://github.com/meksico/JodaChess/issues/22) | **[EPIC] Google Cloud Free-Tier Deployment & E2E Production Readiness** | Epic | P1 - High | Σ 10 | DONE | — | v0.1.0 |
| [`#23`](https://github.com/meksico/JodaChess/issues/23) | **[FEAT] Firebase Auth, Firestore Persistence & Cloud Run Deployment** *(Parent: #22)* | Feature | P1 - High | Σ 10 | DONE | — | v0.1.0 |
| [`#24`](https://github.com/meksico/JodaChess/issues/24) | Wire Firebase Auth (Google Sign-In) & Cloud Firestore Native Persistence Adapters *(Parent: #23)* | Story | P1 - High | 5 | DONE | — | v0.1.0 |
| [`#25`](https://github.com/meksico/JodaChess/issues/25) | Containerize Cloud Run Monolith, Configure `europe-west1` Deploy & Run Multi-Viewport E2E *(Parent: #23)* | Story | P1 - High | 5 | DONE | — | v0.1.0 |
| [`#27`](https://github.com/meksico/JodaChess/issues/27) | **[EPIC] Core Platform Hardening, Profile API & Admin Scalability (Phase A)** | Epic | P0 - Critical | Σ 13 | DONE | `13.94M (549k/13.19M/197k) · ~$6.74 ~est` | v0.2.0 |
| [`#28`](https://github.com/meksico/JodaChess/issues/28) | **[FEAT] Profile Mutations, Auth Read-Path Hardening & Extended Game Telemetry** *(Parent: #27)* | Feature | P0 - Critical | Σ 8 | DONE | `4.59M (277k/4.21M/103k) · ~$2.68 ~est` | v0.2.0 |
| [`#29`](https://github.com/meksico/JodaChess/issues/29) | Author v0.2.0 Architecture Blueprint, Updated DB Design, Firestore Indexes & Seed Schema *(Parent: #28)* | Story | P0 - Critical | 3 | DONE | `1.55M (103k/1.41M/40k) · ~$0.97 ~est` | v0.2.0 |
| [`#30`](https://github.com/meksico/JodaChess/issues/30) | Implement PATCH /api/me, Read-Path Auth Optimization, Extended games/selfReview & StoragePort Parity *(Parent: #28)* | Story | P0 - Critical | 5 | DONE | `3.04M (174k/2.80M/62k) · ~$1.71 ~est` | v0.2.0 |
| [`#31`](https://github.com/meksico/JodaChess/issues/31) | **[FEAT] Bounded Admin Feedback Pagination & Pre-Aggregated Counters** *(Parent: #27)* | Feature | P1 - High | Σ 5 | DONE | `9.35M (273k/8.98M/94k) · ~$4.06 ~est` | v0.2.0 |
| [`#32`](https://github.com/meksico/JodaChess/issues/32) | Paginate GET /api/admin/feedback with Date Bounds, Cursors & Aggregate Counter Doc *(Parent: #31)* | Story | P1 - High | 5 | DONE | `9.35M (273k/8.98M/94k) · ~$4.06 ~est` | v0.2.0 |
| [`#33`](https://github.com/meksico/JodaChess/issues/33) | **[EPIC] Curriculum Engine, Phase 1 Mini-Games & Phase 2 Steps Method (Phase B)** | Epic | P0 - Critical | Σ 34 | READY | — | v0.2.0 |
| [`#34`](https://github.com/meksico/JodaChess/issues/34) | **[FEAT] Bilingual Static JSON Catalog, CC0 Seed Pipeline & Session Evaluation API** *(Parent: #33)* | Feature | P0 - Critical | Σ 13 | READY | — | v0.2.0 |
| [`#35`](https://github.com/meksico/JodaChess/issues/35) | Implement Curriculum Domain Models, Static JSON Catalog Loader, user_module_progress & Idempotent POST /api/curriculum/sessions *(Parent: #34)* | Story | P0 - Critical | 8 | READY | — | v0.2.0 |
| [`#36`](https://github.com/meksico/JodaChess/issues/36) | Build Validated CC0 Lichess Seed Pipeline & Bilingual (EN/UK) Phase 1–2 Catalog JSON Bundles *(Parent: #34)* | Story | P0 - Critical | 5 | BACKLOG | — | v0.2.0 |
| [`#37`](https://github.com/meksico/JodaChess/issues/37) | **[FEAT] Playable Phase 1 (24 Mini-Games) & Phase 2 (24 Steps Method) Landscape Arena & Roadmap UI** *(Parent: #33)* | Feature | P0 - Critical | Σ 21 | BACKLOG | — | v0.2.0 |
| [`#38`](https://github.com/meksico/JodaChess/issues/38) | Build Mobile-Landscape Roadmap Drawer, Deep-Link Routes (/roadmap, /learn/:moduleId) & Interactive Lesson Cards *(Parent: #37)* | Story | P0 - Critical | 5 | BACKLOG | — | v0.2.0 |
| [`#39`](https://github.com/meksico/JodaChess/issues/39) | Implement Phase 1 Mini-Games Dual-Rule Sandbox Engine (8x8 Stockfish Lv 1–6 + 6x6/Kingless/Gem-Maze TS Variant Engine) *(Parent: #37)* | Story | P0 - Critical | 8 | BACKLOG | — | v0.2.0 |
| [`#40`](https://github.com/meksico/JodaChess/issues/40) | Implement Phase 2 Guided & Unlabeled Mix Diagnostic Puzzle Runner, Timer, 100-Pt 3★ Rubric & Mistake Vault *(Parent: #37)* | Story | P0 - Critical | 8 | BACKLOG | — | v0.2.0 |
| [`#41`](https://github.com/meksico/JodaChess/issues/41) | **[EPIC] Streaks, Forgiveness Mechanics & 32-Badge Telemetry Engine (Phase C)** | Epic | P1 - High | Σ 18 | BACKLOG | — | v0.2.0 |
| [`#42`](https://github.com/meksico/JodaChess/issues/42) | **[FEAT] Streak Engine (STRK-01..08), Rolling Daily Buckets & 32-Badge Evaluator** *(Parent: #41)* | Feature | P1 - High | Σ 13 | BACKLOG | — | v0.2.0 |
| [`#43`](https://github.com/meksico/JodaChess/issues/43) | Implement user_streak_states, 03:59 Local Cutoff, Rolling 14d Shields, Rest Days, Soft Reset, 50/30/20 Buckets & Fatigue Cap *(Parent: #42)* | Story | P1 - High | 8 | BACKLOG | — | v0.2.0 |
| [`#44`](https://github.com/meksico/JodaChess/issues/44) | Implement 32-Badge Catalog Evaluator (user_achievements) & Session/Game Completion Hooks *(Parent: #42)* | Story | P1 - High | 5 | BACKLOG | — | v0.2.0 |
| [`#45`](https://github.com/meksico/JodaChess/issues/45) | **[FEAT] Streak HUD, Settings Controls, Fatigue Guardrail & Badge Cabinet UI** *(Parent: #41)* | Feature | P1 - High | Σ 5 | BACKLOG | — | v0.2.0 |
| [`#46`](https://github.com/meksico/JodaChess/issues/46) | Build Streak/Shield HUD, Timezone/Rest-Day Settings, Fatigue Banner & /profile/badges Cabinet with 9-Viewport E2E Audit *(Parent: #45)* | Story | P1 - High | 5 | BACKLOG | — | v0.2.0 |

---

## 4. Notes & Conventions
- All leaf stories conform to the AI-aware Fibonacci scale (`1, 2, 3, 5, 8 SP`, max `8 SP` per story).
- Story Point totals on Features and Epics (`Σ <N>`) roll up strictly from child leaf stories (no double-counting).
