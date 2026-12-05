# Architecture — JodaChess (`v0.1.15`)

## 1. Neuro-Symbolic Open-Mind Coach Flow

Pure LLMs hallucinate chess legality and miscount attackers. JodaChess isolates **deterministic chess truth** in the browser and uses **Gemini Flash** strictly as a grounded, bilingual narrator.

```mermaid
flowchart LR
    U["Beginner Player (Mobile Landscape)"] -->|"Tap move / Inspect square"| UI["React PWA + SVG Overlay"]
    UI -->|"Legal move + FEN"| W["Web Worker: chess.js + stockfish.wasm"]
    W -->|"MultiPV, Δcp, hanging pieces, A/D counts, arrows"| CAL["Beginner Calibrator & Tactical Facts"]
    CAL -->|"Trigger? (AI move, blunder, missed win, Hint/Why)"| API["FastAPI /api/coach/comment"]
    API -->|"Grounded JSON facts + Persona + EN/UK"| LLM["Gemini Flash Adapter (or Deterministic Fallback)"]
    LLM -->|"1-2 punchy sentences"| UI
```

---

## 2. Hexagonal Clean Architecture (Ports & Adapters)

Both backend (Python/FastAPI) and frontend (TypeScript/React) separate domain rules from external infrastructure so every user journey runs offline on `127.0.0.1` and in Playwright E2E without cloud credentials.

```mermaid
flowchart TD
    subgraph Domain["Core Domain (Zero External SDKs)"]
        D1["TacticalFacts, CoachPromptInput, FeedbackEvent, GamePulse"]
        D2["5D Skill Scorecard (domain/scorecard5d.ts), Beginner Calibrator & Curated Etudes (domain/etudes.ts)"]
    end

    subgraph Audio["Client Tactile Feedback"]
        A1["Web Audio Synthesizer (audio/soundFx.ts)"]
    end

    subgraph Ports["Ports (Interfaces)"]
        P1["AuthPort (verify_token)"]
        P2["StoragePort (save_game, log_feedback, list_admin_feedback)"]
        P3["CoachPort (generate_commentary)"]
    end

    subgraph Local["Local / Test Adapters"]
        L1["DevAuthAdapter"]
        L2["InMemoryStorageAdapter"]
        L3["DeterministicCoachAdapter"]
    end

    subgraph Cloud["Google Cloud Production Adapters"]
        C1["FirebaseAuthAdapter (Google Sign-In)"]
        C2["FirestoreStorageAdapter (Native Mode)"]
        C3["GeminiFlashCoachAdapter"]
    end

    Domain --> Ports
    Local --> Ports
    Cloud --> Ports
```

---

## 3. Google Cloud $0 Free-Tier Deployment Topology

Targeting Tier-1 Always-Free region **`europe-west1`**:

```mermaid
flowchart LR
    Browser["Mobile Landscape PWA (chess.js + stockfish.wasm)"] -->|"HTTPS + Firebase ID Token"| CR["Cloud Run Monolith (FastAPI + static dist/)"]
    Browser <-->|"Google Sign-In"| FA["Firebase Auth"]
    CR -->|"Verify JWT"| FA
    CR -->|"Read/Write Profiles, Games, Feedback"| FS["Cloud Firestore Native (europe-west1)"]
    CR -->|"Grounded Prompt (API Key in Secret/Env)"| GM["Gemini Flash API"]
```

- **Server CPU Savings:** Stockfish runs in the browser Web Worker (`$0` backend compute). We use the single-threaded Stockfish 19 `lite-single` WASM engine (`≈1.8MB`) copied to `/engine/` by `scripts/sync-stockfish.mjs`, avoiding COOP/COEP `SharedArrayBuffer` headers that break Firebase Auth Google Sign-In popups.
- **Scale Path:** When traffic grows, move `dist/` to Firebase Hosting / Cloud CDN while keeping the exact FastAPI Cloud Run API and Firestore collections unchanged.

---

## 4. Mobile-Landscape Viewport Budget (`568×320` Stress Constraint)

JodaChess targets **mobile landscape-only** (`height < width`, with portrait lock overlay on `<= 900px` portrait screens). At the smallest supported landscape viewport (`568×320` iPhone SE):

| Zone | Dimensions | Notes |
| --- | --- | --- |
| **Left Pane (Board Stage)** | `~292px × 320px` | Compact `34px` top HUD bar (mode dropdown + material bar + `👁` toggle) + `276px × 276px` square chessboard (`34.5px` per square) with `4px` padding = `318px` total height. Zero vertical scroll. |
| **Right Pane (Coach's Corner)** | `~276px × 320px` | `36px` header (`Academy/Hustler` + `EN/UK` + `Lv1..3` + `☰`) + objective/`Live|Debrief` bar + scrollable `CoachCorner.tsx` feed with `POST /api/coach/comment` cards & 5 micro-feedback reaction chips (`POST /api/feedback/reaction`) + pinned action footer (`Hint`, `Why?`, `Rewind`, `Finish`). |

---

## 5. Firestore Data Model & API Contracts

### Firestore Collections

For the full field-level review brief, access patterns, and pre-MVP considerations, see [docs/DB_DESIGN.md](docs/DB_DESIGN.md).

```mermaid
erDiagram
    USERS {
        string uid PK "Firebase Auth UID (doc ID)"
        string email "Lowercase normalized"
        string displayName "User display name"
        string preferredLang "en | uk (default: en)"
        string preferredPersona "academy | hustler (default: academy)"
        map latestScores5d "Nullable embedded Scores5D snapshot"
        string createdAt "UTC ISO-8601"
        string lastSeenAt "UTC ISO-8601 (updated on auth & save_game)"
    }

    GAMES {
        string gameId PK "game-<12hex> (doc ID)"
        string uid FK "Owner users.uid"
        string mode "sparring | etude"
        string etudeId FK "Nullable; etude-1..etude-5 (frontend static)"
        int level "1..3 (Beginner Calibrator)"
        string pgn "Full game PGN transcript"
        map scores5d "Embedded Scores5D object"
        string highlightMove "Best move summary"
        string turningPoint "Biggest turning point summary"
        string createdAt "UTC ISO-8601 (API alias: savedAt)"
    }

    FEEDBACK_EVENTS {
        string eventId PK "evt-<12hex> (doc ID)"
        string uid FK "Author users.uid"
        string userEmail "Nullable; denormalized from users"
        string gameId FK "Soft ref to games.gameId"
        string fen "Board FEN at reaction time"
        string moveSan "Move in SAN notation"
        string persona "academy | hustler"
        string lang "en | uk"
        string coachText "Coach commentary shown"
        string reaction "helpful | simpler | arrows | harder | confusing"
        string createdAt "UTC ISO-8601"
    }

    PULSES {
        string pulseId PK "pls-<12hex> (doc ID)"
        string uid FK "Author users.uid"
        string userEmail "Nullable; denormalized from users"
        string gameId FK "Soft ref to games.gameId"
        string rating "too_easy | just_right | brain_fried"
        string note "Optional 1-line feedback note"
        string createdAt "UTC ISO-8601"
    }

    SCORES_5D {
        int material "0..100"
        int tactics "0..100"
        int calculation "0..100"
        int kingSafety "0..100"
        int tempo "0..100"
    }

    CURATED_ETUDES_STATIC {
        string id PK "etude-1..etude-5 (hardcoded in frontend, not in DB)"
        int order "1..5"
        string fen "Canonical starting FEN"
        string hintMoveUci "Canonical solution UCI move"
    }

    USERS ||--o{ GAMES : "owns (uid)"
    USERS ||--o{ FEEDBACK_EVENTS : "submits (uid)"
    USERS ||--o{ PULSES : "submits (uid)"
    GAMES ||..o{ FEEDBACK_EVENTS : "contextualizes (soft gameId)"
    GAMES ||..o{ PULSES : "rated by (soft gameId)"
    USERS |o--o| SCORES_5D : "embeds latestScores5d"
    GAMES ||--|| SCORES_5D : "embeds scores5d"
    CURATED_ETUDES_STATIC |o..o{ GAMES : "static ref (etudeId)"
```

- `users/{uid}`: `email`, `displayName`, `preferredLang` (`en|uk`), `preferredPersona` (`academy|hustler`), `latestScores5d`, `createdAt`, `lastSeenAt`
- `games/{gameId}`: `uid`, `mode` (`sparring|etude`), `etudeId`, `level`, `pgn`, `scores5d`, `highlightMove`, `turningPoint`, `createdAt`
- `feedback_events/{eventId}`: `uid`, `gameId`, `fen`, `moveSan`, `persona`, `lang`, `coachText`, `reaction` (`helpful|simpler|arrows|harder|confusing`), `createdAt`
- `pulses/{pulseId}`: `uid`, `gameId`, `rating` (`too_easy|just_right|brain_fried`), `note`, `createdAt`

### FastAPI Endpoints & Payload Contracts
- `GET /api/health` → `{ "status": "ok", "version": "0.1.15", "pythonExecutable": "...", "pythonVersion": "...", "platform": "...", "adapters": { "auth": "dev|firebase", "storage": "memory|firestore", "coach": "deterministic|gemini" }, "dependencies": { "fastapi": { "available": true, "version": "..." }, "firebase_admin": { ... }, "google.cloud.firestore": { ... } }, "workspace": "...", "timestamp": "..." }`
- `GET /api/auth/config` *(public)* → `{ "authProvider": "dev|firebase", "firebaseConfig": { "apiKey": "...", "authDomain": "...", "projectId": "...", "appId": "..." } | null }`
- `GET /api/me` → `{ "uid": "...", "email": "...", "displayName": "...", "isAdmin": false, "preferredLang": "en", "preferredPersona": "academy", "latestScores5d": { "material": 84, "tactics": 72, "calculation": 61, "kingSafety": 78, "tempo": 68 } | null }`
- `POST /api/coach/comment`
  - Request: `{ "fen": "...", "moveSan": "Nf3xe5", "actor": "player|ai", "trigger": "ai_move|blunder|missed|brilliant|hint|why|simpler|routine", "persona": "academy|hustler", "lang": "en|uk", "level": 1, "tacticalFacts": { "materialBalance": -1, "cpDelta": -320, "hangingSquares": ["e5"], "attackerDefender": { "square": "e5", "attackers": 1, "defenders": 1 }, "bestMove": "f3g5", "bestMoveSan": "Nf3-g5", "bestMoveCpGap": 0, "capturedValue": 0, "motif": null, "allowsMateIn1": false, "forkTargets": [], "hangingPieceMaxValue": 3, "arrows": [{"from": "c6", "to": "e5", "color": "red"}] } }`
  - Response: `{ "text": "...", "simplerText": "...", "mode": "gemini|fallback|skipped", "arrows": [...], "latencyMs": 142, "triggered": true, "skipReason": null, "fallbackReason": null }`
- `POST /api/games` → Request: `{ "mode": "sparring|etude", "etudeId": null, "level": 1, "pgn": "...", "scores5d": { "material": 84, "tactics": 72, "calculation": 61, "kingSafety": 78, "tempo": 68 }, "highlightMove": "...", "turningPoint": "..." }` → Response: `{ "gameId": "...", "savedAt": "..." }` (also updates `users/{uid}.latestScores5d`)
- `GET /api/games` → Response: `[GameRecord, ...]` (authenticated player's saved games, newest first)
- `GET /api/games/{gameId}` → Response: `GameRecord` (`404` when missing)
- `POST /api/feedback/reaction` → Request: `{ "gameId": "...", "fen": "...", "moveSan": "...", "persona": "academy|hustler", "lang": "en|uk", "coachText": "...", "reaction": "helpful|simpler|arrows|harder|confusing" }` → Response: `{ "eventId": "..." }`
- `POST /api/feedback/pulse` → Request: `{ "gameId": "...", "rating": "too_easy|just_right|brain_fried", "note": "..." }` → Response: `{ "pulseId": "..." }`
- `GET /api/admin/feedback` *(403 unless email in `ADMIN_EMAILS`)* → `{ "kpis": { "totalEvents": 12, "helpfulRate": 0.82, "justRightCount": 7, "confusingCount": 1, "totalGames": 4 }, "reactionCounts": { "helpful": 5, "simpler": 1, "arrows": 1, "harder": 0, "confusing": 1 }, "pulseDistribution": { "tooEasy": 1, "justRight": 7, "brainFried": 2 }, "events": [...], "pulses": [...], "games": [{ "gameId": "...", "userEmail": "...", "mode": "sparring", "level": 1, "pgn": "1. e4 e5 ...", "scores5d": {...}, "highlightMove": "...", "turningPoint": "...", "reactionCount": 2, "confusingCount": 1, "pulseRating": "just_right", "pulseNote": "..." }] }`

---

## 6. Frontend BEM Anchors (`src/shared/anchors.ts`) & Deep-Link Routes (`src/shared/routes.ts`)

### Canonical BEM Anchor Registry (`RULE-BEM-ID`)
- `signin-view`, `signin-view__card`
- `portrait-guard`
- `play-arena`, `play-arena__hud`, `play-arena__scenario-select`, `play-arena__material-bar`, `play-arena__captured-strip`, `play-arena__board`, `play-arena__arrows`, `play-arena__ad-pill`
- `visual-aids-popover`, `account-menu-popover`
- `coach-corner`, `coach-corner__header`, `coach-corner__etude-bar`, `coach-corner__feed`, `coach-corner__etude-result`, `coach-corner__blunder-alert`, `coach-corner__footer`
- `scorecard-view`, `scorecard-view__radar`, `scorecard-view__pulse`
- `admin-feedback`, `admin-feedback__kpis`, `admin-feedback__distributions`, `admin-feedback__list`, `admin-feedback__transcript`
- `toast-banner`

### Canonical Route Map (`RULE-ROUTING`)
- `/signin` — Google Sign-In Gate
- `/play?mode=sparring&level=1` — Street Sparring (`mode` and `level` scoped strictly to `/play`)
- `/play?mode=etude&id=etude-1` — Curated Academy Etude (`id` in `etude-1..etude-5`, scoped to `/play`)
- `/scorecard/:gameId` — Post-Game 5D Scorecard & 5s Pulse (missing `gameId` falls back cleanly to `/play` with `role="status"` toast)
- `/admin/feedback?filter=all` — Admin Feedback Dashboard (`filter` in `all|confusing|pulse`, scoped to `/admin/feedback`)

---

## 7. Cloud Run `europe-west1` Always-Free Guardrails
- **Container Monolith (`Dockerfile` + `.dockerignore`):** Multi-stage Node 22 + Python 3.12 non-root runtime compiling `frontend/dist` (including `/engine/stockfish*.wasm`) into `/app/static` and running `python -m jodachess` bound to `APP_HOST=0.0.0.0` and Cloud Run `$PORT` (`8080`), with `application/wasm` & `application/manifest+json` MIME headers and `immutable`/`no-cache` Cache-Control policies.
- **Deploy Script (`scripts/deploy_cloud_run.sh`):** `--region=europe-west1 --min-instances=0 --max-instances=3 --memory=512Mi --cpu=1 --allow-unauthenticated` (authentication enforced via Firebase ID JWT on `/api/*`), with `--dry-run` preview and post-deploy `/api/health` + `/api/auth/config` smoke probes.
- **Secret Hygiene:** `GEMINI_API_KEY` stored in GCP Secret Manager (`jodachess-gemini-api-key:latest`) and mounted at runtime via `--set-secrets`; never baked into Docker image or `.env`.
- **Firebase Auth:** Add the Cloud Run `*.run.app` domain to Firebase Console → Authentication → Settings → Authorized domains.
- **Cost Safety (`docs/DEPLOY.md`):** Configure GCP Billing Budget alerts at `$1` (`50%`, `90%`, `100%`) and `$5` hard-awareness ceiling.
