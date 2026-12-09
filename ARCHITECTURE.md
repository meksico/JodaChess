# Architecture — JodaChess (`v0.2.0` MVP 1)

## 1. Neuro-Symbolic Open-Mind Coach & Dual-Rule Curriculum Flow

Pure LLMs hallucinate chess legality and miscount attackers. JodaChess isolates **deterministic chess truth** in the browser and uses **Gemini Flash** strictly as a grounded, bilingual narrator. In `v0.2.0`, Phase 1 Mini-Games add a **Dual-Rule Engine** combining `chess.js` + `stockfish.wasm` (`8×8` drills, unified calibrator `Lv 1..8`) with a lightweight TypeScript variant engine for non-standard boards (`6×6`, `4×8` half-boards, kingless pawn races, and Rook gem mazes).

```mermaid
flowchart LR
    U["Learner (Mobile Landscape PWA)"] -->|"Move / Drill / Inspect"| UI["React PWA + SVG Overlay"]
    UI -->|"Standard 8x8"| W["Web Worker: chess.js + stockfish.wasm (Lv 1..8)"]
    UI -->|"6x6 / Kingless / Gem Maze"| VE["TS Mini-Game Variant Engine"]
    W -->|"MultiPV, Δcp, hanging pieces, A/D counts, arrows"| CAL["Calibrator, Tactical Facts & Rubric"]
    VE -->|"Win/Loss, gem progress, move par"| CAL
    CAL -->|"Selective Coach Trigger"| API["FastAPI /api/coach/comment"]
    CAL -->|"Idempotent Session Result"| SESS["FastAPI /api/curriculum/sessions"]
    API -->|"Grounded JSON facts + Persona + EN/UK"| LLM["Gemini Flash Adapter (or Deterministic Fallback)"]
    LLM -->|"1-2 punchy sentences"| UI
```

---

## 2. Hexagonal Clean Architecture (Ports & Adapters)

Both backend (Python/FastAPI) and frontend (TypeScript/React) separate domain rules from external infrastructure so every user journey runs offline on `127.0.0.1` and in Playwright E2E without cloud credentials (`REQ-ARCH-001`, `REQ-NFR-003`).

```mermaid
flowchart TD
    subgraph Domain["Core Domain (Zero External SDKs)"]
        D1["Models & Catalog Contracts (models.py, catalog_schemas.py)"]
        D2["Coach Policy, Feedback Analytics, Streak & 32-Badge Rules"]
        D3["Frontend 5D Scorecard, Calibrator (Lv 1..8), Dual-Rule Mini-Game Engine"]
    end

    subgraph StaticCatalog["Versioned Static JSON Catalog (0 Firestore Reads)"]
        SC["backend/src/jodachess/catalog/v1/ (phases, modules, lessons, exercises, badges)"]
    end

    subgraph Ports["Ports (Interfaces)"]
        P1["AuthPort (verify_token, RBAC claims)"]
        P2["StoragePort (users, games, feedback, curriculum progress, streaks, badges)"]
        P3["CoachPort (generate_commentary)"]
        P4["CatalogPort (load_phases, get_module, list_badges)"]
    end

    subgraph Local["Local / Test Adapters"]
        L1["DevAuthAdapter"]
        L2["InMemoryStorageAdapter"]
        L3["DeterministicCoachAdapter"]
        L4["StaticJsonCatalogAdapter"]
    end

    subgraph Cloud["Google Cloud Production Adapters"]
        C1["FirebaseAuthAdapter (Google Sign-In)"]
        C2["FirestoreStorageAdapter (Native Mode)"]
        C3["GeminiFlashCoachAdapter"]
    end

    Domain --> Ports
    StaticCatalog --> L4
    Local --> Ports
    Cloud --> Ports
```

---

## 3. Google Cloud $0 Free-Tier Deployment Topology

Targeting Tier-1 Always-Free region **`europe-west1`** (`REQ-INFRA-001`, `REQ-NFR-001`):

```mermaid
flowchart LR
    Browser["Mobile Landscape PWA (chess.js + stockfish.wasm + TS Variant Engine)"] -->|"HTTPS + Firebase ID Token"| CR["Cloud Run Monolith (FastAPI + static dist/ + catalog/v1/)"]
    Browser <-->|"Google Sign-In"| FA["Firebase Auth"]
    CR -->|"Verify JWT"| FA
    CR -->|"0 Catalog Reads / <=5 Session Writes"| FS["Cloud Firestore Native (europe-west1)"]
    CR -->|"Grounded Prompt (API Key in Secret Manager)"| GM["Gemini Flash API"]
```

- **Server CPU Savings:** Stockfish runs in the browser Web Worker (`$0` backend compute). We use the single-threaded Stockfish 19 `lite-single` WASM engine (`≈1.8MB`) copied to `/engine/` by `scripts/sync-stockfish.mjs`, avoiding COOP/COEP `SharedArrayBuffer` headers that break Firebase Auth Google Sign-In popups.
- **Firestore Always-Free Ceiling (`REQ-NFR-001`):** Immutable curriculum & badge definitions ship as static JSON bundles (`0` Firestore catalog reads), read endpoints perform zero `upsert_user` writes (`REQ-USER-002`), and completed sessions batch user-state writes (`<= 5` writes/session, persisting `user_exercise_states` only for Mistake Vault misses).
- **Scale Path:** When traffic grows, move `dist/` and static catalog bundles to Firebase Hosting / Cloud CDN while keeping the exact FastAPI Cloud Run API and Firestore collections unchanged.

---

## 4. Mobile-Landscape Viewport Budget (`568×320` Stress Constraint)

JodaChess targets **mobile landscape-only** (`height < width`, with portrait lock overlay on `<= 900px` portrait screens). At the smallest supported landscape viewport (`568×320` iPhone SE):

| Zone | Dimensions | Notes |
| --- | --- | --- |
| **Left Pane (Board Stage)** | `~292px × 320px` | Compact `34px` top HUD bar (mode/roadmap switcher + material bar / streak pill + `👁` toggle) + `276px × 276px` square chessboard (`8×8`, `6×6`, or `4×8` mask) with `4px` padding = `318px` total height. Zero vertical scroll. |
| **Right Pane (Coach / Learning Panel)** | `~276px × 320px` | `36px` header (`Academy/Hustler` + `EN/UK` + `Lv1..8` + Streak HUD + `☰`) + Lesson/Practice or Live/Debrief bar + scrollable feed/lesson/puzzle runner + pinned action footer (`Hint`, `Why?`, `Rewind`, `Finish`). |
| **Overlays & Secondary Views** | `568×320..1280×800` | Roadmap Drawer (`/roadmap`), Learning Arena (`/learn/:moduleId`), Settings Modal, Fatigue Banner, and Badge Cabinet (`/profile/badges`) enforce click-outside + `Escape` dismissal (`RULE-OVERLAY-DISMISS`) and zero horizontal overflow across all 9 Playwright audit viewports. |

---

## 5. Firestore Data Model, Composite Indexes & API Contracts

### Firestore Topology (`8 User Collections + 1 Counter Doc + Static Catalog v1`)

For complete field-level contracts, backwards-compatibility defaults (`v0.1.15 -> v0.2.0`), write-budget math, and deferred `v0.3.0` (`Phase D`) extensions, see [docs/MVP 1/DB_DESIGN.md](docs/MVP%201/DB_DESIGN.md) and [firestore.indexes.json](firestore.indexes.json).

```mermaid
erDiagram
    USERS {
        string uid PK "Firebase Auth UID (doc ID)"
        string email "Lowercase normalized"
        string displayName
        string role "user | admin (derived from ADMIN_EMAILS/claims, read-only)"
        string preferredLang "en | uk (default: en)"
        string preferredPersona "academy | hustler (default: academy)"
        string activePhaseId "Default: phase_1"
        string activeModuleId "Default: mg_1_1_1"
        map latestScores5d "Nullable embedded Scores5D snapshot"
        map settings "timezone, restDays, dailyGoalMin, fatigueCapMin"
        string createdAt "UTC ISO-8601"
        string lastSeenAt "Updated on first sign-in and write mutations only"
    }

    GAMES {
        string gameId PK "game-<12hex> (server-issued)"
        string uid FK "Owner users.uid"
        string mode "sparring | etude | rapid_training | sandbox"
        string moduleId FK "Nullable ref to static catalog modules.json"
        string etudeId "Legacy nullable (etude-1..etude-5)"
        int level "1..8 (unified calibrator)"
        string timeControl "Nullable e.g. 15+10 | 10+5 | untimed"
        string result "Nullable win | loss | draw"
        int movesCount "Full moves played"
        int resignedAtMove "Nullable"
        int minClockRemainingSec "Nullable"
        boolean voidDisconnect "Default false"
        string pgn "Full game PGN transcript"
        map scores5d "Embedded Scores5D"
        map selfReview "Nullable SelfReviewPayload (STRK-08)"
        string highlightMove
        string turningPoint
        string createdAt "UTC ISO-8601 (API alias: savedAt)"
    }

    FEEDBACK_EVENTS {
        string eventId PK "evt-<12hex>"
        string uid FK
        string userEmail "Nullable denormalized"
        string gameId FK "Server-issued games.gameId"
        string fen
        string moveSan
        string persona "academy | hustler"
        string lang "en | uk"
        string coachText
        string reaction "helpful | simpler | arrows | harder | confusing"
        string createdAt "UTC ISO-8601"
    }

    PULSES {
        string pulseId PK "pls-<12hex>"
        string uid FK
        string userEmail "Nullable denormalized"
        string gameId FK "Server-issued games.gameId"
        string rating "too_easy | just_right | brain_fried"
        string note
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
        int currentStreak
        int bestStreak
        int attemptsCount
        string lastSessionId "Idempotency key"
        string cooldownUntil "Nullable UTC ISO-8601 (v0.3.0)"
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
        boolean inMistakeVault "Written ONLY when missed/slow/flagged"
        string lastAttemptAt "UTC ISO-8601"
        string nextReviewAt "Nullable UTC ISO-8601"
    }

    USER_STREAK_STATES {
        string uid PK "users.uid"
        int currentDailyStreak
        int longestDailyStreak
        int totalActiveDays
        int streakShieldsAvailable "0..2"
        int shieldsConsumedInRun
        int pausedPeakStreak
        boolean reboundWeekActive
        int reboundQualifiedDays "0..5"
        string lastQualifiedLocalDate "YYYY-MM-DD (03:59 cutoff)"
        int weeklyCadenceStreak
        map weeklyLoopRatio "curriculumPct, rapidPct, reviewPct"
        int dailyActiveMinutesToday
        boolean fatigueCapReachedToday
        array distinctPhasesTouched
        int zeroHangPuzzleStreak
        array recentGameResults
        map dailyBuckets "Last 30 local days"
        string updatedAt "UTC ISO-8601"
    }

    USER_ACHIEVEMENTS {
        string id PK "{uid}__{badgeId}"
        string uid FK
        string badgeId FK "ACH-PH-01..ACH-ST-08"
        float progressValue
        float targetThreshold
        boolean unlocked
        string unlockedAt "Nullable UTC ISO-8601"
    }

    SYSTEM_COUNTERS {
        string docId PK "admin_feedback"
        int totalEvents
        map reactionCounts
        map pulseDistribution
        int totalGames
        string updatedAt "UTC ISO-8601"
    }

    USERS ||--o{ GAMES : "owns"
    USERS ||--o{ FEEDBACK_EVENTS : "submits"
    USERS ||--o{ PULSES : "submits"
    USERS ||--o{ USER_MODULE_PROGRESS : "tracks"
    USERS ||--o{ USER_EXERCISE_STATES : "flags in vault"
    USERS ||--|| USER_STREAK_STATES : "maintains"
    USERS ||--o{ USER_ACHIEVEMENTS : "earns"
```

### Composite Indexes (`firestore.indexes.json`)
1. `games`: `(uid ASC, createdAt DESC)`
2. `user_module_progress`: `(uid ASC, phaseId ASC, updatedAt DESC)`
3. `user_exercise_states`: `(uid ASC, inMistakeVault ASC, nextReviewAt ASC)`
4. `feedback_events`: `(createdAt DESC, __name__ ASC)`
5. `feedback_events`: `(reaction ASC, createdAt DESC, __name__ ASC)`
6. `pulses`: `(createdAt DESC, __name__ ASC)`

### FastAPI Endpoints & Payload Contracts

> **Release gating (`v0.4.9`, `v0.4.0` GA — `#85`):** `ACTIVE_PLAYABLE_RELEASES` now defaults to `v0.2.0,v0.3.0,v0.4.0` (`domain/progression_gate.py`, mirrored by `frontend/src/shared/releases.ts` and `scripts/deploy_cloud_run.sh`), so all 6 phases / 174 modules are playable; set the variable to a subset to re-gate a release (`403` "scheduled for vX").

#### Core, Auth & Coach (`v0.1.x` + `v0.2.0` Hardening)
- `GET /api/health` → Runtime & dependency diagnostics (`version`, `pythonExecutable`, `pythonVersion`, `platform`, `adapters`, `dependencies`, `workspace`, `timestamp`).
- `GET /api/auth/config` *(public)* → `{ "authProvider": "dev|firebase", "firebaseConfig": { ... } | null }`.
- `GET /api/me` *(read-only, zero auth write)* → `UserProfile` (`uid`, `email`, `displayName`, `isAdmin`, `role`, `preferredLang`, `preferredPersona`, `activePhaseId`, `activeModuleId`, `latestScores5d`, `settings`).
- `PATCH /api/me` *(`v0.2.0`)* → Updates `preferredLang`, `preferredPersona`, `activePhaseId`, `activeModuleId`, `settings`; rejects client-supplied `role`/`isAdmin`.
- `POST /api/coach/comment` → Grounded Gemini Flash commentary (or deterministic fallback) from browser `TacticalFacts`.
- `POST /api/games/session` *(`v0.2.0`)* → Issues server-side `gameId` (`game-<12hex>`) prior to play for verified reaction/pulse linkage.
- `POST /api/games` / `GET /api/games` / `GET /api/games/{gameId}` → Persists & retrieves extended `GameRecord` (`mode`, `moduleId`, `level 1..8`, `timeControl`, `result`, `movesCount`, `selfReview`, `scores5d`).
- `POST /api/feedback/reaction` & `POST /api/feedback/pulse` → Logs micro-feedback & 5s post-game pulse and atomically increments `system_counters/admin_feedback`.
- `GET /api/admin/feedback?filter=all|confusing|pulse&limit=25&cursor=...&fromDate=...` *(`403` unless admin)* → Bounded cursor/date pagination + `system_counters/admin_feedback` KPIs.

#### Curriculum & Gamification (`v0.2.0`)
- `GET /api/curriculum/phases` → Static 6 phases + user phase/module progress summary.
- `GET /api/curriculum/modules/{moduleId}` → Module metadata, bilingual lessons, drawn exercise pool, and user progress state.
- `POST /api/curriculum/sessions` → Idempotent (`sessionId`) session scorer (`100`-pt / `0–3★` rubric) updating `user_module_progress`, Mistake Vault (`user_exercise_states`), `user_streak_states`, and `user_achievements`.
- `GET /api/curriculum/mistake-vault` → Active Mistake Vault re-drill queue (`inMistakeVault == true`).
- `GET /api/gamification/summary` → `user_streak_states` + merged 32 `user_achievements` entries.

---

## 6. Frontend BEM Anchors (`src/shared/anchors.ts`) & Deep-Link Routes (`src/shared/routes.ts`)

### Canonical BEM Anchor Registry (`RULE-BEM-ID`)
- **Auth & Guard:** `signin-view`, `signin-view__card`, `portrait-guard`, `toast-banner`
- **Play Arena:** `play-arena`, `play-arena__hud`, `play-arena__scenario-select`, `play-arena__material-bar`, `play-arena__captured-strip`, `play-arena__board`, `play-arena__arrows`, `play-arena__ad-pill`, `visual-aids-popover`, `account-menu-popover`
- **Coach's Corner:** `coach-corner`, `coach-corner__header`, `coach-corner__etude-bar`, `coach-corner__feed`, `coach-corner__etude-result`, `coach-corner__blunder-alert`, `coach-corner__footer`
- **Scorecard & Admin:** `scorecard-view`, `scorecard-view__radar`, `scorecard-view__pulse`, `admin-feedback`, `admin-feedback__kpis`, `admin-feedback__distributions`, `admin-feedback__list`, `admin-feedback__transcript`
- **Curriculum & Gamification (`v0.2.0`):** `roadmap-drawer`, `roadmap-drawer__phase-list`, `roadmap-drawer__module-card`, `learn-arena`, `learn-arena__lesson`, `learn-arena__puzzle`, `learn-arena__timer`, `learn-arena__result`, `mistake-vault`, `streak-hud`, `settings-modal`, `fatigue-banner`, `badge-cabinet`, `badge-cabinet__grid`

### Canonical Route Map (`RULE-ROUTING`)
- `/signin` — Google Sign-In Gate
- `/play?mode=sparring&level=1` — Street Sparring (`mode` and `level` scoped strictly to `/play`)
- `/play?mode=etude&id=etude-1` — Curated Academy Etude (`id` in `etude-1..etude-5`, scoped to `/play`)
- `/scorecard/:gameId` — Post-Game 5D Scorecard & 5s Pulse (missing `gameId` falls back cleanly to `/play` with `role="status"` toast)
- `/admin/feedback?filter=all` — Admin Feedback Dashboard (`filter` in `all|confusing|pulse`, scoped to `/admin/feedback`)
- `/roadmap?phase=phase_1` *(`v0.2.0`)* — 6-Phase Curriculum Roadmap (`phase` scoped to `/roadmap`)
- `/learn/:moduleId?tab=lesson|practice` *(`v0.2.0`)* — Interactive Module Lesson & Practice Arena (`tab` scoped to `/learn/:moduleId`)
- `/profile/badges?family=all` *(`v0.2.0`)* — 32-Badge Achievement Cabinet (`family` in `all|PHASE_GATE|COGNITIVE_SKILL|CONTINUITY_PROCESS|STREAK_CADENCE`, scoped to `/profile/badges`)

---

## 7. Cloud Run `europe-west1` Always-Free Guardrails
- **Container Monolith (`Dockerfile` + `.dockerignore`):** Multi-stage Node 22 + Python 3.12 non-root runtime compiling `frontend/dist` (including `/engine/stockfish*.wasm`) into `/app/static` and running `python -m jodachess` bound to `APP_HOST=0.0.0.0` and Cloud Run `$PORT` (`8080`), with `application/wasm` & `application/manifest+json` MIME headers and `immutable`/`no-cache` Cache-Control policies.
- **Deploy Script (`scripts/deploy_cloud_run.sh`):** `--region=europe-west1 --min-instances=0 --max-instances=3 --memory=512Mi --cpu=1 --allow-unauthenticated` (authentication enforced via Firebase ID JWT on `/api/*`), with `--dry-run` preview and post-deploy `/api/health` + `/api/auth/config` smoke probes.
- **Firestore Indexes Deploy:** Run `firebase deploy --only firestore:indexes` against [firestore.indexes.json](firestore.indexes.json) prior to rolling out `v0.2.0` backend pagination and curriculum endpoints.
- **Secret Hygiene:** `GEMINI_API_KEY` stored in GCP Secret Manager (`jodachess-gemini-api-key:latest`) and mounted at runtime via `--set-secrets`; never baked into Docker image or `.env`.
- **Firebase Auth:** Add the Cloud Run `*.run.app` domain to Firebase Console → Authentication → Settings → Authorized domains.
- **Cost Safety ([docs/POC/DEPLOY.md](docs/POC/DEPLOY.md)):** Configure GCP Billing Budget alerts at `$1` (`50%`, `90%`, `100%`) and `$5` hard-awareness ceiling.
