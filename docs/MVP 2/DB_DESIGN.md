# Database Design — JodaChess (`v0.3.0` MVP 2 → `v0.4.0` MVP 3 GA)

- **Version:** `0.3.0` (MVP 2 Blueprint & Schema Baseline → `v0.4.0` GA Full 6-Phase Curriculum)
- **Production Engine:** Google Cloud Firestore Native Mode (`database="(default)"`, region `europe-west1`)
- **Static Curriculum Store:** Versioned JSON bundles under `backend/src/jodachess/catalog/v1/` (`0` Firestore catalog reads across all 16 bundles / 174 modules)
- **Local / Test Parity:** `InMemoryStorageAdapter` (`STORAGE_PROVIDER=memory`) implementing 100% of `StoragePort` (`REQ-NFR-003`)
- **Previous Baseline:** [../MVP 1/DB_DESIGN.md](../MVP%201/DB_DESIGN.md) (`v0.2.0` 8 user-state collections + `system_counters` + 6 static catalog bundles)
- **Roadmap Blueprint:** [./FULL_ROADMAP_BLUEPRINT.md](./FULL_ROADMAP_BLUEPRINT.md)

---

## 1. Ratified Storage Topology (`v0.3.0` → `v0.4.0`)

JodaChess scales from `48` playable modules (`v0.2.0`) to all **`174 / 174` playable modules** (`v0.3.0` = `96` playable; `v0.4.0` = `174` playable) while preserving Google Cloud Firestore's Always-Free ceiling (`50k reads / 20k writes per day`, `REQ-NFR-001`):

1. **Static Versioned JSON Catalog (`16` bundles total, `0` Firestore reads):** Loaded once on FastAPI startup (optional Phase 3–6 bundles loaded automatically as shipped) with deterministic ETag caching and `< 250ms` cold-start budget (`REQ-UX-010`).
   - **`v0.2.0` Core Bundles (`6` required):**
     - `phases.json` — 6 `CurriculumPhase` records (`phase_1..phase_6`, `ReleaseTag` across `v0.2.0`/`v0.3.0`/`v0.4.0`)
     - `modules.json` — all 174 `ModuleSpec` definitions (`48` `v0.2.0`, `48` `v0.3.0`, `78` `v0.4.0`), supporting hybrid `secondaryModes` and Yusupov `GateRule` exam thresholds
     - `lessons_p1_p2.json` — 48 bilingual (`EN`/`UK`) concept cards & verified micro-checks for Phases 1–2
     - `exercises_p1.json` — 24 Phase 1 Mini-Game `SANDBOX_DRILL` configs (14 `standard_8x8` + 10 variant drills)
     - `exercises_p2.json` — CC0 Lichess & original `PUZZLE_GUIDED` / `PUZZLE_DIAGNOSTIC` pools for Phase 2
     - `badges.json` — all 32 accredited `AchievementDefinition` records (`ACH-PH-01..ACH-ST-08`, Option A aligned in `#50`)
   - **`v0.3.0` MVP 2 Bundles (`4` optional until `#56` / `#62`):**
     - `lessons_p3.json` — 24 bilingual Silman Parts 1–3 + Conversion endgame concept cards
     - `exercises_p3.json` — 24 Phase 3 endgame modules combining hybrid `SANDBOX_DRILL` (including `hold_draw` vs Stockfish `Lv 6–8` and `EG-3.3.6` 6-round Lucena/Philidor streak) and `PUZZLE_GUIDED` / `PUZZLE_DIAGNOSTIC` pools (`EG-3.4.6` 12-item Boss)
     - `lessons_p4.json` — 24 bilingual Silman Parts 1–5 imbalance guides (`IMBALANCE_GUIDE` / `CONCEPT_CARD`)
     - `exercises_p4.json` — 24 Phase 4 distinct-FEN modules (`IMBALANCE_TAGGER` with top-2 imbalances, favored side, bilingual plan options, tactical safety refutations + hybrid puzzle/sparring drills)
   - **`v0.4.0` MVP 3 GA Bundles (`6` optional until `#70` / `#78` / `#79`):**
     - `lessons_p5.json` — 24 bilingual Woodpecker Method cycle & transfer concept cards
     - `exercises_p5.json` — 700-puzzle CC0 Lichess core deck (`batch: "A" | "B" | "C"`, `deckIndex: 1..700`) + unseen `1500–1750` transfer pools (`batch: "transfer"`) + `Lv 7` conversion sparring setups
     - `lessons_p6.json` — 54 original bilingual Yusupov 9-book master-concept cards (Orange, Blue, Green tiers)
     - `exercises_p6_orange.json` — 18 Orange-tier modules (Books 1–3, `LESSON_EXAM` 24-pt partial-credit trees)
     - `exercises_p6_blue.json` — 18 Blue-tier modules (Books 4–6, `LESSON_EXAM` 24-pt partial-credit trees)
     - `exercises_p6_green.json` — 18 Green-tier modules (Books 7–9 + `YU-6.3.18` Grand Graduation Pool)
2. **Cloud Firestore Native Mode (`10` user-state collections + `1` aggregate counter collection in `v0.4.0`):**
   - **Retained `v0.2.0` collections (`9`, 100% backwards-compatible, `REQ-NFR-005`):** `users`, `games`, `feedback_events`, `pulses`, `user_module_progress`, `user_exercise_states`, `user_streak_states`, `user_achievements`, `system_counters`
   - **New `v0.4.0` collections (`2`):**
     - `woodpecker_cycles` (Story `#69`, `REQ-WP-001`) — batched 7-cycle compression sprint persistence (`{uid}__c{1..7}`)
     - `user_exam_sessions` (Story `#76`, `REQ-YUS-001`) — resumable timed 24-point Yusupov exam checkpoints (`{uid}__{moduleId}`)

---

## 2. Entity-Relationship Diagram (`v0.3.0` → `v0.4.0`)

```mermaid
erDiagram
    USERS {
        string uid PK "Firebase Auth UID (doc ID)"
        string email "Lowercase normalized"
        string displayName
        string role "user | admin (server-derived read-only)"
        string preferredLang "en | uk"
        string preferredPersona "academy | hustler"
        string activePhaseId "phase_1..phase_6"
        string activeModuleId "Static modules.json moduleId"
        map latestScores5d "Nullable Scores5D"
        map settings "timezone, restDays, dailyGoalMin, fatigueCapMin"
        string createdAt "UTC ISO-8601"
        string lastSeenAt "UTC ISO-8601 (writes on sign-in & mutations only)"
    }

    GAMES {
        string gameId PK "game-<12hex>"
        string uid FK
        string mode "sparring | etude | rapid_training | sandbox"
        string moduleId FK "Nullable static modules.json"
        int level "1..8 (Rapid Lv 1-8)"
        string timeControl "15+10 | 10+5 | untimed"
        string result "Nullable win | loss | draw"
        int movesCount
        int resignedAtMove "Nullable (STRK-07 anti-gaming)"
        int minClockRemainingSec "Nullable (Rapid clock trouble)"
        boolean voidDisconnect "Default false"
        string pgn
        map scores5d "Scores5D (0..100)"
        map selfReview "Nullable SelfReviewPayload (STRK-08 + IM-4.4.5 move12Imbalances)"
        string createdAt "UTC ISO-8601"
    }

    USER_MODULE_PROGRESS {
        string id PK "{uid}__{moduleId}"
        string uid FK
        string moduleId FK "Static modules.json"
        string phaseId FK "phase_1..phase_6"
        string status "locked | unlocked | in_progress | cooldown | mastered"
        int bestScore100 "0..100"
        int stars "0..3"
        int currentStreak "Consecutive clears (e.g. EG-3.3.6 6-round gate)"
        int bestStreak
        int attemptsCount
        string lastSessionId "Idempotency key"
        string cooldownUntil "Nullable UTC ISO-8601 (21d / 30d Yusupov lockout)"
        string completedAt "Nullable UTC ISO-8601"
        string updatedAt "UTC ISO-8601"
    }

    USER_EXERCISE_STATES {
        string id PK "{uid}__{exerciseId}"
        string uid FK
        string exerciseId FK "Static exercises_p*.json"
        string moduleId FK
        int attemptsCount
        int solvedCount
        int blunderCount
        int avgSolveTimeMs
        int streakCount
        boolean inMistakeVault "Persisted ONLY when missed/slow/flagged"
        string lastAttemptAt "UTC ISO-8601"
        string nextReviewAt "Nullable UTC ISO-8601"
    }

    USER_STREAK_STATES {
        string uid PK "users.uid (1:1)"
        int currentDailyStreak
        int longestDailyStreak
        int streakShieldsAvailable "0..2 (rolling 14d bank)"
        int pausedPeakStreak "STRK-04 Rebound Week target"
        boolean reboundWeekActive
        string lastQualifiedLocalDate "YYYY-MM-DD (03:59 cutoff)"
        int dailyActiveMinutesToday
        boolean fatigueCapReachedToday "Exempts woodpecker_sprint Cycle 6/7"
        map dailyBuckets "Rolling 30 local days"
        string updatedAt "UTC ISO-8601"
    }

    USER_ACHIEVEMENTS {
        string id PK "{uid}__{badgeId}"
        string uid FK
        string badgeId FK "ACH-PH-01..ACH-ST-08 (Option A aligned)"
        float progressValue
        float targetThreshold
        boolean unlocked
        string unlockedAt "Nullable UTC ISO-8601"
    }

    WOODPECKER_CYCLES {
        string id PK "{uid}__c{1..7} (v0.4.0 #69)"
        string uid FK
        int cycleNumber "1..7"
        string status "in_progress | completed | expired"
        int deckSize "700"
        int completedCount "0..700"
        int correctCount "0..700"
        float accuracyPct "0..100"
        int targetWindowHours "672 -> 336 -> 168 -> 84 -> 48 -> 24 -> 6"
        int activeElapsedSec "Cumulative active puzzle time"
        int batchCheckpointsCount "Batched every 25-50 puzzles (<=20 writes/cycle)"
        array bottleneckIds "Slowest 15% + missed exerciseIds"
        string startedAt "UTC ISO-8601"
        string completedAt "Nullable UTC ISO-8601"
        string updatedAt "UTC ISO-8601"
    }

    USER_EXAM_SESSIONS {
        string id PK "{uid}__{moduleId} (v0.4.0 #76)"
        string uid FK
        string moduleId FK "Static modules.json (phase_6)"
        string phaseId "phase_6"
        string status "in_progress | submitted"
        int totalLimitSec "3600..10800 (60-180 min)"
        int remainingSec "0..10800"
        map answersByExerciseId "Saved UCI lines, partialPoints (0/1/2), timeSpentSec"
        string startedAt "UTC ISO-8601"
        string updatedAt "UTC ISO-8601"
    }

    FEEDBACK_EVENTS {
        string eventId PK "evt-<12hex>"
        string uid FK
        string gameId FK
        string reaction "helpful | simpler | arrows | harder | confusing"
        string createdAt "UTC ISO-8601"
    }

    PULSES {
        string pulseId PK "pls-<12hex>"
        string uid FK
        string gameId FK
        string rating "too_easy | just_right | brain_fried"
        string createdAt "UTC ISO-8601"
    }

    SYSTEM_COUNTERS {
        string docId PK "admin_feedback"
        int totalEvents
        map reactionCounts
        map pulseDistribution
        int totalGames
        string updatedAt "UTC ISO-8601"
    }

    CATALOG_STATIC_V1 {
        string bundle PK "16 static JSON files (v0.2.0..v0.4.0)"
        string schemaVersion "v1 (11 draft-2020-12 JSON Schemas)"
        int moduleCount "174 total (48 v0.2 + 48 v0.3 + 78 v0.4)"
    }

    USERS ||--o{ GAMES : "owns"
    USERS ||--o{ FEEDBACK_EVENTS : "submits"
    USERS ||--o{ PULSES : "submits"
    USERS ||--o{ USER_MODULE_PROGRESS : "tracks"
    USERS ||--o{ USER_EXERCISE_STATES : "flags in vault"
    USERS ||--|| USER_STREAK_STATES : "maintains"
    USERS ||--o{ USER_ACHIEVEMENTS : "earns"
    USERS ||--o{ WOODPECKER_CYCLES : "tracks 7 cycles"
    USERS ||--o{ USER_EXAM_SESSIONS : "resumes timed exam"
    GAMES ||--o{ FEEDBACK_EVENTS : "linked by gameId"
    GAMES ||--o{ PULSES : "rated by gameId"
    CATALOG_STATIC_V1 ||..o{ GAMES : "static moduleId ref"
    CATALOG_STATIC_V1 ||..o{ USER_MODULE_PROGRESS : "static moduleId/phaseId ref"
    CATALOG_STATIC_V1 ||..o{ USER_EXERCISE_STATES : "static exerciseId ref"
    CATALOG_STATIC_V1 ||..o{ USER_ACHIEVEMENTS : "static badgeId ref"
    CATALOG_STATIC_V1 ||..o{ USER_EXAM_SESSIONS : "static phase_6 moduleId ref"
```

> **Legend:** Solid lines (`--`) represent Firestore ownership/links; dashed lines (`..`) represent logical foreign keys referencing immutable static JSON catalog IDs (`catalog/v1/`).

---

## 3. Firestore Collection Additions & `v0.3.0`–`v0.4.0` Behavioral Contracts

### 3.1 Existing Collections Extended Behaviorally (`v0.3.0`, Zero Migration Needed)

| Collection | `v0.3.0` / `v0.4.0` Behavioral Activation | Backwards Compatibility (`REQ-NFR-005`) |
| :--- | :--- | :--- |
| `games` | `v0.3.0` (`#52`, `#53`, `#65`) actively populates `mode="rapid_training"`, `level` (`1..8`), `timeControl` (`"15+10"` / `"10+5"`), `minClockRemainingSec`, `resignedAtMove`, and `selfReview` (`unassistedNotes`, `turningPoints`, `move12Imbalances`, `wordCount`, `variationCount`, `completedBeforeEngine`). `v0.4.0` (`#84`) queries `games` via existing Composite Index #1 (`uid ASC, createdAt DESC`) for `/profile/diary`. | All fields already present in `v0.2.1` schema with nullable/default fallbacks. |
| `user_module_progress` | `v0.3.0` (`#59`) tracks `currentStreak` (`0..6`) for `EG-3.3.6` 6-round Lucena & Philidor trials. `v0.4.0` (`#76`) activates `status="cooldown"` + `cooldownUntil` (`+21d` on `13–16/24` pts; `+30d` on `14–17/24` on `YU-6.3.18`) and performs 4-chapter block resets (`<= 12/24` pts) resetting sibling module progress docs in `exitGate.resetBlockModuleIds`. | All fields already present in `v0.2.3` schema; `cooldownUntil` defaults to `None`. |
| `user_streak_states` | `v0.4.0` (`#72`) passes `sessionType="woodpecker_sprint"` on Cycle 6/7 sprints (`WP-5.3.2`, `WP-5.3.4`), triggering the `STRK-06` 90-minute fatigue credit-cap exemption already wired in `streak_engine.py`. | 100% compatible with `v0.2.8` documents. |

### 3.2 New `v0.4.0` Collection: `woodpecker_cycles` (Story `#69`, `REQ-WP-001`)

Stores per-user Woodpecker Method compression sprint state across Cycles 1–7 without writing per-puzzle documents.

| Field | Type | Constraints / Semantics |
| :--- | :--- | :--- |
| `id` (Doc ID) | `string` | Deterministic composite PK: `"{uid}__c{cycleNumber}"` (`cycleNumber` in `1..7`). |
| `uid` | `string` | Owner Firebase UID (`users.uid`). |
| `cycleNumber` | `int` | `1..7` (`1`=28d, `2`=14d, `3`=7d, `4`=3.5d, `5`=48h, `6`=24h, `7`=Single-Day Sprint). |
| `status` | `string` | `"in_progress" \| "completed" \| "expired"`. |
| `deckSize` | `int` | Default `700` (locked to core deck `deckIndex 1..700` across Cycles 1–7). |
| `completedCount` | `int` | `0..deckSize`, updated in batched checkpoints of 25–50 puzzles. |
| `correctCount` | `int` | `0..completedCount`, first-try correct solves (blind `<1.5s` wrong spam flagged separately). |
| `accuracyPct` | `float` | `0.0..100.0` (`round(100 * correctCount / completedCount, 1)`). |
| `targetWindowHours` | `int` | Compression deadline: `672`, `336`, `168`, `84`, `48`, `24`, or `6` (single-day sprint). |
| `activeElapsedSec` | `int` | Cumulative active solving seconds across batches (excludes paused wall-clock time). |
| `batchCheckpointsCount` | `int` | Number of persisted batch checkpoints (`<= 20` per 700-puzzle cycle). |
| `bottleneckIds` | `list[string]` | Slowest 15% + missed `exerciseId`s (capped to `<= 150` IDs) feeding `WP-5.2.2` & `WP-5.3.3` Bottleneck Queue. |
| `startedAt` | `string` | UTC ISO-8601 timestamp when Cycle `N` began. |
| `completedAt` | `string \| null` | UTC ISO-8601 timestamp when `completedCount == deckSize`. |
| `updatedAt` | `string` | UTC ISO-8601 timestamp of last checkpoint. |

### 3.3 New `v0.4.0` Collection: `user_exam_sessions` (Story `#76`, `REQ-YUS-001`)

Stores resumable state for timed Phase 6 Yusupov `LESSON_EXAM` attempts (`60–180` minutes) so mobile/browser reloads never forfeit exam progress.

| Field | Type | Constraints / Semantics |
| :--- | :--- | :--- |
| `id` (Doc ID) | `string` | Deterministic composite PK: `"{uid}__{moduleId}"` (`O(1)` direct lookup, no composite index needed). |
| `uid` | `string` | Owner Firebase UID (`users.uid`). |
| `moduleId` | `string` | Phase 6 module ID (`yu_6_1_1..yu_6_3_18`). |
| `phaseId` | `string` | Constant `"phase_6"`. |
| `status` | `string` | `"in_progress" \| "submitted"`. |
| `totalLimitSec` | `int` | Module exam clock ceiling (`3600`–`10800` sec). |
| `remainingSec` | `int` | Remaining countdown seconds (`0..totalLimitSec`). |
| `answersByExerciseId` | `map<string, object>` | Per-slot saved answer: `{ "uciMoves": ["..."], "partialPoints": 0\|1\|2, "timeSpentSec": 145, "submittedAt": "..." }`. |
| `startedAt` | `string` | UTC ISO-8601 timestamp when exam started. |
| `updatedAt` | `string` | UTC ISO-8601 timestamp of last debounced auto-save or pause. |

---

## 4. Static JSON Catalog Contracts & JSON Schemas (`REQ-CURR-001`, `REQ-CURR-004`)

All static catalog bundles are strictly typed in [catalog_schemas.py](../../backend/src/jodachess/domain/catalog_schemas.py) and exported as draft-2020-12 JSON Schemas under `backend/src/jodachess/catalog/schemas/` via [export_catalog_schemas.py](../../scripts/export_catalog_schemas.py):

| Catalog Bundle(s) (`catalog/v1/`) | Release | JSON Schema (`catalog/schemas/`) | Root Pydantic Model | Key Validation Invariants |
| :--- | :---: | :--- | :--- | :--- |
| `phases.json` | `v0.2.0`+ | [phases.schema.json](../../backend/src/jodachess/catalog/schemas/phases.schema.json) | `PhasesCatalogFile` | 6 phases (`phase_1..phase_6`), unique IDs, sequential `order` `1..6`, bilingual `{en, uk}`, `playableInRelease` in `v0.2.0 \| v0.3.0 \| v0.4.0`. |
| `modules.json` | `v0.2.0`+ | [modules.schema.json](../../backend/src/jodachess/catalog/schemas/modules.schema.json) | `ModulesCatalogFile` | 174 modules (`48` `v0.2.0` + `48` `v0.3.0` + `78` `v0.4.0`), 5D `skillWeights` sum `= 1.00 ± 0.001`, `poolSize >= sessionDrawCount`, `isDiagnosticMix=True` forces `hintsEnabled=False`, optional `secondaryModes` (hybrid modules) & Yusupov `GateRule` exam thresholds (`minExamPoints`, `partialMinExamPoints`, `resetBlockModuleIds`). |
| `lessons_p1_p2.json` | `v0.2.0` | [lessons_p1_p2.schema.json](../../backend/src/jodachess/catalog/schemas/lessons_p1_p2.schema.json) | `LessonsCatalogFile` | 48 bilingual EN/UK concept cards + `boardState` + optional 1-move UCI `microCheck`. |
| `lessons_p3.json`, `lessons_p4.json`, `lessons_p5.json`, `lessons_p6.json` | `v0.3.0`–`v0.4.0` | [lessons.schema.json](../../backend/src/jodachess/catalog/schemas/lessons.schema.json) | `LessonsCatalogFile` | Shared bilingual lesson contract across Phases 3–6 (`24 + 24 + 24 + 54 = 126` cards), supporting `CONCEPT_CARD`, `ANNOTATED_GAME`, and `IMBALANCE_GUIDE`. |
| `exercises_p1.json` | `v0.2.0` | [exercises_p1.schema.json](../../backend/src/jodachess/catalog/schemas/exercises_p1.schema.json) | `ExercisesPhase1CatalogFile` | 24 Phase 1 `SANDBOX_DRILL` configs (14 `standard_8x8` + 10 variants); `SandboxWinCondition` now includes `"hold_draw"`. |
| `exercises_p2.json` | `v0.2.0` | [exercises_p2.schema.json](../../backend/src/jodachess/catalog/schemas/exercises_p2.schema.json) | `ExercisesPhase2CatalogFile` | CC0 Lichess & original `PUZZLE_GUIDED` / `PUZZLE_DIAGNOSTIC` pools (`750–1250`). |
| `exercises_p3.json` | `v0.3.0` | [exercises_p3.schema.json](../../backend/src/jodachess/catalog/schemas/exercises_p3.schema.json) | `ExercisesPhase3CatalogFile` | `Phase3ExerciseSpec` hybrid union supporting `SANDBOX_DRILL` (`sandboxConfig` with `hold_draw`, `drawEvalBandCp`, `drawSurviveMoves`, `randomizeOrientation`) and `PUZZLE_GUIDED` / `PUZZLE_DIAGNOSTIC` (`solutionTree`); diagnostic items strictly forbid `hintText`. |
| `exercises_p4.json` | `v0.3.0` | [exercises_p4.schema.json](../../backend/src/jodachess/catalog/schemas/exercises_p4.schema.json) | `ExercisesPhase4CatalogFile` | `ImbalanceExerciseSpec` supporting `IMBALANCE_TAGGER` (`imbalanceConfig` with 1–2 unique `primaryImbalances`, `favoredSide`, 2–4 bilingual `planOptions` with `>= 1` correct option & tactical `refutationUci`, `keySquares`, `tacticalSafetyUci`) plus hybrid puzzle/sparring drills. |
| `exercises_p5.json` | `v0.4.0` | [exercises_p5.schema.json](../../backend/src/jodachess/catalog/schemas/exercises_p5.schema.json) | `ExercisesPhase5CatalogFile` | `WoodpeckerExerciseSpec` supporting 700-puzzle core deck (`batch: "A" \| "B" \| "C"`, unique `deckIndex: 1..700`, `parTimeSec`, `solutionTree`), unseen `transfer` diagnostic pools, and `Lv 7` conversion `SANDBOX_DRILL` items. |
| `exercises_p6_orange.json`, `exercises_p6_blue.json`, `exercises_p6_green.json` | `v0.4.0` | [exercises_p6.schema.json](../../backend/src/jodachess/catalog/schemas/exercises_p6.schema.json) | `ExercisesPhase6CatalogFile` | `ExamExerciseSpec` (`mode="LESSON_EXAM"`, `colorTier`, `bookNumber: 1..9`, `examSlot: 1..24`, `maxPoints: 1 \| 2`, synchronized `solutionTree.maxPoints`, and `partialCreditLines` strictly `< maxPoints`); enforces unique `(moduleId, examSlot)` and tier homogeneity per file. |
| `badges.json` | `v0.2.0`+ | [badges.schema.json](../../backend/src/jodachess/catalog/schemas/badges.schema.json) | `BadgesCatalogFile` | 32 badges matching `^ACH-(PH\|CG\|PR\|ST)-0[1-8]$`, Option A aligned across `v0.2.0`/`v0.3.0`/`v0.4.0`. |

### Hybrid Module Exercise Union (`curriculum_catalog.py`)
`ExerciseItem` is unified across all 6 phases:
```python
ExerciseItem = (
    Phase1ExerciseSpec
    | Phase2ExerciseSpec
    | Phase3ExerciseSpec
    | ImbalanceExerciseSpec
    | WoodpeckerExerciseSpec
    | ExamExerciseSpec
)
```
- `CurriculumCatalog` indexes exercises in insertion order per `moduleId` regardless of heterogeneous modes inside the same module (e.g., `EG-3.4.6` mixing 8 `PUZZLE_DIAGNOSTIC` items + 4 `SANDBOX_DRILL` items, or `IM-4.4.6` mixing `IMBALANCE_TAGGER` + tactical safety checks).
- `CurriculumCatalog.get_module_exercise_modes(module_id)` and `is_hybrid_module(module_id)` expose deterministic mode sequencing metadata to `progression_gate.py` and `LessonCardRunner`.
- `load_curriculum_catalog_from_dir(catalog_dir)` requires the 6 `v0.2.0` baseline bundles and automatically discovers, schema-validates, and cross-checks any of the 10 optional Phase 3–6 bundles present on disk.

---

## 5. Firestore Composite Indexes (`firestore.indexes.json`)

Indexes **#1–#6** are live and verified in [firestore.indexes.json](../../firestore.indexes.json) (`v0.2.0`–`v0.3.0`). Index **#7** is queued for activation in `v0.4.0` Story `#69` when `woodpecker_cycles` persistence lands (and deployed in Story `#85`):

| # | Status | Collection | Fields & Directions | Serving Endpoint / Query |
| :-: | :---: | :--- | :--- | :--- |
| **1** | Live (`v0.2.0`+) | `games` | `uid ASC`, `createdAt DESC` | `GET /api/games`, `GET /api/games/diary` — newest-first player games & annotated Rapid diary |
| **2** | Live (`v0.2.0`+) | `user_module_progress` | `uid ASC`, `phaseId ASC`, `updatedAt DESC` | `GET /api/curriculum/phases`, `/roadmap` — phase progress hydration |
| **3** | Live (`v0.2.0`+) | `user_exercise_states` | `uid ASC`, `inMistakeVault ASC`, `nextReviewAt ASC` | `GET /api/curriculum/mistake-vault` — Mistake Vault spaced-repetition queue |
| **4** | Live (`v0.2.0`+) | `feedback_events` | `createdAt DESC`, `__name__ ASC` | `GET /api/admin/feedback?filter=all` — deterministic cursor pagination |
| **5** | Live (`v0.2.0`+) | `feedback_events` | `reaction ASC`, `createdAt DESC`, `__name__ ASC` | `GET /api/admin/feedback?filter=confusing` — filtered admin pagination |
| **6** | Live (`v0.2.0`+) | `pulses` | `createdAt DESC`, `__name__ ASC` | `GET /api/admin/feedback?filter=pulse` — bounded pulse stream |
| **7** | Queued (`v0.4.0` `#69`) | `woodpecker_cycles` | `uid ASC`, `cycleNumber DESC` | `GET /api/woodpecker/cycles` — player's 7-cycle compression history newest-first |

### Exact `firestore.indexes.json` Definition for Composite Index #7 (Story `#69`)

```json
{
  "collectionGroup": "woodpecker_cycles",
  "queryScope": "COLLECTION",
  "fields": [
    {
      "fieldPath": "uid",
      "order": "ASCENDING"
    },
    {
      "fieldPath": "cycleNumber",
      "order": "DESCENDING"
    }
  ]
}
```

> **Why `user_exam_sessions` needs no composite index:** Active exam lookups and saves address the exact document ID `{uid}__{moduleId}` via `O(1)` `get_exam_session(uid, module_id)` / `upsert_exam_session(...)` calls, avoiding index write amplification.

---

## 6. Always-Free Cost Controls & Batching Budgets (`REQ-NFR-001`)

| Operation | Firestore Reads | Firestore Writes | Budget Guardrail |
| :--- | :---: | :---: | :--- |
| Browse Roadmap / Phase / Module / Lessons / Exercises / Badges (`16` static bundles) | **`0`** | **`0`** | Served from in-memory `StaticJsonCatalogAdapter` with immutable ETag (`< 250ms` cold start) |
| Complete Phase 1–4 Module Session (`POST /api/curriculum/sessions`) | `1–3` | **`<= 5`** | Idempotent via `lastSessionId`; `user_exercise_states` written only for missed/slow/vault items |
| Complete Live Rapid Game + Unassisted Self-Review (`POST /api/games`) | `1–2` | **`<= 4`** | `games/{gameId}` + `user_streak_states/{uid}` + touched `user_achievements` + `system_counters` |
| Complete Full 700-Puzzle Woodpecker Cycle (`POST /api/woodpecker/cycles/{n}/checkpoint`) | `1–2` | **`<= 20`** | Batched every 25–50 puzzles (`<= 20` checkpoint writes/cycle instead of 700 per-puzzle writes) |
| Timed Yusupov 24-Pt Exam (`user_exam_sessions` + submit) | `1–2` | **`<= 8`** | Debounced auto-save checkpointing (`>= 60s` interval or explicit Pause) + final idempotent submit |

---

## 7. Source Cross-Links

- Full Roadmap Blueprint & Decision Matrices: [FULL_ROADMAP_BLUEPRINT.md](./FULL_ROADMAP_BLUEPRINT.md)
- Previous MVP 1 DB Design (`v0.2.0`): [../MVP 1/DB_DESIGN.md](../MVP%201/DB_DESIGN.md)
- System Architecture Overview: [ARCHITECTURE.md](../../ARCHITECTURE.md)
- Software Requirements Specification: [SRS.md](../../SRS.md)
- Composite Index Manifest: [firestore.indexes.json](../../firestore.indexes.json)
- Catalog Pydantic & JSON Schema Contracts: [catalog_schemas.py](../../backend/src/jodachess/domain/catalog_schemas.py)
- Catalog Loader & Hybrid Union Models: [curriculum_catalog.py](../../backend/src/jodachess/domain/curriculum_catalog.py)
- JSON Schema Exporter CLI: [export_catalog_schemas.py](../../scripts/export_catalog_schemas.py)
- Schema Contract Test Suite: [test_v020_contracts.py](../../backend/tests/test_v020_contracts.py)
