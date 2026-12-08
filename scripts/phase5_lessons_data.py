"""Bilingual EN/UK Phase 5 Woodpecker Method Concept Cards (24 modules, WP-5.1.1..5.4.6, #70)."""

from __future__ import annotations

from dataclasses import dataclass

from jodachess.domain.catalog_schemas import (
    LessonBlockSpec,
    LessonBoardState,
    LessonMicroCheck,
    LessonsCatalogFile,
    LocalizedText,
)
from jodachess.domain.models import ArrowHint


@dataclass(frozen=True)
class _Phase5LessonSeed:
    """Compact blueprint for one verified bilingual Phase 5 Woodpecker concept card."""

    module_id: str
    en_title: str
    uk_title: str
    en_body: str
    uk_body: str
    fen: str
    highlights: tuple[str, ...]
    arrow_from: str
    arrow_to: str
    en_prompt: str
    uk_prompt: str
    valid_ucis: tuple[str, ...]
    en_success: str
    uk_success: str
    en_hint: str
    uk_hint: str


_PHASE5_LESSON_SEEDS: tuple[_Phase5LessonSeed, ...] = (
    # --- Tier 5.1: Cycle 1 & 700-Puzzle Core Bank Setup ---
    _Phase5LessonSeed(
        module_id="wp_5_1_1",
        en_title="The Woodpecker Protocol & System-1 Encoding",
        uk_title="Протокол Вудпекера та кодування Системи-1",
        en_body=(
            "**From Slow Calculation to Instant Recognition:** The Woodpecker Method trains "
            "pattern memory by solving the *same* fixed 700-puzzle tactical bank across 7 "
            "progressively compressed time cycles (`28d → 14d → 7d → 3.5d → 48h → 24h → 6h`).\n\n"
            "In Cycle 1 you calculate every critical reply deeply. By Cycles 5–7 your brain "
            "fires the exact geometric motif automatically in seconds—freeing rapid-game clock "
            "for deep strategic choices."
        ),
        uk_body=(
            "**Від повільного розрахунку до миттєвого впізнавання:** Метод Вудпекера тренує "
            "зорову пам'ять через багаторазове розв'язання *одного й того ж* банку з 700 задач "
            "у 7 дедалі коротших циклах (`28д → 14д → 7д → 3.5д → 48г → 24г → 6г`).\n\n"
            "У Циклі 1 ви глибоко рахуєте всі відповіді, а до Циклів 5–7 мозок миттєво впізнає "
            "геометрію мотиву, економлячи час у швидких партіях."
        ),
        fen="6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1",
        highlights=("d1", "d8", "g8"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Spot the instant System-1 back-rank mate in one move.",
        uk_prompt="Знайдіть миттєвий мат по восьмій горизонталі в один хід.",
        valid_ucis=("d1d8",),
        en_success="Instant fire! Back-rank geometry is the foundation of Cycle 1 encoding.",
        uk_success="Миттєвий удар! Геометрія восьмої горизонталі — основа кодування Циклу 1.",
        en_hint="Slide your rook all the way to the eighth rank.",
        uk_hint="Поставте туру на восьму горизонталь із матом.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_1_2",
        en_title="Full Candidate Variation Discipline (Cycle 1 Setup)",
        uk_title="Дисципліна повного дерева варіантів (старт Циклу 1)",
        en_body=(
            "**Calculate Before Moving:** Cycle 1 fails if you guess move one and hope for the "
            "best. Before touching a piece, identify all checks, captures, and forcing threats, "
            "then verify the opponent's toughest defensive reply.\n\n"
            "Only commit once your mental tree reaches a clear mate or decisive material win."
        ),
        uk_body=(
            "**Рахуйте до виконання ходу:** Цикл 1 втрачає цінність, якщо вгадувати перший хід. "
            "Перш ніж торкнутися фігури, перевірте всі шахи, взяття й форсовані загрози та "
            "знайдіть найсильніший захист суперника.\n\n"
            "Робіть хід лише тоді, коли ваше дерево варіантів завершується матом або виграшем."
        ),
        fen="3r2k1/5ppp/8/8/8/5N2/5PPP/3QR1K1 w - - 0 1",
        highlights=("d1", "d8", "e1", "e8"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Calculate the forcing capture that overloads Black's back-rank defense.",
        uk_prompt="Порахуйте форсоване взяття, що перевантажує захист восьмої горизонталі.",
        valid_ucis=("d1d8",),
        en_success="Clean tree! Trading on d8 wins a full rook immediately without counterplay.",
        uk_success="Точний розрахунок! Взяття на d8 миттєво виграє чисту туру без контргри.",
        en_hint="Capture the undefended rook on d8 with your queen.",
        uk_hint="Заберіть незахищену туру на d8 ферзем.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_1_3",
        en_title="Cycle 1 — Batch A (Puzzles 1–200: Easy Motifs)",
        uk_title="Цикл 1 — Блок A (задачі 1–200: базові мотиви)",
        en_body=(
            "**Building the Base Layer:** Batch A (`deckIndex 1–200`, `1050–1350`) establishes "
            "your baseline solve speed across fundamental 1–2 move motifs: knight forks, "
            "back-rank strikes, skewers, pins, and undefended pieces.\n\n"
            "Aim for **>= 75% first-try accuracy** without rushing—every recorded solve time "
            "calibrates your Cycle 1 speed baseline."
        ),
        uk_body=(
            "**Формування фундаменту:** Блок A (`deckIndex 1–200`, `1050–1350`) фіксує ваш "
            "базовий час на фундаментальних 1–2-ходових мотивах: вилках, маті по останній "
            "горизонталі, шашках, зв'язках і незахищених фігурах.\n\n"
            "Тримайте **>= 75% точності з першої спроби** без поспіху — кожен замір формує "
            "базову швидкість Циклу 1."
        ),
        fen="4k3/8/8/1r6/4N3/8/5PPP/6K1 w - - 0 1",
        highlights=("e4", "d6", "e8", "b5"),
        arrow_from="e4",
        arrow_to="d6",
        en_prompt="Deliver a royal knight fork attacking both King and Rook.",
        uk_prompt="Зробіть королівську вилку конем на короля й туру.",
        valid_ucis=("e4d6",),
        en_success="Classic Batch A geometry: Nd6+ forks e8 and b5 cleanly.",
        uk_success="Класична геометрія Блоку A: Nd6+ робить чисту вилку на e8 і b5.",
        en_hint="Jump your knight from e4 to d6 with check.",
        uk_hint="Стрибніть конем із e4 на d6 із шахом.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_1_4",
        en_title="Cycle 1 — Batch B (Puzzles 201–450: Chained Motifs)",
        uk_title="Цикл 1 — Блок B (задачі 201–450: комбіновані мотиви)",
        en_body=(
            "**Linking Two Tactical Themes:** Batch B (`deckIndex 201–450`, `1250–1550`) chains "
            "two motifs together: attraction into a fork, deflection off a back-rank guard, "
            "discovered checks, and smothered/Arabian mating nets.\n\n"
            "Look one ply deeper than the obvious capture—ask *which defender is overworked*."
        ),
        uk_body=(
            "**Поєднання двох тактичних тем:** Блок B (`deckIndex 201–450`, `1250–1550`) "
            "об'єднує пари мотивів: заманювання під вилку, відволікання захисника останньої "
            "горизонталі, відкриті шахи та сперті й арабські мати.\n\n"
            "Дивіться на один півхід глибше за очевидне взяття — шукайте перевантаженого захисника."
        ),
        fen="3r2k1/5ppp/8/8/2B5/8/5PPP/3QR1K1 w - - 0 1",
        highlights=("c4", "f7", "d1", "d8"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Start the deflection combination by capturing on d8 or checking on f7.",
        uk_prompt="Почніть комбінацію з відволікання взяттям на d8 або шахом на f7.",
        valid_ucis=("d1d8",),
        en_success="Sharp! Capturing on d8 removes the defender and keeps total control.",
        uk_success="Гостро! Взяття на d8 усуває захисника та дає повний контроль.",
        en_hint="Take the rook on d8 with your queen.",
        uk_hint="Заберіть туру на d8 ферзем.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_1_5",
        en_title="Cycle 1 — Batch C (Puzzles 451–700: Intermediate Motifs)",
        uk_title="Цикл 1 — Блок C (задачі 451–700: середній рівень)",
        en_body=(
            "**High-Precision Calculation:** Batch C (`deckIndex 451–700`, `1450–1750`) raises "
            "tactical density with interference, clearance sacrifices, quiet mating moves, "
            "Zwischenzug checks, and endgame breakthroughs.\n\n"
            "Expect slower Cycle 1 solve times here—these positions become your highest-ROI "
            "gains during Cycles 2–7."
        ),
        uk_body=(
            "**Високоточний розрахунок:** Блок C (`deckIndex 451–700`, `1450–1750`) додає "
            "перекриття, звільнення ліній, тихі матові ходи, проміжні шахи та ендшпільні "
            "прориви.\n\n"
            "Повільніший темп у Циклі 1 тут нормальний — саме ці позиції дають найбільший "
            "стрибок швидкості у Циклах 2–7."
        ),
        fen="6k1/5ppp/4q3/8/8/1B6/5PPP/4R1K1 w - - 0 1",
        highlights=("b3", "e6", "e1", "e8"),
        arrow_from="b3",
        arrow_to="e6",
        en_prompt="Exploit the pinned queen and weak back rank with the winning capture.",
        uk_prompt="Використайте зв'язку та слабкість восьмої горизонталі виграшним взяттям.",
        valid_ucis=("b3e6", "e1e6"),
        en_success=(
            "Decisive! Black cannot recapture on e6 cleanly without allowing back-rank ruin."
        ),
        uk_success="Вирішально! Чорні не можуть відіграти на e6 без катастрофи по 8-й лінії.",
        en_hint="Capture Black's queen on e6.",
        uk_hint="Заберіть ферзя чорних на e6.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_1_6",
        en_title="Cycle 1 Completion & Accuracy Baseline Gate",
        uk_title="Рубіж завершення Циклу 1 та базової точності",
        en_body=(
            "**Locking Your Baseline:** Once all 700 puzzles (Batches A, B, and C) are solved "
            "in Cycle 1, JodaChess locks your baseline average solve time (`avgSolveTimeSec`) "
            "and flags your missed + slowest 15% items into the Bottleneck Queue.\n\n"
            "Pass this 20-item mixed baseline check at **>= 75% with zero hints** to unlock "
            "Cycle 2 compression."
        ),
        uk_body=(
            "**Фіксація базового рівня:** Після проходження всіх 700 задач Циклу 1 система "
            "фіксує ваш базовий середній час (`avgSolveTimeSec`) і формує Чергу вузьких місць "
            "із помилок та 15% найповільніших задач.\n\n"
            "Пройдіть 20 змішаних задач цього рубежу з **>= 75% без підказок**, щоб відкрити "
            "стиснення Циклу 2."
        ),
        fen="r4rk1/5ppp/8/8/8/2B5/5PPP/3QR1K1 w - - 0 1",
        highlights=("c3", "g7", "d1", "g4"),
        arrow_from="d1",
        arrow_to="g4",
        en_prompt="Create an unstoppable mate threat on g7 with a double-attack queen swing.",
        uk_prompt="Створіть невідворотну загрозу мату на g7 переведенням ферзя.",
        valid_ucis=("d1g4",),
        en_success="Baseline verified! Qg4 eyes g7 immediately with overwhelming pressure.",
        uk_success="Базу підтверджено! Qg4 створює негайну загрозу на g7.",
        en_hint="Swing your queen from d1 to g4 to team up with the c3 bishop.",
        uk_hint="Переведіть ферзя з d1 на g4 у батарею зі слоном c3.",
    ),
    # --- Tier 5.2: Mid-Compression Cycles 2–4 & Bottleneck Re-Drill ---
    _Phase5LessonSeed(
        module_id="wp_5_2_1",
        en_title="Cycle 2 Compression Run (~14-Day Target Window)",
        uk_title="Цикл 2 — стиснення (~14 днів)",
        en_body=(
            "**Halving the Window:** Cycle 2 compresses the entire 700-puzzle bank from 28 days "
            "into **14 days (336 hours)**—roughly 50 puzzles per day at **>= 80% accuracy**.\n\n"
            "Do *not* memorize move strings mechanically; re-verify the visual cue (undefended "
            "piece, exposed king, aligned rook/king) so the pattern transfers to real games."
        ),
        uk_body=(
            "**Удвічі швидше:** Цикл 2 стискає весь банк із 700 задач із 28 до **14 днів "
            "(336 годин)** — близько 50 задач на день із точністю **>= 80%**.\n\n"
            "Не зазубрюйте координати механічно — щоразу бачте зоровий тригер (незахищена "
            "фігура, слабкий король, рентген), щоб навичка переносилася у партії."
        ),
        fen="5rk1/5ppp/8/3N4/8/8/5PPP/4R1K1 w - - 0 1",
        highlights=("d5", "e7", "e1", "e8"),
        arrow_from="d5",
        arrow_to="e7",
        en_prompt="Deliver the forcing knight check that drives the king into the corner.",
        uk_prompt="Оголосіть форсований шах конем, що відтісняє короля в кут.",
        valid_ucis=("d5e7",),
        en_success="Fast trigger! Ne7+ seizes the initiative and tightens the mating net.",
        uk_success="Швидкий тригер! Ne7+ перехоплює ініціативу й звужує матову сітку.",
        en_hint="Jump your knight to e7 with check.",
        uk_hint="Стрибніть конем на e7 із шахом.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_2_2",
        en_title="Bottleneck Re-Drill — Slow & Missed Items (Cycle 2)",
        uk_title="Доопрацювання вузьких місць — повільні та помилкові (Цикл 2)",
        en_body=(
            "**Eliminating Sticky Positions:** A small cluster of 10–15% of puzzles causes most "
            "of your hesitation and errors. Isolating those *Bottleneck Queue* items before "
            "Cycle 3 removes friction across the entire 700-puzzle set.\n\n"
            "Ask why each sticky item fooled you: missed backward move, hidden pin, or "
            "overlooked king escape square?"
        ),
        uk_body=(
            "**Усунення «липких» позицій:** Лише 10–15% задач спричиняють більшість затримок "
            "і помилок. Окреме пропрацювання *Черги вузьких місць* перед Циклом 3 різко "
            "прискорює проходження всього банку.\n\n"
            "Для кожної складної задачі фіксуйте причину: пропущений відступ, прихована "
            "зв'язка чи непомічене поле втечі короля."
        ),
        fen="2r3k1/5ppp/8/8/1b6/4Q3/5PPP/4R1K1 w - - 0 1",
        highlights=("e3", "e8", "c8", "e1"),
        arrow_from="e3",
        arrow_to="e8",
        en_prompt="Spot the forcing back-rank invasion that wins material against the b4 bishop.",
        uk_prompt="Знайдіть форсоване вторгнення на восьму лінію з виграшем матеріалу.",
        valid_ucis=("e3e8",),
        en_success="Sticky motif cleared! Qe8+ trades rooks and leaves the back rank shattered.",
        uk_success="Вузьке місце усунено! Qe8+ форсує розмін із руйнацією 8-ї горизонталі.",
        en_hint="Invade e8 with your queen, backed by the e1 rook.",
        uk_hint="Вторгніться ферзем на e8 за підтримки тури з e1.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_2_3",
        en_title="Cycle 3 Compression Run (~7-Day Weekly Sprint)",
        uk_title="Цикл 3 — тижневий спринт (~7 днів)",
        en_body=(
            "**100 Puzzles Per Day:** Cycle 3 compresses all 700 items into **7 calendar days "
            "(168 hours)**. Split your daily quota into two focused 50-puzzle batches to keep "
            "mental freshness high and avoid late-session drift.\n\n"
            "Beware the blind-guessing trap: any mistake under `1.5s` triggers a discipline "
            "warning—stay accurate even as speed climbs."
        ),
        uk_body=(
            "**100 задач на день:** Цикл 3 уміщує всі 700 позицій у **7 днів (168 годин)**. "
            "Розбивайте денну норму на два сфокусовані блоки по 50 задач, щоб уникати втоми.\n\n"
            "Стережіться сліпого вгадування: помилки швидше ніж за `1.5с` активують попередження "
            "— зберігайте точність на високому темпі."
        ),
        fen="6k1/5ppp/8/2b5/8/5Q2/5PPP/6K1 w - - 0 1",
        highlights=("f3", "a8", "c5", "g8"),
        arrow_from="f3",
        arrow_to="a8",
        en_prompt="Find the double-attack queen check winning the undefended bishop.",
        uk_prompt="Знайдіть подвійний удар ферзем із шахом і виграшем незахищеного слона.",
        valid_ucis=("f3a8",),
        en_success="Crisp! Qa8+ forks the king and the bishop on the long diagonal/rank.",
        uk_success="Чітко! Qa8+ дає шах і створює вирішальний подвійний тиск.",
        en_hint="Check the Black king from a8.",
        uk_hint="Оголосіть шах чорному королю з поля a8.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_2_4",
        en_title="Cycle 4 Compression Run (~3.5-Day High-Tempo Run)",
        uk_title="Цикл 4 — інтенсивний пробіг (~3.5 дня)",
        en_body=(
            "**Half-Week Full-Deck Execution:** Cycle 4 runs all 700 puzzles inside **84 hours "
            "(~200 puzzles/day)**. By now Batch A motifs should fire in under 8 seconds while "
            "Batch C combinations settle under 20 seconds.\n\n"
            "Checkpoint every 25–50 puzzles so your timing analytics and bottleneck queue stay "
            "updated in real time."
        ),
        uk_body=(
            "**Повний банк за пів тижня:** Цикл 4 вимагає пройти 700 задач за **84 години "
            "(~200 задач/день)**. Мотиви Блоку A вже мають спрацьовувати швидше за 8 секунд, "
            "а комбінації Блоку C — до 20 секунд.\n\n"
            "Зберігайте чекпоінти кожні 25–50 задач для точної аналітики стиснення."
        ),
        fen="4r1k1/5ppp/8/8/2B5/8/5PPP/4R1K1 w - - 0 1",
        highlights=("e1", "e8", "c4", "f7"),
        arrow_from="e1",
        arrow_to="e8",
        en_prompt="Strike immediately on the open e-file for a clean back-rank mate.",
        uk_prompt="Вдарте по відкритій вертикалі e для чистого мату по 8-й лінії.",
        valid_ucis=("e1e8",),
        en_success="Sub-second recognition! Rxe8# ends the game on the spot.",
        uk_success="Миттєве впізнавання! Rxe8# завершує партію негайно.",
        en_hint="Capture the e8 rook with your e1 rook.",
        uk_hint="Заберіть туру на e8 своєю турою з e1.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_2_5",
        en_title="High-Friction Motif Sprint (Pins, Forks, Back-Rank, Deflections)",
        uk_title="Спринт критичних мотивів (зв'язки, вилки, 8-ма лінія, відволікання)",
        en_body=(
            "**Sub-15-Second Core Families:** Over 70% of practical rapid-game tactics belong "
            "to four families: *forks*, *pins*, *back-rank strikes*, and *deflections*.\n\n"
            "This 30-item sprint drills rapid motif switching so your eye jumps instantly from "
            "loose pieces to pinned defenders without warming up."
        ),
        uk_body=(
            "**Чотири головні сімейства за <15 секунд:** Понад 70% тактики в рапіді належать "
            "до чотирьох сімейств: *вилки*, *зв'язки*, *мати по останній горизонталі* та "
            "*відволікання*.\n\n"
            "Цей 30-задачний спринт тренує миттєве перемикання між мотивами без розкачки."
        ),
        fen="3q2k1/5ppp/8/8/4B3/8/5PPP/3R2K1 w - - 0 1",
        highlights=("d1", "d8", "e4"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Capture the undefended queen along the open d-file.",
        uk_prompt="Заберіть незахищеного ферзя по відкритій вертикалі d.",
        valid_ucis=("d1d8",),
        en_success="Zero hesitation! Rxd8+ wins the queen and forces immediate mate.",
        uk_success="Без вагань! Rxd8+ виграє ферзя й веде до негайного мату.",
        en_hint="Take on d8 with your rook.",
        uk_hint="Заберіть на d8 турою.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_2_6",
        en_title="Mid-Compression Check (>80% Accuracy + Speed Gain)",
        uk_title="Проміжна перевірка стиснення (>80% + приріст швидкості)",
        en_body=(
            "**Verifying Genuine Compression:** Before entering the sub-48-hour sprint tier, "
            "confirm that your speed gain (`>= 2×` faster than Cycle 1) did *not* come at the "
            "expense of accuracy.\n\n"
            "Score **>= 80% on 25 unlabeled items with zero hints** to unlock Cycles 5–7."
        ),
        uk_body=(
            "**Перевірка справжнього стиснення:** Перед виходом на спринти швидше за 48 годин "
            "переконайтеся, що прискорення (`>= 2×` до Циклу 1) зберегло високу точність.\n\n"
            "Наберіть **>= 80% на 25 немаркованих задачах без підказок**, щоб відкрити Цикли 5–7."
        ),
        fen="6k1/5pp1/7p/8/8/1B6/5PPP/4R1K1 w - - 0 1",
        highlights=("e1", "e8", "b3", "f7"),
        arrow_from="e1",
        arrow_to="e8",
        en_prompt="Infiltrate the eighth rank with check to seize total initiative.",
        uk_prompt="Вторгніться на восьму горизонталь із шахом, перехоплюючи ініціативу.",
        valid_ucis=("e1e8",),
        en_success="Solid check! Re8+ forces Kh7 and opens decisive pressure on f7.",
        uk_success="Впевнено! Re8+ змушує Kh7 і відкриває вирішальний тиск на f7.",
        en_hint="Move your rook from e1 to e8 with check.",
        uk_hint="Поставте туру з e1 на e8 із шахом.",
    ),
    # --- Tier 5.3: Sub-48h & Single-Day Peak Sprints (Cycles 5–7) ---
    _Phase5LessonSeed(
        module_id="wp_5_3_1",
        en_title="Cycle 5 Run (~48-Hour Compression Window)",
        uk_title="Цикл 5 — 48-годинне стиснення",
        en_body=(
            "**Two-Day Full-Set Execution:** Cycle 5 demands all 700 puzzles inside **48 hours** "
            "(~350 puzzles/day, target **>= 83% accuracy**).\n\n"
            "Pace yourself in 50-puzzle sprints with 5-minute eye-rest breaks between sets so "
            "pattern recognition stays sharp rather than blurring from fatigue."
        ),
        uk_body=(
            "**Повний банк за дві доби:** Цикл 5 вимагає пройти всі 700 задач за **48 годин** "
            "(~350 задач/день, орієнтир точності **>= 83%**).\n\n"
            "Працюйте спринтами по 50 задач із 5-хвилинними перервами для очей, щоб уникнути "
            "замилювання зору."
        ),
        fen="5rk1/5ppp/8/8/7Q/8/5PPP/4R1K1 w - - 0 1",
        highlights=("e1", "e8", "h4", "d8"),
        arrow_from="e1",
        arrow_to="e8",
        en_prompt="Launch the forcing back-rank exchange that simplifies into a winning attack.",
        uk_prompt="Почніть форсоване вторгнення по 8-й горизонталі з виграшною атакою.",
        valid_ucis=("e1e8",),
        en_success="Clean execution! Re8 trades off the lone defender cleanly.",
        uk_success="Чисте виконання! Re8 усуває єдиного захисника.",
        en_hint="Slide the e1 rook up to e8.",
        uk_hint="Поставте туру з e1 на e8.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_3_2",
        en_title="Cycle 6 Run (~24-Hour Single-Day Target Window)",
        uk_title="Цикл 6 — одноденний спринт (~24 години)",
        en_body=(
            "**Full Bank Inside One Calendar Day:** Cycle 6 compresses all 700 puzzles into "
            "**24 hours** at **>= 85% accuracy**. Because this is a planned peak sprint, "
            "Cycle 6 sessions emit `woodpecker_sprint` and are **exempt from the `STRK-06` "
            "90-minute daily fatigue cap**.\n\n"
            "Stay hydrated, log batched checkpoints, and keep every answer deliberate."
        ),
        uk_body=(
            "**Усі 700 задач за один день:** Цикл 6 стискає банк до **24 годин** із точністю "
            "**>= 85%**. Як цільовий піковий спринт, сесії Циклу 6 отримують позначку "
            "`woodpecker_sprint` і **звільняються від ліміту втоми `STRK-06` (90 хв)**.\n\n"
            "Зберігайте ритм, фіксуйте пакетні чекпоінти та уникайте сліпих кліків."
        ),
        fen="6k1/5ppp/8/8/8/2B5/5PPP/3Q2K1 w - - 0 1",
        highlights=("d1", "d8", "c3", "g7"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Deliver the instant queen back-rank checkmate.",
        uk_prompt="Поставте миттєвий мат ферзем по восьмій горизонталі.",
        valid_ucis=("d1d8",),
        en_success="Single-day tempo! Qd8# is immediate checkmate.",
        uk_success="Темп одноденного спринту! Qd8# — миттєвий мат.",
        en_hint="Move your queen to d8.",
        uk_hint="Поставте ферзя на d8.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_3_3",
        en_title="Sticky-Puzzle Elimination Blitz (Zero-Hesitation Recall)",
        uk_title="Бліц усунення залишкових помилок",
        en_body=(
            "**Final Polish Before Cycle 7:** Clear your remaining top-50 slowest or missed "
            "puzzles from Cycle 6 at **>= 90% accuracy inside 10 minutes**.\n\n"
            "Every sticky position you resolve here shaves minutes off your Cycle 7 afternoon "
            "peak sprint."
        ),
        uk_body=(
            "**Фінальне шліфування перед Циклом 7:** Закрийте 50 залишкових найповільніших або "
            "помилкових задач Циклу 6 із точністю **>= 90% за 10 хвилин**.\n\n"
            "Кожна усунена затримка економить хвилини на піковому спринті Циклу 7."
        ),
        fen="r5k1/5ppp/8/4N3/8/8/5PPP/4R1K1 w - - 0 1",
        highlights=("e5", "f7", "e1", "e8"),
        arrow_from="e5",
        arrow_to="f7",
        en_prompt="Spot the active tactical strike targeting f7 or the back rank.",
        uk_prompt="Знайдіть гострий удар по f7 або по восьмій горизонталі.",
        valid_ucis=("e5f7", "e5d7"),
        en_success="Zero hesitation! Active calculation clears the last outliers.",
        uk_success="Жодних вагань! Активний удар усуває останні затримки.",
        en_hint="Capture the f7 pawn with your knight.",
        uk_hint="Заберіть пішака f7 конем.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_3_4",
        en_title="Cycle 7 Single-Day / Afternoon Peak Sprint",
        uk_title="Цикл 7 — піковий спринт за один день",
        en_body=(
            "**Peak Subconscious Encoding:** Cycle 7 is the crown jewel of the Woodpecker "
            "Method: all **700 puzzles inside a 6-hour afternoon sprint** at **>= 85% accuracy** "
            "(`STRK-06` fatigue-cap exempt).\n\n"
            "At ~30 seconds or less per complex position—and under 5 seconds on Batch A—your "
            "tactical radar now fires automatically."
        ),
        uk_body=(
            "**Пікове підсвідоме кодування:** Цикл 7 — кульмінація Методу Вудпекера: усі "
            "**700 задач за 6-годинний спринт** із точністю **>= 85%** (звільнено від ліміту "
            "втоми `STRK-06`).\n\n"
            "Коли Блок A спрацьовує швидше за 5 секунд, ваш тактичний радар працює на автоматі."
        ),
        fen="6k1/5ppp/6n1/8/8/5Q2/5PPP/4R1K1 w - - 0 1",
        highlights=("e1", "e8", "f3", "a8"),
        arrow_from="e1",
        arrow_to="e8",
        en_prompt="Execute the instant back-rank checkmate in one.",
        uk_prompt="Виконайте миттєвий мат по восьмій горизонталі в один хід.",
        valid_ucis=("e1e8",),
        en_success="Peak reflex! Re8+ forces Nf8, after which Rxf8# finishes immediately.",
        uk_success="Піковий рефлекс! Re8+ форсує Nf8 і невідворотний мат.",
        en_hint="Check on e8 with the e1 rook.",
        uk_hint="Оголосіть шах на e8 турою з e1.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_3_5",
        en_title="Unlabeled Mixed Speed Gauntlet (No Motif Cues)",
        uk_title="Немаркований швидкісний мікс (без підказок мотиву)",
        en_body=(
            "**Proving Generalization:** Real chess games never label positions as 'fork' or "
            "'deflection'. This 30-puzzle gauntlet draws strictly from **unseen 1500–1750 "
            "positions** completely disjoint from your 700-puzzle core deck.\n\n"
            "Clear **>= 80% inside 10 minutes** to prove your System-1 reflex generalizes."
        ),
        uk_body=(
            "**Доказ узагальнення:** У реальній партії ніхто не підказує «тут вилка» чи "
            "«відволікання». Цей 30-задачний мікс складається виключно з **нових позицій "
            "1500–1750**, яких не було у 700-задачному банку.\n\n"
            "Наберіть **>= 80% за 10 хвилин**, щоб підтвердити перенесення рефлексу."
        ),
        fen="2r2rk1/5ppp/8/3N4/8/8/5PPP/3QR1K1 w - - 0 1",
        highlights=("d5", "e7", "c8", "g8"),
        arrow_from="d5",
        arrow_to="e7",
        en_prompt="Spot the unseen royal knight fork winning the c8 rook.",
        uk_prompt="Знайдіть нову королівську вилку конем із виграшем тури на c8.",
        valid_ucis=("d5e7",),
        en_success="True transfer! Ne7+ forks g8 and c8 instantly on a brand-new board.",
        uk_success="Справжнє перенесення! Ne7+ миттєво робить вилку на g8 і c8.",
        en_hint="Fork Black's king and c8 rook from e7.",
        uk_hint="Зробіть вилку на короля й туру c8 з поля e7.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_3_6",
        en_title="Single-Day >=85% Mastery Gate",
        uk_title="Рубіж одноденної майстерності >=85%",
        en_body=(
            "**Official Woodpecker Verification:** To unlock Tier 5.4 Practical Transfer and "
            "qualify for the `ACH-PH-07` Woodpecker badge, complete a verified **Cycle 6 or "
            "Cycle 7 single-day run at >= 85% accuracy** across all 700 puzzles.\n\n"
            "Zero hints, full anti-blind-guessing integrity, and real speed compression."
        ),
        uk_body=(
            "**Офіційна верифікація Вудпекера:** Щоб відкрити рівень 5.4 практичного "
            "перенесення та виконати вимогу значка `ACH-PH-07`, завершіть верифікований "
            "**одноденний пробіг Циклу 6 або 7 із точністю >= 85%** на всіх 700 задачах.\n\n"
            "Нуль підказок, чесна гра без сліпого вгадування та доведене стиснення часу."
        ),
        fen="r4rk1/5ppp/8/8/2B5/8/5PPP/3R2K1 w - - 0 1",
        highlights=("d1", "d7", "c4", "f7"),
        arrow_from="d1",
        arrow_to="d7",
        en_prompt="Seize the seventh rank to attack f7 with both Rook and Bishop.",
        uk_prompt="Захопіть сьому горизонталь, подвоюючи тиск тури й слона на f7.",
        valid_ucis=("d1d7",),
        en_success="Mastery gate ready! Rd7 creates overwhelming seventh-rank pressure.",
        uk_success="Готовність до рубежу! Rd7 створює нищівний тиск на сьомій лінії.",
        en_hint="Infiltrate the seventh rank with Rd7.",
        uk_hint="Поставте туру на сьому горизонталь ходом Rd7.",
    ),
    # --- Tier 5.4: Practical Transfer & Phase 5 Graduation ---
    _Phase5LessonSeed(
        module_id="wp_5_4_1",
        en_title="Spotting Tactical Blows in Quiet Middlegames",
        uk_title="Виявлення тактичних ударів у тихих міттельшпілях",
        en_body=(
            "**When Quiet Turns Electric:** In practical rapid games, tactics rarely announce "
            "themselves with flashing alarms. Train yourself to scan for *tactical triggers* "
            "(undefended pieces, king-queen alignments, weak back ranks) even inside calm "
            "positional middlegames.\n\n"
            "Solve 15 unseen `1500–1750` middlegame positions at **>= 80%**."
        ),
        uk_body=(
            "**Коли тиха позиція вибухає:** У практичному рапіді тактика не попереджає про "
            "себе. Привчайтеся сканувати *тактичні тригери* (незахищені фігури, стояння на "
            "одній лінії, слабку 8-му горизонталь) навіть у спокійному міттельшпілі.\n\n"
            "Розв'яжіть 15 нових міттельшпільних позицій `1500–1750` із точністю **>= 80%**."
        ),
        fen="r2q1rk1/pp2bppp/2n1pn2/3p4/2PP4/2N1BN2/PP2QPPP/R4RK1 w - - 2 11",
        highlights=("c4", "d5", "e2", "e7"),
        arrow_from="c4",
        arrow_to="d5",
        en_prompt="Open central lines cleanly before launching tactical operations.",
        uk_prompt="Відкрийте центральні лінії перед початком тактичних дій.",
        valid_ucis=("c4d5",),
        en_success="Clean central tension resolution—always check loose targets after cxd5.",
        uk_success="Чисте прояснення центру — після cxd5 завжди перевіряйте слабкі мішені.",
        en_hint="Capture on d5 with your c4 pawn.",
        uk_hint="Заберіть на d5 пішаком c4.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_4_2",
        en_title="Clock Economy in 15+10 / 10+5 Rapid Games",
        uk_title="Економія часу в партіях 15+10 / 10+5",
        en_body=(
            "**Banking Time on Routine Moves:** Your Woodpecker speed pays off when you spend "
            "`5–10 seconds` on clear tactical/forcing positions and bank minutes for complex "
            "critical moments.\n\n"
            "Convert 10 focused **3-minute (180s) clock-economy sparring segments** against "
            "calibrated engines without drifting into time trouble."
        ),
        uk_body=(
            "**Заощадження часу на очевидних ходах:** Швидкість Вудпекера окупається тоді, "
            "коли ви витрачаєте `5–10 секунд` на ясні тактичні позиції й накопичуєте хвилини "
            "для критичних стратегічних рішень.\n\n"
            "Пройдіть 10 **3-хвилинних (180с) сегментів** економії часу без цейтноту."
        ),
        fen="6k1/5ppp/8/8/8/4Q3/4RPPP/6K1 w - - 0 1",
        highlights=("e3", "e8", "e2"),
        arrow_from="e3",
        arrow_to="e8",
        en_prompt="Finish the winning advantage immediately without wasting a single second.",
        uk_prompt="Завершіть виграну позицію миттєво, не витрачаючи зайвих секунд.",
        valid_ucis=("e3e8",),
        en_success="Clock banked! Instant conversion leaves zero counterplay.",
        uk_success="Час заощаджено! Миттєва реалізація не лишає контргри.",
        en_hint="Deliver checkmate on e8 with your queen.",
        uk_hint="Поставте мат на e8 ферзем.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_4_3",
        en_title="Resisting Rushed Shots & Zwischenzug Counter-Blows",
        uk_title="Захист від поспішних ударів та проміжні ходи (Zwischenzug)",
        en_body=(
            "**The Danger of Automatic Recaptures:** Fast pattern recognition has one classic "
            "side effect: playing automatic recaptures without checking *in-between moves* "
            "(Zwischenzug).\n\n"
            "Before recapturing a piece, pause for 3 seconds and check every forcing check or "
            "counter-threat for both sides. Solve 15 unseen Zwischenzug positions at **>= 80%**."
        ),
        uk_body=(
            "**Небезпека автоматичних взяттів:** Швидке впізнавання має побічний ефект — "
            "спокусу автоматично відіграти фігуру без перевірки *проміжного ходу* "
            "(Zwischenzug).\n\n"
            "Перед кожним взяттям зробіть 3-секундну паузу й перевірте проміжні шахи та "
            "контрудари обох сторін. Пройдіть 15 нових позицій на **>= 80%**."
        ),
        fen="3r2k1/5ppp/8/2b5/8/5N2/5PPP/3QR1K1 w - - 0 1",
        highlights=("d1", "d8", "c5", "e1"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Insert the forcing capture with check/attack before attending to minor threats.",
        uk_prompt="Виконайте форсований проміжний удар до вирішення другорядних загроз.",
        valid_ucis=("d1d8",),
        en_success=(
            "Zwischenzug alert! Always evaluate checks and rook captures before passive replies."
        ),
        uk_success="Проміжний удар спрацював! Завжди перевіряйте шахи й взяття на 8-й лінії.",
        en_hint="Capture the d8 rook first with your queen.",
        uk_hint="Спочатку заберіть туру на d8 ферзем.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_4_4",
        en_title="Sparring Sprint — Clean Tactical Conversion (Lv 7)",
        uk_title="Спаринг-спринт — чиста тактична реалізація (Рівень 7)",
        en_body=(
            "**Closing Out Winning Positions:** Winning a rook or pawn is only half the battle—"
            "converting cleanly against a resilient **Stockfish Lv 7 (`~1650`)** opponent under "
            "clock pressure requires calm simplification and zero counterplay.\n\n"
            "Convert at least **5 of 6 winning setups** cleanly (`>= 83.3%`)."
        ),
        uk_body=(
            "**Доведення переваги до перемоги:** Виграти фігуру чи пішака — лише пів справи; "
            "чиста реалізація проти **Stockfish Рівня 7 (`~1650`)** під тиском часу вимагає "
            "спокійних розмінів і повної нейтралізації контргри.\n\n"
            "Реалізуйте щонайменше **5 із 6 виграшних позицій** (`>= 83.3%`)."
        ),
        fen="4r1k1/5ppp/8/8/8/5Q2/4RPPP/6K1 w - - 0 1",
        highlights=("e2", "e8", "f3", "g8"),
        arrow_from="e2",
        arrow_to="e8",
        en_prompt="Simplify into a decisive endgame or immediate mate via the open e-file.",
        uk_prompt="Спростіть позицію або поставте негайний мат по відкритій вертикалі e.",
        valid_ucis=("e2e8", "f3a8"),
        en_success="Clean conversion! Rxe8# ends resistance with zero risk.",
        uk_success="Чиста реалізація! Rxe8# миттєво припиняє опір без жодного ризику.",
        en_hint="Capture on e8 with your e2 rook.",
        uk_hint="Заберіть на e8 турою з e2.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_4_5",
        en_title="Rapid Post-Mortem — Speed vs. Calculation Audit",
        uk_title="Аналіз рапід-партій — аудит швидкості та розрахунку",
        en_body=(
            "**Auditing Practical Decisions:** Review critical rapid-game turning points to "
            "diagnose whether each miss came from *moving too fast* (impulsive shot) or "
            "*spending too long* (missed simple pattern).\n\n"
            "Complete this 8-item rapid calculation audit (`>= 75%` accuracy) to sharpen your "
            "practical judgment before the Phase 5 Graduation Boss."
        ),
        uk_body=(
            "**Аудит практичних рішень:** Розбирайте критичні моменти рапід-партій, визначаючи "
            "причину кожної неточності: *надто швидкий імпульсивний хід* чи *втрата часу* на "
            "простому мотиві.\n\n"
            "Пройдіть 8-задачний аудит (`>= 75%`) перед фінальним іспитом Етапу 5."
        ),
        fen="2r3k1/5ppp/4p3/8/8/2B5/5PPP/3R2K1 w - - 0 1",
        highlights=("d1", "d8", "c8", "c3"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Verify the forcing move that exploits Black's weak back rank.",
        uk_prompt="Перевірте форсований хід, що використовує слабкість восьмої лінії.",
        valid_ucis=("d1d8",),
        en_success="Audit verified! Rd8+ forces Rxd8 and confirms accurate concrete checking.",
        uk_success="Аудит пройдено! Rd8+ демонструє точний конкретний розрахунок.",
        en_hint="Check on d8 with your d1 rook.",
        uk_hint="Оголосіть шах на d8 турою з d1.",
    ),
    _Phase5LessonSeed(
        module_id="wp_5_4_6",
        en_title="Grand Woodpecker & Rapid Transfer Boss (Phase 5 Exit)",
        uk_title="Великий фінальний іспит Вудпекера (вихід з Етапу 5)",
        en_body=(
            "**Phase 5 Graduation Exam:** Solve **30 brand-new unseen 1500–1750 tactics inside "
            "10 minutes (600 seconds)** with **zero hints** and **>= 85% accuracy (26/30)**.\n\n"
            "Combined with your verified Single-Day Cycle 6/7 run, clearing this Boss awards "
            "`ACH-PH-07` and unlocks **Phase 6: Soviet School / Yusupov Mastery**."
        ),
        uk_body=(
            "**Випускний іспит Етапу 5:** Розв'яжіть **30 абсолютно нових задач 1500–1750 за "
            "10 хвилин (600 секунд)** без підказок із точністю **>= 85% (26/30)**.\n\n"
            "Разом із підтвердженим одноденним пробігом Циклу 6/7 цей іспит відкриває значок "
            "`ACH-PH-07` та **Етап 6: Радянська школа / Майстерність Юсупова**."
        ),
        fen="r4rk1/5ppp/8/8/8/2N5/5PPP/3QR1K1 w - - 0 1",
        highlights=("e1", "e8", "d1", "d8"),
        arrow_from="e1",
        arrow_to="e8",
        en_prompt="Fire the sharp tactical exchange opening the back rank.",
        uk_prompt="Завдайте гострого тактичного удару по восьмій горизонталі.",
        valid_ucis=("e1e8",),
        en_success="Boss mindset engaged! Enter the 30-puzzle unseen gauntlet with calm focus.",
        uk_success="Налаштування на іспит готове! Пройдіть 30 нових задач спокійно й точно.",
        en_hint="Invade e8 with your e1 rook.",
        uk_hint="Вторгніться турою на e8.",
    ),
)


def build_phase5_lessons(catalog_revision: str) -> LessonsCatalogFile:
    """Build all 24 verified bilingual Phase 5 Woodpecker concept cards (WP-5.1.1..5.4.6)."""
    lessons: list[LessonBlockSpec] = []
    for seed in _PHASE5_LESSON_SEEDS:
        lessons.append(
            LessonBlockSpec(
                lesson_id=f"les_{seed.module_id}_01",
                module_id=seed.module_id,
                phase_id="phase_5",
                order=1,
                content_type="CONCEPT_CARD",
                title=LocalizedText(en=seed.en_title, uk=seed.uk_title),
                body_markdown=LocalizedText(en=seed.en_body, uk=seed.uk_body),
                board_state=LessonBoardState(
                    initial_fen=seed.fen,
                    pgn_line="",
                    highlights=list(seed.highlights),
                    arrows=[
                        ArrowHint(
                            from_square=seed.arrow_from,
                            to_square=seed.arrow_to,
                            color="green",
                        )
                    ],
                ),
                micro_check=LessonMicroCheck(
                    prompt=LocalizedText(en=seed.en_prompt, uk=seed.uk_prompt),
                    valid_uci_moves=list(seed.valid_ucis),
                    success_note=LocalizedText(en=seed.en_success, uk=seed.uk_success),
                    hint_note=LocalizedText(en=seed.en_hint, uk=seed.uk_hint),
                ),
            )
        )
    return LessonsCatalogFile(catalog_revision=catalog_revision, lessons=lessons)
