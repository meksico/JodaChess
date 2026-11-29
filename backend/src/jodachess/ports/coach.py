"""AI Coach narration port contract."""

from __future__ import annotations

from typing import Protocol

from jodachess.domain.models import CoachCommentRequest, CoachCommentResponse


class CoachPort(Protocol):
    """Port generating grounded natural-language coaching commentary."""

    def generate_commentary(
        self,
        request: CoachCommentRequest,
    ) -> CoachCommentResponse:
        """Narrate deterministic tactical facts in the requested persona and language."""
        ...
