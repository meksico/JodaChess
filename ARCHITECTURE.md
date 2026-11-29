# Architecture — JodaChess (`v0.1.0`)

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
        D2["5D Skill Scorecard Calculator & Beginner Calibrator"]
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

- **Server CPU Savings:** Stockfish runs in the browser Web Worker (`$0` backend compute).
- **Scale Path:** When traffic grows, move `dist/` to Firebase Hosting / Cloud CDN while keeping the exact FastAPI Cloud Run API and Firestore collections unchanged.

---

## 4. Mobile-Landscape Viewport Budget (`568×320` Stress Constraint)

JodaChess targets **mobile landscape-only** (`height < width`, with portrait lock overlay on `<= 900px` portrait screens). At the smallest supported landscape viewport (`568×320` iPhone SE):

| Zone | Dimensions | Notes |
| --- | --- | --- |
| **Left Pane (Board Stage)** | `~292px × 320px` | Compact `34px` top HUD bar (mode dropdown + material bar + `👁` toggle) + `276px × 276px` square chessboard (`34.5px` per square) with `4px` padding = `318px` total height. Zero vertical scroll. |
| **Right Pane (Coach's Corner)** | `~276px × 320px` | `38px` header (`Academy/Hustler` + `EN/UK` + `Lv1..3`) + scrollable message feed + `42px` pinned action footer (`Hint`, `Why?`, `Rewind`, `Finish`). |

---

## 5. Firestore Data Model & API Contracts

### Firestore Collections
- `users/{uid}`: `email`, `displayName`, `preferredLang` (`en|uk`), `preferredPersona` (`academy|hustler`), `latestScores5d`, `createdAt`, `lastSeenAt`
- `games/{gameId}`: `uid`, `mode` (`sparring|etude`), `etudeId`, `level`, `pgn`, `scores5d`, `highlightMove`, `turningPoint`, `createdAt`
- `feedback_events/{eventId}`: `uid`, `gameId`, `fen`, `moveSan`, `persona`, `lang`, `coachText`, `reaction` (`helpful|simpler|arrows|confusing`), `createdAt`
- `pulses/{pulseId}`: `uid`, `gameId`, `rating` (`too_easy|just_right|brain_fried`), `note`, `createdAt`

### FastAPI Endpoints (Planned `S1.2.1` / `S3.1.1`)
- `GET /api/health` — Diagnostic runtime snapshot (`APP_VERSION`, `sys.executable`, `sys.version`, `sys.platform`, active adapters, dependency status).
- `GET /api/me` — Authenticated user profile & `isAdmin` flag (`ADMIN_EMAILS`).
- `POST /api/coach/comment` — Accepts structured tactical facts + persona + language; returns grounded commentary (Gemini Flash or deterministic fallback).
- `POST /api/games` — Saves completed game + deterministic 5D scorecard.
- `POST /api/feedback/reaction` — Logs per-comment quick-tap reaction + FEN snapshot.
- `POST /api/feedback/pulse` — Logs 5-second post-game pulse + optional note.
- `GET /api/admin/feedback` — Returns aggregated metrics & transcripts (admin-gated).
