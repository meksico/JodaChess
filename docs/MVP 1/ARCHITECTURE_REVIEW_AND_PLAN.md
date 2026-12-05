# JodaChess: `v0.2.0` (MVP 1) Architecture Review, FR/NFR & Implementation Blueprint

- **Baseline Version:** `v0.1.15` (POC Baseline)
- **Target Release:** `v0.2.0` (MVP 1 Vertical Slice — Phases A + B + C)
- **Deferred Expansion:** `v0.3.0` (Phase D — Curriculum Phases 3–6: Endgames, Imbalances, Woodpecker Cycles 1–7, Yusupov 24-pt/21d Cooldown)
- **Input Sources Audited:**
  - [jodachess_next_phase_db_architecture_handoff.md](./jodachess_next_phase_db_architecture_handoff.md)
  - Google Spreadsheet [`1qDl4h6dkfgzruL7_4Yy0CfLMi0pxruRpVmOVFq2FjBc`](https://docs.google.com/spreadsheets/d/1qDl4h6dkfgzruL7_4Yy0CfLMi0pxruRpVmOVFq2FjBc/edit?gid=1128051993#gid=1128051993) (all 8 tabs: `Rodmap Internal Tiers`, `Mini-Games`, `Steps Method`, `Endgames`, `Imbalances`, `Woodpecker`, `Yusupov`, `Achievements & Streaks`)
  - Live `v0.1.15` codebase ([SRS.md](../../SRS.md), [ARCHITECTURE.md](../../ARCHITECTURE.md), [DB_DESIGN.md](../POC/DB_DESIGN.md), [models.py](../../backend/src/jodachess/domain/models.py), [firestore_storage.py](../../backend/src/jodachess/adapters/firestore_storage.py), [app.py](../../backend/src/jodachess/presentation/app.py))

---

## 1. Cross-Document Audit Findings (12 Gaps & Collisions Resolved)

| # | Area | Finding in Handoff / Spreadsheet | Ratified Resolution (`v0.2.0`) |
| :---: | :--- | :--- | :--- |
| **1** | **Collection Count** | Handoff §4 states *"4 existing + 6 new = 10 collections"*, but ERD lists 9 new collections (13 total). | Adopt **8 mutable user-state collections + 1 counter doc** in Firestore; move immutable catalog to static JSON (`0` Firestore catalog reads). |
| **2** | **Tier & Module Counts** | Tab 1 lists Phase 2 Tier `2.4` as *"Optional Steps 4–5"* and Phase 3 with 3 tiers; phase tabs define mandatory `2.4 Step 3B` (`ST-2.4.6`), `3.4 Conversion` (`EG-3.4.6`), and `54` Phase 6 modules (174 total). | Canonical catalog = **174 modules** across 6 phases (`24 + 24 + 24 + 24 + 24 + 54`). `v0.2.0` implements Phases 1–2 (`48` playable modules); Phases 3–6 (`126` modules) ship in `v0.3.0`. |
| **3** | **Phase 6 Skill Taxonomy** | `Yusupov` tab introduces 5 unmodeled dimensions (`Positional Evaluation`, `Positional Play`, `Strategy & Planning`, `Endgame Technique`, `Prophylactic Thinking`) breaking the 5D contract. | Map all 174 modules strictly onto the 5 canonical dimensions (`material`, `tactics`, `calculation`, `kingSafety`, `tempo`; sum = `1.0`). |
| **4** | **Missing Mode & Game Telemetry** | `Yusupov` uses `LESSON_EXAM` (missing from `ExerciseMode`). `GAMES` lacks `timeControl`, `result`, `movesCount`, `resignedAtMove`, `minClockRemainingSec`, `voidDisconnect` needed by `STRK-07` & `ACH-*`. Bot strengths conflict (`Lv 1–3`, `Lv 1–6`, `Lv 6 (2200)`, `Lv 8`, `1650 Elo`). | Add `LESSON_EXAM` to `ExerciseMode`; extend `games` with full telemetry fields; unify bot calibration to `Lv 1..8` (`600..2200` Elo). |
| **5** | **Non-Standard Phase 1 Boards** | Phase 1 includes kingless boards (`MG-1.1.2`, `1.3.2`, `1.3.3`), Rook gem maze (`1.1.3`), scripted advancing pawns (`1.1.4`), `6×6` boards (`1.4.1`, `1.4.2`, `1.4.5`), and `4`-file half-boards (`1.4.3`, `1.4.4`), which `chess.js` & `stockfish.wasm` reject. | **Dual-Rule Engine:** Lightweight TypeScript variant engine for non-standard boards + `chess.js` / `stockfish.wasm` for standard `8×8` drills. |
| **6** | **Firestore Free-Tier Quotas** | Reading catalog from Firestore and writing `user_exercise_states` per puzzle solve (700 writes/day in Woodpecker) threatens the `50k reads / 20k writes per day` Always-Free limit. | Static JSON catalog (`0` reads) + idempotent batch `POST /api/curriculum/sessions` writing `user_exercise_states` **only** for missed/slow/Mistake-Vault items. |
| **7** | **Bilingual Parity (`RULE-LANG`)** | Handoff ERD models titles, lesson Markdown, imbalance prompts, and 32 badges as monolingual `string`s. | Every user-facing catalog string uses `{ "en": "...", "uk": "..." }` (`LocalizedText`). |
| **8** | **Unaddressed Handoff Gaps** | Soft `gameId` links, admin pagination, RBAC precedence, and `selfReview` anti-gaming lacked concrete specs in Handoff §4–6. | Issue early server-side `gameId`/`sessionId`; bound `GET /api/admin/feedback` via cursor/date + `system_counters/admin_feedback`; derive admin from `ADMIN_EMAILS`/claims; enforce `selfReview` (`>=200 words || >=3 variation trees` before engine). |
| **9** | **`STRK-01` Contradiction** | Sheet header + `ACH-ST-01` state `AND` (`Lesson + Drill`), while `STRK-01` row + Handoff specify `OR` (`>=1 Lesson/Module OR >=10 puzzles @ >=70%`). | Ratify `OR` rule (`>= 1` Lesson/Module **OR** `>= 10` calibrated puzzles at `>= 70%`) with `03:59` local timezone cutoff. |
| **10** | **`STRK-06` vs Woodpecker** | `STRK-06` caps credit at `90 min/day`, colliding with Woodpecker Cycle 6/7 (`600–800` puzzles in 1 day, ~150–210 min) required for `ACH-PH-07`. | Keep 60-min soft warning & 90-min daily cap for standard drills, **exempting verified Woodpecker Cycle 6/7 sprint sessions**. |
| **11** | **`STRK-04`/`05` Missing State** | Soft reset behavior for `streak < 7`, exact Rebound Week criteria, unit for 50/30/20 ratio, and rolling 30d/7d telemetry buckets were unspecified. | Persist `pausedPeakStreak`, `reboundWeekActive`, `reboundQualifiedDays`, `shieldsConsumedInRun`, `distinctPhasesTouched`, `zeroHangPuzzleStreak`, `recentGameResults`, and 30d `dailyBuckets` on `user_streak_states`. |
| **12** | **Placeholder FENs & Content IP** | Phase 4–6 FEN cells repeat identical placeholder positions; Steps/Silman/Woodpecker/Yusupov content is copyrighted. | Author **original JodaChess prose**, source puzzles from **CC0 Lichess Open Puzzle DB + public-domain endgame/master FENs**, and validate every FEN/UCI line in CI. |

---

## 2. Quantitative Decision Matrices (Ratified)

### Matrix 1 — Curriculum & Exercise Catalog Storage
*PROS (0–60, higher = better): Free-Tier Cost & Latency (`×5`), Offline/InMemory Parity (`×4`), Hot-Edit Without Deploy (`×3`).*
*CONS (0–40 penalty, lower = better): Firestore Quota Risk (`×4`), Ops & Sync Complexity (`×4`).*

| Option | Cost (`×5`) | Parity (`×4`) | Hot-Edit (`×3`) | **PROS** | Quota Risk (`×4`) | Ops (`×4`) | **CONS** | **Net Score** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. Versioned Static JSON Catalog + Firestore User State Only *(Ratified)*** | `█████` 5 (25) | `█████` 5 (20) | `██░░░` 2 (6) | **51** | `█░░░░` 1 (4) | `█░░░░` 1 (4) | **8** | **83 / 100** |
| **C. Hybrid (Phases/Modules in Firestore, Pools in Static JSON)** | `████░` 4 (20) | `████░` 4 (16) | `████░` 4 (12) | **48** | `██░░░` 2 (8) | `███░░` 3 (12) | **20** | **68 / 100** |
| **B. Full Firestore 13-Collection Catalog + User State** | `██░░░` 2 (10) | `███░░` 3 (12) | `█████` 5 (15) | **37** | `████░` 4 (16) | `████░` 4 (16) | **32** | **45 / 100** |

### Matrix 2 — Phase 1 Non-Standard Mini-Games Engine (`6×6`, Kingless, Gem Maze)
*PROS (0–60): Pedagogical Fidelity (`×5`), `568×320` Visual Clarity (`×4`), `chess.js`/Stockfish Reuse (`×3`).*
*CONS (0–40 penalty): Implementation & QA Surface (`×4`), Edge-Case Risk (`×4`).*

| Option | Fidelity (`×5`) | `568×320` (`×4`) | Reuse (`×3`) | **PROS** | Impl/QA (`×4`) | Edge Cases (`×4`) | **CONS** | **Net Score** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. Dual-Rule Engine (TS Variant Engine + `chess.js`/Stockfish) *(Ratified)*** | `█████` 5 (25) | `█████` 5 (20) | `███░░` 3 (9) | **54** | `███░░` 3 (12) | `██░░░` 2 (8) | **20** | **74 / 100** |
| **B. Adapt All 24 Drills to Standard Legal 8×8 FENs** | `███░░` 3 (15) | `███░░` 3 (12) | `█████` 5 (15) | **42** | `██░░░` 2 (8) | `██░░░` 2 (8) | **16** | **66 / 100** |

---

## 3. Ratified `v0.2.0` Data Architecture

### A. Static Versioned Catalog (`backend/src/jodachess/catalog/v1/`)
Loaded once on backend startup (and cached via immutable ETag/JSON endpoints), providing `0` Firestore catalog reads and 100% `InMemoryStorageAdapter` parity:
- `phases.json`: 6 `CurriculumPhase` definitions (`phase_1..phase_6`) with `{ en, uk }` titles and unlock gates.
- `modules.json`: All **174** `Module` definitions (`24` Phase 1 + `24` Phase 2 + `24` Phase 3 + `24` Phase 4 + `24` Phase 5 + `54` Phase 6), each carrying canonical 5D `skillWeights` summing to `1.0`, `playableInRelease` (`"v0.2.0"` vs `"v0.3.0"`), `sessionDrawCount`, `poolSize`, `isDiagnosticMix`, and `exitGate`.
- `lessons_p1_p2.json`: Bilingual (`EN/UK`) `LessonBlock` cards with board FEN/PGN highlights and 1-move `microCheck` prompts for Phases 1–2.
- `exercises_p1.json`: 24 Phase 1 Mini-Game configurations (including `variantEngine` parameters for non-standard boards and `botLevel` `1..6`).
- `exercises_p2.json`: Validated CC0 Lichess Open Puzzle DB pools (`rating 750–1250`) mapped to Steps 1–3 (`ST-2.1.1..ST-2.4.6`), with multi-ply UCI solution trees and `{ en, uk }` prompts.
- `badges.json`: All 32 `AchievementDefinition` items (`ACH-PH-01..08`, `ACH-CG-01..08`, `ACH-PR-01..08`, `ACH-ST-01..08`) with bilingual titles, descriptions, families, and ranks.

#### Phase 6 (`Yusupov`) → Canonical 5D Weight Mapping
When authoring `modules.json` for Phase 6 (`YU-6.*`), spreadsheet labels map deterministically to the 5 canonical dimensions:
- `Calculation Depth` → `calculation`
- `Tactical Vision` → `tactics`
- `Material Discipline` → `material`
- `King Safety & Defense` → `kingSafety`
- `Tempo & Initiative` → `tempo`
- `Prophylactic Thinking` → split `60% kingSafety` + `40% calculation`
- `Positional Evaluation` / `Positional Play` → split `50% material` + `50% tempo`
- `Strategy & Planning` → split `50% calculation` + `50% tempo`
- `Endgame Technique` → split `50% calculation` + `50% kingSafety`

*(Weights are rounded to two decimals and normalized so `material + tactics + calculation + kingSafety + tempo == 1.00`.)*

### B. Cloud Firestore Native Mode Topology (`8 User Collections + 1 Counter Doc`)

```mermaid
erDiagram
    USERS {
        string uid PK "Firebase Auth UID"
        string email "Lowercase normalized"
        string displayName
        string role "user | admin (derived from ADMIN_EMAILS/claims, read-only)"
        string preferredLang "en | uk"
        string preferredPersona "academy | hustler"
        string activePhaseId "Default: phase_1"
        string activeModuleId "Default: mg_1_1_1"
        map latestScores5d "Nullable Scores5D"
        map settings "timezone (IANA), restDays (int[]), dailyGoalMin, fatigueCapMin"
        string createdAt "UTC ISO-8601"
        string lastSeenAt "Updated on login/writes only"
    }

    GAMES {
        string gameId PK "game-<12hex> (server-issued)"
        string uid FK
        string mode "sparring | etude | rapid_training | sandbox"
        string moduleId "Nullable FK to static catalog"
        string etudeId "Legacy nullable"
        int level "1..8 (unified calibrator level)"
        string timeControl "Nullable e.g. 15+10 | 10+5 | untimed"
        string result "Nullable win | loss | draw"
        int movesCount "Full moves played"
        int resignedAtMove "Nullable"
        int minClockRemainingSec "Nullable"
        boolean voidDisconnect "Default false"
        string pgn
        map scores5d
        map selfReview "Nullable; unassistedNotes, turningPoints, move12Imbalances, wordCount, variationCount, completedBeforeEngine"
        string highlightMove
        string turningPoint
        string createdAt "UTC ISO-8601"
    }

    FEEDBACK_EVENTS {
        string eventId PK "evt-<12hex>"
        string uid FK
        string userEmail "Nullable"
        string gameId FK "Server-issued or session-scoped"
        string fen
        string moveSan
        string persona "academy | hustler"
        string lang "en | uk"
        string coachText
        string reaction "helpful | simpler | arrows | harder | confusing"
        string createdAt
    }

    PULSES {
        string pulseId PK "pls-<12hex>"
        string uid FK
        string userEmail "Nullable"
        string gameId FK
        string rating "too_easy | just_right | brain_fried"
        string note
        string createdAt
    }

    USER_MODULE_PROGRESS {
        string id PK "{uid}__{moduleId}"
        string uid FK
        string moduleId
        string phaseId
        string status "locked | unlocked | in_progress | cooldown | mastered"
        int bestScore100 "0..100"
        int stars "0..3"
        int currentStreak
        int bestStreak
        int attemptsCount
        string lastSessionId "Idempotency guard"
        string cooldownUntil "Nullable ISO-8601 (v0.3.0)"
        string completedAt "Nullable ISO-8601"
        string updatedAt
    }

    USER_EXERCISE_STATES {
        string id PK "{uid}__{exerciseId}"
        string uid FK
        string exerciseId
        string moduleId
        int attemptsCount
        int solvedCount
        int blunderCount
        int avgSolveTimeMs
        int streakCount
        boolean inMistakeVault "Written ONLY when flagged/missed/slow"
        string lastAttemptAt
        string nextReviewAt "Nullable ISO-8601"
    }

    USER_STREAK_STATES {
        string uid PK "users.uid"
        int currentDailyStreak
        int longestDailyStreak
        int totalActiveDays
        int streakShieldsAvailable "0..2"
        int shieldsConsumedInRun
        int pausedPeakStreak "For STRK-04 Rebound Week restore"
        boolean reboundWeekActive
        int reboundQualifiedDays "0..5"
        string lastQualifiedLocalDate "YYYY-MM-DD (03:59 cutoff)"
        int weeklyCadenceStreak
        map weeklyLoopRatio "curriculumPct, rapidPct, reviewPct"
        int dailyActiveMinutesToday
        boolean fatigueCapReachedToday
        array distinctPhasesTouched
        int zeroHangPuzzleStreak
        array recentGameResults "Last 10 W/L/D + review flags"
        map dailyBuckets "Last 30 days: curriculumMin, rapidMin, reviewMin, scores5dSum, scores5dCount"
        string updatedAt
    }

    USER_ACHIEVEMENTS {
        string id PK "{uid}__{badgeId}"
        string uid FK
        string badgeId "ACH-PH-01..ACH-ST-08"
        float progressValue
        float targetThreshold
        boolean unlocked
        string unlockedAt "Nullable ISO-8601"
    }

    SYSTEM_COUNTERS {
        string docId PK "admin_feedback"
        int totalEvents
        map reactionCounts
        map pulseDistribution
        int totalGames
        string updatedAt
    }

    USERS ||--o{ GAMES : "owns"
    USERS ||--o{ FEEDBACK_EVENTS : "submits"
    USERS ||--o{ PULSES : "submits"
    USERS ||--o{ USER_MODULE_PROGRESS : "tracks"
    USERS ||--o{ USER_EXERCISE_STATES : "flags in vault"
    USERS ||--|| USER_STREAK_STATES : "maintains"
    USERS ||--o{ USER_ACHIEVEMENTS : "earns"
```

### C. Required Firestore Composite Indexes (`firestore.indexes.json`)
1. `games`: `(uid ASC, createdAt DESC)`
2. `user_module_progress`: `(uid ASC, phaseId ASC, updatedAt DESC)`
3. `user_exercise_states`: `(uid ASC, inMistakeVault ASC, nextReviewAt ASC)`
4. `feedback_events`: `(createdAt DESC)` *(for bounded admin pagination)*
5. `feedback_events`: `(reaction ASC, createdAt DESC)` *(for `filter=confusing` admin pagination)*
6. `pulses`: `(createdAt DESC)` *(for `filter=pulse` admin pagination)*

### D. Backwards Compatibility (`v0.1.15` → `v0.2.0`)
- Existing `users/{uid}` docs without `role`, `settings`, `activePhaseId`, or `activeModuleId` deserialize cleanly with defaults (`role="user"`, `timezone="UTC"`, `restDays=[6]` [Sunday], `dailyGoalMin=20`, `fatigueCapMin=90`, `activePhaseId="phase_1"`, `activeModuleId="mg_1_1_1"`).
- Existing `games/{gameId}` docs without `moduleId`, `timeControl`, `result`, `movesCount`, or `selfReview` deserialize cleanly with `None`/`0`/`False`.

---

## 4. Dual-Rule Phase 1 Engine & Unified Bot Calibration

### Phase 1 Module-to-Engine Routing
| Engine | Modules | Ruleset Responsibility |
| :--- | :--- | :--- |
| **Standard `chess.js` + `stockfish.wasm`** | `MG-1.1.1`, `1.1.5`, `1.1.6`, `1.2.1`–`1.2.6`, `1.3.1`, `1.3.4`, `1.3.5`, `1.3.6`, `1.4.6` (14 modules) | Full FIDE legal moves, stalemate/repetition detection, Stockfish MultiPV calibration (`Lv 1–6`). |
| **Lightweight TS Mini-Game Engine** | `MG-1.1.2` (kingless 8v8 pawns), `1.1.3` (Rook gem maze + static mines), `1.1.4` (scripted advancing pawns), `1.3.2` (Q vs 8 pawns), `1.3.3` (2R vs 8 pawns), `1.4.1`/`1.4.2`/`1.4.5` (`6×6` micro-chess), `1.4.3`/`1.4.4` (`4`-file half-board mask) (10 modules) | Custom board dimensions (`6×6`, `4×8`), kingless promotion/elimination win conditions, gem waypoints, scripted pawn advances, and deterministic minimax/heuristic bot replies. |

### Unified Bot Strength Mapping (`Lv 1..8`)
| Level | Approximate Elo | Stockfish Skill | Depth | MultiPV | Scope |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `Lv 1` | `~600` | `0` | `4` | `4` | `v0.1.15` Sparring + Intro Mini-Games |
| `Lv 2` | `~800` | `3` | `6` | `3` | `v0.1.15` Sparring + Core Mini-Games |
| `Lv 3` | `~1000` | `6` | `8` | `2` | `v0.1.15` Sparring + `MG-1.4.6` Boss |
| `Lv 4` | `~1200` | `9` | `8` | `2` | Mini-Games `1.2.1`, `1.3.4`, `1.3.5`, `1.4.5` |
| `Lv 5` | `~1500` | `12` | `10` | `1` | `MG-1.2.3`, `1.2.4` |
| `Lv 6` | `~1800–2200` | `16` | `12` | `1` | `MG-1.2.5`, `1.3.6` + `v0.3.0` Endgames |
| `Lv 7` | `~1650` *(Rapid)* | `14` | `10` | `1` | `v0.3.0` Woodpecker Conversion (`WP-5.4.4`) |
| `Lv 8` | `~2400+` | `20` | `14` | `1` | `v0.3.0` Endgame Exit Gate (`ACH-PH-05`) |

---

## 5. Deterministic Gamification Rules (`STRK-01..08` + 32 Badges)

1. **`STRK-01` (Qualified Day):** Logical date shifts at `04:00` local time (`03:59` cutoff) in `user.settings.timezone`. A day qualifies when `completedLessonsOrModules >= 1 OR (calibratedPuzzlesSolved >= 10 AND accuracy >= 0.70)`. Simple login does NOT qualify.
2. **`STRK-02` (Shields):** Every 7 consecutive qualified days awards `+1` shield (cap `2`). On the first missed non-rest calendar day, `1` shield auto-consumes, preserving `currentDailyStreak`.
3. **`STRK-03` (Rest Days):** Users pick `1–2` weekly rest days (`0=Mon..6=Sun`, default `[6]`). Rest days freeze the streak without consuming shields.
4. **`STRK-04` (Soft Reset & Rebound Week):** Unshielded miss drops `currentDailyStreak` to the nearest floor in `{0, 7, 14, 30, 60}`, stores previous streak in `pausedPeakStreak`, and activates `reboundWeekActive = true`. Completing `>= 5` qualified days within the next 7 days restores `pausedPeakStreak` (unlocking `ACH-PR-04`).
5. **`STRK-05` (50/30/20 Cadence):** Computed over rolling 7-day `dailyBuckets` in **active minutes** (`±10%` band: Curriculum `40–60%`, Rapid `20–40%`, Self-Review `10–30%`). Phase 1 users with `< 1` Rapid game receive a novice drill-only grace flag until Phase 2 or first Rapid game.
6. **`STRK-06` (Fatigue Cap):** `dailyActiveMinutesToday >= 60` emits a soft break warning; `>= 90` freezes daily drill/badge credit **unless** `sessionType == "woodpecker_sprint"` (Cycle 6/7 exemption for `ACH-PH-07`).
7. **`STRK-07` & `STRK-08` (Rapid & Unassisted Self-Review):** Rapid games (`15+10` or `10+5`) require `movesCount >= 30` and no resignation before move 15 (`1` void disconnect/week allowed). `selfReview` counts toward `ACH-PR-02` only if `completedBeforeEngine == true` AND (`wordCount >= 200` OR `variationCount >= 3`).

---

## 6. `v0.2.0` API Endpoints, Routes & BEM Anchors

### Backend Endpoints (New / Extended)
- `PATCH /api/me` — update `preferredLang`, `preferredPersona`, `activePhaseId`, `activeModuleId`, `settings` (rejects `role`/`isAdmin`).
- `POST /api/games/session` — issue server-side `gameId` prior to play so in-move reactions (`POST /api/feedback/reaction`) and pulses (`POST /api/feedback/pulse`) reference verified IDs.
- `GET /api/admin/feedback?filter=all|confusing|pulse&limit=25&cursor=...&fromDate=...` — bounded pagination + `system_counters/admin_feedback` KPIs.
- `GET /api/curriculum/phases` — returns 6 phases + user summary progress.
- `GET /api/curriculum/modules/{moduleId}` — returns module metadata, localized lessons, and drawn exercise pool + user module status.
- `POST /api/curriculum/sessions` — idempotent (`sessionId`) session completion handler updating `user_module_progress`, `user_exercise_states` (Mistake Vault only), `user_streak_states`, and `user_achievements`, returning score, stars, gate status, streak delta, and newly unlocked badges.
- `GET /api/curriculum/mistake-vault` — returns user's active Mistake Vault re-drill queue (`inMistakeVault == true`).
- `GET /api/gamification/summary` — returns `user_streak_states` + merged 32 `user_achievements` entries.

### Frontend Routes (`src/shared/routes.ts`) & BEM Anchors (`src/shared/anchors.ts`)
- **Routes:** `/roadmap` (`?phase=phase_1`), `/learn/:moduleId` (`?tab=lesson|practice`), `/profile/badges` (`?family=all|PHASE_GATE|COGNITIVE_SKILL|CONTINUITY_PROCESS|STREAK_CADENCE`).
- **BEM Anchors:** `roadmap-drawer`, `roadmap-drawer__phase-list`, `roadmap-drawer__module-card`, `learn-arena`, `learn-arena__lesson`, `learn-arena__puzzle`, `learn-arena__timer`, `learn-arena__result`, `mistake-vault`, `streak-hud`, `settings-modal`, `fatigue-banner`, `badge-cabinet`, `badge-cabinet__grid`.

---

## 7. Next-Phase Roadmap (`v0.3.0` — Phase D Scope)
Once `v0.2.0` is shipped and verified, `v0.3.0` will unlock `playableInRelease: "v0.3.0"` modules across Phases 3–6:
- **Phase 3 (Endgames):** `EG-3.1.1..3.4.6` including Lucena & Philidor 3× consecutive sparring gate vs `Lv 6–8`.
- **Phase 4 (Imbalances):** `IM-4.1.1..4.4.6` + Move-12 Rapid Check-In Protocol (`IMBALANCE_TAGGER`).
- **Phase 5 (Woodpecker Method):** `woodpecker_cycles` collection + Cycles 1–7 compression timers (`672h → 24h`) + `WP-5.3.2`/`5.3.4` single-day sprint exemption.
- **Phase 6 (Yusupov):** `LESSON_EXAM` 60-min 24-pt rubric + `21`-day `cooldownUntil` enforcement (`13–16` pts) and 4-chapter reset (`<= 12` pts).
