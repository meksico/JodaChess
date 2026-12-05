# Database Design — JodaChess (`v0.1.15` POC Baseline)

> [!NOTE]
> This document archives the historical **`v0.1.15` POC 4-collection baseline**. For the active **`v0.2.0` MVP 1** database design (8 user-state Firestore collections + `system_counters` + Static JSON Catalog v1 + 6 composite indexes), see [../MVP 1/DB_DESIGN.md](../MVP%201/DB_DESIGN.md).

- **Version:** `v0.1.15` (POC Baseline)
- **Production Engine:** Google Cloud Firestore Native Mode (`database="(default)"`, region `europe-west1`)
- **Local / Test Parity:** `InMemoryStorageAdapter` (`STORAGE_PROVIDER=memory`) implementing the same `StoragePort` contract

---

## Entity-Relationship Diagram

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

> **Legend:** Solid lines (`--`) denote primary ownership or embedded Firestore maps; dashed lines (`..`) denote soft/logical references not enforced by Firestore constraints.

---

## Access Patterns & Indexing

- **Direct Document Lookups:**
  - `users/{uid}`: read & merge-written via `upsert_user` and updated on `save_game` (`latestScores5d`, `lastSeenAt`).
  - `games/{gameId}`: read directly by ID via `get_game` (`GET /api/games/{gameId}`).
  - `users/{uid}` email lookup (`_lookup_user_email`) executed prior to writing `feedback_events/{eventId}` and `pulses/{pulseId}` to denormalize `userEmail`.
- **Single-Field Filtered Queries (Zero Composite Indexes):**
  - `list_games(uid)` runs a single-field equality filter `games.where("uid", "==", uid)` and sorts `savedAt` descending in Python so no Firestore composite index (`uid` + `createdAt`) is required today.
- **Full-Collection Scans (Admin Only):**
  - `GET /api/admin/feedback` (`list_admin_feedback`) streams all documents across `users`, `games`, `feedback_events`, and `pulses`, then joins and aggregates KPIs, distributions, and transcripts in Python (`build_admin_feedback_response`).
- **Auth Request Overhead:**
  - `_get_current_user` calls `container.storage.upsert_user(profile)` on every authenticated API request (1 Firestore read + 1 merge-write per request).

---

## Pre-MVP Review Notes

| Area | Current Implementation (`v0.1.15`) | Key Points to Flag in Review |
| --- | --- | --- |
| **Topology** | 4 flat top-level Firestore collections (`users`, `games`, `feedback_events`, `pulses`), no subcollections; mirrored locally by `InMemoryStorageAdapter`. | Simple & zero composite indexes today (`games` filters by `uid` and sorts in Python). |
| **Auth & Roles** | `isAdmin` is **not** persisted in `users/{uid}`; derived per request from `ADMIN_EMAILS` env var. | Fine for POC, but MVP RBAC/roles may need DB or Firebase Custom Claims. |
| **Per-Request Writes** | `_get_current_user` calls `upsert_user` on every authenticated API request (1 read + 1 merge-write). | Worth optimizing in MVP to avoid unnecessary Firestore write costs at scale. |
| **Admin Queries** | `list_admin_feedback` streams 100% of all 4 collections and joins in memory. | Works for small POC volume; needs pagination, date bounds, or pre-aggregated counters for MVP. |
| **Soft `gameId` Links** | `feedback_events.gameId` and `pulses.gameId` are unvalidated strings; in-move reactions can be logged before `POST /api/games`. | Consider server-issued game/session IDs if strict linkage is needed in MVP. |
| **Preferences & Curriculum** | `preferredLang` / `preferredPersona` are stored on `users` without a `PATCH /api/me` endpoint yet; `etude-1..etude-5` are hardcoded in the frontend and completion progress is ephemeral client state. | Major expansion point when introducing the 6-stage curriculum (`CurriculumPhase`, `Module`, `LessonBlock`, exercises, gates) outlined in [Learning Roadmap.md](./BSA/Learning%20Roadmap.md). |

---

## Source Cross-Links

- Active `v0.2.0` MVP 1 DB Design: [../MVP 1/DB_DESIGN.md](../MVP%201/DB_DESIGN.md)
- Firestore Persistence Adapter: [firestore_storage.py](../../backend/src/jodachess/adapters/firestore_storage.py)
- Canonical Domain Schemas: [models.py](../../backend/src/jodachess/domain/models.py)
- Admin Aggregation & Joins: [feedback_analytics.py](../../backend/src/jodachess/domain/feedback_analytics.py)
- Auth & Route Handlers: [app.py](../../backend/src/jodachess/presentation/app.py)
- Hardcoded Curated Etudes: [etudes.ts](../../frontend/src/domain/etudes.ts)
- System Architecture Overview: [ARCHITECTURE.md](../../ARCHITECTURE.md)
