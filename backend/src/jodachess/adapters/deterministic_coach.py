"""Grounded deterministic offline coach adapter (COACH_PROVIDER=deterministic)."""

from __future__ import annotations

import time

from jodachess.domain.coach_policy import (
    build_skipped_response,
    evaluate_coach_trigger,
)
from jodachess.domain.models import (
    CoachCommentRequest,
    CoachCommentResponse,
    CoachTrigger,
    LangCode,
    PersonaType,
    TacticalFacts,
)


def _format_facts_summary(facts: TacticalFacts, lang: LangCode) -> str:
    """Format grounded tactical details strictly in the selected language."""
    parts: list[str] = []
    if facts.hanging_squares:
        squares = ", ".join(facts.hanging_squares)
        if lang == "uk":
            parts.append(f"Під боєм без захисту: {squares}.")
        else:
            parts.append(f"Undefended target(s): {squares}.")

    if facts.attacker_defender is not None:
        ad = facts.attacker_defender
        if lang == "uk":
            parts.append(
                f"На {ad.square}: {ad.attackers} нападн. проти {ad.defenders} захисн."
            )
        else:
            parts.append(
                f"On {ad.square}: {ad.attackers} attacker(s) vs {ad.defenders} defender(s)."
            )

    if facts.fork_targets:
        targets = ", ".join(facts.fork_targets)
        if lang == "uk":
            parts.append(f"Подвійний удар на: {targets}.")
        else:
            parts.append(f"Double attack targets: {targets}.")

    candidate = facts.best_move_san or facts.best_move
    if candidate:
        if lang == "uk":
            parts.append(f"Найсильніший хід: {candidate}.")
        else:
            parts.append(f"Strongest candidate: {candidate}.")

    return " ".join(parts)


_TEMPLATES_EN: dict[tuple[PersonaType, CoachTrigger], tuple[str, str]] = {
    ("academy", "ai_move"): (
        "I played {move}. Check which squares changed protection before responding.",
        "I played {move}. Look for undefended pieces first.",
    ),
    ("academy", "blunder"): (
        "Pause on {move} ({cp_delta} cp). Material slipped—use Rewind to test a safer square.",
        "Careful after {move}. Take it back with Rewind and count defenders.",
    ),
    ("academy", "missed"): (
        "{move} is safe, though a sharper tactic was available on the board.",
        "{move} stays safe, but a stronger capture was waiting.",
    ),
    ("academy", "brilliant"): (
        "Clean calculation on {move}! You spotted the active tactical motif immediately.",
        "Great move {move}! You won material cleanly.",
    ),
    ("academy", "hint"): (
        "Focus on the highlighted arrow and compare attackers against defenders first.",
        "Follow the green arrow and count attackers vs. defenders.",
    ),
    ("academy", "why"): (
        "Move {move} shifts piece activity and puts pressure on key squares.",
        "{move} improves piece activity and targets weak squares.",
    ),
    ("academy", "simpler"): (
        "Plain idea for {move}: keep your pieces guarded and attack loose targets.",
        "On {move}: keep your pieces defended and take free targets.",
    ),
    ("hustler", "ai_move"): (
        "Alright, {move} hits the felt. Show me if you counted the guards!",
        "My move is {move}. Count the defenders before you swing!",
    ),
    ("hustler", "blunder"): (
        "Whoa, {move} left candy on the table ({cp_delta} cp)! Hit Rewind before I swipe it.",
        "Careful! {move} drops material—hit Rewind and guard your piece.",
    ),
    ("hustler", "missed"): (
        "Safe move with {move}, champ, though you walked right past a knockout tactic.",
        "Safe play with {move}, but you missed a bigger strike.",
    ),
    ("hustler", "brilliant"): (
        "Now we're talking! {move} is pure street-smart chess.",
        "Boom—{move} cleans up nicely!",
    ),
    ("hustler", "hint"): (
        "Psst—follow the arrow on the board and check who outnumbers whom.",
        "Follow the arrow and count who has more attackers.",
    ),
    ("hustler", "why"): (
        "{move} isn't just for show—it grabs space and eyes an unguarded target.",
        "{move} grabs space and puts pressure on a loose square.",
    ),
    ("hustler", "simpler"): (
        "Short version on {move}: guard your heavy pieces, then pounce on loose ones.",
        "On {move}: protect your big pieces and grab undefended ones.",
    ),
}

_TEMPLATES_UK: dict[tuple[PersonaType, CoachTrigger], tuple[str, str]] = {
    ("academy", "ai_move"): (
        "Я зіграв {move}. Перевірте захист фігур на дошці перед відповіддю.",
        "Я зіграв {move}. Спочатку знайдіть незахищені фігури.",
    ),
    ("academy", "blunder"): (
        "Зверніть увагу на {move} ({cp_delta} сп). Матеріал під загрозою — натисніть «Назад».",
        "Обережно з ходом {move}. Поверніть хід і порахуйте захисників.",
    ),
    ("academy", "missed"): (
        "Хід {move} безпечний, але на дошці був гостріший тактичний удар.",
        "Хід {move} спокійний, проте ви пропустили сильніше взяття.",
    ),
    ("academy", "brilliant"): (
        "Чудовий розрахунок на {move}! Ви одразу помітили сильний тактичний мотив.",
        "Блискучий хід {move}! Ви чисто виграли матеріал.",
    ),
    ("academy", "hint"): (
        "Зосередьтеся на стрілці підказки та порівняйте кількість нападників і захисників.",
        "Слідкуйте за зеленою стрілкою й порахуйте нападників проти захисників.",
    ),
    ("academy", "why"): (
        "Хід {move} активізує фігури та створює тиск на ключові поля.",
        "Хід {move} покращує активність фігур і атакує слабкі поля.",
    ),
    ("academy", "simpler"): (
        "Проста ідея {move}: тримайте свої фігури захищеними й бийте незахищені.",
        "Щодо {move}: захищайте свої фігури та забирайте беззахисні.",
    ),
    ("hustler", "ai_move"): (
        "Тримай відповідь: {move}. Подивимось, чи встигнеш порахувати всі загрози!",
        "Мій хід {move}. Порахуй захисників перед тим, як бити!",
    ),
    ("hustler", "blunder"): (
        "Ой, після {move} ({cp_delta} сп) фігура залишилася без охорони! Тисни «Назад».",
        "Обережно! {move} віддає матеріал — тисни «Назад» і прикрий фігуру.",
    ),
    ("hustler", "missed"): (
        "Хід {move} надійний, але поруч лежала справжня комбінація.",
        "Безпечний хід {move}, але ти пройшов повз сильніший удар.",
    ),
    ("hustler", "brilliant"): (
        "Оце рівень! Хід {move} б'є точно в ціль.",
        "Влучно! Хід {move} чисто забирає перевагу.",
    ),
    ("hustler", "hint"): (
        "Тихіше — глянь на стрілку й перевір, у кого більше фігур б'є це поле.",
        "Дивись на стрілку й порахуй, хто переважає на полі.",
    ),
    ("hustler", "why"): (
        "Хід {move} тут не випадковий: він забирає простір і тисне на слабке поле.",
        "Хід {move} захоплює простір і тисне на незахищену ціль.",
    ),
    ("hustler", "simpler"): (
        "Коротко про {move}: прикрий свої сильні фігури та лови чужі без захисту.",
        "Про {move}: бережи свої фігури й забирай чужі без захисту.",
    ),
}


class DeterministicCoachAdapter:
    """Offline CoachPort generating grounded bilingual commentary without network calls."""

    def generate_fallback(
        self,
        request: CoachCommentRequest,
        fallback_reason: str = "provider_deterministic",
        effective_trigger: CoachTrigger | None = None,
        started_ns: int | None = None,
    ) -> CoachCommentResponse:
        """Build grounded template commentary with an explicit fallback reason."""
        start_time = time.perf_counter_ns() if started_ns is None else started_ns
        resolved_trigger = (
            effective_trigger
            if effective_trigger is not None
            else evaluate_coach_trigger(request).effective_trigger
        )
        template_trigger: CoachTrigger = (
            "why" if resolved_trigger == "routine" else resolved_trigger
        )
        templates = _TEMPLATES_UK if request.lang == "uk" else _TEMPLATES_EN
        lead_tpl, simple_tpl = templates[(request.persona, template_trigger)]

        lead_text = lead_tpl.format(
            move=request.move_san,
            cp_delta=request.tactical_facts.cp_delta,
        )
        simpler_text = simple_tpl.format(
            move=request.move_san,
            cp_delta=request.tactical_facts.cp_delta,
        )

        facts_suffix = _format_facts_summary(request.tactical_facts, request.lang)
        full_text = f"{lead_text} {facts_suffix}".strip() if facts_suffix else lead_text
        if template_trigger == "simpler":
            full_text = simpler_text

        elapsed_ms = max(0, int((time.perf_counter_ns() - start_time) // 1_000_000))
        return CoachCommentResponse(
            text=full_text,
            simpler_text=simpler_text,
            mode="fallback",
            arrows=list(request.tactical_facts.arrows),
            latency_ms=elapsed_ms,
            triggered=True,
            skip_reason=None,
            fallback_reason=fallback_reason,
        )

    def generate_commentary(
        self,
        request: CoachCommentRequest,
    ) -> CoachCommentResponse:
        """Apply selective triggers and build grounded offline coaching commentary."""
        started_ns = time.perf_counter_ns()
        decision = evaluate_coach_trigger(request)
        if not decision.should_speak:
            elapsed_ms = max(0, int((time.perf_counter_ns() - started_ns) // 1_000_000))
            return build_skipped_response(decision, elapsed_ms)

        return self.generate_fallback(
            request,
            fallback_reason="provider_deterministic",
            effective_trigger=decision.effective_trigger,
            started_ns=started_ns,
        )
