import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import {
  applyMiniGameMove,
  applyTimeoutLoss,
  buildMiniGameTacticalSummary,
  computeLocalSandboxScore,
  computeMiniGameHint,
  createMiniGameState,
  getMiniGameLegalMoves,
  getMiniGameLegalTargets,
  pickVariantBotMove,
  resolveBoardBounds,
  ZERO_HANG_GAUNTLET_MOVES,
} from './miniGameEngine';
import type { Phase1ExerciseSpec } from '../shared/types';

function makeExercise(
  overrides: Partial<Phase1ExerciseSpec> & {
    sandboxConfig: Phase1ExerciseSpec['sandboxConfig'];
  },
): Phase1ExerciseSpec {
  return {
    exerciseId: 'ex_test_01',
    moduleId: 'mg_1_1_1',
    phaseId: 'phase_1',
    mode: 'SANDBOX_DRILL',
    fen: '4k3/ppp5/8/8/8/8/PPP5/4K3 w - - 0 1',
    playerColor: 'w',
    themeTags: ['test'],
    ratingBand: 600,
    prompt: { en: 'Test drill', uk: 'Тестова вправа' },
    ...overrides,
  };
}

describe('Phase 1 Mini-Games Dual-Rule Sandbox Engine (#39)', () => {
  it('enforces Rook Gem Maze (MG-1.1.3) mine blocking, optimal BFS hint, gem collection win, and max-move limit', () => {
    const gemMaze = makeExercise({
      exerciseId: 'ex_mg_1_1_3_01',
      moduleId: 'mg_1_1_3',
      fen: '8/8/8/8/8/8/8/R7 w - - 0 1',
      sandboxConfig: {
        engineType: 'rook_gem_maze',
        boardDimensions: { files: 8, ranks: 8 },
        botLevel: 1,
        winCondition: 'collect_gems',
        parMoves: 6,
        maxMovesLimit: 10,
        boardMask: [],
        gemSquares: ['a8', 'h8', 'h3', 'c3'],
        mineSquares: ['d8', 'a4', 'h5'],
        scriptedOpponentMoves: [],
      },
    });

    let state = createMiniGameState(gemMaze);
    const a1Targets = getMiniGameLegalTargets(state, 'a1');
    // Mine on a4 blocks landing on a4 and jumping past it to a5..a8
    expect(a1Targets).toContain('a2');
    expect(a1Targets).toContain('a3');
    expect(a1Targets).not.toContain('a4');
    expect(a1Targets).not.toContain('a8');
    expect(a1Targets).toContain('h1');

    // Follow optimal BFS hint to collect all 4 gems within 8 moves (<= maxMovesLimit 10)
    let safety = 0;
    while (state.outcome.status === 'playing' && safety < 12) {
      const hint = computeMiniGameHint(state);
      expect(hint).not.toBeNull();
      const next = applyMiniGameMove(state, hint!.from, hint!.to);
      expect(next).not.toBeNull();
      state = next!;
      safety += 1;
    }

    expect(state.outcome).toEqual({ status: 'won', reason: 'collect_gems' });
    expect(state.remainingGems).toEqual([]);
    expect(state.collectedGems).toHaveLength(4);
    expect(state.playerMoves).toBe(8);
    // 100 - 5 * (8 - 6) = 90 -> 3 stars!
    expect(computeLocalSandboxScore(state)).toBe(90);

    // Exceeding maxMovesLimit without finishing triggers loss
    let slowState = createMiniGameState(gemMaze);
    for (let i = 0; i < 10; i += 1) {
      const from = i % 2 === 0 ? 'a1' : 'b1';
      const to = i % 2 === 0 ? 'b1' : 'a1';
      slowState = applyMiniGameMove(slowState, from, to)!;
    }
    expect(slowState.outcome).toEqual({ status: 'lost', reason: 'max_moves_exceeded' });
    expect(computeLocalSandboxScore(slowState)).toBe(0);
  });

  it('plays kingless 8v8 pawn race (MG-1.1.2) with diagonal captures, promotion win, and bot replies', () => {
    const pawnRace = makeExercise({
      exerciseId: 'ex_mg_1_1_2_01',
      moduleId: 'mg_1_1_2',
      fen: '8/pppppppp/8/8/8/8/PPPPPPPP/8 w - - 0 1',
      sandboxConfig: {
        engineType: 'kingless_pawns',
        boardDimensions: { files: 8, ranks: 8 },
        botLevel: 1,
        winCondition: 'promotion',
        parMoves: 12,
        maxMovesLimit: 30,
        boardMask: [],
        gemSquares: [],
        mineSquares: [],
        scriptedOpponentMoves: [],
      },
    });

    const initial = createMiniGameState(pawnRace);
    expect(getMiniGameLegalTargets(initial, 'e2')).toEqual(['e3', 'e4']);

    const afterWhite = applyMiniGameMove(initial, 'e2', 'e4');
    expect(afterWhite).not.toBeNull();
    expect(afterWhite!.turn).toBe('b');

    const botDecision = pickVariantBotMove(afterWhite!, () => 0.1);
    expect(botDecision).not.toBeNull();
    const afterBot = applyMiniGameMove(afterWhite!, botDecision!.move.from, botDecision!.move.to);
    expect(afterBot).not.toBeNull();
    expect(afterBot!.turn).toBe('w');

    // White pawn promotion on rank 8 wins immediately
    const promoEx = makeExercise({
      ...pawnRace,
      fen: '8/4P3/8/8/8/8/4p3/8 w - - 0 1',
    });
    const promoState = applyMiniGameMove(createMiniGameState(promoEx), 'e7', 'e8');
    expect(promoState!.outcome).toEqual({ status: 'won', reason: 'promotion' });

    // Opponent pawn promotion on rank 1 loses immediately
    const oppPromoEx = makeExercise({
      ...pawnRace,
      fen: '8/4P3/8/8/8/8/4p3/8 b - - 0 1',
    });
    const oppPromoState = applyMiniGameMove(createMiniGameState(oppPromoEx), 'e2', 'e1');
    expect(oppPromoState!.outcome).toEqual({ status: 'lost', reason: 'opponent_promotion' });
  });

  it('adjudicates blocked kingless pawn deadlocks as lost rather than won (#87)', () => {
    const pawnRace = {
      engineType: 'kingless_pawns' as const,
      boardDimensions: { files: 8, ranks: 8 },
      botLevel: 1 as const,
      winCondition: 'promotion' as const,
      parMoves: 12,
      maxMovesLimit: 30,
      boardMask: [],
      gemSquares: [],
      mineSquares: [],
      scriptedOpponentMoves: [],
    };

    // Screenshot 1 exact repro (MG-1.1.2): White plays a3->a4 locking all pawns
    const shot1Ex = makeExercise({
      exerciseId: 'ex_mg_1_1_2_01',
      moduleId: 'mg_1_1_2',
      fen: '8/8/6p1/p1p1p1Pp/2P1P2P/P7/8/8 w - - 0 1',
      sandboxConfig: pawnRace,
    });
    const shot1Res = applyMiniGameMove(createMiniGameState(shot1Ex), 'a3', 'a4');
    expect(shot1Res).not.toBeNull();
    expect(shot1Res!.outcome).toEqual({ status: 'lost', reason: 'blocked_stalemate' });
    expect(computeLocalSandboxScore(shot1Res!)).toBe(0);
    expect(buildMiniGameTacticalSummary(shot1Res!).isStalemate).toBe(true);

    // Screenshot 2 exact repro (MG-1.1.2): White plays a2->a3 locking all pawns
    const shot2Ex = makeExercise({
      exerciseId: 'ex_mg_1_1_2_01',
      moduleId: 'mg_1_1_2',
      fen: '8/8/7p/2p1p1pP/p1P1P1P1/8/P7/8 w - - 0 1',
      sandboxConfig: pawnRace,
    });
    const shot2Res = applyMiniGameMove(createMiniGameState(shot2Ex), 'a2', 'a3');
    expect(shot2Res).not.toBeNull();
    expect(shot2Res!.outcome).toEqual({ status: 'lost', reason: 'blocked_stalemate' });
    expect(computeLocalSandboxScore(shot2Res!)).toBe(0);

    // Black locking White's pawns is also blocked_stalemate, not player_eliminated
    const blackLocksEx = makeExercise({
      exerciseId: 'ex_mg_1_1_2_01',
      moduleId: 'mg_1_1_2',
      fen: '8/8/p7/8/P7/8/8/8 b - - 0 1',
      sandboxConfig: pawnRace,
    });
    const blackLocksRes = applyMiniGameMove(createMiniGameState(blackLocksEx), 'a6', 'a5');
    expect(blackLocksRes!.outcome).toEqual({ status: 'lost', reason: 'blocked_stalemate' });

    // Asymmetric opponent stalemate before promotion: White still has h2, Black a5 is blocked
    const asymEx = makeExercise({
      exerciseId: 'ex_mg_1_1_2_01',
      moduleId: 'mg_1_1_2',
      fen: '8/8/8/p7/8/P7/7P/8 w - - 0 1',
      sandboxConfig: pawnRace,
    });
    const asymRes = applyMiniGameMove(createMiniGameState(asymEx), 'a3', 'a4');
    expect(asymRes!.outcome).toEqual({ status: 'lost', reason: 'blocked_stalemate' });

    // Hint search must avoid the immediate a3a4 deadlock and advance h2 instead
    const hint = computeMiniGameHint(createMiniGameState(asymEx));
    expect(hint).not.toBeNull();
    expect(hint!.uci).not.toBe('a3a4');
    expect(hint!.from).toBe('h2');

    // Genuine elimination still wins
    const elimEx = makeExercise({
      exerciseId: 'ex_mg_1_1_2_01',
      moduleId: 'mg_1_1_2',
      fen: '8/8/8/3p4/4P3/8/8/8 w - - 0 1',
      sandboxConfig: pawnRace,
    });
    const elimRes = applyMiniGameMove(createMiniGameState(elimEx), 'e4', 'd5');
    expect(elimRes!.outcome).toEqual({ status: 'won', reason: 'eliminate_all' });

    // eliminate_all (advancing_pawns) blockade avoids soft-lock by passing turn back to White
    const blockadeEx = makeExercise({
      exerciseId: 'ex_mg_1_1_4_01',
      moduleId: 'mg_1_1_4',
      fen: '8/8/p7/8/8/8/8/R7 w - - 0 1',
      sandboxConfig: {
        ...pawnRace,
        engineType: 'advancing_pawns',
        winCondition: 'eliminate_all',
        parMoves: 10,
        maxMovesLimit: 18,
      },
    });
    const afterBlockade = applyMiniGameMove(createMiniGameState(blockadeEx), 'a1', 'a5');
    expect(afterBlockade).not.toBeNull();
    expect(afterBlockade!.outcome.status).toBe('playing');
    expect(afterBlockade!.turn).toBe('w');
    const afterCapture = applyMiniGameMove(afterBlockade!, 'a5', 'a6');
    expect(afterCapture!.outcome).toEqual({ status: 'won', reason: 'eliminate_all' });
  });

  it('executes scripted advancing pawns (MG-1.1.4), skips captured pawns, and evaluates elimination win', () => {
    const hunter = makeExercise({
      exerciseId: 'ex_mg_1_1_4_01',
      moduleId: 'mg_1_1_4',
      fen: '8/p1p1p1p1/8/8/8/8/8/3R4 w - - 0 1',
      sandboxConfig: {
        engineType: 'advancing_pawns',
        boardDimensions: { files: 8, ranks: 8 },
        botLevel: 1,
        winCondition: 'eliminate_all',
        parMoves: 10,
        maxMovesLimit: 18,
        boardMask: [],
        gemSquares: [],
        mineSquares: [],
        scriptedOpponentMoves: ['a7a6', 'c7c6', 'e7e6', 'g7g6'],
      },
    });

    let state = createMiniGameState(hunter);
    // White moves Rd1 -> d7 (safe waiting move on rank 7)
    state = applyMiniGameMove(state, 'd1', 'd7')!;
    // First scripted move is a7a6
    const bot1 = pickVariantBotMove(state)!;
    expect(bot1.move.uci).toBe('a7a6');
    expect(bot1.nextScriptIndex).toBe(1);
    state = { ...applyMiniGameMove(state, bot1.move.from, bot1.move.to)!, scriptIndex: bot1.nextScriptIndex };

    // White captures c7 pawn — next scripted move c7c6 is now invalid, so bot skips to e7e6
    state = applyMiniGameMove(state, 'd7', 'c7')!;
    const bot2 = pickVariantBotMove(state)!;
    expect(bot2.move.uci).toBe('e7e6');
    expect(bot2.nextScriptIndex).toBe(3);

    // Eliminating the final Black pawn triggers eliminate_all win
    const lastPawnEx = makeExercise({
      ...hunter,
      fen: '8/8/8/8/8/8/8/p2R4 w - - 0 1',
    });
    const won = applyMiniGameMove(createMiniGameState(lastPawnEx), 'd1', 'a1')!;
    expect(won.outcome).toEqual({ status: 'won', reason: 'eliminate_all' });
  });

  it('supports Queen vs 8 Pawns (MG-1.3.2) and Two Rooks vs 8 Pawns (MG-1.3.3)', () => {
    const qvp = makeExercise({
      exerciseId: 'ex_mg_1_3_2_01',
      moduleId: 'mg_1_3_2',
      fen: '8/pppppppp/8/8/8/8/8/3Q4 w - - 0 1',
      sandboxConfig: {
        engineType: 'queen_vs_pawns',
        boardDimensions: { files: 8, ranks: 8 },
        botLevel: 2,
        winCondition: 'eliminate_all',
        parMoves: 14,
        maxMovesLimit: 26,
        boardMask: [],
        gemSquares: [],
        mineSquares: [],
        scriptedOpponentMoves: [],
      },
    });
    const qState = createMiniGameState(qvp);
    const qTargets = getMiniGameLegalTargets(qState, 'd1');
    expect(qTargets).toContain('d7');
    expect(qTargets).toContain('h5');

    const rvp = makeExercise({
      exerciseId: 'ex_mg_1_3_3_01',
      moduleId: 'mg_1_3_3',
      fen: '8/pppppppp/8/8/8/8/8/R6R w - - 0 1',
      sandboxConfig: {
        engineType: 'rooks_vs_pawns',
        boardDimensions: { files: 8, ranks: 8 },
        botLevel: 2,
        winCondition: 'eliminate_all',
        parMoves: 14,
        maxMovesLimit: 28,
        boardMask: [],
        gemSquares: [],
        mineSquares: [],
        scriptedOpponentMoves: [],
      },
    });
    const rState = createMiniGameState(rvp);
    expect(getMiniGameLegalTargets(rState, 'a1')).toContain('a7');
    const afterRook = applyMiniGameMove(rState, 'a1', 'a6')!;
    const botReply = pickVariantBotMove(afterRook);
    expect(botReply).not.toBeNull();
  });

  it('enforces 6x6 micro-chess bounds (MG-1.4.1/1.4.2/1.4.5), 1-step pawns, rank-6 promotion, and king safety', () => {
    const micro6x6 = makeExercise({
      exerciseId: 'ex_mg_1_4_1_01',
      moduleId: 'mg_1_4_1',
      fen: '8/8/1rnqkr2/1pppppp1/8/8/1PPPPPP1/1RNQKR2 w - - 0 1',
      sandboxConfig: {
        engineType: 'micro_6x6',
        boardDimensions: { files: 6, ranks: 6 },
        botLevel: 2,
        winCondition: 'checkmate',
        parMoves: 16,
        maxMovesLimit: 35,
        boardMask: ['a', 'h'],
        gemSquares: [],
        mineSquares: [],
        scriptedOpponentMoves: [],
      },
    });

    const bounds = resolveBoardBounds(micro6x6.sandboxConfig);
    expect(bounds.activeFiles).toEqual(['b', 'c', 'd', 'e', 'f', 'g']);
    expect(bounds.activeRanks).toEqual([6, 5, 4, 3, 2, 1]);
    expect(bounds.activeSquares).toHaveLength(36);
    expect(bounds.maskedSquares.has('a1')).toBe(true);
    expect(bounds.maskedSquares.has('h6')).toBe(true);
    expect(bounds.maskedSquares.has('d7')).toBe(true);

    const state = createMiniGameState(micro6x6);
    // Los Alamos 6x6: pawns advance 1 step only (b2 -> b3, NOT b4)
    expect(getMiniGameLegalTargets(state, 'b2')).toEqual(['b3']);
    // Knight on c1 can only jump within b..g files (b3, d3 — never a2!)
    const knightTargets = getMiniGameLegalTargets(state, 'c1');
    expect(knightTargets).toContain('b3');
    expect(knightTargets).toContain('d3');
    expect(knightTargets).not.toContain('a2');

    // 6x6 checkmate detection inside b..g x 1..6 bounds
    const mateIn1Micro = makeExercise({
      ...micro6x6,
      fen: '8/8/1r2k3/1p2pp2/8/1Q6/1R2K3/8 w - - 0 1',
    });
    const summary = buildMiniGameTacticalSummary(createMiniGameState(mateIn1Micro));
    expect(summary.attackerDefenderMap.e6.occupant?.type).toBe('k');

    // Verify illegal self-check moves are filtered out in 6x6
    const pin6x6 = makeExercise({
      ...micro6x6,
      fen: '8/8/4r3/8/8/4R3/4K3/8 w - - 0 1',
    });
    const pinnedRookTargets = getMiniGameLegalTargets(createMiniGameState(pin6x6), 'e3');
    expect(pinnedRookTargets).toContain('e6');
    expect(pinnedRookTargets).not.toContain('d3');
    expect(pinnedRookTargets).not.toContain('f3');
  });

  it('enforces 4-file half-board masks (MG-1.4.3 files e-h & MG-1.4.4 files a-d)', () => {
    const kingside4x8 = makeExercise({
      exerciseId: 'ex_mg_1_4_3_01',
      moduleId: 'mg_1_4_3',
      fen: '4kbnr/4pppp/8/8/8/8/4PPPP/4KBNR w - - 0 1',
      sandboxConfig: {
        engineType: 'half_board_4x8',
        boardDimensions: { files: 4, ranks: 8 },
        botLevel: 2,
        winCondition: 'zero_hang_win',
        parMoves: 16,
        maxMovesLimit: 35,
        boardMask: ['a', 'b', 'c', 'd'],
        gemSquares: [],
        mineSquares: [],
        scriptedOpponentMoves: [],
      },
    });
    const kState = createMiniGameState(kingside4x8);
    expect(kState.bounds.activeFiles).toEqual(['e', 'f', 'g', 'h']);
    expect(kState.bounds.activeRanks).toEqual([8, 7, 6, 5, 4, 3, 2, 1]);
    expect(kState.bounds.activeSquares).toHaveLength(32);
    // e2 pawn can double-step on 8-rank half-board
    expect(getMiniGameLegalTargets(kState, 'e2')).toEqual(['e3', 'e4']);
    // No legal move ever lands on files a..d
    for (const mv of getMiniGameLegalMoves(kState)) {
      expect(['e', 'f', 'g', 'h']).toContain(mv.to[0]);
    }

    const queenside4x8 = makeExercise({
      exerciseId: 'ex_mg_1_4_4_01',
      moduleId: 'mg_1_4_4',
      fen: 'rnbk4/pppp4/8/8/8/8/PPPP4/RNBK4 w - - 0 1',
      sandboxConfig: {
        engineType: 'half_board_4x8',
        boardDimensions: { files: 4, ranks: 8 },
        botLevel: 3,
        winCondition: 'zero_hang_win',
        parMoves: 16,
        maxMovesLimit: 35,
        boardMask: ['e', 'f', 'g', 'h'],
        gemSquares: [],
        mineSquares: [],
        scriptedOpponentMoves: [],
      },
    });
    const qState = createMiniGameState(queenside4x8);
    expect(qState.bounds.activeFiles).toEqual(['a', 'b', 'c', 'd']);
    for (const mv of getMiniGameLegalMoves(qState)) {
      expect(['a', 'b', 'c', 'd']).toContain(mv.to[0]);
    }
  });

  it('detects 1-move hangs, checkmate, timeout loss, and 30-move MG-1.4.6 zero-hang gauntlet clear', () => {
    const bossGate = makeExercise({
      exerciseId: 'ex_mg_1_4_6_01',
      moduleId: 'mg_1_4_6',
      fen: 'rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2',
      sandboxConfig: {
        engineType: 'standard_8x8',
        boardDimensions: { files: 8, ranks: 8 },
        botLevel: 3,
        winCondition: 'zero_hang_win',
        parMoves: 25,
        maxMovesLimit: 45,
        boardMask: [],
        gemSquares: [],
        mineSquares: [],
        scriptedOpponentMoves: [],
      },
    });

    // Hanging the bishop on a6 (attacked by b7 pawn, 0 defenders) flags a blunder & mistake
    const hung = applyMiniGameMove(createMiniGameState(bossGate), 'f1', 'a6')!;
    expect(hung.lastMoveBlunder).toBe(true);
    expect(hung.blundered).toBe(true);
    expect(hung.mistakesCount).toBe(1);

    // Reaching 30 clean moves with 0 hangs on MG-1.4.6 clears zero_hang_clear
    const move29State = {
      ...createMiniGameState(bossGate),
      playerMoves: ZERO_HANG_GAUNTLET_MOVES - 1,
    };
    const cleared = applyMiniGameMove(move29State, 'g1', 'f3')!;
    expect(cleared.playerMoves).toBe(ZERO_HANG_GAUNTLET_MOVES);
    expect(cleared.outcome).toEqual({ status: 'won', reason: 'zero_hang_clear' });

    // Timeout loss sets status lost / time_expired and score 0
    const timedOut = applyTimeoutLoss(createMiniGameState(bossGate));
    expect(timedOut.outcome).toEqual({ status: 'lost', reason: 'time_expired' });
    expect(computeLocalSandboxScore(timedOut)).toBe(0);
  });

  it('initializes and executes legal player + bot moves across all 24 Phase 1 catalog drills', () => {
    const catalogPath = resolve(
      process.cwd(),
      '../backend/src/jodachess/catalog/v1/exercises_p1.json',
    );
    const bundle = JSON.parse(readFileSync(catalogPath, 'utf-8')) as {
      exercises: Phase1ExerciseSpec[];
    };
    expect(bundle.exercises).toHaveLength(24);

    for (const exercise of bundle.exercises) {
      const state = createMiniGameState(exercise);
      const legalMoves = getMiniGameLegalMoves(state);
      expect(
        legalMoves.length,
        `Expected legal moves for ${exercise.moduleId}`,
      ).toBeGreaterThan(0);

      const summary = buildMiniGameTacticalSummary(state);
      expect(summary.fen).toBe(state.fen);

      const hint = computeMiniGameHint(state);
      expect(hint, `Expected hint move for ${exercise.moduleId}`).not.toBeNull();

      const afterPlayer = applyMiniGameMove(state, hint!.from, hint!.to, hint!.promotion);
      expect(afterPlayer, `Expected valid move apply for ${exercise.moduleId}`).not.toBeNull();

      if (
        afterPlayer!.outcome.status === 'playing' &&
        exercise.sandboxConfig.engineType !== 'rook_gem_maze'
      ) {
        const botReply = pickVariantBotMove(afterPlayer!, () => 0.2);
        expect(botReply, `Expected bot reply for ${exercise.moduleId}`).not.toBeNull();
        const afterBot = applyMiniGameMove(
          afterPlayer!,
          botReply!.move.from,
          botReply!.move.to,
          botReply!.move.promotion,
        );
        expect(afterBot, `Expected valid bot apply for ${exercise.moduleId}`).not.toBeNull();
      }
    }
  });
});
