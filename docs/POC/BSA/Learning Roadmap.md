# JodaChess: Master Pedagogy & Technical Architecture Handoff

## 1. Project Context & Vision
**JodaChess** is a custom chess learning application designed to house a complete, end-to-end chess curriculum natively inside one unified environment—eliminating external textbooks or context-switching. 

Rather than treating major chess coaching methodologies as competing approaches, JodaChess layers **six established chess pedagogy systems sequentially**. Each stage solves a specific cognitive bottleneck that only emerges after the previous stage is mastered, enforced by automated in-app progression gates.

---

## 2. Sequential 6-Stage Curriculum Progression

**Pipeline Flow:**  
`1. Mini-Games` $\rightarrow$ `2. The Steps Method` $\rightarrow$ `3. Endgame-First` $\rightarrow$ `4. Imbalance-Based Thinking` $\rightarrow$ `5. The Woodpecker Method` $\rightarrow$ `6. Soviet / Yusupov School`

### Table 1: Master Curriculum Overview

| Phase | Pedagogy System | Rating Target (Rapid) | Est. Duration | Core Cognitive Objective | In-App Activity Mode | Weekly Cadence | Exit Gate (Transition Criteria) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Mini-Games** (Constraint-Based) | Unrated – 800 | 2–4 weeks | Eliminate board blindness; master piece movement & basic mates | **Constraint Sandbox** (stripped boards vs. bot) | 20 min/day drills + 2–3 untimed games | Zero 1-move piece hangs in a 30-move game; K+Q and K+R mates in $\le 15$ moves (3x streak) |
| **2** | **The Steps Method** (*Stappenmethode*) | 800 – 1200 | 3–5 months | Conceptual mastery of 1–3 move tactical motifs | **Puzzle Engine:** Guided (labeled) $\rightarrow$ Diagnostic (*Mix* unlabeled) | 3–4 sessions/wk (15–20 puzzles/session) | **$\ge 80\%$** accuracy on unlabeled *Step 3 Mix* exams |
| **3** | **Endgame-First** (Silman / Panchenko) | 1150 – 1350 | 4–6 weeks | Piece coordination, king activation, & advantage conversion | **Theory Cards + Constraint Sandbox** (sparring key positions) | 1–2 modules/wk + engine sparring drills | Win Lucena & draw Philidor **3x in a row** vs. max-strength engine |
| **4** | **Imbalance-Based** (Silman) | 1300 – 1550 | 3–4 months | Long-term middlegame planning in quiet positions | **Interactive Guides + Rapid Game Pause Prompts** (Move 12 tagger) | 2 modules/wk + Move-12 imbalance tagging | Pass Part 5 diagnostic tests + articulate clear positional plans in post-game self-review |
| **5** | **The Woodpecker Method** | 1500 – 1750 | 2.5–3 months | Subconscious System-1 pattern recognition & calculation speed | **Puzzle Engine (Timed Sprint):** Fixed 600–800 puzzle deck across 7 cycles | 30–45 min/day timed tactical blocks | **$\ge 85\%$** accuracy across the full set solved within **1 single day** (Cycle 6/7) |
| **6** | **Soviet School** (Yusupov Series) | 1700 – 2100+ | 12–18+ months | Deep calculation, prophylaxis, & tournament synthesis | **Annotated Lessons + Strict 60-Min Exam Mode** (12 puzzles, 24 pts) | 1 chapter/wk (2 study sessions + 60-min exam) | Score **17–24 pts** per chapter exam ($13–16$ triggers 21-day re-test; $\le 12$ resets chapter) |

---

### Table 2: Granular Sub-Levels & Internal Modules

| Phase | System | Internal Tier / Module | Specific Curriculum Focus | Granular Benchmark / Milestone |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Mini-Games** | **1.1** Pawn & Rook Mechanics | *Pawn Game* (8v8 pawns), Rook mazes | Win Pawn Game from both White & Black sides |
| | | **1.2** Elementary Mates | K+Q vs. K, K+R vs. K | Force mate from any starting square without stalemate |
| | | **1.3** Asymmetric Battles | 1 Queen vs. 8 Pawns; 2 Rooks vs. 8 Pawns | Stop all pawns without losing the Queen/Rooks |
| | | **1.4** Reduced-Board Play | 6x6 board games; half-board middlegame tabiyas | Complete full reduced games with zero hung pieces |
| **2** | **Steps Method** | **2.1** Step 1 (Basic / Extra / Mix) | Rules, defending, mate in 1, basic draws | $\ge 80\%$ on Step 1 Mix |
| | | **2.2** Step 2 (Basic / Plus / Mix) | Double attack, pin, discovered attack, removing defender | $\ge 80\%$ on Step 2 Mix |
| | | **2.3** Step 3 (Basic / Plus / Mix) | X-ray, deflection, decoy, *Zugzwang*, basic pawn endings | $\ge 80\%$ on Step 3 Mix |
| | | **2.4** *Optional:* Steps 4–5 | *Zwischenzug*, interference, opening traps, prophylaxis | Deferred or interleaved during Phases 4–5 |
| **3** | **Endgames** | **3.1** Part 1 (Unrated–999) | Basic mates, stalemate traps, rule of the square | Instant visual calculation of pawn races |
| | | **3.2** Part 2 (1000–1199) | Direct/distant opposition, key squares, K+P vs. K | Convert any winning K+P vs. K position automatically |
| | | **3.3** Part 3 (1200–1399) | Lucena & Philidor positions, wrong-colored rook pawn | Execute Lucena bridge & Philidor 3rd-rank defense |
| **4** | **Imbalances** | **4.1** Part 1: Foundations | The 7 Imbalances framework & thinking technique | Identify top 2 imbalances in any position in $< 60\text{s}$ |
| | | **4.2** Part 2: Minor Pieces | Good vs. Bad Bishop, Knight outposts, Bishop pair | Execute strategic trades to leave opponent with bad bishop |
| | | **4.3** Part 3: Pawns & Space | IQP, backward/hanging pawns, space advantage | Play both sides of an IQP structure with clear plans |
| | | **4.4** Part 4–5: Dynamic & Synthesis | Open files, 7th rank, initiative, unguided test positions | Pass Part 5 end-of-book strategic diagnostic tests |
| **5** | **Woodpecker** | **5.1** Cycle 1 (Weeks 1–4) | 600–800 puzzles (accuracy focus, full calculation) | 100% completion with full variation calculation |
| | | **5.2** Cycles 2–4 (Weeks 5–8) | Same set compressed: 14d $\rightarrow$ 7d $\rightarrow$ 3.5d | Maintain $> 80\%$ accuracy while doubling speed each cycle |
| | | **5.3** Cycles 5–7 (Week 9) | Same set compressed: 2d $\rightarrow$ 1d $\rightarrow$ single session | **$\ge 85\%$** accuracy within 1 day via instant visual recall |
| **6** | **Yusupov** | **6.1** Orange Tier (Books 1–3) | *Build Up 1*, *Boost 1*, *Evolution 1* (~1500–1700 Elo) | Pass all 72 chapters with $\ge 17/24$ pts |
| | | **6.2** Blue Tier (Books 4–6) | *Build Up 2*, *Boost 2*, *Evolution 2* (~1800–1950 Elo) | Pass all 72 chapters with $\ge 17/24$ pts |
| | | **6.3** Green Tier (Books 7–9) | *Build Up 3*, *Boost 3*, *Evolution 3* (~2000–2100+ Elo) | Pass all 72 chapters with $\ge 17/24$ pts |

---

## 3. Core Weekly Training Loop (Constant Engine)
Across all phases, user study time (4–6 hrs/week) follows a 50/30/20 split:
* **50% Curriculum Work:** Active stage lessons, puzzles, or sandbox drills.
* **30% Rapid Play (15+10 or 10+5):** 3–4 serious games/week (no Blitz during structural learning).
* **20% No-Engine Self-Analysis:** Mandatory user annotation/reflection on worst moves before unlocking Stockfish evaluation.

---

## 4. JodaChess Application Architecture & Data Schema

All six pedagogy systems run on **four unified in-app primitives**:
1. **Interactive Theory Cards (`LessonBlock`):** Bite-sized Markdown + board FEN/PGN with synced visual arrows/squares and 1-move micro-checks.
2. **Custom FEN & Constraint Sandbox (`SANDBOX_DRILL`):** Plays stripped boards or theoretical endgames against a local Stockfish WASM sparring bot.
3. **Multi-Mode Puzzle Engine (`PUZZLE_GUIDED`, `PUZZLE_DIAGNOSTIC`, `WOODPECKER_ITEM`):** Same puzzle schema supporting labeled themes, unlabeled diagnostic mixes, timed Woodpecker cycles, and multi-point Yusupov exams.
4. **Structured Reflection & Rule-Based Gate Engine (`ProgressionGate`):** Declarative JSON rules governing unlocks, streaks, cycle time-compression, and 21-day exam cooldowns.

### TypeScript / JSONB Data Contracts

```typescript
// 1. Hierarchy
interface CurriculumPhase {
  id: string;                      // e.g., "phase_1_minigames"
  order: number;                   // 1..6
  title: string;
  pedagogySystem: "MINIGAMES" | "STEPS" | "ENDGAMES" | "IMBALANCES" | "WOODPECKER" | "YUSUPOV";
  targetEloBand: [number, number];
  unlockGateId: string;
}

interface Module {
  id: string;                      // e.g., "steps_2_mix", "yusupov_orange_01"
  phaseId: string;
  order: number;
  title: string;
  subTier?: string;                // "Basic" | "Plus" | "Mix" | "Orange" | "Blue" | "Green"
  isDiagnosticMix: boolean;        // Hides tactical/strategic theme tags in UI when true
  exitGateId: string;
}

// 2. Theoretical Content
interface LessonBlock {
  id: string;
  moduleId: string;
  order: number;
  title: string;
  contentType: "CONCEPT_CARD" | "ANNOTATED_GAME" | "IMBALANCE_GUIDE";
  bodyMarkdown: string;
  boardState: {
    initialFen: string;
    pgnLine?: string;
    highlights?: {
      ply: number;
      arrows: Array<[string, string, "green" | "red" | "yellow"]>;
      squares: Array<[string, "green" | "red" | "yellow"]>;
    }[];
  };
  microCheck?: {
    prompt: string;
    validUciMoves: string[];
  };
}

// 3. Polymorphic Exercises
type ExerciseMode =
  | "SANDBOX_DRILL"       // Phase 1 & Phase 3
  | "PUZZLE_GUIDED"       // Phase 2 Basic/Plus
  | "PUZZLE_DIAGNOSTIC"   // Phase 2 Mix & Phase 6 Exam
  | "WOODPECKER_ITEM"     // Phase 5 Cycles 1..7
  | "IMBALANCE_TAGGER";   // Phase 4 Move-12 / Part-5 diagnostic

interface ExerciseItem {
  id: string;
  moduleId: string;
  mode: ExerciseMode;
  fen: string;
  playerColor: "w" | "b";
  themeTags: string[];
  solutionTree?: {
    uciMoves: string[];
    altWinningMoves?: string[];
    maxPoints: number;             // 1 standard; 1–3 Yusupov partial credit
  };
  sandboxConfig?: {
    botElo: number;
    winCondition: "CHECKMATE" | "PROMOTE_FIRST" | "DRAW_HOLD" | "SURVIVE_N_MOVES";
    maxMovesLimit?: number;
    boardMask?: string;            // Optional 6x6 mask for Phase 1
  };
  imbalancePrompt?: {
    correctImbalances: string[];
    strategicPlanOptions: string[];
    correctPlanIndex: number;
  };
}

// 4. Progression Gates & Telemetry
interface ProgressionGate {
  id: string;
  targetEntityId: string;
  ruleType: "STREAK" | "ACCURACY_THRESHOLD" | "WOODPECKER_CYCLE" | "EXAM_SCORE";
  criteria: {
    requiredConsecutiveWins?: number;
    minAccuracyPct?: number;
    minSampleSize?: number;
    targetCycleNumber?: number;
    maxCycleDurationHours?: number;
    examTimeLimitMinutes?: number; // 60
    passScore?: number;            // 17
    retestScoreBand?: [number, number]; // [13, 16]
    retestCooldownDays?: number;   // 21
  };
}

interface UserExerciseState {
  userId: string;
  exerciseId: string;
  attemptsCount: number;
  solvedCount: number;
  lastSolvedAt: string;
  avgSolveTimeMs: number;
  streakCount: number;
  nextReviewAt?: string;
}

interface WoodpeckerCycleLog {
  userId: string;
  moduleId: string;
  cycleNumber: number;             // 1..7
  startedAt: string;
  completedAt?: string;
  targetDurationHours: number;     // 672h -> 336h -> 168h -> ... -> 24h
  puzzlesCompleted: number;
  accuracyPct: number;
}