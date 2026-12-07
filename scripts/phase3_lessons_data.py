"""Bilingual EN/UK Phase 3 Endgame Concept Cards (24 modules, EG-3.1.1..3.4.6, #56)."""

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
class _Phase3LessonSeed:
    """Compact blueprint for one verified bilingual Phase 3 concept card."""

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


_PHASE3_LESSON_SEEDS: tuple[_Phase3LessonSeed, ...] = (
    _Phase3LessonSeed(
        module_id="eg_3_1_1",
        en_title="The Rule of the Square (Pawn Race Geometry)",
        uk_title="Правило квадрата (геометрія пішакових перегонів)",
        en_body=(
            "**Core Rule:** Draw an imaginary square from a passed pawn to its promotion "
            "square and sideways toward the enemy king.\n\n"
            "If the defending king cannot step inside that square on its turn, the pawn "
            "queens without any king support. Push immediately when the enemy king sits outside."
        ),
        uk_body=(
            "**Ключове правило:** Побудуйте уявний квадрат від прохідного пішака до поля "
            "перетворення та вбік ворожого короля.\n\n"
            "Якщо король суперника не встигає ступити в цей квадрат на своєму ході, пішак "
            "проходить у ферзі без допомоги власного короля."
        ),
        fen="8/8/8/P7/5k2/8/8/6K1 w - - 0 1",
        highlights=("a5", "a8", "d8", "d5", "a6"),
        arrow_from="a5",
        arrow_to="a6",
        en_prompt="Black's king on f4 is outside the square. Advance the passed pawn.",
        uk_prompt="Чорний король на f4 поза квадратом. Просуньте прохідного пішака.",
        valid_ucis=("a5a6",),
        en_success="Unstoppable! After a6, Black's king cannot enter the a6-c6-c8-a8 square.",
        uk_success="Нестримно! Після a6 чорний король не встигає в квадрат a6-c6-c8-a8.",
        en_hint="Push the passed pawn on a5 one square forward.",
        uk_hint="Посуньте прохідного пішака з a5 на одне поле вперед.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_1_2",
        en_title="Protected & Outside Passed Pawns (Decoy Technique)",
        uk_title="Захищений і віддалений прохідний пішак (відволікання)",
        en_body=(
            "**Decoy Principle:** An outside passed pawn acts like a magnet that drags the "
            "defending king to the edge of the board.\n\n"
            "Once the enemy king abandons the opposite wing to stop your decoy pawn, your own "
            "king raids the undefended pawns and converts effortlessly."
        ),
        uk_body=(
            "**Принцип відволікання:** Віддалений прохідний пішак притягує ворожого короля "
            "на край дошки.\n\n"
            "Щойно король суперника кидає протилежний фланг, ваш король забирає його "
            "незахищені пішаки та легко виграє."
        ),
        fen="8/5pp1/4k3/8/P7/8/5PPP/4K3 w - - 0 1",
        highlights=("a4", "a5", "e6", "f7", "g7"),
        arrow_from="a4",
        arrow_to="a5",
        en_prompt="Push the outside passed pawn to force Black's king away from the kingside.",
        uk_prompt="Посуньте віддаленого прохідного, щоб відтягнути чорного короля від флангу.",
        valid_ucis=("a4a5",),
        en_success="Great decoy! Black's king must chase the a-pawn while White invades.",
        uk_success="Чудове відволікання! Чорний король мусить наздоганяти пішака a.",
        en_hint="Advance your remote a-pawn from a4 to a5.",
        uk_hint="Просуньте крайнього пішака з a4 на a5.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_1_3",
        en_title="Stalemate Traps & Desperado Escapes",
        uk_title="Патові пастки та відчайдушні порятунки",
        en_body=(
            "**Two Sides of Stalemate:** When defending a lost position, look for desperado "
            "sacrifices that strip away your own legal moves.\n\n"
            "When winning with overwhelming material, always verify that your non-checking move "
            "leaves the enemy king a legal square—or deliver checkmate directly."
        ),
        uk_body=(
            "**Два боки пату:** У програній позиції шукайте відчайдушні жертви, щоб позбутися "
            "власних легальних ходів.\n\n"
            "Маючи вирішальну перевагу, завжди перевіряйте, чи не забирає тихий хід останнє "
            "поле ворожого короля — або ставте мат одразу."
        ),
        fen="7k/8/5K2/6Q1/8/8/8/8 w - - 0 1",
        highlights=("g5", "g7", "h8"),
        arrow_from="g5",
        arrow_to="g7",
        en_prompt="Avoid the Qg6 stalemate blunder—deliver clean checkmate in one.",
        uk_prompt="Уникніть патового зівка Qg6 — поставте чистий мат в один хід.",
        valid_ucis=("g5g7",),
        en_success="Clean checkmate! Checking the king prevents accidental stalemate.",
        uk_success="Чистий мат! Шах королю унеможливлює випадковий пат.",
        en_hint="Bring your queen to g7 supported by the king on f6.",
        uk_hint="Поставте ферзя на g7 під захист короля на f6.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_1_4",
        en_title="Basic Mates Under Endgame Clock Pressure",
        uk_title="Базові мати під тиском часу в ендшпілі",
        en_body=(
            "**Box & Opposition Technique:** In K+R vs. K and K+Q vs. K endgames, shrink the "
            "enemy king's box systematically without chasing checks.\n\n"
            "Once the enemy king is pinned to the back rank opposite your king, a single rook "
            "or queen check ends the game immediately."
        ),
        uk_body=(
            "**Метод коробки та опозиції:** У матах К+Т і К+Ф проти короля послідовно "
            "стискайте простір ворожого короля без хаотичних шахів.\n\n"
            "Коли король суперника притиснутий до краю навпроти вашого, один шах турою "
            "чи ферзем завершує партію."
        ),
        fen="4k3/R7/4K3/8/8/8/8/8 w - - 0 1",
        highlights=("e6", "e8", "a8"),
        arrow_from="a7",
        arrow_to="a8",
        en_prompt="Your king holds opposition on e6. Deliver back-rank checkmate.",
        uk_prompt="Ваш король тримає опозицію на e6. Поставте мат на 8-й горизонталі.",
        valid_ucis=("a7a8",),
        en_success="Crisp execution! Opposition plus back-rank rook equals instant mate.",
        uk_success="Чітке виконання! Опозиція плюс тура по 8-й лінії дають миттєвий мат.",
        en_hint="Slide the rook from a7 to the 8th rank.",
        uk_hint="Переведіть туру з a7 на 8-му горизонталь.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_1_5",
        en_title="Rook vs. Lone Advanced Pawn (Cutoff & Shoulder)",
        uk_title="Тура проти просунутого пішака (відрізання та плече)",
        en_body=(
            "**Stop the Pawn, March the King:** Against a lone advanced pawn, use your rook "
            "to pin, blockade, or cut off the enemy king.\n\n"
            "As soon as the pawn is frozen, rush your own king forward to surround and capture "
            "it cleanly before converting K+R vs. K."
        ),
        uk_body=(
            "**Зупиніть пішака й підведіть короля:** Проти просунутого пішака використовуйте "
            "туру для зв'язки, блокади або відрізання ворожого короля.\n\n"
            "Щойно пішак зупинений, ведіть власного короля на допомогу, щоб забрати пішака."
        ),
        fen="8/8/4K3/8/8/8/3pk3/R7 w - - 0 1",
        highlights=("d2", "e2", "a2"),
        arrow_from="a1",
        arrow_to="a2",
        en_prompt="Pin Black's pawn to the king along the 2nd rank to stop promotion.",
        uk_prompt="Зв'яжіть чорного пішака з королем по 2-й лінії, щоб зупинити перетворення.",
        valid_ucis=("a1a2",),
        en_success="Exact pin! Black cannot promote while White's king walks in to win d2.",
        uk_success="Точна зв'язка! Чорні не можуть провести пішака, поки підходить білий король.",
        en_hint="Move your rook from a1 to a2 to pin d2 against Ke2.",
        uk_hint="Зіграйте турою з a1 на a2, зв'язуючи пішака d2 з королем на e2.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_1_6",
        en_title="Tier 3.1 Endgame Survival Mix",
        uk_title="Мікс виживання в ендшпілі (рубіж 3.1)",
        en_body=(
            "**Diagnostic Synthesis:** This gate blends unlabeled Rule-of-the-Square races, "
            "stalemate awareness, outside passers, and basic mate/cutoff drills.\n\n"
            "Hints are disabled. Ask first: is the enemy king inside the square, and does "
            "the opponent have a stalemate escape?"
        ),
        uk_body=(
            "**Діагностичний синтез:** Рубіж поєднує непідписані позиції на правило квадрата, "
            "пат, віддалених прохідних, базові мати й відрізання.\n\n"
            "Підказки вимкнені. Спершу перевіряйте квадрат пішака та можливі патові ресурси."
        ),
        fen="8/8/8/8/1p6/8/5K2/7k w - - 0 1",
        highlights=("b4", "b1", "e1", "e4", "e2"),
        arrow_from="f2",
        arrow_to="e2",
        en_prompt="Step inside the square of Black's b4 pawn immediately.",
        uk_prompt="Негайно ступіть королем у квадрат чорного пішака b4.",
        valid_ucis=("f2e2", "f2e3"),
        en_success="Inside the square! Your king catches the b-pawn in time.",
        uk_success="У квадраті! Ваш король встигає наздогнати пішака b.",
        en_hint="Move your king one file left onto the e-file (e2 or e3).",
        uk_hint="Зробіть крок королем ліворуч на вертикаль e (e2 або e3).",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_2_1",
        en_title="Direct & Distant Opposition",
        uk_title="Пряма та дальня опозиція",
        en_body=(
            "**King Geometry:** Two kings stand in opposition when separated by an **odd** "
            "number of squares (1 = direct, 3 or 5 = distant) along a file, rank, or diagonal.\n\n"
            "The side that *steps into* opposition forces the opponent to yield ground next move."
        ),
        uk_body=(
            "**Геометрія королів:** Королі перебувають в опозиції, коли між ними **непарна** "
            "кількість полів (1 — пряма, 3 чи 5 — дальня) по лінії або діагоналі.\n\n"
            "Той, хто *займає* опозицію своїм ходом, змушує суперника поступитися простором."
        ),
        fen="8/4k3/8/3K4/4P3/8/8/8 w - - 0 1",
        highlights=("e7", "e6", "e5"),
        arrow_from="d5",
        arrow_to="e5",
        en_prompt="Step directly opposite Black's king to seize direct opposition.",
        uk_prompt="Станьте прямо навпроти чорного короля, щоб захопити пряму опозицію.",
        valid_ucis=("d5e5",),
        en_success="Opposition seized! Black's king must step aside and cede d6 or f6.",
        uk_success="Опозицію захоплено! Чорний король мусить відступити й віддати d6 або f6.",
        en_hint="Move your king from d5 to e5 directly across from Ke7.",
        uk_hint="Переведіть короля з d5 на e5 навпроти чорного короля на e7.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_2_2",
        en_title="Key Squares for King + Pawn",
        uk_title="Ключові поля для короля з пішаком",
        en_body=(
            "**Guarantee Promotion Early:** For a non-rook pawn on ranks 2–4, the three key "
            "squares lie **two ranks ahead** (directly in front and on the two adjacent files).\n\n"
            "For a pawn on the 5th rank, all six squares on the 6th and 7th ranks in front are "
            "key squares. Occupy any key square and the pawn promotes regardless of who moves."
        ),
        uk_body=(
            "**Гарантія перетворення:** Для некрайнього пішака на 2–4-й лініях три ключові "
            "поля розташовані **через одну горизонталь попереду**.\n\n"
            "Для пішака на 5-й лінії ключовими є всі шість полів попереду на 6–7-й лініях. "
            "Захопіть ключове поле — і перемога гарантована незалежно від черги ходу."
        ),
        fen="3k4/8/8/4K3/3P4/8/8/8 w - - 0 1",
        highlights=("c6", "d6", "e6"),
        arrow_from="e5",
        arrow_to="d6",
        en_prompt="Occupy the central key square of the d4 pawn to lock in the win.",
        uk_prompt="Займіть центральне ключове поле пішака d4, щоб гарантувати виграш.",
        valid_ucis=("e5d6",),
        en_success="Key square captured! Promotion is now completely forced.",
        uk_success="Ключове поле захоплено! Перетворення пішака тепер форсоване.",
        en_hint="Step from e5 onto d6, two ranks directly ahead of the d4 pawn.",
        uk_hint="Зіграйте королем з e5 на d6 — через горизонталь перед пішаком d4.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_2_3",
        en_title="Winning K+P vs. K (Outflanking & Escort)",
        uk_title="Виграш К+П проти К (обхід і супровід)",
        en_body=(
            "**Lead With Your King:** Never push a pawn ahead of your king prematurely—lead "
            "with the king to the 6th rank first.\n\n"
            "Once your king stands on the 6th rank in front of the pawn, outflank the defender "
            "to clear the promotion path without allowing stalemate."
        ),
        uk_body=(
            "**Ведіть короля попереду:** Не поспішайте штовхати пішака поперед короля — спершу "
            "виведіть короля на 6-ту горизонталь.\n\n"
            "Коли ваш король на 6-й лінії попереду пішака, обходьте захисника з флангу, "
            "розчищаючи шлях до поля перетворення."
        ),
        fen="3k4/8/3K4/3P4/8/8/8/8 w - - 0 1",
        highlights=("d6", "e6", "c6", "d8"),
        arrow_from="d6",
        arrow_to="e6",
        en_prompt="Your king reached the 6th rank in front of d5. Outflank Black's king.",
        uk_prompt="Ваш король уже на 6-й лінії перед d5. Обійдіть чорного короля з флангу.",
        valid_ucis=("d6e6", "d6c6"),
        en_success="Winning outflank! Next you advance d6-d7 and control the queening square.",
        uk_success="Виграшний обхід! Далі просувайте d6-d7 та контролюйте поле перетворення.",
        en_hint="Step laterally to e6 (or c6) to clear the d6 square for your pawn.",
        uk_hint="Зробіть крок убік на e6 (або c6), звільняючи d6 для пішака.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_2_4",
        en_title="Drawing K+P vs. K (Defensive Opposition)",
        uk_title="Нічия К+П проти К (захисна опозиція)",
        en_body=(
            "**Retreat Straight Back:** When defending K vs. K+P, resist stepping sideways "
            "too early—retreat directly backward along the pawn's file.\n\n"
            "Wait to see which side the attacking king chooses, then step directly in front of "
            "it to seize defensive opposition and deny the key squares."
        ),
        uk_body=(
            "**Відступайте прямо назад:** Захищаючи К проти К+П, не відходьте вбік завчасно — "
            "відступайте прямо по вертикалі пішака.\n\n"
            "Дочекайтеся, який фланг обере король суперника, і ставайте прямо навпроти в "
            "захисну опозицію."
        ),
        fen="8/8/4k3/4P3/4K3/8/8/8 b - - 0 1",
        highlights=("e6", "e7", "d5", "f5"),
        arrow_from="e6",
        arrow_to="e7",
        en_prompt="Retreat straight back along the e-file to keep opposition on both wings.",
        uk_prompt="Відступіть прямо назад по вертикалі e, зберігаючи опозицію на обидва боки.",
        valid_ucis=("e6e7",),
        en_success="Textbook defense! After Kd5 you answer Kd7; after Kf5 you answer Kf7.",
        uk_success="Зразковий захист! На Kd5 відповідайте Kd7, а на Kf5 — Kf7.",
        en_hint="Move your king straight back from e6 to e7.",
        uk_hint="Відведіть короля прямо назад з e6 на e7.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_2_5",
        en_title="Rook Pawns (a/h-File) & Corner Stalemate Nuances",
        uk_title="Крайні пішаки (a/h) та кутовий пат",
        en_body=(
            "**The Edge Exception:** Rook pawns (a- and h-files) have no standard key squares "
            "because the defending king cannot be outflanked off the board.\n\n"
            "If the defending king reaches the corner—or even traps the attacking king on the "
            "edge file—the game is an automatic stalemate draw."
        ),
        uk_body=(
            "**Виняток краю дошки:** Крайні пішаки (a та h) не мають стандартних ключових "
            "полів, бо захисника неможливо обійти за межами дошки.\n\n"
            "Якщо захисний король встигає в кут або замикає атакувального короля на крайній "
            "вертикалі, позиція є нічийною."
        ),
        fen="8/2k5/8/PK6/8/8/8/8 b - - 0 1",
        highlights=("b7", "a8", "a5"),
        arrow_from="c7",
        arrow_to="b7",
        en_prompt="Step toward the a8 corner to secure the theoretical rook-pawn draw.",
        uk_prompt="Зробіть крок у бік кута a8, щоб гарантувати теоретичну нічию.",
        valid_ucis=("c7b7", "c7b8"),
        en_success="Corner secured! White cannot drive Black out of a8 without stalemate.",
        uk_success="Кут під контролем! Білі не зможуть витіснити чорних з a8 без пату.",
        en_hint="Move Black's king closer to the a8 corner (Kb7 or Kb8).",
        uk_hint="Підведіть чорного короля ближче до кута a8 (Kb7 або Kb8).",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_2_6",
        en_title="K+P vs. K Two-Way Sparring Gauntlet",
        uk_title="Двосторонній спаринг-гаунтлет К+П проти К",
        en_body=(
            "**Unlabeled Mastery Test:** Every position in this gauntlet is either a forced "
            "K+P win or a theoretical draw against strong Lv 7 defense.\n\n"
            "Evaluate immediately before your first move: check key squares, opposition, and "
            "edge-pawn traps, then convert or hold cleanly."
        ),
        uk_body=(
            "**Іспит без підказок:** Кожна позиція гаунтлета — це або форсований виграш К+П, "
            "або теоретична нічия проти сильного захисту Lv 7.\n\n"
            "Оцінюйте позицію ще до першого ходу: перевірте ключові поля, опозицію та крайні "
            "пішаки."
        ),
        fen="4k3/8/4K3/4P3/8/8/8/8 w - - 0 1",
        highlights=("e6", "d6", "f6", "e8"),
        arrow_from="e6",
        arrow_to="d6",
        en_prompt="White's king is on the 6th rank ahead of e5. Outflank to force the win.",
        uk_prompt="Білий король на 6-й лінії перед e5. Обійдіть суперника для перемоги.",
        valid_ucis=("e6d6", "e6f6"),
        en_success="Decisive outflank! Ready to enter the 10-round two-way gauntlet.",
        uk_success="Вирішальний обхід! Ви готові до 10-раундового двостороннього гаунтлета.",
        en_hint="Step to d6 or f6 so your pawn advances to e6 with full king support.",
        uk_hint="Зіграйте королем на d6 або f6, звільняючи e6 для пішака.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_3_1",
        en_title="Active Rooks & Tarrasch's Rule",
        uk_title="Активні тури та правило Тарраша",
        en_body=(
            "**Tarrasch's Rule:** Rooks belong **behind** passed pawns—both your own and your "
            "opponent's.\n\n"
            "Behind your own passer, the rook gains scope with every push. Behind the enemy "
            "passer, it attacks the pawn continuously while restricting the enemy rook."
        ),
        uk_body=(
            "**Правило Тарраша:** Тури мають стояти **позаду** прохідних пішаків — як своїх, "
            "так і суперника.\n\n"
            "Позаду власного прохідного тура посилюється з кожним кроком пішака, а позаду "
            "ворожого — тримає його під боєм і сковує фігури суперника."
        ),
        fen="8/6kr/8/P7/8/8/6K1/2R5 w - - 0 1",
        highlights=("a5", "a1", "c1"),
        arrow_from="c1",
        arrow_to="a1",
        en_prompt="Apply Tarrasch's Rule: place your rook behind your passed a-pawn.",
        uk_prompt="Застосуйте правило Тарраша: поставте туру позаду свого прохідного пішака a.",
        valid_ucis=("c1a1",),
        en_success="Active rook behind the passer! Now the a-pawn marches with full support.",
        uk_success="Активна тура позаду прохідного! Тепер пішак a впевнено йде вперед.",
        en_hint="Swing your rook from c1 to a1 directly behind the a5 pawn.",
        uk_hint="Переведіть туру з c1 на a1 прямо позаду пішака a5.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_3_2",
        en_title="Cutting Off the Enemy King Along a File or Rank",
        uk_title="Відрізання ворожого короля по вертикалі чи горизонталі",
        en_body=(
            "**Build a Rook Wall:** Before rushing your passed pawn, cut off the enemy king "
            "along a file or rank with your rook.\n\n"
            "Even a single-file cutoff forces the defender into passive defense while your own "
            "king escorts the pawn to the 7th rank."
        ),
        uk_body=(
            "**Збудуйте стіну турою:** Перш ніж штовхати прохідного, відріжте ворожого короля "
            "турою по вертикалі або горизонталі.\n\n"
            "Навіть відрізання на одну вертикаль ізолює захисника, дозволяючи вашому королю "
            "довести пішака до 7-ї лінії."
        ),
        fen="7r/5k2/8/2K5/2P5/8/8/1R6 w - - 0 1",
        highlights=("d1", "d7", "f7", "c4"),
        arrow_from="b1",
        arrow_to="d1",
        en_prompt="Cut off Black's king along the d-file so it cannot approach the c-pawn.",
        uk_prompt="Відріжте чорного короля по вертикалі d, щоб не підпустити його до пішака c.",
        valid_ucis=("b1d1",),
        en_success="Clean cutoff! Black's king is walled off while White advances Kc5-c6 and c5.",
        uk_success="Чисте відрізання! Чорний король ізольований, а білі ведуть пішака c.",
        en_hint="Place your rook on the d-file (Rb1-d1) between Black's king and your pawn.",
        uk_hint="Поставте туру на вертикаль d (Rb1-d1) між чорним королем і вашим пішаком.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_3_3",
        en_title="The Lucena Position (Building the Bridge)",
        uk_title="Позиція Луцени (побудова мосту)",
        en_body=(
            "**The Essential Winning Rook Endgame:** When your pawn reaches the 7th rank with "
            "your king in front and the enemy king cut off by at least one file, you win by "
            "**building the bridge**.\n\n"
            "Lift your rook to the **4th rank** (your opponent's 5th) so it can step in front "
            "of vertical rear checks after your king steps out."
        ),
        uk_body=(
            "**Головний виграшний туровий ендшпіль:** Коли ваш пішак на 7-й лінії, король "
            "попереду, а ворожий король відрізаний хоча б на вертикаль, ви виграєте через "
            "**побудову мосту**.\n\n"
            "Підніміть туру на **4-ту горизонталь**, щоб перекрити шахи з тилу після виходу "
            "короля."
        ),
        fen="3K4/3P1k2/8/8/8/8/r7/4R3 w - - 0 1",
        highlights=("e4", "d7", "d8", "f7"),
        arrow_from="e1",
        arrow_to="e4",
        en_prompt="Build the 4th-rank bridge to prepare your king's winning exit from d8.",
        uk_prompt="Збудуйте міст на 4-й горизонталі, готуючи вихід білого короля з d8.",
        valid_ucis=("e1e4",),
        en_success="Bridge built! Now White's king zigzags down and Re4-c4 blocks the checks.",
        uk_success="Міст збудовано! Далі білий король виходить і тура перекриває шахи.",
        en_hint="Lift the rook from e1 to the 4th rank on e4.",
        uk_hint="Підніміть туру з e1 на 4-ту горизонталь — поле e4.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_3_4",
        en_title="The Philidor Position (3rd-Rank Defense)",
        uk_title="Позиція Філідора (захист по 3-й горизонталі)",
        en_body=(
            "**The Essential Drawing Rook Endgame:** Down a pawn, place your king on the "
            "queening square and park your rook on your **3rd rank** (6th rank for Black).\n\n"
            "Keep the enemy king off the 6th rank until the pawn advances there—then drop your "
            "rook to the back rank and give relentless checks from behind."
        ),
        uk_body=(
            "**Головний нічийний туровий ендшпіль:** Без пішака тримайте короля на полі "
            "перетворення, а туру — на своїй **3-й горизонталі** (6-й для чорних).\n\n"
            "Не пускайте ворожого короля на 6-ту лінію; щойно туди стане пішак — переведіть "
            "туру в тил і давайте безперервні шахи ззаду."
        ),
        fen="1r2k3/R7/8/4K3/4P3/8/8/8 b - - 0 1",
        highlights=("b6", "d6", "e6", "f6"),
        arrow_from="b8",
        arrow_to="b6",
        en_prompt="Seize the 6th rank (Black's 3rd rank) to wall out White's king.",
        uk_prompt="Займіть 6-ту лінію (3-тю для чорних), щоб не пустити білого короля.",
        valid_ucis=("b8b6",),
        en_success="Philidor wall set! Once White pushes e6, drop the rook to b1 for rear checks.",
        uk_success="Стіна Філідора готова! Після e6 переведіть туру на b1 для шахів з тилу.",
        en_hint="Drop Black's rook from b8 to b6 along the 6th rank.",
        uk_hint="Опустіть чорну туру з b8 на b6 по 6-й горизонталі.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_3_5",
        en_title="Wrong-Colored Rook Pawn & Minor Piece Draws",
        uk_title="Слон не того кольору та нічиї легкими фігурами",
        en_body=(
            "**Corner Fortress Rule:** A bishop plus rook pawn (a/h-file) **cannot win** if "
            "the bishop does not control the promotion corner square and the defender reaches "
            "that corner.\n\n"
            "Remember: `h8` is dark (light-squared bishop fails) and `a8` is light (dark-squared "
            "bishop fails). Sprint straight for the safe corner!"
        ),
        uk_body=(
            "**Правило кутової фортеці:** Слон із крайнім пішаком (a/h) **не виграє**, якщо "
            "слон не контролює колір кутового поля перетворення, а король захисника встигає "
            "у кут.\n\n"
            "Пам'ятайте: `h8` — темне поле (білопольний слон безсилий), `a8` — світле "
            "(чорнопольний слон безсилий)."
        ),
        fen="5k2/8/8/3B3P/5K2/8/8/8 b - - 0 1",
        highlights=("h8", "d5", "g7"),
        arrow_from="f8",
        arrow_to="g7",
        en_prompt="White's light-squared bishop cannot control dark h8. Step toward the corner.",
        uk_prompt="Білопольний слон не контролює темне поле h8. Прямуйте королем до кута.",
        valid_ucis=("f8g7",),
        en_success="Fortress secured! Next move Kh8 locks in an unbreakable theoretical draw.",
        uk_success="Фортеця готова! Наступний хід Kh8 закріплює незламну теоретичну нічию.",
        en_hint="Move Black's king from f8 to g7 on the way to h8.",
        uk_hint="Переведіть чорного короля з f8 на g7 дорогою до кута h8.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_3_6",
        en_title="Lucena & Philidor 3x Streak Trial (Core Phase Gate)",
        uk_title="Серійний іспит Луцени й Філідора (6 раундів поспіль)",
        en_body=(
            "**Core Phase 3 Milestone:** Prove automatic mastery of rook endgames across **6 "
            "consecutive zero-hint rounds**—3 alternating Lucena wins and 3 Philidor draws "
            "against Stockfish Lv 7 with randomized board orientations.\n\n"
            "Any failed round resets the streak to zero. Trust the bridge and the 3rd-rank wall."
        ),
        uk_body=(
            "**Ключовий рубіж Етапу 3:** Доведіть автоматизм у турових ендшпілях у **6 раундах "
            "поспіль без підказок** — 3 перемоги в Луцені та 3 нічиї у Філідорі проти Lv 7 "
            "із випадковою орієнтацією.\n\n"
            "Будь-яка помилка обнуляє серію. Довіряйте мосту на 4-й та стіні на 3-й лінії."
        ),
        fen="4K3/4P1k1/8/8/8/8/r7/5R2 w - - 0 1",
        highlights=("f4", "e7", "e8", "g7"),
        arrow_from="f1",
        arrow_to="f4",
        en_prompt="Warm-up: start the Lucena bridge on the e-file position.",
        uk_prompt="Розминка: збудуйте міст Луцени для пішака на вертикалі e.",
        valid_ucis=("f1f4",),
        en_success="Bridge ready! Launch the 6-round Lucena & Philidor streak trial.",
        uk_success="Міст готовий! Запускайте 6-раундовий серійний іспит.",
        en_hint="Lift your rook to the 4th rank with Rf1-f4.",
        uk_hint="Підніміть туру на 4-ту горизонталь ходом Rf1-f4.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_4_1",
        en_title="Simplification: When to Trade Into an Endgame",
        uk_title="Спрощення: коли переходити в ендшпіль",
        en_body=(
            "**Golden Exchange Rule:** When ahead in material, **trade pieces (especially "
            "queens)** and keep pawns; when down material, **trade pawns** and keep active "
            "pieces.\n\n"
            "Always calculate the resulting pawn endgame one step deeper before liquidating."
        ),
        uk_body=(
            "**Золоте правило розмінів:** Маючи матеріальну перевагу, **міняйте фігури "
            "(особливо ферзів)** і бережіть пішаки; без матеріалу — **міняйте пішаки** й "
            "зберігайте активні фігури.\n\n"
            "Завжди перевіряйте пішаковий ендшпіль на один хід глибше перед спрощенням."
        ),
        fen="6k1/5ppp/5q2/8/4P3/5Q2/5PPP/6K1 w - - 0 1",
        highlights=("f3", "f6", "e4"),
        arrow_from="f3",
        arrow_to="f6",
        en_prompt="You are a clean pawn up. Simplify immediately into a winning pawn endgame.",
        uk_prompt="У вас зайвий пішак. Спростіть позицію у виграшний пішаковий ендшпіль.",
        valid_ucis=("f3f6",),
        en_success="Smart simplification! Without queens, Black has zero counterplay.",
        uk_success="Розумне спрощення! Без ферзів у чорних немає жодної контргри.",
        en_hint="Trade queens on f6 with Qf3xf6.",
        uk_hint="Розміняйте ферзів на f6 ходом Qf3xf6.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_4_2",
        en_title="Centralizing the King at the Endgame Transition",
        uk_title="Централізація короля при переході в ендшпіль",
        en_body=(
            "**The King Becomes a Fighter:** As soon as queens leave the board, your king shifts "
            "from a sheltered target to a powerful fighting piece worth roughly 4 points.\n\n"
            "Do not waste moves on passive flank pushes—march your king straight to e2/d3/e4."
        ),
        uk_body=(
            "**Король стає бойовою фігурою:** Щойно ферзі зникають із дошки, король "
            "перетворюється з об'єкта атаки на активного бійця силою близько 4 пішаків.\n\n"
            "Не витрачайте темпи на пасивні ходи — негайно ведіть короля до центру (e2/d3/e4)."
        ),
        fen="6k1/5ppp/8/8/8/8/5PPP/6K1 w - - 0 1",
        highlights=("g1", "f1", "e2", "d3"),
        arrow_from="g1",
        arrow_to="f1",
        en_prompt="Queens just came off. Activate your king toward the center immediately.",
        uk_prompt="Ферзів щойно розміняли. Негайно активізуйте короля до центру.",
        valid_ucis=("g1f1",),
        en_success="Right on cue! Your king reaches the center first and dominates the board.",
        uk_success="Саме вчасно! Ваш король першим досягає центру й домінує на дошці.",
        en_hint="Step your king off the corner with Kg1-f1.",
        uk_hint="Виведіть короля з кута ходом Kg1-f1.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_4_3",
        en_title="Converting a Pawn Majority on One Wing",
        uk_title="Реалізація пішакової більшості на фланзі",
        en_body=(
            "**Push the Candidate First:** In a 3-vs-2 or 4-vs-3 wing majority, advance the "
            "**candidate pawn** (the pawn with no opposing pawn directly on its file) first.\n\n"
            "Advancing the wrong pawn lets the defender blockade your majority; leading with "
            "the candidate creates a clean passed pawn."
        ),
        uk_body=(
            "**Штовхайте кандидата першим:** У більшості 3-на-2 або 4-на-3 першим просувайте "
            "**пішака-кандидата** (того, перед ким немає ворожого пішака на тій самій "
            "вертикалі).\n\n"
            "Це дозволяє уникнути блокади й швидко створити прохідного пішака."
        ),
        fen="8/pp3ppp/4k3/8/8/4K3/PPP2PPP/8 w - - 0 1",
        highlights=("c2", "c4", "a2", "b2"),
        arrow_from="c2",
        arrow_to="c4",
        en_prompt="White holds a 3-vs-2 queenside majority. Advance the candidate pawn.",
        uk_prompt="У білих більшість 3-на-2 на ферзевому фланзі. Посуньте пішака-кандидата.",
        valid_ucis=("c2c4",),
        en_success="Candidate launched! Supported by b4 and a4, a passed c-pawn is guaranteed.",
        uk_success="Кандидата запущено! За підтримки b4 і a4 прохідний пішак c гарантований.",
        en_hint="Push the unopposed c-pawn two squares (c2-c4).",
        uk_hint="Посуньте вільного пішака c на два поля вперед (c2-c4).",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_4_4",
        en_title="Bishop vs. Knight in Open vs. Blocked Endgames",
        uk_title="Слон проти коня у відкритих і закритих ендшпілях",
        en_body=(
            "**Long Range vs. Fixed Targets:** Bishops crush knights in open positions with "
            "pawns on **both wings**, because a bishop switches flanks in a single tempo.\n\n"
            "Knights dominate blocked structures with pawns on one wing and fixed targets on "
            "the same color as the enemy bishop."
        ),
        uk_body=(
            "**Далекобійність проти фіксованих мішеней:** Слон переважає коня у відкритих "
            "ендшпілях із пішаками на **обох флангах**, перемикаючись за один темп.\n\n"
            "Кінь домінує в закритих структурах на одному крилі та проти фіксованих пішаків "
            "кольору ворожого слона."
        ),
        fen="8/pp4pp/3nk3/8/8/4B3/PP2K1PP/8 w - - 0 1",
        highlights=("e3", "a7", "h7"),
        arrow_from="e3",
        arrow_to="a7",
        en_prompt="Exploit your bishop's long-range reach to win an undefended wing pawn.",
        uk_prompt="Використайте далекобійність слона, щоб виграти незахищеного флангового пішака.",
        valid_ucis=("e3a7",),
        en_success="Two-wing dominance! Black's short-range knight cannot guard both flanks.",
        uk_success="Домінування на двох флангах! Кінь чорних не встигає захищати обидва крила.",
        en_hint="Capture the undefended pawn on a7 with your bishop.",
        uk_hint="Заберіть слоном незахищеного пішака на a7.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_4_5",
        en_title="Rook Activity Over a Passive Pawn",
        uk_title="Активність тури важливіша за пасивного пішака",
        en_body=(
            "**Activity Beats Material in Rook Endgames:** Never tie your rook down passively "
            "to defend a weak flank pawn.\n\n"
            "Sacrificing a doomed pawn to invade the **7th rank** creates immediate counterplay, "
            "traps the enemy king, and often wins multiple pawns in return."
        ),
        uk_body=(
            "**Активність важливіша за пішака:** У турових ендшпілях ніколи не прив'язуйте "
            "туру до пасивного захисту слабкого крайнього пішака.\n\n"
            "Віддайте приреченого пішака заради вторгнення на **7-му горизонталь** — активна "
            "тура створює миттєву контргру."
        ),
        fen="r5k1/5ppp/8/8/8/8/P4PPP/4R1K1 w - - 0 1",
        highlights=("e1", "e7", "a2", "f7"),
        arrow_from="e1",
        arrow_to="e7",
        en_prompt="Leave a2 to its fate—seize the 7th rank with your rook immediately.",
        uk_prompt="Не захищайте пасивно a2 — негайно вторгніться турою на 7-му горизонталь.",
        valid_ucis=("e1e7",),
        en_success="Active counterplay! Your 7th-rank rook locks in Black's king and eyes f7.",
        uk_success="Активна контргра! Тура на 7-й лінії сковує чорного короля й тисне на f7.",
        en_hint="Invade the 7th rank with Re1-e7 instead of defending a2.",
        uk_hint="Зіграйте Re1-e7 на 7-му горизонталь замість пасивного захисту a2.",
    ),
    _Phase3LessonSeed(
        module_id="eg_3_4_6",
        en_title="Phase 3 Endgame & Conversion Boss Gauntlet",
        uk_title="Підсумковий іспит Етапу 3: ендшпіль і реалізація",
        en_body=(
            "**Phase 3 Graduation Gate:** Complete **12 unlabeled endgame challenges** (8 "
            "diagnostic puzzles + 4 live Lv 7 sparring conversions/draws) within 15 minutes at "
            "`>= 80%` accuracy and zero hints to unlock Phase 4 (Imbalances).\n\n"
            "Apply everything: Square Rule, Opposition, Key Squares, Lucena, Philidor, "
            "Simplification, and Active Rooks."
        ),
        uk_body=(
            "**Випускний іспит Етапу 3:** Пройдіть **12 непідписаних завдань** (8 "
            "діагностичних задач + 4 живі спаринги проти Lv 7) за 15 хвилин з точністю "
            "`>= 80%` без підказок, щоб відкрити Етап 4 (Дисбаланси).\n\n"
            "Застосуйте весь арсенал: квадрат, опозицію, ключові поля, Луцену, Філідора, "
            "спрощення та активні тури."
        ),
        fen="2K5/2P1k3/8/8/8/8/r7/3R4 w - - 0 1",
        highlights=("d4", "c7", "c8", "e7"),
        arrow_from="d1",
        arrow_to="d4",
        en_prompt="Final warm-up: launch the Lucena 4th-rank bridge on the c-file.",
        uk_prompt="Фінальна розминка: збудуйте міст Луцени на 4-й лінії для пішака c.",
        valid_ucis=("d1d4",),
        en_success="Locked in! Enter the 12-item Phase 3 Boss Gauntlet.",
        uk_success="Готово! Починайте 12-етапний підсумковий іспит Етапу 3.",
        en_hint="Lift your rook to the 4th rank with Rd1-d4.",
        uk_hint="Підніміть туру на 4-ту лінію ходом Rd1-d4.",
    ),
)


def build_phase3_lessons(catalog_revision: str) -> LessonsCatalogFile:
    """Build all 24 verified bilingual EN/UK Phase 3 Endgame Concept Cards."""
    lessons: list[LessonBlockSpec] = []
    for seed in _PHASE3_LESSON_SEEDS:
        lessons.append(
            LessonBlockSpec(
                lesson_id=f"les_{seed.module_id}_a",
                module_id=seed.module_id,
                phase_id="phase_3",
                order=1,
                content_type="CONCEPT_CARD",
                title=LocalizedText(en=seed.en_title, uk=seed.uk_title),
                body_markdown=LocalizedText(en=seed.en_body, uk=seed.uk_body),
                board_state=LessonBoardState(
                    initial_fen=seed.fen,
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
