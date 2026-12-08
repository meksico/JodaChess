"""Original bilingual EN/UK Phase 6 Master-Concept Cards (54 modules, YU-6.1.1..6.3.18, #78)."""

from __future__ import annotations

from dataclasses import dataclass

from jodachess.domain.catalog_schemas import (
    LessonBlockSpec,
    LessonBoardState,
    LessonContentType,
    LessonMicroCheck,
    LessonsCatalogFile,
    LocalizedText,
)
from jodachess.domain.models import ArrowHint


@dataclass(frozen=True)
class _Phase6LessonSeed:
    """Compact blueprint for one verified bilingual Phase 6 master-concept lesson card."""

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
    content_type: LessonContentType = "CONCEPT_CARD"


_PHASE6_LESSON_SEEDS: tuple[_Phase6LessonSeed, ...] = (
    # =========================================================================
    # ORANGE TIER — BOOKS 1..3 (YU-6.1.1 .. YU-6.1.18, 1500..1700)
    # =========================================================================
    # --- Book 1: Build Up 1 ---
    _Phase6LessonSeed(
        module_id="yu_6_1_1",
        en_title="Build Up 1: Forcing Sequences & Candidate Moves",
        uk_title="Build Up 1: Форсовані варіанти та ходи-кандидати",
        en_body=(
            "**Discipline Before Calculation:** List every forcing check, capture, and direct "
            "threat before exploring any single branch. In the 24-point exam format, missing an "
            "early candidate costs the full line.\n\n"
            "Start with the most forcing reply first; prune branches only after checking the "
            "opponent's strongest interposition or counter-check."
        ),
        uk_body=(
            "**Дисципліна до початку розрахунку:** Спершу випишіть усі шахи, взяття та прямі "
            "загрози, перш ніж заглиблюватись в один варіант. У 24-бальному іспиті пропуск "
            "ходу-кандидата коштує всієї лінії.\n\n"
            "Починайте з найбільш форсованого продовження та відсікайте гілки лише після "
            "перевірки найсильнішої відповіді суперника."
        ),
        fen="2r3k1/5ppp/8/8/8/2B5/5PPP/3R2K1 w - - 0 28",
        highlights=("d1", "d8", "c8", "g8"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Choose the forcing first candidate that exploits Black's back rank.",
        uk_prompt="Оберіть форсований перший хід-кандидат, що карає слабку восьму горизонталь.",
        valid_ucis=("d1d8",),
        en_success="Exact candidate! Rd8+ forces Rxd8 and shows why checks come first.",
        uk_success="Точний кандидат! Td8+ форсує відповідь і показує пріоритет шахів.",
        en_hint="Check the eighth rank with your rook immediately.",
        uk_hint="Оголосіть шах турою по восьмій горизонталі.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_2",
        en_title="Build Up 1: Mating Nets & Tactical Motifs",
        uk_title="Build Up 1: Матові сітки та тактичні мотиви",
        en_body=(
            "**Geometry Over Material:** A mating net strips away escape squares before "
            "delivering the final check. Look for coordinated rook-knight, bishop-queen, and "
            "back-rank boxes around an exposed king.\n\n"
            "When two pieces already seal flight squares, one quiet or sacrificial tempo "
            "completes the cage."
        ),
        uk_body=(
            "**Геометрія важливіша за матеріал:** Матова сітка спершу відбирає поля втечі, "
            "а потім завдає фінального шаху. Шукайте взаємодію тури з конем, слона з ферзем "
            "та замкнені клітки біля короля.\n\n"
            "Коли дві фігури вже перекрили шляхи відступу, один точний темп завершує мат."
        ),
        fen="7k/5ppp/5N2/8/8/8/5PPP/4R1K1 w - - 0 30",
        highlights=("f6", "e1", "e8", "h8"),
        arrow_from="e1",
        arrow_to="e8",
        en_prompt="Close the mating net with a single decisive rook move.",
        uk_prompt="Замкніть матову сітку одним вирішальним ходом тури.",
        valid_ucis=("e1e8",),
        en_success="Clean mate! The knight on f6 seals g8 while the rook mates on e8.",
        uk_success="Чистий мат! Кінь на f6 перекриває g8, а тура матує на e8.",
        en_hint="Use the knight's control of g8 and invade the eighth rank.",
        uk_hint="Використайте контроль коня над g8 і вторгніться на восьму горизонталь.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_3",
        en_title="Build Up 1: Weak Squares & Piece Activity",
        uk_title="Build Up 1: Слабкі поля та активність фігур",
        en_body=(
            "**Permanent Outposts:** A square no enemy pawn can ever attack becomes an anchor "
            "for your minor pieces. Trading off the lone defender of a color complex magnifies "
            "every hole left behind.\n\n"
            "Before grabbing a side pawn, ask whether planting a knight on d5 or f5 paralyzes "
            "the opponent's entire camp."
        ),
        uk_body=(
            "**Постійні форпости:** Поле, яке вже не може атакувати ворожий пішак, стає "
            "опорою для ваших легких фігур. Розмін єдиного захисника кольорового комплексу "
            "різко підсилює кожну дірку.\n\n"
            "Перш ніж брати крайнього пішака, оцініть, чи паралізує кінь на d5 або f5 "
            "увесь табір суперника."
        ),
        fen="2r2rk1/pp2bppp/4p3/3pP3/3P4/2N2N2/PP3PPP/2RR2K1 w - - 0 18",
        highlights=("d5", "c3", "e6"),
        arrow_from="c3",
        arrow_to="b5",
        en_prompt="Activate the knight toward the weak c7/d6 dark-square complex.",
        uk_prompt="Активуйте коня у напрямку слабкого комплексу полів c7/d6.",
        valid_ucis=("c3b5", "c3a4"),
        en_success="Strong positional step! The knight eyes d6 and c7 immediately.",
        uk_success="Сильний позиційний хід! Кінь одразу бере під приціл поля d6 і c7.",
        en_hint="Route the c3 knight forward to pressure Black's queenside squares.",
        uk_hint="Переведіть коня з c3 уперед для тиску на ферзевий фланг чорних.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_4",
        en_title="Build Up 1: Open Files, 7th Rank & Pawn Levers",
        uk_title="Build Up 1: Відкриті лінії, 7-ма горизонталь і підриви",
        en_body=(
            "**Rook Highways:** Rooks need open files and entry squares. When a file is closed, "
            "create one with a timely pawn lever (`c4`, `f4`, or `b5`) before doubling heavy "
            "pieces behind the break.\n\n"
            "Once a rook lands on the seventh rank, it pins base pawns and restricts the enemy "
            "king simultaneously."
        ),
        uk_body=(
            "**Магістралі для тур:** Турам потрібні відкриті лінії та поля вторгнення. Якщо "
            "лінія закрита, відкрийте її своєчасним пішаковим підривом (`c4`, `f4` або `b5`) "
            "і здвойте важкі фігури за проривом.\n\n"
            "Тура на сьомій горизонталі одночасно сковує пішаки й відрізає короля суперника."
        ),
        fen="3r2k1/pp3ppp/8/8/8/8/PP3PPP/2R3K1 w - - 0 24",
        highlights=("c1", "c7", "b7", "f7"),
        arrow_from="c1",
        arrow_to="c7",
        en_prompt="Claim the open file and invade the decisive seventh rank.",
        uk_prompt="Захопіть відкриту лінію та вторгніться на вирішальну сьому горизонталь.",
        valid_ucis=("c1c7",),
        en_success="Textbook invasion! Rc7 attacks b7 and cuts Black's king off on the back rank.",
        uk_success="Зразкове вторгнення! Tc7 атакує b7 і відрізає короля чорних по 8-й лінії.",
        en_hint="Use the open c-file to drop your rook onto the seventh rank.",
        uk_hint="Використайте відкриту вертикаль c для вторгнення тури на сьому горизонталь.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_5",
        en_title="Build Up 1: Elementary Pawn & Rook Endgames",
        uk_title="Build Up 1: Елементарні пішакові та турові ендшпілі",
        en_body=(
            "**King First, Pawn Second:** In king-and-pawn endings, lead with the king to seize "
            "key squares two ranks ahead of a non-rook pawn. In rook endings, activate your rook "
            "behind passed pawns rather than defending passively.\n\n"
            "Count pawn-race tempos cleanly before simplifying into a theoretical endgame."
        ),
        uk_body=(
            "**Спершу король, потім пішак:** У пішакових ендшпілях ведіть короля вперед, "
            "захоплюючи ключові поля. У турових закінченнях тримайте туру активно позаду "
            "прохідних пішаків, а не в пасивному захисті.\n\n"
            "Точно рахуйте темпи пішакових перегонів перед спрощенням."
        ),
        fen="4k3/8/8/4PK2/8/8/8/8 w - - 0 45",
        highlights=("f5", "e6", "f6", "d6"),
        arrow_from="f5",
        arrow_to="f6",
        en_prompt="Step your king onto a key square ahead of the e5 pawn.",
        uk_prompt="Поставте короля на ключове поле попереду пішака e5.",
        valid_ucis=("f5f6", "f5e6"),
        en_success="Winning key square! Leading with the king guarantees promotion.",
        uk_success="Виграшне ключове поле! Король попереду пішака гарантує перетворення.",
        en_hint="Advance your king to the sixth rank in front of the pawn.",
        uk_hint="Виведіть короля на шосту горизонталь попереду пішака.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_6",
        en_title="Build Up 1: Opening Principles & Book 1 Synthesis",
        uk_title="Build Up 1: Принципи дебюту та синтез Книги 1",
        en_body=(
            "**Connecting All Five Pillars:** Book 1's 24-puzzle synthesis exam mixes forcing "
            "calculation, mating nets, weak squares, open files, basic endings, and classical "
            "opening development without labels.\n\n"
            "Score **>= 17/24** within 90 minutes (`0/1` per puzzle) to advance; `13–16/24` "
            "triggers a 21-day consolidation cooldown, while `<= 12/24` resets Book 1."
        ),
        uk_body=(
            "**Поєднання всіх п'яти стовпів:** 24-задачний синтез-іспит Книги 1 поєднує "
            "форсований розрахунок, матові сітки, слабкі поля, відкриті лінії, базові "
            "ендшпілі та принципи дебюту без підказок.\n\n"
            "Наберіть **>= 17/24** за 90 хв (`0/1` за задачу) для переходу далі; `13–16/24` "
            "вмикає 21-денну паузу, а `<= 12/24` скидає блок Книги 1."
        ),
        fen="r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
        highlights=("e1", "g1", "c2", "c3"),
        arrow_from="e1",
        arrow_to="g1",
        en_prompt="Follow classical opening discipline: safeguard the king and mobilize the rook.",
        uk_prompt="Дотримайтеся дебютної дисципліни: убезпечте короля та підключіть туру.",
        valid_ucis=("e1g1", "c2c3", "d2d3"),
        en_success="Sound development! Castling secures the king and prepares central play.",
        uk_success="Надійний розвиток! Рокіровка убезпечує короля й готує боротьбу за центр.",
        en_hint="Castle kingside or prepare d4 with c3.",
        uk_hint="Зробіть коротку рокіровку або підготуйте d4 ходом c3.",
        content_type="ANNOTATED_GAME",
    ),
    # --- Book 2: Boost 1 ---
    _Phase6LessonSeed(
        module_id="yu_6_1_7",
        en_title="Boost 1: Counting Variations & Trapped Pieces",
        uk_title="Boost 1: Підрахунок варіантів і ловля фігур",
        en_body=(
            "**Verify Every Retreat Square:** Before launching a piece-trapping pawn push, "
            "enumerate every flight square and check for desperado captures that wreck your "
            "structure.\n\n"
            "Accurate tactical counting separates clean material wins from chaotic mutual "
            "hanging-piece scrambles."
        ),
        uk_body=(
            "**Перевіряйте кожне поле відступу:** Перш ніж ловити ворожу фігуру пішаками, "
            "перевірте всі поля втечі та можливі жертви відчаю, що руйнують вашу структуру.\n\n"
            "Точний підрахунок варіантів відрізняє чистий виграш матеріалу від сумбурних "
            "тактичних ускладнень."
        ),
        fen="r2q1rk1/ppp2ppp/2n5/3p4/3P2b1/2P2N1P/PP3PP1/R1BQ1RK1 w - - 0 12",
        highlights=("g4", "h3", "g2", "f3"),
        arrow_from="h3",
        arrow_to="g4",
        en_prompt="Spot the accurate capture that punishes Black's overextended bishop.",
        uk_prompt="Знайдіть точне взяття, що карає перерозвиненого слона чорних.",
        valid_ucis=("h3g4",),
        en_success="Clean count! hxg4 wins the loose bishop immediately.",
        uk_success="Точний підрахунок! hxg4 миттєво виграє незахищеного слона.",
        en_hint="Check whether the g4 bishop is defended at all.",
        uk_hint="Перевірте, чи захищений слон на g4.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_8",
        en_title="Boost 1: Double Attacks, Pins & Discovered Strikes",
        uk_title="Boost 1: Подвійні удари, зв'язки та відкриті напади",
        en_body=(
            "**Compound Tactical Geometry:** Single threats are easily parried; combine a pin "
            "with a secondary attacker, or unmask a discovered check while the moving piece "
            "strikes an undefended target.\n\n"
            "Scan aligned kings, queens, and loose pieces at the start of every calculation."
        ),
        uk_body=(
            "**Комбінована тактична геометрія:** Одиночні загрози легко відбити; поєднуйте "
            "зв'язку з додатковим ударом або розкривайте відкритий шах із нападом на "
            "незахищену ціль.\n\n"
            "На старті кожного розрахунку перевіряйте розташування королів, ферзів і фігур "
            "без захисту."
        ),
        fen="4r1k1/5ppp/8/8/2B5/8/5PPP/4R1K1 w - - 0 28",
        highlights=("e1", "e8", "c4", "f7"),
        arrow_from="e1",
        arrow_to="e8",
        en_prompt="Exploit the pinned back rank to deliver a decisive forcing strike.",
        uk_prompt="Використайте зв'язану восьму горизонталь для вирішального форсованого удару.",
        valid_ucis=("e1e8",),
        en_success="Checkmate! The c4 bishop guards f7 and denies any king flight.",
        uk_success="Мат! Слон на c4 контролює f7 і перекриває королю шлях втечі.",
        en_hint="Capture the rook on e8 with check.",
        uk_hint="Заберіть туру на e8 із шахом.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_9",
        en_title="Boost 1: Good vs. Bad Minor Pieces & Outposts",
        uk_title="Boost 1: Добрі й погані легкі фігури та форпости",
        en_body=(
            "**Pawns Decide Minor-Piece Value:** Fixed central pawns on a bishop's color turn "
            "it into a tall pawn, while a knight parked in front of those pawns dominates both "
            "wings.\n\n"
            "Fight to trade your bad minor piece for the opponent's active one, keeping the "
            "superior piece for the endgame."
        ),
        uk_body=(
            "**Пішаки визначають цінність легких фігур:** Зафіксовані центральні пішаки на "
            "полях кольору слона перетворюють його на «великого пішака», тоді як кінь перед "
            "ними домінує на обох флангах.\n\n"
            "Прагніть розміняти свого гіршого слона на активну фігуру суперника."
        ),
        fen="2b2rk1/pp3ppp/2p1p3/3pP3/3P4/3B1N2/PP3PPP/4R1K1 w - - 0 20",
        highlights=("d3", "c8", "f3", "g5"),
        arrow_from="f3",
        arrow_to="g5",
        en_prompt="Target the weakened dark squares while Black's light-squared bishop is jailed.",
        uk_prompt="Атакуйте слабкі темні поля, поки білопольний слон чорних заблокований.",
        valid_ucis=("f3g5", "d3h7"),
        en_success="Strong initiative! Ng5 pressures h7 and highlights Black's passive c8 bishop.",
        uk_success="Сильна ініціатива! Kg5 тисне на h7 і підкреслює пасивність слона c8.",
        en_hint="Jump your knight toward h7 to force a kingside concession.",
        uk_hint="Стрибніть конем на g5, змушуючи чорних послабити королівський фланг.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_10",
        en_title="Boost 1: Central Control & King Safety in Middlegame",
        uk_title="Boost 1: Контроль центру та безпека короля в міттельшпілі",
        en_body=(
            "**Center First, Flank Second:** A flank attack rarely succeeds unless the center "
            "is either locked or firmly under your control. Conversely, meet a premature wing "
            "assault with a sharp central counter-break.\n\n"
            "Never leave your king stranded in the center once central files can open."
        ),
        uk_body=(
            "**Спершу центр, потім фланг:** Флангова атака рідко вдається, якщо центр не "
            "закритий або не під вашим контролем. Передчасний фланговий штурм зустрічайте "
            "різким контрударом у центрі.\n\n"
            "Не залишайте короля в центрі, коли вертикалі готові відкритися."
        ),
        fen="r1bq1rk1/ppp2ppp/2np1n2/2b1p3/2B1P3/2NP1N2/PPP2PPP/R1BQ1RK1 w - - 0 7",
        highlights=("c1", "g5", "d5", "f6"),
        arrow_from="c1",
        arrow_to="g5",
        en_prompt="Increase central dark-square pressure on d5 by pinning the f6 knight.",
        uk_prompt="Посильте тиск на центральне поле d5, зв'язавши коня на f6.",
        valid_ucis=("c1g5", "c1e3"),
        en_success=(
            "Classical control! Bg5 fights for d5 while keeping White's king completely safe."
        ),
        uk_success="Класичний контроль! Cg5 посилює боротьбу за d5 при надійному королі білих.",
        en_hint="Develop your dark-squared bishop actively to g5 or e3.",
        uk_hint="Розвиньте чорнопольного слона активно на g5 або e3.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_11",
        en_title="Boost 1: Opposition, Triangulation & Minor Piece Endings",
        uk_title="Boost 1: Опозиція, триангуляція та легкі ендшпілі",
        en_body=(
            "**Losing a Tempo to Win the Game:** Direct opposition freezes an enemy king; "
            "when you need the *same* position with your opponent to move, execute a king "
            "triangle (`triangulation`) to hand over the move.\n\n"
            "In minor-piece endings, place pawns opposite your bishop's color to preserve mobility."
        ),
        uk_body=(
            "**Втрата темпу заради перемоги:** Пряма опозиція сковує короля суперника; коли "
            "потрібно передати чергу ходу в тій самій позиції, виконайте триангуляцію королем.\n\n"
            "У легких ендшпілях ставте пішаки на поля протилежного до вашого слона кольору."
        ),
        fen="8/8/2k5/3p4/3K4/8/8/8 w - - 0 50",
        highlights=("d4", "e5", "c6", "d5"),
        arrow_from="d4",
        arrow_to="e5",
        en_prompt="Outflank Black's king and attack the d5 pawn from the right.",
        uk_prompt="Обійдіть короля чорних і атакуйте пішака d5 з правого флангу.",
        valid_ucis=("d4e5",),
        en_success="Decisive outflanking! Ke5 wins the d5 pawn or forces Black's king back.",
        uk_success="Вирішальний обхід! Ke5 атакує пішака d5 і відтісняє короля чорних.",
        en_hint="Step diagonally forward toward the e5 square.",
        uk_hint="Зробіть діагональний крок королем на поле e5.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_12",
        en_title="Boost 1: Initiative Conversion & Book 2 Synthesis",
        uk_title="Boost 1: Реалізація ініціативи та синтез Книги 2",
        en_body=(
            "**Transforming Temporary Edges:** Initiative evaporates if you hesitate. Convert a "
            "lead in development or active pieces into concrete gains: material, structural "
            "damage, or a winning endgame transition.\n\n"
            "Book 2's 24-puzzle exam tests all six Boost 1 pillars unguided (`>= 17/24` to pass)."
        ),
        uk_body=(
            "**Трансформація тимчасової переваги:** Ініціатива зникає при зволіканні. "
            "Перетворюйте перевагу в розвитку на конкретний здобуток: матеріал, пошкоджену "
            "структуру або виграний ендшпіль.\n\n"
            "24-задачний іспит Книги 2 перевіряє всі шість стовпів Boost 1 без підказок."
        ),
        fen="r2q1rk1/ppp2ppp/2n5/3pP3/3P2b1/2P2N2/PP3PPP/R1BQR1K1 w - - 0 13",
        highlights=("e1", "e5", "h2", "h3"),
        arrow_from="h2",
        arrow_to="h3",
        en_prompt="Challenge the g4 bishop with tempo to keep White's initiative flowing.",
        uk_prompt="Змусьте слона g4 визначитися з темпом, утримуючи ініціативу білих.",
        valid_ucis=("h2h3", "c1f4"),
        en_success="Active tempo! Putting the question to the bishop keeps Black on the back foot.",
        uk_success="Активний темп! Ви запитуєте слона й утримуєте чорних під тиском.",
        en_hint="Push h3 to challenge the bishop or develop the c1 bishop actively.",
        uk_hint="Зіграйте h3 проти слона або розвиньте слона c1.",
        content_type="ANNOTATED_GAME",
    ),
    # --- Book 3: Evolution 1 ---
    _Phase6LessonSeed(
        module_id="yu_6_1_13",
        en_title="Evolution 1: Multi-Ply Tactical Crossroads",
        uk_title="Evolution 1: Багатоходові тактичні роздоріжжя",
        en_body=(
            "**Move-Order Precision:** At 1650+, two candidate moves often look identical—yet "
            "reversing their order lets the defender insert a saving check or trade queens.\n\n"
            "Compare both move orders side by side all the way to the quiet position at the leaf "
            "of the tree."
        ),
        uk_body=(
            "**Точність порядку ходів:** На рівні 1650+ два ходи-кандидати здаються схожими, "
            "але хибний порядок дає захиснику проміжний шах чи розмін ферзів.\n\n"
            "Порівнюйте обидва порядки ходів до самої тихої позиції в кінці варіанту."
        ),
        fen="2r2rk1/5ppp/8/3N4/8/8/5PPP/3R2K1 w - - 0 30",
        highlights=("d5", "e7", "g8", "c8"),
        arrow_from="d5",
        arrow_to="e7",
        en_prompt="Execute the precise knight fork before trading on the open file.",
        uk_prompt="Виконайте точну вилку конем до будь-яких розмінів на відкритій лінії.",
        valid_ucis=("d5e7",),
        en_success="Exact move order! Ne7+ forks king and c8 rook with zero counterplay.",
        uk_success="Точний порядок ходів! Ke7+ ставить вилку королю та турі c8 без контргри.",
        en_hint="Give check with your knight while attacking the c8 rook.",
        uk_hint="Оголосіть шах конем із одночасним нападом на туру c8.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_14",
        en_title="Evolution 1: Clearance, Interference & Zwischenzug",
        uk_title="Evolution 1: Звільнення, перекриття та Цвішенцуг",
        en_body=(
            "**Breaking Automatic Recaptures:** Advanced tactics frequently hinge on clearing a "
            "blocked square with tempo, interrupting two enemy defenders (`interference`), or "
            "inserting an in-between blow (`Zwischenzug`) before recapturing.\n\n"
            "Never recapture on autopilot—always scan for checks and queen threats first."
        ),
        uk_body=(
            "**Відмова від автоматичних взяттів:** Складна тактика часто базується на "
            "звільненні поля з темпом, перекритті взаємодії захисників або проміжному ударі "
            "(`Цвішенцуг`) перед зворотним взяттям.\n\n"
            "Не беріть на автопілоті — спершу перевірте шахи й загрози ферзю."
        ),
        fen="r4rk1/5ppp/8/3q4/3B4/8/5PPP/3Q1RK1 w - - 0 26",
        highlights=("d4", "g7", "d5"),
        arrow_from="d4",
        arrow_to="g7",
        en_prompt="Spot the tactical blow that damages Black's king shield while threatening more.",
        uk_prompt="Знайдіть тактичний удар, що руйнує прикриття короля чорних.",
        valid_ucis=("d4g7", "d1g4"),
        en_success="Sharp eye! Bxg7 hits f8 and exposes the kingside immediately.",
        uk_success="Гостре бачення! Cxg7 атакує f8 і руйнує прикриття короля.",
        en_hint="Look at the undefended g7 pawn and the f8 rook behind it.",
        uk_hint="Зверніть увагу на пішака g7 та туру f8 за ним.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_15",
        en_title="Evolution 1: Pawn Weaknesses & Blockade Technique",
        uk_title="Evolution 1: Пішакові слабкості та техніка блокади",
        en_body=(
            "**Fix Before You Attack:** A backward or isolated pawn is only weak once you stop "
            "it from advancing and dissolving. Anchor a knight or bishop on the blockading square "
            "in front of the pawn, then pile heavy pieces onto it.\n\n"
            "Patience turns a single fixed weakness into a decisive endgame target."
        ),
        uk_body=(
            "**Фіксуйте перед атакою:** Відсталий або ізольований пішак слабкий лише тоді, "
            "коли ви зупинили його просування. Закріпіть коня чи слона на полі блокади перед "
            "ним, а потім підводьте важкі фігури.\n\n"
            "Терпіння перетворює одну фіксовану слабкість на вирішальну ціль."
        ),
        fen="2r2rk1/pp3ppp/4p3/3p4/8/2N5/PP3PPP/2R2RK1 w - - 0 22",
        highlights=("c3", "d5", "d4", "b5"),
        arrow_from="c3",
        arrow_to="b5",
        en_prompt="Improve the knight toward the d4/d6 squares to clamp Black's isolated d5 pawn.",
        uk_prompt="Переведіть коня у напрямку полів d4/d6 для блокади ізольованого пішака d5.",
        valid_ucis=("c3b5", "c3e2"),
        en_success="Model blockade plan! Routing the knight toward d4 or d6 fixes d5 permanently.",
        uk_success="Зразковий план блокади! Кінь на шляху до d4 або d6 назавжди фіксує d5.",
        en_hint="Reroute the c3 knight via e2 to d4 or b5 to d6.",
        uk_hint="Переведіть коня c3 через e2 на d4 або через b5 на d6.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_16",
        en_title="Evolution 1: Attacking the Castled King & Prophylaxis Intro",
        uk_title="Evolution 1: Атака на рокірованого короля і профілактика",
        en_body=(
            "**Balance Attack With Prevention:** Sacrifices on h7, g7, or f7 succeed when "
            "attackers outnumber defenders and the opponent has no central counterstrike. "
            "Before launching the storm, ask: *what is my opponent's best counterplay?*\n\n"
            "Stopping the single defensive resource often decides the attack outright."
        ),
        uk_body=(
            "**Баланс атаки та профілактики:** Жертви на h7, g7 або f7 працюють, коли "
            "атакуючих фігур більше за захисників і суперник не має контрудару в центрі. "
            "Перед штурмом запитайте: *яка найкраща контргра суперника?*\n\n"
            "Усунення єдиного захисного ресурсу часто одразу вирішує атаку."
        ),
        fen="r1bq1rk1/ppp2ppp/2n5/3pP3/3P4/3B1N2/PPP2PPP/R1BQ1RK1 w - - 0 10",
        highlights=("d3", "h7", "f3", "g5"),
        arrow_from="d3",
        arrow_to="h7",
        en_prompt="Spot the classic Greek Gift sacrifice on h7 when Black lacks a knight on f6.",
        uk_prompt="Знайдіть класичну жертву слона на h7 за відсутності захисника на f6.",
        valid_ucis=("d3h7",),
        en_success="Classic Greek Gift! Bxh7+ Kxh7 Ng5+ initiates a crushing kingside attack.",
        uk_success="Класична жертва! Cxh7+ Kxh7 Kg5+ розпочинає нищівну атаку на короля.",
        en_hint="Sacrifice the light-squared bishop on h7.",
        uk_hint="Пожертвуйте білопольного слона на полі h7.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_17",
        en_title="Evolution 1: Practical Rook & Queen Endgame Technique",
        uk_title="Evolution 1: Практичні турові та ферзеві ендшпілі",
        en_body=(
            "**Cut Off and Centralize:** In rook endings, cutting the enemy king off by a file "
            "or rank is often worth a full pawn. In queen endings, centralization and perpetual-"
            "check prophylaxis decide almost every race.\n\n"
            "Calculate the opponent's checks before pushing a passed pawn to the seventh rank."
        ),
        uk_body=(
            "**Відрізання та централізація:** У турових ендшпілях відрізання ворожого короля "
            "по лінії часто вартує цілого пішака. У ферзевих закінченнях вирішують "
            "централізація та профілактика вічного шаху.\n\n"
            "Перевіряйте шахи суперника перед просуванням прохідного пішака на сьому лінію."
        ),
        fen="6k1/5ppp/8/4P3/8/8/5PPP/3R2K1 w - - 0 38",
        highlights=("d1", "d7", "g8"),
        arrow_from="d1",
        arrow_to="d7",
        en_prompt="Activate your rook immediately to restrict Black's king and support the e-pawn.",
        uk_prompt="Негайно активізуйте туру, обмежуючи короля чорних і підтримуючи пішака e5.",
        valid_ucis=("d1d7", "d1d8", "f2f4"),
        en_success="Active rook! Rd7 cuts off the king and seizes maximum seventh-rank activity.",
        uk_success="Активна тура! Td7 відрізає короля та забезпечує максимальну активність.",
        en_hint="Drive your rook up the d-file to the seventh rank.",
        uk_hint="Введіть туру по вертикалі d на сьому горизонталь.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_1_18",
        en_title="Orange Tier Grand Final Exam (Books 1–3 Synthesis)",
        uk_title="Великий фінальний іспит Помаранчевого рівня (Книги 1–3)",
        en_body=(
            "**Graduating the Orange Fundamentals:** This 24-puzzle unlabeled synthesis spans "
            "all three Orange books (1500–1700) under a 120-minute exam clock with zero hints.\n\n"
            "Score **>= 17/24** to unlock the **Blue Tier (1800–1950)**. Every failed item "
            "maps back to its exact remedial chapter for targeted consolidation."
        ),
        uk_body=(
            "**Випуск із Помаранчевого рівня:** Цей 24-задачний синтез без міток охоплює всі "
            "три книги Помаранчевого циклу (1500–1700) із лімітом 120 хвилин без підказок.\n\n"
            "Наберіть **>= 17/24**, щоб відкрити **Синій рівень (1800–1950)**. Кожна помилка "
            "веде до точної глави для повторення."
        ),
        fen="2r2rk1/pp2qppp/4p3/3pP3/3P4/2PB1N2/PP3PPP/R2Q1RK1 w - - 0 16",
        highlights=("d3", "h7", "f3", "g5"),
        arrow_from="d3",
        arrow_to="h7",
        en_prompt="Verify the classic attacking blow before starting the Orange Grand Final.",
        uk_prompt="Перевірте класичний атакувальний удар перед стартом фіналу Помаранчевого рівня.",
        valid_ucis=("d3h7", "f1e1"),
        en_success="Ready for the Orange Grand Final! Trust disciplined candidate-move habits.",
        uk_success="Готові до фіналу Помаранчевого рівня! Довіряйте дисципліні ходів-кандидатів.",
        en_hint="Check Bxh7+ or centralize the rook on e1.",
        uk_hint="Перевірте Cxh7+ або централізуйте туру на e1.",
        content_type="ANNOTATED_GAME",
    ),
    # =========================================================================
    # BLUE TIER — BOOKS 4..6 (YU-6.2.1 .. YU-6.2.18, 1800..1950)
    # =========================================================================
    # --- Book 4: Build Up 2 ---
    _Phase6LessonSeed(
        module_id="yu_6_2_1",
        en_title="Build Up 2: 4–6 Ply Branching Trees & Quiet Moves",
        uk_title="Build Up 2: 4–6-ходові дерева варіантів і тихі ходи",
        en_body=(
            "**Seeing Past Forcing Checks:** At 1800+, the winning point of a combination is "
            "frequently a *quiet* move on ply 3—threatening unstoppable mate or trapping a queen "
            "when checks merely help the defender escape.\n\n"
            "Build compact branching trees: verify every defensive detour, not just your favorite "
            "forcing line."
        ),
        uk_body=(
            "**Бачення глибше за шахи:** На рівні 1800+ ключем комбінації часто стає *тихий* "
            "хід на третьому напівході, що створює невідворотний мат, тоді як шахи лише "
            "випускають короля.\n\n"
            "Будуйте компактні дерева варіантів і перевіряйте кожен захисний ресурс суперника."
        ),
        fen="5rk1/5ppp/8/8/8/5Q2/5PPP/4R1K1 w - - 0 32",
        highlights=("e1", "e8", "f3", "f8"),
        arrow_from="e1",
        arrow_to="e8",
        en_prompt="Calculate the forcing deflection that overloads Black's rook on f8.",
        uk_prompt="Порахуйте форсоване відволікання, що перевантажує туру чорних на f8.",
        valid_ucis=("e1e8", "f3a8"),
        en_success="Sharp tree! Re8 pins and deflects f8 while keeping total control.",
        uk_success="Точне дерево! Te8 зв'язує та відволікає туру f8 із повним контролем.",
        en_hint="Invade the eighth rank with your rook to challenge f8.",
        uk_hint="Вторгніться турою на восьму горизонталь проти тури f8.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_2",
        en_title="Build Up 2: Preventive Thinking ('Opponent's Idea')",
        uk_title="Build Up 2: Превентивне мислення («Ідея суперника»)",
        en_body=(
            "**Ask What They Want First:** True prophylaxis means imagining the opponent gets "
            "a free move right now. If their planned break (`...d5`, `...f5`, or `...b5`) frees "
            "their game, neutralize it *before* pursuing your own attack.\n\n"
            "A single quiet prophylactic move often leaves the opponent without any constructive "
            "plan."
        ),
        uk_body=(
            "**Спершу запитайте, чого хоче суперник:** Справжня профілактика — уявити, що "
            "суперник має вільний хід просто зараз. Якщо його підрив (`...d5`, `...f5` чи "
            "`...b5`) звільняє позицію, зупиніть його *до* власної атаки.\n\n"
            "Один тихий профілактичний хід часто позбавляє суперника будь-якого плану."
        ),
        fen="r1bq1rk1/pp2bppp/2np1n2/4p3/2B1P3/2NP1N2/PPP2PPP/R1BQ1RK1 w - - 0 8",
        highlights=("a2", "a3", "b5", "a4"),
        arrow_from="a2",
        arrow_to="a4",
        en_prompt=(
            "Play a prophylactic pawn move preventing Black's ...Na5/...b5 queenside expansion."
        ),
        uk_prompt="Зробіть профілактичний хід пішаком проти експансії чорних ...Ka5/...b5.",
        valid_ucis=("a2a4", "a2a3", "h2h3"),
        en_success=(
            "Pure prophylaxis! Preserving the c4 bishop's retreat stops Black's counterplay."
        ),
        uk_success="Чиста профілактика! Збереження відступу для слона c4 гасить контргру чорних.",
        en_hint="Create an escape square for the c4 bishop and restrain ...b5 with a4 or a3.",
        uk_hint="Створіть відступ для слона c4 і стримайте ...b5 ходом a4 або a3.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_3",
        en_title="Build Up 2: Structural Transformation & Bishop Pair",
        uk_title="Build Up 2: Трансформація структури та пара слонів",
        en_body=(
            "**Open Diagonals for Two Bishops:** The bishop pair is a long-term weapon only "
            "when pawns can be exchanged to clear sweeping diagonals. Conversely, against the "
            "two bishops, keep the structure rigid and anchor knights on central squares.\n\n"
            "Transform the pawn skeleton only when the resulting structure favors your remaining "
            "pieces."
        ),
        uk_body=(
            "**Відкривайте діагоналі для пари слонів:** Пара слонів — довгострокова зброя "
            "лише тоді, коли розміни пішаків відкривають діагоналі. Проти пари слонів "
            "фіксуйте структуру та закріплюйте коней у центрі.\n\n"
            "Трансформуйте пішаковий скелет лише на користь своїх фігур."
        ),
        fen="r2q1rk1/pp2bppp/2n1pn2/2pp4/3P4/2PBPN2/PP3PPP/R1BQ1RK1 w - - 0 10",
        highlights=("d4", "c5", "c3", "c4"),
        arrow_from="d4",
        arrow_to="c5",
        en_prompt="Transform the center to clarify diagonal scope for White's bishops.",
        uk_prompt="Трансформуйте центр, щоб відкрити діагоналі для слонів білих.",
        valid_ucis=("d4c5", "b2b3", "d1e2"),
        en_success="Clean transformation! Opening the center activates White's bishop pair.",
        uk_success="Чиста трансформація! Відкриття центру активізує пару слонів білих.",
        en_hint="Capture on c5 or prepare the queenside fianchetto with b3.",
        uk_hint="Візьміть на c5 або підготуйте фіанкетто ходом b3.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_4",
        en_title="Build Up 2: Hanging Pawns & IQP Middlegame Plans",
        uk_title="Build Up 2: Висячі пішаки та плани в IQP",
        en_body=(
            "**Dynamic Tension vs. Static Target:** Playing *with* an isolated queen's pawn "
            "(IQP) or hanging pawns (`c5/d5`) demands piece activity, kingside pressure, and a "
            "timely `d4-d5` break. Playing *against* them demands trading minor pieces and "
            "provoking a premature pawn push that creates dark/light holes.\n\n"
            "Judge every exchange by whether it brings the endgame closer."
        ),
        uk_body=(
            "**Динаміка проти статичної цілі:** Гра *з* ізольованим пішаком (IQP) чи висячими "
            "пішаками потребує активності фігур і вчасного прориву `d4-d5`. Гра *проти* них — "
            "розмінів легких фігур і провокації ослаблюючого руху пішаків.\n\n"
            "Оцінюйте кожен розмін крізь призму наближення ендшпілю."
        ),
        fen="r2q1rk1/pp3ppp/2n1pn2/3p4/3P4/2NB1N2/PP3PPP/R1BQR1K1 w - - 0 13",
        highlights=("c1", "g5", "d4", "e5"),
        arrow_from="f3",
        arrow_to="e5",
        en_prompt="Seize the classic IQP outpost on e5 to energize White's pieces.",
        uk_prompt="Займіть класичний форпост IQP на e5 для активізації фігур білих.",
        valid_ucis=("f3e5", "c1g5"),
        en_success="Textbook IQP play! Planting the knight on e5 fuels kingside initiative.",
        uk_success="Зразкова гра в IQP! Кінь на e5 розкручує ініціативу на королівському фланзі.",
        en_hint="Leap your knight to the e5 outpost or develop Bg5.",
        uk_hint="Поставте коня на форпост e5 або виведіть слона на g5.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_5",
        en_title="Build Up 2: Lucena/Philidor Extensions & Bridge Variants",
        uk_title="Build Up 2: Розширення Луцени/Філідора та варіанти мосту",
        en_body=(
            "**Beyond Basic Bridges:** When the defending rook checks from the *short side* or "
            "the enemy king sits only one file away, standard Lucena mechanics require shielding "
            "the king on the 4th/5th rank or deflecting the checking rook.\n\n"
            "On defense, switching from third-rank Philidor to back-rank checks at the exact "
            "moment the pawn advances to the 6th saves half-points consistently."
        ),
        uk_body=(
            "**Глибше за базовий міст:** Коли ворожа тура дає шахи з короткого боку або "
            "король суперника близько, метод Луцени вимагає точного будівництва мосту на "
            "4-й/5-й лінії.\n\n"
            "У захисті своєчасний перехід із 3-ї горизонталі Філідора на тилові шахи в момент "
            "ходу пішака на 6-ту рятує партію."
        ),
        fen="1K6/1P6/8/8/8/8/2k5/1R3r2 w - - 0 60",
        highlights=("b1", "b4", "b7", "b8"),
        arrow_from="b1",
        arrow_to="b4",
        en_prompt="Build the fourth-rank Lucena bridge to shelter your king from checks.",
        uk_prompt="Побудуйте міст Луцени на четвертій горизонталі для захисту короля від шахів.",
        valid_ucis=("b1b4", "b1b5"),
        en_success="Master bridge! Rb4 prepares the king exit and blocks vertical checks.",
        uk_success="Майстерний міст! Tb4 готує вихід короля та перекриває вертикальні шахи.",
        en_hint="Lift your rook to the fourth rank along the b-file.",
        uk_hint="Підніміть туру на четверту горизонталь по вертикалі b.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_6",
        en_title="Build Up 2: Dynamic Transitions & Book 4 Synthesis",
        uk_title="Build Up 2: Динамічні переходи та синтез Книги 4",
        en_body=(
            "**Knowing When to Change Gears:** Book 4 unites 4–6 ply calculation, preventive "
            "thinking, structural shifts, IQP dynamics, and refined rook-endgame technique.\n\n"
            "Complete the 24-puzzle Book 4 exam (`>= 17/24` in 90 min, zero hints) to prove "
            "you can shift smoothly between tactical violence and calm strategic restraint."
        ),
        uk_body=(
            "**Уміння вчасно перемикати темп:** Книга 4 об'єднує 4–6-ходовий розрахунок, "
            "профілактику, зміну структур, динаміку IQP та вдосконалені турові ендшпілі.\n\n"
            "Складіть 24-задачний іспит Книги 4 (`>= 17/24` за 90 хв без підказок), щоб "
            "підтвердити гнучкий перехід між тактикою й стратегією."
        ),
        fen="r2q1rk1/pp2bppp/2n1pn2/3p4/3P1B2/2PB1N2/PP3PPP/R2Q1RK1 w - - 0 12",
        highlights=("f1", "e1", "f3", "e5"),
        arrow_from="f1",
        arrow_to="e1",
        en_prompt="Complete central mobilization before deciding the structural break.",
        uk_prompt="Завершіть центральну мобілізацію перед вибором структурного прориву.",
        valid_ucis=("f1e1", "f3e5", "d1e2"),
        en_success="Harmonious transition! Re1 backs up e5 and keeps every option flexible.",
        uk_success="Гармонійний перехід! Te1 підтримує e5 і зберігає повну гнучкість.",
        en_hint="Centralize the rook to e1 or occupy e5 with the knight.",
        uk_hint="Централізуйте туру на e1 або займіть e5 конем.",
        content_type="ANNOTATED_GAME",
    ),
    # --- Book 5: Boost 2 ---
    _Phase6LessonSeed(
        module_id="yu_6_2_7",
        en_title="Boost 2: Defensive Resources Deep in Variations",
        uk_title="Boost 2: Захисні ресурси в глибині варіантів",
        en_body=(
            "**Never Resign Mentally:** Even under heavy fire, look for stalemate traps, "
            "counter-pins, perpetual checks, and queen-trade deflections hidden 3–4 plies deep.\n\n"
            "Strong defenders calculate the attacker's *most tempting* line first and search for "
            "the exact move that turns the tables."
        ),
        uk_body=(
            "**Ніколи не здавайтеся завчасно:** Навіть під потужною атакою шукайте патові "
            "пастки, контрзв'язки, вічний шах і відволікання для розміну ферзів у глибині "
            "3–4 напівходів.\n\n"
            "Сильний захисник спершу перевіряє найспокусливішу лінію суперника та знаходить "
            "точний контрресурс."
        ),
        fen="6k1/5p2/6p1/8/8/2q5/5PPP/3Q2K1 w - - 0 36",
        highlights=("d1", "d8", "g8", "c3"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Find the active queen check that seizes counterplay instead of passive defense.",
        uk_prompt="Знайдіть активний шах ферзем, що перехоплює контргру замість пасиву.",
        valid_ucis=("d1d8", "g2g3"),
        en_success=(
            "Active defense! Qd8+ activates the queen with tempo and avoids back-rank issues."
        ),
        uk_success="Активний захист! Фd8+ активізує ферзя з темпом і знімає загрози по 1-й лінії.",
        en_hint="Check the Black king on d8 or create luft with g3.",
        uk_hint="Оголосіть шах на d8 або зробіть кватирку ходом g3.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_8",
        en_title="Boost 2: Restraining Pawn Breaks & Counterplay Denial",
        uk_title="Boost 2: Стримування підривів і гасіння контргри",
        en_body=(
            "**Suffocate Before Executing:** When you hold a lasting positional edge, the single "
            "danger is allowing a liberating pawn break (`...c5`, `...e5`, or `...f5`).\n\n"
            "Clamp the break square with both pawns and pieces until the defender's army is "
            "frozen, then open a second front at your leisure."
        ),
        uk_body=(
            "**Задушіть контргру перед реалізацією:** Коли ви маєте стабільну позиційну "
            "перевагу, головна небезпека — допустити звільняючий підрив (`...c5`, `...e5` чи "
            "`...f5`).\n\n"
            "Затисніть ключове поле пішаками й фігурами, а потім спокійно відкрийте другий фронт."
        ),
        fen="r2q1rk1/pp2bppp/2np1n2/4p3/2P1P3/2NP1N2/PP3PPP/R1BQ1RK1 w - - 0 10",
        highlights=("c3", "d5", "d4", "c4"),
        arrow_from="c3",
        arrow_to="d5",
        en_prompt="Clamp the d5 square immediately to deny Black's liberating ...d5 break.",
        uk_prompt="Негайно затисніть поле d5, щоб не допустити звільняючого підриву ...d5.",
        valid_ucis=("c3d5", "c1e3"),
        en_success="Iron restraint! Nd5 dominates the center and extinguishes Black's break.",
        uk_success="Залізне стримування! Kd5 домінує в центрі й гасить підрив чорних.",
        en_hint="Occupy the hole on d5 with your knight.",
        uk_hint="Займіть слабке поле d5 своїм конем.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_9",
        en_title="Boost 2: Positional Exchange Sacrifices",
        uk_title="Boost 2: Позиційні жертви якості",
        en_body=(
            "**Quality for Domination:** Giving a rook for a minor piece plus a pawn (or pure "
            "color-complex control) works when the enemy rooks have *no open files* to invade.\n\n"
            "An unassailable bishop or knight backed by protected passed pawns can outplay a "
            "clumsy rook for 30 moves."
        ),
        uk_body=(
            "**Якість за домінування:** Позиційна жертва тури за легку фігуру працює, коли "
            "ворожі тури не мають *відкритих ліній* для вторгнення.\n\n"
            "Неприступний слон чи кінь із підтримкою захищених прохідних пішаків здатен "
            "перегравати незграбну туру протягом усієї партії."
        ),
        fen="r2q1rk1/pp3ppp/2n1p3/3pP3/3P4/2PB1N2/PP3PPP/R2Q1RK1 w - - 0 15",
        highlights=("d3", "f3", "e5", "f7"),
        arrow_from="d1",
        arrow_to="c2",
        en_prompt="Build dark/light pressure against the h7 complex while locking Black's rooks.",
        uk_prompt="Створіть тиск на комплекс h7, утримуючи тури чорних без відкритих ліній.",
        valid_ucis=("d1c2", "f1e1", "h2h4"),
        en_success=(
            "Deep positional pressure! Qc2 aligns with Bd3 and forces structural weaknesses."
        ),
        uk_success="Глибокий позиційний тиск! Фc2 створює батарею з Cd3 і змушує послаблення.",
        en_hint="Align the queen and bishop along the b1-h7 diagonal.",
        uk_hint="Вибудуйте батарею ферзя і слона по діагоналі b1-h7.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_10",
        en_title="Boost 2: Carlsbad Minority Attack & Flank Storms",
        uk_title="Boost 2: Карлсбадська атака меншості та флангові штурми",
        en_body=(
            "**Shattering the Queenside Base:** In the Carlsbad structure (`a2-b2` vs. "
            "`a7-b7-c6`), advance `b2-b4-b5` to trade off the b-pawn and leave Black saddled "
            "with a backward c6 pawn or an isolated d5 weakness.\n\n"
            "Prepare the push with `Rab1` so `...b5` never locks you out prematurely."
        ),
        uk_body=(
            "**Руйнування бази ферзевого флангу:** У Карлсбадській структурі (`a2-b2` проти "
            "`a7-b7-c6`) просування `b2-b4-b5` створює відсталого пішака c6 або ізольованого "
            "пішака d5.\n\n"
            "Підготуйте підрив ходом `Tab1`, щоб суперник не заблокував фланг ходом `...b5`."
        ),
        fen="r2q1rk1/pp2bppp/2p1pn2/3p4/3P4/2N1PN2/PP2BPPP/1RBQ1RK1 w - - 0 12",
        highlights=("b2", "b4", "b5", "c6"),
        arrow_from="b2",
        arrow_to="b4",
        en_prompt="Launch the classic Carlsbad minority attack backed by the b1 rook.",
        uk_prompt="Розпочніть класичну Карлсбадську атаку меншості за підтримки тури b1.",
        valid_ucis=("b2b4",),
        en_success="Textbook minority attack! b4-b5 will fracture Black's queenside pawn chain.",
        uk_success="Зразкова атака меншості! b4-b5 розіб'є пішаковий ланцюг чорних.",
        en_hint="Push the b-pawn two squares to begin the b4-b5 lever.",
        uk_hint="Просуньте пішака b на два поля, готуючи підрив b5.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_11",
        en_title="Boost 2: Rook vs. Minor Piece & Multi-Pawn Endings",
        uk_title="Boost 2: Тура проти легкої фігури та багатопішакові ендшпілі",
        en_body=(
            "**Two Weaknesses & Rook Scope:** A rook outshines a minor piece when pawns exist "
            "on *both* flanks, forcing the slower knight or one-color bishop to stretch across "
            "the board.\n\n"
            "Fix enemy pawns on the color of their bishop, then swing your rook from wing to wing."
        ),
        uk_body=(
            "**Принцип двох слабкостей:** Тура перевершує легку фігуру, коли пішаки є на "
            "*обох* флангах, змушуючи повільного коня чи однопольного слона розриватися.\n\n"
            "Зафіксуйте пішаки суперника на полях кольору його слона й перекидайте туру з "
            "флангу на фланг."
        ),
        fen="6k1/pp3ppp/4b3/8/8/2P5/PP3PPP/3R2K1 w - - 0 32",
        highlights=("d1", "d8", "a7", "b7"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt="Activate your rook immediately to stretch Black's bishop across both flanks.",
        uk_prompt="Негайно активізуйте туру, розтягуючи оборону слона чорних на обидва фланги.",
        valid_ucis=("d1d8", "a2a3", "d1d6"),
        en_success="Strong endgame tempo! Rd8+ forces the king down and seizes full rook scope.",
        uk_success="Сильний ендшпільний темп! Td8+ відтісняє короля й розкриває силу тури.",
        en_hint="Give check on d8 or invade the sixth rank with the rook.",
        uk_hint="Оголосіть шах на d8 або вторгніться турою на шосту горизонталь.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_12",
        en_title="Boost 2: Complex Middlegame Synthesis & Book 5 Exam",
        uk_title="Boost 2: Складний синтез міттельшпілю та іспит Книги 5",
        en_body=(
            "**Integrating Defense & Strategy:** Book 5's 24-puzzle exam tests deep defensive "
            "saves, counterplay restraint, positional sacrifices, minority attacks, and heavy-vs-"
            "minor endgames without hints.\n\n"
            "Balance objective evaluation with sharp concrete calculation to reach **>= 17/24**."
        ),
        uk_body=(
            "**Інтеграція захисту та стратегії:** 24-задачний іспит Книги 5 перевіряє глибокий "
            "захист, стримування контргри, позиційні жертви, атаку меншості та ендшпілі без "
            "підказок.\n\n"
            "Поєднайте об'єктивну оцінку з точним розрахунком для результату **>= 17/24**."
        ),
        fen="r2q1rk1/pp2bppp/2p1pn2/3p4/1P1P4/2N1PN2/P3BPPP/1RBQ1RK1 w - - 0 13",
        highlights=("b4", "b5", "c6", "d5"),
        arrow_from="b4",
        arrow_to="b5",
        en_prompt="Execute the thematic b4-b5 break to create structural targets in Black's camp.",
        uk_prompt="Проведіть тематичний підрив b4-b5 для створення структурних слабкостей.",
        valid_ucis=("b4b5",),
        en_success="Clean break! b5 forces a lasting queenside weakness whatever Black chooses.",
        uk_success="Чистий прорив! b5 створює тривалу слабкість на ферзевому фланзі чорних.",
        en_hint="Push the b4 pawn forward to undermine c6.",
        uk_hint="Просуньте пішака b4 вперед для підриву c6.",
        content_type="ANNOTATED_GAME",
    ),
    # --- Book 6: Evolution 2 ---
    _Phase6LessonSeed(
        module_id="yu_6_2_13",
        en_title="Evolution 2: Eliminating Candidate Move Bias",
        uk_title="Evolution 2: Усунення упередженості ходів-кандидатів",
        en_body=(
            "**Beware the First Instinct:** Strong club players miss quiet retreating moves, "
            "intermediate pawn pushes, and counter-intuitive king steps because their brain "
            "locks onto the first flashy capture.\n\n"
            "Force yourself to add at least one *non-obvious* candidate before committing in "
            "critical crossroads."
        ),
        uk_body=(
            "**Стережіться першого імпульсу:** Сильні шахісти часто пропускають тихі відступи, "
            "проміжні ходи пішаком і несподівані кроки королем, бо мозок зациклюється на "
            "першому ефектному взятті.\n\n"
            "Завжди додавайте щонайменше один *неочевидний* хід-кандидат у критичній позиції."
        ),
        fen="3r2k1/5ppp/8/8/2B5/8/5PPP/3QR1K1 w - - 0 30",
        highlights=("d1", "d8", "e1", "e8"),
        arrow_from="d1",
        arrow_to="d8",
        en_prompt=(
            "Verify the forcing capture that settles the game without allowing counter-checks."
        ),
        uk_prompt="Перевірте форсоване взяття, що завершує партію без контршахів.",
        valid_ucis=("d1d8", "e1e8"),
        en_success="Zero bias! Checking both d8 and e8 captures ensures the cleanest win.",
        uk_success="Без упередженості! Порівняння взяття на d8 і шаху на e8 дає чистий виграш.",
        en_hint="Capture on d8 or invade e8 with check.",
        uk_hint="Заберіть на d8 або оголосіть шах на e8.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_14",
        en_title="Evolution 2: Overprotection & Strategic Domination",
        uk_title="Evolution 2: Надзахист і стратегічне домінування",
        en_body=(
            "**Fortifying the Strategic Hub:** Overprotecting a pivotal central pawn or outpost "
            "(like e5 or d5) frees every defending piece to pivot instantly into a flank attack "
            "without dropping the center.\n\n"
            "Domination occurs when every enemy piece is tied to defense while yours enjoy "
            "effortless harmony."
        ),
        uk_body=(
            "**Зміцнення стратегічного вузла:** Надзахист ключового центрального пішака чи "
            "форпосту (як e5 або d5) розв'язує руки вашим фігурам для миттєвого перекидання "
            "на фланг без втрати центру.\n\n"
            "Домінування настає, коли всі фігури суперника скуті обороною."
        ),
        fen="r2q1rk1/pp2bppp/2n1p3/3pP3/3P4/2P2N2/PP2BPPP/R1BQR1K1 w - - 0 13",
        highlights=("e5", "d4", "c1", "f4"),
        arrow_from="c1",
        arrow_to="f4",
        en_prompt="Overprotect the pivotal e5 pawn while completing smooth development.",
        uk_prompt="Посильте надзахист ключового пішака e5, завершуючи гармонійний розвиток.",
        valid_ucis=("c1f4", "e2d3"),
        en_success="Harmonious overprotection! Bf4 cements e5 and prepares kingside play.",
        uk_success="Гармонійний надзахист! Cf4 бетонує e5 і готує гру на королівському фланзі.",
        en_hint="Develop your c1 bishop to f4 so it reinforces e5.",
        uk_hint="Розвиньте слона c1 на f4, підкріплюючи пішака e5.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_15",
        en_title="Evolution 2: Pawn Sacrifices for Initiative & Color Complexes",
        uk_title="Evolution 2: Жертви пішаків за ініціативу й кольорові комплекси",
        en_body=(
            "**Dynamic Investment:** Sacrificing a pawn to rip open lines, clear a key diagonal, "
            "or seize a permanent color-complex grip is a hallmark of 1900+ chess.\n\n"
            "Confirm that the opponent cannot immediately return the pawn to neutralize your "
            "piece activity."
        ),
        uk_body=(
            "**Динамічна інвестиція:** Жертва пішака заради відкриття ліній, звільнення "
            "діагоналі або захоплення кольорового комплексу — ознака рівня 1900+.\n\n"
            "Переконайтеся, що суперник не зможе миттєво повернути пішака для гасіння "
            "вашої активності."
        ),
        fen="r1bq1rk1/pp2bppp/2n1p3/3pP3/3P4/2PB1N2/PP3PPP/R1BQ1RK1 w - - 0 11",
        highlights=("c3", "c4", "d5", "b1"),
        arrow_from="c3",
        arrow_to="c4",
        en_prompt="Offer dynamic central tension to open lines for White's active minor pieces.",
        uk_prompt="Створіть динамічну напругу в центрі для відкриття ліній вашим легким фігурам.",
        valid_ucis=("c3c4", "d1c2"),
        en_success="Dynamic thrust! Challenging d5 opens diagonals and files for White's attack.",
        uk_success="Динамічний удар! Підрив d5 відкриває діагоналі й вертикалі для атаки білих.",
        en_hint="Undermine Black's center with the c4 pawn break.",
        uk_hint="Підірвіть центр чорних ходом пішака c4.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_16",
        en_title="Evolution 2: Opposite-Side Castling & King Hunts",
        uk_title="Evolution 2: Різносторонні рокіровки та полювання на короля",
        en_body=(
            "**Every Tempo Counts:** With kings castled on opposite wings, pawn storms become "
            "races to open the first file against the enemy king. Avoid creating gratuitous "
            "hooks (`h3`/`a3`) in front of your own shelter.\n\n"
            "Sacrifice a pawn gladly if it pries open the g- or h-file two tempos faster."
        ),
        uk_body=(
            "**Кожен темп на вагу золота:** За різносторонніх рокіровок пішакові штурми "
            "перетворюються на перегони за першою відкритою вертикаллю проти короля. Уникайте "
            "зайвих зачіпок (`h3`/`a3`) перед власним королем.\n\n"
            "Сміливо жертвуйте пішака, якщо це на два темпи швидше відкриває лінію g або h."
        ),
        fen="2kr1b1r/ppp2ppp/2n1bn2/4p3/4P3/2N1BP2/PPPQ2PP/2KR1B1R w - - 0 11",
        highlights=("g2", "g4", "h2", "h4"),
        arrow_from="g2",
        arrow_to="g4",
        en_prompt="Start the kingside pawn storm immediately without wasting a single tempo.",
        uk_prompt="Негайно розпочніть пішаковий штурм на королівському фланзі без втрати темпу.",
        valid_ucis=("g2g4", "h2h4"),
        en_success="Sharp race! Launching g4 or h4 seizes the initiative in opposite-wing play.",
        uk_success=(
            "Гострі перегони! Ходи g4 або h4 захоплюють ініціативу в атаці на різних флангах."
        ),
        en_hint="Advance your g- or h-pawn two squares to begin opening kingside files.",
        uk_hint="Просуньте пішака g або h на два поля для розкриття вертикалей.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_17",
        en_title="Evolution 2: Endgame Calculation & Zugzwang Nets",
        uk_title="Evolution 2: Ендшпільний розрахунок і сітки цугцвангу",
        en_body=(
            "**Precision With Few Pieces:** When material dwindles, one tempo swings a win into "
            "a draw. Calculate breakthroughs, shoulder-blocking king moves, and mutual zugzwang "
            "positions to the exact promotion square.\n\n"
            "Always check whether a quiet waiting move forces the opponent to surrender a key "
            "square."
        ),
        uk_body=(
            "**Точність при малому матеріалі:** Коли фігур лишається мало, один темп змінює "
            "виграш на нічию. Дораховуйте прориви, відтіснення плечем і взаємний цугцванг "
            "аж до поля перетворення.\n\n"
            "Перевіряйте, чи змушує тихий вичікувальний хід суперника здати ключове поле."
        ),
        fen="8/8/5k2/4p3/4P3/5K2/8/8 w - - 0 55",
        highlights=("f3", "g4", "e3", "f6"),
        arrow_from="f3",
        arrow_to="g4",
        en_prompt="Step actively with the king to contest the kingside outflanking squares.",
        uk_prompt="Активно виведіть короля, борючись за поля обходу на королівському фланзі.",
        valid_ucis=("f3g4", "f3e3"),
        en_success="Precise king play! Controlling g4 keeps every outflanking resource alive.",
        uk_success="Точна гра королем! Контроль над g4 зберігає ресурси обходу.",
        en_hint="Advance your king to g4 to take space on the kingside.",
        uk_hint="Виведіть короля на g4 для захоплення простору.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_2_18",
        en_title="Blue Tier Grand Final Exam (Books 4–6 Synthesis)",
        uk_title="Великий фінальний іспит Синього рівня (Книги 4–6)",
        en_body=(
            "**Crossing Into Master Territory:** This 24-puzzle unlabeled synthesis covers all "
            "three Blue books (1800–1950) under a 150-minute exam clock with zero hints.\n\n"
            "Score **>= 17/24** to unlock the **Green Mastery Tier (1950–2150+)**; `13–16/24` "
            "triggers a 21-day study cooldown."
        ),
        uk_body=(
            "**Перехід на майстерський рівень:** Цей 24-задачний синтез без міток охоплює всі "
            "три книги Синього циклу (1800–1950) із лімітом 150 хвилин без підказок.\n\n"
            "Наберіть **>= 17/24**, щоб відкрити **Зелений рівень (1950–2150+)**; `13–16/24` "
            "вмикає 21-денну паузу для закріплення."
        ),
        fen="r2q1rk1/pp2bppp/2n1pn2/3p4/3P4/2PB1N2/PP2QPPP/R1B2RK1 w - - 0 12",
        highlights=("f1", "e1", "c1", "f4"),
        arrow_from="c1",
        arrow_to="f4",
        en_prompt="Complete piece harmony before entering the 24-puzzle Blue Tier Grand Final.",
        uk_prompt="Завершіть гармонію фігур перед стартом 24-задачного фіналу Синього рівня.",
        valid_ucis=("c1f4", "f1e1", "f3e5"),
        en_success="Blue Tier mastery ready! Trust prophylaxis, structure, and clean trees.",
        uk_success=(
            "Готові до фіналу Синього рівня! Спирайтеся на профілактику й точний розрахунок."
        ),
        en_hint="Develop Bf4, centralize Re1, or leap Ne5.",
        uk_hint="Розвиньте Cf4, централізуйте Te1 або стрибніть Ke5.",
        content_type="ANNOTATED_GAME",
    ),
    # =========================================================================
    # GREEN TIER — BOOKS 7..9 (YU-6.3.1 .. YU-6.3.18, 1950..2150+)
    # =========================================================================
    # --- Book 7: Build Up 3 ---
    _Phase6LessonSeed(
        module_id="yu_6_3_1",
        en_title="Build Up 3: Master Tree Pruning & Critical Crossroads",
        uk_title="Build Up 3: Майстерне відсікання дерев і критичні роздоріжжя",
        en_body=(
            "**Calculate Only What Matters:** Grandmasters do not compute 50 lines—they spot "
            "the 2–3 critical moves and prune refutations cleanly using comparison of end "
            "positions.\n\n"
            "When two branches look close, isolate the single tactical or structural feature "
            "that distinguishes them."
        ),
        uk_body=(
            "**Рахуйте лише вирішальне:** Гросмейстери не перебирають 50 ліній — вони "
            "виділяють 2–3 критичні ходи й чітко відсікають спростування через порівняння "
            "кінцевих позицій.\n\n"
            "Коли дві гілки близькі, знайдіть єдиний фактор, що їх розрізняє."
        ),
        fen="2r2rk1/5ppp/8/3Q4/8/8/5PPP/3RR1K1 w - - 0 30",
        highlights=("d5", "d8", "d1", "e1"),
        arrow_from="d5",
        arrow_to="d8",
        en_prompt="Spot the crispest forcing trade that simplifies into a winning rook invasion.",
        uk_prompt="Знайдіть найточніший форсований удар, що веде до вирішального вторгнення.",
        valid_ucis=("d5d8", "e1e8"),
        en_success="Clean pruning! Calculating the exact exchange sequence wins material cleanly.",
        uk_success="Точне відсікання! Розрахунок послідовності розмінів дає чистий виграш.",
        en_hint="Challenge Black's eighth rank immediately on d8 or e8.",
        uk_hint="Атакуйте восьму горизонталь чорних ходом на d8 або e8.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_2",
        en_title="Build Up 3: Multi-Move Regrouping & Strategic Zugzwang",
        uk_title="Build Up 3: Багатоходові перегрупування та стратегічний цугцванг",
        en_body=(
            "**Improve Your Worst Piece:** When no tactical knockout exists, trace a 3–4 move "
            "maneuver (`Nb1-d2-f1-g3-f5` or `Bf1-e2-d1-b3`) that transforms your most passive "
            "piece into a monster.\n\n"
            "Strategic zugzwang arises when your opponent has no constructive moves left to "
            "improve their position."
        ),
        uk_body=(
            "**Покращуйте найгіршу фігуру:** Коли тактичного удару немає, сплануйте 3–4-ходовий "
            "маневр (`Kb1-d2-f1-g3-f5`), що перетворить вашу найпасивнішу фігуру на домінантну.\n\n"
            "Стратегічний цугцванг настає, коли суперник не має корисних ходів."
        ),
        fen="r2q1rk1/pp2bppp/2np1n2/4p3/4P3/2NP1N2/PPPB1PPP/R2Q1RK1 w - - 0 10",
        highlights=("f1", "e1", "c3", "d5"),
        arrow_from="f1",
        arrow_to="e1",
        en_prompt=(
            "Start a classic multi-move regrouping (Re1 / h3 / Bf1 / Ne2-g3) with flexibility."
        ),
        uk_prompt="Розпочніть класичне перегрупування фігур, зберігаючи стратегічну гнучкість.",
        valid_ucis=("f1e1", "c3d5", "h2h3"),
        en_success=(
            "Patient mastery! Re1 prepares classic Soviet-school regrouping across both wings."
        ),
        uk_success="Терпляча майстерність! Te1 готує глибоке перегрупування по всій дошці.",
        en_hint="Bring the f1 rook to e1 or anchor Nd5.",
        uk_hint="Переведіть туру f1 на e1 або зіграйте Kd5.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_3",
        en_title="Build Up 3: Dynamic Imbalances & Piece Coordination",
        uk_title="Build Up 3: Динамічні дисбаланси та координація фігур",
        en_body=(
            "**Synergy Over Raw Counts:** Dynamic imbalances—lead in development, safer king, "
            "superior minor piece, and open lines—multiply when pieces harmonize on a shared "
            "target.\n\n"
            "Never allow the opponent to trade off your key coordinating piece for free."
        ),
        uk_body=(
            "**Синергія сильніша за суху арифметику:** Динамічні дисбаланси — розвиток, безпека "
            "короля, краща легка фігура й відкриті лінії — підсилюють одне одного у спільній "
            "координації.\n\n"
            "Не дозволяйте супернику легко розміняти вашу ключову фігуру координації."
        ),
        fen="r1bq1rk1/pp2bppp/2n1pn2/2pp4/3P4/2P1PN2/PP1NBPPP/R1BQ1RK1 w - - 0 9",
        highlights=("d2", "e5", "b2", "b3"),
        arrow_from="b2",
        arrow_to="b3",
        en_prompt=(
            "Coordinate the c1 bishop via b2 to harmonize all minor pieces on central squares."
        ),
        uk_prompt="Скоординуйте слона c1 через поле b2 для гармонії легких фігур у центрі.",
        valid_ucis=("b2b3", "d4c5", "f3e5"),
        en_success="Coordinated harmony! b3-Bb2 links the queenside bishop straight to e5 and g7.",
        uk_success="Злагоджена координація! b3-Cb2 підключає слона прямо до полів e5 і g7.",
        en_hint="Prepare the Bb2 fianchetto with b3.",
        uk_hint="Підготуйте фіанкетто Cb2 ходом b3.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_4",
        en_title="Build Up 3: Non-Standard Material Balances",
        uk_title="Build Up 3: Нестандартні співвідношення матеріалу",
        en_body=(
            "**Queen vs. Rook+Bishop / Two Minors vs. Rook:** Traditional 9-5-3 arithmetic "
            "breaks down in unbalanced positions. Two well-coordinated minor pieces crush a "
            "rook in the middlegame when they own unassailable outposts.\n\n"
            "With the queen side, create open targets; with the pieces side, build an airtight "
            "fortress and deny entry squares."
        ),
        uk_body=(
            "**Ферзь проти тури+слона / дві легкі проти тури:** Стандартна арифметика 9-5-3 "
            "не працює в незбалансованих позиціях. Дві скоординовані легкі фігури переграють "
            "туру за наявності міцних форпостів.\n\n"
            "Сторона з ферзем відкриває цілі, а сторона з фігурами будує щільну координацію."
        ),
        fen="3r2k1/pp3ppp/4p3/3p4/8/2N1B3/PP3PPP/6K1 w - - 0 28",
        highlights=("c3", "e3", "d4", "a7"),
        arrow_from="e3",
        arrow_to="a7",
        en_prompt="Use the two minor pieces' combined diagonal/square reach to seize material.",
        uk_prompt="Використайте взаємодію двох легких фігур для негайного виграшу матеріалу.",
        valid_ucis=("e3a7", "c3b5"),
        en_success="Minor-piece teamwork! Bxa7 grabs a pawn while the knight shields key squares.",
        uk_success="Синергія легких фігур! Cxa7 забирає пішака за надійної підтримки коня.",
        en_hint="Capture the undefended a7 pawn with your bishop.",
        uk_hint="Заберіть незахищеного пішака на a7 слоном.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_5",
        en_title="Build Up 3: Corresponding Squares & Triangulation Mastery",
        uk_title="Build Up 3: Поля відповідності та майстерність триангуляції",
        en_body=(
            "**Mapping Mutual Zugzwang:** In locked pawn endgames, every square your king can "
            "step onto pairs with the exact square the defender's king must occupy (`corresponding "
            "squares`).\n\n"
            "Map the critical entry pair backwards from the invasion square, then triangulate to "
            "arrive one tempo ahead."
        ),
        uk_body=(
            "**Карта взаємного цугцвангу:** У заблокованих пішакових ендшпілях кожному полю "
            "вашого короля відповідає єдине поле короля захисника (`поля відповідності`).\n\n"
            "Побудуйте пари полів у зворотному порядку від точки вторгнення та виконайте "
            "триангуляцію."
        ),
        fen="8/2k5/1p1p4/1P1P4/2K5/8/8/8 w - - 0 58",
        highlights=("c4", "d4", "c7", "d7"),
        arrow_from="c4",
        arrow_to="d4",
        en_prompt="Maintain direct correspondence against Black's king to hold the invasion lane.",
        uk_prompt="Утримуйте пряму відповідність проти короля чорних на критичній лінії.",
        valid_ucis=("c4d4", "c4c3"),
        en_success=(
            "Mapped cleanly! Kd4 keeps the d-file entry and corresponding squares locked in."
        ),
        uk_success="Точна карта! Kd4 утримує вертикаль d та контроль полів відповідності.",
        en_hint="Step the king to d4 or c3 to preserve correspondence.",
        uk_hint="Поставте короля на d4 або c3 для збереження відповідності.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_6",
        en_title="Build Up 3: Critical Tabiyas & Book 7 Synthesis",
        uk_title="Build Up 3: Критичні табії та синтез Книги 7",
        en_body=(
            "**From Opening Tabiya to Master Execution:** Book 7's 24-puzzle exam combines "
            "master tree pruning, long regroupings, dynamic imbalances, unbalanced material, "
            "and corresponding-square endgames.\n\n"
            "Navigate the 100-minute unguided synthesis (`>= 17/24`) by identifying the single "
            "decisive factor before calculating."
        ),
        uk_body=(
            "**Від дебютної табії до майстерної реалізації:** 24-задачний іспит Книги 7 "
            "поєднує відсікання дерев, перегрупування, дисбаланси, нестандартний матеріал "
            "і поля відповідності.\n\n"
            "Складіть 100-хвилинний синтез без підказок (`>= 17/24`), визначаючи ключовий "
            "фактор перед розрахунком."
        ),
        fen="r1bq1rk1/pp2bppp/2n1pn2/3p4/2PP4/2N2N2/PP2BPPP/R1BQ1RK1 w - - 0 9",
        highlights=("c4", "d5", "c1", "f4"),
        arrow_from="c1",
        arrow_to="f4",
        en_prompt="Handle this classical Queen's Gambit tabiya with purposeful central pressure.",
        uk_prompt="Розіграйте цю класичну табію ферзевого гамбіту з цілеспрямованим тиском.",
        valid_ucis=("c1f4", "c4d5", "c1g5"),
        en_success="Master tabiya feel! Bf4 develops with central purpose and keeps tension alive.",
        uk_success="Майстерне відчуття табії! Cf4 розвивається з тиском у центрі.",
        en_hint="Develop your dark-squared bishop to f4/g5 or release tension with cxd5.",
        uk_hint="Розвиньте слона на f4/g5 або змініть напругу ходом cxd5.",
        content_type="ANNOTATED_GAME",
    ),
    # --- Book 8: Boost 3 ---
    _Phase6LessonSeed(
        module_id="yu_6_3_7",
        en_title="Boost 3: Deep Counter-Sacrifices & Cold-Blooded Defense",
        uk_title="Boost 3: Глибокі контржертви та холоднокровний захист",
        en_body=(
            "**Returning Material to Seize the Initiative:** When passive defense loses slowly, "
            "giving back an exchange or pawn to shatter the attacker's coordination transforms "
            "a grim position into an equal—or winning—counterattack.\n\n"
            "Stay ice-cold: calculate the attacker's actual threats rather than fearing ghosts."
        ),
        uk_body=(
            "**Повернення матеріалу за ініціативу:** Коли пасивний захист повільно програє, "
            "своєчасна контржертва якості чи пішака руйнує координацію атакуючого й миттєво "
            "перехоплює гру.\n\n"
            "Зберігайте холоднокровність і рахуйте реальні загрози, а не страхи."
        ),
        fen="3r2k1/5ppp/8/8/8/5N2/5PPP/2R3K1 w - - 0 34",
        highlights=("c1", "c8", "g1", "f1"),
        arrow_from="c1",
        arrow_to="c8",
        en_prompt="Neutralize Black's back-rank pressure actively by challenging the open file.",
        uk_prompt="Нейтралізуйте тиск чорних по останній лінії активною боротьбою за вертикаль.",
        valid_ucis=("g2g3", "g1f1", "h2h3"),
        en_success=(
            "Cold-blooded defense! Creating luft stops back-rank tactics while keeping the knight."
        ),
        uk_success="Холоднокровний захист! Кватирка знімає матові загрози при зайвому коні.",
        en_hint="Make safe luft for your king before pushing your extra-piece advantage.",
        uk_hint="Зробіть надійну кватирку для короля перед реалізацією зайвої фігури.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_8",
        en_title="Boost 3: Denying Structural Transformations",
        uk_title="Boost 3: Запобігання структурним трансформаціям",
        en_body=(
            "**Locking In the Structural Advantage:** A superior pawn structure wins only if you "
            "prevent the defender from liquidating their weaknesses via a timely pawn trade.\n\n"
            "Spot every equalizing break two moves early and place heavy pieces on the break "
            "square to keep the structural wound permanently open."
        ),
        uk_body=(
            "**Фіксація структурної переваги:** Краща пішакова структура виграє лише тоді, "
            "коли ви не даєте захиснику ліквідувати слабкості своєчасним розміном пішаків.\n\n"
            "Бачте кожен зрівнюючий підрив на два ходи раніше й блокуйте його фігурами."
        ),
        fen="2r2rk1/pp2bppp/4p3/3pP3/3P4/2P2N2/PP2BPPP/2R2RK1 w - - 0 18",
        highlights=("f3", "e1", "c3", "c4"),
        arrow_from="f1",
        arrow_to="e1",
        en_prompt=(
            "Consolidate the center and keep Black's ...f6/...c5 breaks firmly under control."
        ),
        uk_prompt="Зміцніть центр і тримайте підриви чорних ...f6/...c5 під повним контролем.",
        valid_ucis=("f1e1", "e2d3", "g2g3"),
        en_success=(
            "Structural discipline! Controlling the break squares preserves your space edge."
        ),
        uk_success="Структурна дисципліна! Контроль полів підриву зберігає перевагу простору.",
        en_hint="Centralize Re1 or optimize the light-squared bishop on d3.",
        uk_hint="Централізуйте Te1 або покращіть слона на d3.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_9",
        en_title="Boost 3: Long-Term Compensation & Space Squeeze",
        uk_title="Boost 3: Довгострокова компенсація та стиснення простору",
        en_body=(
            "**Cramping Every Defender:** With a space advantage, avoid unnecessary piece "
            "exchanges—each trade relieves the defender's traffic jam.\n\n"
            "Gradually advance space-gaining pawns without creating holes, then pivot quickly "
            "from one wing to the other where cramped enemy pieces cannot follow."
        ),
        uk_body=(
            "**Стиснення захисників:** Маючи перевагу в просторі, уникайте зайвих розмінів "
            "фігур — кожен розмін розвантажує тісноту суперника.\n\n"
            "Поступово забирайте простір без ослаблень і швидко перемикайте атаку з флангу "
            "на фланг, куди скуті фігури не встигнуть."
        ),
        fen="r2q1rk1/pp1nbppp/2p1pn2/3pP3/3P4/2PB1N2/PP1N1PPP/R1BQR1K1 w - - 0 12",
        highlights=("d2", "f1", "e5", "g3"),
        arrow_from="d2",
        arrow_to="f1",
        en_prompt=(
            "Begin the classic space-squeeze maneuver Nf1-g3 while keeping all pieces on board."
        ),
        uk_prompt="Розпочніть класичний маневр стиснення Kf1-g3, зберігаючи фігури на дошці.",
        valid_ucis=("d2f1", "d1c2"),
        en_success=(
            "Classic squeeze! Nf1 heads to g3/e3 while Black's pieces fight for breathing room."
        ),
        uk_success="Класичне стиснення! Kf1 прямує на g3/e3, залишаючи чорних у тісноті.",
        en_hint="Reroute the d2 knight to f1 toward the kingside.",
        uk_hint="Переведіть коня d2 на f1 у напрямку королівського флангу.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_10",
        en_title="Boost 3: Converting Dynamic Edges Under Clock Pressure",
        uk_title="Boost 3: Реалізація динамічної переваги під тиском годинника",
        en_body=(
            "**Practical Clarity Beats Vanity:** Under time pressure, choose the clean, forcing "
            "conversion that eliminates opponent counterplay over a flashy line with hidden "
            "tactical pitfalls.\n\n"
            "Repeat a move once if needed to gain increment and verify the winning endgame "
            "simplification."
        ),
        uk_body=(
            "**Практична ясність краща за ефектність:** У цейтноті обирайте чисту форсовану "
            "реалізацію без контргри замість ризикованої комбінації з прихованими пастками.\n\n"
            "За потреби повторіть хід для додавання часу та спокійно перевірте спрощення."
        ),
        fen="6k1/5ppp/8/4P3/2Q5/8/5PPP/6K1 w - - 0 40",
        highlights=("c4", "c8", "g8"),
        arrow_from="c4",
        arrow_to="c8",
        en_prompt="Deliver the cleanest zero-counterplay checkmate immediately under the clock.",
        uk_prompt="Поставте найчистіший мат без жодної контргри під тиском годинника.",
        valid_ucis=("c4c8",),
        en_success="Instant practical clarity! Qc8# ends the game on the spot with zero risk.",
        uk_success="Миттєва практична ясність! Фc8# завершує партію без найменшого ризику.",
        en_hint="Checkmate on the back rank with your queen.",
        uk_hint="Поставте мат ферзем по восьмій горизонталі.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_11",
        en_title="Boost 3: Fortress Construction & Demolition",
        uk_title="Boost 3: Побудова та руйнування фортець",
        en_body=(
            "**Unbreakable Lines vs. Zugzwang Breaches:** A true fortress seals every entry "
            "square against the enemy king and denies pawn breaks. To *build* one, keep pawns "
            "fixed on a single color complex; to *demolish* one, combine zugzwang with a "
            "sacrificial break that drags a key defender away."
        ),
        uk_body=(
            "**Неприступні рубежі та їх прорив:** Справжня фортеця закриває всі поля "
            "вторгнення королю й не допускає підривів. Щоб *побудувати* фортецю, тримайте "
            "пішаки на полях одного кольору; щоб *зруйнувати* — поєднайте цугцванг із жертвою."
        ),
        fen="8/8/5k2/4p1p1/4P1P1/3B1K2/8/8 w - - 0 56",
        highlights=("f3", "e3", "d3", "c4"),
        arrow_from="d3",
        arrow_to="c4",
        en_prompt="Activate the bishop along the open diagonal to probe behind Black's fortress.",
        uk_prompt="Активізуйте слона по відкритій діагоналі, щоб обійти фортецю чорних.",
        valid_ucis=("d3c4", "d3b5", "f3e3"),
        en_success=(
            "Fortress probe! Bc4 controls key dark squares and keeps breakthrough options open."
        ),
        uk_success="Перевірка фортеці! Cc4 контролює важливі поля й готує план прориву.",
        en_hint="Move the bishop onto the a2-g8 diagonal to gain scope.",
        uk_hint="Переведіть слона на діагональ a2-g8 для розширення контролю.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_12",
        en_title="Boost 3: Tournament Decision-Making & Book 8 Exam",
        uk_title="Boost 3: Турнірні рішення та іспит Книги 8",
        en_body=(
            "**Master Practical Judgment:** Book 8's 24-puzzle exam tests cold-blooded defense, "
            "structural restraint, space squeezes, time-trouble conversion, and fortress play "
            "under a 100-minute zero-hint clock.\n\n"
            "Score **>= 17/24** to enter Book 9—the final book before Grand Graduation."
        ),
        uk_body=(
            "**Майстерні турнірні рішення:** 24-задачний іспит Книги 8 перевіряє захист, "
            "утримання структури, стиснення простору, реалізацію в цейтноті та фортеці "
            "протягом 100 хвилин без підказок.\n\n"
            "Наберіть **>= 17/24**, щоб перейти до Книги 9 перед фінальним випуском."
        ),
        fen="2r2rk1/pp2bppp/4p3/3pP3/3P4/2PB1N2/PP3PPP/2R1R1K1 w - - 0 19",
        highlights=("c1", "c2", "e1", "d3"),
        arrow_from="g2",
        arrow_to="g3",
        en_prompt=(
            "Make a calm, practical tournament move consolidating king safety and rook harmony."
        ),
        uk_prompt="Зробіть спокійний практичний турнірний хід, зміцнюючи короля та гармонію тур.",
        valid_ucis=("g2g3", "h2h4", "c1c2"),
        en_success="Tournament poise! Practical consolidation prepares the decisive kingside push.",
        uk_success="Турнірна витримка! Практичне зміцнення готує вирішальний наступ.",
        en_hint="Create safe luft (g3) or double rooks cleanly.",
        uk_hint="Зробіть кватирку g3 або підготуйте здвоєння тур.",
        content_type="ANNOTATED_GAME",
    ),
    # --- Book 9: Evolution 3 ---
    _Phase6LessonSeed(
        module_id="yu_6_3_13",
        en_title="Evolution 3: Grandmaster Variation Depth (6+ Plies)",
        uk_title="Evolution 3: Гросмейстерська глибина варіантів (6+ напівходів)",
        en_body=(
            "**Visualization Without Moving Pieces:** Calculating 6+ plies accurately depends on "
            "tracking *residual board changes*—squares that were vacated, newly opened diagonals, "
            "and pieces that stopped defending a back-rank square three moves ago.\n\n"
            "Re-verify the final snapshot as if it were a fresh diagram."
        ),
        uk_body=(
            "**Візуалізація без пересування фігур:** Точний розрахунок на 6+ напівходів "
            "тримається на відстеженні *залишкових змін* — звільнених полів, нових діагоналей "
            "та фігур, що залишили захист три ходи тому.\n\n"
            "Перевіряйте фінальну позицію варіанту так, ніби це свіжа діаграма."
        ),
        fen="2r1r1k1/5ppp/8/8/8/8/5PPP/3RR1K1 w - - 0 32",
        highlights=("e1", "e8", "d1", "d8"),
        arrow_from="e1",
        arrow_to="e8",
        en_prompt="Calculate the deep back-rank exchange sequence all the way to checkmate.",
        uk_prompt="Дорахуйте глибоку серію розмінів по восьмій горизонталі аж до мату.",
        valid_ucis=("e1e8",),
        en_success="Crystal visualization! Rxe8+ Rxe8 Rd8 pins and wins cleanly.",
        uk_success="Кришталева візуалізація! Txe8+ Txe8 Td8 зв'язує і вирішує партію.",
        en_hint="Start with the forcing rook capture on e8.",
        uk_hint="Почніть із форсованого взяття тури на e8.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_14",
        en_title="Evolution 3: Universal Prophylactic Mastery",
        uk_title="Evolution 3: Універсальна профілактична майстерність",
        en_body=(
            "**Prophylaxis as Offense:** At the 2100+ summit, prophylaxis is no longer passive "
            "defense—it is a weapon that strips away every active square the opponent dreams of "
            "using while quietly improving your own worst piece.\n\n"
            "Great players make winning look effortless because their opponents run out of ideas."
        ),
        uk_body=(
            "**Профілактика як зброя наступу:** На вершині 2100+ профілактика — не пасивний "
            "захист, а спосіб відібрати в суперника всі активні поля, паралельно покращуючи "
            "власні фігури.\n\n"
            "Майстри виграють зовні легко саме тому, що суперник втрачає всі ідеї."
        ),
        fen="r2q1rk1/pp2bppp/2np1n2/4p3/4P3/2NP1N1P/PPP1BPP1/R1BQR1K1 w - - 0 11",
        highlights=("e2", "f1", "d1", "b1"),
        arrow_from="e2",
        arrow_to="f1",
        en_prompt=(
            "Execute a universal prophylactic retreat that fortifies g2 and opens the e-file."
        ),
        uk_prompt="Виконайте універсальний профілактичний відступ, зміцнюючи g2 і лінію e.",
        valid_ucis=("e2f1", "c1e3"),
        en_success=(
            "Universal mastery! Bf1 overprotects g2, frees e2, and prepares central control."
        ),
        uk_success="Універсальна майстерність! Cf1 захищає g2, звільняє e2 та підсилює центр.",
        en_hint="Tuck the light-squared bishop back to f1 to clear the e-file.",
        uk_hint="Відведіть слона на f1, відкриваючи вертикаль e.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_15",
        en_title="Evolution 3: Intuitive vs. Concrete Sacrificial Evaluation",
        uk_title="Evolution 3: Інтуїтивна та конкретна оцінка жертв",
        en_body=(
            "**Two Modes of Sacrifice:** *Concrete* sacrifices demand forced calculation to mate "
            "or material recovery; *intuitive* (positional) sacrifices demand verifying that "
            "your long-term king attack or dark-square grip cannot be unraveled.\n\n"
            "Always know which category you are entering before parting with material."
        ),
        uk_body=(
            "**Два типи жертв:** *Конкретні* жертви вимагають форсованого розрахунку до мату "
            "або повернення матеріалу; *інтуїтивні* — перевірки, що довгострокова атака чи "
            "контроль полів не мають простого спростування.\n\n"
            "Завжди розумійте тип жертви до того, як віддаєте матеріал."
        ),
        fen="r2q1rk1/pp2bppp/2n1p3/3pP3/3P4/2PB1N2/PP3PPP/R1BQR1K1 w - - 0 14",
        highlights=("d3", "h7", "e1", "e3"),
        arrow_from="d3",
        arrow_to="h7",
        en_prompt=(
            "Assess the concrete bishop sacrifice on h7 when Black's kingside lacks defenders."
        ),
        uk_prompt="Оцініть конкретну жертву слона на h7, коли королівський фланг без захисників.",
        valid_ucis=("d3h7", "d1c2"),
        en_success="Sharp sacrificial judgment! Bxh7+ works concretely when f6 is undefended.",
        uk_success="Точна оцінка жертви! Cxh7+ працює конкретно за відсутності коня на f6.",
        en_hint="Check the concrete Bxh7+ sacrifice or prepare it with Qc2.",
        uk_hint="Перевірте конкретну жертву Cxh7+ або підготуйте її ходом Фc2.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_16",
        en_title="Evolution 3: Endgame Transition Timing & Simplification Mastery",
        uk_title="Evolution 3: Таймінг переходу в ендшпіль і спрощення",
        en_body=(
            "**Trade Into What You Understand:** The strongest grandmasters know the exact move "
            "to liquidate a messy middlegame into a technically won pawn, rook, or opposite-color "
            "bishop endgame.\n\n"
            "Never initiate mass trades before checking the *final* pawn skeleton and king "
            "activity."
        ),
        uk_body=(
            "**Розмінюйте на позиції, які точно оцінюєте:** Гросмейстери відчувають точний "
            "момент для переходу зі складного міттельшпілю в технічно виграний ендшпіль.\n\n"
            "Не починайте масових розмінів, не перевіривши фінальний пішаковий скелет і "
            "активність королів."
        ),
        fen="3r2k1/pp3ppp/8/4P3/3Q4/8/PP3PPP/3R2K1 w - - 0 34",
        highlights=("d4", "d8", "d1", "e5"),
        arrow_from="d4",
        arrow_to="d8",
        en_prompt=(
            "Judge the exact simplification that liquidates cleanly with a decisive advantage."
        ),
        uk_prompt="Оцініть точне спрощення, що дає чистий перехід із вирішальною перевагою.",
        valid_ucis=("d4d8",),
        en_success="Clinical simplification! Qxd8+ wins the rook on the spot.",
        uk_success="Клінічне спрощення! Фxd8+ миттєво виграє туру.",
        en_hint="Capture the undefended rook on d8 with check.",
        uk_hint="Заберіть незахищену туру на d8 із шахом.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_17",
        en_title="Evolution 3: Queen Endgames & Deep Pawn-Race Calculation",
        uk_title="Evolution 3: Ферзеві ендшпілі та глибокі пішакові перегони",
        en_body=(
            "**Centralized Queen & Check Geometry:** In queen endgames, a central queen guards "
            "your king, escorts your passed pawn, and threatens cross-checks simultaneously.\n\n"
            "Before racing a pawn to promotion, map every enemy check that forces a queen trade "
            "or perpetual."
        ),
        uk_body=(
            "**Централізований ферзь і геометрія шахів:** У ферзевих ендшпілях центральний "
            "ферзь одночасно прикриває короля, супроводжує прохідного пішака й готує "
            "контршахи.\n\n"
            "Перед пішаковими перегонами перевірте кожен шах, що веде до вічного шаху."
        ),
        fen="6k1/5p2/8/4P3/3Q4/8/5P2/6K1 w - - 0 52",
        highlights=("e5", "e6", "d4", "d8"),
        arrow_from="d4",
        arrow_to="d8",
        en_prompt="Use central queen control to drive Black's king back and escort the e-pawn.",
        uk_prompt="Використайте централізацію ферзя для відтіснення короля чорних і підтримки e5.",
        valid_ucis=("d4d8", "e5e6", "d4g4"),
        en_success="Master queen technique! Controlling the central files decides the pawn race.",
        uk_success="Майстерна техніка ферзя! Контроль центральних ліній вирішує перегони.",
        en_hint="Give check on d8 or push the passed e-pawn forward.",
        uk_hint="Оголосіть шах на d8 або просуньте прохідного пішака e5.",
    ),
    _Phase6LessonSeed(
        module_id="yu_6_3_18",
        en_title="Grand Yusupov Graduation Exam (24 Puzzles + 10 Annotated Rapids)",
        uk_title="Великий випускний іспит Юсупова (24 задачі + 10 коментованих рапідів)",
        en_body=(
            "**The Summit of All 6 Phases (`Unrated → 2100+`):** This 180-minute unguided "
            "24-puzzle master examination synthesizes every tactical, positional, prophylactic, "
            "and endgame discipline across all nine books.\n\n"
            "Pass with **>= 18/24** *and* **10 annotated Rapid games** to unlock **ACH-PH-08 "
            "(2100+ Grandmaster Apprentice)**; `14–17/24` triggers a 30-day review cooldown, "
            "and `<= 13/24` resets Book 9."
        ),
        uk_body=(
            "**Вершина всіх 6 етапів (`0 → 2100+`):** Цей 180-хвилинний випускний іспит "
            "із 24 задач без підказок об'єднує всі тактичні, позиційні, профілактичні та "
            "ендшпільні дисципліни дев'яти книг.\n\n"
            "Наберіть **>= 18/24** *та* **10 коментованих рапідів** для значка **ACH-PH-08**; "
            "`14–17/24` вмикає 30-денну паузу, а `<= 13/24` скидає Книгу 9."
        ),
        fen="r2q1rk1/pp2bppp/2n1pn2/3p4/2PP4/2N1PN2/PP2BPPP/R1BQ1RK1 w - - 0 10",
        highlights=("c4", "d5", "b2", "b3"),
        arrow_from="b2",
        arrow_to="b3",
        en_prompt="Choose a classical master move to open your final Grand Graduation preparation.",
        uk_prompt="Оберіть класичний майстерський хід на старті підготовки до фінального випуску.",
        valid_ucis=("b2b3", "c4d5", "c1d2"),
        en_success=(
            "All 54 concept cards mastered! Enter the Grand Graduation Exam with calm clarity."
        ),
        uk_success="Усі 54 картки опановано! Входьте у випускний іспит зі спокійною ясністю.",
        en_hint="Develop harmoniously with b3, cxd5, or Bd2.",
        uk_hint="Розвивайтесь гармонійно ходами b3, cxd5 або Cd2.",
        content_type="ANNOTATED_GAME",
    ),
)


def build_phase6_lessons(catalog_revision: str) -> LessonsCatalogFile:
    """Build all 54 bilingual EN/UK Phase 6 master-concept cards (YU-6.1.1..6.3.18, #78)."""
    lessons: list[LessonBlockSpec] = []
    for seed in _PHASE6_LESSON_SEEDS:
        lessons.append(
            LessonBlockSpec(
                lesson_id=f"les_{seed.module_id}",
                module_id=seed.module_id,
                phase_id="phase_6",
                order=1,
                content_type=seed.content_type,
                title=LocalizedText(en=seed.en_title, uk=seed.uk_title),
                body_markdown=LocalizedText(en=seed.en_body, uk=seed.uk_body),
                board_state=LessonBoardState(
                    initial_fen=seed.fen,
                    highlights=list(seed.highlights),
                    arrows=[
                        ArrowHint(
                            **{
                                "from": seed.arrow_from,
                                "to": seed.arrow_to,
                                "color": "green",
                                "label": "Key",
                            }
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
