# JodaChess: Next-Phase Database Design & Architecture Handoff

## 1. Purpose & Context
This handoff document consolidates the review of the **JodaChess `v0.1.15` POC Baseline** (`DB_DESIGN.md`), the **6-Stage Chess Pedagogy Curriculum**, and the **Gamification & Streak Architecture** into a unified **Next-Phase Firestore Database Design (`v0.2.0` Target)**.

Paste this document into a new discussion to continue directly with Pydantic/TypeScript schema implementation, `StoragePort` extensions, seed pipelines, or API endpoint specifications.

---

## 2. Current State Review (`v0.1.15` POC Baseline)

### Stack & Engine
* **Production Database:** Google Cloud Firestore Native Mode (`database="(default)"`, region `europe-west1`).
* **Local / Test Parity:** `InMemoryStorageAdapter` (`STORAGE_PROVIDER=memory`) implementing the `StoragePort` interface.
* **Existing Collections (4 Flat Top-Level):** `users`, `games`, `feedback_events`, `pulses`.

### What Works Well
1. **Clean Storage Boundary:** Decoupling Firestore behind `StoragePort` + `InMemoryStorageAdapter` allows incremental schema migration and fast unit/integration testing without SDK lock-in.
2. **Zero Composite Index Friction Today:** Single-field queries (`games.where("uid", "==", uid)`) with in-memory Python sorting kept POC deployment simple.
3. **5D Skill Telemetry Foundation:** Embedding `scores5d` (`material`, `tactics`, `calculation`, `kingSafety`, `tempo`) on `games` and `latestScores5d` on `users` provides the exact 5 cognitive dimensions (`MD`, `TV`, `CD`, `KS`, `TI`) used across the 6-stage curriculum.

### Critical Gaps & Pre-MVP Bottlenecks to Resolve
1. **No Curriculum or Gamification Persistence:** All 6 learning phases, modules, theory blocks, exercise pools, progression gates, streaks/shields, and the 32-badge achievement catalog currently live only in design specs or hardcoded frontend arrays (`etude-1..etude-5`).
2. **Per-Request Auth Write Overhead:** `_get_current_user` executes `upsert_user` (1 Firestore read + 1 merge-write) on *every* authenticated API request—too costly as exercise telemetry scales.
3. **Unbounded Admin Scans:** `GET /api/admin/feedback` streams 100% of all collections and joins in Python; must evolve toward bounded queries, pagination, or summary counters.
4. **Loose Referential Integrity & Missing Profile Endpoints:** `feedback_events.gameId` and `pulses.gameId` are unvalidated strings; `isAdmin` is env-derived rather than role/claim-backed; `users.preferredLang` / `preferredPersona` lack a `PATCH /api/me` mutation endpoint.

---

## 3. Curriculum & Gamification Domain Requirements

### A. Sequential 6-Stage Curriculum (Option 1: Module Templates + Pools)
Each module acts as a **Template + Curated/Procedural Pool** container (`poolSize`, `sessionDrawCount`, `isDiagnosticMix`) rather than a single static board:

| Phase | Pedagogy System | Rating Band | Structure & Volume | Primary Engine Modes | Exit Gate / Transition Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Mini-Games** | Unrated–800 | 4 Tiers × 6 = 24 Modules | `LESSON_BLOCK` + `SANDBOX_DRILL` (Bot Lv 1–6, 6x6/8x8) | 3x consecutive clears of `MG-1.4.6` (0 hangs in 30 moves; K+Q/K+R mates $\le 15$ moves) |
| **2** | **Steps Method** (*Steps 1–3*) | 800–1200 | 4 Tiers × 6 = 24 Modules | `LESSON_BLOCK` + `PUZZLE_GUIDED` $\rightarrow$ `PUZZLE_DIAGNOSTIC` | $\ge 80\%$ accuracy (16/20) on unlabeled *Step 3 Mix* (`ST-2.4.6`), 0 hints |
| **3** | **Endgame-First** (*Silman*) | 1150–1350 | 4 Tiers × 6 = 24 Modules | `LESSON_BLOCK` + `SANDBOX_DRILL` + `PUZZLE_DIAGNOSTIC` | Win Lucena & draw Philidor **3x in a row** vs. strong sparring bot |
| **4** | **Imbalances** (*Silman*) | 1300–1550 | 4 Tiers × 6 = 24 Modules | `LESSON_BLOCK` + `IMBALANCE_TAGGER` + `SANDBOX_DRILL` | Pass Part 5 diagnostic ($\ge 80\%$) + 10 Move-12 tagged Rapid games with unassisted plans |
| **5** | **Woodpecker Method** | 1500–1750 | 4 Tiers × 6 = 24 Modules (7 Cycles) | `LESSON_BLOCK` + `WOODPECKER_ITEM` + `PUZZLE_DIAGNOSTIC` | $\ge 85\%$ accuracy across full 600–800 puzzle bank within **1 single day** (Cycle 6/7) + 26/30 transfer test |
| **6** | **Soviet / Yusupov** | 1700–2100+ | 3 Color Tiers (Orange/Blue/Green) × 18 Pillar Modules (216 Chapters) | `LESSON_BLOCK` + `PUZZLE_DIAGNOSTIC` (60-min, 12-item, 24-pt rubric) | Score **17–24/24 pts** per chapter exam ($13–16 \rightarrow$ **21-day cooldown re-test**; $\le 12 \rightarrow$ chapter reset) |

### B. Scoring, Star Rubric & Weekly Loop
* **100-Point Scale:** `3★ Mastery` ($90–100$ pts), `2★ Proficient` ($75–89$ pts), `1★ Qualified Pass` ($60–74$ pts), `Unqualified` ($<60$ pts).
* **5 Cognitive Skill Weights:** Every module weights `MD` (Material Discipline), `TV` (Tactical Vision), `CD` (Calculation Depth), `KS` (King Safety & Defense), and `TI` (Tempo & Initiative) summing to `1.0`.
* **Weekly Cadence Loop:** `50% Curriculum` / `30% Rapid Play (15+10 or 10+5)` / `20% Unassisted Self-Review` (before engine toggle).

### C. Streak, Forgiveness & 32-Badge Architecture (`STRK-01..08`, `ACH-*`)
* **Qualified Day (`STRK-01`):** $\ge 1$ Curriculum Lesson/Module OR $\ge 10$ calibrated puzzles at $\ge 70\%$ score; day boundary at `03:59` local time.
* **Streak Shields (`STRK-02`):** Earn 1 shield per 7 consecutive qualified days (max 2 banked in a rolling 14-day window); auto-consumes on first unscheduled missed day.
* **Rest Days & Soft Reset (`STRK-03`, `STRK-04`):** 1–2 user-selected weekly rest days freeze the streak; unshielded breaks drop to the nearest milestone floor (`7, 14, 30, 60`) with a *Rebound Week* recovery path.
* **Anti-Burnout Cap (`STRK-06`):** Soft warning at 60 min active play; hard badge/drill credit cap at 90 min/day.
* **32 Accredited Badges:** 4 families × 8 badges (`PHASE_GATE`, `COGNITIVE_SKILL`, `CONTINUITY_PROCESS`, `STREAK_CADENCE`) across 4 ranks (`BRONZE`, `SILVER`, `GOLD`, `MASTER`).

---

## 4. Next-Phase Firestore Database Design (`v0.2.0` Proposal)

Retain the **4 existing collections** (with targeted hardening) and add **6 cohesive top-level collections** (10 total) to avoid deep subcollection fragmentation while supporting fast Firestore queries and `InMemoryStorageAdapter` parity.

### Entity-Relationship Diagram

```mermaid
erDiagram
    USERS {
        string uid PK "Firebase Auth UID"
        string email "Lowercase normalized"
        string displayName
        string role "user | admin"
        string preferredLang "en | uk"
        string preferredPersona "academy | hustler"
        string activePhaseId FK "Nullable"
        string activeModuleId FK "Nullable"
        map latestScores5d "Embedded Scores5D"
        map settings "timezone, restDays, dailyGoalMin, fatigueCapMin"
        string createdAt "UTC ISO-8601"
        string lastSeenAt "Updated on login/mutations only"
    }

    GAMES {
        string gameId PK "game-<12hex>"
        string uid FK
        string mode "sparring | etude | rapid_training | sandbox"
        string moduleId FK "Nullable; links sandbox/training game to curriculum"
        string etudeId "Legacy nullable"
        int level
        string pgn
        map scores5d
        map selfReview "Nullable; unassistedNotes, turningPoints, move12Imbalances, completedBeforeEngine"
        string highlightMove
        string turningPoint
        string createdAt
    }

    CURRICULUM_PHASES {
        string phaseId PK "phase_1..phase_6"
        int order "1..6"
        string pedagogySystem "MINIGAMES|STEPS|ENDGAMES|IMBALANCES|WOODPECKER|YUSUPOV"
        string title
        map targetEloBand "min, max"
        map unlockGate "ruleType, criteria"
    }

    MODULES {
        string moduleId PK "e.g. mg_1_1_1, st_2_4_6, wp_5_3_2, ys_or_01"
        string phaseId FK
        string tierCode "1.1..6.3"
        int order
        string title
        string subTier "Intro|Core|Mastery|Gate|Orange|Blue|Green"
        boolean isDiagnosticMix "True = hides themeTags & disables hints"
        int sessionDrawCount "Items drawn per session run"
        int poolSize "Total items available in exercise pool"
        map skillWeights "MD, TV, CD, KS, TI (sum=1.0)"
        map exitGate "ruleType, criteria, starRubric"
    }

    LESSON_BLOCKS {
        string lessonId PK
        string moduleId FK
        int order
        string contentType "CONCEPT_CARD|ANNOTATED_GAME|IMBALANCE_GUIDE"
        string title
        string bodyMarkdown
        map boardState "initialFen, pgnLine, highlights"
        map microCheck "prompt, validUciMoves"
    }

    EXERCISE_ITEMS {
        string exerciseId PK
        string moduleId FK
        string phaseId FK
        string mode "SANDBOX_DRILL|PUZZLE_GUIDED|PUZZLE_DIAGNOSTIC|WOODPECKER_ITEM|IMBALANCE_TAGGER"
        string fen
        string playerColor "w | b"
        array themeTags
        int ratingBand
        map solutionTree "uciMoves, altWinningMoves, maxPoints, remedialModuleId"
        map sandboxConfig "botElo, winCondition, parMoves, maxMovesLimit, boardMask"
        map imbalancePrompt "correctImbalances, strategicPlanOptions, correctPlanIndex"
    }

    USER_MODULE_PROGRESS {
        string id PK "{uid}__{moduleId}"
        string uid FK
        string moduleId FK
        string phaseId FK
        string status "locked|unlocked|in_progress|cooldown|mastered"
        int bestScore100 "0..100"
        int stars "0..3"
        int currentStreak "Consecutive wins/clears"
        int bestStreak
        int attemptsCount
        string cooldownUntil "Nullable ISO-8601 (e.g. +21d Yusupov re-test)"
        string completedAt "Nullable ISO-8601"
        string updatedAt "UTC ISO-8601"
    }

    USER_EXERCISE_STATES {
        string id PK "{uid}__{exerciseId}"
        string uid FK
        string exerciseId FK
        string moduleId FK
        int attemptsCount
        int solvedCount
        int blunderCount
        int avgSolveTimeMs
        int streakCount
        boolean inMistakeVault
        string lastAttemptAt
        string nextReviewAt "Nullable ISO-8601"
    }

    WOODPECKER_CYCLES {
        string cycleId PK "wp-<12hex>"
        string uid FK
        string phaseId FK "phase_5"
        string deckId "Fixed 600-800 puzzle bank ID"
        int cycleNumber "1..7"
        int targetDurationHours "672 -> 336 -> 168 -> 84 -> 48 -> 24 -> 12"
        int puzzlesTotal
        int puzzlesCompleted
        float accuracyPct
        string status "active|completed|failed"
        string startedAt
        string completedAt "Nullable ISO-8601"
    }

    USER_STREAK_STATES {
        string uid PK "users.uid"
        int currentDailyStreak
        int longestDailyStreak
        int totalActiveDays
        int streakShieldsAvailable "0..2"
        string lastQualifiedLocalDate "YYYY-MM-DD (03:59 cutoff)"
        int weeklyCadenceStreak
        map weeklyLoopRatio "curriculumPct, rapidPct, reviewPct"
        int dailyActiveMinutesToday
        boolean fatigueCapReachedToday
        string updatedAt
    }

    USER_ACHIEVEMENTS {
        string id PK "{uid}__{badgeId}"
        string uid FK
        string badgeId "ACH-PH-01..ACH-ST-08"
        string family "PHASE_GATE|COGNITIVE_SKILL|CONTINUITY_PROCESS|STREAK_CADENCE"
        string tierRank "BRONZE|SILVER|GOLD|MASTER"
        float progressValue
        float targetThreshold
        boolean unlocked
        string unlockedAt "Nullable ISO-8601"
    }

    USERS ||--o{ GAMES : "owns"
    USERS ||--o{ USER_MODULE_PROGRESS : "tracks"
    USERS ||--o{ USER_EXERCISE_STATES : "solves"
    USERS ||--o{ WOODPECKER_CYCLES : "runs"
    USERS ||--|| USER_STREAK_STATES : "maintains"
    USERS ||--o{ USER_ACHIEVEMENTS : "earns"
    CURRICULUM_PHASES ||--o{ MODULES : "contains"
    MODULES ||--o{ LESSON_BLOCKS : "teaches"
    MODULES ||--o{ EXERCISE_ITEMS : "sources pool"
    MODULES ||--o{ USER_MODULE_PROGRESS : "evaluated by"
    EXERCISE_ITEMS ||--o{ USER_EXERCISE_STATES : "recorded in"
```

*(Note: Existing `feedback_events` and `pulses` collections remain intact and link softly to `users.uid` and `games.gameId`.)*

---

## 5. Access Patterns, Composite Indexes & Cost Controls

### Required Firestore Composite Indexes
1. `exercise_items`: `(moduleId ASC, ratingBand ASC)` — draw calibrated or randomized diagnostic items from a module's pool.
2. `user_module_progress`: `(uid ASC, phaseId ASC, updatedAt DESC)` — hydrate the active phase accordion and sublevel status in the mobile roadmap drawer.
3. `user_exercise_states`: `(uid ASC, inMistakeVault ASC, nextReviewAt ASC)` — fetch Mistake Vault and spaced-repetition re-drill queues.
4. `woodpecker_cycles`: `(uid ASC, cycleNumber DESC)` — retrieve active Woodpecker compression timers and historical cycle speed/accuracy metrics.
5. `games`: `(uid ASC, createdAt DESC)` — paginate game history instead of streaming all user games indefinitely.

### Operational & Cost Hardening
* **Eliminate Read-Path Writes:** Remove `upsert_user` from read-only endpoints in `_get_current_user`; update `lastSeenAt` only on session initialization or explicit write operations (`save_game`, `PATCH /api/me`, exercise/cycle submissions).
* **Deterministic Composite Keys:** Using `{uid}__{moduleId}`, `{uid}__{exerciseId}`, and `{uid}__{badgeId}` enables `O(1)` direct document reads/upserts without query overhead.
* **Admin Pagination:** Migrate `list_admin_feedback` from full-collection scans to time-bounded/paginated queries and pre-aggregated counters.

---

## 6. Phased Implementation Roadmap

1. **Phase A — Core Hardening & Profile API:**
   * Add `role` and `settings` (`timezone`, `restDays`, `dailyGoalMin`, `fatigueCapMin`) to `users`.
   * Stop per-request `upsert_user` writes on read endpoints.
   * Implement `PATCH /api/me` for updating `preferredLang`, `preferredPersona`, `settings`, and active roadmap pointers.
   * Add `selfReview` metadata support on `games` to enforce the **Unassisted Review Mandate (`STRK-08`)** and **Move-12 Imbalance Tagger**.
2. **Phase B — Curriculum Catalog & Phase 1–2 Seeding:**
   * Implement `curriculum_phases`, `modules`, `lesson_blocks`, `exercise_items`, and `user_module_progress` in `models.py`, `StoragePort`, `FirestoreStorageAdapter`, and `InMemoryStorageAdapter`.
   * Seed Phase 1 (24 Mini-Games) and Phase 2 (24 Steps Method modules + Lichess-filtered puzzle pools).
3. **Phase C — Streaks, Shields & 32-Badge Telemetry:**
   * Implement `user_streak_states`, `user_achievements`, and `user_exercise_states`.
   * Wire session completion hooks to evaluate `STRK-01..08` (03:59 local cutoff, 14-day shield banking, 90-min fatigue cap, 50/30/20 cadence ratio) and badge unlocks.
4. **Phase D — Phases 3–6 Expansion:**
   * Add `woodpecker_cycles` (Cycles 1–7 compression tracking), Yusupov 24-point partial credit + 21-day `cooldownUntil` logic, and cross-phase `remedialModuleId` routing.

---

## 7. Suggested First Prompt for the New Discussion
> "Using `JODACHESS_DB_HANDOFF.md`, let's start **Phase A + Phase B** implementation: generate the updated Pydantic domain models (`models.py`), `StoragePort` interface methods, and `InMemoryStorageAdapter` / `FirestoreStorageAdapter` updates for `users`, `curriculum_phases`, `modules`, `lesson_blocks`, `exercise_items`, and `user_module_progress`."