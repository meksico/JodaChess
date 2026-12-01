"""Domain schemas and canonical contracts for JodaChess."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from jodachess import __version__

APP_VERSION: str = __version__

LangCode = Literal["en", "uk"]
PersonaType = Literal["academy", "hustler"]
GameMode = Literal["sparring", "etude"]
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


class UserProfile(_CamelModel):
    """Authenticated user profile and coach preferences."""

    uid: str
    email: str
    display_name: str = Field(alias="displayName")
    is_admin: bool = Field(alias="isAdmin")
    preferred_lang: LangCode = Field(default="en", alias="preferredLang")
    preferred_persona: PersonaType = Field(default="academy", alias="preferredPersona")
    latest_scores_5d: Scores5D | None = Field(default=None, alias="latestScores5d")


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
    level: int = Field(default=1, ge=1, le=3)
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


class GameCreateRequest(_CamelModel):
    """Completed game submission payload."""

    mode: GameMode
    etude_id: str | None = Field(default=None, alias="etudeId")
    level: int = Field(default=1, ge=1, le=3)
    pgn: str
    scores_5d: Scores5D = Field(alias="scores5d")
    highlight_move: str = Field(default="", alias="highlightMove")
    turning_point: str = Field(default="", alias="turningPoint")


class GameRecord(_CamelModel):
    """Persisted game record."""

    game_id: str = Field(alias="gameId")
    uid: str
    mode: GameMode
    etude_id: str | None = Field(default=None, alias="etudeId")
    level: int = Field(default=1, ge=1, le=3)
    pgn: str
    scores_5d: Scores5D = Field(alias="scores5d")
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
    etude_id: str | None = Field(default=None, alias="etudeId")
    level: int = Field(default=1, ge=1, le=3)
    pgn: str
    scores_5d: Scores5D = Field(alias="scores5d")
    highlight_move: str = Field(default="", alias="highlightMove")
    turning_point: str = Field(default="", alias="turningPoint")
    saved_at: str = Field(alias="savedAt")
    reaction_count: int = Field(default=0, ge=0, alias="reactionCount")
    confusing_count: int = Field(default=0, ge=0, alias="confusingCount")
    pulse_rating: PulseRating | None = Field(default=None, alias="pulseRating")
    pulse_note: str = Field(default="", alias="pulseNote")


class AdminFeedbackKpis(_CamelModel):
    """Aggregated feedback metrics for the admin review dashboard."""

    total_events: int = Field(ge=0, alias="totalEvents")
    helpful_rate: float = Field(ge=0.0, le=1.0, alias="helpfulRate")
    just_right_count: int = Field(ge=0, alias="justRightCount")
    confusing_count: int = Field(ge=0, alias="confusingCount")
    total_games: int = Field(default=0, ge=0, alias="totalGames")


class AdminFeedbackResponse(_CamelModel):
    """Filtered admin feedback payload with KPIs, distributions, events, pulses, and games."""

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
