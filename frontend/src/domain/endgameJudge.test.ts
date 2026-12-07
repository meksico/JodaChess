import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { Chess } from 'chess.js';
import { describe, expect, it } from 'vitest';
import type { CurriculumExerciseItem, ModuleSpec, SandboxExerciseSpec } from '../shared/types';
import { isSandboxExercise } from '../shared/types';
import {
  adjudicateEndgamePosition,
  applyEndgameRandomizationToExercise,
  computeSafeFileShifts,
  computeStreakProgress,
  DEFAULT_DRAW_EVAL_BAND_CP,
  DEFAULT_DRAW_SURVIVE_MOVES,
  extractPlayerEvalCp,
  formatEvalPawns,
  invertFenColors,
  isBossMixedModule,
  isHybridModuleExercises,
  isStrictStreakTrialModule,
  isWithinDrawEvalBand,
  mirrorFenFiles,
  normalizePositionKey,
  randomizeEndgameSetup,
  requiresHybridEndgameRunner,
  shiftFenFiles,
  summarizeHybridSession,
} from './endgameJudge';
import {
  applyEndgameEvalUpdate,
  applyMiniGameMove,
  createMiniGameState,
  getMiniGameLegalMoves,
} from './miniGameEngine';

const RUBRIC = { oneStarMin: 60, twoStarMin: 75, threeStarMin: 90 } as const;

const SAMPLE_HYBRID_MODULE: ModuleSpec = {
  moduleId: 'eg_3_4_6',
  code: 'EG-3.4.6',
  phaseId: 'phase_3',
  tierCode: '3.4',
  order: 24,
  title: { en: 'Phase 3 Boss Gauntlet', uk: 'Фінальний тест Етапу 3' },
  objective: { en: 'Pass mixed puzzles and live sparring.', uk: 'Пройдіть мікс задач і спарингу.' },
  subTier: 'Gate',
  playableInRelease: 'v0.3.0',
  primaryMode: 'PUZZLE_DIAGNOSTIC',
  secondaryModes: ['SANDBOX_DRILL'],
  isDiagnosticMix: true,
  hintsEnabled: false,
  sessionDrawCount: 12,
  poolSize: 12,
  skillWeights: { material: 0.25, tactics: 0.2, calculation: 0.25, kingSafety: 0.15, tempo: 0.15 },
  exitGate: {
    ruleType: 'diagnostic_accuracy',
    minAccuracyPct: 80,
    maxHintsAllowed: 0,
    timeLimitSec: 900,
    starRubric: RUBRIC,
  },
};

describe('Phase 3 Endgame Judge & Randomization Engine (#58 / REQ-ENDG-002)', () => {
  it('adjudicates hold_draw wins via stalemate, 3-fold repetition, 50-move rule, insufficient material, and >=20-move eval band', () => {
    // 1. Stalemate (Black king stalemated on h8) -> defender (Black) wins hold_draw
    const stalemate = adjudicateEndgamePosition({
      fen: '7k/5Q2/6K1/8/8/8/8/8 b - - 0 1',
      playerColor: 'b',
      winCondition: 'hold_draw',
      lastMoverColor: 'w',
      lastMovePromoted: false,
      playerMoves: 4,
      positionHistory: ['7k/5Q2/6K1/8/8/8/8/8 b - -'],
      latestPlayerEvalCp: 0,
    });
    expect(stalemate.status).toBe('won');
    expect(stalemate.reason).toBe('hold_draw_stalemate');
    expect(stalemate.holdDrawSubReason).toBe('stalemate');

    // 2. Threefold repetition tracked via normalized 4-field FEN keys
    const repFen = '1r2k3/R7/8/4K3/4P3/8/8/8 b - - 4 12';
    const repKey = normalizePositionKey(repFen);
    const rep = adjudicateEndgamePosition({
      fen: repFen,
      playerColor: 'b',
      winCondition: 'hold_draw',
      lastMoverColor: 'b',
      lastMovePromoted: false,
      playerMoves: 6,
      positionHistory: [repKey, '8/8/8/8/8/8/8/4K2k w - -', repKey, repKey],
      latestPlayerEvalCp: -10,
    });
    expect(rep.status).toBe('won');
    expect(rep.reason).toBe('hold_draw_repetition');
    expect(rep.holdDrawSubReason).toBe('threefold_repetition');
    expect(rep.repetitionCount).toBe(3);

    // 3. 50-move rule (halfmove clock >= 100)
    const fifty = adjudicateEndgamePosition({
      fen: '1r2k3/R7/8/4K3/4P3/8/8/8 b - - 100 62',
      playerColor: 'b',
      winCondition: 'hold_draw',
      lastMoverColor: 'b',
      lastMovePromoted: false,
      playerMoves: 12,
      positionHistory: ['1r2k3/R7/8/4K3/4P3/8/8/8 b - -'],
      latestPlayerEvalCp: -20,
    });
    expect(fifty.status).toBe('won');
    expect(fifty.reason).toBe('hold_draw_fifty_move');
    expect(fifty.holdDrawSubReason).toBe('fifty_move_rule');

    // 4. Insufficient material (K vs K)
    const insuff = adjudicateEndgamePosition({
      fen: '4k3/8/8/8/8/8/8/4K3 b - - 0 15',
      playerColor: 'b',
      winCondition: 'hold_draw',
      lastMoverColor: 'b',
      lastMovePromoted: false,
      playerMoves: 7,
      positionHistory: ['4k3/8/8/8/8/8/8/4K3 b - -'],
      latestPlayerEvalCp: 0,
    });
    expect(insuff.status).toBe('won');
    expect(insuff.reason).toBe('hold_draw_insufficient_material');
    expect(insuff.holdDrawSubReason).toBe('insufficient_material');

    // 5a. Below 20 moves within ±50 cp band -> still playing
    const move19 = adjudicateEndgamePosition({
      fen: '1r2k3/R7/8/4K3/4P3/8/8/8 b - - 10 20',
      playerColor: 'b',
      winCondition: 'hold_draw',
      lastMoverColor: 'w',
      lastMovePromoted: false,
      playerMoves: DEFAULT_DRAW_SURVIVE_MOVES - 1,
      positionHistory: ['1r2k3/R7/8/4K3/4P3/8/8/8 b - -'],
      latestPlayerEvalCp: -35,
      drawEvalBandCp: DEFAULT_DRAW_EVAL_BAND_CP,
      drawSurviveMoves: DEFAULT_DRAW_SURVIVE_MOVES,
    });
    expect(move19.status).toBe('playing');
    expect(move19.withinDrawBand).toBe(true);

    // 5b. >= 20 moves within ±50 cp band -> WON!
    const move20InBand = adjudicateEndgamePosition({
      fen: '1r2k3/R7/8/4K3/4P3/8/8/8 b - - 12 21',
      playerColor: 'b',
      winCondition: 'hold_draw',
      lastMoverColor: 'w',
      lastMovePromoted: false,
      playerMoves: DEFAULT_DRAW_SURVIVE_MOVES,
      positionHistory: ['1r2k3/R7/8/4K3/4P3/8/8/8 b - -'],
      latestPlayerEvalCp: -45,
      drawEvalBandCp: 50,
      drawSurviveMoves: 20,
    });
    expect(move20InBand.status).toBe('won');
    expect(move20InBand.reason).toBe('hold_draw_survived');
    expect(move20InBand.holdDrawSubReason).toBe('eval_band_survival');

    // 5c. >= 20 moves OUTSIDE band (-180 cp losing) -> NOT won, still playing
    const move20Losing = adjudicateEndgamePosition({
      fen: '1r2k3/R7/8/4K3/4P3/8/8/8 b - - 12 21',
      playerColor: 'b',
      winCondition: 'hold_draw',
      lastMoverColor: 'w',
      lastMovePromoted: false,
      playerMoves: 22,
      positionHistory: ['1r2k3/R7/8/4K3/4P3/8/8/8 b - -'],
      latestPlayerEvalCp: -180,
      drawEvalBandCp: 50,
      drawSurviveMoves: 20,
    });
    expect(move20Losing.status).toBe('playing');
    expect(move20Losing.withinDrawBand).toBe(false);

    // 6. Defender checkmated -> lost
    const mated = adjudicateEndgamePosition({
      fen: '7k/6Q1/6K1/8/8/8/8/8 b - - 0 1',
      playerColor: 'b',
      winCondition: 'hold_draw',
      lastMoverColor: 'w',
      lastMovePromoted: false,
      playerMoves: 8,
      positionHistory: ['7k/6Q1/6K1/8/8/8/8/8 b - -'],
      latestPlayerEvalCp: -10000,
    });
    expect(mated.status).toBe('lost');
    expect(mated.reason).toBe('player_checkmated');
  });

  it('prevents premature eliminate_all wins on Phase 3 K+P vs K promotion drills and supports eval updates', () => {
    const kpWinDrill: SandboxExerciseSpec = {
      exerciseId: 'ex_eg_3_2_3_001',
      moduleId: 'eg_3_2_3',
      phaseId: 'phase_3',
      mode: 'SANDBOX_DRILL',
      source: 'jodachess_original',
      fen: '4k3/8/4K3/4P3/8/8/8/8 w - - 0 1',
      playerColor: 'w',
      themeTags: ['kingAndPawnWin'],
      ratingBand: 1312,
      prompt: { en: 'Promote your pawn.', uk: 'Проведіть пішака.' },
      sandboxConfig: {
        engineType: 'standard_8x8',
        boardDimensions: { files: 8, ranks: 8 },
        botLevel: 6,
        winCondition: 'promotion',
        parMoves: 10,
        maxMovesLimit: 24,
        boardMask: [],
        gemSquares: [],
        mineSquares: [],
        scriptedOpponentMoves: [],
      },
    };

    const s0 = createMiniGameState(kpWinDrill);
    // White plays Kd6 — Black has 0 non-king pieces, but game MUST stay playing until promotion!
    const s1 = applyMiniGameMove(s0, 'e6', 'd6')!;
    expect(s1.outcome.status).toBe('playing');

    // Actual promotion wins cleanly
    const promoReady: SandboxExerciseSpec = {
      ...kpWinDrill,
      fen: '8/4P3/4K3/8/8/8/8/7k w - - 0 1',
    };
    const promoted = applyMiniGameMove(createMiniGameState(promoReady), 'e7', 'e8', 'q')!;
    expect(promoted.outcome).toEqual({
      status: 'won',
      reason: 'promotion',
      holdDrawSubReason: null,
    });

    // applyEndgameEvalUpdate transitions a 20-move hold_draw drill to won when eval enters band
    const holdDrill: SandboxExerciseSpec = {
      ...kpWinDrill,
      exerciseId: 'ex_eg_3_3_4_001',
      moduleId: 'eg_3_3_4',
      fen: '1r2k3/R7/8/4K3/4P3/8/8/8 b - - 0 1',
      playerColor: 'b',
      sandboxConfig: {
        ...kpWinDrill.sandboxConfig,
        botLevel: 7,
        winCondition: 'hold_draw',
        drawEvalBandCp: 50,
        drawSurviveMoves: 20,
      },
    };
    const atMove20 = {
      ...createMiniGameState(holdDrill),
      playerMoves: 20,
    };
    const stillPlaying = applyEndgameEvalUpdate(atMove20, -140);
    expect(stillPlaying.outcome.status).toBe('playing');
    const held = applyEndgameEvalUpdate(atMove20, -25);
    expect(held.outcome.status).toBe('won');
    expect(held.outcome.reason).toBe('hold_draw_survived');
  });

  it('extracts player-perspective Stockfish evals and formats pawn bands accurately', () => {
    expect(
      extractPlayerEvalCp(
        { multipv: 1, depth: 12, scoreCp: 40, whiteScoreCp: 40, mateIn: null, pv: ['e4e5'], bestMove: 'e4e5' },
        'w',
      ),
    ).toBe(40);
    expect(
      extractPlayerEvalCp(
        { multipv: 1, depth: 12, scoreCp: 40, whiteScoreCp: 40, mateIn: null, pv: ['e4e5'], bestMove: 'e4e5' },
        'b',
      ),
    ).toBe(-40);
    expect(isWithinDrawEvalBand(-45, 50)).toBe(true);
    expect(isWithinDrawEvalBand(55, 50)).toBe(false);
    expect(formatEvalPawns(0)).toBe('0.00');
    expect(formatEvalPawns(-45)).toBe('-0.45');
    expect(formatEvalPawns(125)).toBe('+1.25');
    expect(formatEvalPawns(null)).toBe('—');
  });

  it('performs deterministic file mirroring, safe file shifts (preserving pawn class), and color inversion', () => {
    // K+P on e-file: safe shifts keep pawn on b..g (never a or h!)
    const kpFen = '4k3/8/4K3/4P3/8/8/8/8 w - - 0 1';
    const shifts = computeSafeFileShifts(kpFen);
    expect(shifts).toEqual([-3, -2, -1, 0, 1, 2]);
    expect(shifts).not.toContain(-4); // would move e5 -> a5 (rook pawn!)
    expect(shifts).not.toContain(3); // would move e5 -> h5 (rook pawn!)

    expect(shiftFenFiles(kpFen, -2)).toBe('2k5/8/2K5/2P5/8/8/8/8 w - - 0 1');
    expect(mirrorFenFiles('3K4/3P1k2/8/8/8/8/r7/4R3 w - - 0 1')).toBe(
      '4K3/2k1P3/8/8/8/8/7r/3R4 w - - 0 1',
    );
    expect(invertFenColors('4k3/8/4K3/4P3/8/8/8/8 w - - 0 1')).toBe(
      '8/8/8/8/4p3/4k3/8/4K3 b - - 0 1',
    );

    // Rook pawn (a-file) must NEVER shift onto b..g
    const rookPawnFen = '8/2k5/8/PK6/8/8/8/8 b - - 0 1';
    expect(computeSafeFileShifts(rookPawnFen)).toEqual([0]);

    // Deterministic reproducibility across identical seeds
    const runA = randomizeEndgameSetup(kpFen, 'w', { seed: 'eg_3_2_3:run-1' });
    const runB = randomizeEndgameSetup(kpFen, 'w', { seed: 'eg_3_2_3:run-1' });
    expect(runA).toEqual(runB);
    expect(new Chess(runA.fen).turn()).toBe(runA.playerColor);

    // Explicit transform options produce exact expected setup
    const flipped = randomizeEndgameSetup(kpFen, 'w', {
      seed: 'explicit',
      mirrorFiles: true,
      fileShift: 0,
      invertColors: true,
    });
    expect(flipped.playerColor).toBe('b');
    expect(flipped.mirrored).toBe(true);
    expect(flipped.colorInverted).toBe(true);
    expect(new Chess(flipped.fen).turn()).toBe('b');
  });

  it('validates all 218 Phase 3 catalog exercises including 47 randomizeOrientation setups and 100 sparring drills', () => {
    const catalogPath = resolve(
      process.cwd(),
      '../backend/src/jodachess/catalog/v1/exercises_p3.json',
    );
    const bundle = JSON.parse(readFileSync(catalogPath, 'utf-8')) as {
      exercises: CurriculumExerciseItem[];
    };
    expect(bundle.exercises).toHaveLength(218);

    const sandboxDrills = bundle.exercises.filter(isSandboxExercise);
    expect(sandboxDrills).toHaveLength(100);

    const randomizedDrills = sandboxDrills.filter(
      (ex) => ex.sandboxConfig.randomizeOrientation,
    );
    expect(randomizedDrills).toHaveLength(47);

    for (const drill of sandboxDrills) {
      const state = createMiniGameState(drill);
      const legalMoves = getMiniGameLegalMoves(state);
      expect(
        legalMoves.length,
        `Expected legal moves for ${drill.exerciseId}`,
      ).toBeGreaterThan(0);

      if (drill.sandboxConfig.randomizeOrientation) {
        for (const runIdx of [1, 2, 3, 4]) {
          const { exercise: transformed } = applyEndgameRandomizationToExercise(
            drill,
            `${drill.exerciseId}:run-${runIdx}`,
          );
          const chess = new Chess(transformed.fen);
          expect(
            chess.turn(),
            `Turn mismatch after randomization for ${drill.exerciseId}`,
          ).toBe(transformed.playerColor);
          expect(
            chess.moves().length,
            `Zero legal moves after randomization for ${drill.exerciseId}`,
          ).toBeGreaterThan(0);
        }
      }
    }

    // Verify all 5 hybrid modules are recognized by isHybridModuleExercises & requiresHybridEndgameRunner
    for (const hybridModId of ['eg_3_1_1', 'eg_3_1_6', 'eg_3_2_5', 'eg_3_4_5', 'eg_3_4_6']) {
      const modExercises = bundle.exercises.filter((ex) => ex.moduleId === hybridModId);
      expect(isHybridModuleExercises(modExercises), hybridModId).toBe(true);
      expect(requiresHybridEndgameRunner(modExercises), hybridModId).toBe(true);
    }
  });

  it('scores mixed puzzle + sparring hybrid sessions identically to backend progression_gate', () => {
    const summaryPass = summarizeHybridSession(
      [
        {
          exerciseId: 'ex_1',
          solved: true,
          mistakesCount: 0,
          hintsUsed: 0,
          solveTimeMs: 4200,
          timedOut: false,
          blundered: false,
        },
        {
          exerciseId: 'ex_2',
          solved: true,
          mistakesCount: 0,
          hintsUsed: 0,
          solveTimeMs: 18500,
          timedOut: false,
          blundered: false,
          movesPlayed: 8,
          parMoves: 10,
        },
      ],
      SAMPLE_HYBRID_MODULE,
      240,
      false,
    );
    expect(summaryPass.score100).toBe(100);
    expect(summaryPass.stars).toBe(3);
    expect(summaryPass.accuracyPct).toBe(100);
    expect(summaryPass.passedGate).toBe(true);
    expect(summaryPass.gateReasonKey).toBe('passed');

    const summaryFail = summarizeHybridSession(
      [
        {
          exerciseId: 'ex_1',
          solved: true,
          mistakesCount: 0,
          hintsUsed: 0,
          solveTimeMs: 3000,
          timedOut: false,
          blundered: false,
        },
        {
          exerciseId: 'ex_2',
          solved: false,
          mistakesCount: 1,
          hintsUsed: 0,
          solveTimeMs: 9000,
          timedOut: false,
          blundered: true,
        },
      ],
      SAMPLE_HYBRID_MODULE,
      120,
      false,
    );
    expect(summaryFail.accuracyPct).toBe(50);
    expect(summaryFail.passedGate).toBe(false);
    expect(summaryFail.gateReasonKey).toBe('accuracy_below_min');
  });

  it('evaluates EG-3.3.6 strict 6-round consecutive_clears streak trial and EG-3.4.6 Boss detection (#59)', () => {
    const eg336Module: ModuleSpec = {
      ...SAMPLE_HYBRID_MODULE,
      moduleId: 'eg_3_3_6',
      code: 'EG-3.3.6',
      primaryMode: 'SANDBOX_DRILL',
      secondaryModes: [],
      isDiagnosticMix: true,
      hintsEnabled: false,
      sessionDrawCount: 6,
      poolSize: 6,
      exitGate: {
        ruleType: 'consecutive_clears',
        minScore100: 85,
        consecutiveClears: 6,
        maxHintsAllowed: 0,
        timeLimitSec: 720,
        starRubric: { oneStarMin: 70, twoStarMin: 85, threeStarMin: 95 },
      },
    };

    expect(isStrictStreakTrialModule(eg336Module)).toBe(true);
    expect(isStrictStreakTrialModule(SAMPLE_HYBRID_MODULE)).toBe(false);

    // 3 wins then 1 failure resets currentStreak to 0 while keeping bestStreak=3
    const broken = computeStreakProgress(
      [
        { exerciseId: 'r1', solved: true, mistakesCount: 0, hintsUsed: 0, solveTimeMs: 5000, timedOut: false, blundered: false },
        { exerciseId: 'r2', solved: true, mistakesCount: 0, hintsUsed: 0, solveTimeMs: 5000, timedOut: false, blundered: false },
        { exerciseId: 'r3', solved: true, mistakesCount: 0, hintsUsed: 0, solveTimeMs: 5000, timedOut: false, blundered: false },
        { exerciseId: 'r4', solved: false, mistakesCount: 1, hintsUsed: 0, solveTimeMs: 8000, timedOut: false, blundered: true },
      ],
      6,
    );
    expect(broken.currentStreak).toBe(0);
    expect(broken.bestStreak).toBe(3);
    expect(broken.streakBroken).toBe(true);
    expect(broken.reachedTarget).toBe(false);

    // 6 consecutive clean rounds -> passedGate=true, currentStreak=6
    const sixClean = Array.from({ length: 6 }, (_, idx) => ({
      exerciseId: `ex_eg_3_3_6_00${idx + 1}`,
      solved: true,
      mistakesCount: 0,
      hintsUsed: 0,
      solveTimeMs: 12000,
      timedOut: false,
      blundered: false,
    }));
    const passSummary = summarizeHybridSession(sixClean, eg336Module, 360, false);
    expect(passSummary.passedGate).toBe(true);
    expect(passSummary.currentStreak).toBe(6);
    expect(passSummary.bestStreak).toBe(6);
    expect(passSummary.requiredStreak).toBe(6);

    // 5/6 with 1 miss fails streak gate even with 83% accuracy
    const fiveOfSix = sixClean.map((item, idx) => (idx === 3 ? { ...item, solved: false } : item));
    const failSummary = summarizeHybridSession(fiveOfSix, eg336Module, 360, false);
    expect(failSummary.passedGate).toBe(false);
    expect(failSummary.gateReasonKey).toBe('streak_incomplete');
    expect(failSummary.currentStreak).toBe(2);
    expect(failSummary.bestStreak).toBe(3);

    // Verify isBossMixedModule on real EG-3.4.6 catalog slice
    const raw = JSON.parse(
      readFileSync(
        resolve(process.cwd(), '../backend/src/jodachess/catalog/v1/exercises_p3.json'),
        'utf-8',
      ),
    ) as { exercises: CurriculumExerciseItem[] };
    const eg346Exercises = raw.exercises.filter((ex) => ex.moduleId === 'eg_3_4_6');
    const eg336Exercises = raw.exercises.filter((ex) => ex.moduleId === 'eg_3_3_6');
    expect(isBossMixedModule(SAMPLE_HYBRID_MODULE, eg346Exercises)).toBe(true);
    expect(isBossMixedModule(eg336Module, eg336Exercises)).toBe(false);
  });
});
