# JodaChess Full-Roadmap Architecture Review & WBS Blueprint (`v0.3.0` MVP 2 + `v0.4.0` MVP 3 GA)

- **Baseline Shipped:** `v0.2.10` (`v0.1.0` `65 SP` + `v0.2.0` `65 SP` = `130 / 130 SP` Done, deployed on Cloud Run `europe-west1`)
- **Ratified Milestones:**
  - **`v0.3.0` (MVP 2 — `#47`–`#66`):** Live Rapid Training Arena (`15+10`/`10+5`) + Unassisted Self-Review Journal + **Phase 3 (Endgames, 24 modules)** + **Phase 4 (Imbalances, 24 modules)** — **`65 SP`** (3 Epics, 6 Features, 11 Stories)
  - **`v0.4.0` (MVP 3 GA — `#67`–`#85`):** **Phase 5 (Woodpecker Method, 24 modules)** + **Phase 6 (Soviet/Yusupov School, 54 modules / 216 chapters)** + Annotated Diary & Cloud Run GA — **`65 SP`** (3 Epics, 6 Features, 10 Stories)
- **Full Project Target:** `174 / 174` playable curriculum modules across all 6 phases (`260 SP` cumulative · `46` leaf stories)
- **Input Sources Audited:**
  - Google Spreadsheet [`1qDl4h6dkfgzruL7_4Yy0CfLMi0pxruRpVmOVFq2FjBc`](https://docs.google.com/spreadsheets/d/1qDl4h6dkfgzruL7_4Yy0CfLMi0pxruRpVmOVFq2FjBc/edit) (all 8 tabs: `Rodmap Internal Tiers`, `Mini-Games`, `Steps Method`, `Endgames`, `Imbalances`, `Woodpecker`, `Yusupov`, `Achievements & Streaks`)
  - Live `v0.2.10` codebase ([SRS.md](../../SRS.md), [WBS.md](../../WBS.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [DB_DESIGN.md](../MVP%201/DB_DESIGN.md), [catalog_schemas.py](../../backend/src/jodachess/domain/catalog_schemas.py), [progression_gate.py](../../backend/src/jodachess/domain/progression_gate.py), [achievement_engine.py](../../backend/src/jodachess/domain/achievement_engine.py), [modules.json](../../backend/src/jodachess/catalog/v1/modules.json), [badges.json](../../backend/src/jodachess/catalog/v1/badges.json))

---

## 1. Baseline Audit Findings (`v0.2.10` vs. Reference Spreadsheet)

| # | Area | Finding in `v0.2.10` Codebase | Ratified Resolution (`v0.3.0` / `v0.4.0`) |
| :-: | :--- | :--- | :--- |
| **1** | **Missing Rapid Clock & Self-Review UI** | Backend supports `STRK-07`/`STRK-08`, `rapid_training`, and `selfReview`, but `PlayArenaShell` only offers untimed `Lv1–3` sparring and `ScorecardViewShell` lacks an unassisted review UI—blocking `ACH-PR-02`, `IM-4.4.5`, `WP-5.4.5`, and `YU-6.3.18`. | Ship Live **Rapid Training Mode** (`15+10`/`10+5` Fischer clock, `Lv 1–8` selector, clock-trouble telemetry) + **Unassisted Post-Game Self-Review Journal** in `v0.3.0` (`#51`–`#53`). |
| **2** | **Phase 3–6 Placeholder Metadata (`modules.json`)** | The 126 Phase 3–6 entries in `modules.json` were seeded with generic placeholder titles and homogeneous modes (e.g., all Phase 3 set to `SANDBOX_DRILL`; `EG-3.4.6` titled Lucena & Philidor instead of `EG-3.3.6`; `IM-4.1.2` titled Move-12 instead of `IM-4.4.5`). | Sync all `126` Phase 3–6 module definitions to exact spreadsheet titles, hybrid modes, par limits, and exit gates (`#50`). |
| **3** | **Hybrid Modules & Draw-Hold Mechanics (Phase 3)** | `LessonCardRunner` routes a module to *either* `MiniGameArena` *or* `PuzzleArena`, and `SandboxWinCondition` lacks `"hold_draw"`. Phase 3 requires mixed puzzle+sparring modules, draw-hold evaluation vs `Lv 6–8`, and 6-round alternating Lucena/Philidor streaks (`EG-3.3.6`). | Add `"hold_draw"` win condition, mixed-exercise sequencing in `LessonCardRunner`, and theoretical draw-hold / 6-round streak evaluation (`#49`, `#58`, `#59`). |
| **4** | **3 New Pedagogical Engines (Phases 4–6)** | No UI/schemas exist yet for `IMBALANCE_TAGGER` + Move-12 Rapid auto-pause (Phase 4), `WOODPECKER_ITEM` + `woodpecker_cycles` 700-puzzle batched compression engine (Phase 5), or `LESSON_EXAM` 24-pt partial credit + 21d/30d cooldown + 4-chapter reset + resumable `user_exam_sessions` (Phase 6). | Deliver Phase 4 in `v0.3.0` (`#60`–`#66`) and Phases 5–6 in `v0.4.0` (`#67`–`#85`) with 100% `InMemory`/`Firestore` parity and `0` Firestore catalog reads. |
| **5** | **Badge Mapping Drift (`badges.json`)** | Live `v0.2.0` badges (`ACH-PH-01` = Phase 1 Exit, `ACH-PH-02` = Phase 2 Exit) differ slightly in numbering from Tab 8, and `ACH-PH-05` points to `eg_3_4_6` instead of `eg_3_3_6`. | **Option A Ratified:** Preserve live `v0.2.0` badge IDs (`REQ-NFR-005`) and align `v0.3.0`+ badges (`ACH-PH-03..08`) to exact spreadsheet gates (`#50`). |

---

## 2. Quantitative Decision Matrices (Ratified)

### Matrix 1 — Next Milestone Scope (`v0.3.0` + `v0.4.0` Full Backlog)
*PROS (`0–60`, higher = better): Live Value & Time-to-Ship (`×5`), Engine/Content Quality Depth (`×4`), Single-Release Completeness (`×3`).*  
*CONS (`0–40` penalty, lower = better): Scope / Blast-Radius & Rework Risk (`×4`), Multi-Release Governance Overhead (`×4`).*

| Option | Value/Ship (`×5`) | Quality (`×4`) | Complete (`×3`) | **PROS** | Blast Risk (`×4`) | Gov OHT (`×4`) | **CONS** | **Net Score** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. Split Phase D: `v0.3.0` (Rapid/Self-Review + Phases 3–4, `65 SP`) → `v0.4.0` (Phases 5–6 + GA, `65 SP`) *(Ratified)*** | `█████` 5 (25) | `█████` 5 (20) | `███░░` 3 (9) | **54** | `██░░░` 2 (8) | `██░░░` 2 (8) | **16** | **78 / 100** |
| **C. Single-Phase Slice: `v0.3.0` (Rapid/Self-Review + Phase 3 Only, `~42 SP`)** | `████░` 4 (20) | `█████` 5 (20) | `██░░░` 2 (6) | **46** | `█░░░░` 1 (4) | `████░` 4 (16) | **20** | **66 / 100** |
| **B. Full Phase D Monolith: `v0.3.0` Ships All Phases 3–6 (`126` Modules, `~120 SP`)** | `██░░░` 2 (10) | `███░░` 3 (12) | `█████` 5 (15) | **37** | `█████` 5 (20) | `█░░░░` 1 (4) | **24** | **53 / 100** |

### Matrix 2 — Badge Catalog Reconciliation (`badges.json` vs. Spreadsheet Tab 8)
*PROS (`0–60`): Live `v0.2.0` Compatibility (`×5`), Phase 3–6 Gate Fidelity (`×4`), Zero Migration Cost (`×3`).*  
*CONS (`0–40` penalty): Copy/ID Drift vs. Spreadsheet (`×4`), `v0.2.0` Test Churn (`×4`).*

| Option | Compat (`×5`) | P3–6 Fidelity (`×4`) | Zero Mig (`×3`) | **PROS** | Drift (`×4`) | Test Churn (`×4`) | **CONS** | **Net Score** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. Keep Live `v0.2.0` Badge IDs Stable + Align `v0.3.0`+ Badges (`ACH-PH-03..08`) *(Ratified)*** | `█████` 5 (25) | `█████` 5 (20) | `█████` 5 (15) | **60** | `██░░░` 2 (8) | `█░░░░` 1 (4) | **12** | **88 / 100** |
| **B. Breaking Remap of All 32 Badge IDs to Match Spreadsheet 1:1** | `█░░░░` 1 (5) | `█████` 5 (20) | `█░░░░` 1 (3) | **28** | `█░░░░` 1 (4) | `████░` 4 (16) | **20** | **48 / 100** |

---

## 3. Calibrated Delivery & FinOps Forecast

Derived from JodaChess's actual `v0.1.0` + `v0.2.0` telemetry (`21.9 min/SP`, pure `~$0.49/SP`, loaded TCO `~$0.55/SP`):

| Milestone | Scope | Epics / Features / Stories | Total SP | Est. Active Hours | Est. Pure Spend | Est. Loaded TCO |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `v0.1.0` *(Done)* | POC + Playable Core + Gemini Coach + Cloud Run | 4 / 8 / 14 | 65 | 23.7 h | — | — |
| `v0.2.0` *(Done)* | Hardening + Phases 1–2 (48 mod) + Streaks/Badges | 3 / 6 / 11 | 65 | 23.7 h | ~$31.85 | ~$35.75 |
| **`v0.3.0` *(MVP 2)*** | **Rapid/Self-Review + Phases 3–4 (48 mod)** | **3 / 6 / 11** | **65** | **~23.7 h** | **~$31.85** | **~$35.75** |
| **`v0.4.0` *(MVP 3 GA)*** | **Phases 5–6 (78 mod) + GA Analytics & Polish** | **3 / 6 / 10** | **65** | **~23.7 h** | **~$31.85** | **~$35.75** |
| **Full Project Total** | **All 6 Phases · 174 Modules · 32 Badges** | **13 / 26 / 46** | **260** | **~94.9 h** | **~$127.40** | **~$143.00** |

---

## 4. Extended Architecture & Storage Topology (`v0.3.0` → `v0.4.0`)

### A. Static Versioned Catalog (`backend/src/jodachess/catalog/v1/`, `0` Firestore Reads)
- **`v0.2.0` (Existing):** `phases.json`, `modules.json` *(synced to all 174 spreadsheet rows)*, `lessons_p1_p2.json`, `exercises_p1.json`, `exercises_p2.json`, `badges.json` *(Option A aligned)*
- **`v0.3.0` (New):** `lessons_p3.json`, `exercises_p3.json`, `lessons_p4.json`, `exercises_p4.json`
- **`v0.4.0` (New):** `lessons_p5.json`, `exercises_p5.json` *(700-puzzle CC0 core deck + unseen transfer pools)*, `lessons_p6.json`, `exercises_p6_orange.json`, `exercises_p6_blue.json`, `exercises_p6_green.json`

### B. Cloud Firestore Topology Additions (`v0.4.0`, Always-Free Compliant)

```mermaid
erDiagram
    USERS ||--o{ WOODPECKER_CYCLES : "tracks 7 cycles"
    USERS ||--o{ USER_EXAM_SESSIONS : "resumes timed exam"

    WOODPECKER_CYCLES {
        string id PK "{uid}__c{1..7}"
        string uid FK
        int cycleNumber "1..7"
        string status "in_progress | completed | expired"
        int deckSize "700"
        int completedCount "0..700"
        int correctCount "0..700"
        float accuracyPct "0..100"
        int targetWindowHours "672 -> 336 -> 168 -> 84 -> 48 -> 24 -> 6"
        int activeElapsedSec
        array bottleneckIds "Slowest 15% + missed exerciseIds"
        string startedAt "UTC ISO-8601"
        string completedAt "Nullable UTC ISO-8601"
        string updatedAt "UTC ISO-8601"
    }

    USER_EXAM_SESSIONS {
        string id PK "{uid}__{moduleId}"
        string uid FK
        string moduleId FK
        string status "in_progress | submitted"
        int remainingSec
        map answersByExerciseId "Saved UCI lines & partial scores"
        string startedAt "UTC ISO-8601"
        string updatedAt "UTC ISO-8601"
    }
```

- **Firestore Composite Index #7 (`v0.4.0`):** `woodpecker_cycles`: `(uid ASC, cycleNumber DESC)` added to [firestore.indexes.json](../../firestore.indexes.json).

---

## 5. Ratified GitHub WBS Map (`#47`–`#85`)

### Milestone `v0.3.0` — MVP 2 (`#47`–`#66` · `65 SP`)
- **[`#47`](https://github.com/meksico/JodaChess/issues/47) [EPIC] Rapid Training Arena, Unassisted Self-Review & Phase 3–6 Catalog Alignment (`Σ 21 SP`, `P0`)**
  - [`#48`](https://github.com/meksico/JodaChess/issues/48) [FEAT] `v0.3.0`–`v0.4.0` Blueprint, Catalog Schema Extensions & 126-Module Metadata Sync (`Σ 8 SP`)
    - [`#49`](https://github.com/meksico/JodaChess/issues/49) Author `v0.3.0`–`v0.4.0` DB Design, Extend `catalog_schemas.py` & Export JSON Schemas (`3 SP`, `READY`)
    - [`#50`](https://github.com/meksico/JodaChess/issues/50) Sync All 126 Phase 3–6 Modules (`modules.json`), Align `ACH-PH-03..08` & Multi-Release Gates (`5 SP`)
  - [`#51`](https://github.com/meksico/JodaChess/issues/51) [FEAT] Live Rapid Training Arena (`15+10` / `10+5`) & Unassisted Post-Game Self-Review Journal (`Σ 13 SP`)
    - [`#52`](https://github.com/meksico/JodaChess/issues/52) Build Live Rapid Training Mode (`15+10` / `10+5` Fischer Clock, `Lv 1–8` & Telemetry) in `PlayArenaShell` (`8 SP`)
    - [`#53`](https://github.com/meksico/JodaChess/issues/53) Build Unassisted Post-Game Self-Review & Annotation Journal UI in `ScorecardViewShell` (`5 SP`)
- **[`#54`](https://github.com/meksico/JodaChess/issues/54) [EPIC] Phase 3: Endgame-First Curriculum (`EG-3.1.1..3.4.6`, Silman Parts 1–3 + Conversion) (`Σ 21 SP`, `P0`)**
  - [`#55`](https://github.com/meksico/JodaChess/issues/55) [FEAT] Bilingual Phase 3 Lessons & CI-Validated Endgame Exercise Catalog (`Σ 8 SP`)
    - [`#56`](https://github.com/meksico/JodaChess/issues/56) Extend Seed Pipeline & Generate Validated Bilingual `lessons_p3.json` & `exercises_p3.json` (`8 SP`)
  - [`#57`](https://github.com/meksico/JodaChess/issues/57) [FEAT] Hybrid Endgame Arena, Theoretical Draw-Hold Judge & Lucena/Philidor 6-Round Gate (`Σ 13 SP`)
    - [`#58`](https://github.com/meksico/JodaChess/issues/58) Implement Hybrid Puzzle+Sparring Sequencing, `hold_draw` Judge vs `Lv 6–8` & Randomized Endgame Setups (`8 SP`)
    - [`#59`](https://github.com/meksico/JodaChess/issues/59) Implement `EG-3.3.6` 6-Round Lucena & Philidor Streak Trial, `EG-3.4.6` Boss & 9-Viewport E2E (`5 SP`)
- **[`#60`](https://github.com/meksico/JodaChess/issues/60) [EPIC] Phase 4: Imbalance-Based Thinking (`IM-4.1.1..4.4.6`, Silman Parts 1–5) & `v0.3.0` Rollout (`Σ 23 SP`, `P1`)**
  - [`#61`](https://github.com/meksico/JodaChess/issues/61) [FEAT] Bilingual Phase 4 Lessons & Validated Imbalances Exercise Pool (`Σ 8 SP`)
    - [`#62`](https://github.com/meksico/JodaChess/issues/62) Generate Validated Bilingual `lessons_p4.json` (24 Cards) & Distinct-FEN `exercises_p4.json` (24 Modules) (`8 SP`)
  - [`#63`](https://github.com/meksico/JodaChess/issues/63) [FEAT] Interactive `IMBALANCE_TAGGER` Runner, Move-12 Rapid Check-In & `v0.3.0` Cloud Run Deploy (`Σ 15 SP`)
    - [`#64`](https://github.com/meksico/JodaChess/issues/64) Build `ImbalanceTaggerArena` UI & Scoring Engine (7 Imbalances, Plan Commitment & `IM-4.4.6` Boss) (`8 SP`)
    - [`#65`](https://github.com/meksico/JodaChess/issues/65) Implement `IM-4.4.5` Move-12 Rapid Check-In Protocol, Self-Review Linkage & `ACH-PH-04` Dual Gate (`5 SP`)
    - [`#66`](https://github.com/meksico/JodaChess/issues/66) Run Full-Stack `v0.3.0` 9-Viewport Audit & Deploy `v0.3.0` Monolith to Cloud Run (`europe-west1`) (`2 SP`)

### Milestone `v0.4.0` — MVP 3 GA (`#67`–`#85` · `65 SP`)
- **[`#67`](https://github.com/meksico/JodaChess/issues/67) [EPIC] Phase 5: The Woodpecker Method (`WP-5.1.1..5.4.6`, 7 Cycles + Rapid Transfer) (`Σ 26 SP`, `P1`)**
  - [`#68`](https://github.com/meksico/JodaChess/issues/68) [FEAT] `woodpecker_cycles` Persistence Layer & 700-Puzzle CC0 Tactical Bank (`Σ 13 SP`)
    - [`#69`](https://github.com/meksico/JodaChess/issues/69) Implement `woodpecker_cycles` Models, `StoragePort` Parity, Composite Index #7 & Batched Cycle API (`5 SP`)
    - [`#70`](https://github.com/meksico/JodaChess/issues/70) Build CC0 Lichess Seed Pipeline for `lessons_p5.json` & `exercises_p5.json` (700-Puzzle Bank + Transfer Pools) (`8 SP`)
  - [`#71`](https://github.com/meksico/JodaChess/issues/71) [FEAT] Woodpecker Compression Sprint Engine, Bottleneck Queue & Rapid Transfer Gate (`Σ 13 SP`)
    - [`#72`](https://github.com/meksico/JodaChess/issues/72) Build `WoodpeckerArena` & `/woodpecker` Dashboard (Cycles 1–7 Timers, Bottleneck Queue & `STRK-06` Exemption) (`8 SP`)
    - [`#73`](https://github.com/meksico/JodaChess/issues/73) Implement Tier 5.4 Practical Transfer (Clock Economy, `Lv 7` Sparring, `WP-5.4.6` Boss) & 9-Viewport E2E (`5 SP`)
- **[`#74`](https://github.com/meksico/JodaChess/issues/74) [EPIC] Phase 6: Soviet School / Yusupov 9-Book Mastery (`YU-6.1.1..6.3.18`, 54 Modules / 216 Chapters) (`Σ 29 SP`, `P1`)**
  - [`#75`](https://github.com/meksico/JodaChess/issues/75) [FEAT] Yusupov 24-Pt Exam Engine, Cooldowns, 4-Chapter Reset & Resumable Sessions (`Σ 8 SP`)
    - [`#76`](https://github.com/meksico/JodaChess/issues/76) Upgrade `progression_gate.py` & `StoragePort` for `LESSON_EXAM` (24-Pt Partial Credit, 21d/30d Cooldown, 4-Chapter Reset & `user_exam_sessions`) (`8 SP`)
  - [`#77`](https://github.com/meksico/JodaChess/issues/77) [FEAT] Bilingual 54-Module Yusupov Static Catalog (Orange, Blue & Green Tiers) (`Σ 13 SP`)
    - [`#78`](https://github.com/meksico/JodaChess/issues/78) Author Original Bilingual `lessons_p6.json` (54 Cards) & Validated `exercises_p6_orange` + `exercises_p6_blue` (36 Modules) (`8 SP`)
    - [`#79`](https://github.com/meksico/JodaChess/issues/79) Generate Validated `exercises_p6_green.json` (18 Modules + Grand Graduation Pool) & Cross-Bundle CI Suite (`5 SP`)
  - [`#80`](https://github.com/meksico/JodaChess/issues/80) [FEAT] `LessonExamArena` UI, Cooldown Lockout UX & Color-Tier Roadmap Progression (`Σ 8 SP`)
    - [`#81`](https://github.com/meksico/JodaChess/issues/81) Build `LessonExamArena` (60–180m Clock, 24-Pt Breakdown, Cooldown Banner, Color-Tier UX) & 9-Viewport E2E (`8 SP`)
- **[`#82`](https://github.com/meksico/JodaChess/issues/82) [EPIC] Full-Curriculum Analytics, Bundle Optimization & `v0.4.0` GA Production Release (`Σ 10 SP`, `P2`)**
  - [`#83`](https://github.com/meksico/JodaChess/issues/83) [FEAT] Annotated Diary, Lazy Catalog Optimization & `v0.4.0` Cloud Run GA Rollout (`Σ 10 SP`)
    - [`#84`](https://github.com/meksico/JodaChess/issues/84) Add `/profile/diary` Annotated Rapid Journal, Optimize Per-Phase Catalog Caching & Verify All 32 Badges (`5 SP`)
    - [`#85`](https://github.com/meksico/JodaChess/issues/85) Run Full 6-Phase 9-Viewport Regression Audit, Deploy 7 Firestore Indexes & Ship `v0.4.0` GA to Cloud Run (`5 SP`)
