"""Verified Phase 3 Endgame exercise bank (24 modules, 218 distinct-FEN items, #56)."""

from __future__ import annotations

from jodachess.domain.catalog_schemas import (
    BoardDimensions,
    EndgameCategory,
    ExercisesPhase3CatalogFile,
    LocalizedText,
    Phase3ExerciseMode,
    Phase3ExerciseSpec,
    PlayerColor,
    PuzzleSolutionTree,
    SandboxConfig,
    SandboxWinCondition,
)


def _turn_of(fen: str) -> PlayerColor:
    """Extract side-to-move ('w' or 'b') from a standard FEN string."""
    return "b" if fen.split()[1] == "b" else "w"


def _p3_puzzle(
    module_id: str,
    idx: int,
    *,
    mode: Phase3ExerciseMode,
    fen: str,
    uci_moves: list[str],
    category: EndgameCategory,
    tags: list[str],
    rating: int,
    en_prompt: str,
    uk_prompt: str,
    en_hint: str | None = None,
    uk_hint: str | None = None,
    alt_moves: list[str] | None = None,
    time_limit_sec: int = 45,
    remedial_module_id: str | None = None,
) -> Phase3ExerciseSpec:
    """Construct one validated Phase 3 puzzle exercise."""
    hint = (
        LocalizedText(en=en_hint, uk=uk_hint)
        if mode == "PUZZLE_GUIDED" and en_hint is not None and uk_hint is not None
        else None
    )
    return Phase3ExerciseSpec(
        exercise_id=f"ex_{module_id}_{idx:03d}",
        module_id=module_id,
        phase_id="phase_3",
        mode=mode,
        source="jodachess_original",
        fen=fen,
        player_color=_turn_of(fen),
        theme_tags=tags,
        rating_band=rating,
        prompt=LocalizedText(en=en_prompt, uk=uk_prompt),
        hint_text=hint,
        time_limit_sec=time_limit_sec,
        endgame_category=category,
        solution_tree=PuzzleSolutionTree(
            uci_moves=uci_moves,
            alt_winning_moves=alt_moves or [],
            max_points=10,
            remedial_module_id=remedial_module_id,
        ),
    )


def _p3_sandbox(
    module_id: str,
    idx: int,
    *,
    fen: str,
    win_condition: SandboxWinCondition,
    category: EndgameCategory,
    tags: list[str],
    rating: int,
    bot_level: int,
    en_prompt: str,
    uk_prompt: str,
    par_moves: int | None = 16,
    max_moves_limit: int | None = 35,
    time_limit_sec: int = 120,
    draw_eval_band_cp: int | None = None,
    draw_survive_moves: int | None = None,
    randomize_orientation: bool = False,
) -> Phase3ExerciseSpec:
    """Construct one validated Phase 3 live endgame sparring exercise."""
    is_draw = win_condition == "hold_draw"
    return Phase3ExerciseSpec(
        exercise_id=f"ex_{module_id}_{idx:03d}",
        module_id=module_id,
        phase_id="phase_3",
        mode="SANDBOX_DRILL",
        source="jodachess_original",
        fen=fen,
        player_color=_turn_of(fen),
        theme_tags=tags,
        rating_band=rating,
        prompt=LocalizedText(en=en_prompt, uk=uk_prompt),
        hint_text=None,
        time_limit_sec=time_limit_sec,
        endgame_category=category,
        sandbox_config=SandboxConfig(
            engine_type="standard_8x8",
            board_dimensions=BoardDimensions(files=8, ranks=8),
            bot_level=bot_level,
            win_condition=win_condition,
            par_moves=None if is_draw else par_moves,
            max_moves_limit=None if is_draw else max_moves_limit,
            draw_eval_band_cp=(draw_eval_band_cp or 50) if is_draw else None,
            draw_survive_moves=(draw_survive_moves or 20) if is_draw else None,
            randomize_orientation=randomize_orientation,
        ),
    )


def _build_tier_3_1() -> list[Phase3ExerciseSpec]:
    """Tier 3.1: Silman Part 1 — Square Rule, Outside Passers, Stalemates, Basic Mates."""
    out: list[Phase3ExerciseSpec] = []

    # EG-3.1.1: Rule of the Square (10 PUZZLE_DIAGNOSTIC + 4 SANDBOX_DRILL = 14)
    sq_puzzles: list[tuple[str, list[str], list[str], str, str]] = [
        (
            "8/8/8/P7/6k1/8/8/6K1 w - - 0 1",
            ["a5a6"],
            [],
            "Black's king is outside the square. Push the unstoppable passer.",
            "Чорний король поза квадратом. Просуньте нестримного прохідного.",
        ),
        (
            "8/8/8/7P/2k5/8/8/2K5 w - - 0 1",
            ["h5h6"],
            [],
            "Apply the Rule of the Square on the h-file and sprint to h8.",
            "Застосуйте правило квадрата на вертикалі h та біжіть до h8.",
        ),
        (
            "8/8/1P6/8/5k2/8/8/5K2 w - - 0 1",
            ["b6b7"],
            [],
            "The b6 pawn is only two steps from promotion. Push decisively.",
            "Пішак b6 за два кроки від перетворення. Штовхайте вперед.",
        ),
        (
            "8/8/6P1/8/1k6/8/8/1K6 w - - 0 1",
            ["g6g7"],
            [],
            "Black cannot enter the square of the g-pawn. Advance immediately.",
            "Чорні не встигають у квадрат пішака g. Просувайте негайно.",
        ),
        (
            "8/8/8/8/P7/6k1/8/7K w - - 0 1",
            ["a4a5"],
            [],
            "Check the square from a4—Black's king on g3 is too far. Push a5.",
            "Перевірте квадрат від a4 — король на g3 занадто далеко. Грайте a5.",
        ),
        (
            "8/8/8/8/p7/8/4K3/7k w - - 0 1",
            ["e2d3"],
            ["e2d2"],
            "Enter the square of Black's a4 pawn before it runs away.",
            "Ступіть у квадрат чорного пішака a4, перш ніж він утече.",
        ),
        (
            "8/8/8/8/7p/8/3K4/k7 w - - 0 1",
            ["d2e3"],
            ["d2e2"],
            "Step inside the square of Black's h4 pawn on this exact move.",
            "Ступіть у квадрат чорного пішака h4 саме цим ходом.",
        ),
        (
            "k7/8/8/1p6/8/8/6K1/8 w - - 0 1",
            ["g2f3"],
            ["g2f2"],
            "Black's b5 pawn threatens to escape. Enter its square right now.",
            "Чорний пішак b5 загрожує втекти. Зайдіть у його квадрат зараз.",
        ),
        (
            "6k1/8/8/8/p7/8/7K/8 b - - 0 1",
            ["a4a3"],
            [],
            "White's king on h2 is outside the square. Push your passed a-pawn.",
            "Білий король на h2 поза квадратом. Просувайте прохідного пішака a.",
        ),
        (
            "1k6/8/8/8/7p/8/2K5/8 b - - 0 1",
            ["h4h3"],
            [],
            "White's king on c2 cannot catch your h-pawn. Advance h4-h3.",
            "Білий король на c2 не наздожене пішака h. Грайте h4-h3.",
        ),
    ]
    for i, (fen, moves, alts, en_p, uk_p) in enumerate(sq_puzzles, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_1_1",
                i,
                mode="PUZZLE_DIAGNOSTIC",
                fen=fen,
                uci_moves=moves,
                alt_moves=alts,
                category="pawn",
                tags=["ruleOfSquare", "passedPawn"],
                rating=1150 + i * 10,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=20,
            )
        )
    sq_sandboxes: list[tuple[str, str, str]] = [
        (
            "8/8/8/P7/8/6k1/8/6K1 w - - 0 1",
            "Convert your unstoppable passed a-pawn into a queen cleanly.",
            "Проведіть нестримного прохідного пішака a у ферзі.",
        ),
        (
            "8/8/8/7P/1k6/8/8/1K6 w - - 0 1",
            "Outrun Black's king and promote your h-pawn without hesitation.",
            "Випередьте чорного короля та проведіть пішака h у ферзі.",
        ),
        (
            "8/8/8/8/1P6/7k/8/5K2 w - - 0 1",
            "Calculate the pawn race and promote your b-pawn first.",
            "Розрахуйте перегони пішаків і першим проведіть пішака b.",
        ),
        (
            "8/8/8/2P5/7k/8/8/5K2 w - - 0 1",
            "Push the passed c-pawn outside Black's square to promotion.",
            "Просуньте прохідного пішака c поза квадратом чорного короля.",
        ),
    ]
    for offset, (fen, en_p, uk_p) in enumerate(sq_sandboxes, start=11):
        out.append(
            _p3_sandbox(
                "eg_3_1_1",
                offset,
                fen=fen,
                win_condition="promotion",
                category="pawn",
                tags=["ruleOfSquare", "pawnRace"],
                rating=1200,
                bot_level=5,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=6,
                max_moves_limit=15,
                time_limit_sec=60,
            )
        )

    # EG-3.1.2: Protected & Outside Passed Pawns (6 SANDBOX_DRILL)
    outside_fens: list[tuple[str, str, str]] = [
        (
            "8/5pp1/4k3/8/P7/8/5PPP/4K3 w - - 0 1",
            "Use your outside a-pawn as a decoy, raid the kingside, and promote.",
            "Використайте крайнього пішака a як приманку, заберіть фланг і проведіть ферзя.",
        ),
        (
            "8/1pp5/3k4/8/7P/8/1PP5/3K4 w - - 0 1",
            "Lure Black's king toward the h-pawn and invade the queenside pawns.",
            "Заманюйте чорного короля до пішака h і атакуйте ферзевий фланг.",
        ),
        (
            "8/5ppp/3k4/8/1P6/8/5PPP/3K4 w - - 0 1",
            "Advance the outside b-pawn to deflect Black's king and win the kingside.",
            "Просувайте віддаленого пішака b, щоб відволікти короля і виграти фланг.",
        ),
        (
            "8/ppp5/4k3/8/6P1/8/PPP5/4K3 w - - 0 1",
            "Push your outside g-pawn to pull Black's king away from the queenside.",
            "Штовхайте віддаленого пішака g, щоб відтягнути чорного короля.",
        ),
        (
            "8/5pp1/5k2/2P5/1P6/8/5PP1/4K3 w - - 0 1",
            "Your protected passed c-pawn ties down Black's king. Invade and promote.",
            "Захищений прохідний c сковує чорного короля. Вторгайтеся й перемагайте.",
        ),
        (
            "8/1pp5/2k5/5P2/6P1/8/1PP5/4K3 w - - 0 1",
            "Leverage your protected passed f-pawn to march your king to the queenside.",
            "Спирайтеся на захищеного прохідного f, щоб провести короля на інший фланг.",
        ),
    ]
    for i, (fen, en_p, uk_p) in enumerate(outside_fens, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_1_2",
                i,
                fen=fen,
                win_condition="promotion",
                category="pawn",
                tags=["outsidePassedPawn", "decoy"],
                rating=1200 + i * 15,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=18,
                max_moves_limit=40,
                time_limit_sec=180,
            )
        )

    # EG-3.1.3: Stalemate Traps & Desperado Escapes (12 PUZZLE_DIAGNOSTIC, zero hints)
    stalemate_puzzles: list[tuple[str, list[str], str, str]] = [
        (
            "7k/8/5K2/6Q1/8/8/8/8 w - - 0 1",
            ["g5g7"],
            "Avoid Qg6 stalemate—deliver checkmate immediately.",
            "Уникніть пату Qg6 — поставте мат негайно.",
        ),
        (
            "k7/8/2K5/1Q6/8/8/8/8 w - - 0 1",
            ["b5b7"],
            "Do not stalemate Black on a8—find checkmate in one.",
            "Не поставте чорним пат на a8 — знайдіть мат в один хід.",
        ),
        (
            "7k/5K2/8/6Q1/8/8/8/8 w - - 0 1",
            ["g5g7"],
            "Find the crisp queen checkmate without allowing stalemate.",
            "Знайдіть чіткий мат ферзем без випадкового пату.",
        ),
        (
            "k7/2K5/8/1Q6/8/8/8/8 w - - 0 1",
            ["b5b7"],
            "Checkmate cleanly instead of cutting off Black's last move.",
            "Поставте чистий мат замість перекриття останнього ходу чорних.",
        ),
        (
            "5k2/5P2/5K2/8/8/8/8/4Q3 w - - 0 1",
            ["e1e8"],
            "Finish cleanly with back-rank mate instead of pushing into stalemate.",
            "Завершіть партію матом по 8-й лінії замість патової помилки.",
        ),
        (
            "8/8/8/8/8/5qk1/R7/7K w - - 0 1",
            ["a2g2"],
            "Desperado rook! Sacrifice on g2 to force immediate stalemate.",
            "Відчайдушна тура! Пожертвуйте її на g2 для негайного пату.",
        ),
        (
            "8/8/8/8/8/1kq5/7R/K7 w - - 0 1",
            ["h2b2"],
            "Your king on a1 has no moves. Force stalemate with a rook sacrifice.",
            "У вашого короля на a1 немає ходів. Форсуйте пат жертвою тури.",
        ),
        (
            "7k/5Q2/8/6K1/8/8/8/8 w - - 0 1",
            ["f7e7"],
            "Avoid Kg6 stalemate! Keep the king safe and restrict Black cleanly.",
            "Уникніть пату Kg6! Обмежте чорного короля без патової помилки.",
        ),
        (
            "7K/5k2/5p2/8/8/8/6R1/5q2 w - - 0 1",
            ["g2g7"],
            "Your king is boxed on h8. Check on g7 as a desperado rook!",
            "Ваш король замкнений на h8. Дайте відчайдушний шах на g7!",
        ),
        (
            "K7/2k5/2p5/8/8/8/1R6/2q5 w - - 0 1",
            ["b2b7"],
            "Check with the desperado rook on b7 to chase perpetual stalemate.",
            "Дайте шах відчайдушною турою на b7 заради патового порятунку.",
        ),
        (
            "6k1/5ppp/8/8/8/5Q2/5qPK/8 w - - 0 1",
            ["f3f2"],
            "Win the undefended queen cleanly without falling for a trap.",
            "Заберіть незахищеного ферзя чисто без пасток.",
        ),
        (
            "8/8/8/8/8/6k1/5p2/5R1K w - - 0 1",
            ["f1f2"],
            "Eliminate the dangerous f2 pawn immediately before promotion.",
            "Негайно знищіть небезпечного пішака f2 перед перетворенням.",
        ),
    ]
    for i, (fen, moves, en_p, uk_p) in enumerate(stalemate_puzzles, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_1_3",
                i,
                mode="PUZZLE_DIAGNOSTIC",
                fen=fen,
                uci_moves=moves,
                category="theoretical_draw",
                tags=["stalemate", "desperado"],
                rating=1180 + i * 12,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=25,
            )
        )

    # EG-3.1.4: Basic Mates Under Clock Pressure (6 SANDBOX_DRILL: 3 K+Q, 3 K+R)
    basic_mates: list[tuple[str, EndgameCategory, int, int, str, str]] = [
        (
            "8/8/4k3/8/8/2Q5/4K3/8 w - - 0 1",
            "queen",
            10,
            20,
            "Deliver K+Q vs. K checkmate cleanly under clock pressure without stalemate.",
            "Поставте чистий мат К+Ф проти К під тиском часу без пату.",
        ),
        (
            "8/2k5/8/8/8/5Q2/8/6K1 w - - 0 1",
            "queen",
            11,
            22,
            "Drive Black's king to the edge with knight's-opposition technique and mate.",
            "Заженіть чорного короля на край методом коня і поставте мат.",
        ),
        (
            "8/8/8/3k4/8/8/1K6/6Q1 w - - 0 1",
            "queen",
            11,
            22,
            "Coordinate queen and king rapidly to deliver mate before the clock runs out.",
            "Швидко скоординуйте ферзя й короля для мату без втрати часу.",
        ),
        (
            "8/8/4k3/8/8/8/3K4/R7 w - - 0 1",
            "rook",
            16,
            32,
            "Shrink the box with your rook and king to checkmate Black efficiently.",
            "Стискайте коробку турою й королем для швидкого мату.",
        ),
        (
            "8/8/8/4k3/8/1R6/8/5K2 w - - 0 1",
            "rook",
            16,
            32,
            "Use opposition and waiting moves to force K+R vs. K checkmate.",
            "Використайте опозицію та вичікувальні ходи для мату К+Т проти К.",
        ),
        (
            "8/5k2/8/8/2K5/8/8/7R w - - 0 1",
            "rook",
            15,
            30,
            "Trap Black's king on the back rank and finish with a crisp rook mate.",
            "Притисніть чорного короля до краю та завершіть чистим матом турою.",
        ),
    ]
    for i, (fen, cat, par, max_m, en_p, uk_p) in enumerate(basic_mates, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_1_4",
                i,
                fen=fen,
                win_condition="checkmate",
                category=cat,
                tags=["basicMate", "clockEfficiency"],
                rating=1150 + i * 15,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=par,
                max_moves_limit=max_m,
                time_limit_sec=90,
            )
        )

    # EG-3.1.5: Rook vs. Lone Advanced Pawn (6 SANDBOX_DRILL)
    rvp_fens: list[tuple[str, str, str]] = [
        (
            "8/8/4K3/8/8/2k5/3p4/R7 w - - 0 1",
            "Stop the advanced d2 pawn, bring your king in, and win cleanly.",
            "Зупиніть просунутого пішака d2, підведіть короля та доведіть партію до перемоги.",
        ),
        (
            "8/8/3K4/8/8/4k3/3p4/7R w - - 0 1",
            "Use your rook to freeze Black's pawn while your king marches in.",
            "Зафіксуйте чорного пішака турою, поки ваш король наближається.",
        ),
        (
            "8/8/5K2/8/8/2k5/1p6/R7 w - - 0 1",
            "Cut off Black's king and surround the dangerous b2 pawn.",
            "Відріжте чорного короля та оточіть небезпечного пішака b2.",
        ),
        (
            "8/8/2K5/8/8/5k2/4p3/7R w - - 0 1",
            "Blockade the e2 pawn and coordinate king and rook to win.",
            "Заблокуйте пішака e2 та скоординуйте короля з турою для виграшу.",
        ),
        (
            "8/8/4K3/8/2k5/2p5/8/R7 w - - 0 1",
            "Cut off the enemy king from the c3 pawn and win the endgame.",
            "Відріжте ворожого короля від пішака c3 та виграйте ендшпіль.",
        ),
        (
            "8/8/3K4/8/5k2/5p2/8/7R w - - 0 1",
            "Shoulder Black's king away from the f3 pawn and convert K+R vs. K.",
            "Відтісніть чорного короля плечем від пішака f3 і доведіть до мату.",
        ),
    ]
    for i, (fen, en_p, uk_p) in enumerate(rvp_fens, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_1_5",
                i,
                fen=fen,
                win_condition="checkmate",
                category="rook",
                tags=["rookVsPawn", "cutoff", "shoulder"],
                rating=1240 + i * 15,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=20,
                max_moves_limit=42,
                time_limit_sec=150,
            )
        )

    # EG-3.1.6: Tier 3.1 Endgame Survival Mix (8 PUZZLE_DIAGNOSTIC + 4 SANDBOX_DRILL = 12)
    t31_diag: list[tuple[str, list[str], list[str], EndgameCategory, str, str, str]] = [
        (
            "8/8/8/2P5/7k/8/8/6K1 w - - 0 1",
            ["c5c6"],
            [],
            "pawn",
            "eg_3_1_1",
            "Evaluate the square instantly and play the winning move.",
            "Миттєво оцініть квадрат пішака і зробіть виграшний хід.",
        ),
        (
            "k7/8/8/8/2p5/8/6K1/8 w - - 0 1",
            ["g2f3"],
            ["g2f2"],
            "pawn",
            "eg_3_1_1",
            "Find the only king direction that catches Black's passed pawn.",
            "Знайдіть точний хід королем, щоб наздогнати прохідного пішака.",
        ),
        (
            "7k/8/5K2/4Q3/8/8/8/8 w - - 0 1",
            ["e5e8"],
            ["e5h5"],
            "queen",
            "eg_3_1_3",
            "Play a winning check—avoid any careless stalemate trap.",
            "Дайте виграшний шах, уникаючи будь-якої патової помилки.",
        ),
        (
            "8/8/8/8/8/5qk1/1R6/7K w - - 0 1",
            ["b2g2"],
            [],
            "theoretical_draw",
            "eg_3_1_3",
            "Save the lost endgame with a desperado rook sacrifice.",
            "Врятуйте програний ендшпіль відчайдушною жертвою тури.",
        ),
        (
            "k7/1R6/1K6/8/8/8/8/8 w - - 0 1",
            ["b7a7"],
            ["b7b8"],
            "rook",
            "eg_3_1_4",
            "Finish this basic rook endgame immediately with checkmate.",
            "Завершіть цей базовий туровий ендшпіль негайним матом.",
        ),
        (
            "8/8/5K2/8/8/8/2pk4/7R w - - 0 1",
            ["h1h2"],
            [],
            "rook",
            "eg_3_1_5",
            "Pin the advanced pawn along the 2nd rank to prevent promotion.",
            "Зв'яжіть просунутого пішака по 2-й лінії, зупинивши перетворення.",
        ),
        (
            "1k6/8/8/8/6p1/8/1K6/8 b - - 0 1",
            ["g4g3"],
            [],
            "pawn",
            "eg_3_1_1",
            "Is White inside your pawn's square? Execute the right decision.",
            "Чи встигає білий король у квадрат? Прийміть правильне рішення.",
        ),
        (
            "8/8/8/8/8/2kq4/6R1/K7 w - - 0 1",
            ["g2c2"],
            [],
            "theoretical_draw",
            "eg_3_1_3",
            "Spot the exact desperado check that forces stalemate.",
            "Знайдіть точний відчайдушний шах, що форсує пат.",
        ),
    ]
    for i, (fen, moves, alts, cat, rem, en_p, uk_p) in enumerate(t31_diag, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_1_6",
                i,
                mode="PUZZLE_DIAGNOSTIC",
                fen=fen,
                uci_moves=moves,
                alt_moves=alts,
                category=cat,
                tags=["tier31Mix", "endgameDiagnostic"],
                rating=1250 + i * 10,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=30,
                remedial_module_id=rem,
            )
        )
    t31_sandboxes: list[tuple[str, SandboxWinCondition, EndgameCategory, str, str]] = [
        (
            "8/5pp1/4k3/8/1P6/8/5PPP/4K3 w - - 0 1",
            "promotion",
            "pawn",
            "Convert the outside passed pawn advantage cleanly.",
            "Реалізуйте перевагу віддаленого прохідного пішака.",
        ),
        (
            "8/8/3k4/8/8/5Q2/3K4/8 w - - 0 1",
            "checkmate",
            "queen",
            "Deliver fast K+Q vs. K checkmate with zero stalemate errors.",
            "Поставте швидкий мат К+Ф проти К без патових помилок.",
        ),
        (
            "8/8/5k2/8/2K5/8/8/R7 w - - 0 1",
            "checkmate",
            "rook",
            "Box in Black's king and execute K+R vs. K checkmate.",
            "Затисніть чорного короля в коробку й поставте мат турою.",
        ),
        (
            "8/8/4K3/8/8/1k6/2p5/7R w - - 0 1",
            "checkmate",
            "rook",
            "Neutralize the c2 pawn with your rook and king, then checkmate.",
            "Нейтралізуйте пішака c2 турою й королем та поставте мат.",
        ),
    ]
    for offset, (fen, wc, cat, en_p, uk_p) in enumerate(t31_sandboxes, start=9):
        out.append(
            _p3_sandbox(
                "eg_3_1_6",
                offset,
                fen=fen,
                win_condition=wc,
                category=cat,
                tags=["tier31Mix", "sparring"],
                rating=1290,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=18,
                max_moves_limit=40,
                time_limit_sec=120,
            )
        )
    return out


def _build_tier_3_2() -> list[Phase3ExerciseSpec]:
    """Tier 3.2: Silman Part 2 — Opposition, Key Squares, K+P Win/Draw, Rook Pawns."""
    out: list[Phase3ExerciseSpec] = []

    # EG-3.2.1: Direct & Distant Opposition (12 PUZZLE_GUIDED with hints)
    opp_puzzles: list[tuple[str, list[str], str, str, str, str]] = [
        (
            "8/4k3/8/3K4/4P3/8/8/8 w - - 0 1",
            ["d5e5"],
            "Seize direct vertical opposition against Black's king.",
            "Захопіть пряму вертикальну опозицію проти чорного короля.",
            "Step directly opposite Ke7 on the e-file.",
            "Станьте прямо навпроти Ke7 по вертикалі e.",
        ),
        (
            "8/3k4/8/4K3/3P4/8/8/8 w - - 0 1",
            ["e5d5"],
            "Take direct opposition on the d-file to force Black aside.",
            "Візьміть пряму опозицію на вертикалі d, витісняючи чорних.",
            "Move your king from e5 to d5 facing Kd7.",
            "Переведіть короля з e5 на d5 навпроти Kd7.",
        ),
        (
            "8/2k5/8/3K4/2P5/8/8/8 w - - 0 1",
            ["d5c5"],
            "Claim direct opposition ahead of your c-pawn.",
            "Захопіть пряму опозицію попереду свого пішака c.",
            "Step onto c5 with one empty square between kings.",
            "Станьте на c5 з одним порожнім полем між королями.",
        ),
        (
            "8/5k2/8/4K3/5P2/8/8/8 w - - 0 1",
            ["e5f5"],
            "Step into direct opposition on the f-file.",
            "Займіть пряму опозицію на вертикалі f.",
            "Place your king on f5 directly facing Kf7.",
            "Поставте короля на f5 прямо навпроти Kf7.",
        ),
        (
            "8/8/3k4/8/2K5/3P4/8/8 w - - 0 1",
            ["c4d4"],
            "Take direct opposition on d4 to outflank on the next move.",
            "Візьміть пряму опозицію на d4, готуючи обхід наступним ходом.",
            "Align your king on the d-file facing Kd6.",
            "Вирівняйте короля на вертикалі d навпроти Kd6.",
        ),
        (
            "8/8/5k2/8/4K3/5P2/8/8 w - - 0 1",
            ["e4f4"],
            "Establish direct opposition on f4 ahead of your f-pawn.",
            "Встановіть пряму опозицію на f4 попереду пішака f.",
            "Step from e4 to f4 directly opposite Kf6.",
            "Зіграйте королем з e4 на f4 навпроти Kf6.",
        ),
        (
            "4k3/8/8/8/3K4/8/4P3/8 w - - 0 1",
            ["d4e4"],
            "Claim distant opposition (3 empty squares: e5, e6, e7) on the e-file.",
            "Захопіть дальню опозицію (3 поля: e5, e6, e7) на вертикалі e.",
            "Step onto e4 directly facing Ke8 with three empty squares between.",
            "Станьте на e4 навпроти Ke8 — між королями три порожні поля.",
        ),
        (
            "3k4/8/8/8/2K5/8/3P4/8 w - - 0 1",
            ["c4d4"],
            "Claim distant opposition (3 empty squares: d5, d6, d7) on the d-file.",
            "Захопіть дальню опозицію (3 поля: d5, d6, d7) на вертикалі d.",
            "Step to d4 directly opposite Kd8 with three squares between.",
            "Станьте на d4 навпроти Kd8 — між королями рівно три поля.",
        ),
        (
            "5k2/8/8/8/4K3/8/5P2/8 w - - 0 1",
            ["e4f4"],
            "Seize distant opposition on the f-file (3 squares apart).",
            "Захопіть дальню опозицію на вертикалі f (три поля між королями).",
            "Move your king from e4 to f4 facing Kf8.",
            "Переведіть короля з e4 на f4 навпроти Kf8.",
        ),
        (
            "2k5/8/8/8/3K4/8/2P5/8 w - - 0 1",
            ["d4c4"],
            "Take distant opposition along the c-file to win the king race.",
            "Візьміть дальню опозицію на вертикалі c, виграючи боротьбу королів.",
            "Step onto c4 leaving c5, c6, c7 between the kings.",
            "Станьте на c4, залишаючи c5, c6, c7 між королями.",
        ),
        (
            "8/4k3/8/8/4K3/8/4P3/8 w - - 0 1",
            ["e4e5"],
            "Step into direct opposition (1 empty square: e6) to push Black back.",
            "Станьте у пряму опозицію (1 поле: e6), щоб відтіснити чорного короля.",
            "Advance your king from e4 to e5 directly opposite Ke7.",
            "Просуньте короля з e4 на e5 прямо навпроти Ke7.",
        ),
        (
            "8/8/8/3k1K2/8/3P4/8/8 b - - 0 1",
            ["d5d6"],
            "Retreat along the d-file so you keep opposition against White's king.",
            "Відступіть по вертикалі d, зберігаючи контроль опозиції.",
            "Step back from d5 to d6 in front of the d-pawn.",
            "Відступіть з d5 на d6 перед пішаком d.",
        ),
    ]
    for i, (fen, moves, en_p, uk_p, en_h, uk_h) in enumerate(opp_puzzles, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_2_1",
                i,
                mode="PUZZLE_GUIDED",
                fen=fen,
                uci_moves=moves,
                category="pawn",
                tags=["opposition", "kingEndgame"],
                rating=1240 + i * 12,
                en_prompt=en_p,
                uk_prompt=uk_p,
                en_hint=en_h,
                uk_hint=uk_h,
                time_limit_sec=35,
            )
        )

    # EG-3.2.2: Key Squares for King + Pawn (12 PUZZLE_GUIDED with hints)
    ks_puzzles: list[tuple[str, list[str], list[str], str, str, str, str]] = [
        (
            "3k4/8/8/4K3/3P4/8/8/8 w - - 0 1",
            ["e5d6"],
            ["e5e6"],
            "Occupy a key square of your d4 pawn (c6, d6, or e6).",
            "Займіть ключове поле вашого пішака d4 (c6, d6 або e6).",
            "Step onto d6 two ranks ahead of your d4 pawn.",
            "Станьте на d6 — через горизонталь перед пішаком d4.",
        ),
        (
            "4k3/8/8/3K4/4P3/8/8/8 w - - 0 1",
            ["d5e6"],
            ["d5d6"],
            "Seize a key square of the e4 pawn to guarantee promotion.",
            "Захопіть ключове поле пішака e4 для гарантованого перетворення.",
            "Move your king from d5 to e6 (or d6).",
            "Переведіть короля з d5 на e6 (або d6).",
        ),
        (
            "2k5/8/8/3K4/2P5/8/8/8 w - - 0 1",
            ["d5c6"],
            ["d5d6"],
            "Occupy a key square (b6, c6, or d6) ahead of your c4 pawn.",
            "Займіть ключове поле (b6, c6 або d6) попереду пішака c4.",
            "Advance your king to c6 or d6.",
            "Просуньте короля на c6 або d6.",
        ),
        (
            "5k2/8/8/4K3/5P2/8/8/8 w - - 0 1",
            ["e5f6"],
            ["e5e6"],
            "Land on a key square of the f4 pawn to clinch the win.",
            "Станьте на ключове поле пішака f4, щоб закріпити виграш.",
            "Step forward from e5 to f6 or e6.",
            "Зробіть крок уперед з e5 на f6 або e6.",
        ),
        (
            "6k1/8/8/5K2/6P1/8/8/8 w - - 0 1",
            ["f5g6"],
            ["f5f6"],
            "Take a key square of the g4 pawn (f6, g6, or h6).",
            "Захопіть ключове поле пішака g4 (f6, g6 або h6).",
            "Advance your king to g6 or f6.",
            "Просуньте короля на g6 або f6.",
        ),
        (
            "1k6/8/8/2K5/1P6/8/8/8 w - - 0 1",
            ["c5b6"],
            ["c5c6"],
            "Claim a key square of the b4 pawn (a6, b6, or c6).",
            "Займіть ключове поле пішака b4 (a6, b6 або c6).",
            "Step onto b6 or c6 ahead of the b-pawn.",
            "Станьте на b6 або c6 попереду пішака b.",
        ),
        (
            "4k3/8/8/8/3K4/4P3/8/8 w - - 0 1",
            ["d4d5"],
            ["d4e5"],
            "Occupy a key square (d5, e5, or f5) two ranks ahead of e3.",
            "Займіть ключове поле (d5, e5 або f5) через лінію перед e3.",
            "Step forward to d5 or e5.",
            "Зробіть крок уперед на d5 або e5.",
        ),
        (
            "3k4/8/8/8/4K3/3P4/8/8 w - - 0 1",
            ["e4d5"],
            ["e4e5"],
            "Seize a key square (c5, d5, or e5) for your d3 pawn.",
            "Захопіть ключове поле (c5, d5 або e5) для пішака d3.",
            "Move your king from e4 to d5 or e5.",
            "Переведіть короля з e4 на d5 або e5.",
        ),
        (
            "5k2/8/8/8/4K3/5P2/8/8 w - - 0 1",
            ["e4f5"],
            ["e4e5"],
            "Take a key square (e5, f5, or g5) two ranks ahead of f3.",
            "Візьміть ключове поле (e5, f5 або g5) перед пішаком f3.",
            "Step to f5 or e5 to dominate the board.",
            "Станьте на f5 або e5, щоб домінувати на дошці.",
        ),
        (
            "2k5/8/8/8/3K4/2P5/8/8 w - - 0 1",
            ["d4c5"],
            ["d4d5"],
            "Step onto a key square (b5, c5, or d5) of the c3 pawn.",
            "Ступіть на ключове поле (b5, c5 або d5) пішака c3.",
            "Advance from d4 to c5 or d5.",
            "Просуньтеся з d4 на c5 або d5.",
        ),
        (
            "4k3/8/8/3KP3/8/8/8/8 w - - 0 1",
            ["d5d6"],
            ["d5e6"],
            "For a 5th-rank pawn, the 6th rank holds the key squares. Step up!",
            "Для пішака на 5-й лінії ключові поля на 6-й. Ступіть вперед!",
            "Move your king to d6 or e6 ahead of the e5 pawn.",
            "Переведіть короля на d6 або e6 попереду пішака e5.",
        ),
        (
            "3k4/8/8/3PK3/8/8/8/8 w - - 0 1",
            ["e5e6"],
            ["e5d6"],
            "Your pawn reached the 5th rank. Occupy a 6th-rank key square now.",
            "Пішак уже на 5-й лінії. Займіть ключове поле на 6-й горизонталі.",
            "Step from e5 to e6 or d6.",
            "Зробіть крок з e5 на e6 або d6.",
        ),
    ]
    for i, (fen, moves, alts, en_p, uk_p, en_h, uk_h) in enumerate(ks_puzzles, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_2_2",
                i,
                mode="PUZZLE_GUIDED",
                fen=fen,
                uci_moves=moves,
                alt_moves=alts,
                category="pawn",
                tags=["keySquares", "kingEndgame"],
                rating=1260 + i * 12,
                en_prompt=en_p,
                uk_prompt=uk_p,
                en_hint=en_h,
                uk_hint=uk_h,
                time_limit_sec=35,
            )
        )

    # EG-3.2.3: Winning K+P vs. K (8 SANDBOX_DRILL, promotion, Lv 6, randomized)
    kp_win_fens: list[tuple[str, str, str]] = [
        (
            "4k3/8/4K3/4P3/8/8/8/8 w - - 0 1",
            "Your king stands on the 6th rank ahead of e5. Outflank and promote.",
            "Ваш король на 6-й лінії перед e5. Обійдіть суперника й проведіть ферзя.",
        ),
        (
            "3k4/8/3K4/3P4/8/8/8/8 w - - 0 1",
            "Outflank Black's king from d6 and escort the d-pawn to d8.",
            "Обійдіть чорного короля з d6 і проведіть пішака d на d8.",
        ),
        (
            "2k5/8/2K5/2P5/8/8/8/8 w - - 0 1",
            "Convert this winning c-pawn endgame without allowing stalemate.",
            "Реалізуйте виграшний ендшпіль із пішаком c без пату.",
        ),
        (
            "5k2/8/5K2/5P2/8/8/8/8 w - - 0 1",
            "Lead with your king on the f-file and promote your f-pawn cleanly.",
            "Ведіть короля на вертикалі f і впевнено проведіть пішака f.",
        ),
        (
            "4k3/8/8/4K3/4P3/8/8/8 w - - 0 1",
            "Seize opposition and key squares to promote your e4 pawn.",
            "Захопіть опозицію та ключові поля для перетворення пішака e4.",
        ),
        (
            "3k4/8/8/3K4/3P4/8/8/8 w - - 0 1",
            "Guide your king onto the 6th rank ahead of d4 and promote.",
            "Виведіть короля на 6-ту горизонталь попереду d4 і проведіть пішака.",
        ),
        (
            "6k1/8/6K1/6P1/8/8/8/8 w - - 0 1",
            "Outflank carefully on the g-file and promote without stalemate.",
            "Обережно обійдіть на вертикалі g та проведіть ферзя без пату.",
        ),
        (
            "1k6/8/1K6/1P6/8/8/8/8 w - - 0 1",
            "Convert the winning b-pawn endgame cleanly from b6.",
            "Чисто реалізуйте виграшний ендшпіль із пішаком b з поля b6.",
        ),
    ]
    for i, (fen, en_p, uk_p) in enumerate(kp_win_fens, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_2_3",
                i,
                fen=fen,
                win_condition="promotion",
                category="pawn",
                tags=["kingAndPawnWin", "outflanking"],
                rating=1300 + i * 12,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=12,
                max_moves_limit=26,
                time_limit_sec=120,
                randomize_orientation=True,
            )
        )

    # EG-3.2.4: Drawing K+P vs. K (8 SANDBOX_DRILL, hold_draw, Lv 6, randomized)
    kp_draw_fens: list[tuple[str, str, str]] = [
        (
            "8/8/4k3/4P3/4K3/8/8/8 b - - 0 1",
            "Hold the theoretical draw by retreating straight back and taking opposition.",
            "Втримайте теоретичну нічию, відступаючи прямо назад у захисну опозицію.",
        ),
        (
            "8/8/3k4/3P4/3K4/8/8/8 b - - 0 1",
            "Defend d8: retreat to d7 and mirror White's king to hold the draw.",
            "Захистіть d8: відступіть на d7 і дзеркальте білого короля для нічиєї.",
        ),
        (
            "8/8/2k5/2P5/2K5/8/8/8 b - - 0 1",
            "Hold the c-pawn draw by denying White's king the key squares on the 6th.",
            "Втримайте нічию проти пішака c, не пускаючи білого короля на ключові поля.",
        ),
        (
            "8/8/5k2/5P2/5K2/8/8/8 b - - 0 1",
            "Retreat to f7 and hold defensive opposition against Lv 6.",
            "Відступіть на f7 і тримайте захисну опозицію проти Lv 6.",
        ),
        (
            "8/4k3/8/4P3/3K4/8/8/8 b - - 0 1",
            "Take direct opposition on d7 or blockade on e6 to secure the draw.",
            "Візьміть пряму опозицію на d7 або блокуйте на e6 для нічиєї.",
        ),
        (
            "8/3k4/8/3P4/4K3/8/8/8 b - - 0 1",
            "Use exact defensive opposition to stop White's d-pawn from promoting.",
            "Використайте точну захисну опозицію, щоб зупинити білого пішака d.",
        ),
        (
            "8/8/6k1/6P1/6K1/8/8/8 b - - 0 1",
            "Defend the g-file cleanly and force stalemate or repetition.",
            "Чітко захищайтеся по вертикалі g та форсуйте пат або повторення.",
        ),
        (
            "8/8/1k6/1P6/1K6/8/8/8 b - - 0 1",
            "Hold the b-pawn endgame draw using straight-back retreat technique.",
            "Втримайте нічию проти пішака b методом відступу прямо назад.",
        ),
    ]
    for i, (fen, en_p, uk_p) in enumerate(kp_draw_fens, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_2_4",
                i,
                fen=fen,
                win_condition="hold_draw",
                category="theoretical_draw",
                tags=["kingAndPawnDraw", "defensiveOpposition"],
                rating=1320 + i * 12,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=120,
                draw_eval_band_cp=50,
                draw_survive_moves=20,
                randomize_orientation=True,
            )
        )

    # EG-3.2.5: Rook Pawns (a/h-File) & Corner Stalemate (4 SANDBOX + 4 PUZZLE_DIAG = 8)
    rp_sandboxes: list[tuple[str, SandboxWinCondition, EndgameCategory, str, str]] = [
        (
            "8/2k5/8/PK6/8/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Reach the a8 corner fortress and hold the theoretical rook-pawn draw.",
            "Дістаньтеся кутової фортеці a8 та втримайте теоретичну нічию.",
        ),
        (
            "8/5k2/8/6KP/8/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Occupy h8 (or trap White on the h-file) to secure a draw.",
            "Займіть h8 (або замкніть білого короля на вертикалі h) для нічиєї.",
        ),
        (
            "8/4k3/8/1K6/P7/8/8/8 w - - 0 1",
            "promotion",
            "pawn",
            "Shoulder Black's king away from the a8 corner and promote your a-pawn.",
            "Відтісніть чорного короля плечем від кута a8 і проведіть пішака a.",
        ),
        (
            "8/3k4/8/6K1/7P/8/8/8 w - - 0 1",
            "promotion",
            "pawn",
            "Block Black's path to h8 with your king and escort the h-pawn home.",
            "Перекрийте чорному королю шлях до h8 і проведіть пішака h у ферзі.",
        ),
    ]
    for i, (fen, wc, cat, en_p, uk_p) in enumerate(rp_sandboxes, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_2_5",
                i,
                fen=fen,
                win_condition=wc,
                category=cat,
                tags=["rookPawn", "cornerStalemate"],
                rating=1340 + i * 15,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=14,
                max_moves_limit=30,
                time_limit_sec=120,
                draw_eval_band_cp=50 if wc == "hold_draw" else None,
                draw_survive_moves=20 if wc == "hold_draw" else None,
            )
        )
    rp_puzzles: list[tuple[str, list[str], list[str], str, str]] = [
        (
            "8/1k6/P7/1K6/8/8/8/8 b - - 0 1",
            ["b7a8"],
            ["b7b8"],
            "Step straight into the a8 corner to seal the stalemate draw.",
            "Зробіть крок прямо в кут a8, закріплюючи патову нічию.",
        ),
        (
            "8/6k1/7P/6K1/8/8/8/8 b - - 0 1",
            ["g7h8"],
            ["g7g8"],
            "Step into the h8 corner where White can never evict you.",
            "Займіть кут h8, звідки білі ніколи не зможуть вас витіснити.",
        ),
        (
            "K7/P1k5/8/8/8/8/8/8 b - - 0 1",
            ["c7c8"],
            ["c7c6"],
            "Keep White's king trapped on the a-file to lock in a draw.",
            "Тримайте білого короля замкненим на вертикалі a для гарантованої нічиєї.",
        ),
        (
            "7K/5k1P/8/8/8/8/8/8 b - - 0 1",
            ["f7f8"],
            ["f7f6"],
            "Box White's king into the h-file so the h-pawn can never promote.",
            "Замкніть білого короля на вертикалі h, щоб пішак h не зміг пройти.",
        ),
    ]
    for offset, (fen, moves, alts, en_p, uk_p) in enumerate(rp_puzzles, start=5):
        out.append(
            _p3_puzzle(
                "eg_3_2_5",
                offset,
                mode="PUZZLE_DIAGNOSTIC",
                fen=fen,
                uci_moves=moves,
                alt_moves=alts,
                category="theoretical_draw",
                tags=["rookPawn", "cornerStalemate"],
                rating=1360 + offset * 10,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=25,
            )
        )

    # EG-3.2.6: K+P vs. K Two-Way Sparring Gauntlet (10 SANDBOX_DRILL: 5 win + 5 draw)
    gauntlet_kp: list[tuple[str, SandboxWinCondition, EndgameCategory, str, str]] = [
        (
            "4k3/8/4K3/3P4/8/8/8/8 w - - 0 1",
            "promotion",
            "pawn",
            "Evaluate the position and execute the winning or drawing plan.",
            "Оцініть позицію та реалізуйте виграшний або нічийний план.",
        ),
        (
            "8/8/4k3/4P3/3K4/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Evaluate the position and hold the theoretical draw cleanly.",
            "Оцініть позицію та чітко втримайте теоретичну нічию.",
        ),
        (
            "3k4/8/2K5/3P4/8/8/8/8 w - - 0 1",
            "promotion",
            "pawn",
            "Your king holds a key square ahead of d5. Convert cleanly.",
            "Ваш король займає ключове поле перед d5. Реалізуйте перемогу.",
        ),
        (
            "8/8/3k4/3P4/4K3/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Apply defensive opposition to deny White's key squares.",
            "Застосуйте захисну опозицію, не пускаючи білих на ключові поля.",
        ),
        (
            "5k2/8/4K3/5P2/8/8/8/8 w - - 0 1",
            "promotion",
            "pawn",
            "Convert this K+P vs. K endgame against strong Lv 7 defense.",
            "Реалізуйте цей ендшпіль К+П проти сильного захисту Lv 7.",
        ),
        (
            "8/8/5k2/5P2/4K3/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Hold the draw against Lv 7 using exact pawn-file retreat.",
            "Втримайте нічию проти Lv 7 точним відступом по вертикалі пішака.",
        ),
        (
            "2k5/8/3K4/2P5/8/8/8/8 w - - 0 1",
            "promotion",
            "pawn",
            "Escort the c-pawn to promotion with precise outflanking.",
            "Проведіть пішака c у ферзі за допомогою точного обходу.",
        ),
        (
            "8/2k5/8/2P5/3K4/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Maintain defensive opposition to neutralize White's c-pawn.",
            "Тримайте захисну опозицію, щоб нейтралізувати білого пішака c.",
        ),
        (
            "6k1/8/5K2/6P1/8/8/8/8 w - - 0 1",
            "promotion",
            "pawn",
            "Outflank Black's king on the g-file and promote cleanly.",
            "Обійдіть чорного короля на вертикалі g та проведіть ферзя.",
        ),
        (
            "8/5k2/8/7P/6K1/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Reach the safe h8 corner to lock in the rook-pawn draw.",
            "Займіть безпечний кут h8 для гарантованої нічиєї.",
        ),
    ]
    for i, (fen, wc, cat, en_p, uk_p) in enumerate(gauntlet_kp, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_2_6",
                i,
                fen=fen,
                win_condition=wc,
                category=cat,
                tags=["kpGauntlet", "twoWayEvaluation"],
                rating=1360 + i * 10,
                bot_level=7,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=14,
                max_moves_limit=30,
                time_limit_sec=120,
                draw_eval_band_cp=50 if wc == "hold_draw" else None,
                draw_survive_moves=20 if wc == "hold_draw" else None,
                randomize_orientation=True,
            )
        )
    return out


def _build_tier_3_3() -> list[Phase3ExerciseSpec]:
    """Tier 3.3: Silman Part 3 — Rook Activity, Cutoffs, Lucena, Philidor, Minor Draws."""
    out: list[Phase3ExerciseSpec] = []

    # EG-3.3.1: Active Rooks & Tarrasch's Rule (12 PUZZLE_GUIDED with hints)
    tarrasch: list[tuple[str, list[str], str, str, str, str]] = [
        (
            "8/6kr/8/P7/8/8/6K1/2R5 w - - 0 1",
            ["c1a1"],
            "Apply Tarrasch's Rule: place your rook behind your passed a-pawn.",
            "Правило Тарраша: поставте туру позаду свого прохідного пішака a.",
            "Move Rc1 to a1 directly behind a5.",
            "Переведіть Rc1 на a1 прямо позаду a5.",
        ),
        (
            "8/1k5r/8/7P/8/8/1K6/4R3 w - - 0 1",
            ["e1h1"],
            "Swing your rook behind your passed h-pawn.",
            "Переведіть туру позаду свого прохідного пішака h.",
            "Play Re1-h1 so the rook supports h5-h8 from behind.",
            "Зіграйте Re1-h1, підтримуючи пішака h з тилу.",
        ),
        (
            "6k1/8/8/1r6/p7/8/6K1/2R5 w - - 0 1",
            ["c1a1"],
            "Put your rook behind Black's passed a4 pawn (Tarrasch's Rule).",
            "Поставте туру позаду чорного прохідного пішака a4 (правило Тарраша).",
            "Move Rc1 to a1 to attack Black's a-pawn from behind.",
            "Переведіть Rc1 на a1, атакуючи пішака a ззаду.",
        ),
        (
            "6k1/8/8/2r5/1p6/8/6K1/3R4 w - - 0 1",
            ["d1b1"],
            "Get behind Black's passed b4 pawn to tie down Black's rook.",
            "Станьте позаду чорного прохідного b4, щоб скувати туру суперника.",
            "Play Rd1-b1 behind the b4 pawn.",
            "Зіграйте Rd1-b1 позаду пішака b4.",
        ),
        (
            "6k1/r7/8/2P5/8/8/6K1/4R3 w - - 0 1",
            ["e1c1"],
            "Put your rook behind your passed c-pawn before pushing further.",
            "Поставте туру позаду свого прохідного c, перш ніж просувати його.",
            "Play Re1-c1 behind the c5 pawn.",
            "Зіграйте Re1-c1 позаду пішака c5.",
        ),
        (
            "1k6/7r/8/5P2/8/8/1K6/3R4 w - - 0 1",
            ["d1f1"],
            "Follow Tarrasch's Rule behind your passed f-pawn.",
            "Дотримуйтеся правила Тарраша позаду прохідного пішака f.",
            "Slide Rd1 to f1 directly behind f5.",
            "Переведіть Rd1 на f1 прямо позаду f5.",
        ),
        (
            "1k6/8/8/6r1/7p/8/1K6/4R3 w - - 0 1",
            ["e1h1"],
            "Place your rook behind Black's passed h4 pawn before it advances.",
            "Поставте туру позаду чорного прохідного h4, перш ніж він рушить уперед.",
            "Swing Re1 to h1 behind the h-pawn.",
            "Переведіть Re1 на h1 позаду пішака h.",
        ),
        (
            "6k1/7r/8/3P4/8/8/6K1/1R6 w - - 0 1",
            ["b1d1"],
            "Place your rook behind the passed d-pawn to maximize its scope.",
            "Поставте туру позаду прохідного d для максимальної активності.",
            "Swing Rb1 to d1 behind d5.",
            "Переведіть Rb1 на d1 позаду d5.",
        ),
        (
            "2k5/r7/8/4P3/8/8/2K5/7R w - - 0 1",
            ["h1e1"],
            "Support your passed e-pawn from behind along the e-file.",
            "Підтримайте свого прохідного e з тилу по вертикалі e.",
            "Move Rh1 to e1 behind the e5 pawn.",
            "Переведіть Rh1 на e1 позаду пішака e5.",
        ),
        (
            "1k6/6r1/8/6P1/8/8/1K6/4R3 w - - 0 1",
            ["e1g1"],
            "Activate your rook behind your passed g-pawn.",
            "Активізуйте туру позаду прохідного пішака g.",
            "Play Re1-g1 directly behind g5.",
            "Зіграйте Re1-g1 прямо позаду g5.",
        ),
        (
            "2k5/8/8/5r2/6p1/8/2K5/3R4 w - - 0 1",
            ["d1g1"],
            "Stop Black's passed g-pawn actively from behind.",
            "Зупиніть чорного прохідного g активною турою ззаду.",
            "Slide Rd1 to g1 directly behind g4.",
            "Переведіть Rd1 на g1 прямо позаду g4.",
        ),
        (
            "6k1/8/8/3r4/2p5/8/6K1/5R2 w - - 0 1",
            ["f1c1"],
            "Apply Tarrasch's Rule against Black's passed c4 pawn.",
            "Застосуйте правило Тарраша проти чорного прохідного пішака c4.",
            "Move Rf1 to c1 behind the c-pawn.",
            "Переведіть Rf1 на c1 позаду пішака c.",
        ),
    ]
    for i, (fen, moves, en_p, uk_p, en_h, uk_h) in enumerate(tarrasch, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_3_1",
                i,
                mode="PUZZLE_GUIDED",
                fen=fen,
                uci_moves=moves,
                category="rook",
                tags=["tarraschRule", "activeRook"],
                rating=1340 + i * 12,
                en_prompt=en_p,
                uk_prompt=uk_p,
                en_hint=en_h,
                uk_hint=uk_h,
                time_limit_sec=35,
            )
        )

    # EG-3.3.2: Cutting Off the Enemy King (6 SANDBOX_DRILL, promotion, Lv 6)
    cutoff_fens: list[tuple[str, str, str]] = [
        (
            "7r/5k2/8/2K5/2P5/8/8/1R6 w - - 0 1",
            "Cut off Black's king along the d-file and escort your c-pawn to promotion.",
            "Відріжте чорного короля по вертикалі d та проведіть пішака c у ферзі.",
        ),
        (
            "r7/2k5/8/5K2/5P2/8/8/6R1 w - - 0 1",
            "Cut off Black's king along the e-file and march your f-pawn home.",
            "Відріжте чорного короля по вертикалі e та проведіть пішака f.",
        ),
        (
            "7r/6k1/8/3K4/3P4/8/8/2R5 w - - 0 1",
            "Build a rook wall on the e-file to isolate Black's king and win.",
            "Збудуйте стіну турою на вертикалі e, ізолюючи короля суперника.",
        ),
        (
            "r7/1k6/8/4K3/4P3/8/8/5R2 w - - 0 1",
            "Wall off Black's king along the d-file and promote your e-pawn.",
            "Відріжте чорного короля по вертикалі d та проведіть пішака e.",
        ),
        (
            "6r1/5k2/8/1K6/1P6/8/8/R7 w - - 0 1",
            "Use a file cutoff to keep Black's king away from your b-pawn.",
            "Використайте відрізання по вертикалі, щоб ізолювати короля від пішака b.",
        ),
        (
            "1r6/2k5/8/6K1/6P1/8/8/7R w - - 0 1",
            "Cut off Black's king along the e-file and convert your g-pawn.",
            "Відріжте чорного короля по вертикалі e та реалізуйте пішака g.",
        ),
    ]
    for i, (fen, en_p, uk_p) in enumerate(cutoff_fens, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_3_2",
                i,
                fen=fen,
                win_condition="promotion",
                category="rook",
                tags=["rookCutoff", "kingIsolation"],
                rating=1380 + i * 12,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=18,
                max_moves_limit=40,
                time_limit_sec=150,
            )
        )

    # EG-3.3.3: The Lucena Position (6 SANDBOX_DRILL, promotion, Lv 7, randomized)
    lucena_fens: list[tuple[str, str, str]] = [
        (
            "3K4/3P1k2/8/8/8/8/r7/4R3 w - - 0 1",
            "Execute the Lucena bridge on the d-file against Lv 7 defense.",
            "Виконайте побудову мосту Луцени на вертикалі d проти Lv 7.",
        ),
        (
            "4K3/4P1k1/8/8/8/8/r7/5R2 w - - 0 1",
            "Build the 4th-rank bridge on the e-file and promote your pawn.",
            "Збудуйте міст на 4-й лінії для пішака e і проведіть ферзя.",
        ),
        (
            "2K5/2P1k3/8/8/8/8/r7/3R4 w - - 0 1",
            "Convert the c-file Lucena position cleanly via the 4th-rank shield.",
            "Реалізуйте позицію Луцени на вертикалі c через щит на 4-й лінії.",
        ),
        (
            "5K2/3k1P2/8/8/8/8/7r/4R3 w - - 0 1",
            "Execute the f-file Lucena bridge with Black's king cut off on d7.",
            "Виконайте міст Луцени на вертикалі f при відрізаному королі на d7.",
        ),
        (
            "4r3/R7/8/8/8/8/3p1K2/3k4 b - - 0 1",
            "Play Lucena from Black's side: build the 5th-rank bridge and promote.",
            "Зіграйте Луцену за чорних: збудуйте міст на 5-й лінії та проведіть ферзя.",
        ),
        (
            "5r2/R7/8/8/8/8/4p1K1/4k3 b - - 0 1",
            "Convert the e-file Lucena position as Black against Lv 7.",
            "Реалізуйте позицію Луцени на вертикалі e за чорних проти Lv 7.",
        ),
    ]
    for i, (fen, en_p, uk_p) in enumerate(lucena_fens, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_3_3",
                i,
                fen=fen,
                win_condition="promotion",
                category="rook",
                tags=["lucena", "buildBridge"],
                rating=1420 + i * 15,
                bot_level=7,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=14,
                max_moves_limit=30,
                time_limit_sec=120,
                randomize_orientation=True,
            )
        )

    # EG-3.3.4: The Philidor Position (6 SANDBOX_DRILL, hold_draw, Lv 7, randomized)
    philidor_fens: list[tuple[str, str, str]] = [
        (
            "1r2k3/R7/8/4K3/4P3/8/8/8 b - - 0 1",
            "Hold the Philidor draw on the e-file via 3rd-rank wall + rear checks.",
            "Втримайте нічию Філідора на вертикалі e: стіна на 3-й лінії + шахи з тилу.",
        ),
        (
            "1r1k4/R7/8/3K4/3P4/8/8/8 b - - 0 1",
            "Set up the 6th-rank Philidor wall on the d-file and hold against Lv 7.",
            "Виставте стіну Філідора на 6-й лінії для пішака d і втримайте нічию.",
        ),
        (
            "2k3r1/R7/8/2K5/2P5/8/8/8 b - - 0 1",
            "Defend the c-file Philidor position with the 6th-rank rook cutoff.",
            "Захистіть позицію Філідора на вертикалі c стіною тури по 6-й лінії.",
        ),
        (
            "1r3k2/R7/8/5K2/5P2/8/8/8 b - - 0 1",
            "Hold the f-file Philidor position against Lv 7 with zero blunders.",
            "Втримайте позицію Філідора на вертикалі f проти Lv 7 без зівків.",
        ),
        (
            "8/8/8/4p3/4k3/8/7r/1R2K3 w - - 0 1",
            "Defend Philidor as White: seize the 3rd rank and switch to rear checks.",
            "Захистіть Філідора за білих: займіть 3-тю лінію й перейдіть до шахів з тилу.",
        ),
        (
            "8/8/8/3p4/3k4/8/7r/1R1K4 w - - 0 1",
            "Hold the d-file Philidor defense as White against Lv 7.",
            "Втримайте захист Філідора на вертикалі d за білих проти Lv 7.",
        ),
    ]
    for i, (fen, en_p, uk_p) in enumerate(philidor_fens, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_3_4",
                i,
                fen=fen,
                win_condition="hold_draw",
                category="theoretical_draw",
                tags=["philidor", "thirdRankDefense"],
                rating=1440 + i * 15,
                bot_level=7,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=120,
                draw_eval_band_cp=50,
                draw_survive_moves=20,
                randomize_orientation=True,
            )
        )

    # EG-3.3.5: Wrong-Colored Rook Pawn & Minor Piece Draws (12 PUZZLE_DIAGNOSTIC)
    # Verified square colors: h8=DARK (light B wrong), a8=LIGHT (dark B wrong),
    # h1=LIGHT (dark B wrong), a1=DARK (light B wrong).
    minor_draws: list[tuple[str, list[str], list[str], str, str]] = [
        (
            "5k2/8/8/3B3P/5K2/8/8/8 b - - 0 1",
            ["f8g7"],
            [],
            "White's light-squared bishop cannot control h8. Step toward the corner.",
            "Білопольний слон не контролює h8. Прямуйте королем у кут.",
        ),
        (
            "6k1/8/7P/8/6K1/3B4/8/8 b - - 0 1",
            ["g8h8"],
            [],
            "Occupy the dark h8 corner to lock in the wrong-bishop fortress.",
            "Займіть темний кут h8 для незламної фортеці проти слона не того кольору.",
        ),
        (
            "2k5/8/8/P3B3/2K5/8/8/8 b - - 0 1",
            ["c8b7"],
            [],
            "White's dark-squared bishop (e5) misses light a8. Head to the corner.",
            "Чорнопольний слон (e5) не б'є світле a8. Прямуйте до кута.",
        ),
        (
            "1k6/8/P7/2B5/1K6/8/8/8 b - - 0 1",
            ["b8a8"],
            [],
            "White's dark-squared bishop (c5) misses light a8. Step into the corner.",
            "Чорнопольний слон (c5) не контролює світле a8. Заходьте в кут.",
        ),
        (
            "8/8/8/5k2/1b5p/8/5K2/8 w - - 0 1",
            ["f2g2"],
            ["f2g1"],
            "Black's dark-squared bishop (b4) misses light h1. Reach the safe corner.",
            "Чорнопольний слон (b4) не б'є світле h1. Дістаньтеся безпечного кута.",
        ),
        (
            "8/8/8/2k5/p5b1/8/2K5/8 w - - 0 1",
            ["c2b2"],
            ["c2b1"],
            "Black's light-squared bishop (g4) misses dark a1. Step to the a1 fortress.",
            "Білопольний слон (g4) не б'є темне a1. Займайте фортецю на a1.",
        ),
        (
            "6k1/8/5K2/5P2/4b3/8/8/8 b - - 0 1",
            ["e4f5"],
            [],
            "Sacrifice your bishop for White's last pawn to reach an instant draw.",
            "Пожертвуйте слона за останнього пішака білих заради миттєвої нічиєї.",
        ),
        (
            "3k4/8/2K5/3P4/5n2/8/8/8 b - - 0 1",
            ["f4d5"],
            [],
            "Give up your knight for the final pawn—K vs. K is an instant draw.",
            "Віддайте коня за останнього пішака — К проти К це миттєва нічия.",
        ),
        (
            "4k3/8/4K3/4P3/2n5/8/8/8 b - - 0 1",
            ["c4e5"],
            [],
            "Eliminate the last pawn with your knight to claim an immediate draw.",
            "Знищіть останнього пішака конем, зафіксувавши негайну нічию.",
        ),
        (
            "5k2/3b4/5K2/5P2/8/8/8/8 b - - 0 1",
            ["d7f5"],
            [],
            "Trade your bishop for White's final pawn to guarantee an instant draw.",
            "Віддайте слона за останнього пішака білих для гарантованої нічиєї.",
        ),
        (
            "8/5k2/8/5p2/8/3N4/5K2/8 w - - 0 1",
            ["d3f4"],
            ["d3e5"],
            "Blockade and hunt Black's lone pawn—K+N vs. K is an automatic draw.",
            "Заблокуйте й атакуйте єдиного пішака чорних — К+Кінь проти К це нічия.",
        ),
        (
            "8/8/3k4/4p3/8/4K3/7B/8 w - - 0 1",
            ["h2e5"],
            [],
            "Capture Black's final pawn with your bishop for an immediate draw.",
            "Заберіть останнього пішака чорних слоном для негайної нічиєї.",
        ),
    ]
    for i, (fen, moves, alts, en_p, uk_p) in enumerate(minor_draws, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_3_5",
                i,
                mode="PUZZLE_DIAGNOSTIC",
                fen=fen,
                uci_moves=moves,
                alt_moves=alts,
                category="minor_piece",
                tags=["wrongColoredBishop", "minorPieceDraw"],
                rating=1380 + i * 12,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=30,
            )
        )

    # EG-3.3.6: Lucena & Philidor 6-Round Streak Trial (3 Lucena + 3 Philidor alternating!)
    streak_trial: list[tuple[str, SandboxWinCondition, EndgameCategory, str, str]] = [
        (
            "3K4/3P1k2/8/8/8/8/1r6/4R3 w - - 0 1",
            "promotion",
            "rook",
            "Round 1/6 (Lucena — d-file): Build the bridge and promote vs. Lv 7.",
            "Раунд 1/6 (Луцена — вертикаль d): Збудуйте міст і проведіть ферзя проти Lv 7.",
        ),
        (
            "2r1k3/R7/8/4K3/4P3/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Round 2/6 (Philidor — e-file): Hold the 3rd-rank defense draw vs. Lv 7.",
            "Раунд 2/6 (Філідор — вертикаль e): Втримайте нічию захистом по 3-й лінії.",
        ),
        (
            "4K3/4P1k1/8/8/8/8/1r6/5R2 w - - 0 1",
            "promotion",
            "rook",
            "Round 3/6 (Lucena — e-file): Convert with zero hints vs. Lv 7.",
            "Раунд 3/6 (Луцена — вертикаль e): Реалізуйте перемогу без підказок проти Lv 7.",
        ),
        (
            "8/8/8/3p4/3k4/8/6r1/1R1K4 w - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Round 4/6 (Philidor — White defending d-file): Hold the draw vs. Lv 7.",
            "Раунд 4/6 (Філідор — білі захищають d): Втримайте нічию проти Lv 7.",
        ),
        (
            "3r4/R7/8/8/8/8/2p1K3/2k5 b - - 0 1",
            "promotion",
            "rook",
            "Round 5/6 (Lucena — Black attacking c-file): Build the bridge & promote.",
            "Раунд 5/6 (Луцена — чорні атакують c): Збудуйте міст і проведіть ферзя.",
        ),
        (
            "2r2k2/R7/8/5K2/5P2/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Round 6/6 (Philidor — f-file): Hold the final draw to complete the 6-streak!",
            "Раунд 6/6 (Філідор — вертикаль f): Втримайте фінальну нічию для серії 6/6!",
        ),
    ]
    for i, (fen, wc, cat, en_p, uk_p) in enumerate(streak_trial, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_3_6",
                i,
                fen=fen,
                win_condition=wc,
                category=cat,
                tags=["lucenaPhilidorTrial", "phase3CoreGate"],
                rating=1480 + i * 10,
                bot_level=7,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=15,
                max_moves_limit=32,
                time_limit_sec=120,
                draw_eval_band_cp=50 if wc == "hold_draw" else None,
                draw_survive_moves=20 if wc == "hold_draw" else None,
                randomize_orientation=True,
            )
        )
    return out


def _build_tier_3_4() -> list[Phase3ExerciseSpec]:
    """Tier 3.4: Simplification, King Centralization, Majorities, B vs N, Active Rooks, Boss."""
    out: list[Phase3ExerciseSpec] = []

    # EG-3.4.1: Simplification (12 PUZZLE_DIAGNOSTIC, hint_text=None per schema)
    simp_puzzles: list[tuple[str, list[str], str, str]] = [
        (
            "6k1/5ppp/5q2/8/4P3/5Q2/5PPP/6K1 w - - 0 1",
            ["f3f6"],
            "Up a clean pawn, trade queens into an easily winning pawn endgame.",
            "Маючи зайвого пішака, розміняйте ферзів у виграшний пішаковий ендшпіль.",
        ),
        (
            "6k1/4rppp/8/8/3P4/8/4RPPP/6K1 w - - 0 1",
            ["e2e7"],
            "Ahead a clean pawn, trade rooks on e7 to enter a winning pawn endgame.",
            "Із зайвим пішаком розміняйте тури на e7, переходячи у виграшний пішаковий ендшпіль.",
        ),
        (
            "4k3/pp3ppp/8/3q4/3Q4/4P3/PP3PPP/4K3 w - - 0 1",
            ["d4d5"],
            "Trade queens on d5 to convert your extra central pawn cleanly.",
            "Розміняйте ферзів на d5, щоб чисто реалізувати зайвого центрального пішака.",
        ),
        (
            "6k1/2r2ppp/8/8/3P4/8/2R2PPP/6K1 w - - 0 1",
            ["c2c7"],
            "Trade rooks on c7 so your extra d-pawn decides effortlessly.",
            "Розміняйте тури на c7, щоб ваш зайвий пішак d легко вирішив партію.",
        ),
        (
            "6k1/2p2ppp/3r4/8/4P3/3R4/2P2PPP/6K1 w - - 0 1",
            ["d3d6"],
            "Liquidate rooks on d6 to enter a winning pawn-up king endgame.",
            "Розміняйте тури на d6 для переходу у виграшний пішаковий ендшпіль.",
        ),
        (
            "6k1/5ppp/4b3/8/4P3/1B6/5PPP/6K1 w - - 0 1",
            ["b3e6"],
            "Trade minor pieces on e6 to leave Black helpless against your extra pawn.",
            "Розміняйте слонів на e6, позбавляючи чорних контргри проти зайвого пішака.",
        ),
        (
            "6k1/5ppp/5n2/8/2P5/2B5/5PPP/6K1 w - - 0 1",
            ["c3f6"],
            "Exchange bishop for knight on f6 and convert your extra c-pawn.",
            "Розміняйте слона на коня на f6 та реалізуйте зайвого пішака c.",
        ),
        (
            "6k1/5ppp/4n3/2N5/4P3/8/5PPP/6K1 w - - 0 1",
            ["c5e6"],
            "Trade knights on e6—ahead a pawn, simplify into a pure pawn endgame.",
            "Розміняйте конів на e6 — із зайвим пішаком спростіть у пішаковий ендшпіль.",
        ),
        (
            "4k3/ppp2ppp/3q4/8/4P3/3Q4/PPP2PPP/4K3 w - - 0 1",
            ["d3d6"],
            "Trade queens cleanly on d6 into a winning pawn-up endgame.",
            "Розміняйте ферзів на d6 і перейдіть у виграшний пішаковий ендшпіль.",
        ),
        (
            "6k1/p4ppp/8/1r6/4P3/8/P4PPP/1R4K1 w - - 0 1",
            ["b1b5"],
            "Eliminate Black's rook on b5 to convert your extra center pawn safely.",
            "Розміняйте туру на b5 для безпечної реалізації зайвого пішака в центрі.",
        ),
        (
            "6k1/5ppp/8/4p3/3P4/8/5PPP/6K1 b - - 0 1",
            ["e5d4"],
            "Down space—trade pawns when defending to shrink White's winning chances.",
            "У захисті міняйте пішаки, щоб зменшити шанси суперника на перемогу.",
        ),
        (
            "6k1/5pp1/7p/5p2/4P1P1/8/5P2/6K1 b - - 0 1",
            ["f5g4"],
            "When defending, trade pawns immediately (fxg4) to reduce winning material.",
            "У захисті негайно міняйте пішаки (fxg4), зменшуючи атакувальний матеріал.",
        ),
    ]
    for i, (fen, moves, en_p, uk_p) in enumerate(simp_puzzles, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_4_1",
                i,
                mode="PUZZLE_DIAGNOSTIC",
                fen=fen,
                uci_moves=moves,
                category="conversion",
                tags=["simplification", "pieceTrade"],
                rating=1400 + i * 12,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=35,
            )
        )

    # EG-3.4.2: Centralizing the King at the Endgame Transition (6 SANDBOX_DRILL)
    central_fens: list[tuple[str, str, str]] = [
        (
            "6k1/5ppp/8/8/3P4/8/5PPP/6K1 w - - 0 1",
            "Queens are off—centralize your king first and convert your extra d-pawn.",
            "Ферзів немає — спершу централізуйте короля і реалізуйте зайвого пішака d.",
        ),
        (
            "6k1/pp3ppp/8/8/4P3/8/PP3PPP/6K1 w - - 0 1",
            "Rush your king to the center and exploit your extra central pawn.",
            "Мчіть королем до центру й реалізуйте зайвого центрального пішака.",
        ),
        (
            "1k6/ppp3pp/8/8/3P4/8/PPP3PP/1K6 w - - 0 1",
            "Activate your king from b1 toward d4 and promote a passed pawn.",
            "Активізуйте короля з b1 до центру та проведіть прохідного пішака.",
        ),
        (
            "6k1/5pp1/7p/4P3/8/8/5PPP/6K1 w - - 0 1",
            "March your king rapidly to support your advanced e5 pawn.",
            "Швидко ведіть короля на підтримку просунутого пішака e5.",
        ),
        (
            "7k/5ppp/8/3P4/8/8/5PPP/6K1 w - - 0 1",
            "Black's king is passive on h8—centralize immediately and win.",
            "Чорний король пасивний на h8 — негайно централізуйтеся й перемагайте.",
        ),
        (
            "6k1/p4ppp/8/2P5/8/8/P4PPP/6K1 w - - 0 1",
            "Bring your king up to escort your passed c-pawn to promotion.",
            "Підведіть короля для супроводу прохідного пішака c у ферзі.",
        ),
    ]
    for i, (fen, en_p, uk_p) in enumerate(central_fens, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_4_2",
                i,
                fen=fen,
                win_condition="promotion",
                category="conversion",
                tags=["kingCentralization", "endgameTransition"],
                rating=1420 + i * 12,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=20,
                max_moves_limit=45,
                time_limit_sec=180,
            )
        )

    # EG-3.4.3: Converting a Pawn Majority on One Wing (6 SANDBOX_DRILL)
    majority_fens: list[tuple[str, str, str]] = [
        (
            "8/pp3ppp/4k3/8/8/4K3/PPP2PPP/8 w - - 0 1",
            "Convert your 3-vs-2 queenside pawn majority by pushing the candidate first.",
            "Реалізуйте більшість 3-на-2 на ферзевому фланзі, штовхаючи кандидата першим.",
        ),
        (
            "8/ppp3pp/3k4/8/8/3K4/PPP2PPP/8 w - - 0 1",
            "Create a passed pawn from your 3-vs-2 kingside majority and promote.",
            "Створіть прохідного з більшості 3-на-2 на королівському фланзі.",
        ),
        (
            "8/ppp2pp1/4k3/8/8/4K3/PPPP1PP1/8 w - - 0 1",
            "Convert your 4-vs-3 queenside majority cleanly against Lv 6.",
            "Чисто реалізуйте більшість 4-на-3 на ферзевому фланзі проти Lv 6.",
        ),
        (
            "8/1pp2ppp/3k4/8/8/3K4/1PP1PPPP/8 w - - 0 1",
            "Advance your 4-vs-3 kingside majority to forge an unstoppable passer.",
            "Просуньте більшість 4-на-3 на королівському фланзі для прохідного пішака.",
        ),
        (
            "8/pp4pp/4k3/8/2P5/4K3/PP4PP/8 w - - 0 1",
            "Your candidate c-pawn is already rolling—support it and promote.",
            "Ваш кандидат c уже в русі — підтримайте його та проведіть ферзя.",
        ),
        (
            "8/pp4pp/3k4/8/5P2/3K4/PP4PP/8 w - - 0 1",
            "Convert your kingside majority with active king support.",
            "Реалізуйте більшість на королівському фланзі за підтримки короля.",
        ),
    ]
    for i, (fen, en_p, uk_p) in enumerate(majority_fens, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_4_3",
                i,
                fen=fen,
                win_condition="promotion",
                category="conversion",
                tags=["pawnMajority", "candidatePawn"],
                rating=1440 + i * 12,
                bot_level=6,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=22,
                max_moves_limit=48,
                time_limit_sec=180,
            )
        )

    # EG-3.4.4: Bishop vs. Knight in Open vs. Blocked Endgames (12 PUZZLE_DIAGNOSTIC)
    bvn_puzzles: list[tuple[str, list[str], str, str]] = [
        (
            "8/pp4pp/3nk3/8/8/4B3/PP2K1PP/8 w - - 0 1",
            ["e3a7"],
            "Exploit your long-range bishop in this open two-wing endgame.",
            "Використайте далекобійного слона у відкритому ендшпілі на два фланги.",
        ),
        (
            "8/pp4pp/3kn3/8/8/3B4/PP2K1PP/8 w - - 0 1",
            ["d3h7"],
            "Switch flanks in one move—capture the undefended h7 pawn.",
            "Переключіть фланг за один хід — заберіть незахищеного пішака h7.",
        ),
        (
            "8/p5pp/1p1nk3/8/8/3B4/PP2K1PP/8 w - - 0 1",
            ["d3h7"],
            "Punish Black's short-range knight by raiding the opposite wing.",
            "Покарайте короткобійного коня чорних ударом по протилежному флангу.",
        ),
        (
            "8/pp3k2/6p1/3n4/8/4B3/PP3KPP/8 w - - 0 1",
            ["e3a7"],
            "Use your bishop's diagonal reach to win the loose queenside pawn.",
            "Використайте діагональну силу слона, щоб виграти пішака на a7.",
        ),
        (
            "8/5pp1/4k3/p2p4/P2P4/3N1K2/5PP1/3b4 w - - 0 1",
            ["d3c5"],
            "In a blocked structure, leap your knight to an active outpost with check!",
            "У закритій структурі стрибніть конем на активний форпост із шахом!",
        ),
        (
            "8/6pp/4k3/p1p5/P1P5/2N2K2/6PP/2b5 w - - 0 1",
            ["c3e4"],
            "Activate your knight toward the weak c5 pawn fixed on Black's bishop color.",
            "Активізуйте коня до слабкого пішака c5, зафіксованого на кольорі слона.",
        ),
        (
            "8/1p4pp/2k5/p2n4/8/2K1B3/PP4PP/8 w - - 0 1",
            ["e3d4"],
            "Centralize your bishop to dominate the knight on both wings.",
            "Централізуйте слона, щоб домінувати над конем на обох флангах.",
        ),
        (
            "8/5pp1/3k2p1/p2p4/P2P1K2/5N2/6P1/2b5 w - - 0 1",
            ["f3e5"],
            "Seize the central e5 outpost targeting Black's fixed pawns.",
            "Займіть центральний форпост e5, атакуючи фіксовані пішаки чорних.",
        ),
        (
            "8/pp4pp/4k3/2n5/8/5B2/PP2K1PP/8 w - - 0 1",
            ["f3b7"],
            "Your bishop strikes across the long diagonal—capture b7 cleanly.",
            "Ваш слон прострілює велику діагональ — заберіть b7 чисто.",
        ),
        (
            "8/pp4pp/4k3/5n2/8/2B5/PP2K1PP/8 w - - 0 1",
            ["c3g7"],
            "Exploit the open diagonal to pick off Black's g7 pawn.",
            "Використайте відкриту діагональ, щоб забрати пішака g7.",
        ),
        (
            "8/5p2/4k1p1/3p2P1/3P1P2/4K3/5N2/4b3 w - - 0 1",
            ["f2d3"],
            "Attack Black's bad bishop and eye the dominant c5/e5 outposts.",
            "Атакуйте поганого слона чорних і націльтеся на форпости c5/e5.",
        ),
        (
            "8/p4pp1/1p2k2p/2p5/2P5/1P3N2/P3KPP1/2b5 w - - 0 1",
            ["f3e1"],
            "Reroute your knight cleanly toward the strong d3 square.",
            "Перегрупуйте коня до сильного центрального поля d3.",
        ),
    ]
    # Note item 9: c5 knight defends b7! Let's move knight from c5 to e5 so b7 is undefended!
    bvn_puzzles[8] = (
        "8/pp4pp/4k3/4n3/8/5B2/PP2K1PP/8 w - - 0 1",
        ["f3b7"],
        "Your bishop strikes across the long diagonal—capture b7 cleanly.",
        "Ваш слон прострілює велику діагональ — заберіть b7 чисто.",
    )
    # Note item 10: f5 knight defends g7! Move knight from f5 to d5 so g7 is undefended!
    bvn_puzzles[9] = (
        "8/pp4pp/4k3/3n4/8/2B5/PP2K1PP/8 w - - 0 1",
        ["c3g7"],
        "Exploit the open diagonal to pick off Black's g7 pawn.",
        "Використайте відкриту діагональ, щоб забрати пішака g7.",
    )
    # Note item 7: d5 knight attacks e3 AND c3! Put knight on f6 so Ke3/Kc3 isn't in check!
    bvn_puzzles[6] = (
        "8/1p4pp/2k2n2/p7/8/2K1B3/PP4PP/8 w - - 0 1",
        ["e3d4"],
        "Centralize your bishop on d4 to dominate Black's knight across both wings.",
        "Централізуйте слона на d4, щоб домінувати над конем на обох флангах.",
    )
    # Note item 8: Bc1 checks Kf4? c1-d2-e3-f4 YES! Move Bc1 to b2!
    bvn_puzzles[7] = (
        "8/5pp1/3k2p1/p2p4/P2P1K2/5N2/1b4P1/8 w - - 0 1",
        ["f3e5"],
        "Seize the central e5 outpost targeting Black's fixed pawns.",
        "Займіть центральний форпост e5, атакуючи фіксовані пішаки чорних.",
    )
    # Note item 6: Bc1 attacks e3 not f3, safe!
    # Note item 5: Bd1 attacks f3? d1-e2-f3 YES! Move Bd1 to b3!
    bvn_puzzles[4] = (
        "8/5pp1/4k3/p2p4/P2P4/1b1N1K2/5PP1/8 w - - 0 1",
        ["d3c5"],
        "In a blocked structure, leap your knight to an active outpost with check!",
        "У закритій структурі стрибніть конем на активний форпост із шахом!",
    )
    for i, (fen, moves, en_p, uk_p) in enumerate(bvn_puzzles, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_4_4",
                i,
                mode="PUZZLE_DIAGNOSTIC",
                fen=fen,
                uci_moves=moves,
                category="minor_piece",
                tags=["bishopVsKnight", "imbalancePreview"],
                rating=1450 + i * 10,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=40,
            )
        )

    # EG-3.4.5: Rook Activity Over a Passive Pawn (4 SANDBOX_DRILL + 4 PUZZLE_DIAG = 8)
    ra_sandboxes: list[tuple[str, SandboxWinCondition, EndgameCategory, str, str]] = [
        (
            "r5k1/5ppp/8/8/3P4/8/P4PPP/4R1K1 w - - 0 1",
            "promotion",
            "rook",
            "Ignore the weak a2 pawn—seize the 7th rank and convert your passed d-pawn.",
            "Не захищайте пасивного a2 — захопіть 7-му лінію та проведіть пішака d.",
        ),
        (
            "r5k1/5ppp/8/8/2P5/8/P4PPP/3R2K1 w - - 0 1",
            "promotion",
            "rook",
            "Invade the 7th rank with Rd7 instead of passive defense and promote c4.",
            "Вторгніться на 7-му лінію ходом Rd7 замість пасивного захисту й проведіть c4.",
        ),
        (
            "r5k1/p4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Down a pawn, use 7th-rank rook activity to hold a clean draw vs. Lv 7.",
            "Без пішака утримайте чисту нічию активністю тури на 7-й лінії проти Lv 7.",
        ),
        (
            "r5k1/1p3ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Down a pawn, seize the 7th rank with Rd7 and hold the draw vs. Lv 7.",
            "Без пішака захопіть 7-му горизонталь ходом Rd7 і втримайте нічию проти Lv 7.",
        ),
    ]
    for i, (fen, wc, cat, en_p, uk_p) in enumerate(ra_sandboxes, start=1):
        out.append(
            _p3_sandbox(
                "eg_3_4_5",
                i,
                fen=fen,
                win_condition=wc,
                category=cat,
                tags=["rookActivity", "seventhRank"],
                rating=1480 + i * 12,
                bot_level=7,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=20,
                max_moves_limit=42,
                time_limit_sec=150,
                draw_eval_band_cp=50 if wc == "hold_draw" else None,
                draw_survive_moves=20 if wc == "hold_draw" else None,
            )
        )
    ra_puzzles: list[tuple[str, list[str], str, str]] = [
        (
            "r5k1/5ppp/8/8/8/8/P4PPP/4R1K1 w - - 0 1",
            ["e1e7"],
            "Do not defend a2 passively—invade the 7th rank immediately.",
            "Не захищайте a2 пасивно — негайно вторгніться на 7-му горизонталь.",
        ),
        (
            "r5k1/5ppp/8/8/8/8/P4PPP/3R2K1 w - - 0 1",
            ["d1d7"],
            "Sacrifice the passive a2 pawn to lock Black's king on the back rank.",
            "Віддайте пасивного пішака a2, щоб затиснути чорного короля на 8-й лінії.",
        ),
        (
            "r5k1/5ppp/8/8/8/8/P4PPP/2R3K1 w - - 0 1",
            ["c1c7"],
            "Seize the 7th rank with Rc7 for overwhelming counterplay.",
            "Захопіть 7-му горизонталь ходом Rc7 заради потужної контргри.",
        ),
        (
            "6kr/5pp1/8/8/8/8/5PPP/4R1K1 w - - 0 1",
            ["e1e8"],
            "Punish Black's passive rook with an immediate back-rank checkmate!",
            "Покарайте пасивну туру чорних негайним матом на 8-й горизонталі!",
        ),
    ]
    for offset, (fen, moves, en_p, uk_p) in enumerate(ra_puzzles, start=5):
        out.append(
            _p3_puzzle(
                "eg_3_4_5",
                offset,
                mode="PUZZLE_DIAGNOSTIC",
                fen=fen,
                uci_moves=moves,
                category="rook",
                tags=["rookActivity", "seventhRank"],
                rating=1500 + offset * 10,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=30,
            )
        )

    # EG-3.4.6: Phase 3 Endgame & Conversion Boss Gauntlet (8 PUZZLE_DIAG + 4 SANDBOX = 12)
    boss_puzzles: list[tuple[str, list[str], list[str], EndgameCategory, str, str, str]] = [
        (
            "8/8/8/P7/8/7k/8/6K1 w - - 0 1",
            ["a5a6"],
            [],
            "pawn",
            "eg_3_1_1",
            "Boss 1/12: Apply the Rule of the Square decisively.",
            "Іспит 1/12: Рішуче застосуйте правило квадрата.",
        ),
        (
            "8/8/8/8/8/5qk1/2R5/7K w - - 0 1",
            ["c2g2"],
            [],
            "theoretical_draw",
            "eg_3_1_3",
            "Boss 2/12: Save the lost endgame with a desperado rook sacrifice.",
            "Іспит 2/12: Врятуйте програний ендшпіль відчайдушною жертвою тури.",
        ),
        (
            "8/4k3/8/5K2/4P3/8/8/8 w - - 0 1",
            ["f5e5"],
            [],
            "pawn",
            "eg_3_2_1",
            "Boss 3/12: Seize direct opposition ahead of your e-pawn.",
            "Іспит 3/12: Захопіть пряму опозицію попереду пішака e.",
        ),
        (
            "4k3/8/8/5K2/4P3/8/8/8 w - - 0 1",
            ["f5e6"],
            ["f5f6"],
            "pawn",
            "eg_3_2_2",
            "Boss 4/12: Step directly onto a key square of your e4 pawn.",
            "Іспит 4/12: Ступіть прямо на ключове поле пішака e4.",
        ),
        (
            "8/6kr/8/1P6/8/8/6K1/3R4 w - - 0 1",
            ["d1b1"],
            [],
            "rook",
            "eg_3_3_1",
            "Boss 5/12: Apply Tarrasch's Rule behind your passed b-pawn.",
            "Іспит 5/12: Застосуйте правило Тарраша позаду прохідного пішака b.",
        ),
        (
            "5k2/8/7P/4B3/5K2/8/8/8 b - - 0 1",
            ["f8g8"],
            ["f8f7"],
            "minor_piece",
            "eg_3_3_5",
            "Boss 6/12: White's light-squared bishop misses h8. Claim the corner fortress.",
            "Іспит 6/12: Білопольний слон не б'є h8. Займайте кутову фортецю.",
        ),
        (
            "6k1/5ppp/4q3/8/3P4/4Q3/5PPP/6K1 w - - 0 1",
            ["e3e6"],
            [],
            "conversion",
            "eg_3_4_1",
            "Boss 7/12: Ahead a pawn, simplify immediately into a winning pawn endgame.",
            "Іспит 7/12: Із зайвим пішаком негайно спростіть у виграшний пішаковий ендшпіль.",
        ),
        (
            "8/pp4pp/4k3/2n5/8/4B3/PP2K1PP/8 w - - 0 1",
            ["e3c5"],
            [],
            "minor_piece",
            "eg_3_4_4",
            "Boss 8/12: Punish the undefended knight on c5 immediately.",
            "Іспит 8/12: Негайно покарайте незахищеного коня на c5.",
        ),
    ]
    # Make Boss 8/12 a classic open-board Bishop-vs-Knight two-wing win (not hanging knight)
    boss_puzzles[7] = (
        "8/pp4pp/3nk3/8/8/3B4/PP2K1PP/8 w - - 0 1",
        ["d3h7"],
        [],
        "minor_piece",
        "eg_3_4_4",
        "Boss 8/12: Exploit your bishop's two-wing reach against the short-range knight.",
        "Іспит 8/12: Використайте силу слона на двох флангах проти коня.",
    )
    for i, (fen, moves, alts, cat, rem, en_p, uk_p) in enumerate(boss_puzzles, start=1):
        out.append(
            _p3_puzzle(
                "eg_3_4_6",
                i,
                mode="PUZZLE_DIAGNOSTIC",
                fen=fen,
                uci_moves=moves,
                alt_moves=alts,
                category=cat,
                tags=["phase3Boss", "endgameSynthesis"],
                rating=1500 + i * 10,
                en_prompt=en_p,
                uk_prompt=uk_p,
                time_limit_sec=60,
                remedial_module_id=rem,
            )
        )
    boss_sandboxes: list[tuple[str, SandboxWinCondition, EndgameCategory, str, str]] = [
        (
            "8/5pp1/4k3/8/P7/8/5PPP/3K4 w - - 0 1",
            "promotion",
            "pawn",
            "Boss 9/12 (Sparring): Convert the outside passed pawn vs. Lv 7.",
            "Іспит 9/12 (Спаринг): Реалізуйте віддаленого прохідного проти Lv 7.",
        ),
        (
            "8/8/4k3/4P3/4K3/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Boss 10/12 (Sparring): Hold the theoretical K+P vs. K draw vs. Lv 7.",
            "Іспит 10/12 (Спаринг): Втримайте теоретичну нічию К+П проти Lv 7.",
        ),
        (
            "2K5/2P1k3/8/8/8/8/r7/3R4 w - - 0 1",
            "promotion",
            "rook",
            "Boss 11/12 (Sparring — Lucena): Build the bridge and promote vs. Lv 7.",
            "Іспит 11/12 (Спаринг — Луцена): Збудуйте міст і проведіть ферзя проти Lv 7.",
        ),
        (
            "1r1k4/R7/8/3K4/3P4/8/8/8 b - - 0 1",
            "hold_draw",
            "theoretical_draw",
            "Boss 12/12 (Sparring — Philidor): Hold the 3rd-rank draw vs. Lv 7.",
            "Іспит 12/12 (Спаринг — Філідор): Втримайте нічию захистом по 3-й лінії проти Lv 7.",
        ),
    ]
    for offset, (fen, wc, cat, en_p, uk_p) in enumerate(boss_sandboxes, start=9):
        out.append(
            _p3_sandbox(
                "eg_3_4_6",
                offset,
                fen=fen,
                win_condition=wc,
                category=cat,
                tags=["phase3Boss", "endgameSparring"],
                rating=1550,
                bot_level=7,
                en_prompt=en_p,
                uk_prompt=uk_p,
                par_moves=18,
                max_moves_limit=38,
                time_limit_sec=120,
                draw_eval_band_cp=50 if wc == "hold_draw" else None,
                draw_survive_moves=20 if wc == "hold_draw" else None,
                randomize_orientation=(offset >= 10),
            )
        )
    return out


def build_phase3_exercises(catalog_revision: str) -> ExercisesPhase3CatalogFile:
    """Build all 218 verified distinct-FEN Phase 3 Endgame exercises across 24 modules."""
    exercises: list[Phase3ExerciseSpec] = [
        *_build_tier_3_1(),
        *_build_tier_3_2(),
        *_build_tier_3_3(),
        *_build_tier_3_4(),
    ]
    return ExercisesPhase3CatalogFile(
        catalog_revision=catalog_revision,
        exercises=exercises,
    )
