# Work Breakdown Structure (WBS) — JodaChess (`v0.1.0`)

**Repository:** [`meksico/JodaChess`](https://github.com/meksico/JodaChess)
**GitHub Project (v2):** [JodaChess v0.1 POC](https://github.com/users/meksico/projects/7)
**Milestone:** `v0.1.0` (65 Story Points total across 4 Epics, 7 Features, 14 Stories)

---

<!-- WBS-SUMMARY-CARD:START -->
## 0. Project Executive Summary Card

> **Project:** `JodaChess` · **Archetype:** `fullstack-web` · **Status:** `ACTIVE` · **Milestone:** `v0.1.0`  
> **Navigation:** [Global Portfolio (`PORTFOLIO.md`)](https://github.com/meksico/agentic-library/blob/main/PORTFOLIO.md) · [SRS Baseline](./SRS.md) · [Telemetry Ledger](./.wbs/telemetry.jsonl) · **Last Synced:** `2026-11-29 21:15 UTC`

| Delivery & Velocity | Value | PM / PO Health Score | Value | Band |
| :--- | :--- | :--- | :---: | :---: |
| **Progress (`SP`)** | `█████▌░░░░` `56.9%` (`37 / 65 SP` · `8/14` stories) | **Value Delivery Ratio (`VDR`)** | `77.5%` | `GREEN` |
| **Active Speed** | `3.7 min/SP` (`16.33 SP/hr`) | **Governance Overhead Tax (`OHT`)** | `14.8%` | `GREEN` |
| **Unit Economics** | Pure `~$0.41/SP` · Loaded TCO `~$0.48/SP` | **Rework Ratio (`RWR`)** | `9.0%` | `GREEN` |
| **Total Spend (TCO)** | `36.57M` tok (`2.64M/33.52M/413k`) · `~$17.82` · Cache `92.7%` | **Cost Perf. Index (`CPI`)** | `1.00` | `GREEN` |
| **Remaining Forecast** | ~1.7h · ~$13.49 | **Calibration Source** | `Local (8 stories)` | `RED` |

| Cost Decomposition Bucket | Absolute Tokens | API-Eq. USD | Share (`%`) | Distribution | Band |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **1. Planning & Discovery** *(SRS, arch, reading, plans)* | `16.29M` | `~$7.82` | `43.9%` | `████▌░░░░░` | `RED` |
| **2. Delivery & Coding** *(production code, UI, first-pass tests)* | `10.20M` | `~$5.99` | `33.6%` | `███▌░░░░░░` | `AMBER` |
| **3. Verification & Rework** *(QA runs, test-fix loops, bugs)* | `3.69M` | `~$1.38` | `7.7%` | `█░░░░░░░░░` | `GREEN` |
| **4. Governance & Ops** *(global rules, WBS/GitHub sync, git)* | `6.38M` | `~$2.63` | `14.8%` | `█▌░░░░░░░░` | `GREEN` |
| **Total Project TCO (`Direct + Overhead`)** | **`36.57M`** | **`~$17.82`** | `100.0%` | `██████████` | **`RED`** |
<!-- WBS-SUMMARY-CARD:END -->

---

## 1. Executive Status Board (Cold-Start Fast Track)

1. **Active Target (`READY` — Next Up):**
   - [`#18`](https://github.com/meksico/JodaChess/issues/18) — **`[STORY]` Build Coach's Corner UI with EN/UK Toggle, 2 Personas & Micro-Feedback Chips** (`5 SP`, `P0`)
2. **Queued (`BACKLOG`):**
   - [`#20`](https://github.com/meksico/JodaChess/issues/20) — **`[STORY]` Implement Deterministic Post-Game 5D Scorecard, Highlight Move & 5s Feedback Pulse** (`5 SP`, `P1`)
3. **Last Completed (`DONE`):**
   - [`#17`](https://github.com/meksico/JodaChess/issues/17) — **`[STORY]` Build Grounded Gemini Flash Coach Proxy, Selective Triggers & Deterministic Fallback** (`5 SP`, `P0`)

---

## 2. Milestones

| Milestone | Scope | Target Outcome | Total SP | Completed SP |
| --- | --- | --- | --- | --- |
| `v0.1.0` | POC Baseline + Landscape UX Prototype + Playable Core + Gemini Coach + 5D/Feedback + Cloud Run `europe-west1` | Live shareable POC URL collecting real beginner feedback at $0/near-$0 GCP cost | 65 | 42 |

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
| [`#15`](https://github.com/meksico/JodaChess/issues/15) | **[EPIC] Open-Mind Gemini Coach, 5D Scorecard & Tester Feedback Loop** | Epic | P0 - Critical | Σ 18 | IN PROGRESS | — | v0.1.0 |
| [`#16`](https://github.com/meksico/JodaChess/issues/16) | **[FEAT] Grounded Neuro-Symbolic Coach (Gemini Flash + EN/UK + 2 Personas)** *(Parent: #15)* | Feature | P0 - Critical | Σ 10 | IN PROGRESS | — | v0.1.0 |
| [`#17`](https://github.com/meksico/JodaChess/issues/17) | Build Grounded Gemini Flash Coach Proxy, Selective Triggers & Deterministic Fallback *(Parent: #16)* | Story | P0 - Critical | 5 | DONE | — | v0.1.0 |
| [`#18`](https://github.com/meksico/JodaChess/issues/18) | Build Coach's Corner UI with EN/UK Toggle, 2 Personas & Micro-Feedback Chips *(Parent: #16)* | Story | P0 - Critical | 5 | READY | — | v0.1.0 |
| [`#19`](https://github.com/meksico/JodaChess/issues/19) | **[FEAT] Deterministic 5D Skill Scorecard & Admin Feedback Dashboard** *(Parent: #15)* | Feature | P1 - High | Σ 8 | BACKLOG | — | v0.1.0 |
| [`#20`](https://github.com/meksico/JodaChess/issues/20) | Implement Deterministic Post-Game 5D Scorecard, Highlight Move & 5s Feedback Pulse *(Parent: #19)* | Story | P1 - High | 5 | BACKLOG | — | v0.1.0 |
| [`#21`](https://github.com/meksico/JodaChess/issues/21) | Build Admin Feedback & Game Transcript Review Dashboard *(Parent: #19)* | Story | P1 - High | 3 | BACKLOG | — | v0.1.0 |
| [`#22`](https://github.com/meksico/JodaChess/issues/22) | **[EPIC] Google Cloud Free-Tier Deployment & E2E Production Readiness** | Epic | P1 - High | Σ 10 | BACKLOG | — | v0.1.0 |
| [`#23`](https://github.com/meksico/JodaChess/issues/23) | **[FEAT] Firebase Auth, Firestore Persistence & Cloud Run Deployment** *(Parent: #22)* | Feature | P1 - High | Σ 10 | BACKLOG | — | v0.1.0 |
| [`#24`](https://github.com/meksico/JodaChess/issues/24) | Wire Firebase Auth (Google Sign-In) & Cloud Firestore Native Persistence Adapters *(Parent: #23)* | Story | P1 - High | 5 | BACKLOG | — | v0.1.0 |
| [`#25`](https://github.com/meksico/JodaChess/issues/25) | Containerize Cloud Run Monolith, Configure `europe-west1` Deploy & Run Multi-Viewport E2E *(Parent: #23)* | Story | P1 - High | 5 | BACKLOG | — | v0.1.0 |

---

## 4. Notes & Conventions
- All leaf stories conform to the AI-aware Fibonacci scale (`1, 2, 3, 5, 8 SP`, max `8 SP` per story).
- Story Point totals on Features and Epics (`Σ <N>`) roll up strictly from child leaf stories (no double-counting).
