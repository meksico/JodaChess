"""Pure-Python FIDE FEN/UCI legality and static catalog integrity validator (#36)."""

from __future__ import annotations

import re
from pathlib import Path

from jodachess.domain.catalog_schemas import (
    ExamExerciseSpec,
    ImbalanceExerciseSpec,
    Phase1ExerciseSpec,
    Phase2ExerciseSpec,
    Phase3ExerciseSpec,
    WoodpeckerExerciseSpec,
)
from jodachess.domain.curriculum_catalog import (
    WOODPECKER_BOTTLENECK_MODULE_IDS,
    WOODPECKER_CORE_BATCH_MODULE_IDS,
    WOODPECKER_FULL_DECK_MODULE_IDS,
    CurriculumCatalog,
    load_curriculum_catalog_from_dir,
)

_CYRILLIC_RE: re.Pattern[str] = re.compile(r"[\u0400-\u04FF]")
_UCI_RE: re.Pattern[str] = re.compile(r"^([a-h])([1-8])([a-h])([1-8])([qrbn])?$")
_FORBIDDEN_LEAK_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("placeholder marker", re.compile(r"\b(TODO|TBD|FIXME|Lorem ipsum|placeholder)\b", re.I)),
    ("copyright notice", re.compile(r"All rights reserved|©\s*19|©\s*20", re.I)),
    ("publisher copyright leak", re.compile(r"\b(Quality Chess|ISBN[\s:-]*97[89])\b", re.I)),
)
_PHASE6_TIER_RATING_BOUNDS: dict[str, tuple[int, int]] = {
    "Orange": (1500, 1700),
    "Blue": (1800, 1950),
    "Green": (1950, 2350),
}
_PHASE6_TIER_BOOK_BOUNDS: dict[str, tuple[int, int]] = {
    "Orange": (1, 3),
    "Blue": (4, 6),
    "Green": (7, 9),
}
_VALID_PIECES: frozenset[str] = frozenset("PNBRQKpnbrqk")
CANONICAL_SEVEN_IMBALANCES: frozenset[str] = frozenset(
    {
        "superior_minor_piece",
        "pawn_structure",
        "space",
        "material",
        "control_of_key_files_squares",
        "lead_in_development",
        "initiative",
    }
)


class _MiniChessBoard:
    """Minimal pure-Python FIDE chess board for deterministic FEN & UCI legality checks."""

    def __init__(
        self,
        grid: list[list[str | None]],
        turn: str,
        castling: str,
        ep_square: tuple[int, int] | None,
    ) -> None:
        self.grid = grid
        self.turn = turn
        self.castling = castling
        self.ep_square = ep_square

    @classmethod
    def from_fen(cls, fen: str, *, require_both_kings: bool = True) -> _MiniChessBoard:
        """Parse and validate a standard 8x8 FEN string."""
        parts = fen.strip().split()
        if len(parts) < 4 or len(parts) > 6:
            raise ValueError(f"FEN must have 4-6 space-separated fields: '{fen}'")
        board_part, turn, castling, ep_str = parts[:4]
        ranks = board_part.split("/")
        if len(ranks) != 8:
            raise ValueError(f"FEN must contain 8 ranks (got {len(ranks)}): '{fen}'")

        grid: list[list[str | None]] = []
        white_kings = 0
        black_kings = 0
        for rank_idx, rank_str in enumerate(ranks):
            row: list[str | None] = []
            for ch in rank_str:
                if ch.isdigit():
                    count = int(ch)
                    if count < 1 or count > 8:
                        raise ValueError(f"Invalid empty-square count '{ch}' in FEN '{fen}'")
                    row.extend([None] * count)
                elif ch in _VALID_PIECES:
                    if ch in {"P", "p"} and rank_idx in {0, 7}:
                        raise ValueError(f"Pawn cannot reside on rank 1 or 8 in FEN '{fen}'")
                    if ch == "K":
                        white_kings += 1
                    elif ch == "k":
                        black_kings += 1
                    row.append(ch)
                else:
                    raise ValueError(f"Invalid piece char '{ch}' in FEN '{fen}'")
            if len(row) != 8:
                raise ValueError(
                    f"FEN rank {8 - rank_idx} has {len(row)} files instead of 8: '{fen}'"
                )
            grid.append(row)

        if turn not in {"w", "b"}:
            raise ValueError(f"Invalid side to move '{turn}' in FEN '{fen}'")
        if require_both_kings and (white_kings != 1 or black_kings != 1):
            raise ValueError(
                f"Standard FEN must have 1 White and 1 Black king "
                f"(got W={white_kings}, B={black_kings}): '{fen}'"
            )
        if castling != "-" and any(ch not in "KQkq" for ch in castling):
            raise ValueError(f"Invalid castling rights '{castling}' in FEN '{fen}'")

        ep_square: tuple[int, int] | None = None
        if ep_str != "-":
            if len(ep_str) != 2 or ep_str[0] not in "abcdefgh" or ep_str[1] not in "36":
                raise ValueError(f"Invalid en passant square '{ep_str}' in FEN '{fen}'")
            ep_square = (8 - int(ep_str[1]), ord(ep_str[0]) - ord("a"))

        board = cls(grid=grid, turn=turn, castling=castling, ep_square=ep_square)
        if require_both_kings:
            opponent = "b" if turn == "w" else "w"
            if board.is_in_check(opponent):
                raise ValueError(
                    f"Illegal FEN: non-moving side '{opponent}' king is already in check: '{fen}'"
                )
        return board

    def clone(self) -> _MiniChessBoard:
        """Create a deep copy of the board state."""
        return _MiniChessBoard(
            grid=[list(row) for row in self.grid],
            turn=self.turn,
            castling=self.castling,
            ep_square=self.ep_square,
        )

    @staticmethod
    def _piece_color(piece: str) -> str:
        """Return 'w' for uppercase pieces and 'b' for lowercase pieces."""
        return "w" if piece.isupper() else "b"

    def find_king(self, color: str) -> tuple[int, int] | None:
        """Locate the (row, col) of the king for color."""
        target = "K" if color == "w" else "k"
        for r in range(8):
            for c in range(8):
                if self.grid[r][c] == target:
                    return (r, c)
        return None

    def is_square_attacked(self, row: int, col: int, by_color: str) -> bool:
        """Return True when (row, col) is attacked by any piece of by_color."""
        # Pawn attacks
        pawn_char = "P" if by_color == "w" else "p"
        pawn_row = row + 1 if by_color == "w" else row - 1
        if 0 <= pawn_row < 8:
            for dc in (-1, 1):
                nc = col + dc
                if 0 <= nc < 8 and self.grid[pawn_row][nc] == pawn_char:
                    return True

        # Knight attacks
        knight_char = "N" if by_color == "w" else "n"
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
            nr, nc = row + dr, col + dc
            if 0 <= nr < 8 and 0 <= nc < 8 and self.grid[nr][nc] == knight_char:
                return True

        # King attacks
        king_char = "K" if by_color == "w" else "k"
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < 8 and 0 <= nc < 8 and self.grid[nr][nc] == king_char:
                    return True

        # Orthogonal sliders (Rook / Queen)
        ortho_attackers = {"R", "Q"} if by_color == "w" else {"r", "q"}
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = row + dr, col + dc
            while 0 <= nr < 8 and 0 <= nc < 8:
                occupant = self.grid[nr][nc]
                if occupant is not None:
                    if occupant in ortho_attackers:
                        return True
                    break
                nr += dr
                nc += dc

        # Diagonal sliders (Bishop / Queen)
        diag_attackers = {"B", "Q"} if by_color == "w" else {"b", "q"}
        for dr, dc in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            nr, nc = row + dr, col + dc
            while 0 <= nr < 8 and 0 <= nc < 8:
                occupant = self.grid[nr][nc]
                if occupant is not None:
                    if occupant in diag_attackers:
                        return True
                    break
                nr += dr
                nc += dc

        return False

    def is_in_check(self, color: str) -> bool:
        """Return True if color's king is currently under attack."""
        king_pos = self.find_king(color)
        if king_pos is None:
            return False
        attacker = "b" if color == "w" else "w"
        return self.is_square_attacked(king_pos[0], king_pos[1], attacker)

    def _is_path_clear(self, r1: int, c1: int, r2: int, c2: int) -> bool:
        """Check that all strictly intermediate squares on a straight/diagonal ray are empty."""
        dr = 0 if r2 == r1 else (1 if r2 > r1 else -1)
        dc = 0 if c2 == c1 else (1 if c2 > c1 else -1)
        r, c = r1 + dr, c1 + dc
        while (r, c) != (r2, c2):
            if self.grid[r][c] is not None:
                return False
            r += dr
            c += dc
        return True

    def push_uci(self, uci: str) -> None:
        """Validate and apply a single FIDE-legal UCI move on the board."""
        match = _UCI_RE.match(uci)
        if match is None:
            raise ValueError(f"Malformed UCI move '{uci}'")
        f1, r1_s, f2, r2_s, promo = match.groups()
        r1, c1 = 8 - int(r1_s), ord(f1) - ord("a")
        r2, c2 = 8 - int(r2_s), ord(f2) - ord("a")

        piece = self.grid[r1][c1]
        if piece is None:
            raise ValueError(f"UCI '{uci}': no piece on origin square {f1}{r1_s}")
        if self._piece_color(piece) != self.turn:
            raise ValueError(
                f"UCI '{uci}': piece '{piece}' does not belong to side '{self.turn}'"
            )
        target = self.grid[r2][c2]
        if target is not None and self._piece_color(target) == self.turn:
            raise ValueError(f"UCI '{uci}': cannot capture own piece '{target}' on {f2}{r2_s}")

        kind = piece.lower()
        dr = r2 - r1
        dc = c2 - c1
        is_ep_capture = False
        is_castle = False
        new_ep: tuple[int, int] | None = None

        if kind == "p":
            step = -1 if self.turn == "w" else 1
            start_row = 6 if self.turn == "w" else 1
            promo_row = 0 if self.turn == "w" else 7
            if dc == 0 and dr == step and target is None:
                pass
            elif (
                dc == 0
                and dr == 2 * step
                and r1 == start_row
                and target is None
                and self.grid[r1 + step][c1] is None
            ):
                new_ep = (r1 + step, c1)
            elif abs(dc) == 1 and dr == step and target is not None:
                pass
            elif abs(dc) == 1 and dr == step and target is None and self.ep_square == (r2, c2):
                is_ep_capture = True
            else:
                raise ValueError(f"UCI '{uci}': illegal pawn move")
            if r2 == promo_row and promo is None:
                raise ValueError(f"UCI '{uci}': pawn promotion requires promotion piece")
            if r2 != promo_row and promo is not None:
                raise ValueError(f"UCI '{uci}': unexpected promotion char '{promo}'")
        else:
            if promo is not None:
                raise ValueError(f"UCI '{uci}': non-pawn move cannot specify promotion")
            if kind == "n":
                if (abs(dr), abs(dc)) not in {(1, 2), (2, 1)}:
                    raise ValueError(f"UCI '{uci}': illegal knight move")
            elif kind == "b":
                if abs(dr) != abs(dc) or dr == 0 or not self._is_path_clear(r1, c1, r2, c2):
                    raise ValueError(f"UCI '{uci}': illegal bishop move")
            elif kind == "r":
                if (dr != 0 and dc != 0) or (dr == 0 and dc == 0):
                    raise ValueError(f"UCI '{uci}': illegal rook move")
                if not self._is_path_clear(r1, c1, r2, c2):
                    raise ValueError(f"UCI '{uci}': blocked rook path")
            elif kind == "q":
                valid_ray = (dr == 0 or dc == 0 or abs(dr) == abs(dc)) and (dr != 0 or dc != 0)
                if not valid_ray or not self._is_path_clear(r1, c1, r2, c2):
                    raise ValueError(f"UCI '{uci}': illegal queen move")
            elif kind == "k":
                if abs(dr) <= 1 and abs(dc) <= 1 and (dr != 0 or dc != 0):
                    pass
                elif dr == 0 and abs(dc) == 2 and r1 in {0, 7} and c1 == 4:
                    opp = "b" if self.turn == "w" else "w"
                    right = (
                        ("K" if dc > 0 else "Q")
                        if self.turn == "w"
                        else ("k" if dc > 0 else "q")
                    )
                    rook_col = 7 if dc > 0 else 0
                    mid_col = 5 if dc > 0 else 3
                    if right not in self.castling:
                        raise ValueError(f"UCI '{uci}': castling right '{right}' unavailable")
                    if not self._is_path_clear(r1, c1, r1, rook_col):
                        raise ValueError(f"UCI '{uci}': castling squares occupied")
                    if (
                        self.is_square_attacked(r1, c1, opp)
                        or self.is_square_attacked(r1, mid_col, opp)
                        or self.is_square_attacked(r1, c2, opp)
                    ):
                        raise ValueError(f"UCI '{uci}': cannot castle through or out of check")
                    is_castle = True
                else:
                    raise ValueError(f"UCI '{uci}': illegal king move")

        # Apply move on a trial clone to verify king safety
        trial = self.clone()
        placed = (
            (promo.upper() if self.turn == "w" else promo.lower())
            if promo is not None
            else piece
        )
        trial.grid[r1][c1] = None
        trial.grid[r2][c2] = placed
        if is_ep_capture:
            trial.grid[r1][c2] = None
        if is_castle:
            rook_from = 7 if dc > 0 else 0
            rook_to = 5 if dc > 0 else 3
            trial.grid[r1][rook_to] = trial.grid[r1][rook_from]
            trial.grid[r1][rook_from] = None

        if trial.is_in_check(self.turn):
            raise ValueError(f"UCI '{uci}': move leaves own king in check")

        # Commit move & update castling/ep/turn
        self.grid = trial.grid
        self.ep_square = new_ep
        if kind == "k":
            drop = "KQ" if self.turn == "w" else "kq"
            self.castling = "".join(ch for ch in self.castling if ch not in drop) or "-"
        elif kind == "r":
            if (r1, c1) == (7, 0):
                self.castling = self.castling.replace("Q", "") or "-"
            elif (r1, c1) == (7, 7):
                self.castling = self.castling.replace("K", "") or "-"
            elif (r1, c1) == (0, 0):
                self.castling = self.castling.replace("q", "") or "-"
            elif (r1, c1) == (0, 7):
                self.castling = self.castling.replace("k", "") or "-"
        self.turn = "b" if self.turn == "w" else "w"


def validate_standard_fen_and_uci_line(
    fen: str,
    uci_moves: list[str],
    *,
    alt_first_moves: list[str] | None = None,
    expected_player_color: str | None = None,
    require_both_kings: bool = True,
) -> None:
    """Validate a standard 8x8 FEN and every ply of its UCI solution line."""
    board = _MiniChessBoard.from_fen(fen, require_both_kings=require_both_kings)
    if expected_player_color is not None and board.turn != expected_player_color:
        raise ValueError(
            f"FEN turn '{board.turn}' does not match playerColor '{expected_player_color}'"
        )
    if alt_first_moves:
        for alt in alt_first_moves:
            alt_board = board.clone()
            alt_board.push_uci(alt)
    for ply_idx, uci in enumerate(uci_moves, start=1):
        try:
            board.push_uci(uci)
        except ValueError as exc:
            raise ValueError(f"Ply {ply_idx} ({uci}) failed: {exc}") from exc


def _validate_variant_fen_structure(fen: str, exercise: Phase1ExerciseSpec) -> None:
    """Validate non-standard Phase 1 board setup (kingless, gem maze, 6x6, 4x8)."""
    board = _MiniChessBoard.from_fen(fen, require_both_kings=False)
    cfg = exercise.sandbox_config
    piece_squares: set[str] = set()
    for r in range(8):
        for c in range(8):
            if board.grid[r][c] is not None:
                piece_squares.add(f"{chr(ord('a') + c)}{8 - r}")
    if not piece_squares:
        raise ValueError(f"Variant exercise '{exercise.exercise_id}' has an empty board")

    gem_set = set(cfg.gem_squares)
    mine_set = set(cfg.mine_squares)
    overlap = gem_set & mine_set
    if overlap:
        raise ValueError(
            f"Exercise '{exercise.exercise_id}' has overlapping gem/mine squares: {sorted(overlap)}"
        )
    if cfg.win_condition == "collect_gems" and not gem_set:
        raise ValueError(
            f"Exercise '{exercise.exercise_id}' uses winCondition='collect_gems' without gemSquares"
        )


def _check_bilingual_and_clean(
    label: str,
    en_text: str,
    uk_text: str,
    errors: list[str],
) -> None:
    """Verify EN/UK parity (Ukrainian Cyrillic present) and zero placeholder/copyright leaks."""
    if not _CYRILLIC_RE.search(uk_text):
        errors.append(f"{label}: 'uk' translation missing Ukrainian Cyrillic text")
    if en_text.strip() == uk_text.strip():
        errors.append(f"{label}: 'uk' text duplicates 'en' verbatim")
    for text_lang, content in (("en", en_text), ("uk", uk_text)):
        for pattern_label, regex in _FORBIDDEN_LEAK_PATTERNS:
            if regex.search(content):
                errors.append(
                    f"{label} ({text_lang}): detected forbidden {pattern_label}"
                )


def validate_catalog(catalog: CurriculumCatalog) -> list[str]:
    """Run exhaustive #36 integrity, bilingual, FEN/UCI legality, and IP hygiene checks."""
    errors: list[str] = []

    if len(catalog.phases) != 6:
        errors.append(f"Expected exactly 6 phases, found {len(catalog.phases)}")
    if len(catalog.modules) != 174:
        errors.append(f"Expected exactly 174 modules, found {len(catalog.modules)}")

    v020_modules = [m for m in catalog.modules if m.playable_in_release == "v0.2.0"]
    v030_modules = [m for m in catalog.modules if m.playable_in_release == "v0.3.0"]
    v040_modules = [m for m in catalog.modules if m.playable_in_release == "v0.4.0"]
    if len(v020_modules) != 48:
        errors.append(f"Expected 48 playable v0.2.0 modules, found {len(v020_modules)}")
    if len(v030_modules) != 48:
        errors.append(f"Expected 48 v0.3.0 modules, found {len(v030_modules)}")
    if len(v040_modules) != 78:
        errors.append(f"Expected 78 v0.4.0 modules, found {len(v040_modules)}")

    expected_phase_counts = {
        "phase_1": 24,
        "phase_2": 24,
        "phase_3": 24,
        "phase_4": 24,
        "phase_5": 24,
        "phase_6": 54,
    }
    for pid, expected_count in expected_phase_counts.items():
        actual_count = len(catalog.modules_by_phase.get(pid, ()))
        if actual_count != expected_count:
            errors.append(
                f"Phase '{pid}': expected {expected_count} modules, found {actual_count}"
            )

    for phase in catalog.phases:
        _check_bilingual_and_clean(
            f"phase:{phase.phase_id}.title",
            phase.title.en,
            phase.title.uk,
            errors,
        )
        _check_bilingual_and_clean(
            f"phase:{phase.phase_id}.summary",
            phase.summary.en,
            phase.summary.uk,
            errors,
        )

    for mod in catalog.modules:
        _check_bilingual_and_clean(
            f"module:{mod.module_id}.title",
            mod.title.en,
            mod.title.uk,
            errors,
        )
        _check_bilingual_and_clean(
            f"module:{mod.module_id}.objective",
            mod.objective.en,
            mod.objective.uk,
            errors,
        )
        weights = mod.skill_weights
        w_sum = (
            weights.material
            + weights.tactics
            + weights.calculation
            + weights.king_safety
            + weights.tempo
        )
        if abs(w_sum - 1.0) > 0.001:
            errors.append(f"module:{mod.module_id}: skillWeights sum {w_sum:.4f} != 1.0")
        if mod.phase_id == "phase_6":
            mod_lessons = catalog.lessons_by_module.get(mod.module_id, ())
            mod_exercises = catalog.exercises_by_module.get(mod.module_id, ())
            if not mod_lessons:
                errors.append(f"module:{mod.module_id}: missing bilingual Phase 6 LessonBlock")
            if len(mod_exercises) < mod.session_draw_count:
                errors.append(
                    f"module:{mod.module_id}: Phase 6 exercise count {len(mod_exercises)} "
                    f"< sessionDrawCount {mod.session_draw_count}"
                )
            if len(mod_exercises) < mod.pool_size:
                errors.append(
                    f"module:{mod.module_id}: Phase 6 exercise count {len(mod_exercises)} "
                    f"< poolSize {mod.pool_size}"
                )
        if mod.playable_in_release in {"v0.2.0", "v0.3.0"} or mod.phase_id == "phase_5":
            mod_lessons = catalog.lessons_by_module.get(mod.module_id, ())
            mod_exercises = catalog.exercises_by_module.get(mod.module_id, ())
            if not mod_lessons:
                errors.append(f"module:{mod.module_id}: missing bilingual LessonBlock")
            is_virtual_wp_deck = mod.module_id in (
                WOODPECKER_FULL_DECK_MODULE_IDS | WOODPECKER_BOTTLENECK_MODULE_IDS
            )
            if not is_virtual_wp_deck and len(mod_exercises) < mod.session_draw_count:
                errors.append(
                    f"module:{mod.module_id}: exercise count {len(mod_exercises)} "
                    f"< sessionDrawCount {mod.session_draw_count}"
                )
            if mod.phase_id in {"phase_3", "phase_4"} or (
                mod.phase_id == "phase_5" and not is_virtual_wp_deck
            ):
                if len(mod_exercises) < mod.pool_size:
                    errors.append(
                        f"module:{mod.module_id}: exercise count {len(mod_exercises)} "
                        f"< poolSize {mod.pool_size}"
                    )
                expected_modes = {mod.primary_mode, *mod.secondary_modes}
                actual_modes = {ex.mode for ex in mod_exercises}
                missing_modes = expected_modes - actual_modes
                if missing_modes:
                    errors.append(
                        f"module:{mod.module_id}: missing declared modes "
                        f"{sorted(missing_modes)}"
                    )

    p3_lesson_count = 0
    p4_lesson_count = 0
    p5_lesson_count = 0
    p6_lesson_count = 0
    for lesson in catalog.lessons:
        require_both_kings = lesson.phase_id in {"phase_3", "phase_4", "phase_5", "phase_6"}
        if lesson.phase_id == "phase_3":
            p3_lesson_count += 1
        elif lesson.phase_id == "phase_4":
            p4_lesson_count += 1
        elif lesson.phase_id == "phase_5":
            p5_lesson_count += 1
        elif lesson.phase_id == "phase_6":
            p6_lesson_count += 1
        _check_bilingual_and_clean(
            f"lesson:{lesson.lesson_id}.title",
            lesson.title.en,
            lesson.title.uk,
            errors,
        )
        _check_bilingual_and_clean(
            f"lesson:{lesson.lesson_id}.bodyMarkdown",
            lesson.body_markdown.en,
            lesson.body_markdown.uk,
            errors,
        )
        if lesson.phase_id == "phase_6" and not lesson.board_state.arrows:
            errors.append(
                f"lesson:{lesson.lesson_id}: Phase 6 lesson requires verified board arrows"
            )
        try:
            mc = lesson.micro_check
            if mc is not None:
                _check_bilingual_and_clean(
                    f"lesson:{lesson.lesson_id}.microCheck.prompt",
                    mc.prompt.en,
                    mc.prompt.uk,
                    errors,
                )
                _check_bilingual_and_clean(
                    f"lesson:{lesson.lesson_id}.microCheck.successNote",
                    mc.success_note.en,
                    mc.success_note.uk,
                    errors,
                )
                _check_bilingual_and_clean(
                    f"lesson:{lesson.lesson_id}.microCheck.hintNote",
                    mc.hint_note.en,
                    mc.hint_note.uk,
                    errors,
                )
                for uci in mc.valid_uci_moves:
                    validate_standard_fen_and_uci_line(
                        lesson.board_state.initial_fen,
                        [uci],
                        require_both_kings=require_both_kings,
                    )
            else:
                if lesson.phase_id in {"phase_3", "phase_4", "phase_5", "phase_6"}:
                    errors.append(
                        f"lesson:{lesson.lesson_id}: {lesson.phase_id} lesson requires microCheck"
                    )
                _MiniChessBoard.from_fen(
                    lesson.board_state.initial_fen,
                    require_both_kings=require_both_kings,
                )
        except ValueError as exc:
            errors.append(f"lesson:{lesson.lesson_id}: {exc}")

    if p3_lesson_count != 24:
        errors.append(f"Expected exactly 24 Phase 3 lessons, found {p3_lesson_count}")
    if p4_lesson_count != 24:
        errors.append(f"Expected exactly 24 Phase 4 lessons, found {p4_lesson_count}")
    if p5_lesson_count != 24:
        errors.append(f"Expected exactly 24 Phase 5 lessons, found {p5_lesson_count}")
    if p6_lesson_count != 54:
        errors.append(f"Expected exactly 54 Phase 6 lessons, found {p6_lesson_count}")

    p1_count = 0
    p3_count = 0
    p4_count = 0
    p5_count = 0
    p6_count_by_tier: dict[str, int] = {"Orange": 0, "Blue": 0, "Green": 0}
    p2_fens_by_module: dict[str, set[str]] = {}
    p3_fens_by_module: dict[str, set[str]] = {}
    p4_all_fens: dict[str, str] = {}
    p4_covered_imbalances: set[str] = set()
    p5_all_fens: dict[str, str] = {}
    p5_core_deck_indices: dict[int, WoodpeckerExerciseSpec] = {}
    p6_all_fens: dict[str, str] = {}
    for ex in catalog.exercises:
        _check_bilingual_and_clean(
            f"exercise:{ex.exercise_id}.prompt",
            ex.prompt.en,
            ex.prompt.uk,
            errors,
        )
        if isinstance(ex, Phase1ExerciseSpec):
            p1_count += 1
            try:
                if ex.sandbox_config.engine_type == "standard_8x8":
                    _MiniChessBoard.from_fen(ex.fen, require_both_kings=True)
                else:
                    _validate_variant_fen_structure(ex.fen, ex)
            except ValueError as exc:
                errors.append(f"exercise:{ex.exercise_id}: {exc}")
        elif isinstance(ex, Phase2ExerciseSpec):
            if not (750 <= ex.rating_band <= 1250):
                errors.append(
                    f"exercise:{ex.exercise_id}: Phase 2 ratingBand {ex.rating_band} "
                    "outside 750..1250"
                )
            if ex.hint_text is not None:
                _check_bilingual_and_clean(
                    f"exercise:{ex.exercise_id}.hintText",
                    ex.hint_text.en,
                    ex.hint_text.uk,
                    errors,
                )
            mod_fens = p2_fens_by_module.setdefault(ex.module_id, set())
            if ex.fen in mod_fens:
                errors.append(
                    f"exercise:{ex.exercise_id}: duplicate FEN inside module '{ex.module_id}'"
                )
            mod_fens.add(ex.fen)
            try:
                validate_standard_fen_and_uci_line(
                    ex.fen,
                    ex.solution_tree.uci_moves,
                    alt_first_moves=ex.solution_tree.alt_winning_moves,
                    expected_player_color=ex.player_color,
                    require_both_kings=True,
                )
            except ValueError as exc:
                errors.append(f"exercise:{ex.exercise_id}: {exc}")
        elif isinstance(ex, Phase3ExerciseSpec):
            p3_count += 1
            mod = catalog.modules_by_id[ex.module_id]
            if not (900 <= ex.rating_band <= 1750):
                errors.append(
                    f"exercise:{ex.exercise_id}: Phase 3 ratingBand {ex.rating_band} "
                    "outside 900..1750"
                )
            if ex.endgame_category is None:
                errors.append(
                    f"exercise:{ex.exercise_id}: Phase 3 exercise missing endgameCategory"
                )
            if ex.hint_text is not None:
                if not mod.hints_enabled:
                    errors.append(
                        f"exercise:{ex.exercise_id}: hintText disallowed when "
                        f"module '{ex.module_id}' has hintsEnabled=False"
                    )
                _check_bilingual_and_clean(
                    f"exercise:{ex.exercise_id}.hintText",
                    ex.hint_text.en,
                    ex.hint_text.uk,
                    errors,
                )
            mod_fens = p3_fens_by_module.setdefault(ex.module_id, set())
            if ex.fen in mod_fens:
                errors.append(
                    f"exercise:{ex.exercise_id}: duplicate FEN inside module '{ex.module_id}'"
                )
            mod_fens.add(ex.fen)
            try:
                if ex.mode == "SANDBOX_DRILL":
                    cfg = ex.sandbox_config
                    assert cfg is not None
                    if cfg.engine_type != "standard_8x8":
                        errors.append(
                            f"exercise:{ex.exercise_id}: Phase 3 sandbox drill must use "
                            "engineType='standard_8x8'"
                        )
                    board = _MiniChessBoard.from_fen(ex.fen, require_both_kings=True)
                    if board.turn != ex.player_color:
                        raise ValueError(
                            f"FEN turn '{board.turn}' does not match "
                            f"playerColor '{ex.player_color}'"
                        )
                    if cfg.win_condition == "hold_draw":
                        if cfg.draw_eval_band_cp is None or cfg.draw_survive_moves is None:
                            errors.append(
                                f"exercise:{ex.exercise_id}: hold_draw drill requires "
                                "drawEvalBandCp and drawSurviveMoves"
                            )
                        if cfg.bot_level < 6:
                            errors.append(
                                f"exercise:{ex.exercise_id}: hold_draw drill requires "
                                "botLevel >= 6 (REQ-ENDG-002)"
                            )
                else:
                    sol = ex.solution_tree
                    assert sol is not None
                    validate_standard_fen_and_uci_line(
                        ex.fen,
                        sol.uci_moves,
                        alt_first_moves=sol.alt_winning_moves,
                        expected_player_color=ex.player_color,
                        require_both_kings=True,
                    )
                    if mod.is_diagnostic_mix and (
                        sol.remedial_module_id is None
                        or not sol.remedial_module_id.startswith("eg_3_")
                    ):
                        errors.append(
                            f"exercise:{ex.exercise_id}: Phase 3 diagnostic mix puzzle "
                            "requires Phase 3 remedialModuleId"
                        )
            except ValueError as exc:
                errors.append(f"exercise:{ex.exercise_id}: {exc}")
        elif isinstance(ex, ImbalanceExerciseSpec):
            p4_count += 1
            mod = catalog.modules_by_id[ex.module_id]
            if not (1150 <= ex.rating_band <= 1850):
                errors.append(
                    f"exercise:{ex.exercise_id}: Phase 4 ratingBand {ex.rating_band} "
                    "outside 1150..1850"
                )
            if mod.is_diagnostic_mix and not ex.is_diagnostic:
                errors.append(
                    f"exercise:{ex.exercise_id}: diagnostic module '{ex.module_id}' "
                    "requires isDiagnostic=True"
                )
            if ex.hint_text is not None:
                if not mod.hints_enabled or ex.is_diagnostic or mod.is_diagnostic_mix:
                    errors.append(
                        f"exercise:{ex.exercise_id}: hintText disallowed on "
                        f"module '{ex.module_id}'"
                    )
                _check_bilingual_and_clean(
                    f"exercise:{ex.exercise_id}.hintText",
                    ex.hint_text.en,
                    ex.hint_text.uk,
                    errors,
                )
            prior_id = p4_all_fens.get(ex.fen)
            if prior_id is not None:
                errors.append(
                    f"exercise:{ex.exercise_id}: duplicate Phase 4 FEN already used by "
                    f"'{prior_id}'"
                )
            else:
                p4_all_fens[ex.fen] = ex.exercise_id
            try:
                board = _MiniChessBoard.from_fen(ex.fen, require_both_kings=True)
                if board.turn != ex.player_color:
                    raise ValueError(
                        f"FEN turn '{board.turn}' does not match "
                        f"playerColor '{ex.player_color}'"
                    )
                if ex.mode == "IMBALANCE_TAGGER":
                    cfg = ex.imbalance_config
                    assert cfg is not None
                    for imb in cfg.primary_imbalances:
                        if imb not in CANONICAL_SEVEN_IMBALANCES:
                            errors.append(
                                f"exercise:{ex.exercise_id}: primaryImbalance '{imb}' "
                                "not in canonical 7-Imbalance enum"
                            )
                        p4_covered_imbalances.add(imb)
                    if not cfg.tactical_safety_uci:
                        errors.append(
                            f"exercise:{ex.exercise_id}: IMBALANCE_TAGGER requires "
                            "tacticalSafetyUci"
                        )
                    for safety_uci in cfg.tactical_safety_uci:
                        validate_standard_fen_and_uci_line(
                            ex.fen,
                            [safety_uci],
                            expected_player_color=ex.player_color,
                            require_both_kings=True,
                        )
                    for opt in cfg.plan_options:
                        _check_bilingual_and_clean(
                            f"exercise:{ex.exercise_id}.plan.{opt.option_id}.label",
                            opt.label.en,
                            opt.label.uk,
                            errors,
                        )
                        _check_bilingual_and_clean(
                            f"exercise:{ex.exercise_id}.plan.{opt.option_id}.explanation",
                            opt.explanation.en,
                            opt.explanation.uk,
                            errors,
                        )
                        if opt.candidate_uci is not None:
                            validate_standard_fen_and_uci_line(
                                ex.fen,
                                [opt.candidate_uci],
                                expected_player_color=ex.player_color,
                                require_both_kings=True,
                            )
                        if opt.refutation_uci:
                            line = (
                                [opt.candidate_uci, *opt.refutation_uci]
                                if opt.candidate_uci is not None
                                else list(opt.refutation_uci)
                            )
                            validate_standard_fen_and_uci_line(
                                ex.fen,
                                line,
                                expected_player_color=ex.player_color,
                                require_both_kings=True,
                            )
                elif ex.mode == "SANDBOX_DRILL":
                    scfg = ex.sandbox_config
                    assert scfg is not None
                    if scfg.engine_type != "standard_8x8":
                        errors.append(
                            f"exercise:{ex.exercise_id}: Phase 4 sandbox drill must use "
                            "engineType='standard_8x8'"
                        )
                else:
                    sol = ex.solution_tree
                    assert sol is not None
                    validate_standard_fen_and_uci_line(
                        ex.fen,
                        sol.uci_moves,
                        alt_first_moves=sol.alt_winning_moves,
                        expected_player_color=ex.player_color,
                        require_both_kings=True,
                    )
            except ValueError as exc:
                errors.append(f"exercise:{ex.exercise_id}: {exc}")
        elif isinstance(ex, WoodpeckerExerciseSpec):
            p5_count += 1
            mod = catalog.modules_by_id[ex.module_id]
            if not (1050 <= ex.rating_band <= 1850):
                errors.append(
                    f"exercise:{ex.exercise_id}: Phase 5 ratingBand {ex.rating_band} "
                    "outside 1050..1850"
                )
            if ex.hint_text is not None:
                if not mod.hints_enabled or mod.is_diagnostic_mix:
                    errors.append(
                        f"exercise:{ex.exercise_id}: hintText disallowed on "
                        f"module '{ex.module_id}'"
                    )
                _check_bilingual_and_clean(
                    f"exercise:{ex.exercise_id}.hintText",
                    ex.hint_text.en,
                    ex.hint_text.uk,
                    errors,
                )
            prior_p5_id = p5_all_fens.get(ex.fen)
            if prior_p5_id is not None:
                errors.append(
                    f"exercise:{ex.exercise_id}: duplicate Phase 5 FEN already used by "
                    f"'{prior_p5_id}'"
                )
            else:
                p5_all_fens[ex.fen] = ex.exercise_id

            if ex.batch in {"A", "B", "C"}:
                expected_mod = WOODPECKER_CORE_BATCH_MODULE_IDS[ex.batch]
                if ex.module_id != expected_mod:
                    errors.append(
                        f"exercise:{ex.exercise_id}: batch '{ex.batch}' must belong to "
                        f"module '{expected_mod}' (got '{ex.module_id}')"
                    )
                if ex.deck_index is None:
                    errors.append(
                        f"exercise:{ex.exercise_id}: batch '{ex.batch}' missing deckIndex"
                    )
                else:
                    p5_core_deck_indices[ex.deck_index] = ex
                    bounds = {"A": (1, 200), "B": (201, 450), "C": (451, 700)}[ex.batch]
                    if not (bounds[0] <= ex.deck_index <= bounds[1]):
                        errors.append(
                            f"exercise:{ex.exercise_id}: deckIndex {ex.deck_index} outside "
                            f"batch '{ex.batch}' range {bounds[0]}..{bounds[1]}"
                        )
            elif ex.deck_index is not None:
                errors.append(
                    f"exercise:{ex.exercise_id}: transfer batch exercise must omit deckIndex"
                )

            try:
                board = _MiniChessBoard.from_fen(ex.fen, require_both_kings=True)
                if board.turn != ex.player_color:
                    raise ValueError(
                        f"FEN turn '{board.turn}' does not match "
                        f"playerColor '{ex.player_color}'"
                    )
                if ex.mode == "SANDBOX_DRILL":
                    scfg = ex.sandbox_config
                    assert scfg is not None
                    if scfg.engine_type != "standard_8x8":
                        errors.append(
                            f"exercise:{ex.exercise_id}: Phase 5 sandbox drill must use "
                            "engineType='standard_8x8'"
                        )
                else:
                    sol = ex.solution_tree
                    assert sol is not None
                    validate_standard_fen_and_uci_line(
                        ex.fen,
                        sol.uci_moves,
                        alt_first_moves=sol.alt_winning_moves,
                        expected_player_color=ex.player_color,
                        require_both_kings=True,
                    )
            except ValueError as exc:
                errors.append(f"exercise:{ex.exercise_id}: {exc}")
        elif isinstance(ex, ExamExerciseSpec):
            p6_count_by_tier[ex.color_tier] = p6_count_by_tier.get(ex.color_tier, 0) + 1
            mod = catalog.modules_by_id[ex.module_id]
            if ex.color_tier != mod.sub_tier:
                errors.append(
                    f"exercise:{ex.exercise_id}: colorTier '{ex.color_tier}' does not match "
                    f"module '{ex.module_id}' subTier '{mod.sub_tier}'"
                )
            low_r, high_r = _PHASE6_TIER_RATING_BOUNDS[ex.color_tier]
            if not (low_r <= ex.rating_band <= high_r):
                errors.append(
                    f"exercise:{ex.exercise_id}: Phase 6 {ex.color_tier} ratingBand "
                    f"{ex.rating_band} outside {low_r}..{high_r}"
                )
            low_b, high_b = _PHASE6_TIER_BOOK_BOUNDS[ex.color_tier]
            if not (low_b <= ex.book_number <= high_b):
                errors.append(
                    f"exercise:{ex.exercise_id}: Phase 6 {ex.color_tier} bookNumber "
                    f"{ex.book_number} outside {low_b}..{high_b}"
                )
            prior_p6_id = p6_all_fens.get(ex.fen)
            if prior_p6_id is not None:
                errors.append(
                    f"exercise:{ex.exercise_id}: duplicate Phase 6 FEN already used by "
                    f"'{prior_p6_id}'"
                )
            else:
                p6_all_fens[ex.fen] = ex.exercise_id
            try:
                validate_standard_fen_and_uci_line(
                    ex.fen,
                    ex.solution_tree.uci_moves,
                    alt_first_moves=ex.solution_tree.alt_winning_moves,
                    expected_player_color=ex.player_color,
                    require_both_kings=True,
                )
                for p_idx, pline in enumerate(ex.partial_credit_lines, start=1):
                    _check_bilingual_and_clean(
                        f"exercise:{ex.exercise_id}.partialCreditLines[{p_idx}].note",
                        pline.note.en,
                        pline.note.uk,
                        errors,
                    )
                    validate_standard_fen_and_uci_line(
                        ex.fen,
                        pline.uci_moves,
                        expected_player_color=ex.player_color,
                        require_both_kings=True,
                    )
                    if pline.uci_moves == ex.solution_tree.uci_moves:
                        errors.append(
                            f"exercise:{ex.exercise_id}: partialCreditLines[{p_idx}] "
                            "duplicates main solutionTree.uciMoves"
                        )
                    if (
                        len(pline.uci_moves) == 1
                        and pline.uci_moves[0] in ex.solution_tree.alt_winning_moves
                    ):
                        errors.append(
                            f"exercise:{ex.exercise_id}: partialCreditLines[{p_idx}] "
                            "duplicates solutionTree.altWinningMoves"
                        )
            except ValueError as exc:
                errors.append(f"exercise:{ex.exercise_id}: {exc}")

    # Verify Phase 6 FEN disjointness from Phases 2-5
    prior_phase_fens: set[str] = (
        {fen for fset in p2_fens_by_module.values() for fen in fset}
        | {fen for fset in p3_fens_by_module.values() for fen in fset}
        | set(p4_all_fens.keys())
        | set(p5_all_fens.keys())
    )
    for fen, ex_id in p6_all_fens.items():
        if fen in prior_phase_fens:
            errors.append(
                f"exercise:{ex_id}: Phase 6 FEN overlaps with an earlier Phase 2-5 puzzle"
            )

    # Verify Phase 6 Orange, Blue & Green (all 54 modules, 756 exam items, #78/#79)
    enforced_p6_tiers: tuple[str, ...] = ("Orange", "Blue", "Green")
    for tier_name in enforced_p6_tiers:
        if p6_count_by_tier.get(tier_name, 0) != 252:
            errors.append(
                f"Phase 6 {tier_name} tier: expected exactly 252 exam items, "
                f"found {p6_count_by_tier.get(tier_name, 0)}"
            )
    for mod in catalog.modules_by_phase.get("phase_6", ()):
        if mod.sub_tier not in enforced_p6_tiers:
            continue
        items = [
            ex
            for ex in catalog.exercises_by_module.get(mod.module_id, ())
            if isinstance(ex, ExamExerciseSpec)
        ]
        mod_idx = int(mod.code.split(".")[-1])
        is_synthesis = mod_idx in {6, 12, 18}
        expected_n = 24 if is_synthesis else 12
        expected_max_pts = 1 if is_synthesis else 2
        if len(items) != expected_n:
            errors.append(
                f"module:{mod.module_id}: expected {expected_n} Phase 6 exam items, "
                f"found {len(items)}"
            )
            continue
        slots = [ex.exam_slot for ex in items]
        if slots != list(range(1, expected_n + 1)):
            errors.append(
                f"module:{mod.module_id}: expected examSlots 1..{expected_n}, got {slots}"
            )
        for ex in items:
            if ex.max_points != expected_max_pts:
                errors.append(
                    f"exercise:{ex.exercise_id}: expected maxPoints={expected_max_pts}, "
                    f"got {ex.max_points}"
                )
            if is_synthesis:
                if ex.partial_credit_lines:
                    errors.append(
                        f"exercise:{ex.exercise_id}: 24-puzzle synthesis item must not "
                        "include partialCreditLines"
                    )
                rem_id = ex.solution_tree.remedial_module_id
                if rem_id is None or not rem_id.startswith("yu_6_"):
                    errors.append(
                        f"exercise:{ex.exercise_id}: 24-puzzle synthesis item requires "
                        "Phase 6 remedialModuleId"
                    )
            else:
                if not ex.partial_credit_lines:
                    errors.append(
                        f"exercise:{ex.exercise_id}: 12-puzzle chapter exam requires at "
                        "least one 1-pt partialCreditLines entry"
                    )

    # Grand Graduation Exam contract (YU-6.3.18: 24 puzzles, 2000+ Elo, all 3 tiers remedial, #79)
    grad_items = [
        ex
        for ex in catalog.exercises_by_module.get("yu_6_3_18", ())
        if isinstance(ex, ExamExerciseSpec)
    ]
    if len(grad_items) == 24:
        grad_remedial_tiers: set[str] = set()
        for ex in grad_items:
            if ex.book_number != 9 or ex.color_tier != "Green":
                errors.append(
                    f"exercise:{ex.exercise_id}: yu_6_3_18 requires Green tier bookNumber=9"
                )
            if not (2000 <= ex.rating_band <= 2350):
                errors.append(
                    f"exercise:{ex.exercise_id}: yu_6_3_18 Grand Graduation ratingBand "
                    f"{ex.rating_band} outside 2000..2350"
                )
            if ex.time_limit_sec != 450:
                errors.append(
                    f"exercise:{ex.exercise_id}: yu_6_3_18 requires timeLimitSec=450 (180m/24)"
                )
            rem_id = ex.solution_tree.remedial_module_id
            if rem_id is not None and rem_id in catalog.modules_by_id:
                grad_remedial_tiers.add(catalog.modules_by_id[rem_id].sub_tier)
        if grad_remedial_tiers != {"Orange", "Blue", "Green"}:
            errors.append(
                "module:yu_6_3_18: Grand Graduation remedialModuleId targets must span "
                f"Orange/Blue/Green tiers (got {sorted(grad_remedial_tiers)})"
            )

    if p1_count != 24:
        errors.append(f"Expected exactly 24 Phase 1 exercises, found {p1_count}")
    if p3_count < 218:
        errors.append(f"Expected at least 218 Phase 3 exercises, found {p3_count}")
    if p4_count < 277:
        errors.append(f"Expected at least 277 Phase 4 exercises, found {p4_count}")
    if p5_count < 934:
        errors.append(f"Expected at least 934 Phase 5 exercises, found {p5_count}")
    if set(p5_core_deck_indices.keys()) != set(range(1, 701)):
        errors.append(
            "Phase 5 core Woodpecker deck must cover exact deckIndex 1..700 "
            f"(found {len(p5_core_deck_indices)} items)"
        )
    missing_p4_imbs = CANONICAL_SEVEN_IMBALANCES - p4_covered_imbalances
    if missing_p4_imbs:
        errors.append(
            f"Phase 4 catalog missing canonical imbalances: {sorted(missing_p4_imbs)}"
        )

    # Special Phase 3 gate contracts (REQ-ENDG-003): EG-3.3.6 & EG-3.4.6
    eg_336 = [
        ex
        for ex in catalog.exercises_by_module.get("eg_3_3_6", ())
        if isinstance(ex, Phase3ExerciseSpec)
    ]
    if len(eg_336) != 6:
        errors.append(f"module:eg_3_3_6: expected 6 Lucena/Philidor rounds, found {len(eg_336)}")
    else:
        win_conds = [
            ex.sandbox_config.win_condition
            for ex in eg_336
            if ex.sandbox_config is not None
        ]
        if win_conds != [
            "promotion",
            "hold_draw",
            "promotion",
            "hold_draw",
            "promotion",
            "hold_draw",
        ]:
            errors.append(
                f"module:eg_3_3_6: expected alternating Lucena/Philidor winConditions, "
                f"got {win_conds}"
            )
        for ex in eg_336:
            if ex.sandbox_config is None or not ex.sandbox_config.randomize_orientation:
                errors.append(
                    f"exercise:{ex.exercise_id}: eg_3_3_6 must enable randomizeOrientation"
                )
            if ex.sandbox_config is None or ex.sandbox_config.bot_level < 6:
                errors.append(
                    f"exercise:{ex.exercise_id}: eg_3_3_6 must use botLevel >= 6"
                )

    eg_346 = [
        ex
        for ex in catalog.exercises_by_module.get("eg_3_4_6", ())
        if isinstance(ex, Phase3ExerciseSpec)
    ]
    p3_boss_diag = sum(1 for ex in eg_346 if ex.mode == "PUZZLE_DIAGNOSTIC")
    p3_boss_sand = sum(1 for ex in eg_346 if ex.mode == "SANDBOX_DRILL")
    if (p3_boss_diag, p3_boss_sand) != (8, 4):
        errors.append(
            "module:eg_3_4_6: expected 8 PUZZLE_DIAGNOSTIC + 4 SANDBOX_DRILL items "
            f"(REQ-ENDG-003), got ({p3_boss_diag}, {p3_boss_sand})"
        )

    # Special Phase 4 gate contracts (REQ-IMB-001 / REQ-IMB-002 / REQ-IMB-003):
    # IM-4.4.5 (10 Move-12 Check-In items) & IM-4.4.6 (15 Boss items covering all 7 imbalances)
    im_445 = [
        ex
        for ex in catalog.exercises_by_module.get("im_4_4_5", ())
        if isinstance(ex, ImbalanceExerciseSpec)
    ]
    if len(im_445) != 10:
        errors.append(f"module:im_4_4_5: expected 10 Move-12 Check-In items, found {len(im_445)}")
    else:
        for ex in im_445:
            if ex.mode != "IMBALANCE_TAGGER" or ex.imbalance_config is None:
                errors.append(f"exercise:{ex.exercise_id}: im_4_4_5 requires IMBALANCE_TAGGER")
            elif len(ex.imbalance_config.primary_imbalances) != 2:
                errors.append(
                    f"exercise:{ex.exercise_id}: im_4_4_5 requires top-2 primaryImbalances"
                )
            if ex.time_limit_sec != 60:
                errors.append(
                    f"exercise:{ex.exercise_id}: im_4_4_5 requires timeLimitSec=60"
                )

    im_446 = [
        ex
        for ex in catalog.exercises_by_module.get("im_4_4_6", ())
        if isinstance(ex, ImbalanceExerciseSpec)
    ]
    if len(im_446) != 15:
        errors.append(f"module:im_4_4_6: expected 15 Boss exam items, found {len(im_446)}")
    else:
        boss_imbs: set[str] = set()
        for ex in im_446:
            if ex.mode != "IMBALANCE_TAGGER" or ex.imbalance_config is None:
                errors.append(f"exercise:{ex.exercise_id}: im_4_4_6 requires IMBALANCE_TAGGER")
                continue
            boss_imbs.update(ex.imbalance_config.primary_imbalances)
            if not ex.is_diagnostic or ex.hint_text is not None:
                errors.append(
                    f"exercise:{ex.exercise_id}: im_4_4_6 Boss must be diagnostic with zero hints"
                )
        missing_boss_imbs = CANONICAL_SEVEN_IMBALANCES - boss_imbs
        if missing_boss_imbs:
            errors.append(
                f"module:im_4_4_6: Boss exam missing canonical imbalances "
                f"{sorted(missing_boss_imbs)}"
            )

    # Special Phase 5 Woodpecker transfer & Lv 7 conversion contracts (REQ-WP-002 / REQ-WP-004)
    p5_unseen_band_modules: dict[str, int] = {
        "wp_5_3_5": 30,
        "wp_5_4_1": 15,
        "wp_5_4_3": 15,
        "wp_5_4_5": 8,
        "wp_5_4_6": 30,
    }
    for mod_id, expected_n in p5_unseen_band_modules.items():
        items = [
            ex
            for ex in catalog.exercises_by_module.get(mod_id, ())
            if isinstance(ex, WoodpeckerExerciseSpec)
        ]
        if len(items) < expected_n:
            errors.append(
                f"module:{mod_id}: expected >= {expected_n} unseen transfer items, "
                f"found {len(items)}"
            )
        for ex in items:
            if ex.batch != "transfer":
                errors.append(f"exercise:{ex.exercise_id}: {mod_id} requires batch='transfer'")
            if not (1500 <= ex.rating_band <= 1750):
                errors.append(
                    f"exercise:{ex.exercise_id}: {mod_id} ratingBand {ex.rating_band} "
                    "outside 1500..1750"
                )
            if ex.mode != "PUZZLE_DIAGNOSTIC" or ex.hint_text is not None:
                errors.append(
                    f"exercise:{ex.exercise_id}: {mod_id} requires zero-hint PUZZLE_DIAGNOSTIC"
                )

    wp_542 = [
        ex
        for ex in catalog.exercises_by_module.get("wp_5_4_2", ())
        if isinstance(ex, WoodpeckerExerciseSpec)
    ]
    if len(wp_542) != 10:
        errors.append(f"module:wp_5_4_2: expected 10 Clock Economy setups, found {len(wp_542)}")
    for ex in wp_542:
        if ex.sandbox_config is None or ex.sandbox_config.bot_level < 6:
            errors.append(f"exercise:{ex.exercise_id}: wp_5_4_2 requires SANDBOX_DRILL botLevel>=6")

    wp_544 = [
        ex
        for ex in catalog.exercises_by_module.get("wp_5_4_4", ())
        if isinstance(ex, WoodpeckerExerciseSpec)
    ]
    if len(wp_544) != 6:
        errors.append(f"module:wp_5_4_4: expected 6 Lv 7 Conversion setups, found {len(wp_544)}")
    for ex in wp_544:
        if ex.sandbox_config is None or ex.sandbox_config.bot_level != 7:
            errors.append(f"exercise:{ex.exercise_id}: wp_5_4_4 requires SANDBOX_DRILL botLevel=7")
        if ex.rating_band != 1650:
            errors.append(f"exercise:{ex.exercise_id}: wp_5_4_4 requires ratingBand=1650")

    if len(catalog.badges) != 32:
        errors.append(f"Expected exactly 32 badges, found {len(catalog.badges)}")
    family_counts: dict[str, int] = {}
    for badge in catalog.badges:
        family_counts[badge.family] = family_counts.get(badge.family, 0) + 1
        _check_bilingual_and_clean(
            f"badge:{badge.badge_id}.title",
            badge.title.en,
            badge.title.uk,
            errors,
        )
        _check_bilingual_and_clean(
            f"badge:{badge.badge_id}.description",
            badge.description.en,
            badge.description.uk,
            errors,
        )
    for fam in ("PHASE_GATE", "COGNITIVE_SKILL", "CONTINUITY_PROCESS", "STREAK_CADENCE"):
        if family_counts.get(fam, 0) != 8:
            errors.append(
                f"Badge family '{fam}': expected 8 badges, found {family_counts.get(fam, 0)}"
            )

    return errors


def validate_catalog_directory(catalog_dir: Path) -> tuple[CurriculumCatalog, list[str]]:
    """Load all static JSON catalog bundles from catalog_dir and run full validation."""
    catalog = load_curriculum_catalog_from_dir(catalog_dir)
    return catalog, validate_catalog(catalog)
