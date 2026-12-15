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
_SESSION_ID_RE: re.Pattern[str] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{5,95}$")
_EXERCISE_ID_RE: re.Pattern[str] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{2,95}$")
_UCI_MOVE_RE: re.Pattern[str] = re.compile(r"^[a-h][1-8][a-h][1-8][qrbn]?$")

LangCode = Literal["en", "uk"]
PersonaType = Literal["academy", "hustler"]
UserRole = Literal["user", "admin"]
GameMode = Literal["sparring", "etude", "rapid_training", "sandbox"]
GameResult = Literal["win", "loss", "draw"]
ModuleProgressStatus = Literal["locked", "unlocked", "in_progress", "cooldown", "mastered"]
CurriculumSessionType = Literal["standard", "woodpecker_sprint"]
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
DiaryModeFilter = Literal["all", "rapid_training", "sparring"]
AchievementFamily = Literal[
    "PHASE_GATE",
    "COGNITIVE_SKILL",
    "CONTINUITY_PROCESS",
    "STREAK_CADENCE",
]
AchievementTierRank = Literal["BRONZE", "SILVER", "GOLD", "MASTER"]
WoodpeckerCycleStatus = Literal["in_progress", "completed", "expired"]
ExamSessionStatus = Literal["in_progress", "submitted"]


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
    code: str | None = None
    details: dict[str, object] | None = None


class Scores5D(_CamelModel):
    """Deterministic 5-dimensional post-game skill scores (0-100)."""

    material: int = Field(ge=0, le=100)
    tactics: int = Field(ge=0, le=100)
    calculation: int = Field(ge=0, le=100)
    king_safety: int = Field(ge=0, le=100, alias="kingSafety")
    tempo: int = Field(ge=0, le=100)


LEGACY_IANA_TIMEZONE_ALIASES: dict[str, str] = {
    # Europe
    "Europe/Kiev": "Europe/Kyiv",
    "Europe/Uzhgorod": "Europe/Kyiv",
    "Europe/Zaporozhye": "Europe/Kyiv",
    "Europe/Tiraspol": "Europe/Chisinau",
    "Europe/Nicosia": "Asia/Nicosia",
    "Europe/Belfast": "Europe/London",
    "GB": "Europe/London",
    "GB-Eire": "Europe/London",
    "Eire": "Europe/Dublin",
    "Portugal": "Europe/Lisbon",
    "Poland": "Europe/Warsaw",
    "Iceland": "Atlantic/Reykjavik",
    "Turkey": "Europe/Istanbul",
    "Asia/Istanbul": "Europe/Istanbul",
    "Atlantic/Faeroe": "Atlantic/Faroe",
    "Atlantic/Jan_Mayen": "Arctic/Longyearbyen",
    # Asia
    "Asia/Calcutta": "Asia/Kolkata",
    "Asia/Saigon": "Asia/Ho_Chi_Minh",
    "Asia/Katmandu": "Asia/Kathmandu",
    "Asia/Rangoon": "Asia/Yangon",
    "Asia/Dacca": "Asia/Dhaka",
    "Asia/Thimbu": "Asia/Thimphu",
    "Asia/Ashkhabad": "Asia/Ashgabat",
    "Asia/Chungking": "Asia/Shanghai",
    "Asia/Chongqing": "Asia/Shanghai",
    "Asia/Harbin": "Asia/Shanghai",
    "PRC": "Asia/Shanghai",
    "Asia/Kashgar": "Asia/Urumqi",
    "Asia/Macao": "Asia/Macau",
    "Asia/Tel_Aviv": "Asia/Jerusalem",
    "Israel": "Asia/Jerusalem",
    "Asia/Ujung_Pandang": "Asia/Makassar",
    "Asia/Ulan_Bator": "Asia/Ulaanbaatar",
    "Asia/Choibalsan": "Asia/Ulaanbaatar",
    "Hongkong": "Asia/Hong_Kong",
    "Japan": "Asia/Tokyo",
    "ROK": "Asia/Seoul",
    "ROC": "Asia/Taipei",
    "Singapore": "Asia/Singapore",
    "Iran": "Asia/Tehran",
    # Americas
    "America/Buenos_Aires": "America/Argentina/Buenos_Aires",
    "America/Catamarca": "America/Argentina/Catamarca",
    "America/Cordoba": "America/Argentina/Cordoba",
    "America/Rosario": "America/Argentina/Cordoba",
    "America/Jujuy": "America/Argentina/Jujuy",
    "America/Mendoza": "America/Argentina/Mendoza",
    "America/Godthab": "America/Nuuk",
    "America/Indianapolis": "America/Indiana/Indianapolis",
    "America/Fort_Wayne": "America/Indiana/Indianapolis",
    "US/East-Indiana": "America/Indiana/Indianapolis",
    "America/Knox_IN": "America/Indiana/Knox",
    "US/Indiana-Starke": "America/Indiana/Knox",
    "America/Louisville": "America/Kentucky/Louisville",
    "America/Montreal": "America/Toronto",
    "America/Nipigon": "America/Toronto",
    "America/Thunder_Bay": "America/Toronto",
    "Canada/Eastern": "America/Toronto",
    "America/Pangnirtung": "America/Iqaluit",
    "America/Rainy_River": "America/Winnipeg",
    "Canada/Central": "America/Winnipeg",
    "America/Santa_Isabel": "America/Tijuana",
    "America/Ensenada": "America/Tijuana",
    "Mexico/BajaNorte": "America/Tijuana",
    "America/Shiprock": "America/Denver",
    "US/Mountain": "America/Denver",
    "America/Yellowknife": "America/Edmonton",
    "Canada/Mountain": "America/Edmonton",
    "America/Porto_Acre": "America/Rio_Branco",
    "Brazil/Acre": "America/Rio_Branco",
    "America/Virgin": "America/Puerto_Rico",
    "America/Atka": "America/Adak",
    "America/Coral_Harbour": "America/Atikokan",
    "US/Eastern": "America/New_York",
    "US/Central": "America/Chicago",
    "US/Pacific": "America/Los_Angeles",
    "US/Alaska": "America/Anchorage",
    "US/Hawaii": "Pacific/Honolulu",
    "Pacific/Johnston": "Pacific/Honolulu",
    "US/Arizona": "America/Phoenix",
    "US/Michigan": "America/Detroit",
    "US/Samoa": "Pacific/Pago_Pago",
    "Pacific/Samoa": "Pacific/Pago_Pago",
    "Canada/Pacific": "America/Vancouver",
    "Canada/Atlantic": "America/Halifax",
    "Canada/Newfoundland": "America/St_Johns",
    "Canada/Saskatchewan": "America/Regina",
    "Canada/Yukon": "America/Whitehorse",
    "Mexico/General": "America/Mexico_City",
    "Mexico/BajaSur": "America/Mazatlan",
    "Brazil/East": "America/Sao_Paulo",
    "Brazil/West": "America/Manaus",
    "Brazil/DeNoronha": "America/Noronha",
    "Chile/Continental": "America/Santiago",
    "Chile/EasterIsland": "Pacific/Easter",
    "Cuba": "America/Havana",
    "Jamaica": "America/Jamaica",
    # Africa / Australia / Pacific / UTC
    "Africa/Asmera": "Africa/Asmara",
    "Africa/Timbuktu": "Africa/Bamako",
    "Egypt": "Africa/Cairo",
    "Libya": "Africa/Tripoli",
    "Australia/ACT": "Australia/Sydney",
    "Australia/Canberra": "Australia/Sydney",
    "Australia/NSW": "Australia/Sydney",
    "Australia/LHI": "Australia/Lord_Howe",
    "Australia/North": "Australia/Darwin",
    "Australia/Queensland": "Australia/Brisbane",
    "Australia/South": "Australia/Adelaide",
    "Australia/Tasmania": "Australia/Hobart",
    "Australia/Currie": "Australia/Hobart",
    "Australia/Victoria": "Australia/Melbourne",
    "Australia/West": "Australia/Perth",
    "Australia/Yancowinna": "Australia/Broken_Hill",
    "NZ": "Pacific/Auckland",
    "NZ-CHAT": "Pacific/Chatham",
    "Pacific/Enderbury": "Pacific/Kanton",
    "Pacific/Ponape": "Pacific/Pohnpei",
    "Pacific/Truk": "Pacific/Chuuk",
    "Pacific/Yap": "Pacific/Chuuk",
    "Etc/UTC": "UTC",
    "Etc/UCT": "UTC",
    "Etc/Universal": "UTC",
    "Etc/Zulu": "UTC",
    "UCT": "UTC",
    "Universal": "UTC",
    "Zulu": "UTC",
    "GMT": "UTC",
    "Etc/GMT": "UTC",
    "Etc/GMT+0": "UTC",
    "Etc/GMT-0": "UTC",
    "Etc/GMT0": "UTC",
    "Greenwich": "UTC",
}


def canonicalize_iana_timezone(value: str) -> str:
    """Normalize whitespace and map legacy IANA backward links to canonical IDs."""
    cleaned = value.strip()
    if not cleaned:
        return ""
    return LEGACY_IANA_TIMEZONE_ALIASES.get(cleaned, cleaned)


def _validate_iana_timezone(value: str) -> str:
    """Validate and canonicalize a recognized IANA timezone identifier."""
    canonical = canonicalize_iana_timezone(value)
    if not canonical:
        raise ValueError("Timezone must be a non-empty IANA timezone string.")
    try:
        ZoneInfo(canonical)
    except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
        raise ValueError(f"Invalid IANA timezone '{value}'.") from exc
    return canonical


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


def _validate_session_id(value: str) -> str:
    """Validate idempotent curriculum session identifier (#35, REQ-CURR-003)."""
    cleaned = value.strip()
    if not _SESSION_ID_RE.match(cleaned):
        raise ValueError(
            f"Invalid sessionId '{value}'; expected 6-96 safe identifier characters."
        )
    return cleaned


def _validate_exercise_id(value: str) -> str:
    """Validate curriculum exercise identifier."""
    cleaned = value.strip()
    if not _EXERCISE_ID_RE.match(cleaned):
        raise ValueError(f"Invalid exerciseId '{value}'.")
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
    duration_sec: int | None = Field(default=None, ge=0, le=28800, alias="durationSec")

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
    streak_delta: StreakDeltaSummary | None = Field(default=None, alias="streakDelta")
    newly_unlocked_badges: list[NewlyUnlockedBadge] = Field(
        default_factory=list,
        alias="newlyUnlockedBadges",
    )
    unlocked_phase_ids: list[str] = Field(
        default_factory=list,
        alias="unlockedPhaseIds",
    )


class AnnotatedDiaryResponse(_CamelModel):
    """Paginated response contract for GET /api/games/diary (#84, REQ-UX-010)."""

    items: list[GameRecord] = Field(default_factory=list)
    total: int = Field(default=0, ge=0)
    qualified_count: int = Field(default=0, ge=0, alias="qualifiedCount")
    move12_count: int = Field(default=0, ge=0, alias="move12Count")
    limit: int = Field(default=10, ge=1, le=50)
    next_cursor: str | None = Field(default=None, alias="nextCursor")
    has_more: bool = Field(default=False, alias="hasMore")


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


class UserModuleProgress(_CamelModel):
    """Per-user curriculum module mastery, streak, and idempotency state (#35, REQ-CURR-003)."""

    uid: str
    module_id: str = Field(alias="moduleId")
    phase_id: str = Field(alias="phaseId")
    status: ModuleProgressStatus = "locked"
    best_score_100: int = Field(default=0, ge=0, le=100, alias="bestScore100")
    stars: int = Field(default=0, ge=0, le=3)
    current_streak: int = Field(default=0, ge=0, alias="currentStreak")
    best_streak: int = Field(default=0, ge=0, alias="bestStreak")
    attempts_count: int = Field(default=0, ge=0, alias="attemptsCount")
    last_session_id: str | None = Field(default=None, alias="lastSessionId")
    cooldown_until: str | None = Field(default=None, alias="cooldownUntil")
    completed_at: str | None = Field(default=None, alias="completedAt")
    updated_at: str = Field(default="", alias="updatedAt")

    @field_validator("phase_id")
    @classmethod
    def _check_phase_id(cls, value: str) -> str:
        """Enforce canonical phase_1..phase_6 identifier."""
        return _validate_phase_id(value)

    @field_validator("module_id")
    @classmethod
    def _check_module_id(cls, value: str) -> str:
        """Enforce valid module identifier."""
        return _validate_module_id(value)


class UserExerciseState(_CamelModel):
    """Per-user Mistake Vault exercise record written only when missed/slow/flagged (#35)."""

    uid: str
    exercise_id: str = Field(alias="exerciseId")
    module_id: str = Field(alias="moduleId")
    attempts_count: int = Field(default=0, ge=0, alias="attemptsCount")
    solved_count: int = Field(default=0, ge=0, alias="solvedCount")
    blunder_count: int = Field(default=0, ge=0, alias="blunderCount")
    avg_solve_time_ms: int = Field(default=0, ge=0, alias="avgSolveTimeMs")
    streak_count: int = Field(default=0, ge=0, alias="streakCount")
    in_mistake_vault: bool = Field(default=False, alias="inMistakeVault")
    last_attempt_at: str = Field(default="", alias="lastAttemptAt")
    next_review_at: str | None = Field(default=None, alias="nextReviewAt")

    @field_validator("exercise_id")
    @classmethod
    def _check_exercise_id(cls, value: str) -> str:
        """Enforce valid exercise identifier."""
        return _validate_exercise_id(value)

    @field_validator("module_id")
    @classmethod
    def _check_module_id(cls, value: str) -> str:
        """Enforce valid module identifier."""
        return _validate_module_id(value)


class CurriculumExerciseAttempt(_CamelModel):
    """Single exercise outcome submitted inside POST /api/curriculum/sessions (#35)."""

    exercise_id: str = Field(alias="exerciseId")
    solved: bool
    mistakes_count: int = Field(default=0, ge=0, alias="mistakesCount")
    hints_used: int = Field(default=0, ge=0, alias="hintsUsed")
    solve_time_ms: int = Field(default=0, ge=0, alias="solveTimeMs")
    timed_out: bool = Field(default=False, alias="timedOut")
    blundered: bool = Field(default=False, alias="blundered")
    flagged_for_vault: bool = Field(default=False, alias="flaggedForVault")
    points_earned: int | None = Field(default=None, ge=0, le=100, alias="pointsEarned")
    max_points: int | None = Field(default=None, ge=1, le=100, alias="maxPoints")
    submitted_uci_moves: list[str] | None = Field(
        default=None,
        alias="submittedUciMoves",
    )
    moves_played: int | None = Field(default=None, ge=0, alias="movesPlayed")
    par_moves: int | None = Field(default=None, ge=1, alias="parMoves")

    @field_validator("exercise_id")
    @classmethod
    def _check_exercise_id(cls, value: str) -> str:
        """Enforce valid exercise identifier."""
        return _validate_exercise_id(value)

    @field_validator("submitted_uci_moves")
    @classmethod
    def _check_submitted_uci_moves(cls, value: list[str] | None) -> list[str] | None:
        """Validate optional UCI moves submitted for LESSON_EXAM partial-credit grading."""
        if value is None:
            return None
        cleaned: list[str] = []
        for move in value:
            norm = move.strip().lower()
            if not _UCI_MOVE_RE.match(norm):
                raise ValueError(f"Invalid UCI move '{move}' in submittedUciMoves.")
            cleaned.append(norm)
        return cleaned

    @model_validator(mode="after")
    def _check_points_bounds(self) -> CurriculumExerciseAttempt:
        """Ensure pointsEarned does not exceed maxPoints when both are provided."""
        if (
            self.points_earned is not None
            and self.max_points is not None
            and self.points_earned > self.max_points
        ):
            raise ValueError("pointsEarned cannot exceed maxPoints.")
        return self


class CurriculumSessionCreateRequest(_CamelModel):
    """Idempotent curriculum session submission payload for POST /api/curriculum/sessions."""

    session_id: str = Field(alias="sessionId")
    module_id: str = Field(alias="moduleId")
    attempts: list[CurriculumExerciseAttempt] = Field(min_length=1)
    duration_sec: int = Field(default=0, ge=0, le=28800, alias="durationSec")
    hints_used: int | None = Field(default=None, ge=0, alias="hintsUsed")
    completed_lesson: bool = Field(default=False, alias="completedLesson")
    session_type: CurriculumSessionType = Field(default="standard", alias="sessionType")

    @field_validator("session_id")
    @classmethod
    def _check_session_id(cls, value: str) -> str:
        """Validate sessionId format used for idempotent deduplication."""
        return _validate_session_id(value)

    @field_validator("module_id")
    @classmethod
    def _check_module_id(cls, value: str) -> str:
        """Validate target moduleId."""
        return _validate_module_id(value)


class CurriculumSessionResponse(_CamelModel):
    """Evaluated curriculum session result with stars, gate status, and vault updates."""

    session_id: str = Field(alias="sessionId")
    module_id: str = Field(alias="moduleId")
    phase_id: str = Field(alias="phaseId")
    idempotent_replay: bool = Field(default=False, alias="idempotentReplay")
    score_100: int = Field(ge=0, le=100, alias="score100")
    stars: int = Field(ge=0, le=3)
    accuracy_pct: float = Field(ge=0.0, le=100.0, alias="accuracyPct")
    exam_points_earned: int | None = Field(
        default=None,
        ge=0,
        le=24,
        alias="examPointsEarned",
    )
    exam_points_max: int | None = Field(
        default=None,
        ge=1,
        le=24,
        alias="examPointsMax",
    )
    passed_gate: bool = Field(alias="passedGate")
    gate_reason: str = Field(alias="gateReason")
    progress: UserModuleProgress
    cooldown_until: str | None = Field(default=None, alias="cooldownUntil")
    reset_module_ids: list[str] = Field(
        default_factory=list,
        alias="resetModuleIds",
    )
    unlocked_module_ids: list[str] = Field(
        default_factory=list,
        alias="unlockedModuleIds",
    )
    unlocked_phase_ids: list[str] = Field(
        default_factory=list,
        alias="unlockedPhaseIds",
    )
    mistake_vault_updated: list[UserExerciseState] = Field(
        default_factory=list,
        alias="mistakeVaultUpdated",
    )
    remedial_module_ids: list[str] = Field(
        default_factory=list,
        alias="remedialModuleIds",
    )
    streak_delta: StreakDeltaSummary | None = Field(default=None, alias="streakDelta")
    newly_unlocked_badges: list[NewlyUnlockedBadge] = Field(
        default_factory=list,
        alias="newlyUnlockedBadges",
    )
    recorded_at: str = Field(alias="recordedAt")


class WeeklyLoopRatio(_CamelModel):
    """Rolling 7-day active-minute 50/30/20 cadence ratio (STRK-05)."""

    curriculum_pct: float = Field(default=0.0, ge=0.0, le=100.0, alias="curriculumPct")
    rapid_pct: float = Field(default=0.0, ge=0.0, le=100.0, alias="rapidPct")
    review_pct: float = Field(default=0.0, ge=0.0, le=100.0, alias="reviewPct")
    balanced: bool = False
    phase1_grace_active: bool = Field(default=False, alias="phase1GraceActive")
    total_active_minutes_7d: int = Field(default=0, ge=0, alias="totalActiveMinutes7d")


class Scores5DSum(_CamelModel):
    """Accumulated 5D score sums inside a daily activity bucket."""

    material: int = Field(default=0, ge=0)
    tactics: int = Field(default=0, ge=0)
    calculation: int = Field(default=0, ge=0)
    king_safety: int = Field(default=0, ge=0, alias="kingSafety")
    tempo: int = Field(default=0, ge=0)


class DailyActivityBucket(_CamelModel):
    """Per-local-day activity, puzzle accuracy, and 5D telemetry (pruned to 30 days)."""

    curriculum_min: int = Field(default=0, ge=0, alias="curriculumMin")
    rapid_min: int = Field(default=0, ge=0, alias="rapidMin")
    review_min: int = Field(default=0, ge=0, alias="reviewMin")
    woodpecker_sprint_min: int = Field(default=0, ge=0, alias="woodpeckerSprintMin")
    lessons_completed: int = Field(default=0, ge=0, alias="lessonsCompleted")
    calibrated_puzzles_solved: int = Field(
        default=0,
        ge=0,
        alias="calibratedPuzzlesSolved",
    )
    calibrated_puzzles_correct: int = Field(
        default=0,
        ge=0,
        alias="calibratedPuzzlesCorrect",
    )
    qualified: bool = False
    scores_5d_sum: Scores5DSum = Field(default_factory=Scores5DSum, alias="scores5dSum")
    scores_5d_count: int = Field(default=0, ge=0, alias="scores5dCount")


class RecentGameTelemetry(_CamelModel):
    """Rolling last-10 game telemetry entry stored inside user_streak_states."""

    game_id: str = Field(alias="gameId")
    mode: GameMode
    result: GameResult | None = None
    moves_count: int = Field(default=0, ge=0, alias="movesCount")
    rapid_valid: bool = Field(default=False, alias="rapidValid")
    self_review_valid: bool = Field(default=False, alias="selfReviewValid")
    void_disconnect: bool = Field(default=False, alias="voidDisconnect")
    void_disconnect_forgiven: bool = Field(default=False, alias="voidDisconnectForgiven")
    saved_at: str = Field(default="", alias="savedAt")


class UserStreakState(_CamelModel):
    """Canonical 1:1 user_streak_states/{uid} state for STRK-01..08 (#43, REQ-GAM-001)."""

    uid: str
    current_daily_streak: int = Field(default=0, ge=0, alias="currentDailyStreak")
    longest_daily_streak: int = Field(default=0, ge=0, alias="longestDailyStreak")
    total_active_days: int = Field(default=0, ge=0, alias="totalActiveDays")
    streak_shields_available: int = Field(
        default=0,
        ge=0,
        le=2,
        alias="streakShieldsAvailable",
    )
    shields_consumed_in_run: int = Field(default=0, ge=0, alias="shieldsConsumedInRun")
    shield_earned_dates: list[str] = Field(
        default_factory=list,
        alias="shieldEarnedDates",
    )
    paused_peak_streak: int = Field(default=0, ge=0, alias="pausedPeakStreak")
    rebound_week_active: bool = Field(default=False, alias="reboundWeekActive")
    rebound_qualified_days: int = Field(
        default=0,
        ge=0,
        le=5,
        alias="reboundQualifiedDays",
    )
    rebound_window_start_date: str | None = Field(
        default=None,
        alias="reboundWindowStartDate",
    )
    rebound_restored_count: int = Field(default=0, ge=0, alias="reboundRestoredCount")
    last_qualified_local_date: str | None = Field(
        default=None,
        alias="lastQualifiedLocalDate",
    )
    last_evaluated_local_date: str | None = Field(
        default=None,
        alias="lastEvaluatedLocalDate",
    )
    weekly_cadence_streak: int = Field(default=0, ge=0, alias="weeklyCadenceStreak")
    last_cadence_iso_week: str | None = Field(default=None, alias="lastCadenceIsoWeek")
    weekly_loop_ratio: WeeklyLoopRatio = Field(
        default_factory=WeeklyLoopRatio,
        alias="weeklyLoopRatio",
    )
    daily_active_minutes_today: int = Field(
        default=0,
        ge=0,
        alias="dailyActiveMinutesToday",
    )
    fatigue_warning_active: bool = Field(default=False, alias="fatigueWarningActive")
    fatigue_cap_reached_today: bool = Field(
        default=False,
        alias="fatigueCapReachedToday",
    )
    distinct_phases_touched: list[str] = Field(
        default_factory=list,
        alias="distinctPhasesTouched",
    )
    zero_hang_puzzle_streak: int = Field(default=0, ge=0, alias="zeroHangPuzzleStreak")
    best_zero_hang_puzzle_streak: int = Field(
        default=0,
        ge=0,
        alias="bestZeroHangPuzzleStreak",
    )
    total_calibrated_puzzles_solved: int = Field(
        default=0,
        ge=0,
        alias="totalCalibratedPuzzlesSolved",
    )
    total_calibrated_puzzles_correct: int = Field(
        default=0,
        ge=0,
        alias="totalCalibratedPuzzlesCorrect",
    )
    valid_rapid_games_count: int = Field(default=0, ge=0, alias="validRapidGamesCount")
    valid_self_reviews_count: int = Field(
        default=0,
        ge=0,
        alias="validSelfReviewsCount",
    )
    void_disconnect_iso_week: str | None = Field(
        default=None,
        alias="voidDisconnectIsoWeek",
    )
    void_disconnect_count_in_week: int = Field(
        default=0,
        ge=0,
        alias="voidDisconnectCountInWeek",
    )
    recent_game_results: list[RecentGameTelemetry] = Field(
        default_factory=list,
        alias="recentGameResults",
    )
    daily_buckets: dict[str, DailyActivityBucket] = Field(
        default_factory=dict,
        alias="dailyBuckets",
    )
    updated_at: str = Field(default="", alias="updatedAt")


class StreakDeltaSummary(_CamelModel):
    """Concise per-event streak/fatigue/STRK-07/08 outcome returned on session/game writes."""

    logical_date: str = Field(alias="logicalDate")
    qualified_today: bool = Field(alias="qualifiedToday")
    newly_qualified_today: bool = Field(default=False, alias="newlyQualifiedToday")
    current_daily_streak: int = Field(ge=0, alias="currentDailyStreak")
    longest_daily_streak: int = Field(ge=0, alias="longestDailyStreak")
    streak_shields_available: int = Field(
        ge=0,
        le=2,
        alias="streakShieldsAvailable",
    )
    shield_earned_today: bool = Field(default=False, alias="shieldEarnedToday")
    shields_consumed_on_gap: int = Field(default=0, ge=0, alias="shieldsConsumedOnGap")
    soft_reset_applied: bool = Field(default=False, alias="softResetApplied")
    rebound_week_active: bool = Field(default=False, alias="reboundWeekActive")
    rebound_restored: bool = Field(default=False, alias="reboundRestored")
    daily_active_minutes_today: int = Field(ge=0, alias="dailyActiveMinutesToday")
    fatigue_warning_active: bool = Field(default=False, alias="fatigueWarningActive")
    fatigue_cap_reached_today: bool = Field(
        default=False,
        alias="fatigueCapReachedToday",
    )
    credit_frozen_by_fatigue: bool = Field(
        default=False,
        alias="creditFrozenByFatigue",
    )
    woodpecker_sprint_exempt: bool = Field(
        default=False,
        alias="woodpeckerSprintExempt",
    )
    rapid_game_valid: bool | None = Field(default=None, alias="rapidGameValid")
    self_review_valid: bool | None = Field(default=None, alias="selfReviewValid")


class LocalizedBadgeText(_CamelModel):
    """Bilingual EN/UK text payload for unlocked badge toast notifications (#44)."""

    en: str = Field(min_length=1)
    uk: str = Field(min_length=1)


class NewlyUnlockedBadge(_CamelModel):
    """Hydrated badge unlock notice returned on session/game completion (#44, REQ-GAM-002)."""

    badge_id: str = Field(alias="badgeId")
    family: AchievementFamily
    tier_rank: AchievementTierRank = Field(alias="tierRank")
    title: LocalizedBadgeText
    description: LocalizedBadgeText
    icon_key: str = Field(alias="iconKey")
    unlocked_at: str = Field(alias="unlockedAt")


class UserAchievementRecord(_CamelModel):
    """Per-user achievement progress/unlock record stored in user_achievements."""

    uid: str
    badge_id: str = Field(alias="badgeId")
    progress_value: float = Field(default=0.0, ge=0.0, alias="progressValue")
    target_threshold: float = Field(gt=0.0, alias="targetThreshold")
    unlocked: bool = False
    unlocked_at: str | None = Field(default=None, alias="unlockedAt")


class WoodpeckerCycleRecord(_CamelModel):
    """Persisted woodpecker_cycles/{uid}__c{1..7} compression sprint state (#69, REQ-WP-001)."""

    id: str
    uid: str
    cycle_number: int = Field(ge=1, le=7, alias="cycleNumber")
    status: WoodpeckerCycleStatus = "in_progress"
    deck_size: int = Field(default=700, ge=1, le=700, alias="deckSize")
    completed_count: int = Field(default=0, ge=0, le=700, alias="completedCount")
    correct_count: int = Field(default=0, ge=0, le=700, alias="correctCount")
    accuracy_pct: float = Field(default=0.0, ge=0.0, le=100.0, alias="accuracyPct")
    target_window_hours: int = Field(ge=6, le=672, alias="targetWindowHours")
    active_elapsed_sec: int = Field(default=0, ge=0, alias="activeElapsedSec")
    batch_checkpoints_count: int = Field(default=0, ge=0, alias="batchCheckpointsCount")
    bottleneck_ids: list[str] = Field(default_factory=list, alias="bottleneckIds")
    started_at: str = Field(alias="startedAt")
    completed_at: str | None = Field(default=None, alias="completedAt")
    updated_at: str = Field(alias="updatedAt")
    last_batch_id: str | None = Field(default=None, alias="lastBatchId")
    processed_batch_ids: list[str] = Field(default_factory=list, alias="processedBatchIds")
    missed_exercise_ids: list[str] = Field(default_factory=list, alias="missedExerciseIds")
    exercise_timings_ms: dict[str, int] = Field(
        default_factory=dict,
        alias="exerciseTimingsMs",
    )
    blind_guess_count: int = Field(default=0, ge=0, alias="blindGuessCount")
    avg_solve_time_sec: float = Field(default=0.0, ge=0.0, alias="avgSolveTimeSec")
    speed_compression_ratio: float | None = Field(
        default=None,
        ge=0.0,
        alias="speedCompressionRatio",
    )
    window_deadline_at: str | None = Field(default=None, alias="windowDeadlineAt")
    window_remaining_sec: int | None = Field(
        default=None,
        ge=0,
        alias="windowRemainingSec",
    )

    @model_validator(mode="after")
    def _validate_counts(self) -> WoodpeckerCycleRecord:
        """Ensure completed/correct counters stay logically bounded within deckSize."""
        if self.completed_count > self.deck_size:
            raise ValueError("completedCount cannot exceed deckSize.")
        if self.correct_count > self.completed_count:
            raise ValueError("correctCount cannot exceed completedCount.")
        return self


class WoodpeckerPuzzleAttempt(_CamelModel):
    """Single puzzle solve outcome inside a batched Woodpecker checkpoint payload."""

    exercise_id: str = Field(alias="exerciseId")
    deck_index: int | None = Field(default=None, ge=1, le=700, alias="deckIndex")
    solved: bool
    first_try: bool = Field(default=True, alias="firstTry")
    time_spent_ms: int = Field(ge=0, le=3_600_000, alias="timeSpentMs")
    wrong_moves_count: int = Field(default=0, ge=0, le=50, alias="wrongMovesCount")
    blind_guess_flagged: bool = Field(default=False, alias="blindGuessFlagged")

    @field_validator("exercise_id")
    @classmethod
    def _check_exercise_id(cls, value: str) -> str:
        """Validate curriculum exerciseId format."""
        return _validate_exercise_id(value)


class WoodpeckerBatchCreateRequest(_CamelModel):
    """Idempotent batched checkpoint payload for POST /api/woodpecker/cycles/{n}/batch."""

    batch_id: str = Field(alias="batchId")
    deck_size: int = Field(default=700, ge=1, le=700, alias="deckSize")
    attempts: list[WoodpeckerPuzzleAttempt] = Field(min_length=1, max_length=100)
    active_elapsed_sec: int | None = Field(
        default=None,
        ge=0,
        le=86400,
        alias="activeElapsedSec",
    )
    reset_cycle: bool = Field(default=False, alias="resetCycle")

    @field_validator("batch_id")
    @classmethod
    def _check_batch_id(cls, value: str) -> str:
        """Validate batchId format for idempotent deduplication."""
        return _validate_session_id(value)

    @model_validator(mode="after")
    def _validate_unique_attempts(self) -> WoodpeckerBatchCreateRequest:
        """Reject duplicate exerciseIds within a single batch checkpoint."""
        seen: set[str] = set()
        for attempt in self.attempts:
            if attempt.exercise_id in seen:
                raise ValueError(
                    f"Duplicate exerciseId '{attempt.exercise_id}' in batch attempts."
                )
            seen.add(attempt.exercise_id)
        return self


class WoodpeckerWindowSpec(_CamelModel):
    """Static compression window specification for one of the 7 Woodpecker cycles."""

    cycle_number: int = Field(ge=1, le=7, alias="cycleNumber")
    target_window_hours: int = Field(ge=6, le=672, alias="targetWindowHours")
    target_accuracy_pct: float = Field(ge=0.0, le=100.0, alias="targetAccuracyPct")
    window_compression_factor: float = Field(ge=1.0, alias="windowCompressionFactor")


class WoodpeckerBatchResponse(_CamelModel):
    """Server evaluation result for POST /api/woodpecker/cycles/{cycleNumber}/batch."""

    cycle: WoodpeckerCycleRecord
    batch_id: str = Field(alias="batchId")
    idempotent_replay: bool = Field(default=False, alias="idempotentReplay")
    accepted_attempts_count: int = Field(ge=0, alias="acceptedAttemptsCount")
    duplicate_exercises_skipped: int = Field(
        default=0,
        ge=0,
        alias="duplicateExercisesSkipped",
    )
    batch_correct_count: int = Field(ge=0, alias="batchCorrectCount")
    batch_accuracy_pct: float = Field(ge=0.0, le=100.0, alias="batchAccuracyPct")
    blind_guess_detected_in_batch: int = Field(
        default=0,
        ge=0,
        alias="blindGuessDetectedInBatch",
    )
    blind_guess_warning: bool = Field(default=False, alias="blindGuessWarning")
    cycle_completed_now: bool = Field(default=False, alias="cycleCompletedNow")
    cycle_expired_now: bool = Field(default=False, alias="cycleExpiredNow")
    window_compression_factor: float = Field(ge=1.0, alias="windowCompressionFactor")
    accuracy_delta_vs_cycle1: float | None = Field(
        default=None,
        alias="accuracyDeltaVsCycle1",
    )
    recorded_at: str = Field(alias="recordedAt")


class WoodpeckerCyclesListResponse(_CamelModel):
    """Summary response for GET /api/woodpecker/cycles (newest cycleNumber DESC)."""

    cycles: list[WoodpeckerCycleRecord] = Field(default_factory=list)
    active_cycle_number: int | None = Field(default=None, alias="activeCycleNumber")
    latest_completed_cycle_number: int | None = Field(
        default=None,
        alias="latestCompletedCycleNumber",
    )
    recommended_next_cycle_number: int = Field(
        default=1,
        ge=1,
        le=7,
        alias="recommendedNextCycleNumber",
    )
    total_cycles: int = Field(default=7, alias="totalCycles")
    target_windows: list[WoodpeckerWindowSpec] = Field(
        default_factory=list,
        alias="targetWindows",
    )
    bottleneck_queue_ids: list[str] = Field(
        default_factory=list,
        alias="bottleneckQueueIds",
    )
    cycle1_baseline_avg_sec: float | None = Field(
        default=None,
        alias="cycle1BaselineAvgSec",
    )
    best_speed_compression_ratio: float | None = Field(
        default=None,
        ge=0.0,
        alias="bestSpeedCompressionRatio",
    )
    single_day_sprint_verified: bool = Field(
        default=False,
        alias="singleDaySprintVerified",
    )


def format_exam_session_doc_id(uid: str, module_id: str) -> str:
    """Build deterministic user_exam_sessions PK: '{uid}__{moduleId}' (#76, REQ-YUS-001)."""
    return f"{uid}__{module_id}"


class ExamSessionAnswer(_CamelModel):
    """Saved per-exercise answer snapshot inside user_exam_sessions (#76, REQ-YUS-001)."""

    uci_moves: list[str] = Field(default_factory=list, alias="uciMoves")
    partial_points: int = Field(default=0, ge=0, le=2, alias="partialPoints")
    time_spent_sec: int = Field(default=0, ge=0, le=10800, alias="timeSpentSec")
    submitted_at: str = Field(default="", alias="submittedAt")

    @field_validator("uci_moves")
    @classmethod
    def _check_uci_moves(cls, value: list[str]) -> list[str]:
        """Ensure saved UCI move strings follow canonical UCI format."""
        cleaned: list[str] = []
        for move in value:
            norm = move.strip().lower()
            if not _UCI_MOVE_RE.match(norm):
                raise ValueError(f"Invalid UCI move '{move}' in ExamSessionAnswer.uciMoves.")
            cleaned.append(norm)
        return cleaned


class UserExamSession(_CamelModel):
    """Persisted user_exam_sessions/{uid}__{moduleId} resumable exam state (#76)."""

    id: str
    uid: str
    module_id: str = Field(alias="moduleId")
    phase_id: Literal["phase_6"] = Field(default="phase_6", alias="phaseId")
    status: ExamSessionStatus = "in_progress"
    total_limit_sec: int = Field(ge=60, le=10800, alias="totalLimitSec")
    remaining_sec: int = Field(ge=0, le=10800, alias="remainingSec")
    answers_by_exercise_id: dict[str, ExamSessionAnswer] = Field(
        default_factory=dict,
        alias="answersByExerciseId",
    )
    started_at: str = Field(alias="startedAt")
    updated_at: str = Field(alias="updatedAt")

    @field_validator("module_id")
    @classmethod
    def _check_module_id(cls, value: str) -> str:
        """Enforce valid curriculum moduleId format."""
        return _validate_module_id(value)

    @field_validator("answers_by_exercise_id")
    @classmethod
    def _check_answer_keys(
        cls,
        value: dict[str, ExamSessionAnswer],
    ) -> dict[str, ExamSessionAnswer]:
        """Validate every exerciseId key stored in answersByExerciseId."""
        for ex_id in value:
            _validate_exercise_id(ex_id)
        return value

    @model_validator(mode="after")
    def _check_clock_bounds(self) -> UserExamSession:
        """Ensure remainingSec never exceeds totalLimitSec."""
        if self.remaining_sec > self.total_limit_sec:
            raise ValueError("remainingSec cannot exceed totalLimitSec.")
        return self


class ExamSessionUpsertRequest(_CamelModel):
    """Checkpoint payload for PUT /api/curriculum/exams/{moduleId}/session (#76)."""

    remaining_sec: int = Field(ge=0, le=10800, alias="remainingSec")
    answers_by_exercise_id: dict[str, ExamSessionAnswer] = Field(
        default_factory=dict,
        alias="answersByExerciseId",
    )
    status: ExamSessionStatus = "in_progress"
    reset_session: bool = Field(default=False, alias="resetSession")

    @field_validator("answers_by_exercise_id")
    @classmethod
    def _check_answer_keys(
        cls,
        value: dict[str, ExamSessionAnswer],
    ) -> dict[str, ExamSessionAnswer]:
        """Validate every exerciseId key in submitted checkpoint answers."""
        for ex_id in value:
            _validate_exercise_id(ex_id)
        return value


class ExamSessionResponse(_CamelModel):
    """Resumable exam session and cooldown status for GET/PUT exam session endpoints."""

    module_id: str = Field(alias="moduleId")
    phase_id: Literal["phase_6"] = Field(default="phase_6", alias="phaseId")
    exists: bool = False
    total_limit_sec: int = Field(ge=60, le=10800, alias="totalLimitSec")
    cooldown_active: bool = Field(default=False, alias="cooldownActive")
    cooldown_until: str | None = Field(default=None, alias="cooldownUntil")
    cooldown_remaining_sec: int = Field(default=0, ge=0, alias="cooldownRemainingSec")
    reset_block_module_ids: list[str] = Field(
        default_factory=list,
        alias="resetBlockModuleIds",
    )
    session: UserExamSession | None = None


class ExamSessionDeleteResponse(_CamelModel):
    """Result payload for DELETE /api/curriculum/exams/{moduleId}/session."""

    module_id: str = Field(alias="moduleId")
    deleted: bool


GameCreateResponse.model_rebuild()
CurriculumSessionResponse.model_rebuild()
