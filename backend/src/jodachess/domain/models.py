"""Domain schemas and canonical contracts for JodaChess."""

from __future__ import annotations

import re
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from jodachess import __version__

APP_VERSION: str = __version__

DEFAULT_ACTIVE_PHASE_ID: str = "phase_1"
DEFAULT_ACTIVE_MODULE_ID: str = "mg_1_1_1"

_PHASE_ID_RE: re.Pattern[str] = re.compile(r"^phase_[1-6]$")
_MODULE_ID_RE: re.Pattern[str] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{2,63}$")
_GAME_ID_RE: re.Pattern[str] = re.compile(r"^game-[0-9a-f]{12}$")

LangCode = Literal["en", "uk"]
PersonaType = Literal["academy", "hustler"]
UserRole = Literal["user", "admin"]
GameMode = Literal["sparring", "etude", "rapid_training", "sandbox"]
GameResult = Literal["win", "loss", "draw"]
CoachActor = Literal["player", "ai"]
CoachTrigger = Literal[
    "ai_move",
    "blunder",
    "missed",
    "brilliant",
    "hint",
    "why",
    "simpler",
    "routine",
]
CoachMode = Literal["gemini", "fallback", "skipped"]
ArrowColor = Literal["green", "amber", "red", "blue"]
FeedbackReaction = Literal[
    "helpful",
    "simpler",
    "arrows",
    "harder",
    "confusing",
]
PulseRating = Literal["too_easy", "just_right", "brain_fried"]
AdminFeedbackFilter = Literal["all", "confusing", "pulse"]


class _CamelModel(BaseModel):
    """Base Pydantic model supporting Python snake_case and JSON camelCase."""

    model_config = ConfigDict(populate_by_name=True)


class DependencyStatus(_CamelModel):
    """Installed package availability and resolved version."""

    available: bool
    version: str | None = None


class AdapterSelection(_CamelModel):
    """Active hexagonal adapter names configured for runtime."""

    auth: str
    storage: str
    coach: str


class HealthResponse(_CamelModel):
    """Diagnostic health check payload for screenshot-grade troubleshooting."""

    status: Literal["ok"] = "ok"
    version: str
    python_executable: str = Field(alias="pythonExecutable")
    python_version: str = Field(alias="pythonVersion")
    platform: str
    adapters: AdapterSelection
    dependencies: dict[str, DependencyStatus]
    workspace: str
    timestamp: str


class FirebaseWebConfig(_CamelModel):
    """Public Firebase Web SDK config exposed to the SPA for Google Sign-In."""

    api_key: str = Field(alias="apiKey")
    auth_domain: str = Field(alias="authDomain")
    project_id: str = Field(alias="projectId")
    app_id: str | None = Field(default=None, alias="appId")


class AuthConfigResponse(_CamelModel):
    """Public runtime auth provider settings for SPA boot."""

    auth_provider: Literal["dev", "firebase"] = Field(alias="authProvider")
    firebase_config: FirebaseWebConfig | None = Field(
        default=None,
        alias="firebaseConfig",
    )


class ErrorResponse(_CamelModel):
    """Structured error payload with optional full traceback in non-prod."""

    error: str
    detail: str
    timestamp: str
    traceback: str | None = None


class Scores5D(_CamelModel):
    """Deterministic 5-dimensional post-game skill scores (0-100)."""

    material: int = Field(ge=0, le=100)
    tactics: int = Field(ge=0, le=100)
    calculation: int = Field(ge=0, le=100)
    king_safety: int = Field(ge=0, le=100, alias="kingSafety")
    tempo: int = Field(ge=0, le=100)


def _validate_iana_timezone(value: str) -> str:
    """Validate that a string is a recognized IANA timezone identifier."""
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Timezone must be a non-empty IANA timezone string.")
    try:
        ZoneInfo(cleaned)
    except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
        raise ValueError(f"Invalid IANA timezone '{value}'.") from exc
    return cleaned


def _validate_rest_days(value: list[int]) -> list[int]:
    """Validate 1-2 unique weekly rest-day indices in 0..6 (0=Mon..6=Sun)."""
    if not (1 <= len(value) <= 2):
        raise ValueError("restDays must contain between 1 and 2 weekly rest days.")
    cleaned: list[int] = []
    seen: set[int] = set()
    for day in value:
        if isinstance(day, bool) or not isinstance(day, int) or not (0 <= day <= 6):
            raise ValueError("Each rest day must be an integer between 0 (Mon) and 6 (Sun).")
        if day in seen:
            raise ValueError("restDays must not contain duplicate weekday indices.")
        seen.add(day)
        cleaned.append(day)
    return sorted(cleaned)


def _validate_phase_id(value: str) -> str:
    """Validate canonical curriculum phase identifier (phase_1..phase_6)."""
    cleaned = value.strip()
    if not _PHASE_ID_RE.match(cleaned):
        raise ValueError(f"Invalid activePhaseId '{value}'; expected phase_1..phase_6.")
    return cleaned


def _validate_module_id(value: str) -> str:
    """Validate curriculum module identifier."""
    cleaned = value.strip()
    if not _MODULE_ID_RE.match(cleaned):
        raise ValueError(f"Invalid moduleId '{value}'.")
    return cleaned


def _validate_server_game_id(value: str) -> str:
    """Validate server-issued game identifier (game-<12hex>)."""
    cleaned = value.strip()
    if not _GAME_ID_RE.match(cleaned):
        raise ValueError(
            f"Invalid gameId '{value}'; expected server-issued 'game-<12hex>'."
        )
    return cleaned


class UserSettings(_CamelModel):
    """Player schedule, timezone, and fatigue preferences (STRK-01..06)."""

    timezone: str = "UTC"
    rest_days: list[int] = Field(default_factory=lambda: [6], alias="restDays")
    daily_goal_min: int = Field(default=20, ge=5, le=180, alias="dailyGoalMin")
    fatigue_cap_min: int = Field(default=90, ge=30, le=240, alias="fatigueCapMin")

    @field_validator("timezone")
    @classmethod
    def _check_timezone(cls, value: str) -> str:
        """Ensure timezone is a valid IANA identifier."""
        return _validate_iana_timezone(value)

    @field_validator("rest_days", mode="before")
    @classmethod
    def _check_rest_days_raw(cls, value: object) -> object:
        """Reject boolean elements before Pydantic coerces bool to int."""
        if isinstance(value, list) and any(isinstance(item, bool) for item in value):
            raise ValueError("Each rest day must be an integer between 0 (Mon) and 6 (Sun).")
        return value

    @field_validator("rest_days")
    @classmethod
    def _check_rest_days(cls, value: list[int]) -> list[int]:
        """Ensure restDays has 1-2 unique weekday integers in 0..6."""
        return _validate_rest_days(value)


class UserSettingsPatch(_CamelModel):
    """Partial update payload for UserSettings via PATCH /api/me."""

    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    timezone: str | None = None
    rest_days: list[int] | None = Field(default=None, alias="restDays")
    daily_goal_min: int | None = Field(default=None, ge=5, le=180, alias="dailyGoalMin")
    fatigue_cap_min: int | None = Field(default=None, ge=30, le=240, alias="fatigueCapMin")

    @field_validator("timezone")
    @classmethod
    def _check_timezone(cls, value: str | None) -> str | None:
        """Validate optional timezone update."""
        if value is None:
            return None
        return _validate_iana_timezone(value)

    @field_validator("rest_days", mode="before")
    @classmethod
    def _check_rest_days_raw(cls, value: object) -> object:
        """Reject boolean elements before Pydantic coerces bool to int."""
        if isinstance(value, list) and any(isinstance(item, bool) for item in value):
            raise ValueError("Each rest day must be an integer between 0 (Mon) and 6 (Sun).")
        return value

    @field_validator("rest_days")
    @classmethod
    def _check_rest_days(cls, value: list[int] | None) -> list[int] | None:
        """Validate optional restDays update."""
        if value is None:
            return None
        return _validate_rest_days(value)

    def apply_to(self, current: UserSettings) -> UserSettings:
        """Merge provided non-None fields onto an existing UserSettings object."""
        updates: dict[str, object] = {}
        if self.timezone is not None:
            updates["timezone"] = self.timezone
        if self.rest_days is not None:
            updates["rest_days"] = self.rest_days
        if self.daily_goal_min is not None:
            updates["daily_goal_min"] = self.daily_goal_min
        if self.fatigue_cap_min is not None:
            updates["fatigue_cap_min"] = self.fatigue_cap_min
        return current.model_copy(update=updates)


class UserProfile(_CamelModel):
    """Authenticated user profile, active curriculum pointers, and settings."""

    uid: str
    email: str
    display_name: str = Field(alias="displayName")
    is_admin: bool = Field(alias="isAdmin")
    role: UserRole = "user"
    preferred_lang: LangCode = Field(default="en", alias="preferredLang")
    preferred_persona: PersonaType = Field(default="academy", alias="preferredPersona")
    active_phase_id: str = Field(default=DEFAULT_ACTIVE_PHASE_ID, alias="activePhaseId")
    active_module_id: str = Field(default=DEFAULT_ACTIVE_MODULE_ID, alias="activeModuleId")
    latest_scores_5d: Scores5D | None = Field(default=None, alias="latestScores5d")
    settings: UserSettings = Field(default_factory=UserSettings)

    @model_validator(mode="after")
    def _sync_role_from_is_admin(self) -> UserProfile:
        """Keep read-only role strictly synchronized with server-derived isAdmin."""
        self.role = "admin" if self.is_admin else "user"
        return self


class UserProfilePatchRequest(_CamelModel):
    """Validated PATCH /api/me payload; rejects privileged or unknown fields."""

    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    preferred_lang: LangCode | None = Field(default=None, alias="preferredLang")
    preferred_persona: PersonaType | None = Field(default=None, alias="preferredPersona")
    active_phase_id: str | None = Field(default=None, alias="activePhaseId")
    active_module_id: str | None = Field(default=None, alias="activeModuleId")
    settings: UserSettingsPatch | None = None

    @field_validator("active_phase_id")
    @classmethod
    def _check_phase_id(cls, value: str | None) -> str | None:
        """Validate optional activePhaseId update."""
        if value is None:
            return None
        return _validate_phase_id(value)

    @field_validator("active_module_id")
    @classmethod
    def _check_module_id(cls, value: str | None) -> str | None:
        """Validate optional activeModuleId update."""
        if value is None:
            return None
        return _validate_module_id(value)

    def apply_to(self, current: UserProfile) -> UserProfile:
        """Apply validated preference and settings mutations to a UserProfile."""
        updates: dict[str, object] = {}
        if self.preferred_lang is not None:
            updates["preferred_lang"] = self.preferred_lang
        if self.preferred_persona is not None:
            updates["preferred_persona"] = self.preferred_persona
        if self.active_phase_id is not None:
            updates["active_phase_id"] = self.active_phase_id
        if self.active_module_id is not None:
            updates["active_module_id"] = self.active_module_id
        if self.settings is not None:
            updates["settings"] = self.settings.apply_to(current.settings)
        return current.model_copy(update=updates)


class ArrowHint(_CamelModel):
    """Directional SVG board arrow coordinate pair."""

    from_square: str = Field(alias="from")
    to_square: str = Field(alias="to")
    color: ArrowColor = "green"


class AttackerDefenderInfo(_CamelModel):
    """Square attacker vs. defender tally."""

    square: str
    attackers: int = Field(ge=0)
    defenders: int = Field(ge=0)


class TacticalFacts(_CamelModel):
    """Deterministic engine facts passed from browser chess.js/stockfish."""

    material_balance: int = Field(default=0, alias="materialBalance")
    cp_delta: int = Field(default=0, alias="cpDelta")
    hanging_squares: list[str] = Field(default_factory=list, alias="hangingSquares")
    attacker_defender: AttackerDefenderInfo | None = Field(
        default=None,
        alias="attackerDefender",
    )
    best_move: str | None = Field(default=None, alias="bestMove")
    arrows: list[ArrowHint] = Field(default_factory=list)
    motif: str | None = None
    captured_value: int = Field(default=0, ge=0, alias="capturedValue")
    best_move_san: str | None = Field(default=None, alias="bestMoveSan")
    best_move_cp_gap: int = Field(default=0, ge=0, alias="bestMoveCpGap")
    allows_mate_in_1: bool = Field(default=False, alias="allowsMateIn1")
    fork_targets: list[str] = Field(default_factory=list, alias="forkTargets")
    hanging_piece_max_value: int = Field(default=0, ge=0, alias="hangingPieceMaxValue")


class CoachCommentRequest(_CamelModel):
    """Grounded coach narration request payload."""

    fen: str
    move_san: str = Field(alias="moveSan")
    actor: CoachActor
    trigger: CoachTrigger
    persona: PersonaType = "academy"
    lang: LangCode = "en"
    level: int = Field(default=1, ge=1, le=8)
    tactical_facts: TacticalFacts = Field(
        default_factory=TacticalFacts,
        alias="tacticalFacts",
    )


class CoachCommentResponse(_CamelModel):
    """Grounded coach narration response payload."""

    text: str
    simpler_text: str = Field(alias="simplerText")
    mode: CoachMode
    arrows: list[ArrowHint]
    latency_ms: int = Field(ge=0, alias="latencyMs")
    triggered: bool = True
    skip_reason: str | None = Field(default=None, alias="skipReason")
    fallback_reason: str | None = Field(default=None, alias="fallbackReason")


class SelfReviewPayload(_CamelModel):
    """Unassisted post-game self-review telemetry (STRK-08 / ACH-PR-02)."""

    unassisted_notes: str = Field(default="", alias="unassistedNotes")
    turning_points: list[str] = Field(default_factory=list, alias="turningPoints")
    move12_imbalances: list[str] = Field(default_factory=list, alias="move12Imbalances")
    word_count: int = Field(default=0, ge=0, alias="wordCount")
    variation_count: int = Field(default=0, ge=0, alias="variationCount")
    completed_before_engine: bool = Field(default=False, alias="completedBeforeEngine")

    @model_validator(mode="after")
    def _derive_word_count_if_omitted(self) -> SelfReviewPayload:
        """Auto-compute wordCount from unassistedNotes when omitted by caller."""
        if "word_count" not in self.model_fields_set and self.unassisted_notes.strip():
            self.word_count = len(self.unassisted_notes.split())
        return self


class GameSessionCreateRequest(_CamelModel):
    """Request payload for server-issued early game session allocation."""

    mode: GameMode = "sparring"
    module_id: str | None = Field(default=None, alias="moduleId")
    etude_id: str | None = Field(default=None, alias="etudeId")
    level: int = Field(default=1, ge=1, le=8)
    time_control: str | None = Field(default=None, alias="timeControl")

    @field_validator("module_id")
    @classmethod
    def _check_module_id(cls, value: str | None) -> str | None:
        """Validate optional moduleId reference."""
        if value is None:
            return None
        return _validate_module_id(value)


class GameSessionResponse(_CamelModel):
    """Server-issued game session identifier for reaction and pulse linkage."""

    game_id: str = Field(alias="gameId")
    uid: str
    mode: GameMode
    module_id: str | None = Field(default=None, alias="moduleId")
    etude_id: str | None = Field(default=None, alias="etudeId")
    level: int = Field(default=1, ge=1, le=8)
    time_control: str | None = Field(default=None, alias="timeControl")
    issued_at: str = Field(alias="issuedAt")


class GameCreateRequest(_CamelModel):
    """Completed game submission payload (v0.1.15 + v0.2.0 extended telemetry)."""

    game_id: str | None = Field(default=None, alias="gameId")
    mode: GameMode
    module_id: str | None = Field(default=None, alias="moduleId")
    etude_id: str | None = Field(default=None, alias="etudeId")
    level: int = Field(default=1, ge=1, le=8)
    time_control: str | None = Field(default=None, alias="timeControl")
    result: GameResult | None = None
    moves_count: int = Field(default=0, ge=0, alias="movesCount")
    resigned_at_move: int | None = Field(default=None, ge=1, alias="resignedAtMove")
    min_clock_remaining_sec: int | None = Field(
        default=None,
        ge=0,
        alias="minClockRemainingSec",
    )
    void_disconnect: bool = Field(default=False, alias="voidDisconnect")
    pgn: str
    scores_5d: Scores5D = Field(alias="scores5d")
    self_review: SelfReviewPayload | None = Field(default=None, alias="selfReview")
    highlight_move: str = Field(default="", alias="highlightMove")
    turning_point: str = Field(default="", alias="turningPoint")

    @field_validator("game_id")
    @classmethod
    def _check_game_id(cls, value: str | None) -> str | None:
        """Validate optional server-issued gameId format."""
        if value is None:
            return None
        return _validate_server_game_id(value)

    @field_validator("module_id")
    @classmethod
    def _check_module_id(cls, value: str | None) -> str | None:
        """Validate optional static catalog moduleId format."""
        if value is None:
            return None
        return _validate_module_id(value)


class GameRecord(_CamelModel):
    """Persisted game record with v0.1.15 backward-compatible defaults."""

    game_id: str = Field(alias="gameId")
    uid: str
    mode: GameMode
    module_id: str | None = Field(default=None, alias="moduleId")
    etude_id: str | None = Field(default=None, alias="etudeId")
    level: int = Field(default=1, ge=1, le=8)
    time_control: str | None = Field(default=None, alias="timeControl")
    result: GameResult | None = None
    moves_count: int = Field(default=0, ge=0, alias="movesCount")
    resigned_at_move: int | None = Field(default=None, ge=1, alias="resignedAtMove")
    min_clock_remaining_sec: int | None = Field(
        default=None,
        ge=0,
        alias="minClockRemainingSec",
    )
    void_disconnect: bool = Field(default=False, alias="voidDisconnect")
    pgn: str
    scores_5d: Scores5D = Field(alias="scores5d")
    self_review: SelfReviewPayload | None = Field(default=None, alias="selfReview")
    highlight_move: str = Field(default="", alias="highlightMove")
    turning_point: str = Field(default="", alias="turningPoint")
    saved_at: str = Field(alias="savedAt")


class GameCreateResponse(_CamelModel):
    """Response returned after persisting a completed game."""

    game_id: str = Field(alias="gameId")
    saved_at: str = Field(alias="savedAt")


class FeedbackReactionRequest(_CamelModel):
    """In-move micro-feedback reaction payload."""

    game_id: str = Field(alias="gameId")
    fen: str
    move_san: str = Field(alias="moveSan")
    persona: PersonaType
    lang: LangCode
    coach_text: str = Field(alias="coachText")
    reaction: FeedbackReaction


class FeedbackEvent(_CamelModel):
    """Stored micro-feedback reaction record."""

    event_id: str = Field(alias="eventId")
    uid: str
    user_email: str | None = Field(default=None, alias="userEmail")
    game_id: str = Field(alias="gameId")
    fen: str
    move_san: str = Field(alias="moveSan")
    persona: PersonaType
    lang: LangCode
    coach_text: str = Field(alias="coachText")
    reaction: FeedbackReaction
    created_at: str = Field(alias="createdAt")


class FeedbackReactionResponse(_CamelModel):
    """Response returned after logging a reaction."""

    event_id: str = Field(alias="eventId")


class FeedbackPulseRequest(_CamelModel):
    """5-second post-game difficulty pulse submission."""

    game_id: str = Field(alias="gameId")
    rating: PulseRating
    note: str = ""


class PulseRecord(_CamelModel):
    """Stored post-game pulse record."""

    pulse_id: str = Field(alias="pulseId")
    uid: str
    user_email: str | None = Field(default=None, alias="userEmail")
    game_id: str = Field(alias="gameId")
    rating: PulseRating
    note: str
    created_at: str = Field(alias="createdAt")


class FeedbackPulseResponse(_CamelModel):
    """Response returned after logging a post-game pulse."""

    pulse_id: str = Field(alias="pulseId")


class ReactionCounts(_CamelModel):
    """Aggregated micro-feedback counts across all 5 reaction chips."""

    helpful: int = Field(default=0, ge=0)
    simpler: int = Field(default=0, ge=0)
    arrows: int = Field(default=0, ge=0)
    harder: int = Field(default=0, ge=0)
    confusing: int = Field(default=0, ge=0)


class PulseDistribution(_CamelModel):
    """Aggregated post-game 5-second pulse distribution."""

    too_easy: int = Field(default=0, ge=0, alias="tooEasy")
    just_right: int = Field(default=0, ge=0, alias="justRight")
    brain_fried: int = Field(default=0, ge=0, alias="brainFried")


class AdminGameTranscript(_CamelModel):
    """Saved game transcript enriched with player and feedback telemetry."""

    game_id: str = Field(alias="gameId")
    uid: str
    user_email: str | None = Field(default=None, alias="userEmail")
    mode: GameMode
    module_id: str | None = Field(default=None, alias="moduleId")
    etude_id: str | None = Field(default=None, alias="etudeId")
    level: int = Field(default=1, ge=1, le=8)
    time_control: str | None = Field(default=None, alias="timeControl")
    result: GameResult | None = None
    moves_count: int = Field(default=0, ge=0, alias="movesCount")
    pgn: str
    scores_5d: Scores5D = Field(alias="scores5d")
    highlight_move: str = Field(default="", alias="highlightMove")
    turning_point: str = Field(default="", alias="turningPoint")
    saved_at: str = Field(alias="savedAt")
    reaction_count: int = Field(default=0, ge=0, alias="reactionCount")
    confusing_count: int = Field(default=0, ge=0, alias="confusingCount")
    pulse_rating: PulseRating | None = Field(default=None, alias="pulseRating")
    pulse_note: str = Field(default="", alias="pulseNote")


class AdminFeedbackCounters(_CamelModel):
    """Pre-aggregated KPI counters stored in system_counters/admin_feedback."""

    total_events: int = Field(default=0, ge=0, alias="totalEvents")
    reaction_counts: ReactionCounts = Field(
        default_factory=ReactionCounts,
        alias="reactionCounts",
    )
    pulse_distribution: PulseDistribution = Field(
        default_factory=PulseDistribution,
        alias="pulseDistribution",
    )
    total_games: int = Field(default=0, ge=0, alias="totalGames")
    updated_at: str = Field(default="", alias="updatedAt")


class AdminFeedbackKpis(_CamelModel):
    """Aggregated feedback metrics for the admin review dashboard."""

    total_events: int = Field(ge=0, alias="totalEvents")
    helpful_rate: float = Field(ge=0.0, le=1.0, alias="helpfulRate")
    just_right_count: int = Field(ge=0, alias="justRightCount")
    confusing_count: int = Field(ge=0, alias="confusingCount")
    total_games: int = Field(default=0, ge=0, alias="totalGames")


class AdminFeedbackResponse(_CamelModel):
    """Filtered, bounded admin feedback payload with KPIs, distributions, items, and cursor."""

    kpis: AdminFeedbackKpis
    reaction_counts: ReactionCounts = Field(
        default_factory=ReactionCounts,
        alias="reactionCounts",
    )
    pulse_distribution: PulseDistribution = Field(
        default_factory=PulseDistribution,
        alias="pulseDistribution",
    )
    events: list[FeedbackEvent]
    pulses: list[PulseRecord]
    games: list[AdminGameTranscript] = Field(default_factory=list)
    next_cursor: str | None = Field(default=None, alias="nextCursor")
    limit: int = Field(default=25, ge=1, le=100)
    from_date: str | None = Field(default=None, alias="fromDate")
