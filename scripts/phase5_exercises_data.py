"""Deterministic Phase 5 Woodpecker 700-puzzle CC0 bank & transfer pools (#70, REQ-WP-002)."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from jodachess.domain.catalog_schemas import (
    BoardDimensions,
    ExerciseSource,
    ExercisesPhase5CatalogFile,
    LocalizedText,
    Phase5ExerciseMode,
    PlayerColor,
    PuzzleSolutionTree,
    SandboxConfig,
    WoodpeckerBatch,
    WoodpeckerExerciseSpec,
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

_MOTIF_PROMPTS: dict[str, tuple[str, str]] = {
    "backRankMate": (
        "Exploit the weak back rank with a forcing strike.",
        "Використайте слабкість останньої горизонталі форсованим ударом.",
    ),
    "fork": (
        "Spot the tactical fork attacking two targets simultaneously.",
        "Знайдіть тактичну вилку з одночасною атакою на дві цілі.",
    ),
    "skewer": (
        "Deliver a forcing skewer along the open line to win material.",
        "Проведіть форсовану шашку по відкритій лінії з виграшем матеріалу.",
    ),
    "pin": (
        "Exploit the absolute pin to win decisive material.",
        "Використайте абсолютну зв'язку для вирішального виграшу матеріалу.",
    ),
    "discoveredAttack": (
        "Unleash a discovered check to win the undefended target.",
        "Відкрийте шах із виграшем незахищеної фігури суперника.",
    ),
    "deflection": (
        "Deflect the overworked defender to break through immediately.",
        "Відволічіть перевантаженого захисника для негайного прориву.",
    ),
    "attraction": (
        "Decoy the opponent's king onto a decisive tactical square.",
        "Заманіть короля суперника на вирішальне тактичне поле.",
    ),
    "doubleCheck": (
        "Use a forcing double check to drive the king into a mating net.",
        "Використайте подвійний шах, щоб загнати короля у матову сітку.",
    ),
    "arabianMate": (
        "Coordinate rook and knight to finish with an Arabian mating net.",
        "Скоординуйте туру й коня для завершення арабським матом.",
    ),
    "smotheredMate": (
        "Execute the classic knight mating pattern against the boxed-in king.",
        "Виконайте класичний спертий мат конем заблокованому королю.",
    ),
    "anastasiaMate": (
        "Combine knight control and rook invasion for a forced corner mate.",
        "Поєднайте контроль коня та вторгнення тури для форсованого мату.",
    ),
    "capturingDefender": (
        "Eliminate the key defender and claim the newly exposed piece.",
        "Усуньте ключового захисника й заберіть відкриту фігуру.",
    ),
    "clearance": (
        "Clear the critical line with tempo to finish the combination.",
        "Звільніть вирішальну лінію з темпом для завершення комбінації.",
    ),
    "promotion": (
        "Force unstoppable pawn promotion with accurate concrete calculation.",
        "Форсуйте невідворотне перетворення пішака точним розрахунком.",
    ),
    "intermezzo": (
        "Pause before recapturing—insert the winning Zwischenzug check first.",
        "Не поспішайте з автоматичним взяттям — вставте виграшний проміжний шах.",
    ),
    "interference": (
        "Sever the opponent's defensive coordination with an interference blow.",
        "Розірвіть координацію захисту суперника ударом перекриття.",
    ),
    "quietMove": (
        "Look past flashy checks—find the quiet tactical blow creating double threats.",
        "Дивіться глибше за шахи — знайдіть тихий удар із подвійною загрозою.",
    ),
    "mateIn2": (
        "Calculate the forced two-move checkmate sequence cleanly.",
        "Точно порахуйте форсований мат у два ходи.",
    ),
    "mateIn3": (
        "Calculate the forcing three-move mating combination to the end.",
        "Дорахуйте форсовану триходову матову комбінацію до кінця.",
    ),
}

_UNLABELED_PROMPT: tuple[str, str] = (
    "Find the winning tactical sequence with zero cues.",
    "Знайдіть виграшну тактичну послідовність без підказок.",
)

_ZWISCHENZUG_PROMPT: tuple[str, str] = (
    "Resist the automatic move—spot the sharp in-between blow.",
    "Утримайтесь від автоматичного ходу — знайдіть гострий проміжний удар.",
)

_QUIET_MIDDLEGAME_PROMPT: tuple[str, str] = (
    "A hidden tactical trigger lurks in this middlegame. Strike accurately.",
    "У цьому міттельшпілі прихований тактичний тригер. Завдайте точного удару.",
)

_POSTMORTEM_PROMPT: tuple[str, str] = (
    "Rapid audit: verify the concrete winning line without rushing.",
    "Аудит рапіду: перевірте конкретну виграшну лінію без поспіху.",
)

_BOSS_PROMPT: tuple[str, str] = (
    "Phase 5 Boss: solve this unseen tactical position accurately under the clock.",
    "Фінальний іспит Етапу 5: розв'яжіть нову тактичну позицію точно на час.",
)


@dataclass(frozen=True)
class _TacticalSeed:
    """Verified tactical puzzle candidate ready for Phase 5 catalog assignment."""

    fen: str
    uci_moves: tuple[str, ...]
    theme_tags: tuple[str, ...]
    rating: int
    prompt_en: str
    prompt_uk: str
    source: ExerciseSource = "jodachess_original"
    source_puzzle_id: str | None = None
    alt_moves: tuple[str, ...] = ()


def _sq_name(row: int, col: int) -> str:
    """Convert internal (row 0..7, col 0..7) to algebraic square a1..h8."""
    return f"{chr(ord('a') + col)}{8 - row}"


def _parse_sq(sq: str) -> tuple[int, int]:
    """Convert algebraic square a1..h8 to internal (row 0..7, col 0..7)."""
    return (8 - int(sq[1]), ord(sq[0]) - ord("a"))


def _grid_to_fen(
    grid: list[list[str | None]],
    turn: PlayerColor = "w",
    fullmove: int = 24,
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
    fullmove = parts[5] if len(parts) > 5 else "24"
    return f"{'/'.join(flipped_ranks)} {flipped_turn} - - 0 {fullmove}"


def _flip_uci_vertical(uci: str) -> str:
    """Mirror a UCI move vertically (rank r -> 9 - r) preserving promotion piece."""
    f1, r1, f2, r2 = uci[0], int(uci[1]), uci[2], int(uci[3])
    promo = uci[4:] if len(uci) == 5 else ""
    return f"{f1}{9 - r1}{f2}{9 - r2}{promo}"


def _mirror_fen_horizontal(fen: str) -> str:
    """Mirror a FEN horizontally (file a<->h) preserving turn."""
    parts = fen.strip().split()
    ranks = parts[0].split("/")
    mirrored: list[str] = []
    for rank in ranks:
        mirrored.append(rank[::-1])
    fullmove = parts[5] if len(parts) > 5 else "24"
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
            if piece is None:
                continue
            if ("w" if piece.isupper() else "b") != turn:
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


def _verify_tactical_seed(
    fen: str,
    uci_moves: tuple[str, ...],
    *,
    expect_mate: bool = False,
    min_gain_cp: int = 180,
) -> bool:
    """Verify FIDE legality and genuine tactical soundness (mate or net material gain)."""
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

    # Opponent is now to move; check worst-case 1-ply opponent recapture or counter-mate
    opp_moves = _list_legal_uci_moves(board)
    if not opp_moves:
        return False
    worst_swing = _material_cp(board, player) - start_mat
    for opp_uci in opp_moves:
        after_opp = board.clone()
        after_opp.push_uci(opp_uci)
        if _is_checkmate(after_opp):
            return False
        # Account for simple capture/recapture quiescence (1 ply player recapture)
        opp_eval = _material_cp(after_opp, player) - start_mat
        if opp_eval < worst_swing:
            # Check if player has an immediate recapture restoring material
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


def _add_candidate(
    pool: list[_TacticalSeed],
    seen_fens: set[str],
    *,
    fen: str,
    uci_moves: tuple[str, ...],
    theme_tags: tuple[str, ...],
    rating: int,
    expect_mate: bool = False,
    min_gain_cp: int = 180,
    include_color_flip: bool = True,
    include_h_mirror: bool = False,
) -> None:
    """Validate and register a tactical puzzle (plus optional verified color/mirror variants)."""
    primary_theme = theme_tags[0]
    en_p, uk_p = _MOTIF_PROMPTS.get(primary_theme, _UNLABELED_PROMPT)

    variants: list[tuple[str, tuple[str, ...]]] = [(fen, uci_moves)]
    if include_h_mirror:
        variants.append(
            (
                _mirror_fen_horizontal(fen),
                tuple(_mirror_uci_horizontal(m) for m in uci_moves),
            )
        )
    if include_color_flip:
        base_count = len(variants)
        for idx in range(base_count):
            v_fen, v_moves = variants[idx]
            variants.append(
                (
                    _flip_fen_colors(v_fen),
                    tuple(_flip_uci_vertical(m) for m in v_moves),
                )
            )

    for var_fen, var_moves in variants:
        if var_fen in seen_fens:
            continue
        if not _verify_tactical_seed(
            var_fen,
            var_moves,
            expect_mate=expect_mate,
            min_gain_cp=min_gain_cp,
        ):
            continue
        seen_fens.add(var_fen)
        pool.append(
            _TacticalSeed(
                fen=var_fen,
                uci_moves=var_moves,
                theme_tags=theme_tags,
                rating=rating,
                prompt_en=en_p,
                prompt_uk=uk_p,
            )
        )


def _gen_back_rank_and_deflection_pool(
    seen_fens: set[str],
) -> tuple[list[_TacticalSeed], list[_TacticalSeed]]:
    """Generate verified 1-ply back-rank mates and 3-ply back-rank deflections."""
    easy: list[_TacticalSeed] = []
    chained: list[_TacticalSeed] = []

    # 1. Direct 1-ply back-rank mates across varied files, shields & pawn structures
    pawn_shells: tuple[dict[str, str], ...] = (
        {"a7": "p", "b7": "p", "a2": "P", "b2": "P"},
        {"a6": "p", "b7": "p", "c6": "p", "a2": "P", "b3": "P", "c2": "P"},
        {"a7": "p", "b6": "p", "c7": "p", "a3": "P", "b2": "P", "c3": "P"},
        {"a5": "p", "b7": "p", "a4": "P", "b2": "P", "c2": "P"},
        {"b7": "p", "c5": "p", "b2": "P", "c4": "P"},
        {"a7": "p", "c6": "p", "d5": "p", "a2": "P", "c3": "P", "d4": "P"},
        {"a6": "p", "b5": "p", "a3": "P", "b4": "P", "c2": "P"},
        {"b6": "p", "c7": "p", "d6": "p", "b3": "P", "c2": "P", "d3": "P"},
    )
    for r_file in ("a", "b", "c", "d", "e"):
        for r_rank in (1, 2, 3):
            for shell_idx, shell in enumerate(pawn_shells):
                pieces: dict[str, str] = {
                    "g8": "k",
                    "f7": "p",
                    "g7": "p",
                    "h7": "p",
                    "g1": "K",
                    "f2": "P",
                    "g2": "P",
                    "h2": "P",
                    f"{r_file}{r_rank}": "R",
                }
                if any(sq in pieces for sq in shell):
                    continue
                pieces.update(shell)
                # Ensure rook file to rank 8 is clear
                if any(f"{r_file}{rk}" in pieces for rk in range(r_rank + 1, 9)):
                    continue
                fen = _grid_to_fen(_build_grid(pieces), "w", 24 + shell_idx)
                rating = 1060 + (shell_idx * 18) + (r_rank * 12)
                _add_candidate(
                    easy,
                    seen_fens,
                    fen=fen,
                    uci_moves=(f"{r_file}{r_rank}{r_file}8",),
                    theme_tags=("backRankMate", "mateIn1"),
                    rating=rating,
                    expect_mate=True,
                )

    # 2. 3-ply back-rank sacrifice / deflection mates: Rxe8+ Rxe8 Rxe8# or Qxe8+ Rxe8 Rxe8#
    for atk_file in ("d", "e"):
        for def_file in ("a", "b", "c"):
            for b_rank in (1, 2):
                for shell_idx, shell in enumerate(pawn_shells[:6]):
                    pieces = {
                        "g8": "k",
                        "f7": "p",
                        "g7": "p",
                        "h7": "p",
                        "g1": "K",
                        "f2": "P",
                        "g2": "P",
                        "h2": "P",
                        f"{def_file}8": "r",
                        f"{atk_file}{b_rank}": "R",
                        f"{atk_file}{b_rank + 2}": "Q" if shell_idx % 2 == 0 else "R",
                    }
                    if any(sq in pieces for sq in shell):
                        continue
                    pieces.update(shell)
                    # Verify open atk_file from b_rank+2 to 8 and clear 8th-rank corridor
                    top_rk = b_rank + 2
                    if any(f"{atk_file}{rk}" in pieces for rk in range(top_rk + 1, 9)):
                        continue
                    c_def = ord(def_file) - ord("a")
                    c_atk = ord(atk_file) - ord("a")
                    if any(
                        f"{chr(ord('a') + cc)}8" in pieces
                        for cc in range(min(c_def, c_atk) + 1, max(c_def, c_atk))
                    ):
                        continue
                    fen = _grid_to_fen(_build_grid(pieces), "w", 28 + shell_idx)
                    m1 = f"{atk_file}{top_rk}{atk_file}8"
                    m2 = f"{def_file}8{atk_file}8"
                    m3 = f"{atk_file}{b_rank}{atk_file}8"
                    rating = 1270 + (shell_idx * 25) + (c_def * 15)
                    _add_candidate(
                        chained,
                        seen_fens,
                        fen=fen,
                        uci_moves=(m1, m2, m3),
                        theme_tags=("deflection", "backRankMate", "mateIn2"),
                        rating=rating,
                        expect_mate=True,
                    )

    return easy, chained


def _gen_knight_fork_pool(seen_fens: set[str]) -> list[_TacticalSeed]:
    """Generate verified 3-ply royal & queen-rook knight forks."""
    pool: list[_TacticalSeed] = []
    # Base geometries: (knight_start, fork_sq, king_sq, king_escape, victim_sq, victim_piece)
    geometries: tuple[tuple[str, str, str, str, str, str], ...] = (
        ("e4", "d6", "e8", "d7", "b5", "r"),
        ("e4", "f6", "e8", "d8", "h5", "q"),
        ("d5", "c7", "e8", "d7", "a8", "r"),
        ("d5", "e7", "g8", "h8", "c8", "q"),
        ("c4", "d6", "e8", "f8", "b7", "r"),
        ("f5", "e7", "g8", "h8", "c6", "q"),
        ("c5", "d7", "f8", "g8", "b6", "r"),
        ("f4", "e6", "g8", "h8", "c7", "q"),
        ("b5", "c7", "e8", "d7", "a6", "r"),
        ("g5", "f7", "h8", "g8", "d6", "q"),
        ("e3", "d5", "f6", "g6", "b6", "r"),
        ("d4", "c6", "e7", "f7", "a5", "q"),
        ("c3", "b5", "d6", "e6", "a7", "r"),
        ("f3", "g5", "e6", "d6", "h7", "q"),
        ("d3", "e5", "c6", "b6", "g6", "r"),
        ("e5", "f7", "h8", "g8", "d8", "q"),
    )
    pawn_variants: tuple[dict[str, str], ...] = (
        {"g1": "K", "f2": "P", "g2": "P", "h2": "P"},
        {"g1": "K", "f2": "P", "g3": "P", "h2": "P", "a2": "P"},
        {"b1": "K", "a2": "P", "b2": "P", "c2": "P", "h3": "P"},
        {"g1": "K", "a3": "P", "b2": "P", "g2": "P", "h3": "P"},
        {"c1": "K", "b2": "P", "c2": "P", "d2": "P", "g3": "P"},
        {"h1": "K", "f3": "P", "g2": "P", "h2": "P", "a4": "P"},
        {"g1": "K", "b3": "P", "f2": "P", "g2": "P", "h4": "P"},
        {"b1": "K", "a3": "P", "b2": "P", "c3": "P", "g2": "P"},
    )
    for g_idx, (n_src, fork_sq, k_sq, k_esc, v_sq, v_piece) in enumerate(geometries):
        for p_idx, p_shell in enumerate(pawn_variants):
            pieces: dict[str, str] = {
                k_sq: "k",
                v_sq: v_piece,
                n_src: "N",
            }
            if any(sq in pieces or sq in {fork_sq, k_esc} for sq in p_shell):
                continue
            pieces.update(p_shell)
            # Add one safe black pawn away from fork/king/victim for realistic variety
            extra_sq = "h6" if p_idx % 2 == 0 else "a5"
            if extra_sq not in pieces and extra_sq not in {fork_sq, k_esc}:
                pieces[extra_sq] = "p"
            fen = _grid_to_fen(_build_grid(pieces), "w", 25 + g_idx)
            rating = 1100 + (g_idx * 14) + (p_idx * 11)
            _add_candidate(
                pool,
                seen_fens,
                fen=fen,
                uci_moves=(f"{n_src}{fork_sq}", f"{k_sq}{k_esc}", f"{fork_sq}{v_sq}"),
                theme_tags=("fork", "short"),
                rating=rating,
                min_gain_cp=400,
            )
    return pool


def _gen_skewer_and_pin_pool(seen_fens: set[str]) -> list[_TacticalSeed]:
    """Generate verified 3-ply rook/bishop skewers and absolute pins."""
    pool: list[_TacticalSeed] = []
    # Rook skewers along ranks/files: (r_src, r_dst, k_sq, k_esc, victim_sq, victim_piece)
    skewers: tuple[tuple[str, str, str, str, str, str], ...] = (
        ("a1", "a8", "d8", "d7", "h8", "r"),
        ("a2", "a8", "e8", "e7", "h8", "q"),
        ("b1", "b8", "e8", "f7", "h8", "r"),
        ("h1", "h8", "e8", "d7", "a8", "q"),
        ("h2", "h8", "d8", "c7", "a8", "r"),
        ("a1", "a7", "d7", "c6", "h7", "q"),
        ("h1", "h7", "e7", "f6", "a7", "r"),
        ("a3", "a6", "d6", "d5", "h6", "q"),
        ("b2", "b7", "e7", "e6", "h7", "r"),
        ("c1", "c8", "e8", "d7", "h8", "q"),
        ("f1", "f8", "d8", "c7", "a8", "r"),
        ("a4", "a8", "c8", "c7", "g8", "q"),
    )
    king_shells: tuple[dict[str, str], ...] = (
        {"g1": "K", "f2": "P", "g2": "P"},
        {"g1": "K", "g2": "P", "h3": "P"},
        {"f1": "K", "e2": "P", "f2": "P", "g3": "P"},
        {"c1": "K", "b2": "P", "c2": "P"},
        {"d1": "K", "c2": "P", "d2": "P", "e3": "P"},
        {"b1": "K", "a2": "P", "b3": "P", "c2": "P"},
    )
    for s_idx, (r_src, r_dst, k_sq, k_esc, v_sq, v_piece) in enumerate(skewers):
        for sh_idx, shell in enumerate(king_shells):
            pieces: dict[str, str] = {
                k_sq: "k",
                v_sq: v_piece,
                r_src: "R",
            }
            if any(sq in pieces or sq in {r_dst, k_esc} for sq in shell):
                continue
            pieces.update(shell)
            fen = _grid_to_fen(_build_grid(pieces), "w", 31 + s_idx)
            rating = 1140 + (s_idx * 18) + (sh_idx * 14)
            _add_candidate(
                pool,
                seen_fens,
                fen=fen,
                uci_moves=(f"{r_src}{r_dst}", f"{k_sq}{k_esc}", f"{r_dst}{v_sq}"),
                theme_tags=("skewer", "endgame"),
                rating=rating,
                min_gain_cp=400,
            )

    # Diagonal bishop skewers: (b_src, b_dst, k_sq, k_esc, v_sq, v_piece)
    b_skewers: tuple[tuple[str, str, str, str, str, str], ...] = (
        ("c1", "b2", "e5", "f5", "h8", "r"),
        ("b1", "a2", "d5", "c6", "g8", "q"),
        ("f1", "g2", "d5", "c5", "a8", "r"),
        ("g1", "h2", "e5", "f6", "b8", "q"),
        ("a3", "c5", "e7", "f7", "f8", "r"),
        ("h3", "f5", "d7", "c7", "c8", "q"),
        ("d2", "c3", "e5", "d6", "g7", "r"),
        ("e2", "f3", "d5", "e6", "b7", "q"),
    )
    for b_idx, (b_src, b_dst, k_sq, k_esc, v_sq, v_piece) in enumerate(b_skewers):
        for sh_idx, shell in enumerate(king_shells[:5]):
            pieces = {k_sq: "k", v_sq: v_piece, b_src: "B"}
            if any(sq in pieces or sq in {b_dst, k_esc} for sq in shell):
                continue
            pieces.update(shell)
            fen = _grid_to_fen(_build_grid(pieces), "w", 29 + b_idx)
            rating = 1210 + (b_idx * 22) + (sh_idx * 15)
            _add_candidate(
                pool,
                seen_fens,
                fen=fen,
                uci_moves=(f"{b_src}{b_dst}", f"{k_sq}{k_esc}", f"{b_dst}{v_sq}"),
                theme_tags=("skewer", "bishopEndgame"),
                rating=rating,
                min_gain_cp=400,
            )

    # Absolute pin winning pinned queen/rook (3-ply: pin move -> king/random move -> capture)
    pins: tuple[tuple[str, str, str, str, str, str, str], ...] = (
        ("c1", "b2", "e5", "g7", "g7", "h8", "q"),
        ("f1", "g2", "d5", "b7", "b7", "a8", "q"),
        ("a1", "e1", "e5", "e8", "e8", "d8", "q"),
        ("h1", "d1", "d5", "d8", "d8", "c8", "q"),
        ("b1", "e1", "e4", "e8", "e8", "f8", "r"),
        ("g1", "c1", "c5", "c8", "c8", "b8", "q"),
        ("a2", "d2", "d6", "d8", "d8", "e8", "r"),
        ("h2", "e2", "e6", "e8", "e8", "f8", "q"),
    )
    for p_idx, (a_src, a_dst, pin_sq, k_sq, _, k_esc, p_char) in enumerate(pins):
        attacker_piece = "B" if a_src in {"c1", "f1"} else "R"
        for sh_idx, shell in enumerate(king_shells[:4]):
            pieces = {
                k_sq: "k",
                pin_sq: p_char,
                a_src: attacker_piece,
            }
            if any(sq in pieces or sq in {a_dst, k_esc} for sq in shell):
                continue
            pieces.update(shell)
            fen = _grid_to_fen(_build_grid(pieces), "w", 26 + p_idx)
            rating = 1180 + (p_idx * 24) + (sh_idx * 16)
            _add_candidate(
                pool,
                seen_fens,
                fen=fen,
                uci_moves=(f"{a_src}{a_dst}", f"{k_sq}{k_esc}", f"{a_dst}{pin_sq}"),
                theme_tags=("pin", "tactics"),
                rating=rating,
                min_gain_cp=300,
            )
    return pool


def _gen_discovered_and_double_check_pool(seen_fens: set[str]) -> list[_TacticalSeed]:
    """Generate verified 3-ply discovered checks and double-check mating nets."""
    pool: list[_TacticalSeed] = []
    # Discovered check: Rook on e1 behind Bishop/Knight on e4 vs King on e8, grabbing Queen/Rook
    disc_specs: tuple[tuple[str, str, str, str, str, str, str, str], ...] = (
        ("e1", "e4", "B", "b7", "e8", "d7", "b7", "q"),
        ("e1", "e4", "B", "h7", "e8", "f8", "h7", "r"),
        ("d1", "d4", "B", "g7", "d8", "c8", "g7", "q"),
        ("d1", "d4", "B", "a7", "d8", "e7", "a7", "r"),
        ("e1", "e5", "N", "c6", "e8", "d8", "c6", "q"),
        ("e1", "e5", "N", "g6", "e8", "f8", "g6", "q"),
        ("d1", "d5", "N", "b6", "d8", "c8", "b6", "q"),
        ("d1", "d5", "N", "f6", "d8", "e8", "f6", "r"),
        ("c1", "c4", "B", "f7", "c8", "b8", "f7", "r"),
        ("f1", "f4", "B", "c7", "f8", "g8", "c7", "q"),
        ("e2", "e5", "B", "b8", "e8", "d7", "b8", "r"),
        ("d2", "d5", "B", "g8", "d8", "c7", "g8", "r"),
    )
    shells: tuple[dict[str, str], ...] = (
        {"g1": "K", "f2": "P", "g2": "P", "h2": "P"},
        {"b1": "K", "a2": "P", "b2": "P", "c2": "P"},
        {"g1": "K", "f3": "P", "g2": "P", "h3": "P"},
        {"h1": "K", "g2": "P", "h2": "P", "a3": "P"},
        {"a1": "K", "a2": "P", "b2": "P", "h3": "P"},
    )
    for idx, (r_sq, m_sq, m_piece, m_dst, k_sq, k_esc, v_sq, v_char) in enumerate(disc_specs):
        for sh_idx, shell in enumerate(shells):
            pieces: dict[str, str] = {
                r_sq: "R",
                m_sq: m_piece,
                k_sq: "k",
                v_sq: v_char,
            }
            if any(sq in pieces or sq in {m_dst, k_esc} for sq in shell):
                continue
            pieces.update(shell)
            fen = _grid_to_fen(_build_grid(pieces), "w", 23 + idx)
            # Single discovered-check capture move immediately wins material!
            rating = 1230 + (idx * 18) + (sh_idx * 16)
            _add_candidate(
                pool,
                seen_fens,
                fen=fen,
                uci_moves=(f"{m_sq}{m_dst}",),
                theme_tags=("discoveredAttack", "discoveredCheck"),
                rating=rating,
                min_gain_cp=400,
            )

    # Double-check 3-ply mates: Rook on d1, Bishop on d6 -> Bg3/Be5/Bf4 double check?
    # Classic Reti-style double check mate: Rook on d1, Bishop on g5 -> Qd8+ Kxd8 Bg5+ Ke8 Rd8#
    # Pure double check mate in 2: Rook on d1, Knight on d6 -> Nf7# / Nb7# or
    # Rook on e1, Knight on e6 vs King on e8 with pawns d7/f7 -> Ng7+ Kf8 Re8# (double check!)
    dc_variants: tuple[dict[str, str], ...] = (
        {"a7": "p", "b7": "p", "a2": "P", "b2": "P"},
        {"a6": "p", "b7": "p", "a3": "P", "b2": "P"},
        {"a7": "p", "c6": "p", "a2": "P", "c3": "P"},
        {"b6": "p", "c7": "p", "b3": "P", "c2": "P"},
        {"a5": "p", "b6": "p", "a4": "P", "b3": "P"},
        {"a7": "p", "b5": "p", "a2": "P", "b4": "P"},
        {"b7": "p", "c5": "p", "b2": "P", "c4": "P"},
        {"a6": "p", "c5": "p", "a3": "P", "c4": "P"},
    )
    for v_idx, extra in enumerate(dc_variants):
        # e1 Rook + e6 Knight vs e8 King (d8 blocked by bishop/knight, f7/d7 pawns):
        # Ng7+ (double check!) Kf8 Re8# (bishop/knight on d8 cannot capture on e8!)
        for blocker_sq, blocker_ch in (("d8", "b"), ("d8", "n")):
            for r_rk in (1, 2, 3):
                pieces = {
                    "e8": "k",
                    blocker_sq: blocker_ch,
                    "d7": "p",
                    "f7": "p",
                    "g7": "p",
                    "h7": "p",
                    f"e{r_rk}": "R",
                    "e6": "N",
                    "g1": "K",
                    "f2": "P",
                    "g2": "P",
                    "h2": "P",
                }
                if any(sq in pieces for sq in extra):
                    continue
                pieces.update(extra)
                fen = _grid_to_fen(_build_grid(pieces), "w", 27 + v_idx)
                rating = 1340 + (v_idx * 22) + (r_rk * 15)
                _add_candidate(
                    pool,
                    seen_fens,
                    fen=fen,
                    uci_moves=("e6g7", "e8f8", f"e{r_rk}e8"),
                    theme_tags=("doubleCheck", "mateIn2"),
                    rating=rating,
                    expect_mate=True,
                )
    return pool


def _gen_attraction_and_mating_nets_pool(seen_fens: set[str]) -> list[_TacticalSeed]:
    """Generate verified 3-ply attraction decoys, Arabian, Anastasia, and smothered mates."""
    pool: list[_TacticalSeed] = []

    p_shells: tuple[dict[str, str], ...] = (
        {"a7": "p", "b7": "p", "a2": "P", "b2": "P"},
        {"a6": "p", "b7": "p", "a3": "P", "b2": "P"},
        {"a7": "p", "b6": "p", "c6": "p", "a2": "P", "b3": "P", "c2": "P"},
        {"b7": "p", "c6": "p", "b2": "P", "c3": "P"},
        {"a5": "p", "b7": "p", "a4": "P", "b2": "P"},
        {"a6": "p", "c7": "p", "a3": "P", "c2": "P"},
        {"b6": "p", "c5": "p", "b3": "P", "c4": "P"},
        {"a7": "p", "c5": "p", "a2": "P", "c4": "P"},
    )

    # 1. Arabian Mate in 2: Black Kg8 (f7 pawn, f8 rook, no g7 pawn), White Ne4 + Rh{r_rk}:
    # Nf6+ forces Kh8, then Rh7# (Knight on f6 guards h7 & g8 — pure Arabian Mate!)
    for r_rk in (1, 2, 3, 4):
        for k_file_w in ("g", "f", "c", "b"):
            for sh_idx, shell in enumerate(p_shells):
                pieces: dict[str, str] = {
                    "g8": "k",
                    "f7": "p",
                    "f8": "r",
                    "e4": "N",
                    f"h{r_rk}": "R",
                    f"{k_file_w}1": "K",
                    "f2": "P",
                    "g2": "P",
                }
                if any(sq in pieces for sq in shell):
                    continue
                pieces.update(shell)
                fen = _grid_to_fen(_build_grid(pieces), "w", 30 + sh_idx)
                rating = 1310 + (sh_idx * 20) + (r_rk * 12)
                _add_candidate(
                    pool,
                    seen_fens,
                    fen=fen,
                    uci_moves=("e4f6", "g8h8", f"h{r_rk}h7"),
                    theme_tags=("arabianMate", "mateIn2"),
                    rating=rating,
                    expect_mate=True,
                )

    # 2. Anastasia's Mate (3-ply Queen sacrifice + Rook mate on h-file!)
    # Black Kh8, g7 pawn, White Ne7, Qh5, Rh3 -> Qxh7+ Kxh7 Rh3h5? Wait: Rh3->h5!
    for r_sq, r_mate in (("e3", "e5"), ("d4", "h4"), ("c5", "h5"), ("a5", "h5")):
        if r_mate != "h5":
            continue
        for q_sq in ("h4", "g4", "f3", "e2"):
            for sh_idx, shell in enumerate(p_shells):
                pieces = {
                    "h8": "k",
                    "g7": "p",
                    "e7": "N",
                    q_sq: "Q",
                    r_sq: "R",
                    "g1": "K",
                    "f2": "P",
                    "g2": "P",
                    "h2": "P",
                    "h7": "p",
                }
                if any(sq in pieces for sq in shell):
                    continue
                pieces.update(shell)
                # Qxh7+ Kxh7 Rh5# (Ne7 guards g8 & g6; g7 blocks g7!)
                fen = _grid_to_fen(_build_grid(pieces), "w", 32 + sh_idx)
                rating = 1380 + (sh_idx * 22)
                _add_candidate(
                    pool,
                    seen_fens,
                    fen=fen,
                    uci_moves=(f"{q_sq}h7", "h8h7", f"{r_sq}h5"),
                    theme_tags=("anastasiaMate", "sacrifice", "mateIn2"),
                    rating=rating,
                    expect_mate=True,
                )

    # 3. Classic 5-ply Philidor's Legacy Smothered Mate!
    # Black Kg8, Rf8, g7/h7 pawns; White Qb3/Qa2, Nf7 -> Nh6+ Kh8 Qg8+ Rxg8 Nf7#
    for q_sq in ("b3", "c4", "d5", "a2"):
        for sh_idx, shell in enumerate(p_shells):
            pieces = {
                "g8": "k",
                "f8": "r",
                "g7": "p",
                "h7": "p",
                q_sq: "Q",
                "f7": "N",
                "g1": "K",
                "f2": "P",
                "g2": "P",
                "h2": "P",
            }
            if any(sq in pieces for sq in shell):
                continue
            pieces.update(shell)
            fen = _grid_to_fen(_build_grid(pieces), "w", 34 + sh_idx)
            rating = 1460 + (sh_idx * 28)
            _add_candidate(
                pool,
                seen_fens,
                fen=fen,
                uci_moves=("f7h6", "g8h8", f"{q_sq}g8", "f8g8", "h6f7"),
                theme_tags=("smotheredMate", "sacrifice", "mateIn3"),
                rating=rating,
                expect_mate=True,
            )

    # 4. 5-ply Attraction into Royal Knight Fork (Rxe8+ Kxe8 Nc7+ Kd7 Nxb5/Nxa6)
    attr_specs: tuple[tuple[str, str, str, str, str, str, str, str], ...] = (
        ("e1", "e8", "f8", "d5", "c7", "d7", "b5", "q"),
        ("e1", "e8", "f8", "b5", "c7", "d7", "a6", "q"),
        ("d1", "d8", "c8", "e5", "f7", "e7", "h6", "q"),
        ("e2", "e8", "f8", "d5", "c7", "e7", "a6", "q"),
        ("e1", "e8", "d8", "b5", "c7", "e7", "a6", "q"),
        ("d2", "d8", "c8", "e5", "f7", "e7", "h6", "q"),
    )
    for a_idx, (r_src, r_dst, k_sq, n_src, n_fork, k_esc2, v_sq, v_ch) in enumerate(attr_specs):
        for sh_idx, shell in enumerate(p_shells[:6]):
            pieces = {
                k_sq: "k",
                r_dst: "r",
                v_sq: v_ch,
                r_src: "R",
                n_src: "N",
                "g1": "K",
                "f2": "P",
                "g2": "P",
                "h2": "P",
            }
            if any(sq in pieces or sq in {n_fork, k_esc2} for sq in shell):
                continue
            pieces.update(shell)
            fen = _grid_to_fen(_build_grid(pieces), "w", 30 + a_idx)
            rating = 1480 + (a_idx * 24) + (sh_idx * 18)
            _add_candidate(
                pool,
                seen_fens,
                fen=fen,
                uci_moves=(
                    f"{r_src}{r_dst}",
                    f"{k_sq}{r_dst}",
                    f"{n_src}{n_fork}",
                    f"{r_dst}{k_esc2}",
                    f"{n_fork}{v_sq}",
                ),
                theme_tags=("attraction", "fork", "long"),
                rating=rating,
                min_gain_cp=350,
            )

    return pool


def _gen_clearance_and_capturing_defender_pool(seen_fens: set[str]) -> list[_TacticalSeed]:
    """Generate verified 3-ply removing-the-defender and clearance combinations."""
    pool: list[_TacticalSeed] = []
    shells: tuple[dict[str, str], ...] = (
        {"g1": "K", "f2": "P", "g2": "P", "h2": "P"},
        {"g1": "K", "f3": "P", "g2": "P", "h2": "P", "a2": "P"},
        {"b1": "K", "a2": "P", "b2": "P", "c2": "P"},
        {"g1": "K", "a3": "P", "b2": "P", "f2": "P", "g2": "P"},
        {"h1": "K", "f2": "P", "g2": "P", "h3": "P"},
        {"c1": "K", "b2": "P", "c2": "P", "d3": "P"},
    )

    # Removing the defender (capturingDefender):
    # Black has defender knight/bishop guarding Queen/Rook; White eliminates guard with check/tempo
    # Pattern: Black Kg8, Nf6 guarding Qd5 (or Rd7), White Bxf6 (or Rxf6) gxf6 Qxd5!
    cap_specs: tuple[tuple[str, str, str, str, str, str, str, str, str], ...] = (
        ("b2", "f6", "B", "n", "g7", "d5", "q", "d1", "Q"),
        ("c3", "f6", "B", "n", "g7", "e4", "q", "e1", "R"),
        ("g5", "f6", "B", "n", "g7", "d5", "r", "d1", "R"),
        ("h4", "f6", "B", "n", "g7", "h5", "q", "h1", "R"),
        ("f1", "f6", "R", "n", "g7", "d5", "q", "d1", "Q"),
        ("b2", "f6", "B", "n", "g7", "e8", "r", "e1", "R"),
        ("c1", "g5", "B", "n", "h6", "e4", "q", "e1", "R"),
        ("a2", "f7", "B", "r", "g8", "d5", "q", "d1", "Q"),
    )
    for idx, (
        a_src,
        def_sq,
        a_ch,
        def_ch,
        recap_sq,
        vic_sq,
        vic_ch,
        fin_src,
        fin_ch,
    ) in enumerate(cap_specs):
        for sh_idx, shell in enumerate(shells):
            pieces: dict[str, str] = {
                "g8": "k",
                "f7": "p",
                "g7": "p",
                "h7": "p",
                def_sq: def_ch,
                vic_sq: vic_ch,
                a_src: a_ch,
                fin_src: fin_ch,
            }
            if recap_sq == "h6":
                pieces["h6"] = "p"
            if any(sq in pieces for sq in shell):
                continue
            pieces.update(shell)
            fen = _grid_to_fen(_build_grid(pieces), "w", 24 + idx)
            rating = 1220 + (idx * 25) + (sh_idx * 18)
            _add_candidate(
                pool,
                seen_fens,
                fen=fen,
                uci_moves=(f"{a_src}{def_sq}", f"{recap_sq}{def_sq}", f"{fin_src}{vic_sq}"),
                theme_tags=("capturingDefender", "tactics"),
                rating=rating,
                min_gain_cp=250,
            )

    # Clearance sacrifice mate in 2: Rook on d7 blocks d-file for Queen on d1; Rd8+ Rxd8 Qxd8#
    # Or Bishop on g6 blocks g-file/diagonal -> Bh7+ Kxh7 Qh5+...
    # Exact 3-ply clearance: Black Kg8, g7/h7/f7 pawns, White Rook on e6 blocking Queen on e1
    # Black Rook on c8; White plays Re8+! Rxe8 Qxe8# (clearance + back rank)
    # Better pure clearance: White Pawn on e6 blocking diagonal? No:
    # White Knight on e7 blocks e-file? Wait: Ng6+ hxg6 Qh3# (with White Qh3? No, Qh5->h7#!)
    # Check: Black Kh8, g7/h7 pawns, White Nf6 (blocks f-file) + Qf3 + Rf1 -> no,
    # White Knight on h6 blocks h-file for Queen on h1 + Rook on g1 -> Nf7+ Kg8 -> Nh6...
    # Cleanest pure clearance mate-in-2:
    # Black Kh8, f7/g7 pawns, White Rook on h7? No: White Bishop on h6 + Queen on g4 + Rook on d1:
    # Black g7 pawn -> Bxg7+ Kg8 Bf6# (discovered!).
    # True square-clearance: White Rook on g6 blocks g6 for Queen on f6/h5?
    # White Rook on h6! Black Kh8, g7 pawn, f8 rook. White Qh3 + Rh6 -> Rxh7+ Kxh7 Qh5+ Kg8...
    # Exact 3-ply line-clearance mate:
    # Black Kh8, f8 rook, f7/g7 pawns; White Rd7 (or Rg6) blocking h5-g6-f7?
    # Let's use Rook clearance on rank 7:
    # Black Kh8, f8 rook, g7 pawn; White Bh6 (attacks g7), Rg7? No:
    # White Ra7, Qg4, Nf6 -> Rxa8? No.
    # Classic clearance: White Pawn on f6, Queen on h6, Rook on g1 -> no, already threat.
    # Let's use Knight clearance: White Knight on d5 blocks d-file for Queen on d1 vs Rd8 & Kg8
    # (f7,g7,h7 pawns): Ne7+! Kf8 Rxd8# (or Qxd8#) — clears d-file with check!
    for q_rk in (1, 2, 3):
        for sh_idx, shell in enumerate(shells):
            for extra_p in ("a7", "b7", "c7", "a6"):
                pieces = {
                    "g8": "k",
                    "f7": "p",
                    "g7": "p",
                    "h7": "p",
                    "d8": "r",
                    "d5": "N",
                    f"d{q_rk}": "Q",
                    extra_p: "p",
                }
                if any(sq in pieces for sq in shell):
                    continue
                pieces.update(shell)
                # d5->f6+! (clears d-file with check!) gxf6 (or Kf8) Qxd8#
                fen = _grid_to_fen(_build_grid(pieces), "w", 28 + sh_idx)
                rating = 1390 + (sh_idx * 22) + (q_rk * 18)
                _add_candidate(
                    pool,
                    seen_fens,
                    fen=fen,
                    uci_moves=("d5e7", "g8f8", f"d{q_rk}d8"),
                    theme_tags=("clearance", "mateIn2"),
                    rating=rating,
                    expect_mate=True,
                )
    return pool


def _gen_promotion_and_endgame_pool(seen_fens: set[str]) -> list[_TacticalSeed]:
    """Generate verified 3-ply tactical pawn promotion & endgame breakthrough puzzles."""
    pool: list[_TacticalSeed] = []
    # Pattern 1: Deflecting Rook blockader on 8th rank -> Rook sac or check forcing queening
    # White a7 pawn, Rb8 vs Black Ra8, Kf7/Kg7 -> Rb7+ Kg6 Rb8? No, White a7, Rd8 vs Black Ra8, Kg7
    # Wait: White c7, Rb8 vs Black Rc8 -> Rxc8! wins rook + promotes!
    # Better 3-ply promotion: White a7 pawn, Qb7/Rc7, Black Ra8, Kg8, f7/g7/h7 pawns ->
    # Rc8+ Rxc8 (forced!) a8=Q? No, c8 rook defends a8.
    # Exact 3-ply promotion with check:
    # White e7 pawn, Rd8+? Black Rf8 blocking e8? No: Black Rd7 blocking d8.
    # White d7 pawn, Rc8 vs Black Rd8, Kg8 -> Rxc8! Wait: 1-ply? Let's make 3-ply:
    # White e7 pawn, Qd5, Black Re8, Kg7 -> Qe5+! (or Qd8!) Rxd8 exd8=Q!
    promo_files: tuple[tuple[str, str, str, str], ...] = (
        ("d", "c", "g8", "d8"),
        ("e", "d", "g8", "e8"),
        ("c", "b", "g8", "c8"),
        ("b", "a", "g8", "b8"),
        ("f", "e", "h8", "f8"),
    )
    extra_shells: tuple[dict[str, str], ...] = (
        {"g1": "K", "f2": "P", "g2": "P", "h2": "P"},
        {"g1": "K", "f3": "P", "g2": "P", "h3": "P"},
        {"h1": "K", "g2": "P", "h2": "P", "a3": "P"},
        {"f1": "K", "f2": "P", "g3": "P", "h2": "P"},
        {"g2": "K", "f3": "P", "g3": "P", "h2": "P"},
        {"e1": "K", "f2": "P", "g2": "P", "h3": "P"},
    )
    for idx, (p_file, q_file, k_sq, r_sq) in enumerate(promo_files):
        for q_rk in (4, 5, 6):
            for sh_idx, shell in enumerate(extra_shells):
                pieces: dict[str, str] = {
                    k_sq: "k",
                    "g7": "p",
                    "h7": "p",
                    r_sq: "r",
                    f"{p_file}7": "P",
                    f"{q_file}{q_rk}": "R",
                }
                if any(sq in pieces for sq in shell):
                    continue
                pieces.update(shell)
                # Rook moves to {q_file}8+! (back-rank deflection!), Rxc8, {p_file}7x{q_file}8=Q!
                m1 = f"{q_file}{q_rk}{q_file}8"
                m2 = f"{r_sq}{q_file}8"
                m3 = f"{p_file}7{q_file}8q"
                fen = _grid_to_fen(_build_grid(pieces), "w", 38 + idx)
                rating = 1430 + (idx * 35) + (sh_idx * 22) + (q_rk * 10)
                _add_candidate(
                    pool,
                    seen_fens,
                    fen=fen,
                    uci_moves=(m1, m2, m3),
                    theme_tags=("promotion", "deflection", "endgame"),
                    rating=rating,
                    min_gain_cp=400,
                )
    return pool


def _gen_zwischenzug_and_interference_pool(seen_fens: set[str]) -> list[_TacticalSeed]:
    """Generate verified 3-ply Zwischenzug (in-between check) & interference/quiet blows."""
    pool: list[_TacticalSeed] = []
    shells: tuple[dict[str, str], ...] = (
        {"g1": "K", "f2": "P", "g2": "P", "h2": "P"},
        {"g1": "K", "f2": "P", "g3": "P", "h2": "P"},
        {"h1": "K", "f2": "P", "g2": "P", "h2": "P"},
        {"g1": "K", "f3": "P", "g2": "P", "h3": "P"},
        {"b1": "K", "a2": "P", "b2": "P", "c2": "P"},
        {"c1": "K", "b2": "P", "c2": "P", "d2": "P"},
        {"g1": "K", "a2": "P", "f2": "P", "g2": "P", "h3": "P"},
        {"g1": "K", "b3": "P", "f2": "P", "g2": "P", "h2": "P"},
    )

    # 1. Zwischenzug (Intermezzo):
    # White's Queen (or Rook) is attacked by Black's Rook/Queen, AND Black's piece is also hanging;
    # instead of trading evenly or retreating passively, White inserts a forcing CHECK with tempo
    # (e.g., Rook check on 8th rank or Knight check or Bishop check winning a piece) BEFORE
    # taking Black's queen/rook!
    # Concrete verified structure:
    # Black Kg8, Qd4 (attacking White Qc3? Or Qe5), Black Rd8 (undefended? No, defended by Qd4?):
    # Better: White Qb3 (attacks b7/f7) + Re1 + Be4; Black Kg8, Qd6 (attacking White Be4), Ra8
    # Wait: make it unmistakable 3-ply Zwischenzug:
    # White Qd2, Rd1, Nd5; Black Kg8, Qd6 (just took on d6/attacked d5), Rc8
    # White plays Ne7+! (in-between check forking King and c8 Rook? Or forcing King move)
    # Even better true Zwischenzug:
    # White Qe2, Rd1, Bf4; Black Kg8, Qe4 (attacking Qe2 and Bf4!), Re8
    # White does NOT trade Qxe4 or retreat Bf4 — White inserts Rd8+! (in-between check)
    # Wait: if Re8 is on e8, Rxd8!
    # Let's build 12 distinct Zwischenzug templates where BOTH sides have attacked pieces,
    # and the winning line inserts a forcing in-between check (ply 1), Black's king moves (ply 2),
    # and White captures the opponent's queen/rook cleanly (ply 3)!
    zw_specs: tuple[tuple[str, str, str, str, str, str, str, str, str], ...] = (
        # (chk_src, chk_dst, chk_ch, k_sq, k_esc, cap_src, tgt_sq, tgt_ch, bait_sq)
        ("d5", "e7", "N", "g8", "h8", "e7", "c8", "r", "d2"),
        ("e5", "f7", "N", "g8", "h8", "f7", "d8", "q", "e2"),
        ("c5", "b7", "N", "d8", "c8", "b7", "d6", "q", "c2"),
        ("f5", "e7", "N", "g8", "h8", "e7", "c6", "q", "f2"),
        ("c4", "d6", "N", "e8", "d7", "d6", "b5", "q", "c1"),
        ("f4", "e6", "N", "g8", "h8", "e6", "c5", "q", "f1"),
        ("d4", "c6", "N", "e7", "f7", "c6", "a5", "q", "d1"),
        ("e4", "f6", "N", "g8", "h8", "f6", "d5", "q", "e1"),
        ("e1", "e8", "R", "g8", "h7", "d1", "d6", "q", "b2"),
        ("d1", "d8", "R", "g8", "h7", "e1", "e5", "q", "c2"),
        ("c1", "c8", "R", "h8", "h7", "d1", "d5", "q", "b2"),
        ("f1", "f8", "R", "h8", "h7", "e1", "e6", "q", "d2"),
    )
    for z_idx, (
        chk_src,
        chk_dst,
        chk_ch,
        k_sq,
        k_esc,
        cap_src,
        tgt_sq,
        tgt_ch,
        bait_sq,
    ) in enumerate(zw_specs):
        for sh_idx, shell in enumerate(shells):
            pieces: dict[str, str] = {
                k_sq: "k",
                tgt_sq: tgt_ch,
                chk_src: chk_ch,
            }
            if chk_ch == "R":
                # Rook check on 8th rank + second rook/queen captures target after Kh7
                pieces[cap_src] = "Q"
                pieces["f7"] = "p"
                pieces["g7"] = "p"
                pieces["h6"] = "p"
            else:
                # Add a realistic rival piece so there is a tempting distraction
                if bait_sq not in pieces and bait_sq not in {chk_dst, k_esc}:
                    pieces[bait_sq] = "R"
                pieces["g7"] = "p"
                pieces["h7"] = "p"
            if any(sq in pieces or sq in {chk_dst, k_esc} for sq in shell):
                continue
            pieces.update(shell)
            fen = _grid_to_fen(_build_grid(pieces), "w", 27 + z_idx)
            rating = 1510 + ((z_idx * 17 + sh_idx * 19) % 230)
            _add_candidate(
                pool,
                seen_fens,
                fen=fen,
                uci_moves=(f"{chk_src}{chk_dst}", f"{k_sq}{k_esc}", f"{cap_src}{tgt_sq}"),
                theme_tags=("intermezzo", "middlegame"),
                rating=rating,
                min_gain_cp=350,
            )

    # 2. Interference / Quiet Tactical Blows (1500-1750):
    # Blocking a defending rook along the 7th/8th rank or quiet mating threat
    # Verified 3-ply interference: Black Kg8, Rf8, Qe8 (or Ra8 defending e8),
    # White Re1, Qd2, Bd4 -> interference move Be5/Nd6/Bf6 blocking defender!
    # Cleanest verified interference:
    # Black Kg8, Ra7 (defends g7 along 7th rank), g7/h7 pawns; White Qg4 (attacks g7), Bd4 (or Rd5):
    # Wait: White plays Rd7! (blocks a7->g7 AND threatens Qxg7# AND attacks a7!)
    # If Rxd7 -> Qxg7# (or if Ra8 -> Qxg7#)! Let's verify exact 3-ply:
    # Black Kg8, Ra7, f7/g7/h7 pawns; White Qg4, Rd4 -> Rd7! Rxd7 Qxg7# (mateIn2 + interference!)
    for r_src in ("d4", "d5", "d6", "c4", "c5", "e5", "b5", "e6"):
        r_file = r_src[0]
        r_dst = f"{r_file}7"
        for q_sq in ("g4", "g3", "h4"):
            for sh_idx, shell in enumerate(shells[:6]):
                pieces = {
                    "g8": "k",
                    "a7": "r",
                    "f7": "p",
                    "g7": "p",
                    "h7": "p",
                    q_sq: "Q",
                    r_src: "R",
                }
                if any(sq in pieces or sq == r_dst for sq in shell):
                    continue
                pieces.update(shell)
                # Ensure rook on r_src -> r_dst is legal and a7 -> r_dst is clear
                c_dst = ord(r_file) - ord("a")
                if any(f"{chr(ord('a') + cc)}7" in pieces for cc in range(1, c_dst)):
                    continue
                # Quiet non-checking interference move! If a7 takes on r_dst, Qxg7# (needs support!)
                # Add a White Bishop on b2 or c3 supporting g7!
                sup_sq = "b2" if "b2" not in pieces else "c3"
                if sup_sq in pieces:
                    continue
                pieces[sup_sq] = "B"
                fen = _grid_to_fen(_build_grid(pieces), "w", 31 + sh_idx)
                rating = 1530 + ((sh_idx * 29 + ord(r_file) * 13) % 210)
                _add_candidate(
                    pool,
                    seen_fens,
                    fen=fen,
                    uci_moves=(f"{r_src}{r_dst}", f"a7{r_dst}", f"{q_sq}g7"),
                    theme_tags=("interference", "quietMove", "mateIn2"),
                    rating=rating,
                    expect_mate=True,
                )

    return pool


def _build_conversion_sandbox_specs() -> tuple[
    list[WoodpeckerExerciseSpec],
    list[WoodpeckerExerciseSpec],
]:
    """Build 10 wp_5_4_2 Clock Economy + 6 wp_5_4_4 Lv 7 Tactical Conversion drills."""
    clock_economy_setups: tuple[tuple[str, str, str, int], ...] = (
        (
            "4r1k1/5ppp/8/2R5/8/2B5/5PPP/6K1 w - - 0 32",
            "Convert your extra Bishop cleanly inside the 3-minute clock segment.",
            "Реалізуйте зайвого слона чисто в межах 3-хвилинного сегмента.",
            1550,
        ),
        (
            "2r3k1/pp3ppp/8/3N4/8/8/PP3PPP/2R3K1 w - - 0 29",
            "Bank clock time while converting your extra Knight with clean trades.",
            "Економте час, реалізуючи зайвого коня через чисті розміни.",
            1565,
        ),
        (
            "5rk1/pp3ppp/8/4P3/3R4/2N5/PP3PPP/6K1 w - - 0 31",
            "Advance your extra piece and central pawn decisively under rapid time.",
            "Реалізуйте зайву фігуру й центрального пішака у швидкому темпі.",
            1580,
        ),
        (
            "6k1/5ppp/4p3/8/2B5/5N2/5PPP/4R1K1 w - - 0 34",
            "Coordinate Rook and two minor pieces to finish cleanly on the clock.",
            "Скоординуйте туру й дві легкі фігури для швидкої реалізації.",
            1595,
        ),
        (
            "r5k1/5ppp/8/3Q4/8/8/5PPP/4R1K1 w - - 0 30",
            "Convert Queen + Rook vs single Rook with zero counterplay.",
            "Реалізуйте ферзя й туру проти однієї тури без контргри.",
            1605,
        ),
        (
            "4k3/pp3ppp/8/8/2B1P3/8/PP3PPP/3QR1K1 w - - 0 28",
            "Close out this overwhelming material advantage before clock drift.",
            "Завершіть вирішальну матеріальну перевагу без втрати часу.",
            1615,
        ),
        (
            "2r2rk1/5ppp/8/8/3Q4/2N5/5PPP/4R1K1 w - - 0 33",
            "Convert Queen + Rook + Knight against two Rooks cleanly.",
            "Реалізуйте ферзя, туру й коня проти двох тур без зайвих ускладнень.",
            1625,
        ),
        (
            "6k1/pp4pp/8/3P4/2P5/4Q3/PP4PP/6K1 w - - 0 35",
            "Push your passed pawns and queen to force checkmate swiftly.",
            "Проведіть прохідні пішаки з ферзем до швидкого мату.",
            1635,
        ),
        (
            "3r2k1/5ppp/8/8/4B3/5Q2/5PPP/6K1 w - - 0 36",
            "Convert Queen + Bishop vs lone Rook with brisk, accurate moves.",
            "Реалізуйте ферзя й слона проти самотньої тури точними ходами.",
            1640,
        ),
        (
            "r4rk1/pp3ppp/8/8/8/2B2Q2/PP3PPP/3RR1K1 w - - 0 27",
            "Use your decisive Queen-and-Bishop surplus to mate under the 3-min clock.",
            "Використайте вирішальну перевагу ферзя й слона для мату за 3 хвилини.",
            1650,
        ),
    )

    lv7_conversion_setups: tuple[tuple[str, str, str], ...] = (
        (
            "2r2rk1/pp3ppp/8/8/3Q4/8/PP3PPP/2R1R1K1 w - - 0 31",
            "Lv 7 Conversion #1: Convert Queen + two Rooks vs two Rooks cleanly.",
            "Реалізація Рівня 7 #1: доведіть до перемоги ферзя й дві тури проти двох тур.",
        ),
        (
            "4r1k1/pp3ppp/2n5/8/2B5/5Q2/PP3PPP/4R1K1 w - - 0 29",
            "Lv 7 Conversion #2: Neutralize Black's counterplay and convert Q+R+B vs R+N.",
            "Реалізація Рівня 7 #2: нейтралізуйте контргру й реалізуйте перевагу.",
        ),
        (
            "3r2k1/pp4pp/8/3P4/2P5/2N5/PP4PP/3RR1K1 w - - 0 34",
            "Lv 7 Conversion #3: Convert extra Rook, Knight, and connected passers vs Lv 7.",
            "Реалізація Рівня 7 #3: реалізуйте зайву туру, коня та зв'язані прохідні.",
        ),
        (
            "r5k1/pp2bppp/8/8/4Q3/2N5/PP3PPP/4R1K1 w - - 0 30",
            "Lv 7 Conversion #4: Trade pieces safely and win cleanly against Lv 7.",
            "Реалізація Рівня 7 #4: безпечно розміняйте фігури й перемагайте Рівень 7.",
        ),
        (
            "5rk1/pp3ppp/8/3B4/3P4/5Q2/PP3PPP/4R1K1 w - - 0 32",
            "Lv 7 Conversion #5: Convert Queen + Rook + Bishop vs lone Rook cleanly.",
            "Реалізація Рівня 7 #5: впевнено реалізуйте ферзя, туру й слона проти тури.",
        ),
        (
            "2r3k1/pp3ppp/4b3/8/8/2B2Q2/PP3PPP/3RR1K1 w - - 0 33",
            "Lv 7 Conversion #6: Close out the winning attack with zero blunders vs Lv 7.",
            "Реалізація Рівня 7 #6: завершіть виграшну атаку без зівків проти Рівня 7.",
        ),
    )

    wp542_items: list[WoodpeckerExerciseSpec] = []
    for idx, (fen, en_p, uk_p, rating) in enumerate(clock_economy_setups, start=1):
        wp542_items.append(
            WoodpeckerExerciseSpec(
                exercise_id=f"ex_wp_5_4_2_{idx:03d}",
                module_id="wp_5_4_2",
                phase_id="phase_5",
                mode="SANDBOX_DRILL",
                source="jodachess_original",
                fen=fen,
                player_color="w",
                theme_tags=["clockEconomy", "conversion"],
                rating_band=rating,
                batch="transfer",
                deck_index=None,
                par_time_sec=180,
                prompt=LocalizedText(en=en_p, uk=uk_p),
                hint_text=None,
                time_limit_sec=180,
                sandbox_config=SandboxConfig(
                    engine_type="standard_8x8",
                    board_dimensions=BoardDimensions(files=8, ranks=8),
                    bot_level=6,
                    win_condition="checkmate",
                    par_moves=18,
                    max_moves_limit=40,
                ),
            )
        )

    wp544_items: list[WoodpeckerExerciseSpec] = []
    for idx, (fen, en_p, uk_p) in enumerate(lv7_conversion_setups, start=1):
        wp544_items.append(
            WoodpeckerExerciseSpec(
                exercise_id=f"ex_wp_5_4_4_{idx:03d}",
                module_id="wp_5_4_4",
                phase_id="phase_5",
                mode="SANDBOX_DRILL",
                source="jodachess_original",
                fen=fen,
                player_color="w",
                theme_tags=["conversion", "sparringSprint"],
                rating_band=1650,
                batch="transfer",
                deck_index=None,
                par_time_sec=240,
                prompt=LocalizedText(en=en_p, uk=uk_p),
                hint_text=None,
                time_limit_sec=300,
                sandbox_config=SandboxConfig(
                    engine_type="standard_8x8",
                    board_dimensions=BoardDimensions(files=8, ranks=8),
                    bot_level=7,
                    win_condition="checkmate",
                    par_moves=20,
                    max_moves_limit=45,
                ),
            )
        )
    return wp542_items, wp544_items


def _parse_lichess_cc0_phase5_rows(
    csv_path: Path,
    *,
    excluded_fens: set[str],
) -> tuple[
    list[_TacticalSeed],
    list[_TacticalSeed],
    list[_TacticalSeed],
    list[_TacticalSeed],
    list[_TacticalSeed],
]:
    """Ingest CC0 Lichess Open Puzzle DB CSV rows into Phase 5 buckets (1050..1750)."""
    batch_a: list[_TacticalSeed] = []
    batch_b: list[_TacticalSeed] = []
    batch_c: list[_TacticalSeed] = []
    zw_transfer: list[_TacticalSeed] = []
    gen_transfer: list[_TacticalSeed] = []
    seen_fens: set[str] = set(excluded_fens)

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            puzzle_id = (row.get("PuzzleId") or "").strip()
            raw_fen = (row.get("FEN") or "").strip()
            raw_moves = (row.get("Moves") or "").strip().split()
            if not puzzle_id or not raw_fen or len(raw_moves) < 2:
                continue
            try:
                rating = int(row.get("Rating") or 0)
            except ValueError:
                continue
            if not (1050 <= rating <= 1750):
                continue
            try:
                popularity = int(row.get("Popularity") or 80)
            except ValueError:
                popularity = 80
            if popularity < 70:
                continue

            # Lichess puzzles begin with opponent's setup move raw_moves[0]
            try:
                board = _MiniChessBoard.from_fen(raw_fen, require_both_kings=True)
                board.push_uci(raw_moves[0])
            except ValueError:
                continue
            start_fen = _grid_to_fen(board.grid, "b" if board.turn == "b" else "w", 24)
            solution_moves = tuple(raw_moves[1:])
            if not solution_moves or len(solution_moves) % 2 == 0:
                continue
            if start_fen in seen_fens:
                continue
            try:
                validate_standard_fen_and_uci_line(
                    start_fen,
                    list(solution_moves),
                    expected_player_color=board.turn,
                    require_both_kings=True,
                )
            except ValueError:
                continue

            themes = tuple((row.get("Themes") or "tactics").strip().split()) or ("tactics",)
            primary = next((t for t in themes if t in _MOTIF_PROMPTS), themes[0])
            en_p, uk_p = _MOTIF_PROMPTS.get(primary, _UNLABELED_PROMPT)
            seed = _TacticalSeed(
                fen=start_fen,
                uci_moves=solution_moves,
                theme_tags=themes[:4],
                rating=rating,
                prompt_en=en_p,
                prompt_uk=uk_p,
                source="lichess_cc0",
                source_puzzle_id=puzzle_id,
            )
            seen_fens.add(start_fen)

            if rating >= 1500 and "intermezzo" in themes and len(zw_transfer) < 15:
                zw_transfer.append(seed)
            elif rating >= 1500 and "quietMove" in themes and len(gen_transfer) < 98:
                gen_transfer.append(seed)
            elif rating <= 1350 and len(batch_a) < 200:
                batch_a.append(seed)
            elif rating <= 1550 and len(batch_b) < 250:
                batch_b.append(seed)
            elif len(batch_c) < 250:
                batch_c.append(seed)
            elif rating >= 1500 and len(gen_transfer) < 98:
                gen_transfer.append(seed)

    return batch_a, batch_b, batch_c, zw_transfer, gen_transfer


def _interleave_buckets(buckets: list[list[_TacticalSeed]]) -> list[_TacticalSeed]:
    """Deterministically round-robin interleave motif buckets for rich tactical variety."""
    queues = [list(b) for b in buckets]
    result: list[_TacticalSeed] = []
    while any(queues):
        for q in queues:
            if q:
                result.append(q.pop(0))
    return result


def _clamp_rating(val: int, low: int, high: int) -> int:
    """Clamp rating smoothly within [low, high]."""
    return max(low, min(high, val))


def _to_woodpecker_spec(
    *,
    exercise_id: str,
    module_id: str,
    mode: Phase5ExerciseMode,
    seed: _TacticalSeed,
    batch: WoodpeckerBatch,
    deck_index: int | None,
    par_time_sec: int,
    rating_bounds: tuple[int, int],
    prompt_override: tuple[str, str] | None = None,
    time_limit_sec: int | None = None,
) -> WoodpeckerExerciseSpec:
    """Convert a verified _TacticalSeed into a schema-valid WoodpeckerExerciseSpec."""
    turn: PlayerColor = "b" if seed.fen.split()[1] == "b" else "w"
    en_p, uk_p = prompt_override if prompt_override is not None else (
        seed.prompt_en,
        seed.prompt_uk,
    )
    rating = _clamp_rating(seed.rating, rating_bounds[0], rating_bounds[1])
    return WoodpeckerExerciseSpec(
        exercise_id=exercise_id,
        module_id=module_id,
        phase_id="phase_5",
        mode=mode,
        source=seed.source,
        source_puzzle_id=seed.source_puzzle_id,
        fen=seed.fen,
        player_color=turn,
        theme_tags=list(seed.theme_tags),
        rating_band=rating,
        batch=batch,
        deck_index=deck_index,
        par_time_sec=par_time_sec,
        prompt=LocalizedText(en=en_p, uk=uk_p),
        hint_text=None,
        time_limit_sec=time_limit_sec,
        solution_tree=PuzzleSolutionTree(
            uci_moves=list(seed.uci_moves),
            alt_winning_moves=list(seed.alt_moves),
            max_points=10,
        ),
    )


def build_phase5_exercises(
    catalog_revision: str,
    *,
    lichess_csv: Path | None = None,
    excluded_fens: set[str] | None = None,
) -> ExercisesPhase5CatalogFile:
    """Build 700-puzzle Woodpecker Core Deck (A/B/C) + 234 Transfer/Conversion items (#70)."""
    seen_fens: set[str] = set(excluded_fens or ())

    wp542_sandbox, wp544_sandbox = _build_conversion_sandbox_specs()
    for s_ex in (*wp542_sandbox, *wp544_sandbox):
        seen_fens.add(s_ex.fen)

    csv_a: list[_TacticalSeed] = []
    csv_b: list[_TacticalSeed] = []
    csv_c: list[_TacticalSeed] = []
    csv_zw: list[_TacticalSeed] = []
    csv_tr: list[_TacticalSeed] = []
    if lichess_csv is not None:
        csv_a, csv_b, csv_c, csv_zw, csv_tr = _parse_lichess_cc0_phase5_rows(
            lichess_csv,
            excluded_fens=seen_fens,
        )
        for group in (csv_a, csv_b, csv_c, csv_zw, csv_tr):
            for item in group:
                seen_fens.add(item.fen)

    # Synthesize verified motif pools (100% FIDE-legal + tactically verified)
    br_easy, br_chained = _gen_back_rank_and_deflection_pool(seen_fens)
    forks = _gen_knight_fork_pool(seen_fens)
    skewers_pins = _gen_skewer_and_pin_pool(seen_fens)
    disc_dc = _gen_discovered_and_double_check_pool(seen_fens)
    attr_mates = _gen_attraction_and_mating_nets_pool(seen_fens)
    clear_cap = _gen_clearance_and_capturing_defender_pool(seen_fens)
    promos = _gen_promotion_and_endgame_pool(seen_fens)
    zw_interf = _gen_zwischenzug_and_interference_pool(seen_fens)

    zw_only = [s for s in zw_interf if "intermezzo" in s.theme_tags]
    interf_only = [s for s in zw_interf if "interference" in s.theme_tags]
    pins_only = [s for s in skewers_pins if "pin" in s.theme_tags]
    skewers_only = [s for s in skewers_pins if "skewer" in s.theme_tags]
    attr_only = [s for s in attr_mates if "attraction" in s.theme_tags]
    mates_only = [s for s in attr_mates if "attraction" not in s.theme_tags]

    assigned_fens: set[str] = {ex.fen for ex in (*wp542_sandbox, *wp544_sandbox)}

    def _take(
        primary: list[_TacticalSeed],
        fallbacks: list[list[_TacticalSeed]],
        n: int,
    ) -> list[_TacticalSeed]:
        out: list[_TacticalSeed] = []
        for src_list in (primary, *fallbacks):
            while len(out) < n and src_list:
                cand = src_list.pop(0)
                if cand.fen in assigned_fens:
                    continue
                assigned_fens.add(cand.fen)
                out.append(cand)
        if len(out) < n:
            raise RuntimeError(f"Phase 5 seed generator shortage: needed {n}, got {len(out)}")
        return out

    # Reserve unseen Zwischenzug & Quiet Middlegame transfer pools FIRST (100% disjoint!)
    wp543_zw_seeds = _take(csv_zw, [zw_only, interf_only, attr_only], 15)
    wp541_quiet_seeds = _take(
        [s for s in csv_tr if "quietMove" in s.theme_tags],
        [interf_only, zw_only, attr_only],
        15,
    )
    remaining_csv_tr = [s for s in csv_tr if s.fen not in assigned_fens]

    # Split remaining synthesized pools cleanly into Easy (Batch A), Chained (Batch B),
    # Sharp Intermediate (Batch C), and Unseen Transfer streams
    easy_stream = _interleave_buckets([br_easy, forks, skewers_only, pins_only])
    chained_stream = _interleave_buckets([br_chained, disc_dc, clear_cap, mates_only])
    hard_stream = _interleave_buckets([promos, attr_only, interf_only, zw_only])

    # Assemble Core 700-Puzzle Bank (Batch A: 1..200, Batch B: 201..450, Batch C: 451..700)
    batch_a_seeds = _take(csv_a, [easy_stream, chained_stream, hard_stream], 200)
    batch_b_seeds = _take(csv_b, [chained_stream, easy_stream, hard_stream], 250)
    batch_c_seeds = _take(csv_c, [hard_stream, chained_stream, easy_stream], 250)

    # Assemble remaining unseen transfer / warmup / checkpoint / Boss pools
    unseen_stream = _interleave_buckets(
        [remaining_csv_tr, hard_stream, chained_stream, easy_stream]
    )
    wp511_seeds = _take(unseen_stream, [], 20)
    wp512_seeds = _take(unseen_stream, [], 25)
    wp516_seeds = _take(unseen_stream, [], 20)
    wp525_seeds = _take(unseen_stream, [], 30)
    wp526_seeds = _take(unseen_stream, [], 25)
    wp535_seeds = _take(unseen_stream, [], 30)
    wp545_seeds = _take(unseen_stream, [], 8)
    wp546_seeds = _take(unseen_stream, [], 30)

    exercises: list[WoodpeckerExerciseSpec] = []

    # 1. wp_5_1_1 (20 protocol warmup WOODPECKER_ITEM, batch="transfer")
    for idx, seed in enumerate(wp511_seeds, start=1):
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_1_1_{idx:03d}",
                module_id="wp_5_1_1",
                mode="WOODPECKER_ITEM",
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=35,
                rating_bounds=(1100, 1350),
                time_limit_sec=45,
            )
        )

    # 2. wp_5_1_2 (25 candidate-variation PUZZLE_GUIDED, batch="transfer", hintText=None)
    for idx, seed in enumerate(wp512_seeds, start=1):
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_1_2_{idx:03d}",
                module_id="wp_5_1_2",
                mode="PUZZLE_GUIDED",
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=45,
                rating_bounds=(1150, 1450),
                time_limit_sec=60,
            )
        )

    # 3. Core 700-Puzzle Deck: Batch A (1..200), Batch B (201..450), Batch C (451..700)
    for deck_idx, seed in enumerate(batch_a_seeds, start=1):
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_core_{deck_idx:03d}",
                module_id="wp_5_1_3",
                mode="WOODPECKER_ITEM",
                seed=seed,
                batch="A",
                deck_index=deck_idx,
                par_time_sec=25,
                rating_bounds=(1050, 1350),
            )
        )
    for offset, seed in enumerate(batch_b_seeds):
        deck_idx = 201 + offset
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_core_{deck_idx:03d}",
                module_id="wp_5_1_4",
                mode="WOODPECKER_ITEM",
                seed=seed,
                batch="B",
                deck_index=deck_idx,
                par_time_sec=35,
                rating_bounds=(1250, 1550),
            )
        )
    for offset, seed in enumerate(batch_c_seeds):
        deck_idx = 451 + offset
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_core_{deck_idx:03d}",
                module_id="wp_5_1_5",
                mode="WOODPECKER_ITEM",
                seed=seed,
                batch="C",
                deck_index=deck_idx,
                par_time_sec=45,
                rating_bounds=(1450, 1750),
            )
        )

    # 4. wp_5_1_6 (20 Cycle 1 Gate: 10 PUZZLE_DIAGNOSTIC + 10 WOODPECKER_ITEM)
    for idx, seed in enumerate(wp516_seeds, start=1):
        mode: Phase5ExerciseMode = "PUZZLE_DIAGNOSTIC" if idx <= 10 else "WOODPECKER_ITEM"
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_1_6_{idx:03d}",
                module_id="wp_5_1_6",
                mode=mode,
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=30,
                rating_bounds=(1150, 1650),
                prompt_override=_UNLABELED_PROMPT,
            )
        )

    # 5. wp_5_2_5 (30 High-Friction Motif Sprint WOODPECKER_ITEM)
    for idx, seed in enumerate(wp525_seeds, start=1):
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_2_5_{idx:03d}",
                module_id="wp_5_2_5",
                mode="WOODPECKER_ITEM",
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=15,
                rating_bounds=(1250, 1600),
                time_limit_sec=20,
            )
        )

    # 6. wp_5_2_6 (25 Mid-Compression Check: 15 PUZZLE_DIAGNOSTIC + 10 WOODPECKER_ITEM)
    for idx, seed in enumerate(wp526_seeds, start=1):
        mode = "PUZZLE_DIAGNOSTIC" if idx <= 15 else "WOODPECKER_ITEM"
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_2_6_{idx:03d}",
                module_id="wp_5_2_6",
                mode=mode,
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=20,
                rating_bounds=(1300, 1650),
                prompt_override=_UNLABELED_PROMPT,
                time_limit_sec=25,
            )
        )

    # 7. wp_5_3_5 (30 Unseen Unlabeled Mixed Speed Gauntlet 1500..1750)
    for idx, seed in enumerate(wp535_seeds, start=1):
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_3_5_{idx:03d}",
                module_id="wp_5_3_5",
                mode="PUZZLE_DIAGNOSTIC",
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=20,
                rating_bounds=(1500, 1750),
                prompt_override=_UNLABELED_PROMPT,
                time_limit_sec=20,
            )
        )

    # 8. wp_5_4_1 (15 Quiet Middlegame Tactical Blows 1500..1750)
    for idx, seed in enumerate(wp541_quiet_seeds, start=1):
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_4_1_{idx:03d}",
                module_id="wp_5_4_1",
                mode="PUZZLE_DIAGNOSTIC",
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=30,
                rating_bounds=(1500, 1750),
                prompt_override=_QUIET_MIDDLEGAME_PROMPT,
                time_limit_sec=30,
            )
        )

    # 9. wp_5_4_2 (10 Clock Economy SANDBOX_DRILL)
    exercises.extend(wp542_sandbox)

    # 10. wp_5_4_3 (15 Unseen Zwischenzug / Intermezzo Counter-Blows 1500..1750)
    for idx, seed in enumerate(wp543_zw_seeds, start=1):
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_4_3_{idx:03d}",
                module_id="wp_5_4_3",
                mode="PUZZLE_DIAGNOSTIC",
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=30,
                rating_bounds=(1500, 1750),
                prompt_override=_ZWISCHENZUG_PROMPT,
                time_limit_sec=30,
            )
        )

    # 11. wp_5_4_4 (6 Lv 7 Tactical Conversion SANDBOX_DRILL)
    exercises.extend(wp544_sandbox)

    # 12. wp_5_4_5 (8 Rapid Post-Mortem Speed vs. Calculation Audit 1500..1750)
    for idx, seed in enumerate(wp545_seeds, start=1):
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_4_5_{idx:03d}",
                module_id="wp_5_4_5",
                mode="PUZZLE_DIAGNOSTIC",
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=35,
                rating_bounds=(1500, 1750),
                prompt_override=_POSTMORTEM_PROMPT,
                time_limit_sec=45,
            )
        )

    # 13. wp_5_4_6 (30 Grand Woodpecker & Rapid Transfer Boss 1500..1750, 10-min gate)
    for idx, seed in enumerate(wp546_seeds, start=1):
        exercises.append(
            _to_woodpecker_spec(
                exercise_id=f"ex_wp_5_4_6_{idx:03d}",
                module_id="wp_5_4_6",
                mode="PUZZLE_DIAGNOSTIC",
                seed=seed,
                batch="transfer",
                deck_index=None,
                par_time_sec=20,
                rating_bounds=(1500, 1750),
                prompt_override=_BOSS_PROMPT,
                time_limit_sec=20,
            )
        )

    return ExercisesPhase5CatalogFile(
        catalog_revision=catalog_revision,
        exercises=exercises,
    )
