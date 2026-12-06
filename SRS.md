# Software Requirements Specification (SRS) — JodaChess

**Version:** 0.2.6
**Status:** Active MVP 1 Baseline
**Target Release:** v0.2.0 (MVP 1)
**Repository:** `meksico/JodaChess`

---

## 1. Product Vision & Scope

**JodaChess ("The Open-Mind Coach")** turns AI chess sparring into a transparent, conversational micro-lesson designed for **absolute beginners** learning piece values, safe captures, and core tactical patterns. Instead of playing against a silent engine, players see the AI's plain-language inner monologue, receive gentle Socratic alerts on blunders, inspect visual board math (`P=1, N=3, B=3, R=5, Q=9`, hanging pieces, attacker vs. defender counts), and practice in a mobile landscape-only arena optimized for fast user feedback on Google Cloud's Always-Free tier.

### 1.1 v0.1.0 POC In-Scope
- **Mode B — Street Sparring:** Full chess game from standard setup against a calibrated beginner engine (`Lv1`, `Lv2`, `Lv3`) with live Open-Mind commentary and blunder takeback (`Rewind`).
- **Mode A — Curated Academy Taste-Test:** 5 progressive 2-minute beginner micro-etudes:
  1. *Free Lunch* (spot & capture an undefended piece)
  2. *Count Before You Bite* (attackers vs. defenders math; avoid traps)
  3. *Save Your Queen* (danger halo & rescuing high-value pieces)
  4. *Back-Rank Rescue* (spotting/delivering back-rank mate threats)
  5. *Your First Fork* (Knight fork hitting King + Rook)
- **Full Beginner Assist Pack (ON by default, 1-tap toggleable):** Piece point badges, Material Balance bar, hanging-piece danger halos, SVG tactical arrows, and tap-to-inspect Attacker vs. Defender pill.
- **Open-Mind AI Coach:** Neuro-Symbolic architecture (client-side `chess.js` + `stockfish.wasm` tactical truth + Gemini Flash narrator via FastAPI proxy) with `EN` / `UK` toggle, 2 personas (*Patient Academy Coach* default + *Witty Park Hustler*), selective triggers, and deterministic fallback.
- **Post-Game 5D Skill Scorecard:** Deterministic 0–100 scoring across 5 dimensions + Best Move + Biggest Turning Point.
- **Feedback Loop & Admin Dashboard:** Per-comment quick taps (`Helpful`, `Simpler`, `Show arrows`, `Confusing`) logged with FEN, 5-second Post-Game Pulse, and Admin Feedback Review view (`ADMIN_EMAILS`).
- **Google Infrastructure ($0 Free Tier):** Single Cloud Run monolith (FastAPI + React PWA) + Firebase Auth (Google Sign-In upfront) + Cloud Firestore Native Mode (`europe-west1`).
- **Clickable UI/UX Prototype:** Self-contained interactive prototype (`docs/prototype/index.html`) validating mobile-landscape pixel budgets (`568×320`..`1280×800`) and UX flows before production scaffolding.

### 1.2 Target Roadmap: `v0.2.0` (MVP 1) & `v0.3.0` Expansion
- **`v0.2.0` (MVP 1 Vertical Slice — Ratified Scope):**
  - **Phase A (Hardening & Admin):** `PATCH /api/me`, read-path auth write elimination, server-issued `gameId`, extended `games`/`selfReview` telemetry, and bounded/paginated `GET /api/admin/feedback`.
  - **Phase B (Playable Curriculum Phases 1–2):** Versioned bilingual (`EN`/`UK`) static JSON catalog (6 phases, 174 modules metadata), CC0 Lichess seed pipeline, Dual-Rule Phase 1 Mini-Games (`24` drills: `8×8` Stockfish `Lv 1–6` + `6×6`/kingless/gem-maze TS engine), Phase 2 Steps Method (`24` Guided & Unlabeled Mix Diagnostic modules), and Mistake Vault (`user_exercise_states`).
  - **Phase C (Streaks & 32-Badge Telemetry):** Forgiveness-first streak engine (`STRK-01..08`: `03:59` local cutoff, 14d shields, rest days, milestone-floor soft reset + Rebound Week, 50/30/20 cadence, 60/90-min fatigue cap) and 32-badge evaluator (`user_achievements`) with Streak HUD, Settings modal, and `/profile/badges`.
- **`v0.3.0` (Phase D Expansion — Deferred):**
  - Playable **Phase 3 (Endgames)**, **Phase 4 (Imbalances & Move-12 Rapid Tagger)**, **Phase 5 (Woodpecker Cycles 1–7 compression + Cycle 6/7 sprint exemption)**, and **Phase 6 (Yusupov 24-pt exam & 21-day `cooldownUntil`)**.

---

## 2. Functional & Non-Functional Requirements

### 2.1 Core Gameplay & Engine (`REQ-CORE-*`)
- **`REQ-CORE-001` (Client-Side Chess Rules & Engine):** All legal move validation, FEN/PGN state, and Stockfish evaluation MUST execute in the browser via `chess.js` and `stockfish.wasm` inside a dedicated Web Worker ($0 server CPU).
- **`REQ-CORE-002` (3-Level Beginner Move Calibrator):** Stockfish MultiPV evaluation MUST drive 3 selectable beginner difficulty levels (`Lv1`, `Lv2`, `Lv3`) that avoid crushing beginners immediately and occasionally permit teachable amateur errors at `Lv1`.
- **`REQ-CORE-003` (Street Sparring Loop):** Players MUST be able to start and play a complete game from the standard starting position against the calibrated AI.
- **`REQ-CORE-004` (Socratic Blunder Alert & Rewind):** When a player's move drops material or misses a mate beyond the blunder threshold (`Δcp`), the UI MUST trigger a gentle Blunder Alert with tactical arrow(s) and a one-tap `Rewind` action restoring the pre-blunder position.
- **`REQ-CORE-005` (Structured Tactical Facts Extractor):** Every move evaluation MUST compute deterministic tactical facts (`materialBalance`, `hangingSquares`, `attackerDefenderMap`, `capturedValue`, `bestMove`, `cpDelta`, `motif`, `arrows`) passed to the AI Coach.

### 2.2 Curated Academy Etudes (`REQ-ACAD-*`)
- **`REQ-ACAD-001` (5 Starter Etudes):** The application MUST provide 5 curated interactive scenarios (*Free Lunch*, *Count Before You Bite*, *Save Your Queen*, *Back-Rank Rescue*, *Your First Fork*) with clear beginner objectives.
- **`REQ-ACAD-002` (Guided Verification & Hints):** Each etude MUST validate the player's move against the pedagogical goal, celebrate tactical success, explain why traps fail, and offer a `Hint` button drawing visual arrows.
- **`REQ-ACAD-003` (Completion & Retry):** Players MUST be able to retry any etude or advance sequentially through the 5-etude pack.

### 2.3 Beginner Visual Aids (`REQ-VIS-*`)
- **`REQ-VIS-001` (Piece Point Values & Material Bar):** Pieces MUST display optional point badges (`P=1, N=3, B=3, R=5, Q=9`) and a live top-bar Material Balance indicator (`You +N` / `Even` / `Coach +N`).
- **`REQ-VIS-002` (Hanging-Piece Danger Halos):** Undefended attacked pieces (both player and opponent) MUST be highlighted with a high-contrast danger halo when enabled.
- **`REQ-VIS-003` (Coach SVG Tactical Arrows):** An SVG overlay aligned to board coordinates MUST render directional arrows color-coded for safe captures/best moves, AI plans, and blunder threats.
- **`REQ-VIS-004` (Attacker vs. Defender Inspection Pill):** Tapping a contested or threatened square MUST display the exact attacker count vs. defender count and net trade outcome.
- **`REQ-VIS-005` (1-Tap Assist Pack Toggles):** All beginner visual aids MUST default to ON and be individually toggleable from a single Visual Aids popover that dismisses on click-outside and `Escape`.
- **`REQ-VIS-006` (Captured Pieces Strip & Last-Move Square Highlights):** The HUD bar MUST render captured opponent piece glyphs alongside the Material Balance bar, and the board MUST highlight the previous move's `from` and `to` squares.

### 2.4 Open-Mind AI Coach (`REQ-COACH-*`)
- **`REQ-COACH-001` (Grounded Neuro-Symbolic Narration):** Natural-language commentary MUST be generated by Gemini Flash via FastAPI `/api/coach/comment` strictly grounded in the engine's tactical facts — zero hallucinated squares or illegal moves.
- **`REQ-COACH-002` (Selective Triggers for Token Efficiency):** The coach MUST speak on every AI move, and on player moves ONLY for blunders, missed high-value captures, strong tactical moves, or explicit user requests (`Hint`, `Why?`, `Simpler`).
- **`REQ-COACH-003` (Bilingual Parity — `EN` / `UK`):** Switching between English (`EN`) and Ukrainian (`UK`) MUST render both UI chrome and AI Coach commentary strictly in the selected language with zero unsolicited translation.
- **`REQ-COACH-004` (Switchable Personas):** Users MUST be able to switch live between *Patient Academy Coach* (default) and *Witty Park Hustler* personas.
- **`REQ-COACH-005` (Deterministic Offline Fallback):** If Gemini API is disabled, offline, or rate-limited, the backend MUST return grounded template commentary seamlessly without UI errors or stalls.
- **`REQ-COACH-006` (Live vs. Post-Game Debrief Toggle & Missed Opportunity Alerts):** In Street Sparring, players MUST be able to toggle between `Live` commentary and silent `Debrief` mode (deferring move-by-move coaching notes to the post-game scorecard), and receive Socratic *Missed Opportunity* prompts when playing passive moves while stronger tactics exist.

### 2.5 Post-Game 5D Skill Scoring (`REQ-SCORE-*`)
- **`REQ-SCORE-001` (Deterministic 5D Scorecard):** Upon finishing a game, the client MUST compute 0–100 scores across *Material Discipline*, *Tactical Vision*, *Calculation Depth*, *King Safety & Defense*, and *Tempo & Initiative* from Stockfish/game telemetry.
- **`REQ-SCORE-002` (Highlight Reel):** The post-game view MUST surface 1 *Best Move* and 1 *Biggest Turning Point* from the match.
- **`REQ-SCORE-003` (Profile Persistence):** Completed game summaries and 5D scores MUST persist to the player's profile via the storage port.

### 2.6 Feedback Loop & Admin Dashboard (`REQ-FDBK-*`)
- **`REQ-FDBK-001` (In-Move Micro-Feedback):** Every coach comment card MUST include one-tap reaction chips (`Helpful`, `Simpler`, `Show arrows`, `Challenge me harder`, `Confusing`) logged with the board `fen`, `moveSan`, `persona`, and `lang`.
- **`REQ-FDBK-002` (5-Second Post-Game Pulse):** The post-game screen MUST present a 3-choice pulse (*Too easy* / *Just right* / *Brain fried*) plus optional 1-line note saved to storage.
- **`REQ-FDBK-003` (Admin Feedback Dashboard):** Users whose email matches `ADMIN_EMAILS` MUST be able to view aggregated pulse distributions, reaction counts, and filterable per-move feedback transcripts (`All`, `Confusing`, `Pulses`).

### 2.7 UX, Accessibility, Routing & Prototype (`REQ-UX-*`)
- **`REQ-UX-001` (Mobile Landscape-Only + Desktop Split):** Mobile viewports (`<= 900px`) MUST enforce landscape orientation with a full-screen portrait rotate-device guard overlay and PWA `orientation: "landscape"`; Desktop/Tablet uses the same side-by-side split (Board left, Coach right) fitting `568×320` without horizontal or vertical page scrollbars.
- **`REQ-UX-002` (Semantic HTML & WAI-ARIA):** Interactive controls MUST use `<button>`, `<input>`, `<dialog>` / `role="dialog"`, accessible `aria-label`s, `aria-pressed`/`aria-expanded`, and `role="status"` toast notifications (`RULE-A11Y`, `RULE-TOAST`), passing `eslint-plugin-jsx-a11y` strict mode.
- **`REQ-UX-003` (BEM Anchor Registry & Deep-Link Routes):** Structural landmark IDs MUST be centralized in `src/shared/anchors.ts` (BEM format) and URL paths/query params in `src/shared/routes.ts` supporting cold-load and browser history (`RULE-BEM-ID`, `RULE-ROUTING`).
- **`REQ-UX-004` (Overlay Dismissal):** All popovers/modals MUST close on click-outside and `Escape` (`RULE-OVERLAY-DISMISS`).
- **`REQ-UX-005` (Tactile Web Audio):** Move, capture, blunder alert, and etude-solved events MUST play crisp synthesized Web Audio feedback (muteable).
- **`REQ-UX-006` (Clickable UI/UX Prototype):** A standalone interactive HTML/CSS/JS prototype (`docs/prototype/index.html`) MUST validate the mobile-landscape viewport constraints (`568×320`, `667×375`, `844×390`, `390×844` portrait guard, `1024×768`, `1180×700` desktop) and core user flows prior to production scaffolding.
- **`REQ-UX-007` (In-App Navigation Menu, Etude Progress & Toast Dismissal):** Coach's Corner MUST expose an account menu popover (`5D Scorecard`, `Admin Feedback` if authorized, `Sign Out`), an etude completion counter (`0/5`..`5/5`) with inline `Next Etude →` CTA on solve, and a manual dismiss button (`✕`) on `role="status"` toasts.

### 2.8 Architecture, Infrastructure & Quality (`REQ-ARCH-*`, `REQ-INFRA-*`, `REQ-QA-*`, `REQ-DIAG-*`)
- **`REQ-ARCH-001` (Hexagonal Clean Architecture):** Backend and frontend MUST separate Domain, Ports, Adapters, and Presentation layers (`RULE-SRS`).
- **`REQ-ARCH-002` (Offline Local Adapters):** `AUTH_PROVIDER=dev`, `STORAGE_PROVIDER=memory`, and `COACH_PROVIDER=deterministic` MUST enable 100% offline local runs on `127.0.0.1` and deterministic Playwright E2E tests.
- **`REQ-INFRA-001` (Single Cloud Run Monolith):** Production MUST package FastAPI + built React PWA into one container deployed to Cloud Run (`europe-west1`, Tier-1 Always-Free, scale-to-zero).
- **`REQ-INFRA-002` (Upfront Google Sign-In & Firestore):** Production MUST authenticate users via Firebase Auth (Google Sign-In) and persist user profiles, games, pulses, and feedback events in Cloud Firestore Native Mode.
- **`REQ-INFRA-003` (Secret Hygiene & Loopback Default):** Zero committed secrets (`RULE-SEC`); local server binds `127.0.0.1` by default (`0.0.0.0` only inside container runtime).
- **`REQ-QA-001` (Backend & Frontend Static Gates):** 100% Python type annotations, PEP-8 `<= 100` chars, zero `eslint-plugin-jsx-a11y` errors, and 100% passing unit tests before every commit.
- **`REQ-QA-002` (Multi-Viewport Playwright Audit):** Automated Playwright E2E MUST verify `scrollWidth <= clientWidth` and zero out-of-bounds visible elements across portrait guard (`320×568`, `375×667`, `390×844`) and landscape/desktop (`568×320`, `667×375`, `844×390`, `1024×768`, `1280×800`).
- **`REQ-DIAG-001` (Diagnostic Observability):** `/api/health` and server logs MUST expose Python executable/version, OS platform, active adapters, dependency status, workspace path, structured timestamped logs, and full tracebacks on failures (`RULE-DIAG`).

### 2.9 Deterministic Scoring & Calibration Formulas

#### Beginner Move Calibrator (`REQ-CORE-002`)
| Level | Stockfish Skill Level | Search Depth | MultiPV | Move Selection Policy |
| --- | :---: | :---: | :---: | --- |
| `Lv1` (Absolute Beginner) | `0` | `4` | `4` | Weighted sample (`40% / 30% / 20% / 10%`) across MultiPV 1..4, filtering out self-mate-in-1 blunders |
| `Lv2` (Casual) | `3` | `6` | `3` | Weighted sample (`55% / 30% / 15%`) across MultiPV 1..3 |
| `Lv3` (Street Ready) | `6` | `8` | `2` | Weighted sample (`80% / 20%`) across MultiPV 1..2 |

#### Selective Coach Trigger Thresholds (`REQ-COACH-002`, `REQ-COACH-006`)
- **Blunder Alert:** `cpDelta <= -200` OR leaving a piece worth `>= 3` points undefended & attacked OR allowing opponent mate-in-1.
- **Missed Opportunity:** `cpDelta > -100` (move itself is safe), while best available capture/tactic had `bestMoveCp - playedMoveCp >= 250`.
- **Brilliancy Praise:** `capturedNet >= 3` OR delivering checkmate / winning fork (`>= 2` higher-value targets).

#### 5D Skill Scorecard Formulas (`0–100` clamped, `REQ-SCORE-001`)
- **Material Discipline:** `clamp(100 - 18 * blunders_not_rewound - 6 * blunders_rewound + 4 * safe_captures, 0, 100)`
- **Tactical Vision:** `65` if `tactics_found + tactics_missed == 0`, else `clamp(round(100 * tactics_found / (tactics_found + tactics_missed)), 20, 100)`
- **Calculation Depth:** `clamp(50 + 10 * multi_step_sequences_solved - 10 * two_move_traps_fell_into, 0, 100)`
- **King Safety & Defense:** `clamp(80 + (15 if castled_before_move_12 else 0) - 25 * back_rank_or_mate_blunders - 10 * king_exposure_warnings, 0, 100)`
- **Tempo & Initiative:** `clamp(60 + 5 * developing_or_forcing_moves - 8 * passive_repeated_piece_moves, 0, 100)`

---

### 2.10 `v0.2.0` MVP 1 Functional & Non-Functional Requirements

See [ARCHITECTURE_REVIEW_AND_PLAN.md](docs/MVP%201/ARCHITECTURE_REVIEW_AND_PLAN.md) for full schemas, Firestore indexes, and quantitative decision matrices.

#### User Hardening, Auth & Game Telemetry (`REQ-USER-*`, `REQ-GAME-*`)
- **`REQ-USER-001` (Profile & Settings Mutation):** `PATCH /api/me` MUST allow updating `preferredLang`, `preferredPersona`, `activePhaseId`, `activeModuleId`, and `settings` (`timezone` IANA string, `restDays` 1–2 ints `0..6`, `dailyGoalMin`, `fatigueCapMin`), while rejecting any client-supplied `role` or `isAdmin` field.
- **`REQ-USER-002` (Read-Path Auth Optimization & RBAC):** Read-only endpoints MUST NOT invoke `upsert_user` writes; `users/{uid}` is created/updated only on first sign-in or explicit mutations. Admin authorization derives from `ADMIN_EMAILS` / Firebase Custom Claims and mirrors read-only `role` (`user | admin`) onto `users/{uid}`.
- **`REQ-GAME-001` (Extended Game & Self-Review Contract):** `games` MUST support `mode` (`sparring | etude | rapid_training | sandbox`), `moduleId`, unified calibrator `level` (`1..8`), `timeControl`, `result`, `movesCount`, `resignedAtMove`, `minClockRemainingSec`, `voidDisconnect`, and `selfReview` (`unassistedNotes`, `turningPoints`, `move12Imbalances`, `wordCount`, `variationCount`, `completedBeforeEngine`). `POST /api/games/session` MUST issue server-side `gameId` early so in-move reactions and pulses bind cleanly.

#### Curriculum Engine & Phases 1–2 (`REQ-CURR-*`)
- **`REQ-CURR-001` (Bilingual 6-Phase Catalog & Canonical 5D Schema):** Immutable curriculum definitions (6 phases, 174 module specs, Phase 1–2 lessons & exercises, 32 badges) MUST live in versioned static JSON bundles (`0` Firestore catalog reads) with `{ en, uk }` localized text (`RULE-LANG`), canonical 5D `skillWeights` summing to `1.0`, `LESSON_EXAM` mode support, and CI FEN/UCI legality verification.
- **`REQ-CURR-002` (Playable Phase 1 & Phase 2 Curriculum):** `v0.2.0` MUST ship all 24 Phase 1 Mini-Games (Dual-Rule Engine: `8×8` Stockfish `Lv 1–6` + lightweight TS engine for `6×6`, half-board, kingless pawn, and Rook gem-maze drills) and all 24 Phase 2 Steps Method modules (CC0 Lichess Guided puzzles + Unlabeled Mix Diagnostics with hints disabled and timers enforced).
- **`REQ-CURR-003` (Idempotent Session Evaluation & Mistake Vault):** `POST /api/curriculum/sessions` MUST evaluate module runs idempotently (`sessionId`), apply the 100-point / `0–3★` rubric (`3★ >= 90`, `2★ 75–89`, `1★ 60–74`), update `user_module_progress`, unlock subsequent modules/gates, and persist `user_exercise_states` **only** for missed, slow, or Mistake-Vault-flagged exercises.

#### Gamification, Streaks & 32 Badges (`REQ-GAM-*`)
- **`REQ-GAM-001` (Forgiveness-First Streak Engine `STRK-01..08`):** `user_streak_states` MUST evaluate daily qualification (`>= 1` Lesson/Module **OR** `>= 10` calibrated puzzles at `>= 70%`) using a `03:59` local timezone cutoff, rolling 14-day shields (1 per 7 days, max 2), 1–2 user rest days, milestone-floor soft resets (`0, 7, 14, 30, 60`) with 5/7-day Rebound Week recovery, 50/30/20 rolling active-minute cadence (with Phase 1 novice grace), and 60/90-min daily fatigue caps (exempting Woodpecker Cycle 6/7 sprints).
- **`REQ-GAM-002` (32-Badge Telemetry Evaluator):** `user_achievements` MUST track incremental progress and unlocks for all 32 accredited badges (`ACH-PH-01..08`, `ACH-CG-01..08`, `ACH-PR-01..08`, `ACH-ST-01..08`), enforcing anti-gaming rules (`ACH-PR-02`: `completedBeforeEngine` + `>= 200` words or `>= 3` variations) and emitting newly unlocked badges for `role="status"` toast celebration.

#### Admin Scalability & Curriculum UX (`REQ-ADMIN-*`, `REQ-UX-008`)
- **`REQ-ADMIN-001` (Bounded Admin Feedback Pagination):** `GET /api/admin/feedback` MUST replace full-collection scans with cursor/date-bounded queries (`limit`, `cursor`, `fromDate`) backed by `system_counters/admin_feedback` atomic aggregate counters.
- **`REQ-UX-008` (Roadmap, Learning Arena & Badge Cabinet UX):** Centralize `/roadmap`, `/learn/:moduleId`, and `/profile/badges` in `routes.ts` and BEM landmarks in `anchors.ts`, fitting `568×320` landscape with zero horizontal/vertical overflow and `eslint-plugin-jsx-a11y` strict compliance.

#### Non-Functional Requirements (`REQ-NFR-*`)
- **`REQ-NFR-001` (Always-Free Firestore Cost Ceiling):** Steady-state curriculum browsing MUST incur `0` Firestore catalog reads, and completed sessions MUST batch user-state writes (`<= 5` Firestore writes per session).
- **`REQ-NFR-002` (Bilingual & Accessibility Parity):** 100% `EN`/`UK` UI and curriculum copy parity, click-outside/`Escape` dismissal, and 9-viewport Playwright bounding-box verification.
- **`REQ-NFR-003` (Zero-Cloud Storage & CI Integrity):** 100% behavioral parity between `InMemoryStorageAdapter` and `FirestoreStorageAdapter`; CI seed checks validate all FENs and UCI solution trees.
- **`REQ-NFR-004` (Content IP Compliance):** Zero verbatim copyrighted book text or proprietary puzzles; all puzzle pools sourced from CC0 Lichess / public-domain games + original JodaChess prose.
- **`REQ-NFR-005` (Backwards Compatibility):** Existing `v0.1.15` Firestore `users`, `games`, `feedback_events`, and `pulses` documents MUST deserialize cleanly with safe defaults.

---

## 3. Requirements-to-WBS Traceability Matrix

| Requirement Group | Epic / Feature / Story IDs | Verification Method |
| --- | --- | --- |
| `REQ-UX-006`, Governance Baseline | `#1` / `#2` / `#3`, `#4` | Prototype `node --check`, HTML A11y check, doc audit |
| `REQ-ARCH-*`, `REQ-DIAG-001`, `REQ-UX-001..004` | `#1` / `#5` / `#6`, `#7` | `pytest`, `quality_check.py`, `eslint-plugin-jsx-a11y`, Playwright layout audit |
| `REQ-CORE-*`, `REQ-ACAD-*`, `REQ-VIS-*`, `REQ-UX-005` | `#8` / `#9`, `#12` / `#10`, `#11`, `#13`, `#14` | Vitest engine/calibrator tests + 5-viewport Playwright E2E |
| `REQ-COACH-*`, `REQ-SCORE-*`, `REQ-FDBK-*` | `#15` / `#16`, `#19` / `#17`, `#18`, `#20`, `#21` | Pytest coach/feedback/auth tests + Playwright E2E |
| `REQ-INFRA-*`, `REQ-QA-*` | `#22` / `#23` / `#24`, `#25` | Docker build + Cloud Run `europe-west1` smoke + E2E |
| `REQ-USER-*`, `REQ-GAME-001`, `REQ-ADMIN-001`, `REQ-NFR-001/005` | `#27` / `#28`, `#31` / `#29`, `#30`, `#32` | Pytest parity/compat tests, Firestore index manifest, Playwright Admin pagination E2E |
| `REQ-CURR-*`, `REQ-UX-008`, `REQ-NFR-001..004` | `#33` / `#34`, `#37` / `#35`, `#36`, `#38`, `#39`, `#40` | Seed FEN/UCI validator, Vitest Dual-Rule engine, pytest session API, 9-viewport Playwright E2E |
| `REQ-GAM-*`, `REQ-UX-008`, `REQ-NFR-001..003` | `#41` / `#42`, `#45` / `#43`, `#44`, `#46` | Pytest TZ/shield/badge boundary suite, Vitest + `jsx-a11y`, 9-viewport Playwright E2E |

---

## 4. Revision History

| Version | Date | Author | Summary |
| --- | --- | --- | --- |
| `0.1.0` | 2026-11-29 | Eugene + Antigravity | Initial approved POC baseline from `/grill-me` + clickable landscape UI/UX prototype requirements (`docs/prototype/index.html`). |
| `0.1.1` | 2026-11-29 | Eugene + Antigravity | Audit refinement: added `REQ-VIS-006`, `REQ-COACH-006`, `REQ-UX-007`, `REQ-FDBK-001` (`Harder` chip + FEN), Section 2.9 exact calibrator/5D formulas, and Appendix A canonical chess-legal etude FENs. |
| `0.1.2` | 2026-11-29 | Eugene + Antigravity | Story `#6`: Scaffolded typed FastAPI hexagonal backend (`backend/src/jodachess/`), `AuthPort`/`StoragePort`/`CoachPort`, offline local adapters (`DevAuthAdapter`, `InMemoryStorageAdapter`, `DeterministicCoachAdapter`), `/api/health` runtime & dependency diagnostics, and `scripts/quality_check.py`. |
| `0.1.3` | 2026-11-29 | Eugene + Antigravity | Story `#7`: Scaffolded React/TypeScript/Tailwind CSS v4 landscape-only PWA (`frontend/`), centralized BEM anchors (`anchors.ts`), view-scoped deep-link router (`routes.ts`), mobile portrait guard (`<= 900px`), accessible popovers & `role="status"` toasts, `eslint-plugin-jsx-a11y` strict mode, Vitest, and multi-viewport Playwright E2E suite. |
| `0.1.4` | 2026-11-29 | Eugene + Antigravity | Story `#10`: Integrated `chess.js` + Stockfish 19 `lite-single` WASM Web Worker (`frontend/src/engine/stockfishWorker.ts`), UCI parser (`uciParser.ts`), deterministic tactical facts & SEE analyzer (`tacticalFacts.ts`), COOP/COEP-free asset sync (`sync-stockfish.mjs`), live Material Balance & A/D pill wiring, and Vitest + Playwright WASM worker tests. |
| `0.1.5` | 2026-11-29 | Eugene + Antigravity | Story `#11`: Implemented 3-level beginner move calibrator (`Lv1`–`Lv3` weighted MultiPV sampling + `Lv1` self-mate-in-1 filter) and Socratic blunder takeback (`frontend/src/domain/calibrator.ts`, `frontend/src/state/gameStore.ts`), live Street Sparring loop, 1-tap `Rewind` + `Keep Move` alert card (`#coach-corner__blunder-alert`), EN/UK copy, and Vitest + Playwright E2E coverage. |
| `0.1.6` | 2026-11-29 | Eugene + Antigravity | Story `#13`: Built modular Landscape Board UI (`ChessBoard.tsx`, `BoardArrowsOverlay.tsx`, `ArenaHudBar.tsx`, `boardGeometry.ts`) with piece value badges (`1/3/3/5/9`), pulsing danger halos for both player and opponent hanging pieces, multi-color SVG tactical & inspection arrows (`#play-arena__arrows`), scenario-relative captured pieces strip (`#play-arena__captured-strip`), trade-outcome A/D inspection pill with 1-tap & `Escape` dismissal, and Vitest + 5-viewport Playwright E2E audit. |
| `0.1.7` | 2026-11-29 | Eugene + Antigravity | Story `#14`: Implemented 5 Curated Academy Taste-Test Etudes (`frontend/src/domain/etudes.ts`), Web Audio synthesizer (`frontend/src/audio/soundFx.ts`), interactive etude move evaluation & trap/solve feedback cards (`#coach-corner__etude-bar`, `#coach-corner__etude-result`), `0/5`..`5/5` progression with `Retry Etude` / `Next Etude →` / `Rewind`, EN/UK persona copy, Visual Aids mute toggle wiring, and Vitest + Playwright E2E verification. |
| `0.1.8` | 2026-11-29 | Eugene + Antigravity | Story `#17`: Implemented neuro-symbolic coach policy (`backend/src/jodachess/domain/coach_policy.py`), grounded Gemini Flash proxy (`backend/src/jodachess/adapters/gemini_coach.py` via `x-goog-api-key`), selective trigger gating (`routine` player move skipping vs. blunder/missed/brilliant/explicit triggers), strict square-grounding & EN/UK parity validation, resilient fallback (`missing_api_key`, `rate_limited`, `timeout`, `upstream_error`, `invalid_response`, `grounding_violation`, `language_mismatch`), DI wiring (`COACH_PROVIDER=gemini`), and pytest suite (`test_coach_proxy.py`). |
| `0.1.9` | 2026-11-30 | Eugene + Antigravity | Story `#18`: Built modular `CoachCorner.tsx` UI with live `EN`/`UK` and `Academy`/`Hustler` switching + re-narration, `Live`/`Debrief` coaching mode toggle (`REQ-COACH-006`), grounded `/api/coach/comment` wiring for AI moves, selective player triggers (`missed`, `brilliant`), blunder alerts, `Hint` and `Why?`, plus 5 micro-feedback reaction chips (`Helpful`, `Simpler`, `Show arrows`, `Harder`, `Confusing`) persisted via `/api/feedback/reaction` (`REQ-FDBK-001`) with `role="status"` toasts, Vitest suite (`CoachCorner.test.tsx`), and full-stack Playwright E2E (`coach-corner.spec.ts`). |
| `0.1.10` | 2026-11-30 | Eugene + Antigravity | Story `#20`: Implemented deterministic Post-Game 5D Skill Scorecard extractor (`frontend/src/domain/scorecard5d.ts`) implementing SRS Section 2.9 formulas (`REQ-SCORE-001`), Best Move & Biggest Turning Point highlight reel (`REQ-SCORE-002`), SVG 5-axis radar (`RadarChart5D.tsx`), Debrief Coach Recap, live `POST /api/games` + `GET /api/games` + `latestScores5d` profile persistence (`REQ-SCORE-003`), live `POST /api/feedback/pulse` 5-second difficulty pulse (`REQ-FDBK-002`), Vitest suites (`scorecard5d.test.ts`, `ScorecardViewShell.test.tsx`), and 5-viewport Playwright E2E (`scorecard-pulse.spec.ts`). |
| `0.1.11` | 2026-11-30 | Eugene + Antigravity | Story `#21`: Built Admin Feedback & Game Transcript Review Dashboard (`REQ-FDBK-003`) extending `GET /api/admin/feedback` with full `reactionCounts`, `pulseDistribution`, `userEmail` attribution, and `games` PGN/5D transcripts (`backend/src/jodachess/domain/models.py`, `adapters/memory_storage.py`), adding pure analytics helpers (`frontend/src/domain/adminAnalytics.ts`), upgrading `AdminFeedbackShell.tsx` with KPI cards, Pulse Distribution & Reaction Breakdown bars, filterable feedback feed (`All`/`Confusing`/`Pulses` + per-game filter), PGN Game Transcript Review panel with `Copy FEN`/`Copy PGN` and `5D Scorecard →` deep-linking, bilingual `EN`/`UK` parity, strict `403 Forbidden` access guard (`AdminForbiddenError`), pytest, Vitest (`adminAnalytics.test.ts`, `AdminFeedbackShell.test.tsx`), and 5-viewport Playwright E2E (`admin-feedback-dashboard.spec.ts`). |
| `0.1.12` | 2026-12-01 | Eugene + Antigravity | Story `#24`: Wired production Firebase Auth (Google Sign-In) and Cloud Firestore Native Mode persistence adapters (`REQ-INFRA-002`, `REQ-INFRA-003`): added `FirebaseAuthAdapter`/`FirebaseAdminTokenVerifier` (`backend/src/jodachess/adapters/firebase_auth.py`), `FirestoreStorageAdapter` (`backend/src/jodachess/adapters/firestore_storage.py`), shared domain analytics (`backend/src/jodachess/domain/feedback_analytics.py`), public `GET /api/auth/config` endpoint, SPA `AuthPort`/`RuntimeAuthAdapter`/`FirebaseAuthClient`/`DevAuthClient` (`frontend/src/ports/authPort.ts`, `frontend/src/adapters/firebaseAuthAdapter.ts`), upfront `SignInView.tsx` Google Sign-In gate with bearer-token wiring in `HttpApiAdapter`, mocked pytest (`test_firebase_and_firestore.py`), Vitest (`firebaseAuthAdapter.test.ts`, `SignInView.test.tsx`), and 5-viewport Playwright E2E (`auth-signin-gate.spec.ts`) with zero committed credentials. |
| `0.1.13` | 2026-12-01 | Eugene + Antigravity | Story `#25`: Containerized the single-container Cloud Run monolith (`Dockerfile` multi-stage Node 22 + Python 3.12 non-root runtime, `.dockerignore`), added Cloud Run `$PORT` fallback (`backend/src/jodachess/config.py`) and explicit WASM/webmanifest MIME & `Cache-Control` SPA headers (`backend/src/jodachess/presentation/app.py`), created repeatable `europe-west1` deploy script (`scripts/deploy_cloud_run.sh` with `--min-instances=0`, `--max-instances=3`, Secret Manager mount, `--dry-run`, and smoke checks) and operator runbook (`docs/DEPLOY.md` with `$1`/`$5` budget alerts), and verified full production-build Playwright E2E + 9-viewport layout audit (`frontend/e2e/production-monolith.spec.ts`, `backend/tests/test_container_and_deploy.py`) (`REQ-INFRA-001`, `REQ-QA-002`). |
| `0.1.14` | 2026-12-01 | Eugene + Antigravity | Bugfix `#26`: Deduplicated `@firebase/app`, `@firebase/auth`, `@firebase/component`, and `@firebase/util` in `frontend/vite.config.ts` (`resolve.dedupe`) to eliminate split `@firebase/app` component registries (`Component auth has not been registered yet`), hardened `FirebaseAuthClient` & `RuntimeAuthAdapter` with timeout + error recovery (`initError` in `AuthState`) so `SignInView` never stalls on `Restoring your Google session…`, gated `/api/me` on `authInitialized` in `App.tsx` to eliminate spurious cold-load `401` errors, and added regression unit tests (`REQ-INFRA-002`, `REQ-DIAG-001`). |
| `0.1.15` | 2026-12-01 | Eugene + Antigravity | Switched default Gemini coach model from retired `gemini-2.5-flash` (`HTTP 404`) to pinned `gemini-3.5-flash-lite` across backend config (`config.py`, `gemini_coach.py`), `.env.example`, `scripts/deploy_cloud_run.sh`, `docs/DEPLOY.md`, and live Cloud Run `jodachess-poc` (`REQ-COACH-001`, `REQ-INFRA-001`). |
| `0.1.15` *(v0.2.0 Spec)* | 2026-12-05 | Eugene + Antigravity | Reviewed [jodachess_next_phase_db_architecture_handoff.md](docs/MVP%201/jodachess_next_phase_db_architecture_handoff.md) and all 8 curriculum spreadsheet tabs; authored [ARCHITECTURE_REVIEW_AND_PLAN.md](docs/MVP%201/ARCHITECTURE_REVIEW_AND_PLAN.md); ratified `v0.2.0` (MVP 1) requirements (`REQ-USER-*`, `REQ-GAME-001`, `REQ-CURR-*`, `REQ-GAM-*`, `REQ-ADMIN-001`, `REQ-UX-008`, `REQ-NFR-001..005`), `v0.3.0` Phase D scope, and GitHub Milestone `v0.2.0` (`#27`–`#46`). |
| `0.2.0` | 2026-12-05 | Eugene + Antigravity | Story `#29`: Authored `v0.2.0` Database Design ([docs/MVP 1/DB_DESIGN.md](docs/MVP%201/DB_DESIGN.md)) and updated [ARCHITECTURE.md](ARCHITECTURE.md) for the 8 user-state Firestore collections + `system_counters` + Static JSON Catalog v1 topology; created [firestore.indexes.json](firestore.indexes.json) defining all 6 composite indexes; implemented typed Pydantic contract specs (`backend/src/jodachess/domain/catalog_schemas.py`), deterministic schema exporter (`scripts/export_catalog_schemas.py`), 6 draft-2020-12 JSON Schemas (`backend/src/jodachess/catalog/schemas/*.schema.json`), and contract tests (`backend/tests/test_v020_contracts.py`) (`REQ-USER-001`, `REQ-CURR-001`, `REQ-NFR-001`, `REQ-NFR-003`, `REQ-NFR-005`). |
| `0.2.1` | 2026-12-05 | Eugene + Antigravity | Story `#30`: Eliminated unconditional `upsert_user` writes on read-only endpoints (`_verify_auth_user` + `get_user` read-path hydration writing `users/{uid}` only on first sign-in or explicit mutations), wired Firebase custom-claims RBAC + read-only `role` mirror, implemented validated `PATCH /api/me` (`preferredLang`, `preferredPersona`, `activePhaseId`, `activeModuleId`, nested `settings` with IANA `timezone` and 1–2 `restDays`, strictly rejecting `role`/`isAdmin`), added server-issued `POST /api/games/session`, extended `GameCreateRequest`/`GameRecord`/`AdminGameTranscript` with `sandbox`/`rapid_training` modes, unified `level` `1..8`, `moduleId`, `timeControl`, `result`, `movesCount`, `resignedAtMove`, `minClockRemainingSec`, `voidDisconnect`, and `SelfReviewPayload`, and verified 100% `InMemoryStorageAdapter`/`FirestoreStorageAdapter` parity and `v0.1.15` doc backward-compatibility (`REQ-USER-001`, `REQ-USER-002`, `REQ-GAME-001`, `REQ-NFR-001`, `REQ-NFR-005`). |
| `0.2.2` | 2026-12-05 | Eugene + Antigravity | Story `#32` *(completes Feature `#31` & Epic `#27` Phase A)*: Paginated `GET /api/admin/feedback` with `limit` (default `25`, max `100`), opaque URL-safe base64 `cursor`/`nextCursor`, and `fromDate` (`YYYY-MM-DD` / UTC ISO-8601) bounds (`backend/src/jodachess/domain/models.py`, `domain/feedback_analytics.py`, `ports/storage.py`, `adapters/memory_storage.py`, `adapters/firestore_storage.py`, `presentation/app.py`), replaced full-collection Firestore `.stream()` scans with indexed composite queries (`firestore.indexes.json` #4–#6) + atomic `firestore.Increment(1)` counters in `system_counters/admin_feedback` (`totalEvents`, `reactionCounts`, `pulseDistribution`, `totalGames`) with one-time lazy backfill on legacy DBs, preserved 100% `InMemoryStorageAdapter` parity and `403` admin RBAC guard, and added view-scoped `fromDate`/`limit` deep-link routing (`routes.ts`, `anchors.ts`) plus bilingual EN/UK cursor pagination controls (`AdminFeedbackShell.tsx`), verified via `pytest`, Vitest, ESLint (`jsx-a11y` strict), and 5-viewport Playwright E2E (`REQ-ADMIN-001`, `REQ-NFR-001`, `REQ-NFR-003`). |
| `0.2.3` | 2026-12-05 | Eugene + Antigravity | Story `#35`: Implemented curriculum domain models (`CurriculumPhase`, `Module`, `LessonBlock`, `ExerciseItem`, `UserModuleProgress`, `UserExerciseState`, `CurriculumSessionCreateRequest`, `CurriculumSessionResponse`, `MistakeVaultResponse`), immutable `StaticJsonCatalogAdapter` (`CatalogPort`) with cross-file referential integrity & deterministic `X-Catalog-ETag` (`0` Firestore catalog reads), deterministic progression/scoring engine (`domain/progression_gate.py`: 100-pt / `0–3★` rubric, all 6 `GateRule` types including `consecutive_clears` & `diagnostic_accuracy` zero-hint enforcement, Mistake Vault write-gating + spaced-repetition graduation, and `sessionId` idempotency replay with `0` duplicate writes), `StoragePort` curriculum methods with 100% `InMemoryStorageAdapter` & `FirestoreStorageAdapter` parity (Composite Indexes #2–#3), and REST endpoints `GET /api/curriculum/phases`, `GET /api/curriculum/modules/{moduleId}`, `GET /api/curriculum/mistake-vault`, and `POST /api/curriculum/sessions`, verified via `pytest` (`test_curriculum_api.py`) and `scripts/quality_check.py` (`REQ-CURR-001`, `REQ-CURR-003`, `REQ-NFR-001`, `REQ-NFR-003`). |
| `0.2.4` | 2026-12-05 | Eugene + Antigravity | Story `#36` *(completes Feature `#34`)*: Built validated CC0 Lichess & original seed/validation pipeline (`scripts/seed_curriculum.py`, `backend/src/jodachess/domain/catalog_validator.py`) and generated all 6 versioned static JSON bundles under `backend/src/jodachess/catalog/v1/` (`phases.json` 6 phases, `modules.json` 174 canonical 5D modules = 48 `v0.2.0` + 126 `v0.3.0`, `lessons_p1_p2.json` 48 bilingual EN/UK concept cards with verified UCI micro-checks, `exercises_p1.json` 24 Dual-Rule Mini-Games = 14 `standard_8x8` + 10 variant drills, `exercises_p2.json` 104 verified Steps Method guided & unlabeled diagnostic puzzles in ratings `750–1250` with optional `--lichess-csv` CC0 ingestion, and `badges.json` 32 accredited EN/UK badges), cross-verified against both pure-Python FIDE legality rules and Node `chess.js` with zero placeholder/copyright leaks (`backend/tests/test_curriculum_catalog.py`) (`REQ-CURR-001`, `REQ-CURR-002`, `REQ-NFR-002`, `REQ-NFR-003`, `REQ-NFR-004`). |
| `0.2.5` | 2026-12-06 | Eugene + Antigravity | Story `#38`: Registered view-scoped deep-link routes `/roadmap?phase=phase_1..phase_6` and `/learn/:moduleId?tab=lesson|practice` (`frontend/src/shared/routes.ts`) and canonical BEM landmarks (`frontend/src/shared/anchors.ts`) with cold-load, Back/Forward history parity, and safe missing-module recovery; wired `ApiPort`/`HttpApiAdapter` curriculum endpoints (`GET /api/curriculum/phases`, `GET /api/curriculum/modules/{moduleId}`); built pure lesson board & Markdown helpers (`frontend/src/domain/lessonBoard.ts`, `lessonMarkdown.ts`) supporting both standard FIDE and kingless Phase 1 FENs; built mobile-landscape `RoadmapView.tsx` (6 phases, 4 tiers per phase, `0–3★` ratings, gate rules, `Coming in v0.3.0` badges on Phases 3–6, `Escape` dismissal) and `LessonCardRunner.tsx` (bilingual EN/UK Markdown cards, board highlights/SVG arrows, interactive 1-move `microCheck` validation, and Lesson/Practice tabs), verified via `eslint-plugin-jsx-a11y` strict, Vitest, and 9-viewport Playwright E2E audit (`REQ-CURR-002`, `REQ-UX-008`, `REQ-NFR-002`). |
| `0.2.6` | 2026-12-06 | Eugene + Antigravity | Story `#39`: Implemented Phase 1 Mini-Games Dual-Rule Sandbox Engine across all 24 Phase 1 drills (`frontend/src/domain/miniGameEngine.ts`, `frontend/src/domain/calibrator.ts`, `frontend/src/components/ChessBoard.tsx`, `frontend/src/components/BoardArrowsOverlay.tsx`, `frontend/src/components/MiniGameArena.tsx`, `frontend/src/components/LessonCardRunner.tsx`): built lightweight TypeScript variant engine covering kingless 8v8 pawn clashes (`MG-1.1.2`), Queen/2-Rook vs 8 pawns (`MG-1.3.2`, `1.3.3`), Rook Gem Maze with mine path-blocking and BFS hints (`MG-1.1.3`), scripted advancing pawns (`MG-1.1.4`), `6×6` Los Alamos micro-chess (`MG-1.4.1`, `1.4.2`, `1.4.5`), and `4×8` half-boards (`MG-1.4.3`, `1.4.4`); extended `chess.js` + Stockfish MultiPV calibrator to `Lv 1–6` (`600–2200` Elo, unified `Lv 1..8`) including `MG-1.4.6` 30-move Zero-Hang Gauntlet and consecutive-win streak gate tracking; extended `ChessBoard` and `BoardArrowsOverlay` for custom dimensions + gem/mine overlays; wired idempotent `POST /api/curriculum/sessions` (`ApiPort`/`HttpApiAdapter`) with move par/limit enforcement, live timers, `Rewind`, Web Audio feedback, bilingual EN/UK parity, and `role="status"` toasts, verified via Vitest (`miniGameEngine.test.ts`, `MiniGameArena.test.tsx`, `calibrator.test.ts`) and 9-viewport Playwright E2E (`minigame-sandbox.spec.ts`) (`REQ-CURR-002`, `REQ-CURR-003`, `REQ-UX-008`, `REQ-NFR-002`). |

---

## Appendix A — Canonical Curated Academy Etude FENs (`REQ-ACAD-001`)

| Etude | Title | FEN (White to move) | Winning Move(s) | Trap Move(s) | Pedagogical Focus |
| --- | --- | --- | --- | --- | --- |
| `etude-1` | Free Lunch | `6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1` | `Nc4xe5` (`+5`) | — | Spotting undefended opponent pieces |
| `etude-2` | Count Before You Bite | `6k1/5ppp/2p1p3/3r4/6b1/4N3/3Q1PPP/6K1 w - - 0 1` | `Ne3xg4` (`+3`) | `Qd2xd5`, `Ne3xd5` | Counting attackers vs. defenders (`c6`/`e6` guard `d5`) |
| `etude-3` | Save Your Queen | `6k1/5pbp/6p1/8/3Q4/8/5PPP/6K1 w - - 0 1` | `Qd4-e3`, `Qd4-d2`, `Qd4-c4` | `Qd4-f6`, `Qd4-c3` (stays on `g7` diagonal) | Danger halos & rescuing high-value pieces |
| `etude-4` | Back-Rank Rescue | `6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1` | `Re1-e8#` | `Re1-e5` (missed mate) | Recognizing back-rank pawn cages |
| `etude-5` | Your First Fork | `r3k3/5pp1/8/3N4/8/8/5PPP/6K1 w - - 0 1` | `Nd5-c7+` | `Nd5-e7`, `Nd5-f6` | Knight L-shape double attack (King + Rook) |
