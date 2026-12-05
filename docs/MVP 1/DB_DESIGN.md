# Database Design — JodaChess (`v0.2.0` MVP 1)

- **Version:** `0.2.0` (MVP 1 Vertical Slice — Phases A, B & C)
- **Production Engine:** Google Cloud Firestore Native Mode (`database="(default)"`, region `europe-west1`)
- **Static Curriculum Store:** Versioned JSON bundles under `backend/src/jodachess/catalog/v1/` (`0` Firestore catalog reads)
- **Local / Test Parity:** `InMemoryStorageAdapter` (`STORAGE_PROVIDER=memory`) implementing 100% of `StoragePort` (`REQ-NFR-003`)
- **Historical Baseline:** [../POC/DB_DESIGN.md](../POC/DB_DESIGN.md) (`v0.1.15` 4-collection POC)

---

## 1. Ratified Storage Topology

JodaChess `v0.2.0` splits **immutable curriculum content** from **mutable user state** to stay comfortably within Google Cloud Firestore's Always-Free tier (`50k reads / 20k writes per day`, `REQ-NFR-001`):

1. **Static Versioned JSON Catalog (`6` files, `0` Firestore reads):** Loaded once on FastAPI startup and served with immutable ETag caching.
   - `phases.json` — 6 `CurriculumPhase` records (`phase_1..phase_6`)
   - `modules.json` — all 174 `Module` specs (`48` playable in `v0.2.0`, `126` tagged `v0.3.0`)
   - `lessons_p1_p2.json` — bilingual (`EN`/`UK`) concept cards & 1-move micro-checks for Phases 1–2
   - `exercises_p1.json` — 24 Phase 1 Mini-Game drill configs (Dual-Rule Engine: `8x8` Stockfish `Lv 1..6` + custom TS variant engine)
   - `exercises_p2.json` — CC0 Lichess Open Puzzle DB pools for Phase 2 Steps Method (`ST-2.1.1..ST-2.4.6`)
   - `badges.json` — all 32 `AchievementDefinition` records (`ACH-PH-01..ACH-ST-08`)
2. **Cloud Firestore Native Mode (`8` user-state collections + `1` aggregate counter collection):**
   - Existing `v0.1.15` collections (hardened, backwards-compatible): `users`, `games`, `feedback_events`, `pulses`
   - New `v0.2.0` collections: `user_module_progress`, `user_exercise_states`, `user_streak_states`, `user_achievements`, `system_counters`

---

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    USERS {
        string uid PK "Firebase Auth UID (doc ID)"
        string email "Lowercase normalized"
        string displayName
        string role "user | admin (server-derived read-only)"
        string preferredLang "en | uk (default: en)"
        string preferredPersona "academy | hustler (default: academy)"
        string activePhaseId "Default: phase_1"
        string activeModuleId "Default: mg_1_1_1"
        map latestScores5d "Nullable embedded Scores5D"
        map settings "timezone, restDays, dailyGoalMin, fatigueCapMin"
        string createdAt "UTC ISO-8601"
        string lastSeenAt "Updated on first sign-in and write mutations only"
    }

    GAMES {
        string gameId PK "game-<12hex> (server-issued via POST /api/games/session)"
        string uid FK "Owner users.uid"
        string mode "sparring | etude | rapid_training | sandbox"
        string moduleId FK "Nullable ref to static catalog modules.json"
        string etudeId "Legacy nullable (etude-1..etude-5)"
        int level "1..8 (unified calibrator scale)"
        string timeControl "Nullable e.g. 15+10 | 10+5 | untimed"
        string result "Nullable win | loss | draw"
        int movesCount "Full moves played (default 0)"
        int resignedAtMove "Nullable"
        int minClockRemainingSec "Nullable"
        boolean voidDisconnect "Default false"
        string pgn "Full PGN transcript"
        map scores5d "Embedded Scores5D (0..100)"
        map selfReview "Nullable SelfReviewPayload (STRK-08)"
        string highlightMove
        string turningPoint
        string createdAt "UTC ISO-8601 (API alias: savedAt)"
    }

    FEEDBACK_EVENTS {
        string eventId PK "evt-<12hex>"
        string uid FK "Author users.uid"
        string userEmail "Nullable denormalized email"
        string gameId FK "Server-issued games.gameId"
        string fen "Board FEN at reaction time"
        string moveSan
        string persona "academy | hustler"
        string lang "en | uk"
        string coachText
        string reaction "helpful | simpler | arrows | harder | confusing"
        string createdAt "UTC ISO-8601"
    }

    PULSES {
        string pulseId PK "pls-<12hex>"
        string uid FK "Author users.uid"
        string userEmail "Nullable denormalized email"
        string gameId FK "Server-issued games.gameId"
        string rating "too_easy | just_right | brain_fried"
        string note "Optional 1-line note"
        string createdAt "UTC ISO-8601"
    }

    USER_MODULE_PROGRESS {
        string id PK "{uid}__{moduleId}"
        string uid FK
        string moduleId FK "Static modules.json"
        string phaseId FK "Static phases.json"
        string status "locked | unlocked | in_progress | cooldown | mastered"
        int bestScore100 "0..100"
        int stars "0..3"
        int currentStreak "Consecutive clears"
        int bestStreak
        int attemptsCount
        string lastSessionId "Idempotency key for POST /api/curriculum/sessions"
        string cooldownUntil "Nullable UTC ISO-8601 (v0.3.0 Yusupov)"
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
        int totalActiveDays
        int streakShieldsAvailable "0..2 (rolling 14d bank)"
        int shieldsConsumedInRun
        int pausedPeakStreak "STRK-04 Rebound Week restore target"
        boolean reboundWeekActive
        int reboundQualifiedDays "0..5"
        string lastQualifiedLocalDate "YYYY-MM-DD (03:59 local cutoff)"
        int weeklyCadenceStreak
        map weeklyLoopRatio "curriculumPct, rapidPct, reviewPct"
        int dailyActiveMinutesToday
        boolean fatigueCapReachedToday
        array distinctPhasesTouched
        int zeroHangPuzzleStreak
        array recentGameResults "Rolling last 10 W/L/D + review flags"
        map dailyBuckets "Last 30 local days active minutes + 5D sums"
        string updatedAt "UTC ISO-8601"
    }

    USER_ACHIEVEMENTS {
        string id PK "{uid}__{badgeId}"
        string uid FK
        string badgeId FK "ACH-PH-01..ACH-ST-08 (static badges.json)"
        float progressValue
        float targetThreshold
        boolean unlocked
        string unlockedAt "Nullable UTC ISO-8601"
    }

    SYSTEM_COUNTERS {
        string docId PK "admin_feedback"
        int totalEvents
        map reactionCounts "helpful, simpler, arrows, harder, confusing"
        map pulseDistribution "tooEasy, justRight, brainFried"
        int totalGames
        string updatedAt "UTC ISO-8601"
    }

    CATALOG_STATIC_V1 {
        string bundle PK "phases | modules | lessons_p1_p2 | exercises_p1 | exercises_p2 | badges"
        string schemaVersion "v1 (JSON Schema validated in CI)"
        int moduleCount "174 total (48 playable in v0.2.0)"
    }

    USERS ||--o{ GAMES : "owns"
    USERS ||--o{ FEEDBACK_EVENTS : "submits"
    USERS ||--o{ PULSES : "submits"
    USERS ||--o{ USER_MODULE_PROGRESS : "tracks"
    USERS ||--o{ USER_EXERCISE_STATES : "flags in vault"
    USERS ||--|| USER_STREAK_STATES : "maintains"
    USERS ||--o{ USER_ACHIEVEMENTS : "earns"
    GAMES ||--o{ FEEDBACK_EVENTS : "linked by server gameId"
    GAMES ||--o{ PULSES : "rated by server gameId"
    CATALOG_STATIC_V1 ||..o{ GAMES : "static moduleId ref"
    CATALOG_STATIC_V1 ||..o{ USER_MODULE_PROGRESS : "static moduleId/phaseId ref"
    CATALOG_STATIC_V1 ||..o{ USER_EXERCISE_STATES : "static exerciseId ref"
    CATALOG_STATIC_V1 ||..o{ USER_ACHIEVEMENTS : "static badgeId ref"
```

> **Legend:** Solid lines (`--`) represent Firestore ownership/links; dashed lines (`..`) represent logical foreign keys referencing immutable static JSON catalog IDs (`catalog/v1/`).

---

## 3. Firestore Collection Contracts & Backwards Compatibility (`REQ-NFR-005`)

All existing `v0.1.15` documents deserialize cleanly without migrations by applying deterministic defaults on read:

| Collection | Document ID | New / Extended Fields in `v0.2.0` | `v0.1.15` Read Default |
| :--- | :--- | :--- | :--- |
| `users` | `{uid}` | `role`, `activePhaseId`, `activeModuleId`, `settings` (`timezone`, `restDays`, `dailyGoalMin`, `fatigueCapMin`) | `role="user"`, `activePhaseId="phase_1"`, `activeModuleId="mg_1_1_1"`, `settings={timezone:"UTC", restDays:[6], dailyGoalMin:20, fatigueCapMin:90}` |
| `games` | `game-<12hex>` | `mode` adds `rapid_training \| sandbox`; `moduleId`, `level` (`1..8`), `timeControl`, `result`, `movesCount`, `resignedAtMove`, `minClockRemainingSec`, `voidDisconnect`, `selfReview` | `moduleId=None`, `timeControl=None`, `result=None`, `movesCount=0`, `resignedAtMove=None`, `minClockRemainingSec=None`, `voidDisconnect=False`, `selfReview=None` |
| `feedback_events` | `evt-<12hex>` | Unchanged payload; `gameId` now backed by server-issued `POST /api/games/session`; indexed for bounded pagination | 100% compatible |
| `pulses` | `pls-<12hex>` | Unchanged payload; `gameId` backed by server-issued session ID; indexed for bounded pagination | 100% compatible |
| `user_module_progress` | `{uid}__{moduleId}` | New collection (`O(1)` direct lookup + phase-filtered list); `lastSessionId` guarantees idempotent retries | Created lazily on first attempt/unlock |
| `user_exercise_states` | `{uid}__{exerciseId}` | New collection; written **only** when missed, slow, or explicitly flagged (`inMistakeVault == true`) | Absent = never missed / not in vault |
| `user_streak_states` | `{uid}` | New 1:1 document storing `STRK-01..08` state and rolling 30-day `dailyBuckets` map | Synthesized zero-state on first read |
| `user_achievements` | `{uid}__{badgeId}` | New collection storing progress/unlocks for `ACH-PH-01..ACH-ST-08` | Absent = `progressValue=0, unlocked=False` |
| `system_counters` | `admin_feedback` | Atomic counter doc incremented via `firestore.Increment(1)` on reaction, pulse, and game writes | Bootstrapped from existing counts if absent |

### Embedded Value-Object Maps
- **`users.settings`:** `{ "timezone": "Europe/Kyiv", "restDays": [6], "dailyGoalMin": 20, "fatigueCapMin": 90 }` (`restDays` accepts 1–2 unique integers in `0..6` where `0=Mon..6=Sun`).
- **`games.selfReview` (`STRK-08` / `ACH-PR-02`):** `{ "unassistedNotes": "...", "turningPoints": ["14. Nxd5"], "move12Imbalances": ["pawn_structure"], "wordCount": 215, "variationCount": 3, "completedBeforeEngine": true }`.
- **`user_streak_states.dailyBuckets[YYYY-MM-DD]`:** `{ "curriculumMin": 15, "rapidMin": 10, "reviewMin": 5, "lessonsCompleted": 1, "calibratedPuzzlesSolved": 12, "calibratedPuzzlesCorrect": 10, "scores5dSum": {...}, "scores5dCount": 1 }` (pruned to rolling 30 local days on write).

---

## 4. Static JSON Catalog Contracts (`REQ-CURR-001`)

All 6 static catalog bundles are strictly typed in [catalog_schemas.py](../../backend/src/jodachess/domain/catalog_schemas.py) and exported as draft-2020-12 JSON Schemas under `backend/src/jodachess/catalog/schemas/`:

| Catalog Bundle (`catalog/v1/`) | JSON Schema (`catalog/schemas/`) | Root Pydantic Model | Scope & Validation Invariants |
| :--- | :--- | :--- | :--- |
| `phases.json` | [phases.schema.json](../../backend/src/jodachess/catalog/schemas/phases.schema.json) | `PhasesCatalogFile` | 6 phases (`phase_1..phase_6`), unique IDs, sequential `order` `1..6`, bilingual `{en, uk}` `title`/`summary`, valid `EloBand` (`max >= min`). |
| `modules.json` | [modules.schema.json](../../backend/src/jodachess/catalog/schemas/modules.schema.json) | `ModulesCatalogFile` | 174 modules (`48` `v0.2.0` + `126` `v0.3.0`), canonical 5D `skillWeights` summing to `1.00 ± 0.001`, `poolSize >= sessionDrawCount`, `isDiagnosticMix=True` forces `hintsEnabled=False`. |
| `lessons_p1_p2.json` | [lessons_p1_p2.schema.json](../../backend/src/jodachess/catalog/schemas/lessons_p1_p2.schema.json) | `LessonsCatalogFile` | Bilingual `bodyMarkdown` + `boardState` (`initialFen`, `pgnLine`, `highlights`, `arrows`) + optional 1-move UCI `microCheck`. |
| `exercises_p1.json` | [exercises_p1.schema.json](../../backend/src/jodachess/catalog/schemas/exercises_p1.schema.json) | `ExercisesPhase1CatalogFile` | 24 Phase 1 `SANDBOX_DRILL` configs with `sandboxConfig` (`engineType`, `boardDimensions` `4..8`, `botLevel` `1..8`, `winCondition`, `gemSquares`, `mineSquares`, `boardMask`). |
| `exercises_p2.json` | [exercises_p2.schema.json](../../backend/src/jodachess/catalog/schemas/exercises_p2.schema.json) | `ExercisesPhase2CatalogFile` | CC0 Lichess & original `PUZZLE_GUIDED` / `PUZZLE_DIAGNOSTIC` pools with UCI-validated `solutionTree` (`uciMoves`, `altWinningMoves`, `maxPoints`, `remedialModuleId`). |
| `badges.json` | [badges.schema.json](../../backend/src/jodachess/catalog/schemas/badges.schema.json) | `BadgesCatalogFile` | 32 badges matching `^ACH-(PH\|CG\|PR\|ST)-0[1-8]$`, 4 families × 8 badges, bilingual `title`/`description`, deterministic `criteriaCode` and `targetThreshold > 0`. |

---

## 5. Firestore Composite Indexes (`firestore.indexes.json`)

Defined in [firestore.indexes.json](../../firestore.indexes.json) and deployable via `firebase deploy --only firestore:indexes`:

| # | Collection | Fields & Directions | Serving Endpoint / Query |
| :-: | :--- | :--- | :--- |
| **1** | `games` | `uid ASC`, `createdAt DESC` | `GET /api/games` — bounded player game history newest-first |
| **2** | `user_module_progress` | `uid ASC`, `phaseId ASC`, `updatedAt DESC` | `GET /api/curriculum/phases`, `/roadmap` — hydrate active phase accordion |
| **3** | `user_exercise_states` | `uid ASC`, `inMistakeVault ASC`, `nextReviewAt ASC` | `GET /api/curriculum/mistake-vault` — Mistake Vault re-drill queue |
| **4** | `feedback_events` | `createdAt DESC`, `__name__ ASC` | `GET /api/admin/feedback?filter=all&fromDate=...&cursor=...` — deterministic tie-broken cursor pagination |
| **5** | `feedback_events` | `reaction ASC`, `createdAt DESC`, `__name__ ASC` | `GET /api/admin/feedback?filter=confusing&fromDate=...&cursor=...` — filtered admin pagination |
| **6** | `pulses` | `createdAt DESC`, `__name__ ASC` | `GET /api/admin/feedback?filter=pulse&fromDate=...&cursor=...` — bounded pulse stream |

> **Why `__name__ ASC` on Indexes #4–#6:** Firestore auto-indexes single-field `createdAt DESC` alone, but adding `__name__ ASC` creates a valid composite index that guarantees deterministic cursor tie-breaking when two events share the exact same UTC timestamp without duplicating `eventId`/`pulseId` fields.

---

## 6. Access Patterns & Always-Free Cost Controls (`REQ-NFR-001`)

- **Zero Catalog Reads:** All `/api/curriculum/phases`, `/api/curriculum/modules/{moduleId}`, and `/api/gamification/summary` badge metadata reads come from in-memory static JSON (`0` Firestore reads).
- **Zero Auth Read-Path Writes (`REQ-USER-002`):** `_get_current_user` performs a single `users/{uid}` lookup (`get_user`) on read endpoints and only writes `users/{uid}` on first sign-in or explicit mutations (`PATCH /api/me`, `POST /api/games`, `POST /api/curriculum/sessions`).
- **Session Write Ceiling (`<= 5` Firestore writes per session):**
  1. `1` write to `user_module_progress/{uid}__{moduleId}` (idempotent via `lastSessionId`)
  2. `1` write to `user_streak_states/{uid}`
  3. `0–2` writes to `user_exercise_states/{uid}__{exerciseId}` (**only** missed/slow/vault items; solved items do not write)
  4. `0–1` write to `user_achievements/{uid}__{badgeId}` (only when a badge's progress/unlock changes)
- **Bounded Admin Dashboard (`REQ-ADMIN-001`):** `GET /api/admin/feedback` reads `1` aggregate doc (`system_counters/admin_feedback`) + `<= limit` (default `25`, max `100`) paginated docs per request instead of scanning entire collections.

---

## 7. Deferred `v0.3.0` (Phase D) Extensions

Reserved for `v0.3.0` after `v0.2.0` ships:
- `woodpecker_cycles` collection (`cycleId`, `uid`, `cycleNumber 1..7`, `targetDurationHours`, `accuracyPct`) + composite index `(uid ASC, cycleNumber DESC)`.
- Active 21-day `cooldownUntil` enforcement for Phase 6 Yusupov `LESSON_EXAM` partial-pass (`13–16/24` pts) and 4-chapter reset (`<= 12/24` pts).
- Static exercise bundles `exercises_p3.json`..`exercises_p6.json` and `lessons_p3_p6.json` unlocking the remaining `126` modules (`playableInRelease: "v0.3.0"`).

---

## 8. Source Cross-Links

- Architecture Review & Ratified Plan: [ARCHITECTURE_REVIEW_AND_PLAN.md](./ARCHITECTURE_REVIEW_AND_PLAN.md)
- System Architecture Overview: [ARCHITECTURE.md](../../ARCHITECTURE.md)
- Composite Index Manifest: [firestore.indexes.json](../../firestore.indexes.json)
- Catalog Pydantic & JSON Schema Contracts: [catalog_schemas.py](../../backend/src/jodachess/domain/catalog_schemas.py)
- Core Domain Schemas: [models.py](../../backend/src/jodachess/domain/models.py)
- Firestore Storage Adapter: [firestore_storage.py](../../backend/src/jodachess/adapters/firestore_storage.py)
- POC Baseline DB Design (`v0.1.15`): [../POC/DB_DESIGN.md](../POC/DB_DESIGN.md)
