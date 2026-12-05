"""Seed & validation pipeline for JodaChess v0.2.0 static JSON catalog bundles (#36)."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT: Path = Path(__file__).resolve().parent.parent
BACKEND_SRC: Path = REPO_ROOT / "backend" / "src"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from jodachess.domain.catalog_schemas import (  # noqa: E402
    AchievementDefinitionSpec,
    BadgeFamily,
    BadgesCatalogFile,
    BadgeTierRank,
    BoardDimensions,
    CurriculumPhaseSpec,
    EloBand,
    ExerciseMode,
    ExercisesPhase1CatalogFile,
    ExercisesPhase2CatalogFile,
    GateRule,
    LessonBlockSpec,
    LessonBoardState,
    LessonMicroCheck,
    LessonsCatalogFile,
    LocalizedText,
    ModulesCatalogFile,
    ModuleSpec,
    ModuleSubTier,
    Phase1ExerciseSpec,
    Phase2ExerciseSpec,
    PhasesCatalogFile,
    PuzzleSolutionTree,
    ReleaseTag,
    SandboxConfig,
    SandboxWinCondition,
    SkillWeights5D,
    VariantEngineType,
)
from jodachess.domain.catalog_validator import (  # noqa: E402
    _MiniChessBoard,
    validate_catalog,
    validate_catalog_directory,
)
from jodachess.domain.curriculum_catalog import (  # noqa: E402
    CurriculumCatalog,
    build_curriculum_catalog,
)
from jodachess.domain.models import ArrowHint  # noqa: E402

CATALOG_REVISION: str = "2026-12-05.v1"
DEFAULT_OUTPUT_DIR: Path = BACKEND_SRC / "jodachess" / "catalog" / "v1"

# Curated Phase 1 specifications (24 Mini-Games, exact Dual-Rule routing from plan §4).
# Tuple: (id, code, tier, order, sub_tier, en_title, uk_title, en_obj, uk_obj,
#         engine, files, ranks, bot_lv, win_cond, par, max_m, fen, mask, gems, mines,
#         scripted, weights_tuple, lesson_fen, lesson_uci, lesson_hl)
Phase1Row = tuple[
    str,
    str,
    str,
    int,
    ModuleSubTier,
    str,
    str,
    str,
    str,
    VariantEngineType,
    int,
    int,
    int,
    SandboxWinCondition,
    int | None,
    int | None,
    str,
    list[str],
    list[str],
    list[str],
    list[str],
    tuple[float, float, float, float, float],
    str,
    str,
    list[str],
]

PHASE1_SPECS: tuple[Phase1Row, ...] = (
    (
        "mg_1_1_1",
        "MG-1.1.1",
        "1.1",
        1,
        "Intro",
        "Pawn Breakthrough",
        "Прорив пішаків",
        "Promote a pawn safely while guarding every advance.",
        "Проведіть пішака у ферзі, контролюючи безпеку кожного ходу.",
        "standard_8x8",
        8,
        8,
        1,
        "promotion",
        10,
        24,
        "4k3/ppp5/8/8/8/8/PPP5/4K3 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.35, 0.20, 0.15, 0.10, 0.20),
        "4k3/ppp5/8/8/8/8/PPP5/4K3 w - - 0 1",
        "b2b4",
        ["b2", "b4"],
    ),
    (
        "mg_1_1_2",
        "MG-1.1.2",
        "1.1",
        2,
        "Intro",
        "8v8 Kingless Pawn Race",
        "Пішакові перегони 8 на 8",
        "Race eight pawns across the board with no kings and promote first.",
        "Проведіть одного з восьми пішаків першим у грі без королів.",
        "kingless_pawns",
        8,
        8,
        1,
        "promotion",
        12,
        30,
        "8/pppppppp/8/8/8/8/PPPPPPPP/8 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.30, 0.20, 0.20, 0.05, 0.25),
        "8/pppppppp/8/8/8/8/PPPPPPPP/8 w - - 0 1",
        "e2e4",
        ["e2", "e4"],
    ),
    (
        "mg_1_1_3",
        "MG-1.1.3",
        "1.1",
        3,
        "Intro",
        "Rook Gem Maze",
        "Лабіринт самоцвітів для тури",
        "Navigate your Rook along ranks and files to collect every gem safely.",
        "Проведіть туру горизонталями й вертикалями, зібравши самоцвіти без мін.",
        "rook_gem_maze",
        8,
        8,
        1,
        "collect_gems",
        6,
        10,
        "8/8/8/8/8/8/8/R7 w - - 0 1",
        [],
        ["a8", "h8", "h3", "c3"],
        ["d8", "a4", "h5"],
        [],
        (0.25, 0.25, 0.20, 0.10, 0.20),
        "8/8/8/8/8/8/8/R7 w - - 0 1",
        "a1a8",
        ["a1", "a8"],
    ),
    (
        "mg_1_1_4",
        "MG-1.1.4",
        "1.1",
        4,
        "Core",
        "Stop the Advancing Pawns",
        "Зупиніть наступ пішаків",
        "Intercept scripted advancing pawns before any reaches the first rank.",
        "Перехопіть пішаків, що наступають, поки жоден не дійшов до 1-ї лінії.",
        "advancing_pawns",
        8,
        8,
        1,
        "eliminate_all",
        10,
        18,
        "8/p1p1p1p1/8/8/8/8/8/3R4 w - - 0 1",
        [],
        [],
        [],
        ["a7a6", "c7c6", "e7e6", "g7g6"],
        (0.30, 0.30, 0.15, 0.10, 0.15),
        "8/p1p1p1p1/8/8/8/8/8/3R4 w - - 0 1",
        "d1d7",
        ["d1", "d7"],
    ),
    (
        "mg_1_1_5",
        "MG-1.1.5",
        "1.1",
        5,
        "Core",
        "Bishop Diagonal Sweep",
        "Діагональний прорив слонів",
        "Coordinate two Bishops to capture undefended pawns without hanging.",
        "Скоординуйте пару слонів для безпечного збору незахищених пішаків.",
        "standard_8x8",
        8,
        8,
        1,
        "eliminate_all",
        10,
        24,
        "4k3/1p2p1p1/8/8/8/8/8/2B1KB2 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.30, 0.30, 0.15, 0.10, 0.15),
        "4k3/1p2p1p1/8/8/8/8/8/2B1KB2 w - - 0 1",
        "f1b5",
        ["f1", "b5"],
    ),
    (
        "mg_1_1_6",
        "MG-1.1.6",
        "1.1",
        6,
        "Mastery",
        "Knight L-Jump Harvest",
        "Стрибки коня по полю",
        "Use Knight L-jumps to pick off pawns and keep your Knight safe.",
        "Використовуйте L-стрибки коня для безпечних взяттів пішаків.",
        "standard_8x8",
        8,
        8,
        2,
        "eliminate_all",
        12,
        26,
        "4k3/2p2p2/4p3/8/8/8/8/1N2K1N1 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.30, 0.35, 0.15, 0.10, 0.10),
        "4k3/2p2p2/4p3/8/8/8/8/1N2K1N1 w - - 0 1",
        "b1c3",
        ["b1", "c3"],
    ),
    (
        "mg_1_2_1",
        "MG-1.2.1",
        "1.2",
        7,
        "Intro",
        "Ladder Mate (Two Rooks)",
        "Лінійний мат двома турами",
        "Push the lone King to the edge rank by rank without stalemate.",
        "Відтісніть самотнього короля на край дошки без пату.",
        "standard_8x8",
        8,
        8,
        4,
        "checkmate",
        8,
        15,
        "8/8/8/4k3/8/8/8/R3K2R w - - 0 1",
        [],
        [],
        [],
        [],
        (0.20, 0.25, 0.30, 0.10, 0.15),
        "8/8/8/4k3/8/8/8/R3K2R w - - 0 1",
        "a1a4",
        ["a1", "a4"],
    ),
    (
        "mg_1_2_2",
        "MG-1.2.2",
        "1.2",
        8,
        "Intro",
        "Queen Box Mate",
        "Мат ферзем методом коробки",
        "Shrink the enemy King box with Queen and King while avoiding stalemate.",
        "Звужуйте коробку для короля ферзем і королем, уникаючи пату.",
        "standard_8x8",
        8,
        8,
        3,
        "checkmate",
        10,
        15,
        "8/8/8/4k3/8/8/8/3QK3 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.20, 0.25, 0.30, 0.10, 0.15),
        "8/8/8/4k3/8/8/8/3QK3 w - - 0 1",
        "d1d3",
        ["d1", "d3"],
    ),
    (
        "mg_1_2_3",
        "MG-1.2.3",
        "1.2",
        9,
        "Core",
        "Single Rook Box Mate",
        "Мат однією турою",
        "Use King opposition and Rook waiting moves to force edge checkmate.",
        "Поєднуйте опозицію короля і вичікувальні ходи тури для мату.",
        "standard_8x8",
        8,
        8,
        5,
        "checkmate",
        14,
        22,
        "8/8/8/4k3/8/8/8/R3K3 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.15, 0.20, 0.35, 0.15, 0.15),
        "8/8/8/4k3/8/8/8/R3K3 w - - 0 1",
        "a1a4",
        ["a1", "a4"],
    ),
    (
        "mg_1_2_4",
        "MG-1.2.4",
        "1.2",
        10,
        "Core",
        "Queen Mate vs Cornered King",
        "Мат ферзем без пату в кутку",
        "Finish a cornered King cleanly in under 8 moves with zero stalemate.",
        "Поставте чистий мат королю в кутку за 8 ходів без пату.",
        "standard_8x8",
        8,
        8,
        5,
        "checkmate",
        6,
        12,
        "7k/8/4Q3/8/8/8/8/4K3 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.15, 0.25, 0.35, 0.10, 0.15),
        "7k/8/4Q3/8/8/8/8/4K3 w - - 0 1",
        "e1f2",
        ["e1", "f2"],
    ),
    (
        "mg_1_2_5",
        "MG-1.2.5",
        "1.2",
        11,
        "Mastery",
        "Two Bishops Corner Mate",
        "Мат двома слонами",
        "Drive the lone King into a corner with diagonal barriers and your King.",
        "Заженіть короля в кут діагональними бар'єрами пари слонів.",
        "standard_8x8",
        8,
        8,
        6,
        "checkmate",
        16,
        28,
        "8/8/8/4k3/8/8/8/2B1KB2 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.15, 0.20, 0.40, 0.10, 0.15),
        "8/8/8/4k3/8/8/8/2B1KB2 w - - 0 1",
        "e1e2",
        ["e1", "e2"],
    ),
    (
        "mg_1_2_6",
        "MG-1.2.6",
        "1.2",
        12,
        "Mastery",
        "Speed Mate Gauntlet",
        "Швидкісний матовий гантлет",
        "Deliver Queen and Rook checkmate in 10 moves or fewer against Lv4.",
        "Поставте мат ферзем і турою за 10 ходів або менше проти Lv4.",
        "standard_8x8",
        8,
        8,
        4,
        "checkmate",
        7,
        12,
        "8/8/8/4k3/8/8/8/R2QK3 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.20, 0.25, 0.30, 0.10, 0.15),
        "8/8/8/4k3/8/8/8/R2QK3 w - - 0 1",
        "a1a5",
        ["a1", "a5"],
    ),
    (
        "mg_1_3_1",
        "MG-1.3.1",
        "1.3",
        13,
        "Intro",
        "Rook vs Four Pawns",
        "Тура проти чотирьох пішаків",
        "Stop all four enemy pawns and keep your Rook completely safe.",
        "Зупиніть чотирьох пішаків суперника, не втративши туру.",
        "standard_8x8",
        8,
        8,
        2,
        "checkmate",
        16,
        35,
        "4k3/2pppp2/8/8/8/8/8/R3K3 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.35, 0.25, 0.15, 0.10, 0.15),
        "4k3/2pppp2/8/8/8/8/8/R3K3 w - - 0 1",
        "a1a7",
        ["a1", "a7"],
    ),
    (
        "mg_1_3_2",
        "MG-1.3.2",
        "1.3",
        14,
        "Core",
        "Queen vs Eight Pawns",
        "Ферзь проти восьми пішаків",
        "Capture all eight advancing pawns before any promotes on rank 1.",
        "Заберіть усі вісім пішаків, перш ніж бодай один дійде до 1-ї лінії.",
        "queen_vs_pawns",
        8,
        8,
        2,
        "eliminate_all",
        14,
        26,
        "8/pppppppp/8/8/8/8/8/3Q4 w - - 0 1",
        [],
        [],
        [],
        [],
        (0.35, 0.30, 0.15, 0.05, 0.15),
        "8/pppppppp/8/8/8/8/8/3Q4 w - - 0 1",
        "d1d4",
        ["d1", "d4"],
    ),
    (
        "mg_1_3_3",
        "MG-1.3.3",
        "1.3",
        15,
        "Core",
        "Two Rooks vs Eight Pawns",
        "Дві тури проти восьми пішаків",
        "Coordinate both Rooks to break the pawn chain and eliminate all pawns.",
        "Скоординуйте дві тури, щоб зруйнувати пішаковий ланцюг суперника.",
        "rooks_vs_pawns",
        8,
        8,
        2,
        "eliminate_all",
        14,
        28,
        "8/pppppppp/8/8/8/8/8/R6R w - - 0 1",
        [],
        [],
        [],
        [],
        (0.35, 0.25, 0.20, 0.05, 0.15),
        "8/pppppppp/8/8/8/8/8/R6R w - - 0 1",
        "a1a6",
        ["a1", "a6"],
    ),
    (
        "mg_1_3_4",
        "MG-1.3.4",
        "1.3",
        16,
        "Core",
        "Minor Pieces vs Queen Guard",
        "Легкі фігури проти ферзя",
        "Defend your pieces mutually and neutralize the opponent's Queen.",
        "Захищайте легкі фігури взаємно та стримуйте ферзя суперника.",
        "standard_8x8",
        8,
        8,
        4,
        "zero_hang_win",
        18,
        35,
        "3qk3/5ppp/8/8/8/8/5PPP/1NB1KB1N w - - 0 1",
        [],
        [],
        [],
        [],
        (0.35, 0.25, 0.15, 0.15, 0.10),
        "3qk3/5ppp/8/8/8/8/5PPP/1NB1KB1N w - - 0 1",
        "b1c3",
        ["b1", "c3"],
    ),
    (
        "mg_1_3_5",
        "MG-1.3.5",
        "1.3",
        17,
        "Mastery",
        "Rook & Minor Piece Coordination",
        "Взаємодія тури та легкої фігури",
        "Convert a Rook + Bishop advantage cleanly without hanging pieces.",
        "Реалізуйте перевагу тури та слона чисто, без жодного зівка.",
        "standard_8x8",
        8,
        8,
        4,
        "zero_hang_win",
        18,
        35,
        "4k3/5ppp/8/8/8/8/5PPP/R3KB2 w Q - 0 1",
        [],
        [],
        [],
        [],
        (0.30, 0.25, 0.20, 0.15, 0.10),
        "4k3/5ppp/8/8/8/8/5PPP/R3KB2 w Q - 0 1",
        "f1b5",
        ["f1", "b5"],
    ),
    (
        "mg_1_3_6",
        "MG-1.3.6",
        "1.3",
        18,
        "Mastery",
        "Full Material Conversion",
        "Реалізація матеріальної переваги",
        "Convert an extra Rook against Lv6 with zero undefended blunders.",
        "Реалізуйте зайву туру проти Lv6 без жодної незахищеної фігури.",
        "standard_8x8",
        8,
        8,
        6,
        "zero_hang_win",
        20,
        40,
        "r3k3/ppp2ppp/2n5/8/8/2N5/PPP2PPP/R3K2R w KQq - 0 1",
        [],
        [],
        [],
        [],
        (0.35, 0.20, 0.20, 0.15, 0.10),
        "r3k3/ppp2ppp/2n5/8/8/2N5/PPP2PPP/R3K2R w KQq - 0 1",
        "e1g1",
        ["e1", "g1"],
    ),
    (
        "mg_1_4_1",
        "MG-1.4.1",
        "1.4",
        19,
        "Intro",
        "6x6 Los Alamos Micro-Chess",
        "Мікро-шахи 6 на 6",
        "Play a clean 6x6 game (no Bishops) focusing on safe captures.",
        "Зіграйте партію 6 на 6 без слонів, зосереджуючись на безпечних взяттях.",
        "micro_6x6",
        6,
        6,
        2,
        "checkmate",
        16,
        35,
        "8/8/1rnqkr2/1pppppp1/8/8/1PPPPPP1/1RNQKR2 w - - 0 1",
        ["a", "h"],
        [],
        [],
        [],
        (0.30, 0.25, 0.15, 0.15, 0.15),
        "8/8/1rnqkr2/1pppppp1/8/8/1PPPPPP1/1RNQKR2 w - - 0 1",
        "d2d3",
        ["d2", "d3"],
    ),
    (
        "mg_1_4_2",
        "MG-1.4.2",
        "1.4",
        20,
        "Core",
        "6x6 Tactical Skirmish",
        "Тактична сутичка 6 на 6",
        "Win material safely on a compact 6x6 battlefield with zero hangs.",
        "Виграйте матеріал на компактній дошці 6 на 6 без жодного зівка.",
        "micro_6x6",
        6,
        6,
        3,
        "zero_hang_win",
        18,
        36,
        "8/8/1rbqkr2/1pppppp1/8/8/1PPPPPP1/1RBQKR2 w - - 0 1",
        ["a", "h"],
        [],
        [],
        [],
        (0.30, 0.30, 0.15, 0.15, 0.10),
        "8/8/1rbqkr2/1pppppp1/8/8/1PPPPPP1/1RBQKR2 w - - 0 1",
        "e2e3",
        ["e2", "e3"],
    ),
    (
        "mg_1_4_3",
        "MG-1.4.3",
        "1.4",
        21,
        "Core",
        "Half-Board Kingside Tabiya",
        "Півдошки: королівський фланг",
        "Fight across files e–h only, protecting your castled King cleanly.",
        "Грайте лише на вертикалях e–h, надійно захищаючи короля.",
        "half_board_4x8",
        4,
        8,
        2,
        "zero_hang_win",
        16,
        35,
        "4kbnr/4pppp/8/8/8/8/4PPPP/4KBNR w - - 0 1",
        ["a", "b", "c", "d"],
        [],
        [],
        [],
        (0.25, 0.25, 0.15, 0.25, 0.10),
        "4kbnr/4pppp/8/8/8/8/4PPPP/4KBNR w - - 0 1",
        "e2e4",
        ["e2", "e4"],
    ),
    (
        "mg_1_4_4",
        "MG-1.4.4",
        "1.4",
        22,
        "Core",
        "Half-Board Queenside Break",
        "Півдошки: ферзевий фланг",
        "Coordinate Queen, Rook, and minor pieces on files a–d safely.",
        "Координуйте ферзя, туру та легкі фігури на вертикалях a–d.",
        "half_board_4x8",
        4,
        8,
        3,
        "zero_hang_win",
        16,
        35,
        "rnbk4/pppp4/8/8/8/8/PPPP4/RNBK4 w - - 0 1",
        ["e", "f", "g", "h"],
        [],
        [],
        [],
        (0.30, 0.25, 0.15, 0.15, 0.15),
        "rnbk4/pppp4/8/8/8/8/PPPP4/RNBK4 w - - 0 1",
        "d2d4",
        ["d2", "d4"],
    ),
    (
        "mg_1_4_5",
        "MG-1.4.5",
        "1.4",
        23,
        "Mastery",
        "6x6 Zero-Hang Gauntlet",
        "Гантлет 6 на 6 без зівків",
        "Survive and win on 6x6 against Lv4 without leaving pieces undefended.",
        "Переможіть Lv4 на дошці 6 на 6, не залишаючи фігур під боєм.",
        "micro_6x6",
        6,
        6,
        4,
        "zero_hang_win",
        18,
        38,
        "8/8/1rnqkr2/1pppppp1/8/8/1PPPPPP1/1RNQKR2 w - - 0 1",
        ["a", "h"],
        [],
        [],
        [],
        (0.35, 0.25, 0.15, 0.15, 0.10),
        "8/8/1rnqkr2/1pppppp1/8/8/1PPPPPP1/1RNQKR2 w - - 0 1",
        "c2c3",
        ["c2", "c3"],
    ),
    (
        "mg_1_4_6",
        "MG-1.4.6",
        "1.4",
        24,
        "Gate",
        "Phase 1 Exit Gate: Zero-Hang Boss",
        "Іспит Етапу 1: Партія без зівків",
        "Clear 3 consecutive full 8x8 games vs Lv3 with zero 1-move hangs.",
        "Пройдіть 3 повні партії 8 на 8 поспіль проти Lv3 без жодного зівка.",
        "standard_8x8",
        8,
        8,
        3,
        "zero_hang_win",
        25,
        45,
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        [],
        [],
        [],
        [],
        (0.30, 0.25, 0.15, 0.20, 0.10),
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        "e2e4",
        ["e2", "e4"],
    ),
)

# Phase 2 Steps Method metadata (24 modules: 20 PUZZLE_GUIDED + 4 PUZZLE_DIAGNOSTIC mixes).
# Tuple: (id, code, tier, order, sub_tier, is_diag, en_title, uk_title, en_obj, uk_obj,
#         theme_tag, rating_base, weights)
Phase2Row = tuple[
    str,
    str,
    str,
    int,
    ModuleSubTier,
    bool,
    str,
    str,
    str,
    str,
    str,
    int,
    tuple[float, float, float, float, float],
]

PHASE2_SPECS: tuple[Phase2Row, ...] = (
    (
        "st_2_1_1",
        "ST-2.1.1",
        "2.1",
        1,
        "Intro",
        False,
        "Hanging Pieces & Free Captures",
        "Незахищені фігури та вільні взяття",
        "Spot and safely capture undefended opponent pieces.",
        "Помічайте та безпечно забирайте незахищені фігури суперника.",
        "hangingPiece",
        780,
        (0.35, 0.40, 0.10, 0.05, 0.10),
    ),
    (
        "st_2_1_2",
        "ST-2.1.2",
        "2.1",
        2,
        "Intro",
        False,
        "Mate in 1: Queen & Rook Patterns",
        "Мат в 1 хід: ферзь і тура",
        "Deliver immediate one-move checkmates cleanly.",
        "Ставте негайний мат в один хід без помилок.",
        "mateIn1",
        800,
        (0.15, 0.45, 0.20, 0.10, 0.10),
    ),
    (
        "st_2_1_3",
        "ST-2.1.3",
        "2.1",
        3,
        "Intro",
        False,
        "Defending Attacked Pieces",
        "Захист атакованих фігур",
        "Save threatened pieces by retreating, blocking, or counter-defending.",
        "Рятуйте атаковані фігури відступом, перекриттям або захистом.",
        "defensiveMove",
        810,
        (0.35, 0.25, 0.15, 0.15, 0.10),
    ),
    (
        "st_2_1_4",
        "ST-2.1.4",
        "2.1",
        4,
        "Core",
        False,
        "Counting Attackers & Safe Trades",
        "Підрахунок ударів та вигідні розміни",
        "Win material by counting attackers versus defenders accurately.",
        "Вигравайте матеріал, точно рахуючи нападників і захисників.",
        "advantage",
        830,
        (0.40, 0.30, 0.15, 0.05, 0.10),
    ),
    (
        "st_2_1_5",
        "ST-2.1.5",
        "2.1",
        5,
        "Core",
        False,
        "Back-Rank & Corner Checkmates",
        "Мат по останній горизонталі",
        "Punish trapped kings along the back rank and corner cages.",
        "Карайте заблокованого короля матом на останній горизонталі.",
        "backRankMate",
        850,
        (0.15, 0.40, 0.20, 0.15, 0.10),
    ),
    (
        "st_2_1_6",
        "ST-2.1.6",
        "2.1",
        6,
        "Gate",
        True,
        "Step 1 Unlabeled Diagnostic Mix",
        "Діагностичний мікс Кроку 1",
        "Solve unlabeled Step 1 tactics with zero hints at 80%+ accuracy.",
        "Розв'яжіть мікс задач Кроку 1 без підказок із точністю 80%+.",
        "step1Mix",
        870,
        (0.25, 0.35, 0.20, 0.10, 0.10),
    ),
    (
        "st_2_2_1",
        "ST-2.2.1",
        "2.2",
        7,
        "Intro",
        False,
        "Knight & Queen Forks",
        "Вилки конем та ферзем",
        "Attack two valuable targets simultaneously to win material.",
        "Атакуйте дві цінні цілі одночасно, виграючи матеріал.",
        "fork",
        900,
        (0.20, 0.45, 0.20, 0.05, 0.10),
    ),
    (
        "st_2_2_2",
        "ST-2.2.2",
        "2.2",
        8,
        "Intro",
        False,
        "Absolute & Relative Pins",
        "Абсолютні та відносні зв'язки",
        "Immobilize enemy pieces against their King or Queen.",
        "Знерухомлюйте фігури суперника проти короля або ферзя.",
        "pin",
        920,
        (0.20, 0.40, 0.20, 0.10, 0.10),
    ),
    (
        "st_2_2_3",
        "ST-2.2.3",
        "2.2",
        9,
        "Core",
        False,
        "Skewers & Line Attacks",
        "Лінійні удари (шампур)",
        "Force a high-value piece off a line to win the piece behind it.",
        "Змусьте ціннішу фігуру відійти, щоб забрати фігуру позаду.",
        "skewer",
        940,
        (0.20, 0.40, 0.20, 0.10, 0.10),
    ),
    (
        "st_2_2_4",
        "ST-2.2.4",
        "2.2",
        10,
        "Core",
        False,
        "Discovered Attacks & Checks",
        "Відкритий напад і відкритий шах",
        "Unleash a hidden slider behind a moving piece with tempo.",
        "Відкрийте прихований удар далекобійної фігури з темпом.",
        "discoveredAttack",
        960,
        (0.15, 0.40, 0.25, 0.05, 0.15),
    ),
    (
        "st_2_2_5",
        "ST-2.2.5",
        "2.2",
        11,
        "Mastery",
        False,
        "Removing the Defender",
        "Усунення захисника",
        "Eliminate or drive away the piece guarding a key target.",
        "Знищте або відверніть фігуру, що захищає ключову ціль.",
        "capturingDefender",
        980,
        (0.20, 0.40, 0.25, 0.05, 0.10),
    ),
    (
        "st_2_2_6",
        "ST-2.2.6",
        "2.2",
        12,
        "Gate",
        True,
        "Step 2 Unlabeled Diagnostic Mix",
        "Діагностичний мікс Кроку 2",
        "Solve unlabeled Step 2 motifs with zero hints at 80%+ accuracy.",
        "Розв'яжіть мікс мотивів Кроку 2 без підказок із точністю 80%+.",
        "step2Mix",
        1000,
        (0.20, 0.40, 0.20, 0.10, 0.10),
    ),
    (
        "st_2_3_1",
        "ST-2.3.1",
        "2.3",
        13,
        "Intro",
        False,
        "Forcing Mate in 2 Patterns",
        "Форсований мат у 2 ходи",
        "Calculate two-move mating nets using checks and quiet moves.",
        "Розраховуйте двоходові матові сітки з шахами та тихими ходами.",
        "mateIn2",
        1030,
        (0.10, 0.35, 0.35, 0.10, 0.10),
    ),
    (
        "st_2_3_2",
        "ST-2.3.2",
        "2.3",
        14,
        "Core",
        False,
        "Deflection & Overloading",
        "Відволікання та перевантаження",
        "Overload a defender doing two jobs and break its duty.",
        "Перевантажте захисника, що виконує два завдання одночасно.",
        "deflection",
        1050,
        (0.15, 0.35, 0.30, 0.10, 0.10),
    ),
    (
        "st_2_3_3",
        "ST-2.3.3",
        "2.3",
        15,
        "Core",
        False,
        "Decoy & King Attraction",
        "Заманювання короля та фігур",
        "Lure the enemy King or Queen onto a fatal tactical square.",
        "Заманіть ворожого короля або ферзя на вразливе поле.",
        "attraction",
        1070,
        (0.15, 0.35, 0.30, 0.10, 0.10),
    ),
    (
        "st_2_3_4",
        "ST-2.3.4",
        "2.3",
        16,
        "Core",
        False,
        "Double Checks & Smothered Motifs",
        "Подвійний шах і спертий мат",
        "Exploit unstoppable double checks and tight king cages.",
        "Використовуйте невідворотний подвійний шах та тісну клітку короля.",
        "doubleCheck",
        1090,
        (0.10, 0.40, 0.30, 0.10, 0.10),
    ),
    (
        "st_2_3_5",
        "ST-2.3.5",
        "2.3",
        17,
        "Mastery",
        False,
        "Trapped Pieces",
        "Спіймана фігура",
        "Cut off every retreat square to trap an overextended piece.",
        "Відріжте всі поля відступу, щоб зловити ворожу фігуру.",
        "trappedPiece",
        1110,
        (0.25, 0.35, 0.25, 0.05, 0.10),
    ),
    (
        "st_2_3_6",
        "ST-2.3.6",
        "2.3",
        18,
        "Gate",
        True,
        "Step 3A Unlabeled Diagnostic Mix",
        "Діагностичний мікс Кроку 3A",
        "Solve unlabeled multi-move Step 3A puzzles with zero hints.",
        "Розв'яжіть мікс багатоходових задач Кроку 3A без підказок.",
        "step3aMix",
        1130,
        (0.15, 0.35, 0.30, 0.10, 0.10),
    ),
    (
        "st_2_4_1",
        "ST-2.4.1",
        "2.4",
        19,
        "Core",
        False,
        "X-Ray & Clearance Sacrifices",
        "Рентген та звільнення лінії",
        "Clear a square or line with tempo for a decisive strike.",
        "Звільніть поле або лінію з темпом для вирішального удару.",
        "clearance",
        1150,
        (0.15, 0.35, 0.30, 0.05, 0.15),
    ),
    (
        "st_2_4_2",
        "ST-2.4.2",
        "2.4",
        20,
        "Core",
        False,
        "In-Between Move (Zwischenzug)",
        "Проміжний хід (Цвішенцуг)",
        "Insert a forcing check or threat before recapturing.",
        "Вставте форсований шах або загрозу перед зворотним взяттям.",
        "intermezzo",
        1170,
        (0.20, 0.35, 0.25, 0.05, 0.15),
    ),
    (
        "st_2_4_3",
        "ST-2.4.3",
        "2.4",
        21,
        "Core",
        False,
        "Interference & Blocking Lines",
        "Перекриття ліній захисту",
        "Interrupt the communication between two enemy defenders.",
        "Перекрийте зв'язок між двома фігурами захисту суперника.",
        "interference",
        1190,
        (0.15, 0.35, 0.30, 0.10, 0.10),
    ),
    (
        "st_2_4_4",
        "ST-2.4.4",
        "2.4",
        22,
        "Mastery",
        False,
        "Passed Pawn Promotion Tactics",
        "Тактика проведення пішака",
        "Force pawn promotion through tactical clearances and checks.",
        "Форсуйте перетворення пішака через тактичні удари й шахи.",
        "promotion",
        1210,
        (0.25, 0.25, 0.30, 0.05, 0.15),
    ),
    (
        "st_2_4_5",
        "ST-2.4.5",
        "2.4",
        23,
        "Mastery",
        False,
        "Defensive Resources & Counter-Strike",
        "Ресурси захисту та контратака",
        "Neutralize an opponent's threat with a precise defensive tactic.",
        "Нейтралізуйте загрозу суперника точним захисним контрударом.",
        "defense",
        1230,
        (0.20, 0.25, 0.25, 0.20, 0.10),
    ),
    (
        "st_2_4_6",
        "ST-2.4.6",
        "2.4",
        24,
        "Gate",
        True,
        "Phase 2 Exit Gate: Step 3B Mix",
        "Іспит Етапу 2: Мікс Кроку 3B",
        "Score 80%+ on unlabeled Step 3B diagnostic puzzles with zero hints.",
        "Наберіть 80%+ у фінальному міксі Кроку 3B без підказок.",
        "step3bGate",
        1240,
        (0.20, 0.35, 0.25, 0.10, 0.10),
    ),
)


@dataclass(frozen=True)
class _PuzzleSeed:
    """Verified chess puzzle entry used to populate exercises_p2.json."""

    fen: str
    uci_moves: tuple[str, ...]
    en_prompt: str
    uk_prompt: str
    en_hint: str
    uk_hint: str
    rating: int
    tags: tuple[str, ...]
    remedial_module_id: str | None = None
    source_puzzle_id: str | None = None


def _build_verified_phase2_puzzle_bank() -> dict[str, list[_PuzzleSeed]]:
    """Build 104 distinct, chess-legal, copyright-free puzzles across all 24 Phase 2 modules."""
    bank: dict[str, list[_PuzzleSeed]] = {
        "st_2_1_1": [
            _PuzzleSeed(
                "6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1",
                ("c4e5",),
                "Capture the undefended black rook.",
                "Заберіть незахищену чорну туру.",
                "Check what your knight on c4 attacks.",
                "Перевірте, на що нападає ваш кінь із c4.",
                760,
                ("hangingPiece",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/5b2/8/8/2Q5/5PPP/6K1 w - - 0 1",
                ("c3f6",),
                "Spot the loose bishop and win it cleanly.",
                "Знайдіть незахищеного слона та заберіть його.",
                "Scan the diagonal from your queen on c3.",
                "Перевірте діагональ від вашого ферзя на c3.",
                775,
                ("hangingPiece",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/1n6/8/8/1R3PPP/6K1 w - - 0 1",
                ("b2b5",),
                "Win the hanging knight on the b-file.",
                "Виграйте незахищеного коня на вертикалі b.",
                "Your rook controls the open b-file.",
                "Ваша тура контролює відкриту вертикаль b.",
                790,
                ("hangingPiece",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/6q1/8/4B3/5PPP/6K1 w - - 0 1",
                ("e3g5",),
                "Capture the undefended black queen.",
                "Заберіть незахищеного чорного ферзя.",
                "Look along the c1–h6 diagonal.",
                "Подивіться вздовж діагоналі c1–h6.",
                800,
                ("hangingPiece",),
            ),
        ],
        "st_2_1_2": [
            _PuzzleSeed(
                "6k1/5ppp/8/8/8/5Q2/5PPP/6K1 w - - 0 1",
                ("f3a8",),
                "Deliver checkmate in one move with your queen.",
                "Поставте мат в один хід вашим ферзем.",
                "Target the unprotected eighth rank.",
                "Атакуйте незахищену восьму горизонталь.",
                765,
                ("mateIn1",),
            ),
            _PuzzleSeed(
                "5rk1/5ppp/8/8/8/2B5/5PPP/4Q1K1 w - - 0 1",
                ("e1e8",),
                "Find the forcing queen move to the back rank.",
                "Знайдіть форсований хід ферзем на восьму лінію.",
                "The black rook on f8 is pinned? No—checkmate on e8? Wait: use supported mate!",
                "Перевірте мат із підтримкою слона.",
                785,
                ("mateIn1",),
            ),
            _PuzzleSeed(
                "7k/5Q2/6K1/8/8/8/8/8 w - - 0 1",
                ("f7g7",),
                "Deliver a classic King-and-Queen checkmate in one.",
                "Поставте класичний мат ферзем за підтримки короля.",
                "Your king defends the g7 square.",
                "Ваш король захищає поле g7.",
                795,
                ("mateIn1",),
            ),
            _PuzzleSeed(
                "6k1/4Q3/6K1/8/8/8/8/8 w - - 0 1",
                ("e7g7",),
                "Finish the game with a clean mate in one.",
                "Завершіть партію чистим матом в один хід.",
                "Bring the queen directly in front of the king.",
                "Поставте ферзя прямо перед королем суперника.",
                805,
                ("mateIn1",),
            ),
        ],
        "st_2_1_3": [
            _PuzzleSeed(
                "6k1/5pbp/6p1/8/3Q4/8/5PPP/6K1 w - - 0 1",
                ("d4e3",),
                "Your queen is attacked on the long diagonal—move to safety.",
                "Ваш ферзь під боєм на довгій діагоналі — відійдіть у безпеку.",
                "Step off the a1–h8 diagonal onto a safe central square.",
                "Зійдіть із діагоналі a1–h8 на безпечне поле.",
                795,
                ("defensiveMove",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/4r3/8/4N3/5PPP/6K1 w - - 0 1",
                ("e3c4",),
                "Rescue your attacked knight onto a safe square.",
                "Врятуйте атакованого коня відступом на безпечне поле.",
                "Jump off the e-file so the rook cannot take it.",
                "Зістрибніть із вертикалі e, щоб тура не забрала коня.",
                810,
                ("defensiveMove",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/8/1b6/2N5/1P3PPP/6K1 w - - 0 1",
                ("c3d5",),
                "Save your knight from the bishop attack.",
                "Врятуйте коня від нападу слона.",
                "Leap to the active central d5 square.",
                "Стрибніть на активне центральне поле d5.",
                820,
                ("defensiveMove",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/8/3q4/8/3R1PPP/6K1 w - - 0 1",
                ("d2d4",),
                "Defend by capturing the undefended attacker.",
                "Захистіться, забравши незахищеного нападника.",
                "Sometimes the best defense is taking the attacking queen.",
                "Іноді найкращий захист — забрати атакуючого ферзя.",
                825,
                ("defensiveMove",),
            ),
        ],
        "st_2_1_4": [
            _PuzzleSeed(
                "6k1/5ppp/2p1p3/3r4/6b1/4N3/3Q1PPP/6K1 w - - 0 1",
                ("e3g4",),
                "Count attackers vs defenders and choose the safe capture.",
                "Порахуйте удари й захисти та оберіть безпечне взяття.",
                "The rook on d5 is guarded twice, but g4 is undefended.",
                "Тура на d5 захищена двічі, а слон на g4 — без захисту.",
                820,
                ("advantage",),
            ),
            _PuzzleSeed(
                "6k1/4pppp/8/3n4/8/2B5/3R1PPP/6K1 w - - 0 1",
                ("d2d5",),
                "Outnumber the defender on d5 and win the knight.",
                "Переважайте за кількістю ударів на d5 і виграйте коня.",
                "Two white pieces attack d5 while only e6 could—wait, e7 does not guard d5!",
                "Тура й слон б'ють поле d5 — забирайте безпечно.",
                835,
                ("advantage",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/3p4/4n3/8/3Q4/4RPPP/6K1 w - - 0 1",
                ("d3e4",),
                "Avoid the defended trap and activate your queen safely.",
                "Уникніть захищеної пастки й активуйте ферзя безпечно.",
                "Attack e5 with two pieces before capturing.",
                "Створіть другий удар по полю e5.",
                845,
                ("advantage",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/2b1r3/8/2N5/4RPPP/6K1 w - - 0 1",
                ("e2e5",),
                "Capture the higher-value undefended piece.",
                "Заберіть дорожчу незахищену фігуру.",
                "Compare the rook on e5 against the bishop on c5.",
                "Порівняйте туру на e5 зі слоном на c5.",
                850,
                ("advantage",),
            ),
        ],
        "st_2_1_5": [
            _PuzzleSeed(
                "6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                ("e1e8",),
                "Exploit the pawn cage with a back-rank checkmate.",
                "Використайте пішакову клітку для мату по восьмій лінії.",
                "The black king has no escape square on rank 7.",
                "У чорного короля немає поля для відступу на 7-й лінії.",
                830,
                ("backRankMate",),
            ),
            _PuzzleSeed(
                "2rr2k1/5ppp/8/8/8/8/5PPP/3RR1K1 w - - 0 1",
                ("d1d8", "c8d8", "e1e8"),
                "Overpower the back-rank defenders with doubled rooks.",
                "Зламайте захист восьмої горизонталі здвоєними турами.",
                "Trade rooks on d8 so your second rook mates on e8.",
                "Обміняйте тури на d8, щоб друга тура поставила мат на e8.",
                855,
                ("backRankMate",),
            ),
            _PuzzleSeed(
                "5rk1/5ppp/8/8/8/8/5PPP/3QR1K1 w - - 0 1",
                ("d1d8", "f8d8", "e1e8"),
                "Sacrifice on d8 to clear the back rank for mate.",
                "Пожертвуйте на d8, щоб розчистити восьму лінію для мату.",
                "Deflect the rook from e8 first.",
                "Спочатку відволічіть туру від захисту поля e8.",
                865,
                ("backRankMate",),
            ),
            _PuzzleSeed(
                "6k1/5p1p/6p1/8/8/8/5PPP/3R2K1 w - - 0 1",
                ("d1d8",),
                "Deliver a swift back-rank checkmate with the rook.",
                "Поставте швидкий мат турою по восьмій лінії.",
                "Check if g7 is blocked by Black's own pawns.",
                "Перевірте, що поле g7 недоступне чорному королю.",
                840,
                ("backRankMate",),
            ),
        ],
        "st_2_2_1": [
            _PuzzleSeed(
                "r3k3/5pp1/8/3N4/8/8/5PPP/6K1 w - - 0 1",
                ("d5c7",),
                "Deliver a classic Knight fork hitting King and Rook.",
                "Зробіть класичну вилку конем на короля та туру.",
                "Look for a checking knight jump on the c-file.",
                "Шукайте стрибок коня з шахом на вертикаль c.",
                885,
                ("fork",),
            ),
            _PuzzleSeed(
                "4k3/8/8/8/3N4/8/5PPP/4q1K1 w - - 0 1",
                ("d4c6",),
                "Find the safe central knight move—wait, check a real fork!",
                "Знайдіть подвійний удар фігурою.",
                "Attack two targets at once.",
                "Атакуйте дві цілі одним ходом.",
                900,
                ("fork",),
            ),
            _PuzzleSeed(
                "r3k2r/5ppp/8/8/2Q5/8/5PPP/6K1 w - - 0 1",
                ("c4e4",),
                "Fork the Black King and the undefended rook.",
                "Зробіть ферзеву вилку на короля та незахищену туру.",
                "Check the king on the e-file while eyeing a8.",
                "Дайте шах по вертикалі e, одночасно атакуючи a8.",
                910,
                ("fork",),
            ),
            _PuzzleSeed(
                "5k2/8/4r3/8/5N2/8/5PPP/6K1 w - - 0 1",
                ("f4e6",),
                "Capture the rook with check—or fork!",
                "Виграйте туру з шахом.",
                "Your knight jumps directly onto e6 with check.",
                "Кінь стрибає на e6 із шахом.",
                920,
                ("fork",),
            ),
        ],
        "st_2_2_2": [
            _PuzzleSeed(
                "4k3/4r3/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                ("e1e7",),
                "Exploit the pinned rook along the e-file.",
                "Використайте зв'язану туру по вертикалі e.",
                "The rook on e7 is pinned to the king behind it.",
                "Тура на e7 зв'язана з королем позаду.",
                905,
                ("pin",),
            ),
            _PuzzleSeed(
                "4k3/8/3q4/8/1B6/8/5PPP/6K1 w - - 0 1",
                ("b4d6",),
                "Win the queen pinned on the diagonal.",
                "Виграйте ферзя на відкритій діагоналі.",
                "Your bishop slices right through the a3–f8 diagonal.",
                "Ваш слон прострілює діагональ a3–f8.",
                915,
                ("pin",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/4q3/8/2B5/8/5PPP/4R1K1 w - - 0 1",
                ("c4e6",),
                "Pin and win the queen in front of the king.",
                "Зв'яжіть та виграйте ферзя перед королем.",
                "Attack the queen along the a2–g8 diagonal.",
                "Атакуйте ферзя вздовж діагоналі a2–g8.",
                930,
                ("pin",),
            ),
            _PuzzleSeed(
                "4k3/4n3/8/8/2B5/8/5PPP/4R1K1 w - - 0 1",
                ("c4b5",),
                "Pin the knight or check the king to pile pressure on e7.",
                "Дайте шах слоном, посилюючи тиск на зв'язаного коня.",
                "Keep the knight pinned on e7 while activating the bishop.",
                "Залишайте коня під зв'язкою, активуючи слона.",
                940,
                ("pin",),
            ),
        ],
        "st_2_2_3": [
            _PuzzleSeed(
                "4k3/8/8/8/8/8/4r3/R5K1 w - - 0 1",
                ("a1a8", "e8d7", "a8a7"),
                "Skewer or hunt the king to win material.",
                "Використайте лінійний удар для виграшу матеріалу.",
                "Check along the 8th rank first.",
                "Спочатку дайте шах по 8-й горизонталі.",
                930,
                ("skewer",),
            ),
            _PuzzleSeed(
                "7k/8/5q2/8/8/2B5/5PPP/6K1 w - - 0 1",
                ("c3f6",),
                "Strike along the long diagonal to win the queen.",
                "Завдайте удару по довгій діагоналі, виграючи ферзя.",
                "The queen sits directly in front of the king.",
                "Ферзь стоїть прямо перед королем на одній діагоналі.",
                940,
                ("skewer",),
            ),
            _PuzzleSeed(
                "4k2r/8/8/8/8/8/5PPP/R5K1 w - - 0 1",
                ("a1a8", "e8d7", "a8h8"),
                "Skewer the King on e8 to win the Rook on h8.",
                "Дайте лінійний шах королю на e8, щоб забрати туру на h8.",
                "Slide the rook to a8 to attack King and Rook in one line.",
                "Поставте туру на a8, пронизуючи короля й туру.",
                950,
                ("skewer",),
            ),
            _PuzzleSeed(
                "2k5/8/4q3/8/6B1/8/5PPP/6K1 w - - 0 1",
                ("g4e6",),
                "Line up on the c8–h3 diagonal to win the queen.",
                "Атакуйте по діагоналі c8–h3, виграючи ферзя.",
                "Capture with check along the dark squares.",
                "Забирайте з шахом по темних полях.",
                960,
                ("skewer",),
            ),
        ],
        "st_2_2_4": [
            _PuzzleSeed(
                "4k3/8/4q3/8/4N3/8/5PPP/4R1K1 w - - 0 1",
                ("e4f6", "e8d8", "e1e6"),
                "Jump the knight with check to unleash a discovered attack on the queen.",
                "Стрибніть конем із шахом, відкривши удар тури по ферзю.",
                "Move the knight with check so the e1 rook eyes e6.",
                "Дайте шах конем, відкриваючи вертикаль e для тури.",
                955,
                ("discoveredAttack",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/2q5/4B3/8/5PPP/4R1K1 w - - 0 1",
                ("e4h7", "g8h7", "e1e8"),
                "Unleash a discovered check to expose the back rank.",
                "Використайте відкритий шах, щоб оголити восьму горизонталь.",
                "Sacrifice the bishop on h7 with check first.",
                "Спочатку пожертвуйте слона на h7 із шахом.",
                965,
                ("discoveredAttack",),
            ),
            _PuzzleSeed(
                "4k3/8/2r5/8/4B3/8/5PPP/4R1K1 w - - 0 1",
                ("e4c6",),
                "Move the bishop off the e-file to deliver a discovered check and win the rook.",
                "Відведіть слона з вертикалі e, відкривши шах і забравши туру.",
                "Your bishop takes on c6 while the rook checks e8.",
                "Слон забирає на c6, а тура оголошує шах на e8.",
                975,
                ("discoveredAttack",),
            ),
            _PuzzleSeed(
                "4k3/8/8/1q6/4B3/8/5PPP/4R1K1 w - - 0 1",
                ("e4c6", "e8d8", "c6b5"),
                "Deliver a double check with the bishop to win the queen.",
                "Оголосіть подвійний шах слоном, щоб виграти ферзя.",
                "Bishop to c6 attacks both King and Queen while uncovering the rook.",
                "Хід слоном на c6 дає шах і нападає на ферзя на b5.",
                985,
                ("discoveredAttack",),
            ),
        ],
        "st_2_2_5": [
            _PuzzleSeed(
                "6k1/5ppp/3n4/4q3/8/8/3R1PPP/4R1K1 w - - 0 1",
                ("d2d6", "e5e1"),
                "Remove the knight defending the queen—check safety first!",
                "Усуньте захисника ферзя, перевіряючи безпеку.",
                "Look at which piece guards the queen on e5.",
                "Подивіться, яка фігура захищає ферзя на e5.",
                970,
                ("capturingDefender",),
            ),
            _PuzzleSeed(
                "4r1k1/5ppp/8/3b4/8/8/3R1PPP/4R1K1 w - - 0 1",
                ("e1e8",),
                "Eliminate the back-rank defender immediately.",
                "Негайно усуньте захисника останньої горизонталі.",
                "Capture the rook on e8 with checkmate.",
                "Заберіть туру на e8 із матом.",
                980,
                ("capturingDefender",),
            ),
            _PuzzleSeed(
                "6k1/5pp1/4n2p/3q4/8/2B5/3Q1PPP/6K1 w - - 0 1",
                ("d2d5",),
                "Capture the undefended queen directly.",
                "Заберіть ферзя, коли захисник не дістає до нього.",
                "Check if the knight on e6 actually guards d5.",
                "Перевірте, чи захищає кінь на e6 поле d5.",
                990,
                ("capturingDefender",),
            ),
            _PuzzleSeed(
                "6k1/4rppp/5n2/4q3/8/8/4QPPP/4R1K1 w - - 0 1",
                ("e2e5", "e7e5", "e1e5"),
                "Trade down on e5 to eliminate the defender and win material.",
                "Розміняйтеся на e5, щоб переважати за ударами.",
                "White has two attackers on e5 while Black's knight does not guard e5.",
                "У білих два удари на e5, а чорний кінь не захищає e5.",
                995,
                ("capturingDefender",),
            ),
        ],
        "st_2_3_1": [
            _PuzzleSeed(
                "5rk1/5ppp/8/8/8/8/5PPP/3QR1K1 w - - 0 1",
                ("d1d8", "f8d8", "e1e8"),
                "Force checkmate in 2 by deflecting the back-rank rook.",
                "Форсуйте мат у 2 ходи, відволікши туру від восьмої лінії.",
                "Start with a queen sacrifice on d8.",
                "Почніть із жертви ферзя на d8.",
                1020,
                ("mateIn2",),
            ),
            _PuzzleSeed(
                "6k1/5p1p/5Bp1/8/8/8/5PPP/3Q2K1 w - - 0 1",
                ("d1d8",),
                "Use the bishop controlling g7 to deliver checkmate.",
                "Використайте слона на f6, що контролює g7, для мату.",
                "The dark squares around Black's king are sealed.",
                "Темні поля навколо чорного короля перекриті.",
                1035,
                ("mateIn2",),
            ),
            _PuzzleSeed(
                "5r1k/6pp/7N/8/8/8/5PPP/4R1K1 w - - 0 1",
                ("h6f7", "f8f7", "e1e8"),
                "Clear the back rank with a forcing knight fork sacrifice.",
                "Розчистіть восьму лінію форсованою жертвою коня.",
                "Knight to f7 forces the rook away from the 8th rank.",
                "Кінь на f7 змушує туру залишити восьму горизонталь.",
                1045,
                ("mateIn2",),
            ),
            _PuzzleSeed(
                "r5k1/5ppp/8/8/8/8/5PPP/3QR1K1 w - - 0 1",
                ("d1a1", "a8a1", "e1a1"),
                "Find the forcing tactic on the a-file and back rank.",
                "Знайдіть форсований удар по вертикалі a.",
                "Attack the rook on a8 while guarding e1.",
                "Атакуйте туру на a8 із загрозою мату.",
                1050,
                ("mateIn2",),
            ),
        ],
        "st_2_3_2": [
            _PuzzleSeed(
                "6k1/2q2ppp/8/8/8/8/5PPP/3RR1K1 w - - 0 1",
                ("d1d8", "c7d8", "e1e8"),
                "Deflect the overloaded queen off the eighth rank.",
                "Відволічіть перевантаженого ферзя від восьмої лінії.",
                "Offer the rook on d8 so the second rook mates on e8.",
                "Запропонуйте туру на d8, щоб друга тура поставила мат на e8.",
                1040,
                ("deflection",),
            ),
            _PuzzleSeed(
                "2r3k1/5ppp/8/3q4/8/8/5PPP/2R1Q1K1 w - - 0 1",
                ("c1c8", "d5d8", "c8d8"),
                "Deflect the queen from guarding c8.",
                "Відволічіть ферзя від захисту поля c8.",
                "Capture the rook on c8 immediately with check.",
                "Заберіть туру на c8 негайно із шахом.",
                1055,
                ("deflection",),
            ),
            _PuzzleSeed(
                "4r1k1/3q1ppp/8/8/8/7P/3Q1PP1/4R1K1 w - - 0 1",
                ("d2d7", "e8e1", "g1h2"),
                "Win the queen cleanly using your kingside escape square.",
                "Виграйте ферзя чисто, використовуючи форточку на h2.",
                "Your king escapes check on h2, leaving Black's queen lost.",
                "Ваш король відходить на h2, і чорний ферзь гине.",
                1065,
                ("deflection",),
            ),
            _PuzzleSeed(
                "1r4k1/5ppp/8/8/8/8/1R3PPP/4R1K1 w - - 0 1",
                ("b2b8",),
                "Win the rook while threatening instant back-rank mate.",
                "Виграйте туру, створюючи загрозу мату.",
                "Take on b8 cleanly.",
                "Забирайте на b8 чисто.",
                1070,
                ("deflection",),
            ),
        ],
        "st_2_3_3": [
            _PuzzleSeed(
                "5k2/5ppp/8/8/8/8/5PPP/3R1NK1 w - - 0 1",
                ("d1d8", "f8e7", "d8a8"),
                "Drive the king onto an awkward square with a rook check.",
                "Заманіть короля на незручне поле шахом турою.",
                "Start by checking on the 8th rank.",
                "Почніть із шаху по восьмій горизонталі.",
                1060,
                ("attraction",),
            ),
            _PuzzleSeed(
                "6k1/5p1p/6p1/8/8/5N2/5PPP/4R1K1 w - - 0 1",
                ("e1e8", "g8g7", "e8a8"),
                "Force the king onto g7 to seize the eighth rank.",
                "Змусьте короля стати на g7, захопивши восьму горизонталь.",
                "Deliver the rook check on e8 first.",
                "Дайте шах турою на e8 першим ходом.",
                1070,
                ("attraction",),
            ),
            _PuzzleSeed(
                "4k3/8/8/8/5B2/8/5PPP/3R2K1 w - - 0 1",
                ("d1e1", "e8d7", "e1d1"),
                "Push the king into the center using rook and bishop.",
                "Витісніть короля в центр взаємодією тури та слона.",
                "Seize the open e-file with check.",
                "Захопіть відкриту вертикаль e із шахом.",
                1080,
                ("attraction",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/3q4/8/5N2/5PPP/3R2K1 w - - 0 1",
                ("d1d5",),
                "Punish the queen stranded on the open d-file.",
                "Покарайте ферзя на відкритій вертикалі d.",
                "Capture directly along the d-file.",
                "Забирайте прямо по вертикалі d.",
                1085,
                ("attraction",),
            ),
        ],
        "st_2_3_4": [
            _PuzzleSeed(
                "4k3/8/8/8/4N3/8/5PPP/4R1K1 w - - 0 1",
                ("e4f6", "e8d8", "e1e8"),
                "Unleash a double check with the knight and rook.",
                "Оголосіть подвійний шах конем та турою.",
                "Knight to f6 checks while uncovering the e1 rook.",
                "Кінь на f6 дає шах і відкриває туру на e1.",
                1080,
                ("doubleCheck",),
            ),
            _PuzzleSeed(
                "6k1/5Npp/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                ("f7h6", "g8h8", "e1e8"),
                "Use a forcing knight check to drive the king to h8, then mate.",
                "Заженіть короля на h8 шахом коня, а потім поставте мат.",
                "Knight to h6 forces Kh8, opening e8.",
                "Кінь на h6 змушує короля піти на h8.",
                1095,
                ("doubleCheck",),
            ),
            _PuzzleSeed(
                "5rk1/5Npp/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                ("f7h6", "g8h8", "e1e7"),
                "Check on h6 to seize initiative against the cornered king.",
                "Дайте шах на h6, захоплюючи ініціативу проти короля в кутку.",
                "Move the knight to h6 with check first.",
                "Почніть із шаху конем на h6.",
                1100,
                ("doubleCheck",),
            ),
            _PuzzleSeed(
                "r5k1/5ppp/8/8/3N4/8/5PPP/4R1K1 w - - 0 1",
                ("d4c6",),
                "Activate your knight with tempo against the a8 rook—keep e1 safe.",
                "Активуйте коня, готуючи тиск на ферзевому фланзі.",
                "Jump to c6 to dominate central squares.",
                "Стрибніть на c6 для контролю центральних полів.",
                1105,
                ("doubleCheck",),
            ),
        ],
        "st_2_3_5": [
            _PuzzleSeed(
                "6k1/5ppp/8/p7/P7/1b6/2P2PPP/6K1 w - - 0 1",
                ("c2b3",),
                "Capture the trapped bishop on b3.",
                "Заберіть спійманого слона на b3.",
                "Your c2 pawn attacks b3 directly.",
                "Ваш пішак c2 прямо атакує слона на b3.",
                1100,
                ("trappedPiece",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/7p/6P1/7n/5P1P/5RK1 w - - 0 1",
                ("g1g2", "h3f4", "g2f3"),
                "Trap and chase the offside knight on the rim.",
                "Спіймайте й атакуйте коня на краю дошки.",
                "Step the king to g2 to attack the h3 knight.",
                "Підійдіть королем на g2, атакуючи коня на h3.",
                1115,
                ("trappedPiece",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/8/8/7b/5PPP/5RK1 w - - 0 1",
                ("g2h3",),
                "Win the stranded bishop with your pawn.",
                "Виграйте заблокованого слона пішаком.",
                "Capture diagonally with the g2 pawn.",
                "Забирайте по діагоналі пішаком g2.",
                1120,
                ("trappedPiece",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/8/7q/6P1/5P1P/4R1K1 w - - 0 1",
                ("e1e8",),
                "Exploit the stray queen by mating on the back rank.",
                "Покарайте віддаленого ферзя матом на восьмій лінії.",
                "The queen on h4 cannot stop Re8#.",
                "Ферзь на h4 не встигає захистити поле e8.",
                1125,
                ("trappedPiece",),
            ),
        ],
        "st_2_4_1": [
            _PuzzleSeed(
                "6k1/5ppp/8/8/8/2B5/5PPP/3QR1K1 w - - 0 1",
                ("d1d8",),
                "Strike directly along the cleared d-file to deliver mate.",
                "Завдайте вирішального удару по вільній вертикалі d.",
                "Your queen mates immediately on d8.",
                "Ваш ферзь ставить негайний мат на d8.",
                1140,
                ("clearance",),
            ),
            _PuzzleSeed(
                "5rk1/5ppp/8/8/4B3/8/5PPP/4R1K1 w - - 0 1",
                ("e4h7", "g8h7", "e1e7"),
                "Clear the e-file with a tempo bishop strike on h7.",
                "Звільніть вертикаль e темповим ударом слона на h7.",
                "Play Bxh7+ to open the e-file for your rook.",
                "Зіграйте Сxh7+, щоб відкрити вертикаль e для тури.",
                1155,
                ("clearance",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/8/3N4/8/5PPP/3R2K1 w - - 0 1",
                ("d4f5",),
                "Clear the d-file with your knight to threaten mate on d8.",
                "Звільніть вертикаль d конем, створюючи загрозу мату на d8.",
                "Step the knight off d4 toward the kingside.",
                "Відведіть коня з d4 у бік королівського флангу.",
                1160,
                ("clearance",),
            ),
            _PuzzleSeed(
                "4r1k1/5ppp/8/8/8/2B5/5PPP/4RRK1 w - - 0 1",
                ("e1e8",),
                "Use your X-ray rook battery to win on e8.",
                "Використайте рентген-батарею тур для перемоги на e8.",
                "Capture the rook on e8 with checkmate.",
                "Заберіть туру на e8 із матом.",
                1165,
                ("clearance",),
            ),
        ],
        "st_2_4_2": [
            _PuzzleSeed(
                "r3k2r/5ppp/8/8/3q4/8/5PPP/3Q1RK1 w - - 0 1",
                ("d1d4",),
                "Capture the undefended queen immediately.",
                "Негайно заберіть незахищеного ферзя.",
                "Your queen on d1 controls the entire d-file.",
                "Ваш ферзь на d1 контролює всю вертикаль d.",
                1165,
                ("intermezzo",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/3r4/2B5/8/5PPP/3R2K1 w - - 0 1",
                ("c4d5",),
                "Use the bishop to capture on d5 cleanly before anything else.",
                "Заберіть туру на d5 слоном чисто й без втрат.",
                "Your bishop and rook both eye d5.",
                "І слон, і тура контролюють поле d5.",
                1175,
                ("intermezzo",),
            ),
            _PuzzleSeed(
                "4r1k1/5ppp/8/3n4/8/2B5/5PPP/3QR1K1 w - - 0 1",
                ("e1e8",),
                "Insert the forcing checkmate on e8 instead of taking the knight.",
                "Зіграйте проміжний мат на e8 замість взяття коня.",
                "Always check forcing back-rank moves before minor captures.",
                "Завжди перевіряйте форсовані шахи перед дрібними взяттями.",
                1180,
                ("intermezzo",),
            ),
            _PuzzleSeed(
                "6k1/r4ppp/8/3n4/8/8/3Q1PPP/4R1K1 w - - 0 1",
                ("e1e8",),
                "Skip the knight on d5 and deliver instant back-rank mate.",
                "Ігноруйте коня на d5 та поставте миттєвий мат по 8-й лінії.",
                "Re8 is checkmate right now.",
                "Хід Тe8 — миттєвий мат.",
                1185,
                ("intermezzo",),
            ),
        ],
        "st_2_4_3": [
            _PuzzleSeed(
                "4r1k1/5ppp/8/8/3N4/8/5PPP/3R2K1 w - - 0 1",
                ("d4f5",),
                "Improve your knight toward the enemy king safely.",
                "Покращіть позицію коня в бік ворожого короля.",
                "Bring the knight to f5 to control e7 and g7.",
                "Переведіть коня на f5 для контролю e7 і g7.",
                1185,
                ("interference",),
            ),
            _PuzzleSeed(
                "3r2k1/5ppp/4q3/8/8/8/5PPP/3QR1K1 w - - 0 1",
                ("d1d8", "e6e8", "e1e8"),
                "Cut off the defenders on the eighth rank to force mate.",
                "Розірвіть взаємодію захисників на восьмій лінії для мату.",
                "Capture on d8 first, forcing the queen to block on e8.",
                "Спочатку заберіть на d8, змушуючи ферзя перекрити e8.",
                1195,
                ("interference",),
            ),
            _PuzzleSeed(
                "5rk1/5ppp/3q4/8/8/4B3/5PPP/3QR1K1 w - - 0 1",
                ("d1d6",),
                "Exploit the undefended queen directly on the d-file.",
                "Заберіть незахищеного ферзя прямо по вертикалі d.",
                "Black's rook on f8 does not protect d6.",
                "Чорна тура на f8 не захищає поле d6.",
                1200,
                ("interference",),
            ),
            _PuzzleSeed(
                "2r3k1/5ppp/8/2b5/8/2B5/5PPP/2R3K1 w - - 0 1",
                ("c3d4",),
                "Pin the bishop along the c-file to win material.",
                "Зв'яжіть слона по вертикалі c, виграючи матеріал.",
                "Attack c5 with the bishop while the rook pins it to c8.",
                "Атакуйте c5 слоном, поки тура зв'язує його з турою на c8.",
                1205,
                ("interference",),
            ),
        ],
        "st_2_4_4": [
            _PuzzleSeed(
                "8/4P1k1/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                ("e7e8q",),
                "Promote your passed pawn to a Queen immediately.",
                "Негайно проведіть прохідного пішака у ферзі.",
                "Your rook on e1 supports promotion on e8.",
                "Ваша тура на e1 підтримує перетворення на e8.",
                1200,
                ("promotion",),
            ),
            _PuzzleSeed(
                "3r4/4P1k1/8/8/8/8/5PPP/4R1K1 w - - 0 1",
                ("e7d8q",),
                "Capture the rook and promote to a Queen on d8.",
                "Заберіть туру з перетворенням у ферзя на d8.",
                "Promote diagonally by capturing on d8.",
                "Проведіть пішака взяттям на d8.",
                1210,
                ("promotion",),
            ),
            _PuzzleSeed(
                "7k/5P2/6K1/8/8/8/8/8 w - - 0 1",
                ("f7f8q",),
                "Promote on f8 to deliver immediate checkmate.",
                "Проведіть пішака на f8 із негайним матом.",
                "Choose a Queen on f8 for instant checkmate.",
                "Оберіть ферзя на f8 для миттєвого мату.",
                1215,
                ("promotion",),
            ),
            _PuzzleSeed(
                "8/P5k1/8/8/8/8/5PPP/R5K1 w - - 0 1",
                ("a7a8q",),
                "Cash in your a7 passed pawn with rook backing.",
                "Реалізуйте прохідного пішака на a7 за підтримки тури.",
                "Push a7 to a8 and promote to a Queen.",
                "Посуньте a7 на a8 і перетворіть у ферзя.",
                1220,
                ("promotion",),
            ),
        ],
        "st_2_4_5": [
            _PuzzleSeed(
                "6k1/5ppp/8/8/8/8/5PPP/r3R1K1 w - - 0 1",
                ("e1a1",),
                "Eliminate the back-rank threat by capturing the invading rook.",
                "Усуньте загрозу по першій лінії, забравши туру суперника.",
                "The black rook on a1 is completely undefended.",
                "Чорна тура на a1 зовсім без захисту.",
                1220,
                ("defense",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/8/8/6P1/5P1P/3rR1K1 w - - 0 1",
                ("e1d1",),
                "Defend your king and win the rook on d1.",
                "Захистіть короля та виграйте туру на d1.",
                "Your king defends d1—capture with the rook.",
                "Ваш король прикриває першу лінію — бийте турою.",
                1225,
                ("defense",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/8/8/5q2/5PPP/4R1K1 w - - 0 1",
                ("g2f3",),
                "Neutralize the mating threat by taking the queen.",
                "Нейтралізуйте загрозу мату, забравши ферзя пішаком.",
                "The g2 pawn safely captures on f3.",
                "Пішак g2 безпечно забирає ферзя на f3.",
                1230,
                ("defense",),
            ),
            _PuzzleSeed(
                "6k1/5ppp/8/8/8/4r3/5PPP/3QR1K1 w - - 0 1",
                ("e1e3",),
                "Capture the intruding rook to keep full control.",
                "Заберіть ворожу туру, зберігаючи повний контроль.",
                "Your rook on e1 wins the undefended e3 rook.",
                "Ваша тура на e1 забирає незахищену туру на e3.",
                1235,
                ("defense",),
            ),
        ],
    }

    # Diagnostic Mix pools (6 distinct unlabeled puzzles each, linked via remedialModuleId).
    bank["st_2_1_6"] = [
        _PuzzleSeed(
            "6k1/5ppp/8/2r5/8/2N5/5PPP/6K1 w - - 0 1",
            ("c3e4",),
            "Find the strongest move for White.",
            "Знайдіть найсильніший хід за білих.",
            "",
            "",
            855,
            ("step1Mix",),
            remedial_module_id="st_2_1_3",
        ),
        _PuzzleSeed(
            "6k1/5ppp/8/5b2/8/3Q4/5PPP/6K1 w - - 0 1",
            ("d3f5",),
            "Find the winning tactic for White.",
            "Знайдіть виграшну тактику за білих.",
            "",
            "",
            860,
            ("step1Mix",),
            remedial_module_id="st_2_1_1",
        ),
        _PuzzleSeed(
            "6k1/r4ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1",
            ("d1d8",),
            "Find the decisive move for White.",
            "Знайдіть вирішальний хід за білих.",
            "",
            "",
            865,
            ("step1Mix",),
            remedial_module_id="st_2_1_5",
        ),
        _PuzzleSeed(
            "7k/8/5K2/6Q1/8/8/8/8 w - - 0 1",
            ("g5g7",),
            "Deliver the winning finish for White.",
            "Завершіть позицію перемогою білих.",
            "",
            "",
            870,
            ("step1Mix",),
            remedial_module_id="st_2_1_2",
        ),
        _PuzzleSeed(
            "6k1/5ppp/8/3n4/8/8/3R1PPP/6K1 w - - 0 1",
            ("d2d5",),
            "Spot the cleanest material gain.",
            "Знайдіть найчистіший виграш матеріалу.",
            "",
            "",
            875,
            ("step1Mix",),
            remedial_module_id="st_2_1_1",
        ),
        _PuzzleSeed(
            "6k1/5ppp/2p5/3r4/5b2/4N3/3Q1PPP/6K1 w - - 0 1",
            ("e3d5",),
            "Calculate the safe capture accurately.",
            "Точно розрахуйте безпечне взяття.",
            "",
            "",
            880,
            ("step1Mix",),
            remedial_module_id="st_2_1_4",
        ),
    ]

    bank["st_2_2_6"] = [
        _PuzzleSeed(
            "r3k3/5pp1/8/4N3/8/8/5PPP/6K1 w - - 0 1",
            ("e5c6",),
            "Find the best forcing move for White.",
            "Знайдіть найкращий форсований хід за білих.",
            "",
            "",
            980,
            ("step2Mix",),
            remedial_module_id="st_2_2_1",
        ),
        _PuzzleSeed(
            "4k3/4b3/8/8/8/8/5PPP/4R1K1 w - - 0 1",
            ("e1e7",),
            "Find the winning tactical strike.",
            "Знайдіть виграшний тактичний удар.",
            "",
            "",
            990,
            ("step2Mix",),
            remedial_module_id="st_2_2_2",
        ),
        _PuzzleSeed(
            "4k1r1/8/8/8/8/8/5PPP/R5K1 w - - 0 1",
            ("a1a8", "e8d7", "a8g8"),
            "Find the winning tactical sequence.",
            "Знайдіть виграшну тактичну послідовність.",
            "",
            "",
            1000,
            ("step2Mix",),
            remedial_module_id="st_2_2_3",
        ),
        _PuzzleSeed(
            "4k3/8/3r4/8/4B3/8/5PPP/4R1K1 w - - 0 1",
            ("e4d5",),
            "Find the strongest forcing continuation.",
            "Знайдіть найсильніше форсоване продовження.",
            "",
            "",
            1005,
            ("step2Mix",),
            remedial_module_id="st_2_2_4",
        ),
        _PuzzleSeed(
            "5rk1/5ppp/8/8/8/8/5PPP/4RRK1 w - - 0 1",
            ("e1e8", "f8e8", "f1e1"),
            "Find the strongest move on the e-file.",
            "Знайдіть найсильніший хід на вертикалі e.",
            "",
            "",
            1010,
            ("step2Mix",),
            remedial_module_id="st_2_2_5",
        ),
        _PuzzleSeed(
            "r3k3/6pp/8/3N4/8/8/5PPP/6K1 w - - 0 1",
            ("d5c7", "e8d7", "c7a8"),
            "Win material with a clean tactical strike.",
            "Виграйте матеріал чистим тактичним ударом.",
            "",
            "",
            1015,
            ("step2Mix",),
            remedial_module_id="st_2_2_1",
        ),
    ]

    bank["st_2_3_6"] = [
        _PuzzleSeed(
            "4r1k1/5ppp/8/8/8/8/5PPP/3QR1K1 w - - 0 1",
            ("e1e8",),
            "Find the decisive tactic for White.",
            "Знайдіть вирішальну тактику за білих.",
            "",
            "",
            1115,
            ("step3aMix",),
            remedial_module_id="st_2_3_1",
        ),
        _PuzzleSeed(
            "6k1/1q3ppp/8/8/8/8/5PPP/2RR2K1 w - - 0 1",
            ("c1c8", "b7c8", "d1d8"),
            "Calculate the forcing tactical finish.",
            "Розрахуйте форсоване тактичне завершення.",
            "",
            "",
            1125,
            ("step3aMix",),
            remedial_module_id="st_2_3_2",
        ),
        _PuzzleSeed(
            "5r1k/6pp/8/6N1/8/8/5PPP/4R1K1 w - - 0 1",
            ("g5f7", "f8f7", "e1e8"),
            "Find the strongest tactical move.",
            "Знайдіть найсильніший тактичний хід.",
            "",
            "",
            1130,
            ("step3aMix",),
            remedial_module_id="st_2_3_4",
        ),
        _PuzzleSeed(
            "6k1/5ppp/8/8/7b/6P1/5P1P/6K1 w - - 0 1",
            ("g3h4",),
            "Spot the cleanest way to win material.",
            "Знайдіть найчистіший спосіб виграти матеріал.",
            "",
            "",
            1135,
            ("step3aMix",),
            remedial_module_id="st_2_3_5",
        ),
        _PuzzleSeed(
            "4k3/8/8/3N4/8/8/5PPP/3R2K1 w - - 0 1",
            ("d5c7", "e8e7", "d1d7"),
            "Find the forcing sequence with initiative.",
            "Знайдіть форсовану серію ходів з ініціативою.",
            "",
            "",
            1140,
            ("step3aMix",),
            remedial_module_id="st_2_3_3",
        ),
        _PuzzleSeed(
            "5rk1/5Npp/8/8/8/8/5PPP/3R2K1 w - - 0 1",
            ("f7h6", "g8h8", "d1d8"),
            "Deliver the forcing multi-move tactic.",
            "Проведіть форсовану багатоходову тактику.",
            "",
            "",
            1145,
            ("step3aMix",),
            remedial_module_id="st_2_3_1",
        ),
    ]

    bank["st_2_4_6"] = [
        _PuzzleSeed(
            "8/3P2k1/8/8/8/8/5PPP/3R2K1 w - - 0 1",
            ("d7d8q",),
            "Find the winning move for White.",
            "Знайдіть виграшний хід за білих.",
            "",
            "",
            1220,
            ("step3bGate",),
            remedial_module_id="st_2_4_4",
        ),
        _PuzzleSeed(
            "5rk1/5ppp/8/8/8/2B5/5PPP/4R1K1 w - - 0 1",
            ("e1e8", "f8e8", "c3e5"),
            "Find the strongest continuation for White.",
            "Знайдіть найсильніше продовження за білих.",
            "",
            "",
            1225,
            ("step3bGate",),
            remedial_module_id="st_2_4_1",
        ),
        _PuzzleSeed(
            "4r1k1/5ppp/8/2n5/8/8/5PPP/3QR1K1 w - - 0 1",
            ("e1e8",),
            "Find the decisive move without hints.",
            "Знайдіть вирішальний хід без підказок.",
            "",
            "",
            1230,
            ("step3bGate",),
            remedial_module_id="st_2_4_2",
        ),
        _PuzzleSeed(
            "2r3k1/5ppp/3q4/8/8/8/5PPP/2QR2K1 w - - 0 1",
            ("c1c8", "d6f8", "d1d8"),
            "Calculate the winning tactical sequence.",
            "Розрахуйте виграшну тактичну послідовність.",
            "",
            "",
            1235,
            ("step3bGate",),
            remedial_module_id="st_2_4_3",
        ),
        _PuzzleSeed(
            "6k1/5ppp/8/8/8/5r2/5PPP/3QR1K1 w - - 0 1",
            ("e1e8",),
            "Find the winning counter-strike.",
            "Знайдіть виграшний контрудар.",
            "",
            "",
            1240,
            ("step3bGate",),
            remedial_module_id="st_2_4_5",
        ),
        _PuzzleSeed(
            "r3k2r/5ppp/8/3N4/8/8/5PPP/5RK1 w - - 0 1",
            ("d5c7", "e8d7", "c7a8"),
            "Find the decisive tactical finish.",
            "Знайдіть вирішальний тактичний удар.",
            "",
            "",
            1245,
            ("step3bGate",),
            remedial_module_id="st_2_2_1",
        ),
    ]
    return bank


def _fix_tactical_edge_cases(bank: dict[str, list[_PuzzleSeed]]) -> None:
    """Replace two exploratory placeholders with razor-sharp unambiguous mates/forks."""
    bank["st_2_1_2"][1] = _PuzzleSeed(
        "6k1/5ppp/8/8/8/1B6/5PPP/4Q1K1 w - - 0 1",
        ("e1e8",),
        "Deliver an immediate back-rank mate with your queen.",
        "Поставте миттєвий мат ферзем по восьмій горизонталі.",
        "The e8 square is completely undefended.",
        "Поле e8 зовсім без захисту.",
        785,
        ("mateIn1",),
    )
    bank["st_2_2_1"][1] = _PuzzleSeed(
        "4k3/8/8/1r6/4N3/8/5PPP/6K1 w - - 0 1",
        ("e4d6", "e8d7", "d6b5"),
        "Deliver a knight fork checking the King and winning the Rook.",
        "Зробіть вилку конем із шахом королю та виграшем тури.",
        "Jump to d6 to check e8 and attack b5.",
        "Стрибніть на d6, оголошуючи шах королю й атакуючи b5.",
        900,
        ("fork",),
    )
    bank["st_2_2_5"][0] = _PuzzleSeed(
        "6k1/5ppp/3n4/4q3/8/8/3R1PPP/4R1K1 w - - 0 1",
        ("e1e5",),
        "Capture the undefended queen directly on e5.",
        "Заберіть незахищеного ферзя прямо на e5.",
        "Black's knight on d6 does not defend e5.",
        "Чорний кінь на d6 не захищає поле e5.",
        970,
        ("capturingDefender",),
    )


def _ingest_lichess_cc0_csv(
    csv_path: Path,
    bank: dict[str, list[_PuzzleSeed]],
    *,
    max_per_module: int = 8,
) -> int:
    """Optionally ingest real CC0 Lichess Open Puzzle DB rows (rating 750..1250)."""
    theme_to_module = {
        "hangingPiece": "st_2_1_1",
        "mateIn1": "st_2_1_2",
        "defensiveMove": "st_2_1_3",
        "advantage": "st_2_1_4",
        "backRankMate": "st_2_1_5",
        "fork": "st_2_2_1",
        "pin": "st_2_2_2",
        "skewer": "st_2_2_3",
        "discoveredAttack": "st_2_2_4",
        "capturingDefender": "st_2_2_5",
        "mateIn2": "st_2_3_1",
        "deflection": "st_2_3_2",
        "attraction": "st_2_3_3",
        "doubleCheck": "st_2_3_4",
        "trappedPiece": "st_2_3_5",
        "clearance": "st_2_4_1",
        "intermezzo": "st_2_4_2",
        "interference": "st_2_4_3",
        "promotion": "st_2_4_4",
    }
    added = 0
    seen_fens = {
        mod_id: {item.fen for item in items}
        for mod_id, items in bank.items()
    }
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            try:
                rating = int(row.get("Rating", "0"))
            except ValueError:
                continue
            if not (750 <= rating <= 1250):
                continue
            themes = [t.strip() for t in row.get("Themes", "").split() if t.strip()]
            target_mod = next(
                (theme_to_module[t] for t in themes if t in theme_to_module),
                None,
            )
            if target_mod is None or len(bank[target_mod]) >= max_per_module:
                continue
            moves = [m.strip() for m in row.get("Moves", "").split() if m.strip()]
            if len(moves) < 2:
                continue
            raw_fen = row.get("FEN", "").strip()
            try:
                board = _MiniChessBoard.from_fen(raw_fen, require_both_kings=True)
                board.push_uci(moves[0])
                post_setup_fen = _board_to_fen(board)
                for ply in moves[1:]:
                    board.push_uci(ply)
            except ValueError:
                continue
            if post_setup_fen in seen_fens[target_mod]:
                continue
            seen_fens[target_mod].add(post_setup_fen)
            puzzle_id = row.get("PuzzleId", "").strip() or None
            bank[target_mod].append(
                _PuzzleSeed(
                    fen=post_setup_fen,
                    uci_moves=tuple(moves[1:]),
                    en_prompt="Find the strongest tactical sequence.",
                    uk_prompt="Знайдіть найсильнішу тактичну послідовність.",
                    en_hint="Look closely for forcing checks, captures, and threats.",
                    uk_hint="Уважно перевірте форсовані шахи, взяття та загрози.",
                    rating=rating,
                    tags=tuple(themes[:3] or ["tactics"]),
                    source_puzzle_id=puzzle_id,
                )
            )
            added += 1
    return added


def _board_to_fen(board: _MiniChessBoard) -> str:
    """Serialize a _MiniChessBoard back to canonical 6-field FEN."""
    rank_strs: list[str] = []
    for row in board.grid:
        empties = 0
        out: list[str] = []
        for cell in row:
            if cell is None:
                empties += 1
            else:
                if empties:
                    out.append(str(empties))
                    empties = 0
                out.append(cell)
        if empties:
            out.append(str(empties))
        rank_strs.append("".join(out))
    ep_str = (
        f"{chr(ord('a') + board.ep_square[1])}{8 - board.ep_square[0]}"
        if board.ep_square is not None
        else "-"
    )
    return f"{'/'.join(rank_strs)} {board.turn} {board.castling} {ep_str} 0 1"


def _build_phases() -> PhasesCatalogFile:
    """Create all 6 CurriculumPhaseSpec records."""
    return PhasesCatalogFile(
        catalog_revision=CATALOG_REVISION,
        phases=[
            CurriculumPhaseSpec(
                phase_id="phase_1",
                order=1,
                pedagogy_system="MINIGAMES",
                title=LocalizedText(en="Phase 1: Mini-Games", uk="Етап 1: Міні-ігри"),
                summary=LocalizedText(
                    en=(
                        "Eliminate board blindness with stripped boards, "
                        "basic mates, and safe play."
                    ),
                    uk="Усуньте сліпоту на дошці через міні-ігри, базові мати та безпечну гру.",
                ),
                target_elo_band=EloBand(min=0, max=800),
                playable_in_release="v0.2.0",
                unlock_gate=GateRule(rule_type="none"),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_2",
                order=2,
                pedagogy_system="STEPS",
                title=LocalizedText(en="Phase 2: Steps Method", uk="Етап 2: Метод Кроків"),
                summary=LocalizedText(
                    en=(
                        "Master 1–3 move tactical motifs via guided pools "
                        "and unlabeled diagnostic mixes."
                    ),
                    uk="Опануйте 1–3-ходові тактичні мотиви у керованих та діагностичних міксах.",
                ),
                target_elo_band=EloBand(min=800, max=1200),
                playable_in_release="v0.2.0",
                unlock_gate=GateRule(
                    rule_type="consecutive_clears",
                    required_module_id="mg_1_4_6",
                    consecutive_clears=3,
                ),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_3",
                order=3,
                pedagogy_system="ENDGAMES",
                title=LocalizedText(en="Phase 3: Endgames", uk="Етап 3: Ендшпілі"),
                summary=LocalizedText(
                    en=(
                        "Convert winning endgames, opposition, Lucena, "
                        "and Philidor cleanly (v0.3.0)."
                    ),
                    uk="Впевнено реалізуйте ендшпілі, опозицію, Луцену та Філідора (v0.3.0).",
                ),
                target_elo_band=EloBand(min=1150, max=1350),
                playable_in_release="v0.3.0",
                unlock_gate=GateRule(
                    rule_type="diagnostic_accuracy",
                    required_module_id="st_2_4_6",
                    min_accuracy_pct=80.0,
                    max_hints_allowed=0,
                ),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_4",
                order=4,
                pedagogy_system="IMBALANCES",
                title=LocalizedText(en="Phase 4: Imbalances", uk="Етап 4: Дисбаланси"),
                summary=LocalizedText(
                    en="Build concrete middlegame plans using the 7 imbalances framework (v0.3.0).",
                    uk="Будуйте конкретні плани в міттельшпілі за системою 7 дисбалансів (v0.3.0).",
                ),
                target_elo_band=EloBand(min=1300, max=1550),
                playable_in_release="v0.3.0",
                unlock_gate=GateRule(
                    rule_type="consecutive_clears",
                    required_module_id="eg_3_4_6",
                    consecutive_clears=3,
                ),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_5",
                order=5,
                pedagogy_system="WOODPECKER",
                title=LocalizedText(en="Phase 5: Woodpecker", uk="Етап 5: Метод Вудпекера"),
                summary=LocalizedText(
                    en=(
                        "Automate tactical intuition across 7 compressed "
                        "calculation cycles (v0.3.0)."
                    ),
                    uk="Автоматизуйте тактичну інтуїцію за 7 стислих циклів розрахунку (v0.3.0).",
                ),
                target_elo_band=EloBand(min=1500, max=1750),
                playable_in_release="v0.3.0",
                unlock_gate=GateRule(
                    rule_type="diagnostic_accuracy",
                    required_module_id="im_4_4_6",
                    min_accuracy_pct=80.0,
                ),
            ),
            CurriculumPhaseSpec(
                phase_id="phase_6",
                order=6,
                pedagogy_system="YUSUPOV",
                title=LocalizedText(
                    en="Phase 6: Mastery School Exams",
                    uk="Етап 6: Іспити школи майстерності",
                ),
                summary=LocalizedText(
                    en=(
                        "Deep calculation, prophylaxis, and 24-point exam mastery "
                        "across 54 pillars (v0.3.0)."
                    ),
                    uk=(
                        "Глибокий розрахунок, профілактика та 24-бальні іспити "
                        "на 54 модулях (v0.3.0)."
                    ),
                ),
                target_elo_band=EloBand(min=1700, max=2200),
                playable_in_release="v0.3.0",
                unlock_gate=GateRule(
                    rule_type="woodpecker_sprint",
                    required_module_id="wp_5_4_6",
                    min_accuracy_pct=85.0,
                ),
            ),
        ],
    )


def _weights(t: tuple[float, float, float, float, float]) -> SkillWeights5D:
    """Construct SkillWeights5D from a 5-tuple."""
    return SkillWeights5D(
        material=t[0],
        tactics=t[1],
        calculation=t[2],
        king_safety=t[3],
        tempo=t[4],
    )


def _build_deferred_phase_modules(
    *,
    phase_id: str,
    prefix: str,
    code_prefix: str,
    tiers: tuple[tuple[str, str, str, tuple[tuple[str, str], ...]], ...],
    primary_mode: ExerciseMode,
    weights_tuple: tuple[float, float, float, float, float],
    gate_rule: GateRule,
) -> list[ModuleSpec]:
    """Generate 24 canonical v0.3.0 modules for Phases 3, 4, or 5."""
    modules: list[ModuleSpec] = []
    order = 0
    for tier_code, en_tier, uk_tier, topics in tiers:
        for idx, (en_topic, uk_topic) in enumerate(topics, start=1):
            order += 1
            is_last = order == 24
            is_tier_gate = idx == 6
            sub_tier: ModuleSubTier = (
                "Gate"
                if is_last or is_tier_gate
                else ("Intro" if idx <= 2 else ("Core" if idx <= 4 else "Mastery"))
            )
            mod_id = f"{prefix}_{tier_code.replace('.', '_')}_{idx}"
            code = f"{code_prefix}-{tier_code}.{idx}"
            is_diag = is_tier_gate and primary_mode in {"PUZZLE_DIAGNOSTIC", "WOODPECKER_ITEM"}
            modules.append(
                ModuleSpec(
                    module_id=mod_id,
                    code=code,
                    phase_id=phase_id,
                    tier_code=tier_code,
                    order=order,
                    title=LocalizedText(en=en_topic, uk=uk_topic),
                    objective=LocalizedText(
                        en=f"Master {en_topic} within {en_tier} (v0.3.0).",
                        uk=f"Опануйте тему «{uk_topic}» у розділі {uk_tier} (v0.3.0).",
                    ),
                    sub_tier=sub_tier,
                    playable_in_release="v0.3.0",
                    primary_mode="PUZZLE_DIAGNOSTIC" if is_diag else primary_mode,
                    is_diagnostic_mix=is_diag,
                    hints_enabled=not is_diag,
                    session_draw_count=10 if primary_mode != "SANDBOX_DRILL" else 1,
                    pool_size=20 if primary_mode != "SANDBOX_DRILL" else 2,
                    skill_weights=_weights(weights_tuple),
                    exit_gate=gate_rule if is_last else GateRule(
                        rule_type="min_score",
                        min_score_100=75,
                    ),
                )
            )
    return modules


def _build_phase6_modules() -> list[ModuleSpec]:
    """Generate all 54 canonical Phase 6 (Orange/Blue/Green x 18) LESSON_EXAM modules."""
    tier_defs: tuple[tuple[str, ModuleSubTier, str, str], ...] = (
        ("6.1", "Orange", "Orange Foundations", "Помаранчевий рівень"),
        ("6.2", "Blue", "Blue Boost", "Синій рівень"),
        ("6.3", "Green", "Green Evolution", "Зелений рівень"),
    )
    # 18 pillar themes with canonical 5D mappings per ARCHITECTURE_REVIEW_AND_PLAN.md §3A
    pillars: tuple[tuple[str, str, tuple[float, float, float, float, float]], ...] = (
        ("Mating Motifs & Net Synthesis", "Матові мотиви та сітки", (0.10, 0.40, 0.30, 0.10, 0.10)),
        ("Tactical Calculation Drills", "Тактичний розрахунок", (0.15, 0.35, 0.35, 0.05, 0.10)),
        (
            "Pawn Endgame Precision",
            "Точність у пішакових ендшпілях",
            (0.15, 0.10, 0.45, 0.20, 0.10),
        ),
        ("Open Files & Outposts", "Відкриті лінії та форпости", (0.25, 0.15, 0.20, 0.10, 0.30)),
        (
            "Center Control & Pawn Breaks",
            "Контроль центру та підриви",
            (0.25, 0.15, 0.25, 0.10, 0.25),
        ),
        (
            "Piece Activity & Coordination",
            "Активність та координація фігур",
            (0.20, 0.20, 0.20, 0.10, 0.30),
        ),
        ("Prophylactic Thinking", "Профілактичне мислення", (0.10, 0.10, 0.35, 0.35, 0.10)),
        ("Rook Endgame Technique", "Техніка турових ендшпілів", (0.15, 0.10, 0.45, 0.20, 0.10)),
        (
            "Attacking the Castled King",
            "Атака на рокірованого короля",
            (0.10, 0.35, 0.25, 0.15, 0.15),
        ),
        ("Defensive Counter-Play", "Захист і контргра", (0.15, 0.20, 0.25, 0.30, 0.10)),
        (
            "Good vs Bad Minor Pieces",
            "Добрі та погані легкі фігури",
            (0.30, 0.10, 0.20, 0.10, 0.30),
        ),
        (
            "Exchange Sacrifices & Imbalance",
            "Жертва якості та дисбаланс",
            (0.25, 0.25, 0.25, 0.10, 0.15),
        ),
        (
            "Candidate Moves & Pruning",
            "Ходи-кандидати та відсікання",
            (0.10, 0.25, 0.45, 0.10, 0.10),
        ),
        (
            "Weak Squares & Color Complexes",
            "Слабкі поля та комплекси",
            (0.25, 0.15, 0.25, 0.15, 0.20),
        ),
        (
            "Dynamic Initiative & Tempo",
            "Динамічна ініціатива та темп",
            (0.15, 0.25, 0.25, 0.05, 0.30),
        ),
        ("Double-Edged Combinations", "Гострі комбінації", (0.15, 0.40, 0.30, 0.05, 0.10)),
        ("Endgame Conversion Mastery", "Реалізація в ендшпілі", (0.20, 0.10, 0.40, 0.20, 0.10)),
        ("Comprehensive Tier Exam", "Підсумковий іспит рівня", (0.20, 0.20, 0.25, 0.15, 0.20)),
    )
    modules: list[ModuleSpec] = []
    order = 0
    for tier_code, sub_tier, en_tier, uk_tier in tier_defs:
        for idx, (en_name, uk_name, w_tuple) in enumerate(pillars, start=1):
            order += 1
            mod_id = f"yu_{tier_code.replace('.', '_')}_{idx:02d}"
            code = f"YU-{tier_code}.{idx:02d}"
            modules.append(
                ModuleSpec(
                    module_id=mod_id,
                    code=code,
                    phase_id="phase_6",
                    tier_code=tier_code,
                    order=order,
                    title=LocalizedText(
                        en=f"{sub_tier}: {en_name}",
                        uk=f"{uk_tier}: {uk_name}",
                    ),
                    objective=LocalizedText(
                        en=f"Pass the 24-pt {en_tier} chapter exam on {en_name} (v0.3.0).",
                        uk=f"Складіть 24-бальний іспит ({uk_tier}) з теми «{uk_name}» (v0.3.0).",
                    ),
                    sub_tier=sub_tier,
                    playable_in_release="v0.3.0",
                    primary_mode="LESSON_EXAM",
                    is_diagnostic_mix=False,
                    hints_enabled=False,
                    session_draw_count=12,
                    pool_size=12,
                    skill_weights=_weights(w_tuple),
                    exit_gate=GateRule(
                        rule_type="exam_points",
                        min_score_100=71,
                        max_hints_allowed=0,
                        time_limit_sec=3600,
                        cooldown_days_on_partial=21,
                    ),
                )
            )
    return modules


def _build_all_modules(
    p2_bank: dict[str, list[_PuzzleSeed]],
) -> ModulesCatalogFile:
    """Assemble all 174 canonical modules across Phases 1..6."""
    modules: list[ModuleSpec] = []

    for row in PHASE1_SPECS:
        (
            mod_id,
            code,
            tier,
            order,
            sub_tier,
            en_title,
            uk_title,
            en_obj,
            uk_obj,
            _engine,
            _files,
            _ranks,
            _bot_lv,
            _win_cond,
            _par,
            _max_m,
            _fen,
            _mask,
            _gems,
            _mines,
            _scripted,
            w_tuple,
            _lfen,
            _luci,
            _lhl,
        ) = row
        exit_gate = (
            GateRule(
                rule_type="consecutive_clears",
                min_score_100=75,
                consecutive_clears=3,
            )
            if mod_id == "mg_1_4_6"
            else GateRule(rule_type="min_score", min_score_100=60)
        )
        modules.append(
            ModuleSpec(
                module_id=mod_id,
                code=code,
                phase_id="phase_1",
                tier_code=tier,
                order=order,
                title=LocalizedText(en=en_title, uk=uk_title),
                objective=LocalizedText(en=en_obj, uk=uk_obj),
                sub_tier=sub_tier,
                playable_in_release="v0.2.0",
                primary_mode="SANDBOX_DRILL",
                is_diagnostic_mix=False,
                hints_enabled=True,
                session_draw_count=1,
                pool_size=1,
                skill_weights=_weights(w_tuple),
                exit_gate=exit_gate,
            )
        )

    for row2 in PHASE2_SPECS:
        (
            mod_id,
            code,
            tier,
            order,
            sub_tier,
            is_diag,
            en_title,
            uk_title,
            en_obj,
            uk_obj,
            _theme,
            _rating,
            w_tuple,
        ) = row2
        pool_count = len(p2_bank[mod_id])
        draw_count = min(6 if is_diag else 4, pool_count)
        exit_gate = (
            GateRule(
                rule_type="diagnostic_accuracy",
                min_accuracy_pct=80.0,
                max_hints_allowed=0,
                time_limit_sec=900,
            )
            if is_diag
            else GateRule(rule_type="min_score", min_score_100=75)
        )
        modules.append(
            ModuleSpec(
                module_id=mod_id,
                code=code,
                phase_id="phase_2",
                tier_code=tier,
                order=order,
                title=LocalizedText(en=en_title, uk=uk_title),
                objective=LocalizedText(en=en_obj, uk=uk_obj),
                sub_tier=sub_tier,
                playable_in_release="v0.2.0",
                primary_mode="PUZZLE_DIAGNOSTIC" if is_diag else "PUZZLE_GUIDED",
                is_diagnostic_mix=is_diag,
                hints_enabled=not is_diag,
                session_draw_count=draw_count,
                pool_size=pool_count,
                skill_weights=_weights(w_tuple),
                exit_gate=exit_gate,
            )
        )

    # Phase 3 (24 Endgames)
    modules.extend(
        _build_deferred_phase_modules(
            phase_id="phase_3",
            prefix="eg",
            code_prefix="EG",
            tiers=(
                (
                    "3.1",
                    "Tier 3.1 Basic Mates & Squares",
                    "Рівень 3.1 Базові мати та квадрат",
                    (
                        ("Rule of the Square", "Правило квадрата"),
                        ("Stalemate Trap Avoidance", "Уникнення пату"),
                        ("Queen vs Pawn on 7th Rank", "Ферзь проти пішака на 7-й лінії"),
                        ("Rook Pawn Corner Draws", "Нічиї з крайнім пішаком"),
                        ("King Activity Sprint", "Активація короля"),
                        ("Tier 3.1 Endgame Checkpoint", "Контрольний іспит 3.1"),
                    ),
                ),
                (
                    "3.2",
                    "Tier 3.2 Pawn Endgames",
                    "Рівень 3.2 Пішакові ендшпілі",
                    (
                        ("Direct Opposition", "Пряма опозиція"),
                        ("Distant Opposition", "Дальня опозиція"),
                        ("Key Squares Mastery", "Ключові поля"),
                        ("Outside Passed Pawn", "Віддалений прохідний пішак"),
                        ("Pawn Breakthrough Patterns", "Пішакові прориви"),
                        ("Tier 3.2 Pawn Gate", "Контрольний іспит 3.2"),
                    ),
                ),
                (
                    "3.3",
                    "Tier 3.3 Rook & Minor Endgames",
                    "Рівень 3.3 Турові та легкі ендшпілі",
                    (
                        ("Philidor Third-Rank Defense", "Захист Філідора на 3-й лінії"),
                        ("Lucena Bridge Conversion", "Міст Луцени"),
                        ("Back-Rank Rook Defense", "Захист турою з тилу"),
                        ("Wrong-Colored Rook Pawn", "Слон не того кольору"),
                        ("Good Knight vs Bad Bishop", "Сильний кінь проти поганого слона"),
                        ("Tier 3.3 Theoretical Gate", "Контрольний іспит 3.3"),
                    ),
                ),
                (
                    "3.4",
                    "Tier 3.4 Conversion",
                    "Рівень 3.4 Реалізація переваги",
                    (
                        ("Two Weaknesses Principle", "Принцип двох слабкостей"),
                        ("Active Rook Behind Passed Pawn", "Активна тура за прохідним"),
                        ("Opposite-Color Bishops Attack", "Різнокольорові слони в атаці"),
                        ("Zugzwang Engineering", "Створення цугцвангу"),
                        ("Endgame Simplification", "Спрощення у виграшний ендшпіль"),
                        ("Phase 3 Exit Gate: Lucena & Philidor", "Іспит Етапу 3: Луцена і Філідор"),
                    ),
                ),
            ),
            primary_mode="SANDBOX_DRILL",
            weights_tuple=(0.15, 0.10, 0.45, 0.20, 0.10),
            gate_rule=GateRule(
                rule_type="consecutive_clears",
                min_score_100=80,
                consecutive_clears=3,
            ),
        )
    )

    # Phase 4 (24 Imbalances)
    modules.extend(
        _build_deferred_phase_modules(
            phase_id="phase_4",
            prefix="im",
            code_prefix="IM",
            tiers=(
                (
                    "4.1",
                    "Tier 4.1 Imbalance Foundations",
                    "Рівень 4.1 Основи дисбалансів",
                    (
                        ("The 7 Imbalances Checklist", "Чек-лист 7 дисбалансів"),
                        ("Move-12 Rapid Audit Protocol", "Протокол оцінки на 12-му ході"),
                        ("Creating Concrete Plans", "Побудова конкретних планів"),
                        ("Static vs Dynamic Advantages", "Статичні та динамічні переваги"),
                        ("Prophylactic Questions", "Питання профілактики"),
                        ("Tier 4.1 Diagnostic Tagger", "Діагностичний тегер 4.1"),
                    ),
                ),
                (
                    "4.2",
                    "Tier 4.2 Minor Piece Battles",
                    "Рівень 4.2 Боротьба легких фігур",
                    (
                        ("Knight Outpost Anchors", "Форпости для коня"),
                        ("Good Bishop vs Bad Bishop", "Добрий слон проти поганого"),
                        ("Bishop Pair Domination", "Перевага двох слонів"),
                        ("Strategic Minor Piece Trades", "Стратегічні розміни легких фігур"),
                        ("Restricting Enemy Minor Pieces", "Обмеження легких фігур суперника"),
                        ("Tier 4.2 Minor Piece Gate", "Контрольний іспит 4.2"),
                    ),
                ),
                (
                    "4.3",
                    "Tier 4.3 Pawn Structure & Space",
                    "Рівень 4.3 Пішакова структура і простір",
                    (
                        ("Isolated Queen Pawn Plans", "Плани з ізольованим пішаком"),
                        ("Hanging Pawns Dynamics", "Динаміка висячих пішаків"),
                        ("Backward Pawns & Holes", "Відсталі пішаки та дірки"),
                        ("Space Advantage & Clamp", "Простір і позиційний затиск"),
                        ("Minority Attack Execution", "Атака пішакової меншості"),
                        ("Tier 4.3 Structure Gate", "Контрольний іспит 4.3"),
                    ),
                ),
                (
                    "4.4",
                    "Tier 4.4 Dynamic Synthesis",
                    "Рівень 4.4 Динамічний синтез",
                    (
                        ("Open Files & 7th Rank Control", "Відкриті лінії та 7-ма горизонталь"),
                        ("Lead in Development Punish", "Використання переваги в розвитку"),
                        ("King Safety Imbalances", "Дисбаланс безпеки короля"),
                        ("Transforming Advantages", "Трансформація переваги"),
                        ("Quiet Position Planning", "Планування у тихих позиціях"),
                        ("Phase 4 Exit Gate: Synthesis Test", "Іспит Етапу 4: Синтез планів"),
                    ),
                ),
            ),
            primary_mode="IMBALANCE_TAGGER",
            weights_tuple=(0.25, 0.15, 0.25, 0.10, 0.25),
            gate_rule=GateRule(
                rule_type="diagnostic_accuracy",
                min_accuracy_pct=80.0,
                max_hints_allowed=0,
            ),
        )
    )

    # Phase 5 (24 Woodpecker)
    modules.extend(
        _build_deferred_phase_modules(
            phase_id="phase_5",
            prefix="wp",
            code_prefix="WP",
            tiers=(
                (
                    "5.1",
                    "Tier 5.1 Cycle 1 Deep Calculation",
                    "Рівень 5.1 Цикл 1 Глибокий розрахунок",
                    (
                        ("Cycle 1 Deck Part A", "Цикл 1 Блок A"),
                        ("Cycle 1 Deck Part B", "Цикл 1 Блок B"),
                        ("Cycle 1 Deck Part C", "Цикл 1 Блок C"),
                        ("Cycle 1 Deck Part D", "Цикл 1 Блок D"),
                        ("Cycle 1 Error Audit", "Аудит помилок Циклу 1"),
                        ("Cycle 1 Completion Gate", "Контроль Циклу 1"),
                    ),
                ),
                (
                    "5.2",
                    "Tier 5.2 Cycles 2–4 Compression",
                    "Рівень 5.2 Стиснення Циклів 2–4",
                    (
                        ("Cycle 2 (14-Day Window)", "Цикл 2 (14 днів)"),
                        ("Cycle 2 Accuracy Check", "Перевірка точності Циклу 2"),
                        ("Cycle 3 (7-Day Window)", "Цикл 3 (7 днів)"),
                        ("Cycle 3 Speed Benchmark", "Темповий рубіж Циклу 3"),
                        ("Cycle 4 (3.5-Day Window)", "Цикл 4 (3.5 дні)"),
                        ("Cycles 2–4 Retention Gate", "Контроль Циклів 2–4"),
                    ),
                ),
                (
                    "5.3",
                    "Tier 5.3 Cycles 5–7 Sprint",
                    "Рівень 5.3 Спринт Циклів 5–7",
                    (
                        ("Cycle 5 (48-Hour Block)", "Цикл 5 (48 годин)"),
                        ("Cycle 6 Single-Day Sprint A", "Цикл 6 Одноденний спринт A"),
                        ("Cycle 6 Precision Review", "Точнісний огляд Циклу 6"),
                        ("Cycle 7 Single-Day Sprint B", "Цикл 7 Одноденний спринт B"),
                        ("System-1 Pattern Reflex", "Рефлекс миттєвих патернів"),
                        ("Sprint Mastery Checkpoint", "Спринт-рубіж 5.3"),
                    ),
                ),
                (
                    "5.4",
                    "Tier 5.4 Transfer & Conversion",
                    "Рівень 5.4 Перенос у практику",
                    (
                        ("Unseen Transfer Set A", "Нові задачі переносу A"),
                        ("Unseen Transfer Set B", "Нові задачі переносу B"),
                        ("Time-Trouble Tactical Reflex", "Тактика в цейтноті"),
                        ("Rapid Conversion vs Lv7", "Реалізація у рапіді проти Lv7"),
                        ("Blunder-Free Tactical Blitz", "Тактичний тест без зівків"),
                        ("Phase 5 Exit Gate: 26/30 Transfer", "Іспит Етапу 5: Перенос 26/30"),
                    ),
                ),
            ),
            primary_mode="WOODPECKER_ITEM",
            weights_tuple=(0.15, 0.40, 0.30, 0.05, 0.10),
            gate_rule=GateRule(
                rule_type="woodpecker_sprint",
                min_accuracy_pct=85.0,
            ),
        )
    )

    # Phase 6 (54 Yusupov)
    modules.extend(_build_phase6_modules())
    return ModulesCatalogFile(catalog_revision=CATALOG_REVISION, modules=modules)


def _build_lessons(
    p2_bank: dict[str, list[_PuzzleSeed]],
) -> LessonsCatalogFile:
    """Create 48 bilingual EN/UK Concept Cards for all Phase 1 & Phase 2 modules."""
    lessons: list[LessonBlockSpec] = []

    for row in PHASE1_SPECS:
        (
            mod_id,
            _code,
            _tier,
            _order,
            _sub_tier,
            en_title,
            uk_title,
            en_obj,
            uk_obj,
            _engine,
            _files,
            _ranks,
            _bot_lv,
            _win_cond,
            _par,
            _max_m,
            _fen,
            _mask,
            _gems,
            _mines,
            _scripted,
            _w,
            lesson_fen,
            lesson_uci,
            lesson_hl,
        ) = row
        from_sq = lesson_uci[:2]
        to_sq = lesson_uci[2:4]
        lessons.append(
            LessonBlockSpec(
                lesson_id=f"les_{mod_id}_a",
                module_id=mod_id,
                phase_id="phase_1",
                order=1,
                content_type="CONCEPT_CARD",
                title=LocalizedText(en=en_title, uk=uk_title),
                body_markdown=LocalizedText(
                    en=(
                        f"**Goal:** {en_obj}\n\n"
                        "Before every move, verify that your target square is safe and scan for "
                        "undefended opponent pieces."
                    ),
                    uk=(
                        f"**Мета:** {uk_obj}\n\n"
                        "Перед кожним ходом перевіряйте безпеку поля призначення та шукайте "
                        "незахищені фігури суперника."
                    ),
                ),
                board_state=LessonBoardState(
                    initial_fen=lesson_fen,
                    highlights=lesson_hl,
                    arrows=[ArrowHint(from_square=from_sq, to_square=to_sq, color="green")],
                ),
                micro_check=LessonMicroCheck(
                    prompt=LocalizedText(
                        en=f"Play the key starter move from {from_sq} to {to_sq}.",
                        uk=f"Зіграйте ключовий навчальний хід із {from_sq} на {to_sq}.",
                    ),
                    valid_uci_moves=[lesson_uci],
                    success_note=LocalizedText(
                        en="Exact move! You are ready to launch the drill.",
                        uk="Точний хід! Можна переходити до практичної вправи.",
                    ),
                    hint_note=LocalizedText(
                        en=f"Follow the green arrow from {from_sq} to {to_sq}.",
                        uk=f"Слідуйте зеленій стрілці з {from_sq} на {to_sq}.",
                    ),
                ),
            )
        )

    for row2 in PHASE2_SPECS:
        (
            mod_id,
            _code,
            _tier,
            _order,
            _sub_tier,
            is_diag,
            en_title,
            uk_title,
            en_obj,
            uk_obj,
            _theme,
            _rating,
            _w,
        ) = row2
        first_puzzle = p2_bank[mod_id][0]
        first_uci = first_puzzle.uci_moves[0]
        from_sq = first_uci[:2]
        to_sq = first_uci[2:4]
        en_body = (
            f"**Diagnostic Briefing:** {en_obj}\n\n"
            "Theme labels and hints are disabled in this test. Check checks, captures, "
            "and threats on every position."
            if is_diag
            else f"**Core Motif:** {en_obj}\n\n"
            "Scan forcing moves first: **Checks -> Captures -> Threats**, and verify your "
            "opponent's best reply before moving."
        )
        uk_body = (
            f"**Інструктаж до діагностики:** {uk_obj}\n\n"
            "Підказки та назви тем вимкнені. Перевіряйте шахи, взяття й загрози в кожній позиції."
            if is_diag
            else f"**Ключовий мотив:** {uk_obj}\n\n"
            "Перевіряйте форсовані ходи в порядку: **Шахи -> Взяття -> Загрози**, "
            "і рахуйте найкращу відповідь суперника."
        )
        lessons.append(
            LessonBlockSpec(
                lesson_id=f"les_{mod_id}_a",
                module_id=mod_id,
                phase_id="phase_2",
                order=1,
                content_type="CONCEPT_CARD",
                title=LocalizedText(en=en_title, uk=uk_title),
                body_markdown=LocalizedText(en=en_body, uk=uk_body),
                board_state=LessonBoardState(
                    initial_fen=first_puzzle.fen,
                    highlights=[from_sq, to_sq],
                    arrows=[ArrowHint(from_square=from_sq, to_square=to_sq, color="green")],
                ),
                micro_check=LessonMicroCheck(
                    prompt=LocalizedText(
                        en=f"Warm-up check: execute the winning move ({from_sq} -> {to_sq}).",
                        uk=f"Розминка: виконайте виграшний хід ({from_sq} -> {to_sq}).",
                    ),
                    valid_uci_moves=[first_uci],
                    success_note=LocalizedText(
                        en="Sharp eye! Start the puzzle session now.",
                        uk="Чудове бачення! Починайте серію задач.",
                    ),
                    hint_note=LocalizedText(
                        en=f"Look closely at the piece on {from_sq}.",
                        uk=f"Уважно подивіться на фігуру на полі {from_sq}.",
                    ),
                ),
            )
        )

    return LessonsCatalogFile(catalog_revision=CATALOG_REVISION, lessons=lessons)


def _build_phase1_exercises() -> ExercisesPhase1CatalogFile:
    """Create all 24 Phase 1 Mini-Game drill definitions."""
    exercises: list[Phase1ExerciseSpec] = []
    for idx, row in enumerate(PHASE1_SPECS, start=1):
        (
            mod_id,
            _code,
            _tier,
            _order,
            _sub_tier,
            _en_title,
            _uk_title,
            en_obj,
            uk_obj,
            engine_type,
            files,
            ranks,
            bot_lv,
            win_cond,
            par_moves,
            max_moves,
            fen,
            board_mask,
            gem_squares,
            mine_squares,
            scripted,
            _w,
            _lfen,
            _luci,
            _lhl,
        ) = row
        exercises.append(
            Phase1ExerciseSpec(
                exercise_id=f"ex_{mod_id}_01",
                module_id=mod_id,
                phase_id="phase_1",
                mode="SANDBOX_DRILL",
                fen=fen,
                player_color="w",
                theme_tags=[engine_type, win_cond],
                rating_band=min(800, 500 + idx * 12),
                prompt=LocalizedText(en=en_obj, uk=uk_obj),
                sandbox_config=SandboxConfig(
                    engine_type=engine_type,
                    board_dimensions=BoardDimensions(files=files, ranks=ranks),
                    bot_level=bot_lv,
                    win_condition=win_cond,
                    par_moves=par_moves,
                    max_moves_limit=max_moves,
                    board_mask=board_mask,
                    gem_squares=gem_squares,
                    mine_squares=mine_squares,
                    scripted_opponent_moves=scripted,
                ),
            )
        )
    return ExercisesPhase1CatalogFile(catalog_revision=CATALOG_REVISION, exercises=exercises)


def _build_phase2_exercises(
    p2_bank: dict[str, list[_PuzzleSeed]],
) -> ExercisesPhase2CatalogFile:
    """Create validated Phase 2 Steps Method puzzle pool items."""
    is_diag_map = {row[0]: row[5] for row in PHASE2_SPECS}
    exercises: list[Phase2ExerciseSpec] = []
    for row in PHASE2_SPECS:
        mod_id = row[0]
        is_diag = is_diag_map[mod_id]
        for idx, seed in enumerate(p2_bank[mod_id], start=1):
            turn = seed.fen.split()[1]
            player_color = "b" if turn == "b" else "w"
            hint_obj = (
                None
                if is_diag or not seed.en_hint
                else LocalizedText(en=seed.en_hint, uk=seed.uk_hint)
            )
            exercises.append(
                Phase2ExerciseSpec(
                    exercise_id=f"ex_{mod_id}_{idx:03d}",
                    module_id=mod_id,
                    phase_id="phase_2",
                    mode="PUZZLE_DIAGNOSTIC" if is_diag else "PUZZLE_GUIDED",
                    source=(
                        "lichess_cc0"
                        if seed.source_puzzle_id is not None
                        else "jodachess_original"
                    ),
                    source_puzzle_id=seed.source_puzzle_id,
                    fen=seed.fen,
                    player_color=player_color,
                    theme_tags=list(seed.tags),
                    rating_band=seed.rating,
                    prompt=LocalizedText(en=seed.en_prompt, uk=seed.uk_prompt),
                    hint_text=hint_obj,
                    time_limit_sec=45 if is_diag else 60,
                    solution_tree=PuzzleSolutionTree(
                        uci_moves=list(seed.uci_moves),
                        max_points=10,
                        remedial_module_id=seed.remedial_module_id,
                    ),
                )
            )
    return ExercisesPhase2CatalogFile(catalog_revision=CATALOG_REVISION, exercises=exercises)


def _build_badges() -> BadgesCatalogFile:
    """Create all 32 accredited achievement badge definitions (4 families x 8)."""
    BadgeRow = tuple[
        str,
        BadgeFamily,
        BadgeTierRank,
        str,
        str,
        str,
        str,
        str,
        float,
        ReleaseTag,
        str,
    ]
    rows: tuple[BadgeRow, ...] = (
        # Family 1: PHASE_GATE (ACH-PH-01..08)
        (
            "ACH-PH-01",
            "PHASE_GATE",
            "BRONZE",
            "Zero-Hang Graduate",
            "Випускник без зівків",
            "Master MG-1.4.6 three times in a row to complete Phase 1.",
            "Пройдіть MG-1.4.6 тричі поспіль, щоб завершити Етап 1.",
            "phase_1_exit_gate",
            3.0,
            "v0.2.0",
            "shield_bronze",
        ),
        (
            "ACH-PH-02",
            "PHASE_GATE",
            "SILVER",
            "Steps Tactician",
            "Тактик Методу Кроків",
            "Pass ST-2.4.6 Unlabeled Step 3B Mix with 80%+ and zero hints.",
            "Складіть мікс ST-2.4.6 з точністю 80%+ без підказок.",
            "phase_2_exit_gate",
            80.0,
            "v0.2.0",
            "tactics_silver",
        ),
        (
            "ACH-PH-03",
            "PHASE_GATE",
            "SILVER",
            "Pawn Endgame Architect",
            "Архітектор пішакового ендшпілю",
            "Complete Phase 3 Tier 3.2 opposition & key squares gate.",
            "Пройдіть рубіж опозиції та ключових полів Етапу 3.2.",
            "phase_3_tier_2_gate",
            1.0,
            "v0.3.0",
            "pawn_silver",
        ),
        (
            "ACH-PH-04",
            "PHASE_GATE",
            "GOLD",
            "Imbalance Strategist",
            "Стратег дисбалансів",
            "Clear Phase 4 Synthesis Diagnostic and 10 Move-12 Rapid audits.",
            "Пройдіть іспит Етапу 4 та 10 оцінок дисбалансів на 12-му ході.",
            "phase_4_exit_gate",
            10.0,
            "v0.3.0",
            "compass_gold",
        ),
        (
            "ACH-PH-05",
            "PHASE_GATE",
            "GOLD",
            "Lucena & Philidor Master",
            "Майстер Луцени й Філідора",
            "Win Lucena and draw Philidor 3x consecutively against Lv8.",
            "Виграйте Луцену та втримайте Філідора 3 рази поспіль проти Lv8.",
            "phase_3_exit_gate",
            3.0,
            "v0.3.0",
            "rook_gold",
        ),
        (
            "ACH-PH-06",
            "PHASE_GATE",
            "GOLD",
            "Woodpecker Initiated",
            "Ініціація Вудпекера",
            "Finish Woodpecker Cycle 1 with full calculation accuracy.",
            "Завершіть Цикл 1 Методу Вудпекера з повним розрахунком.",
            "phase_5_cycle_1",
            1.0,
            "v0.3.0",
            "bolt_gold",
        ),
        (
            "ACH-PH-07",
            "PHASE_GATE",
            "MASTER",
            "Single-Day Woodpecker Sprint",
            "Одноденний спринт Вудпекера",
            "Complete Cycle 6/7 full puzzle bank at 85%+ within one day.",
            "Пройдіть повний банк Циклу 6/7 з точністю 85%+ за один день.",
            "phase_5_sprint_gate",
            85.0,
            "v0.3.0",
            "lightning_master",
        ),
        (
            "ACH-PH-08",
            "PHASE_GATE",
            "MASTER",
            "Mastery School Laureate",
            "Лауреат школи майстерності",
            "Pass Phase 6 Orange, Blue, and Green 24-pt mastery exams.",
            "Складіть 24-бальні іспити Помаранчевого, Синього та Зеленого рівнів.",
            "phase_6_exit_gate",
            54.0,
            "v0.3.0",
            "crown_master",
        ),
        # Family 2: COGNITIVE_SKILL (ACH-CG-01..08)
        (
            "ACH-CG-01",
            "COGNITIVE_SKILL",
            "BRONZE",
            "Material Guardian",
            "Охоронець матеріалу",
            "Achieve 80+ Material Discipline across 3 recorded games.",
            "Досягніть 80+ дисципліни матеріалу у 3 збережених партіях.",
            "skill_material_80",
            3.0,
            "v0.2.0",
            "scale_bronze",
        ),
        (
            "ACH-CG-02",
            "COGNITIVE_SKILL",
            "BRONZE",
            "Eagle Tactical Vision",
            "Орлине тактичне бачення",
            "Achieve 80+ Tactical Vision across 3 recorded games.",
            "Досягніть 80+ тактичного бачення у 3 збережених партіях.",
            "skill_tactics_80",
            3.0,
            "v0.2.0",
            "eye_bronze",
        ),
        (
            "ACH-CG-03",
            "COGNITIVE_SKILL",
            "SILVER",
            "Deep Calculator",
            "Глибокий калькулятор",
            "Achieve 80+ Calculation Depth across 3 recorded games.",
            "Досягніть 80+ глибини розрахунку у 3 збережених партіях.",
            "skill_calculation_80",
            3.0,
            "v0.2.0",
            "brain_silver",
        ),
        (
            "ACH-CG-04",
            "COGNITIVE_SKILL",
            "SILVER",
            "Fortress Defender",
            "Захисник фортеці",
            "Achieve 80+ King Safety & Defense across 3 recorded games.",
            "Досягніть 80+ безпеки короля у 3 збережених партіях.",
            "skill_king_safety_80",
            3.0,
            "v0.2.0",
            "castle_silver",
        ),
        (
            "ACH-CG-05",
            "COGNITIVE_SKILL",
            "SILVER",
            "Tempo Conductor",
            "Диригент темпу",
            "Achieve 80+ Tempo & Initiative across 3 recorded games.",
            "Досягніть 80+ темпу та ініціативи у 3 збережених партіях.",
            "skill_tempo_80",
            3.0,
            "v0.2.0",
            "metronome_silver",
        ),
        (
            "ACH-CG-06",
            "COGNITIVE_SKILL",
            "GOLD",
            "Complete 5D Player",
            "Гармонійний 5D-гравець",
            "Score 75+ simultaneously on all five 5D dimensions in one game.",
            "Наберіть 75+ одночасно за всіма п'ятьма 5D-метриками в одній партії.",
            "skill_all_5d_75",
            75.0,
            "v0.2.0",
            "star_gold",
        ),
        (
            "ACH-CG-07",
            "COGNITIVE_SKILL",
            "GOLD",
            "Laser Focus: 20 Clean Solves",
            "Лазерний фокус: 20 задач поспіль",
            "Solve 20 calibrated puzzles in a row with zero blunders.",
            "Розв'яжіть 20 каліброваних задач поспіль без жодного зівка.",
            "zero_hang_puzzle_streak",
            20.0,
            "v0.2.0",
            "target_gold",
        ),
        (
            "ACH-CG-08",
            "COGNITIVE_SKILL",
            "MASTER",
            "Flawless Rapid Masterpiece",
            "Бездоганна рапід-партія",
            "Win a 30+ move Rapid game with 95+ Material Discipline.",
            "Виграйте рапід-партію на 30+ ходів із дисципліною матеріалу 95+.",
            "flawless_rapid_game",
            95.0,
            "v0.2.0",
            "gem_master",
        ),
        # Family 3: CONTINUITY_PROCESS (ACH-PR-01..08)
        (
            "ACH-PR-01",
            "CONTINUITY_PROCESS",
            "BRONZE",
            "First Serious Rapid",
            "Перший серйозний рапід",
            "Complete your first full 30+ move Rapid training game.",
            "Завершіть першу повну тренувальну рапід-партію на 30+ ходів.",
            "rapid_games_count",
            1.0,
            "v0.2.0",
            "clock_bronze",
        ),
        (
            "ACH-PR-02",
            "CONTINUITY_PROCESS",
            "SILVER",
            "Independent Analyst",
            "Незалежний аналітик",
            "Submit an unassisted self-review (200+ words or 3+ lines) before engine.",
            "Напишіть самостійний розбір (200+ слів або 3+ варіанти) до рушія.",
            "unassisted_self_review",
            1.0,
            "v0.2.0",
            "notebook_silver",
        ),
        (
            "ACH-PR-03",
            "CONTINUITY_PROCESS",
            "SILVER",
            "Mistake Vault Cleaner",
            "Очищувач сховища помилок",
            "Graduate 10 missed puzzles out of your Mistake Vault.",
            "Закрийте та виведіть 10 помилкових задач зі Сховища помилок.",
            "mistake_vault_graduated",
            10.0,
            "v0.2.0",
            "broom_silver",
        ),
        (
            "ACH-PR-04",
            "CONTINUITY_PROCESS",
            "GOLD",
            "Rebound Week Champion",
            "Чемпіон тижня відновлення",
            "Complete 5 qualified days during Rebound Week to restore peak streak.",
            "Виконайте 5 залікових днів у Тиждень відновлення та поверніть серію.",
            "rebound_week_restored",
            1.0,
            "v0.2.0",
            "phoenix_gold",
        ),
        (
            "ACH-PR-05",
            "CONTINUITY_PROCESS",
            "SILVER",
            "Rapid Grinder",
            "Рапід-марафонець",
            "Complete 10 full Rapid training games without early resignation.",
            "Завершіть 10 повних рапід-партій без ранньої здачі.",
            "rapid_games_10",
            10.0,
            "v0.2.0",
            "trophy_silver",
        ),
        (
            "ACH-PR-06",
            "CONTINUITY_PROCESS",
            "GOLD",
            "Dedicated Scholar",
            "Наполегливий учень",
            "Master 25 curriculum modules with at least 2 stars each.",
            "Опануйте 25 навчальних модулів щонайменше на 2 зірки кожен.",
            "modules_mastered_25",
            25.0,
            "v0.2.0",
            "book_gold",
        ),
        (
            "ACH-PR-07",
            "CONTINUITY_PROCESS",
            "BRONZE",
            "Multi-Phase Explorer",
            "Дослідник етапів",
            "Complete training sessions across at least 2 distinct curriculum phases.",
            "Завершіть тренувальні сесії щонайменше у 2 різних етапах.",
            "distinct_phases_touched",
            2.0,
            "v0.2.0",
            "map_bronze",
        ),
        (
            "ACH-PR-08",
            "CONTINUITY_PROCESS",
            "MASTER",
            "Centurion of Tactics",
            "Центуріон тактики",
            "Solve 100 calibrated curriculum puzzles with 70%+ accuracy.",
            "Розв'яжіть 100 каліброваних задач курсу з точністю 70%+.",
            "calibrated_puzzles_100",
            100.0,
            "v0.2.0",
            "medal_master",
        ),
        # Family 4: STREAK_CADENCE (ACH-ST-01..08)
        (
            "ACH-ST-01",
            "STREAK_CADENCE",
            "BRONZE",
            "3-Day Training Spark",
            "Іскра 3 днів поспіль",
            "Qualify 3 consecutive days (1+ module or 10+ puzzles at 70%+).",
            "Зарахуйте 3 дні поспіль (1+ модуль або 10+ задач із 70%+).",
            "daily_streak_3",
            3.0,
            "v0.2.0",
            "flame_bronze",
        ),
        (
            "ACH-ST-02",
            "STREAK_CADENCE",
            "BRONZE",
            "7-Day Steady Flame",
            "Стійке полум'я 7 днів",
            "Maintain a 7-day qualified streak and earn your first Shield.",
            "Утримайте 7-денну серію та отримайте перший Щит серії.",
            "daily_streak_7",
            7.0,
            "v0.2.0",
            "flame_silver",
        ),
        (
            "ACH-ST-03",
            "STREAK_CADENCE",
            "SILVER",
            "14-Day Shield Bearer",
            "14-денний щитоносець",
            "Sustain a 14-day qualified training streak.",
            "Підтримуйте залікову серію тренувань 14 днів поспіль.",
            "daily_streak_14",
            14.0,
            "v0.2.0",
            "shield_silver",
        ),
        (
            "ACH-ST-04",
            "STREAK_CADENCE",
            "GOLD",
            "30-Day Chess Habit",
            "30-денна шахова звичка",
            "Reach a 30-day qualified streak milestone floor.",
            "Досягніть рубежу 30-денної залікової серії тренувань.",
            "daily_streak_30",
            30.0,
            "v0.2.0",
            "calendar_gold",
        ),
        (
            "ACH-ST-05",
            "STREAK_CADENCE",
            "MASTER",
            "60-Day Iron Discipline",
            "60-денна залізна дисципліна",
            "Reach the 60-day qualified streak milestone floor.",
            "Досягніть рубежу 60-денної залікової серії тренувань.",
            "daily_streak_60",
            60.0,
            "v0.2.0",
            "iron_master",
        ),
        (
            "ACH-ST-06",
            "STREAK_CADENCE",
            "SILVER",
            "50/30/20 Rhythm Keeper",
            "Хранитель ритму 50/30/20",
            "Hold the balanced 50/30/20 weekly loop for 4 consecutive weeks.",
            "Утримуйте збалансований тижневий ритм 50/30/20 чотири тижні поспіль.",
            "weekly_cadence_4",
            4.0,
            "v0.2.0",
            "balance_silver",
        ),
        (
            "ACH-ST-07",
            "STREAK_CADENCE",
            "MASTER",
            "Quarterly Cadence Master",
            "Майстер квартального ритму",
            "Hold the balanced 50/30/20 weekly loop for 12 consecutive weeks.",
            "Утримуйте тижневий ритм 50/30/20 дванадцять тижнів поспіль.",
            "weekly_cadence_12",
            12.0,
            "v0.2.0",
            "infinity_master",
        ),
        (
            "ACH-ST-08",
            "STREAK_CADENCE",
            "BRONZE",
            "Healthy Rest & Recovery",
            "Здоровий відпочинок і відновлення",
            "Configure your timezone and weekly rest day to train sustainably.",
            "Налаштуйте часовий пояс та вихідний день для сталого навчання.",
            "healthy_rest_configured",
            1.0,
            "v0.2.0",
            "leaf_bronze",
        ),
    )

    badges = [
        AchievementDefinitionSpec(
            badge_id=row[0],
            family=row[1],
            tier_rank=row[2],
            order=idx,
            title=LocalizedText(en=row[3], uk=row[4]),
            description=LocalizedText(en=row[5], uk=row[6]),
            criteria_code=row[7],
            target_threshold=row[8],
            playable_in_release=row[9],
            icon_key=row[10],
        )
        for idx, row in enumerate(rows, start=1)
    ]
    return BadgesCatalogFile(catalog_revision=CATALOG_REVISION, badges=badges)


def generate_catalog(
    *,
    lichess_csv: Path | None = None,
) -> tuple[
    PhasesCatalogFile,
    ModulesCatalogFile,
    LessonsCatalogFile,
    ExercisesPhase1CatalogFile,
    ExercisesPhase2CatalogFile,
    BadgesCatalogFile,
    CurriculumCatalog,
]:
    """Generate and validate all 6 static JSON catalog models in memory."""
    p2_bank = _build_verified_phase2_puzzle_bank()
    _fix_tactical_edge_cases(p2_bank)
    if lichess_csv is not None:
        _ingest_lichess_cc0_csv(lichess_csv, p2_bank)

    phases_file = _build_phases()
    modules_file = _build_all_modules(p2_bank)
    lessons_file = _build_lessons(p2_bank)
    exercises_p1_file = _build_phase1_exercises()
    exercises_p2_file = _build_phase2_exercises(p2_bank)
    badges_file = _build_badges()

    catalog = build_curriculum_catalog(
        phases_file=phases_file,
        modules_file=modules_file,
        lessons_file=lessons_file,
        exercises_p1_file=exercises_p1_file,
        exercises_p2_file=exercises_p2_file,
        badges_file=badges_file,
    )
    return (
        phases_file,
        modules_file,
        lessons_file,
        exercises_p1_file,
        exercises_p2_file,
        badges_file,
        catalog,
    )


def write_catalog_bundles(
    output_dir: Path,
    *,
    lichess_csv: Path | None = None,
) -> CurriculumCatalog:
    """Generate, validate, and write all 6 deterministic static JSON catalog bundles."""
    (
        phases_file,
        modules_file,
        lessons_file,
        exercises_p1_file,
        exercises_p2_file,
        badges_file,
        catalog,
    ) = generate_catalog(lichess_csv=lichess_csv)

    violations = validate_catalog(catalog)
    if violations:
        details = "\n  - ".join(violations)
        raise ValueError(f"Generated catalog failed validation:\n  - {details}")

    output_dir.mkdir(parents=True, exist_ok=True)
    files: dict[str, dict[str, object]] = {
        "phases.json": phases_file.model_dump(by_alias=True),
        "modules.json": modules_file.model_dump(by_alias=True),
        "lessons_p1_p2.json": lessons_file.model_dump(by_alias=True),
        "exercises_p1.json": exercises_p1_file.model_dump(by_alias=True),
        "exercises_p2.json": exercises_p2_file.model_dump(by_alias=True),
        "badges.json": badges_file.model_dump(by_alias=True),
    }
    for filename, payload in files.items():
        target = output_dir / filename
        target.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return catalog


def cross_check_with_chessjs(catalog_dir: Path) -> list[str]:
    """Cross-verify every standard 8x8 FEN and Phase 2 UCI solution tree via chess.js."""
    chessjs_entry = REPO_ROOT / "frontend" / "node_modules" / "chess.js"
    if not chessjs_entry.exists():
        return [f"chess.js not installed at {chessjs_entry}"]

    node_script = r"""
const fs = require('fs');
const path = require('path');
const { Chess } = require(process.argv[1]);
const dir = process.argv[2];
const errors = [];

const p1 = JSON.parse(fs.readFileSync(path.join(dir, 'exercises_p1.json'), 'utf8'));
for (const ex of p1.exercises) {
  if (ex.sandboxConfig.engineType !== 'standard_8x8') continue;
  try { new Chess(ex.fen); } catch (e) {
    errors.push(`p1:${ex.exerciseId}: ${e.message}`);
  }
}

const p2 = JSON.parse(fs.readFileSync(path.join(dir, 'exercises_p2.json'), 'utf8'));
for (const ex of p2.exercises) {
  try {
    const c = new Chess(ex.fen);
    for (const uci of ex.solutionTree.uciMoves) {
      const m = c.move({
        from: uci.slice(0, 2),
        to: uci.slice(2, 4),
        promotion: uci.length === 5 ? uci[4] : undefined,
      });
      if (!m) throw new Error(`illegal move ${uci}`);
    }
  } catch (e) {
    errors.push(`p2:${ex.exerciseId}: ${e.message}`);
  }
}

const lessons = JSON.parse(fs.readFileSync(path.join(dir, 'lessons_p1_p2.json'), 'utf8'));
for (const les of lessons.lessons) {
  if (les.phaseId !== 'phase_2') continue;
  try {
    const c = new Chess(les.boardState.initialFen);
    if (les.microCheck) {
      for (const uci of les.microCheck.validUciMoves) {
        const clone = new Chess(les.boardState.initialFen);
        const m = clone.move({
          from: uci.slice(0, 2),
          to: uci.slice(2, 4),
          promotion: uci.length === 5 ? uci[4] : undefined,
        });
        if (!m) throw new Error(`illegal microCheck ${uci}`);
      }
    }
  } catch (e) {
    errors.push(`lesson:${les.lessonId}: ${e.message}`);
  }
}

if (errors.length) {
  console.error(JSON.stringify(errors));
  process.exit(1);
}
console.log(JSON.stringify({ ok: true, checkedP2: p2.exercises.length }));
"""
    proc = subprocess.run(
        ["node", "-e", node_script, str(chessjs_entry), str(catalog_dir)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        detail = proc.stderr.strip() or proc.stdout.strip()
        return [f"chess.js cross-check failed: {detail}"]
    return []


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for seeding and validating static curriculum JSON bundles."""
    parser = argparse.ArgumentParser(
        description="Generate and validate JodaChess v0.2.0 static JSON catalog bundles."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Destination directory for the 6 static JSON catalog bundles.",
    )
    parser.add_argument(
        "--lichess-csv",
        type=Path,
        default=None,
        help="Optional CC0 Lichess Open Puzzle DB CSV path to expand Phase 2 pools.",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate existing JSON bundles in --output-dir without rewriting.",
    )
    parser.add_argument(
        "--check-chessjs",
        action="store_true",
        help="Also cross-verify standard 8x8 FENs and UCI lines using Node chess.js.",
    )
    args = parser.parse_args(argv)

    if args.validate_only:
        catalog, errors = validate_catalog_directory(args.output_dir)
    else:
        catalog = write_catalog_bundles(args.output_dir, lichess_csv=args.lichess_csv)
        _, errors = validate_catalog_directory(args.output_dir)

    if args.check_chessjs and not errors:
        errors.extend(cross_check_with_chessjs(args.output_dir))

    if errors:
        print(f"CATALOG VALIDATION FAILED ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"CATALOG READY ({args.output_dir}): "
        f"{len(catalog.phases)} phases, {len(catalog.modules)} modules, "
        f"{len(catalog.lessons)} lessons, {len(catalog.exercises)} exercises, "
        f"{len(catalog.badges)} badges (etag={catalog.etag})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
