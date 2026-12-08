"""Deterministic Phase 6 Yusupov Orange, Blue & Green exam pools (54 modules, 756 items)."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from jodachess.domain.catalog_schemas import (
    ExamExerciseSpec,
    ExamPartialCreditLine,
    ExerciseSource,
    ExercisesPhase6CatalogFile,
    LocalizedText,
    PlayerColor,
    PuzzleSolutionTree,
    YusupovColorTier,
)
from jodachess.domain.catalog_validator import (
    _MiniChessBoard,
    validate_standard_fen_and_uci_line,
)

_PIECE_VALUES_CP: dict[str, int] = {
    "p": 100,
    "n": 320,
    "b": 330,
    "r": 500,
    "q": 900,
    "k": 0,
}

_ORANGE_CHAPTER_IDS: tuple[str, ...] = (
    "yu_6_1_1",
    "yu_6_1_2",
    "yu_6_1_3",
    "yu_6_1_4",
    "yu_6_1_5",
    "yu_6_1_7",
    "yu_6_1_8",
    "yu_6_1_9",
    "yu_6_1_10",
    "yu_6_1_11",
    "yu_6_1_13",
    "yu_6_1_14",
    "yu_6_1_15",
    "yu_6_1_16",
    "yu_6_1_17",
)

_BLUE_CHAPTER_IDS: tuple[str, ...] = (
    "yu_6_2_1",
    "yu_6_2_2",
    "yu_6_2_3",
    "yu_6_2_4",
    "yu_6_2_5",
    "yu_6_2_7",
    "yu_6_2_8",
    "yu_6_2_9",
    "yu_6_2_10",
    "yu_6_2_11",
    "yu_6_2_13",
    "yu_6_2_14",
    "yu_6_2_15",
    "yu_6_2_16",
    "yu_6_2_17",
)

_GREEN_CHAPTER_IDS: tuple[str, ...] = (
    "yu_6_3_1",
    "yu_6_3_2",
    "yu_6_3_3",
    "yu_6_3_4",
    "yu_6_3_5",
    "yu_6_3_7",
    "yu_6_3_8",
    "yu_6_3_9",
    "yu_6_3_10",
    "yu_6_3_11",
    "yu_6_3_13",
    "yu_6_3_14",
    "yu_6_3_15",
    "yu_6_3_16",
    "yu_6_3_17",
)

# 24-slot capstone remedial map spanning all 9 books & Orange/Blue/Green color tiers (#79).
_GRAND_GRADUATION_REMEDIAL_IDS: tuple[str, ...] = (
    "yu_6_1_1",
    "yu_6_1_5",
    "yu_6_1_7",
    "yu_6_1_11",
    "yu_6_1_13",
    "yu_6_1_17",
    "yu_6_2_1",
    "yu_6_2_3",
    "yu_6_2_5",
    "yu_6_2_7",
    "yu_6_2_9",
    "yu_6_2_11",
    "yu_6_2_13",
    "yu_6_2_15",
    "yu_6_2_17",
    "yu_6_3_1",
    "yu_6_3_3",
    "yu_6_3_5",
    "yu_6_3_7",
    "yu_6_3_9",
    "yu_6_3_11",
    "yu_6_3_13",
    "yu_6_3_15",
    "yu_6_3_17",
)

_PILLAR_PROMPTS: dict[str, tuple[str, str]] = {
    "calculation": (
        "Calculate the concrete forcing line cleanly (0/1/2 exam scoring).",
        "Точно порахуйте конкретну форсовану лінію (шкала іспиту 0/1/2).",
    ),
    "tactics": (
        "Find the decisive tactical blow without hints (0/1/2 exam scoring).",
        "Знайдіть вирішальний тактичний удар без підказок (шкала 0/1/2).",
    ),
    "positional": (
        "Exploit the structural target with the sharpest move (0/1/2 scoring).",
        "Використайте структурну ціль найточнішим ходом (шкала 0/1/2).",
    ),
    "attack": (
        "Break through on the open line or against the king (0/1/2 scoring).",
        "Прорвіть оборону по відкритій лінії або проти короля (шкала 0/1/2).",
    ),
    "endgame": (
        "Find the precise endgame winning sequence (0/1/2 exam scoring).",
        "Знайдіть точну виграшну послідовність в ендшпілі (шкала 0/1/2).",
    ),
    "synthesis": (
        "Unguided Book Exam: determine the winning concrete line (0/1 pt).",
        "Іспит книги без підказок: знайдіть виграшну лінію (0/1 бал).",
    ),
    "grand_final": (
        "Tier Grand Final: solve this unlabeled master position (0/1 pt).",
        "Великий фінал рівня: розв'яжіть позицію без міток (0/1 бал).",
    ),
    "grand_graduation": (
        "Grand Graduation Exam: solve this unlabeled 2000+ master position (0/1 pt).",
        "Великий випускний іспит: розв'яжіть позицію рівня 2000+ без міток (0/1 бал).",
    ),
}

_PARTIAL_CREDIT_NOTE_PRACTICAL: tuple[str, str] = (
    "Sound practical move earning 1/2 pt, but a sharper forcing line wins outright.",
    "Надійний практичний хід на 1/2 бала, але є гостріша форсована лінія на 2/2.",
)

_PARTIAL_CREDIT_NOTE_ALT: tuple[str, str] = (
    "Reasonable alternative earning 1/2 pt; check the crispest forcing strike for 2/2.",
    "Прийнятна альтернатива на 1/2 бала; перевірте найточніший удар на 2/2.",
)


@dataclass(frozen=True)
class _ExamSeed:
    """Verified tactical/endgame/positional exam puzzle candidate for Phase 6."""

    fen: str
    uci_moves: tuple[str, ...]
    partial_uci: str
    theme_tags: tuple[str, ...]
    pillar: str
    rating: int
    source: ExerciseSource = "jodachess_original"
    source_puzzle_id: str | None = None


def _sq_name(row: int, col: int) -> str:
    """Convert internal (row 0..7, col 0..7) to algebraic square a1..h8."""
    return f"{chr(ord('a') + col)}{8 - row}"


def _parse_sq(sq: str) -> tuple[int, int]:
    """Convert algebraic square a1..h8 to internal (row 0..7, col 0..7)."""
    return (8 - int(sq[1]), ord(sq[0]) - ord("a"))


def _grid_to_fen(
    grid: list[list[str | None]],
    turn: PlayerColor = "w",
    fullmove: int = 28,
) -> str:
    """Serialize an 8x8 piece grid to a canonical standard FEN string."""
    rank_strs: list[str] = []
    for row in grid:
        empty = 0
        parts: list[str] = []
        for cell in row:
            if cell is None:
                empty += 1
            else:
                if empty > 0:
                    parts.append(str(empty))
                    empty = 0
                parts.append(cell)
        if empty > 0:
            parts.append(str(empty))
        rank_strs.append("".join(parts))
    return f"{'/'.join(rank_strs)} {turn} - - 0 {fullmove}"


def _build_grid(pieces: dict[str, str]) -> list[list[str | None]]:
    """Create an 8x8 piece grid from {square: piece_char} mapping."""
    grid: list[list[str | None]] = [[None for _ in range(8)] for _ in range(8)]
    for sq, ch in pieces.items():
        r, c = _parse_sq(sq)
        grid[r][c] = ch
    return grid


def _flip_fen_colors(fen: str) -> str:
    """Mirror a FEN vertically and swap piece colors and side-to-move."""
    parts = fen.strip().split()
    ranks = parts[0].split("/")
    flipped_ranks = [rank.swapcase() for rank in reversed(ranks)]
    flipped_turn = "b" if parts[1] == "w" else "w"
    fullmove = parts[5] if len(parts) > 5 else "28"
    return f"{'/'.join(flipped_ranks)} {flipped_turn} - - 0 {fullmove}"


def _flip_uci_vertical(uci: str) -> str:
    """Mirror a UCI move vertically (rank r -> 9 - r) preserving promotion suffix."""
    f1, r1, f2, r2 = uci[0], int(uci[1]), uci[2], int(uci[3])
    promo = uci[4:] if len(uci) == 5 else ""
    return f"{f1}{9 - r1}{f2}{9 - r2}{promo}"


def _mirror_fen_horizontal(fen: str) -> str:
    """Mirror a FEN horizontally (file a<->h) preserving turn."""
    parts = fen.strip().split()
    ranks = parts[0].split("/")
    mirrored = [rank[::-1] for rank in ranks]
    fullmove = parts[5] if len(parts) > 5 else "28"
    return f"{'/'.join(mirrored)} {parts[1]} - - 0 {fullmove}"


def _mirror_uci_horizontal(uci: str) -> str:
    """Mirror a UCI move horizontally (file a<->h)."""
    f1 = chr(ord("a") + (7 - (ord(uci[0]) - ord("a"))))
    f2 = chr(ord("a") + (7 - (ord(uci[2]) - ord("a"))))
    promo = uci[4:] if len(uci) == 5 else ""
    return f"{f1}{uci[1]}{f2}{uci[3]}{promo}"


def _list_legal_uci_moves(board: _MiniChessBoard) -> list[str]:
    """Generate all FIDE-legal UCI moves from board using _MiniChessBoard rules."""
    legal: list[str] = []
    turn = board.turn
    for r in range(8):
        for c in range(8):
            piece = board.grid[r][c]
            if piece is None or ("w" if piece.isupper() else "b") != turn:
                continue
            kind = piece.lower()
            src = _sq_name(r, c)
            targets: list[tuple[int, int, str]] = []
            if kind == "p":
                step = -1 if turn == "w" else 1
                promo_row = 0 if turn == "w" else 7
                start_row = 6 if turn == "w" else 1
                nr = r + step
                if 0 <= nr < 8:
                    if board.grid[nr][c] is None:
                        if nr == promo_row:
                            targets.append((nr, c, "q"))
                        else:
                            targets.append((nr, c, ""))
                            if r == start_row and board.grid[r + 2 * step][c] is None:
                                targets.append((r + 2 * step, c, ""))
                    for dc in (-1, 1):
                        nc = c + dc
                        if 0 <= nc < 8:
                            occ = board.grid[nr][nc]
                            is_ep = board.ep_square == (nr, nc)
                            if (
                                occ is not None
                                and ("w" if occ.isupper() else "b") != turn
                            ) or is_ep:
                                targets.append((nr, nc, "q" if nr == promo_row else ""))
            elif kind == "n":
                for dr, dc in (
                    (-2, -1),
                    (-2, 1),
                    (-1, -2),
                    (-1, 2),
                    (1, -2),
                    (1, 2),
                    (2, -1),
                    (2, 1),
                ):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < 8 and 0 <= nc < 8:
                        targets.append((nr, nc, ""))
            elif kind == "k":
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < 8 and 0 <= nc < 8:
                            targets.append((nr, nc, ""))
            else:
                rays: list[tuple[int, int]] = []
                if kind in {"r", "q"}:
                    rays.extend([(-1, 0), (1, 0), (0, -1), (0, 1)])
                if kind in {"b", "q"}:
                    rays.extend([(-1, -1), (-1, 1), (1, -1), (1, 1)])
                for dr, dc in rays:
                    nr, nc = r + dr, c + dc
                    while 0 <= nr < 8 and 0 <= nc < 8:
                        occ = board.grid[nr][nc]
                        if occ is None:
                            targets.append((nr, nc, ""))
                        else:
                            if ("w" if occ.isupper() else "b") != turn:
                                targets.append((nr, nc, ""))
                            break
                        nr += dr
                        nc += dc
            for nr, nc, promo in targets:
                uci = f"{src}{_sq_name(nr, nc)}{promo}"
                trial = board.clone()
                try:
                    trial.push_uci(uci)
                except ValueError:
                    continue
                legal.append(uci)
    return legal


def _material_cp(board: _MiniChessBoard, perspective: str) -> int:
    """Return net material balance in centipawns from perspective's point of view."""
    score = 0
    for r in range(8):
        for c in range(8):
            piece = board.grid[r][c]
            if piece is None:
                continue
            val = _PIECE_VALUES_CP[piece.lower()]
            if ("w" if piece.isupper() else "b") == perspective:
                score += val
            else:
                score -= val
    return score


def _is_checkmate(board: _MiniChessBoard) -> bool:
    """Return True when the side to move is in checkmate."""
    return board.is_in_check(board.turn) and len(_list_legal_uci_moves(board)) == 0


def _verify_exam_line(
    fen: str,
    uci_moves: tuple[str, ...],
    *,
    expect_mate: bool = False,
    min_gain_cp: int = 180,
) -> bool:
    """Verify FIDE legality and tactical soundness (mate or net material gain)."""
    try:
        board = _MiniChessBoard.from_fen(fen, require_both_kings=True)
    except ValueError:
        return False
    player = board.turn
    start_mat = _material_cp(board, player)
    try:
        for uci in uci_moves:
            board.push_uci(uci)
    except ValueError:
        return False

    if expect_mate:
        return _is_checkmate(board)
    if _is_checkmate(board):
        return True

    opp_moves = _list_legal_uci_moves(board)
    if not opp_moves:
        return False
    worst_swing = _material_cp(board, player) - start_mat
    for opp_uci in opp_moves:
        after_opp = board.clone()
        after_opp.push_uci(opp_uci)
        if _is_checkmate(after_opp):
            return False
        opp_eval = _material_cp(after_opp, player) - start_mat
        if opp_eval < worst_swing:
            best_reply = opp_eval
            target_sq = opp_uci[2:4]
            for reply_uci in _list_legal_uci_moves(after_opp):
                if reply_uci[2:4] == target_sq:
                    recap = after_opp.clone()
                    recap.push_uci(reply_uci)
                    val = _material_cp(recap, player) - start_mat
                    if val > best_reply:
                        best_reply = val
            if best_reply < worst_swing:
                worst_swing = best_reply
    return worst_swing >= min_gain_cp


def _select_safe_partial_credit_move(
    fen: str,
    main_uci_moves: tuple[str, ...],
) -> str | None:
    """Pick the best distinct legal secondary move for 1-pt partial credit."""
    try:
        board = _MiniChessBoard.from_fen(fen, require_both_kings=True)
    except ValueError:
        return None
    player = board.turn
    main_first = main_uci_moves[0]
    best_move: str | None = None
    best_score = -100_000
    for uci in _list_legal_uci_moves(board):
        if uci == main_first:
            continue
        trial = board.clone()
        trial.push_uci(uci)
        if _is_checkmate(trial):
            # Do not classify an immediate mate-in-1 as merely partial credit
            continue
        opp_moves = _list_legal_uci_moves(trial)
        if not opp_moves:
            continue
        allows_mate = False
        worst_mat = _material_cp(trial, player)
        for opp_uci in opp_moves:
            after_opp = trial.clone()
            after_opp.push_uci(opp_uci)
            if _is_checkmate(after_opp):
                allows_mate = True
                break
            mat = _material_cp(after_opp, player)
            if mat < worst_mat:
                worst_mat = mat
        if allows_mate:
            continue
        bonus = 30 if trial.is_in_check(trial.turn) else 0
        total = worst_mat + bonus
        if total > best_score:
            best_score = total
            best_move = uci
    return best_move


def _add_exam_candidate(
    pool: list[_ExamSeed],
    seen_fens: set[str],
    seen_placements: set[str],
    *,
    fen: str,
    uci_moves: tuple[str, ...],
    theme_tags: tuple[str, ...],
    pillar: str,
    rating: int,
    expect_mate: bool = False,
    min_gain_cp: int = 180,
    allow_color_flip: bool = True,
    allow_h_mirror: bool = True,
) -> None:
    """Verify and register an exam seed plus sound vertical/horizontal symmetries."""
    variants: list[tuple[str, tuple[str, ...]]] = [(fen, uci_moves)]
    if allow_color_flip:
        variants.append(
            (_flip_fen_colors(fen), tuple(_flip_uci_vertical(m) for m in uci_moves))
        )
    if allow_h_mirror:
        variants.append(
            (
                _mirror_fen_horizontal(fen),
                tuple(_mirror_uci_horizontal(m) for m in uci_moves),
            )
        )
    if allow_color_flip and allow_h_mirror:
        mf = _mirror_fen_horizontal(fen)
        mu = tuple(_mirror_uci_horizontal(m) for m in uci_moves)
        variants.append(
            (_flip_fen_colors(mf), tuple(_flip_uci_vertical(m) for m in mu))
        )

    for v_fen, v_moves in variants:
        placement = v_fen.split()[0]
        if v_fen in seen_fens or placement in seen_placements:
            continue
        if not _verify_exam_line(
            v_fen,
            v_moves,
            expect_mate=expect_mate,
            min_gain_cp=min_gain_cp,
        ):
            continue
        partial_uci = _select_safe_partial_credit_move(v_fen, v_moves)
        if partial_uci is None:
            continue
        seen_fens.add(v_fen)
        seen_placements.add(placement)
        pool.append(
            _ExamSeed(
                fen=v_fen,
                uci_moves=v_moves,
                partial_uci=partial_uci,
                theme_tags=theme_tags,
                pillar=pillar,
                rating=rating,
            )
        )


def _gen_deflection_and_back_rank_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate multi-ply rook/queen deflection & back-rank exam positions."""
    pool: list[_ExamSeed] = []
    # Pattern A: Doubled rooks + minor-piece wing accents breaking overloaded defender
    for w_king_sq in ("g1", "h1"):
        for def_file in ("a", "b", "c"):
            for atk_file in ("d", "e"):
                if def_file == atk_file:
                    continue
                for flank_sq, flank_piece in (
                    ("a2", "P"),
                    ("b3", "P"),
                    ("c3", "P"),
                    ("a3", "P"),
                    ("b2", "P"),
                    ("c2", "P"),
                ):
                    for black_accent in (
                        {"a6": "p", "b7": "p"},
                        {"a7": "p", "b6": "p"},
                        {"b6": "p", "c7": "p"},
                        {"a5": "p", "b7": "p"},
                    ):
                        pieces: dict[str, str] = {
                            "g8": "k",
                            "f7": "p",
                            "g7": "p",
                            "h7": "p",
                            f"{def_file}8": "r",
                            w_king_sq: "K",
                            "f2": "P",
                            "g2": "P",
                            "h3": "P",
                            f"{atk_file}1": "R",
                            f"{atk_file}2": "R",
                            flank_sq: flank_piece,
                            **black_accent,
                        }
                        if len(pieces) < 11:
                            continue
                        fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=31)
                        moves = (
                            f"{atk_file}2{atk_file}8",
                            f"{def_file}8{atk_file}8",
                            f"{atk_file}1{atk_file}8",
                        )
                        _add_exam_candidate(
                            pool,
                            seen_fens,
                            seen_placements,
                            fen=fen,
                            uci_moves=moves,
                            theme_tags=("deflection", "backRankMate", "calculation"),
                            pillar="calculation",
                            rating=1620,
                            expect_mate=True,
                        )
                        if len(pool) >= 140:
                            return pool
    return pool


def _gen_mating_net_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate Rook+Knight, Rook+Bishop & Queen+Knight mating net positions."""
    pool: list[_ExamSeed] = []
    # Pattern A: Rook + Knight box-in mate (Kf6/Nf6 + Re1 -> Re8#) with pawn variety
    for rook_sq in ("a1", "b1", "c1", "d1", "e1"):
        for w_king_sq in ("g1", "h1", "g2"):
            for w_extra in (
                {"a2": "P", "b3": "P", "c2": "P"},
                {"a3": "P", "b2": "P", "d3": "P"},
                {"b2": "P", "c3": "P", "d2": "P"},
                {"a2": "P", "c3": "P", "d4": "P"},
            ):
                for b_extra in (
                    {"a7": "p", "b6": "p", "c7": "p"},
                    {"a6": "p", "b7": "p", "d6": "p"},
                    {"a7": "p", "c6": "p", "d7": "p"},
                    {"b7": "p", "c5": "p", "d6": "p"},
                ):
                    if rook_sq in w_extra or rook_sq == w_king_sq:
                        continue
                    r_file = rook_sq[0]
                    pieces = {
                        "h8": "k",
                        "g7": "p",
                        "h7": "p",
                        "f6": "N",
                        rook_sq: "R",
                        w_king_sq: "K",
                        "f2": "P",
                        "g3": "P",
                        "h2": "P",
                        **w_extra,
                        **b_extra,
                    }
                    fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=33)
                    _add_exam_candidate(
                        pool,
                        seen_fens,
                        seen_placements,
                        fen=fen,
                        uci_moves=(f"{rook_sq}{r_file}8",),
                        theme_tags=("matingNet", "arabianMate", "tactics"),
                        pillar="tactics",
                        rating=1580,
                        expect_mate=True,
                    )
                    if len(pool) >= 140:
                        return pool
    return pool


def _gen_knight_fork_and_tactical_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate royal/family knight fork combinations winning heavy material."""
    pool: list[_ExamSeed] = []
    # Pattern A: Knight jumps to e7/f7 forking King + Rook/Queen with diverse shells
    configs = (
        ("d5", "e7", "g8", "c8", "q", "f7"),
        ("c6", "e7", "g8", "c8", "r", "f7"),
        ("f5", "e7", "g8", "c8", "r", "f7"),
        ("d5", "f6", "h8", "e8", "q", "g7"),
        ("e4", "f6", "h8", "e8", "r", "g7"),
    )
    for n_from, n_to, bk_sq, target_sq, target_ch, guard_pawn in configs:
        for w_king_sq in ("g1", "h1"):
            for w_pawns in (
                {"a2": "P", "b2": "P", "c3": "P", "g2": "P", "h2": "P"},
                {"a3": "P", "b2": "P", "c2": "P", "f2": "P", "g3": "P"},
                {"a2": "P", "b3": "P", "d3": "P", "f2": "P", "h3": "P"},
                {"b2": "P", "c3": "P", "d4": "P", "g2": "P", "h3": "P"},
            ):
                for b_pawns in (
                    {"a7": "p", "b7": "p", "h7": "p"},
                    {"a6": "p", "b7": "p", "h6": "p"},
                    {"a7": "p", "b6": "p", "h7": "p"},
                    {"a5": "p", "b6": "p", "h6": "p"},
                ):
                    pieces: dict[str, str] = {
                        bk_sq: "k",
                        target_sq: target_ch,
                        guard_pawn: "p",
                        w_king_sq: "K",
                        n_from: "N",
                        "e1": "R",
                        "a8": "r",
                        **w_pawns,
                        **b_pawns,
                    }
                    # Avoid collisions with target/king/knight squares
                    if pieces.get(n_from) != "N" or pieces.get(target_sq) != target_ch:
                        continue
                    if pieces.get(bk_sq) != "k" or n_to in pieces:
                        continue
                    # Pick legal king escape square
                    escape_sq = "h8" if bk_sq == "g8" else "g7"
                    if escape_sq in pieces:
                        escape_sq = "f8" if bk_sq == "g8" else "h7"
                    if escape_sq in pieces:
                        continue
                    fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=29)
                    _add_exam_candidate(
                        pool,
                        seen_fens,
                        seen_placements,
                        fen=fen,
                        uci_moves=(f"{n_from}{n_to}", f"{bk_sq}{escape_sq}", f"{n_to}{target_sq}"),
                        theme_tags=("fork", "doubleAttack", "tactics"),
                        pillar="tactics",
                        rating=1660,
                        min_gain_cp=400,
                    )
                    if len(pool) >= 140:
                        return pool
    return pool


def _gen_skewer_and_open_file_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate open-file rook skewers, 7th-rank invasions & overloaded piece tactics."""
    pool: list[_ExamSeed] = []
    # Pattern: Rook checks on 8th rank skewering King on e8/f8 and Rook on a8/b8
    for atk_file in ("d", "e", "f"):
        for target_file in ("a", "b"):
            bk_file = "g" if atk_file in {"d", "e"} else "h"
            bk_escape = f"{bk_file}7"
            for r_from_rank in ("1", "2", "3"):
                for w_pawns in (
                    {"a2": "P", "b3": "P", "g2": "P", "h2": "P"},
                    {"a3": "P", "b2": "P", "f2": "P", "g3": "P"},
                    {"b2": "P", "c3": "P", "g2": "P", "h3": "P"},
                    {"a2": "P", "c2": "P", "f3": "P", "h2": "P"},
                ):
                    for b_pawns in (
                        {"b6": "p", "c7": "p", "h6": "p"},
                        {"a6": "p", "c6": "p", "h7": "p"},
                        {"b5": "p", "c7": "p", "f7": "p"},
                    ):
                        r_from = f"{atk_file}{r_from_rank}"
                        r_check = f"{atk_file}8"
                        target_sq = f"{target_file}8"
                        bk_sq = f"{bk_file}8"
                        pieces: dict[str, str] = {
                            bk_sq: "k",
                            target_sq: "r",
                            "g1": "K",
                            r_from: "R",
                            **w_pawns,
                            **b_pawns,
                        }
                        if (
                            r_check in pieces
                            or bk_escape in pieces
                            or pieces.get(r_from) != "R"
                        ):
                            continue
                        fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=35)
                        _add_exam_candidate(
                            pool,
                            seen_fens,
                            seen_placements,
                            fen=fen,
                            uci_moves=(
                                f"{r_from}{r_check}",
                                f"{bk_sq}{bk_escape}",
                                f"{r_check}{target_sq}",
                            ),
                            theme_tags=("skewer", "openFile", "attack"),
                            pillar="attack",
                            rating=1820,
                            min_gain_cp=420,
                        )
                        if len(pool) >= 140:
                            return pool
    return pool


def _gen_discovered_attack_and_positional_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate discovered-check / bishop-pin / weak-square exploitation exams."""
    pool: list[_ExamSeed] = []
    # Pattern: Bishop on e5/d4 unmasks Rook on e1/d1 with check while taking loose Rook/Queen
    setups = (
        ("e1", "e5", "e8", "a5", "q", "e5a5", "e8d7"),
        ("e1", "e5", "e8", "b8", "r", "e5b8", "e8d7"),
        ("e1", "e5", "e8", "c7", "r", "e5c7", "e8f8"),
        ("d1", "d5", "d8", "a8", "r", "d5a8", "d8c7"),
        ("d1", "d5", "d8", "h5", "q", "d5h5", "d8e7"),
    )
    for r_sq, b_sq, bk_sq, tgt_sq, tgt_ch, b_move, _ in setups:
        for w_king_sq in ("g1", "h1"):
            for w_pawns in (
                {"a2": "P", "b2": "P", "f2": "P", "g2": "P", "h2": "P"},
                {"a3": "P", "b2": "P", "c2": "P", "g3": "P", "h2": "P"},
                {"a2": "P", "b3": "P", "f3": "P", "g2": "P", "h3": "P"},
                {"b2": "P", "c3": "P", "f2": "P", "g3": "P", "h2": "P"},
            ):
                for b_pawns in (
                    {"a7": "p", "g7": "p", "h7": "p"},
                    {"a6": "p", "f7": "p", "h6": "p"},
                    {"b7": "p", "g6": "p", "h7": "p"},
                    {"b6": "p", "f6": "p", "g7": "p"},
                ):
                    pieces: dict[str, str] = {
                        bk_sq: "k",
                        tgt_sq: tgt_ch,
                        w_king_sq: "K",
                        r_sq: "R",
                        b_sq: "B",
                        **w_pawns,
                        **b_pawns,
                    }
                    if (
                        pieces.get(b_sq) != "B"
                        or pieces.get(r_sq) != "R"
                        or pieces.get(tgt_sq) != tgt_ch
                        or pieces.get(bk_sq) != "k"
                    ):
                        continue
                    fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=27)
                    _add_exam_candidate(
                        pool,
                        seen_fens,
                        seen_placements,
                        fen=fen,
                        uci_moves=(b_move,),
                        theme_tags=("discoveredAttack", "weakSquares", "positional"),
                        pillar="positional",
                        rating=1850,
                        min_gain_cp=420,
                    )
                    if len(pool) >= 140:
                        return pool
    return pool


def _gen_endgame_promotion_and_conversion_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate pawn promotion, rook-endgame cut-off & endgame conversion exams."""
    pool: list[_ExamSeed] = []
    # Pattern A: 7th-rank passed pawn promotion supported by king/rook against distant king
    for p_file in ("a", "b", "c", "d", "e", "f", "g", "h"):
        for wk_sq in ("a6", "b6", "c6", "d6", "e6", "f6", "g6", "h6"):
            if abs(ord(wk_sq[0]) - ord(p_file)) > 1:
                continue
            for bk_sq in ("a2", "b2", "c3", "e2", "g2", "h3", "h2"):
                for extra_pair in (
                    {"a3": "P", "a4": "p"},
                    {"h3": "P", "h4": "p"},
                    {"b3": "P", "b4": "p"},
                    {"g3": "P", "g4": "p"},
                    {"c2": "P", "c5": "p"},
                ):
                    p_sq = f"{p_file}7"
                    promo_sq = f"{p_file}8"
                    pieces: dict[str, str] = {
                        wk_sq: "K",
                        p_sq: "P",
                        bk_sq: "k",
                        **extra_pair,
                    }
                    if len(pieces) != 5 or promo_sq in pieces:
                        continue
                    # Keep kings non-adjacent
                    r1, c1 = _parse_sq(wk_sq)
                    r2, c2 = _parse_sq(bk_sq)
                    if abs(r1 - r2) <= 1 and abs(c1 - c2) <= 1:
                        continue
                    fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=46)
                    _add_exam_candidate(
                        pool,
                        seen_fens,
                        seen_placements,
                        fen=fen,
                        uci_moves=(f"{p_sq}{promo_sq}q",),
                        theme_tags=("promotion", "endgame", "conversion"),
                        pillar="endgame",
                        rating=1880,
                        min_gain_cp=700,
                    )
                    if len(pool) >= 140:
                        return pool
    return pool


def _gen_green_queen_sac_and_deep_calc_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate 5-ply Queen-sacrifice & doubled-rook back-rank calculation exams (2000+)."""
    pool: list[_ExamSeed] = []
    # 5-ply forcing sacrifice: Qd3-d8+ Rc8xd8, Rd2xd8+ Ra8xd8, Rd1xd8#
    for w_king_sq in ("g1", "h1"):
        for atk_file, def_files in (("d", ("a", "c")), ("e", ("a", "c")), ("e", ("b", "d"))):
            r_far, r_near = def_files
            for w_pawns in (
                {"a2": "P", "b3": "P", "f2": "P", "g2": "P", "h3": "P"},
                {"a3": "P", "b2": "P", "f2": "P", "g3": "P", "h2": "P"},
                {"a2": "P", "b2": "P", "c3": "P", "f2": "P", "g2": "P", "h3": "P"},
                {"b2": "P", "c3": "P", "f3": "P", "g2": "P", "h2": "P"},
            ):
                for b_pawns in (
                    {"a6": "p", "b7": "p"},
                    {"a7": "p", "b6": "p"},
                    {"b6": "p", "c7": "p"},
                    {"a5": "p", "b7": "p"},
                ):
                    pieces: dict[str, str] = {
                        "g8": "k",
                        "f7": "p",
                        "g7": "p",
                        "h7": "p",
                        f"{r_far}8": "r",
                        f"{r_near}8": "r",
                        w_king_sq: "K",
                        f"{atk_file}3": "Q",
                        f"{atk_file}2": "R",
                        f"{atk_file}1": "R",
                        **w_pawns,
                        **b_pawns,
                    }
                    if pieces.get(f"{atk_file}3") != "Q" or pieces.get(f"{atk_file}2") != "R":
                        continue
                    fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=34)
                    moves = (
                        f"{atk_file}3{atk_file}8",
                        f"{r_near}8{atk_file}8",
                        f"{atk_file}2{atk_file}8",
                        f"{r_far}8{atk_file}8",
                        f"{atk_file}1{atk_file}8",
                    )
                    _add_exam_candidate(
                        pool,
                        seen_fens,
                        seen_placements,
                        fen=fen,
                        uci_moves=moves,
                        theme_tags=("queenSacrifice", "deepCalculation", "backRankMate"),
                        pillar="calculation",
                        rating=2120,
                        expect_mate=True,
                    )
                    if len(pool) >= 120:
                        return pool
    return pool


def _gen_green_battery_and_tactical_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate Queen+Bishop long-diagonal battery & tactical mating exams (2000+)."""
    pool: list[_ExamSeed] = []
    # Long-diagonal battery: Bb2 + Qd4/Qc3/Qe5 delivering Qxg7# against f8-rook box
    for q_sq in ("c3", "d4", "e5", "f6"):
        for b_sq in ("b2", "a1"):
            for w_king_sq in ("g1", "h1", "g2"):
                for w_pawns in (
                    {"a2": "P", "c2": "P", "f2": "P", "g3": "P", "h2": "P"},
                    {"a3": "P", "d2": "P", "f2": "P", "g2": "P", "h3": "P"},
                    {"a2": "P", "d3": "P", "f3": "P", "g2": "P", "h2": "P"},
                    {"b3": "P", "c2": "P", "f2": "P", "g3": "P", "h3": "P"},
                ):
                    for b_pawns in (
                        {"a7": "p", "b6": "p", "d7": "p", "g7": "p"},
                        {"a6": "p", "b7": "p", "c6": "p", "g7": "p"},
                        {"a7": "p", "c7": "p", "d6": "p", "g7": "p"},
                        {"b6": "p", "c5": "p", "d7": "p", "g7": "p"},
                    ):
                        pieces: dict[str, str] = {
                            "g8": "k",
                            "f8": "r",
                            "f7": "p",
                            "h7": "p",
                            "a8": "r",
                            w_king_sq: "K",
                            q_sq: "Q",
                            b_sq: "B",
                            **w_pawns,
                            **b_pawns,
                        }
                        if pieces.get(q_sq) != "Q" or pieces.get(b_sq) != "B":
                            continue
                        fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=32)
                        _add_exam_candidate(
                            pool,
                            seen_fens,
                            seen_placements,
                            fen=fen,
                            uci_moves=(f"{q_sq}g7",),
                            theme_tags=("batteryMate", "diagonalAttack", "tactics"),
                            pillar="tactics",
                            rating=2090,
                            expect_mate=True,
                        )
                        if len(pool) >= 120:
                            return pool
    return pool


def _gen_green_xray_and_positional_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate Knight-unmasked discovered-check & X-ray tactical-positional exams (2000+)."""
    pool: list[_ExamSeed] = []
    # Rook on e1/d1 behind Knight on e5/d5; Knight captures undefended q/r with discovered check
    setups = (
        ("e1", "e5", "e8", "c6", "q", "e5c6"),
        ("e1", "e5", "e8", "g6", "q", "e5g6"),
        ("e1", "e5", "e8", "d7", "r", "e5d7"),
        ("e1", "e5", "e8", "f7", "r", "e5f7"),
        ("d1", "d5", "d8", "b6", "q", "d5b6"),
        ("d1", "d5", "d8", "f6", "q", "d5f6"),
        ("d1", "d5", "d8", "c7", "r", "d5c7"),
        ("d1", "d5", "d8", "e7", "r", "d5e7"),
    )
    for r_sq, n_sq, bk_sq, tgt_sq, tgt_ch, n_move in setups:
        for w_king_sq in ("g1", "h1"):
            for w_pawns in (
                {"a2": "P", "b2": "P", "f2": "P", "g2": "P", "h3": "P"},
                {"a3": "P", "b2": "P", "f2": "P", "g3": "P", "h2": "P"},
                {"a2": "P", "b3": "P", "f3": "P", "g2": "P", "h2": "P"},
                {"b2": "P", "c3": "P", "f2": "P", "g3": "P", "h3": "P"},
            ):
                for b_pawns in (
                    {"a7": "p", "h7": "p"},
                    {"a6": "p", "h6": "p"},
                    {"a7": "p", "g7": "p", "h6": "p"},
                    {"a5": "p", "h7": "p"},
                ):
                    pieces: dict[str, str] = {
                        bk_sq: "k",
                        tgt_sq: tgt_ch,
                        w_king_sq: "K",
                        r_sq: "R",
                        n_sq: "N",
                        **w_pawns,
                        **b_pawns,
                    }
                    if (
                        pieces.get(n_sq) != "N"
                        or pieces.get(r_sq) != "R"
                        or pieces.get(tgt_sq) != tgt_ch
                        or pieces.get(bk_sq) != "k"
                    ):
                        continue
                    fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=30)
                    _add_exam_candidate(
                        pool,
                        seen_fens,
                        seen_placements,
                        fen=fen,
                        uci_moves=(n_move,),
                        theme_tags=("discoveredCheck", "xray", "positional"),
                        pillar="positional",
                        rating=2110,
                        min_gain_cp=420,
                    )
                    if len(pool) >= 120:
                        return pool
    return pool


def _gen_green_rook_invasion_attack_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate Queen back-rank skewer & open-file king-hunt attack exams (2000+)."""
    pool: list[_ExamSeed] = []
    # Queen checks on 8th rank skewering King on g8/h8 and undefended Rook on a8/b8
    for atk_file in ("d", "e", "f"):
        for target_file in ("a", "b"):
            bk_file = "g" if atk_file in {"d", "e"} else "h"
            bk_escape = f"{bk_file}7"
            for q_from_rank in ("1", "2", "3", "4"):
                for w_pawns in (
                    {"a2": "P", "b3": "P", "g2": "P", "h3": "P"},
                    {"a3": "P", "b2": "P", "f2": "P", "g3": "P"},
                    {"b2": "P", "c3": "P", "g2": "P", "h2": "P"},
                    {"a2": "P", "c2": "P", "f3": "P", "h2": "P"},
                ):
                    for b_pawns in (
                        {"b6": "p", "c7": "p", "h6": "p"},
                        {"a6": "p", "c6": "p", "h7": "p"},
                        {"b5": "p", "c7": "p", "f7": "p"},
                    ):
                        q_from = f"{atk_file}{q_from_rank}"
                        q_check = f"{atk_file}8"
                        target_sq = f"{target_file}8"
                        bk_sq = f"{bk_file}8"
                        pieces: dict[str, str] = {
                            bk_sq: "k",
                            target_sq: "r",
                            "g1": "K",
                            q_from: "Q",
                            **w_pawns,
                            **b_pawns,
                        }
                        if (
                            q_check in pieces
                            or bk_escape in pieces
                            or pieces.get(q_from) != "Q"
                        ):
                            continue
                        fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=36)
                        _add_exam_candidate(
                            pool,
                            seen_fens,
                            seen_placements,
                            fen=fen,
                            uci_moves=(
                                f"{q_from}{q_check}",
                                f"{bk_sq}{bk_escape}",
                                f"{q_check}{target_sq}",
                            ),
                            theme_tags=("skewer", "queenInvasion", "attack"),
                            pillar="attack",
                            rating=2140,
                            min_gain_cp=420,
                        )
                        if len(pool) >= 120:
                            return pool
    return pool


def _gen_green_endgame_breakthrough_exams(
    seen_fens: set[str],
    seen_placements: set[str],
) -> list[_ExamSeed]:
    """Generate 3-ply Rook-deflection promotion checkmate endgame exams (2000+)."""
    pool: list[_ExamSeed] = []
    # Re1-e8+! Rd8xe8 d7xe8=Q# (forced promotion checkmate via rook deflection)
    lanes = (
        ("d", "e"),
        ("c", "d"),
        ("b", "c"),
        ("e", "d"),
        ("d", "c"),
    )
    for p_file, r_file in lanes:
        for r_rank in ("1", "2", "3"):
            for w_king_sq in ("g1", "h1", "f1"):
                for extra_pawns in (
                    {"a2": "P", "a6": "p"},
                    {"a3": "P", "a7": "p"},
                    {"b2": "P", "a6": "p"},
                    {"a2": "P", "b6": "p"},
                    {"a4": "P", "a5": "p"},
                ):
                    pieces: dict[str, str] = {
                        "g8": "k",
                        "f7": "p",
                        "g7": "p",
                        "h7": "p",
                        f"{p_file}8": "r",
                        f"{p_file}7": "P",
                        f"{r_file}{r_rank}": "R",
                        w_king_sq: "K",
                        "g2": "P",
                        "h2": "P",
                        **extra_pawns,
                    }
                    if (
                        pieces.get(f"{p_file}7") != "P"
                        or pieces.get(f"{p_file}8") != "r"
                        or pieces.get(f"{r_file}{r_rank}") != "R"
                        or f"{r_file}8" in pieces
                    ):
                        continue
                    fen = _grid_to_fen(_build_grid(pieces), "w", fullmove=44)
                    moves = (
                        f"{r_file}{r_rank}{r_file}8",
                        f"{p_file}8{r_file}8",
                        f"{p_file}7{r_file}8q",
                    )
                    _add_exam_candidate(
                        pool,
                        seen_fens,
                        seen_placements,
                        fen=fen,
                        uci_moves=moves,
                        theme_tags=("promotion", "deflection", "rookEndgame"),
                        pillar="endgame",
                        rating=2170,
                        expect_mate=True,
                    )
                    if len(pool) >= 120:
                        return pool
    return pool


def _parse_lichess_cc0_phase6_rows(
    csv_path: Path,
    *,
    excluded_fens: set[str],
) -> tuple[list[_ExamSeed], list[_ExamSeed], list[_ExamSeed]]:
    """Optionally ingest CC0 Lichess CSV rows into Orange, Blue & Green (1951..2350)."""
    orange_csv: list[_ExamSeed] = []
    blue_csv: list[_ExamSeed] = []
    green_csv: list[_ExamSeed] = []
    local_seen = set(excluded_fens)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            try:
                rating = int(row["Rating"])
            except (KeyError, ValueError):
                continue
            if 1500 <= rating <= 1700:
                target_bucket = orange_csv
            elif 1800 <= rating <= 1950:
                target_bucket = blue_csv
            elif 1951 <= rating <= 2350:
                target_bucket = green_csv
            else:
                continue
            moves_raw = [m.strip() for m in row.get("Moves", "").split() if m.strip()]
            if len(moves_raw) < 2:
                continue
            try:
                board = _MiniChessBoard.from_fen(row["FEN"], require_both_kings=True)
                board.push_uci(moves_raw[0])
            except ValueError:
                continue
            after_fen = _grid_to_fen(
                board.grid,
                "w" if board.turn == "w" else "b",
                fullmove=28,
            )
            if after_fen in local_seen:
                continue
            sol_moves = tuple(moves_raw[1:])
            try:
                validate_standard_fen_and_uci_line(
                    after_fen,
                    list(sol_moves),
                    expected_player_color=board.turn,
                    require_both_kings=True,
                )
            except ValueError:
                continue
            partial = _select_safe_partial_credit_move(after_fen, sol_moves)
            if partial is None:
                continue
            themes = tuple(
                t.strip() for t in row.get("Themes", "tactics").split() if t.strip()
            ) or ("tactics",)
            local_seen.add(after_fen)
            target_bucket.append(
                _ExamSeed(
                    fen=after_fen,
                    uci_moves=sol_moves,
                    partial_uci=partial,
                    theme_tags=themes[:4],
                    pillar="tactics",
                    rating=rating,
                    source="lichess_cc0",
                    source_puzzle_id=row.get("PuzzleId", "").strip() or None,
                )
            )
    return orange_csv, blue_csv, green_csv


def _interleave(buckets: list[list[_ExamSeed]]) -> list[_ExamSeed]:
    """Deterministically interleave seed buckets for balanced thematic variety."""
    out: list[_ExamSeed] = []
    idx = 0
    while True:
        added = False
        for bucket in buckets:
            if idx < len(bucket):
                out.append(bucket[idx])
                added = True
        if not added:
            break
        idx += 1
    return out


def _clamp_rating(rating: int, low: int, high: int, offset: int) -> int:
    """Map a puzzle rating deterministically inside [low, high]."""
    if low <= rating <= high:
        return rating
    span = max(1, high - low)
    return low + ((rating + offset * 17) % (span + 1))


def _assemble_tier_bundle(
    *,
    catalog_revision: str,
    color_tier: YusupovColorTier,
    tier_index: int,
    book_numbers: tuple[int, int, int],
    book_rating_bands: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
    chapter_ids: tuple[str, ...],
    csv_seeds: list[_ExamSeed],
    pillar_pools: dict[str, list[_ExamSeed]],
    assigned_fens: set[str],
    grand_final_remedial_ids: tuple[str, ...] | None = None,
) -> ExercisesPhase6CatalogFile:
    """Assemble 18 modules (15x12 chapter 2-pt + 3x24 synthesis 1-pt = 252 items) for a tier."""
    pillar_order = ("calculation", "tactics", "positional", "attack", "endgame")
    all_fallback = _interleave([pillar_pools[k] for k in pillar_order])

    def _take(primary_key: str, n: int) -> list[_ExamSeed]:
        out: list[_ExamSeed] = []
        for src in (csv_seeds, pillar_pools[primary_key], all_fallback):
            while len(out) < n and src:
                cand = src.pop(0)
                if cand.fen in assigned_fens:
                    continue
                assigned_fens.add(cand.fen)
                out.append(cand)
        if len(out) < n:
            raise RuntimeError(
                f"Phase 6 {color_tier} generator shortage for '{primary_key}': "
                f"needed {n}, got {len(out)}"
            )
        return out

    exercises: list[ExamExerciseSpec] = []
    for book_pos in range(3):
        book_num = book_numbers[book_pos]
        r_low, r_high = book_rating_bands[book_pos]
        base_mod_idx = book_pos * 6
        book_chapter_ids = [
            f"yu_6_{tier_index}_{base_mod_idx + offset}" for offset in range(1, 6)
        ]

        # 5 chapter modules (12 puzzles each, maxPoints=2, verified 1-pt partialCreditLines)
        for pillar_idx, mod_id in enumerate(book_chapter_ids):
            pillar_key = pillar_order[pillar_idx]
            seeds = _take(pillar_key, 12)
            en_p, uk_p = _PILLAR_PROMPTS[pillar_key]
            for slot, seed in enumerate(seeds, start=1):
                turn: PlayerColor = "w" if seed.fen.split()[1] == "w" else "b"
                note_en, note_uk = (
                    _PARTIAL_CREDIT_NOTE_PRACTICAL
                    if slot % 2 == 1
                    else _PARTIAL_CREDIT_NOTE_ALT
                )
                exercises.append(
                    ExamExerciseSpec(
                        exercise_id=f"ex_{mod_id}_{slot:02d}",
                        module_id=mod_id,
                        phase_id="phase_6",
                        mode="LESSON_EXAM",
                        source=seed.source,
                        source_puzzle_id=seed.source_puzzle_id,
                        color_tier=color_tier,
                        book_number=book_num,
                        exam_slot=slot,
                        fen=seed.fen,
                        player_color=turn,
                        theme_tags=list(seed.theme_tags),
                        rating_band=_clamp_rating(seed.rating, r_low, r_high, slot),
                        max_points=2,
                        prompt=LocalizedText(en=en_p, uk=uk_p),
                        time_limit_sec=300,
                        solution_tree=PuzzleSolutionTree(
                            uci_moves=list(seed.uci_moves),
                            alt_winning_moves=[],
                            max_points=2,
                        ),
                        partial_credit_lines=[
                            ExamPartialCreditLine(
                                uci_moves=[seed.partial_uci],
                                awarded_points=1,
                                note=LocalizedText(en=note_en, uk=note_uk),
                            )
                        ],
                    )
                )

        # 6th module: 24-puzzle synthesis / tier grand final (maxPoints=1, 0 partial credit)
        synth_idx = base_mod_idx + 6
        synth_mod_id = f"yu_6_{tier_index}_{synth_idx}"
        is_grand_final = synth_idx == 18
        is_grand_graduation = is_grand_final and tier_index == 3
        if is_grand_final:
            remedial_targets = grand_final_remedial_ids or chapter_ids
        else:
            remedial_targets = tuple(book_chapter_ids)
        prompt_key = (
            "grand_graduation"
            if is_grand_graduation
            else ("grand_final" if is_grand_final else "synthesis")
        )
        en_sp, uk_sp = _PILLAR_PROMPTS[prompt_key]
        if is_grand_graduation:
            synth_time = 450  # 24 * 450s = 10,800s (180 min)
        elif is_grand_final:
            synth_time = 300 if tier_index == 1 else 375
        else:
            synth_time = 250 if tier_index == 3 else 225

        if is_grand_graduation:
            # Capstone 24-puzzle exam draws evenly across all 5 Yusupov pillars (#79)
            pillar_slices = [
                _take("calculation", 5),
                _take("tactics", 5),
                _take("positional", 5),
                _take("attack", 5),
                _take("endgame", 4),
            ]
            synth_seeds = _interleave(pillar_slices)
        else:
            synth_seeds = _take(pillar_order[book_pos % len(pillar_order)], 24)
        for slot, seed in enumerate(synth_seeds, start=1):
            turn = "w" if seed.fen.split()[1] == "w" else "b"
            remedial_id = remedial_targets[(slot - 1) % len(remedial_targets)]
            exercises.append(
                ExamExerciseSpec(
                    exercise_id=f"ex_{synth_mod_id}_{slot:02d}",
                    module_id=synth_mod_id,
                    phase_id="phase_6",
                    mode="LESSON_EXAM",
                    source=seed.source,
                    source_puzzle_id=seed.source_puzzle_id,
                    color_tier=color_tier,
                    book_number=book_num,
                    exam_slot=slot,
                    fen=seed.fen,
                    player_color=turn,
                    theme_tags=list(seed.theme_tags),
                    rating_band=_clamp_rating(seed.rating, r_low, r_high, slot),
                    max_points=1,
                    prompt=LocalizedText(en=en_sp, uk=uk_sp),
                    time_limit_sec=synth_time,
                    solution_tree=PuzzleSolutionTree(
                        uci_moves=list(seed.uci_moves),
                        alt_winning_moves=[],
                        max_points=1,
                        remedial_module_id=remedial_id,
                    ),
                    partial_credit_lines=[],
                )
            )

    return ExercisesPhase6CatalogFile(
        catalog_revision=catalog_revision,
        color_tier=color_tier,
        exercises=exercises,
    )


def build_phase6_exercises(
    catalog_revision: str,
    *,
    lichess_csv: Path | None = None,
    excluded_fens: set[str] | None = None,
) -> tuple[
    ExercisesPhase6CatalogFile,
    ExercisesPhase6CatalogFile,
    ExercisesPhase6CatalogFile,
]:
    """Build validated Orange, Blue & Green Phase 6 exam bundles (756 items, #78/#79)."""
    seen_fens: set[str] = set(excluded_fens or ())
    seen_placements: set[str] = {fen.split()[0] for fen in seen_fens}

    csv_orange: list[_ExamSeed] = []
    csv_blue: list[_ExamSeed] = []
    csv_green: list[_ExamSeed] = []
    if lichess_csv is not None:
        csv_orange, csv_blue, csv_green = _parse_lichess_cc0_phase6_rows(
            lichess_csv,
            excluded_fens=seen_fens,
        )
        for group in (csv_orange, csv_blue, csv_green):
            for item in group:
                seen_fens.add(item.fen)
                seen_placements.add(item.fen.split()[0])

    calc_pool = _gen_deflection_and_back_rank_exams(seen_fens, seen_placements)
    mate_pool = _gen_mating_net_exams(seen_fens, seen_placements)
    fork_pool = _gen_knight_fork_and_tactical_exams(seen_fens, seen_placements)
    tact_pool = _interleave([mate_pool, fork_pool])
    pos_pool = _gen_discovered_attack_and_positional_exams(seen_fens, seen_placements)
    atk_pool = _gen_skewer_and_open_file_exams(seen_fens, seen_placements)
    endg_pool = _gen_endgame_promotion_and_conversion_exams(seen_fens, seen_placements)

    pillar_pools: dict[str, list[_ExamSeed]] = {
        "calculation": calc_pool,
        "tactics": tact_pool,
        "positional": pos_pool,
        "attack": atk_pool,
        "endgame": endg_pool,
    }

    green_pillar_pools: dict[str, list[_ExamSeed]] = {
        "calculation": _gen_green_queen_sac_and_deep_calc_exams(seen_fens, seen_placements),
        "tactics": _gen_green_battery_and_tactical_exams(seen_fens, seen_placements),
        "positional": _gen_green_xray_and_positional_exams(seen_fens, seen_placements),
        "attack": _gen_green_rook_invasion_attack_exams(seen_fens, seen_placements),
        "endgame": _gen_green_endgame_breakthrough_exams(seen_fens, seen_placements),
    }

    assigned_fens: set[str] = set(excluded_fens or ())

    orange_file = _assemble_tier_bundle(
        catalog_revision=catalog_revision,
        color_tier="Orange",
        tier_index=1,
        book_numbers=(1, 2, 3),
        book_rating_bands=((1500, 1580), (1560, 1640), (1620, 1700)),
        chapter_ids=_ORANGE_CHAPTER_IDS,
        csv_seeds=csv_orange,
        pillar_pools=pillar_pools,
        assigned_fens=assigned_fens,
    )
    blue_file = _assemble_tier_bundle(
        catalog_revision=catalog_revision,
        color_tier="Blue",
        tier_index=2,
        book_numbers=(4, 5, 6),
        book_rating_bands=((1800, 1860), (1850, 1910), (1890, 1950)),
        chapter_ids=_BLUE_CHAPTER_IDS,
        csv_seeds=csv_blue,
        pillar_pools=pillar_pools,
        assigned_fens=assigned_fens,
    )

    # Prioritize dedicated 2000+ Candidate Master pools for Green Tier, with shared tail fallback
    for key in ("calculation", "tactics", "positional", "attack", "endgame"):
        green_pillar_pools[key].extend(pillar_pools[key])

    green_file = _assemble_tier_bundle(
        catalog_revision=catalog_revision,
        color_tier="Green",
        tier_index=3,
        book_numbers=(7, 8, 9),
        book_rating_bands=((2000, 2080), (2060, 2160), (2130, 2260)),
        chapter_ids=_GREEN_CHAPTER_IDS,
        csv_seeds=csv_green,
        pillar_pools=green_pillar_pools,
        assigned_fens=assigned_fens,
        grand_final_remedial_ids=_GRAND_GRADUATION_REMEDIAL_IDS,
    )
    return orange_file, blue_file, green_file


def build_phase6_orange_and_blue_exercises(
    catalog_revision: str,
    *,
    lichess_csv: Path | None = None,
    excluded_fens: set[str] | None = None,
) -> tuple[ExercisesPhase6CatalogFile, ExercisesPhase6CatalogFile]:
    """Backwards-compatible helper returning only Orange & Blue Phase 6 bundles (#78)."""
    orange_file, blue_file, _ = build_phase6_exercises(
        catalog_revision,
        lichess_csv=lichess_csv,
        excluded_fens=excluded_fens,
    )
    return orange_file, blue_file
