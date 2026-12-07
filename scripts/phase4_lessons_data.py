"""Bilingual EN/UK Phase 4 Imbalance-Based Thinking Guides (24 modules, IM-4.1.1..4.4.6, #62)."""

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
class _Phase4LessonSeed:
    """Compact blueprint for one verified bilingual Phase 4 imbalance guide card."""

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


_PHASE4_LESSON_SEEDS: tuple[_Phase4LessonSeed, ...] = (
    # --- Tier 4.1: Foundations of Imbalance-Based Thinking ---
    _Phase4LessonSeed(
        module_id="im_4_1_1",
        en_title="Anatomy of the 7 Imbalances",
        uk_title="Анатомія 7 дисбалансів",
        en_body=(
            "**Strategic Compass:** Every chess position differs between White and Black across "
            "seven core imbalances: *superior minor pieces*, *pawn structure*, *space*, "
            "*material*, *key files & squares*, *lead in development*, and *initiative*.\n\n"
            "Before calculating candidate moves, list the active differences on the board—your "
            "plan must grow directly out of the imbalances that favor your army."
        ),
        uk_body=(
            "**Стратегічний компас:** Будь-яка шахова позиція відрізняється між білими й чорними "
            "за сімома ключовими дисбалансами: *перевага легких фігур*, *пішакова структура*, "
            "*простір*, *матеріал*, *ключові вертикалі й поля*, *випередження у розвитку* та "
            "*ініціатива*.\n\n"
            "Перш ніж рахувати варіанти, зафіксуйте відмінності на дошці — ваш план має виростати "
            "саме з тих дисбалансів, що працюють на вас."
        ),
        fen="r1bq1rk1/pp3ppp/2n1pn2/3p4/2PP4/2N2N2/PP2BPPP/R1BQ1RK1 w - - 2 9",
        highlights=("c4", "d5", "c1", "e1"),
        arrow_from="c4",
        arrow_to="d5",
        en_prompt="Clarify the central pawn structure and open the c-file by capturing on d5.",
        uk_prompt="Проясніть центральну пішакову структуру й відкрийте вертикаль c взяттям на d5.",
        valid_ucis=("c4d5",),
        en_success="Clean! Trading cxd5 creates a clear Carlsbad structure and opens the c-file.",
        uk_success="Чудово! Розмін cxd5 формує карлсбадську структуру й відкриває вертикаль c.",
        en_hint="Capture Black's central d5 pawn with your c4 pawn.",
        uk_hint="Заберіть чорного центрального пішака d5 пішаком із c4.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_1_2",
        en_title="Static vs. Dynamic Imbalances",
        uk_title="Статичні та динамічні дисбаланси",
        en_body=(
            "**Enduring vs. Fleeting:** *Static* imbalances (doubled pawns, bad bishops, permanent "
            "holes, extra material) last into the endgame. *Dynamic* imbalances (lead in "
            "development, initiative, temporary king exposure) vanish if you play slowly.\n\n"
            "Convert dynamic energy into concrete threats or permanent damage before the opponent "
            "consolidates and enjoys a superior static structure."
        ),
        uk_body=(
            "**Тривале проти миттєвого:** *Статичні* дисбаланси (здвоєні пішаки, поганий слон, "
            "слабкі поля, зайвий матеріал) зберігаються до ендшпілю. *Динамічні* (випередження "
            "у розвитку, ініціатива, нерокірований король) зникають за повільної гри.\n\n"
            "Перетворюйте динамічну енергію на конкретні загрози або тривалі слабкості, доки "
            "суперник не встиг завершити розвиток."
        ),
        fen="r1bqk2r/ppp2ppp/2n2n2/3p4/1bBP4/2N2N2/PPP2PPP/R1BQ1RK1 w kq - 2 7",
        highlights=("e1", "e8", "f1", "d5"),
        arrow_from="f1",
        arrow_to="e1",
        en_prompt="Black's king is still on e8. Seize the open e-file with tempo right now.",
        uk_prompt="Король чорних ще на e8. Захопіть відкриту вертикаль e з темпом просто зараз.",
        valid_ucis=("f1e1",),
        en_success="Dynamic energy unleashed! Re1+ forces concessions before Black can castle.",
        uk_success="Динаміка в дії! Re1+ змушує чорних до поступок ще до рокірування.",
        en_hint="Slide your f1 rook to e1 with check along the open file.",
        uk_hint="Поставте туру з f1 на e1 із шахом по відкритій вертикалі.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_1_3",
        en_title="The Reassessment Thinking Loop",
        uk_title="Цикл стратегічного мислення",
        en_body=(
            "**Four-Step Routine:** On every critical turn: (1) Inventory both sides' positive "
            "and negative imbalances; (2) Choose the sector of the board where your main asset "
            "lives; (3) Formulate a clear dream position or plan; (4) Verify candidate moves "
            "against tactical refutations before playing.\n\n"
            "Skipping Step 4 turns good strategy into tactical blunders—always blend plans with "
            "concrete calculation."
        ),
        uk_body=(
            "**Алгоритм із 4 кроків:** У кожний критичний момент: (1) Оцініть сильні й слабкі "
            "дисбаланси обох сторін; (2) Оберіть ділянку дошки, де зосереджена ваша перевага; "
            "(3) Сформулюйте конкретний план; (4) Перевірте ходи-кандидати на тактичне "
            "спростування перед виконанням.\n\n"
            "Пропуск четвертого кроку перетворює хорошу стратегію на тактичний зівок."
        ),
        fen="r2q1rk1/pp1nbppp/2p1pn2/3p4/2PP4/2N1PN2/PP2BPPP/R1BQ1RK1 w - - 2 9",
        highlights=("b2", "b4", "c4", "d5"),
        arrow_from="d1",
        arrow_to="c2",
        en_prompt="Support e4 preparation and connect your rooks cleanly by developing the queen.",
        uk_prompt="Підготуйте e4 та з'єднайте тури гармонійним розвитком ферзя.",
        valid_ucis=("d1c2", "b2b3"),
        en_success="Disciplined planning! Qc2 reinforces e4 and prepares central expansion.",
        uk_success="Дисципліноване планування! Qc2 підкріплює e4 і готує тиск у центрі.",
        en_hint="Place your queen on c2 to back up the e4 break and link the rooks.",
        uk_hint="Поставте ферзя на c2, щоб підтримати прорив e4 та з'єднати тури.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_1_4",
        en_title="Identifying the Key Imbalance",
        uk_title="Визначення ключового дисбалансу",
        en_body=(
            "**Priority Over Clutter:** Complex positions often hold three or four competing "
            "imbalances at once. Your job is to identify the *dominant* imbalance that dictates "
            "the immediate tempo of the game.\n\n"
            "When an unchallenged outpost or an exposed king outweighs a minor pawn flaw, act on "
            "the primary lever instead of chasing secondary side quests."
        ),
        uk_body=(
            "**Пріоритет замість хаосу:** Складні позиції зазвичай містять три-чотири дисбаланси "
            "водночас. Ваше завдання — виділити *домінуючий* фактор, який визначає темп партії.\n\n"
            "Коли сильний форпост або відкритий король важить більше за дрібний дефект пішаків, "
            "дійте через головний важіль, а не відволікайтеся на другорядні деталі."
        ),
        fen="r2q1rk1/pp2bppp/2n1b3/3np3/8/2N1BN2/PP2BPPP/R2Q1RK1 w - - 0 12",
        highlights=("d5", "c3", "e3", "d1"),
        arrow_from="c3",
        arrow_to="d5",
        en_prompt="Black's centralized knight on d5 dominates the board. Neutralize it now.",
        uk_prompt="Централізований чорний кінь на d5 домінує на дошці. Нейтралізуйте його.",
        valid_ucis=("c3d5",),
        en_success="Spot on! Removing the dominant d5 knight clarifies the central struggle.",
        uk_success="Влучно! Усунення домінуючого коня на d5 знімає головний тиск суперника.",
        en_hint="Trade off Black's strong knight on d5 with your c3 knight.",
        uk_hint="Розміняйте сильного чорного коня на d5 своїм конем із c3.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_1_5",
        en_title="Neutralizing Opponent Strengths (Prophylaxis)",
        uk_title="Нейтралізація сильних сторін суперника (профілактика)",
        en_body=(
            "**Restraint First:** Strategy is a two-player dialogue. Before pushing your own "
            "plan, ask: *What is my opponent's dream move?* Stopping a key pawn break or clamping "
            "down on an active bishop often wins the positional battle on the spot.\n\n"
            "Prophylactic restraint denies counterplay so your own long-term assets can unfold "
            "without interruption."
        ),
        uk_body=(
            "**Спершу стримування:** Стратегія — це діалог двох сторін. Перед власним планом "
            "спитайте себе: *Який ідеальний хід хоче зробити суперник?* Блокування ключового "
            "пішакового підриву чи обмеження активного слона часто вирішує стратегічну "
            "боротьбу.\n\n"
            "Профілактика позбавляє суперника контргри, даючи вашим козирям вільно розкритися."
        ),
        fen="r1bq1rk1/pp2bppp/2n1pn2/2pp4/3P4/2PBPN2/PP1N1PPP/R1BQ1RK1 b - - 2 8",
        highlights=("c5", "d4", "e4", "c4"),
        arrow_from="b7",
        arrow_to="b6",
        en_prompt="Prepare ...Bb7 or ...Ba6 to contest White's light-squared bishop cleanly.",
        uk_prompt="Підготуйте ...Bb7 або ...Ba6, щоб обмежити білопольного слона білих.",
        valid_ucis=("b7b6", "c5d4"),
        en_success="Smart prophylaxis! ...b6 prepares ...Ba6 to trade off White's prized bishop.",
        uk_success="Розумна профілактика! ...b6 готує ...Ba6 для розміну небезпечного слона.",
        en_hint="Advance the b-pawn one square to unlock the a6-f1 diagonal for your c8 bishop.",
        uk_hint="Посуньте пішака b на одне поле, відкриваючи діагональ a6-f1 для слона c8.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_1_6",
        en_title="Tier 4.1 Synthesis: Diagnosing Unlabeled Positions",
        uk_title="Синтез рівня 4.1: діагностика без підказок",
        en_body=(
            "**Exam Readiness:** In unlabeled games nobody whispers the theme in your ear. Scan "
            "all seven imbalances systematically in under 60 seconds: compare minor pieces, pawn "
            "targets, territorial space, files, development, and initiative.\n\n"
            "Pick the top two imbalances, verify which side holds the edge, and commit to the "
            "move that directly serves that diagnosis."
        ),
        uk_body=(
            "**Готовність до іспиту:** У реальній партії ніхто не підкаже тему позиції. За "
            "60 секунд системно проскануйте всі сім дисбалансів: легкі фігури, пішакові слабкості, "
            "простір, вертикалі, розвиток та ініціативу.\n\n"
            "Визначте два головні фактори, оцініть перевагу й оберіть хід, що точно відповідає "
            "цьому діагнозу."
        ),
        fen="r1bq1rk1/ppp2ppp/2n2n2/3pp3/1bPP4/2N1PN2/PP3PPP/R1BQKB1R w KQ - 0 7",
        highlights=("c4", "d5", "e5", "a3"),
        arrow_from="c4",
        arrow_to="d5",
        en_prompt="Win space and force Black's pieces to react by striking the center on d5.",
        uk_prompt="Захопіть центр і змусьте фігури чорних реагувати ударом на d5.",
        valid_ucis=("c4d5", "d4e5"),
        en_success="Decisive diagnosis! Opening the center exposes Black's pinned/loose pieces.",
        uk_success="Точний діагноз! Розкриття центру загострює позицію на користь білих.",
        en_hint="Capture on d5 with your c4 pawn to break open central lines.",
        uk_hint="Заберіть на d5 пішаком c4, розкриваючи центральні лінії.",
    ),
    # --- Tier 4.2: Minor Piece Imbalances ---
    _Phase4LessonSeed(
        module_id="im_4_2_1",
        en_title="Good vs. Bad Bishops",
        uk_title="Хороший проти поганого слона",
        en_body=(
            "**Color-Complex Rule:** A *bad* bishop is hemmed in by its own fixed central pawns "
            "standing on the same square color. A *good* bishop slices freely across open "
            "diagonals because its central pawns sit on the opposite color.\n\n"
            "Either activate a bad bishop outside the pawn chain, trade it for an active enemy "
            "minor piece, or fix your opponent's pawns onto the color of their remaining bishop."
        ),
        uk_body=(
            "**Правило кольорового комплексу:** *Поганий* слон заблокований власними центральними "
            "пішаками того самого кольору. *Хороший* слон вільно працює по відкритих діагоналях, "
            "бо його пішаки стоять на полях протилежного кольору.\n\n"
            "Або виведіть поганого слона за пішаковий ланцюг, або розміняйте його на активну "
            "фігуру суперника, або зафіксуйте ворожих пішаків на кольорі його слона."
        ),
        fen="r1bq1rk1/pp2bppp/2n1pn2/2ppP3/3P4/2P2N2/PP3PPP/RNBQ1RK1 b - - 0 9",
        highlights=("c8", "d7", "e6", "d5", "b5"),
        arrow_from="c8",
        arrow_to="d7",
        en_prompt="Black's light-squared c8 bishop is hemmed in by e6 and d5. Start rerouting it.",
        uk_prompt="Білопольний слон c8 заблокований пішаками e6 і d5. Почніть його переведення.",
        valid_ucis=("c8d7", "b7b6"),
        en_success="Correct! ...Bd7 prepares ...Bb5 or ...Rc8 to free or trade the bad bishop.",
        uk_success="Правильно! ...Bd7 готує ...Bb5 або перегрупування для активізації слона.",
        en_hint="Develop the trapped c8 bishop to d7 (or play ...b6 for ...Ba6).",
        uk_hint="Виведіть заблокованого слона c8 на d7 (або зіграйте ...b6 з ідеєю ...Ba6).",
    ),
    _Phase4LessonSeed(
        module_id="im_4_2_2",
        en_title="Knight Outposts & Anchor Squares",
        uk_title="Коневі форпости та опорні поля",
        en_body=(
            "**The Eternal Octopus:** A knight outpost is a square on the 4th, 5th, or 6th rank "
            "that no enemy pawn can ever attack again, ideally protected by a friendly pawn.\n\n"
            "Eliminate the opponent's minor piece that guards the hole, then park your knight on "
            "the anchor square where it radiates pressure across eight squares."
        ),
        uk_body=(
            "**Вічний восьминіг:** Коневий форпост — це поле на 4-й, 5-й або 6-й горизонталі, "
            "яке вже не може атакувати жоден ворожий пішак, бажано підкріплене власним пішаком.\n\n"
            "Усуньте фігуру суперника, яка контролює дірку, і закріпіть коня на опорному полі, "
            "звідки він тиснутиме на весь табір."
        ),
        fen="r1bq1rk1/pp3ppp/2np4/2p1p3/4P3/2NP1N2/PPP2PPP/R1BQ1RK1 w - - 0 9",
        highlights=("d5", "c3", "e4", "c5", "e5"),
        arrow_from="c3",
        arrow_to="d5",
        en_prompt="Black pushed ...c5 and ...e5, leaving a permanent hole on d5. Occupy it!",
        uk_prompt="Чорні зіграли ...c5 та ...e5, залишивши вічну дірку на d5. Займіть її!",
        valid_ucis=("c3d5",),
        en_success="Textbook outpost! Nd5 dominates the board and cannot be chased by any pawn.",
        uk_success="Класичний форпост! Nd5 панує на дошці й не може бути прогнаний пішаками.",
        en_hint="Leap your c3 knight directly into the unguarded d5 hole.",
        uk_hint="Стрибніть конем із c3 просто на ослаблене поле d5.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_2_3",
        en_title="The Bishop Pair Advantage",
        uk_title="Перевага двох слонів",
        en_body=(
            "**Dual-Color Sweeping:** Two bishops complement each other seamlessly, controlling "
            "both light and dark squares simultaneously. Their power skyrockets in open positions "
            "with play on both wings.\n\n"
            "If you own the bishop pair, open diagonals with pawn breaks and avoid needless trades "
            "of one bishop unless doing so wins a decisive structural or material edge."
        ),
        uk_body=(
            "**Контроль обох кольорів:** Два слони ідеально доповнюють один одного, контролюючи "
            "білі й чорні поля водночас. Їхня сила різко зростає у відкритих позиціях із грою на "
            "обох флангах.\n\n"
            "Володіючи парою слонів, розкривайте діагоналі пішаковими підривами й бережіть обох "
            "слонів, доки розмін не дасть ще більшої вигоди."
        ),
        fen="r1bq1rk1/ppp2ppp/2np1n2/8/2BPP3/5N2/PPP2PPP/R1BQ1RK1 w - - 1 8",
        highlights=("c4", "c1", "e4", "e5"),
        arrow_from="f1",
        arrow_to="e1",
        en_prompt="Maintain both bishops and prepare to open the center with e5 or Re1.",
        uk_prompt="Збережіть пару слонів і підготуйте розкриття центру ходом Re1 або e5.",
        valid_ucis=("f1e1", "c1g5", "e4e5"),
        en_success=(
            "Active piece play! Keeping lines open maximizes your bishops' long-range scope."
        ),
        uk_success="Активна гра! Відкриті лінії розкривають далекобійну силу двох слонів.",
        en_hint="Bring your rook to e1 (or pin with Bg5) to expand your bishops' diagonals.",
        uk_hint="Поставте туру на e1 (або зіграйте Bg5), щоб розкрити діагоналі для слонів.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_2_4",
        en_title="Trading Pieces to Shift Imbalances",
        uk_title="Розмін фігур для зміни дисбалансів",
        en_body=(
            "**It's What Stays on the Board:** Every trade transforms the active imbalance. Trade "
            "your passive minor piece for the opponent's best defender, or simplify into a good-"
            "knight-vs-bad-bishop endgame where one side has zero counterplay.\n\n"
            "Before capturing, always evaluate the *remaining* minor pieces—never trade just to "
            "relieve tension without purpose."
        ),
        uk_body=(
            "**Важливо те, що лишається на дошці:** Кожен розмін змінює головний дисбаланс. "
            "Міняйте свою пасивну фігуру на найкращого захисника суперника або переходьте у "
            "вигідне співвідношення «сильний кінь проти поганого слона».\n\n"
            "Перед кожним взяттям оцінюйте фігури, що залишаться на дошці, — ніколи не міняйте "
            "без стратегічної мети."
        ),
        fen="r2q1rk1/pp2bppp/2n1pn2/3p4/3P4/2PB1N2/PP3PPP/R1BQ1RK1 b - - 0 10",
        highlights=("e7", "d3", "b5", "a6"),
        arrow_from="b7",
        arrow_to="b6",
        en_prompt="Prepare ...Ba6 to trade Black's passive c8 bishop for White's strong d3 bishop.",
        uk_prompt="Підготуйте ...Ba6, щоб розміняти пасивного слона c8 на сильного слона d3.",
        valid_ucis=("b7b6", "f6e4"),
        en_success="Purposeful transformation! ...b6 sets up ...Ba6 to eliminate White's pride.",
        uk_success="Цілеспрямований розмін! ...b6 готує ...Ba6 для усунення головного слона білих.",
        en_hint="Play ...b6 to clear the a6 square for your light-squared bishop.",
        uk_hint="Зіграйте ...b6, щоб звільнити поле a6 для білопольного слона.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_2_5",
        en_title="Bishop vs. Knight Across Pawn Structures",
        uk_title="Слон проти коня у різних пішакових структурах",
        en_body=(
            "**Terrain Decides the Duel:** Knights thrive when the center is locked and play stays "
            "on one wing, hopping over blocked chains onto fixed outposts. Bishops dominate open "
            "boards with pawns on both flanks where long-range speed outpaces short-stepping "
            "knights.\n\n"
            "Shape the pawn structure to fit your surviving minor piece: lock it for a knight, "
            "open it for a bishop."
        ),
        uk_body=(
            "**Рельєф вирішує двобій:** Коні розквітають у закритому центрі та при грі на одному "
            "фланзі, перестрибуючи ланцюги на опорні поля. Слони домінують на відкритій дошці з "
            "пішаками на обох флангах завдяки далекобійності.\n\n"
            "Формуйте структуру під свою легку фігуру: замикайте центр для коня і розкривайте "
            "лінії для слона."
        ),
        fen="r4rk1/pp2bppp/2p1p3/3pP3/3P1P2/2P2N2/PP4PP/R4RK1 w - - 0 15",
        highlights=("e5", "d4", "f4", "f3", "e7"),
        arrow_from="g2",
        arrow_to="g4",
        en_prompt="With the center locked, your knight outshines Black's e7 bishop. Seize space!",
        uk_prompt="У закритому центрі ваш кінь сильніший за слона e7. Захоплюйте простір!",
        valid_ucis=("g2g4", "f3e1"),
        en_success="Right terrain! Expanding on the kingside leaves Black's bishop boxed in.",
        uk_success="Правильний вибір! Розширення на королівському фланзі сковує слона чорних.",
        en_hint="Advance g4 to clamp down on Black's kingside counterplay (or reroute Ne1-d3).",
        uk_hint="Посуньте g4 для затиску флангу (або переведіть коня Ne1-d3).",
    ),
    _Phase4LessonSeed(
        module_id="im_4_2_6",
        en_title="Minor Piece Strategy Synthesis",
        uk_title="Синтез стратегії легких фігур",
        en_body=(
            "**Complete Minor-Piece Checklist:** Before choosing a plan, ask three questions: "
            "(1) Which bishop is good or bad? (2) Who owns an unassailable knight outpost? "
            "(3) Does either side possess the bishop pair in an openable structure?\n\n"
            "In this gate module, diagnose minor-piece imbalances without hints and prove your "
            "plan over the board."
        ),
        uk_body=(
            "**Чекліст легких фігур:** Перед вибором плану поставте три питання: (1) Який слон "
            "хороший, а який поганий? (2) Хто володіє неприступним форпостом для коня? "
            "(3) Чи має хтось пару слонів у позиції, яку можна розкрити?\n\n"
            "У цьому модулі діагностуйте дисбаланси легких фігур без підказок і доведіть план "
            "у живій грі."
        ),
        fen="r2q1rk1/pp3ppp/2nbpn2/3p4/3P4/2PB1N2/PP1N1PPP/R1BQ1RK1 w - - 2 10",
        highlights=("f1", "e1", "d3", "e5"),
        arrow_from="f1",
        arrow_to="e1",
        en_prompt="Claim the semi-open e-file and prepare to plant your knight on e5.",
        uk_prompt="Займіть напіввідкриту вертикаль e й підготуйте стрибок коня на e5.",
        valid_ucis=("f1e1", "f3e5"),
        en_success="Classic minor-piece coordination! Controlling e5 puts Black on the defensive.",
        uk_success="Класична координація! Контроль над e5 змушує чорних оборонятися.",
        en_hint="Play Re1 to reinforce the e5 outpost before leaping your knight in.",
        uk_hint="Зіграйте Re1, щоб підтримати форпост e5 для вторгнення коня.",
    ),
    # --- Tier 4.3: Space & Pawn Structure ---
    _Phase4LessonSeed(
        module_id="im_4_3_1",
        en_title="Space Advantage & Cramping",
        uk_title="Простір і стиснення суперника",
        en_body=(
            "**Golden Space Rule:** The side with *more space* wants to **keep pieces on the "
            "board** so the cramped defender's pieces trip over each other. The cramped side "
            "actively seeks **piece trades** to free squares.\n\n"
            "When you hold a territorial edge, maneuver patiently across both wings and decline "
            "unnecessary exchanges until a decisive weakness cracks open."
        ),
        uk_body=(
            "**Золоте правило простору:** Сторона з *перевагою в просторі* прагне **зберегти "
            "фігури на дошці**, щоб обмежені фігури суперника заважали одна одній. Стиснена "
            "сторона активно шукає **розміни**, аби вивільнити поля.\n\n"
            "Маючи просторову перевагу, терпляче маневруйте на обох флангах і уникайте зайвих "
            "розмінів, доки оборона суперника не трісне."
        ),
        fen="r1bq1rk1/pp1nbppp/2p1pn2/3pP3/3P4/2N2N2/PP2BPPP/R1BQ1RK1 w - - 2 10",
        highlights=("e5", "d4", "f6", "e7", "c1"),
        arrow_from="c1",
        arrow_to="e3",
        en_prompt="Maintain your kingside space advantage without helping Black trade pieces.",
        uk_prompt="Збережіть просторову перевагу, не допомагаючи чорним розмінювати фігури.",
        valid_ucis=("c1e3", "e2d3", "a2a3"),
        en_success="Disciplined space control! Developing quietly keeps Black's pieces cramped.",
        uk_success="Дисциплінований контроль простору! Спокійний розвиток залишає чорних у тисках.",
        en_hint="Develop your c1 bishop to e3 to reinforce d4 while avoiding unnecessary trades.",
        uk_hint="Виведіть слона c1 на e3, зміцнюючи d4 і не даючи чорним розвантажити позицію.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_3_2",
        en_title="The Isolated Queen's Pawn (IQP)",
        uk_title="Ізольований ферзевий пішак (ІФП)",
        en_body=(
            "**Two Sides of the IQP:** Playing *with* an isolated d4 pawn gives you extra space, "
            "the e5 outpost, open c- and e-files, and kingside attacking chances—avoid trades!\n\n"
            "Playing *against* an IQP calls for the opposite formula: firmly **blockade the d5 "
            "square** with a knight, trade minor pieces, and target the isolated pawn in the "
            "endgame."
        ),
        uk_body=(
            "**Два боки ІФП:** Гра *з* ізольованим пішаком d4 дає простір, форпост e5, відкриті "
            "вертикалі c і e та шанси на атаку короля — уникайте розмінів!\n\n"
            "Гра *проти* ІФП вимагає протилежного: надійно **блокуйте поле d5** конем, міняйте "
            "легкі фігури й переведіть партію в ендшпіль із мішенню на d4."
        ),
        fen="r2q1rk1/pp2bppp/2n1pn2/8/3P4/2NB1N2/PP3PPP/R1BQ1RK1 b - - 0 10",
        highlights=("d5", "d4", "c6", "f6"),
        arrow_from="f6",
        arrow_to="d5",
        en_prompt="Black is playing against White's d4 IQP. Clamp down on the blockade square!",
        uk_prompt="Чорні грають проти ІФП d4. Надійно заблокуйте поле перед пішаком!",
        valid_ucis=("f6d5", "c6b4"),
        en_success="Textbook blockade! ...Nd5 freezes the d4 pawn and prepares simplifying trades.",
        uk_success="Класична блокада! ...Nd5 заморожує пішака d4 і готує вигідні розміни.",
        en_hint="Plant your f6 knight directly on the d5 square in front of White's d4 pawn.",
        uk_hint="Поставте коня з f6 на поле d5 просто перед ізольованим пішаком d4.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_3_3",
        en_title="Pawn Chains, Bases & Pawn Breaks",
        uk_title="Пішакові ланцюги, бази та пішакові підриви",
        en_body=(
            "**Strike the Base:** A pawn chain is only as strong as its unprotected *base*. "
            "Attack the base with a flank pawn break (such as `...c5` or `...f6` against a "
            "`d4–e5` chain, or `f4–f5` against an `e5–d6` chain).\n\n"
            "Timing is everything: support your lever break with pieces first so the opened lines "
            "favor your army rather than exposing your own king."
        ),
        uk_body=(
            "**Удар по базі:** Пішаковий ланцюг настільки міцний, наскільки захищена його *база*. "
            "Атакуйте базу фланговим пішаковим підривом (наприклад, `...c5` чи `...f6` проти "
            "ланцюга `d4–e5`, або `f4–f5` проти `e5–d6`).\n\n"
            "Спершу підготуйте підрив фігурами, щоб розкриті лінії працювали на вашу армію."
        ),
        fen="r1bqkbnr/pp3ppp/2n1p3/2ppP3/3P4/2P2N2/PP3PPP/RNBQKB1R b KQkq - 0 5",
        highlights=("d4", "e5", "c5", "f7", "f6"),
        arrow_from="f7",
        arrow_to="f6",
        en_prompt="White's e5 spearhead is backed by d4. Undermine the pawn chain right away.",
        uk_prompt="Клин білих e5 спирається на d4. Підірвіть пішаковий ланцюг просто зараз.",
        valid_ucis=("f7f6", "d8b6"),
        en_success="Sharp lever! ...f6 challenges the tip while ...c5 pressures the d4 base.",
        uk_success="Гострий підрив! ...f6 тисне на вершину, доки ...c5 атакує базу d4.",
        en_hint="Play ...f6 (or ...Qb6 piling onto d4) to undermine White's center chain.",
        uk_hint="Зіграйте ...f6 (або ...Qb6 з тиском на d4), щоб розхитати центр білих.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_3_4",
        en_title="Backward & Doubled Pawns",
        uk_title="Відсталі та здвоєні пішаки",
        en_body=(
            "**Targets vs. Open Lines:** A *backward pawn* on a semi-open file cannot advance "
            "safely and creates a permanent hole directly in front of it. Fix it first, then "
            "stack rooks on the semi-open file.\n\n"
            "*Doubled pawns* are not automatically bad: they can control extra central squares "
            "and open adjacent files—evaluate whether they are mobile or permanently fixed."
        ),
        uk_body=(
            "**Мішені проти відкритих ліній:** *Відсталий пішак* на напіввідкритій вертикалі не "
            "може безпечно рушити вперед і залишає слабке поле перед собою. Зафіксуйте його, а "
            "потім подвойте тури по вертикалі.\n\n"
            "*Здвоєні пішаки* не завжди слабкі: вони можуть тримати центр і відкривати сусідні "
            "вертикалі — оцінюйте, чи здатні вони рухатися."
        ),
        fen="r2q1rk1/pp2bppp/2np1n2/4p3/4P3/2N2N2/PPP1BPPP/R1BQ1RK1 w - - 2 9",
        highlights=("d6", "d5", "d1", "c1"),
        arrow_from="c1",
        arrow_to="g5",
        en_prompt="Black's d6 pawn is backward behind the d5 hole. Fight for control of d5 now.",
        uk_prompt="Пішак d6 відсталий за слабким полем d5. Почніть боротьбу за контроль d5.",
        valid_ucis=("c1g5", "c1e3"),
        en_success="Strategic precision! Bg5 prepares to eliminate the f6 defender of d5.",
        uk_success="Стратегічна точність! Bg5 готує усунення коня f6, який захищає d5.",
        en_hint="Pin Black's f6 knight with Bg5 to weaken their grip on the d5 outpost.",
        uk_hint="Зв'яжіть коня f6 ходом Bg5, щоб послабити контроль чорних над полем d5.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_3_5",
        en_title="Hanging Pawns & Dynamic Mobilization",
        uk_title="Висячі пішаки та динамічна мобілізація",
        en_body=(
            "**Flexible Duo or Fragile Pair:** Side-by-side pawns on `c4–d4` (or `c5–d5`) without "
            "neighboring flank pawns are called *hanging pawns*. They control key central squares "
            "and threaten dynamic breaks (`d4–d5` or `c4–c5`).\n\n"
            "Against hanging pawns, provoke one of them to advance so the partner becomes a fixed "
            "target and dark/light square holes open up."
        ),
        uk_body=(
            "**Гнучкий дует чи вразлива пара:** Сусідні пішаки `c4–d4` (або `c5–d5`) без підтримки "
            "сусідніх пішаків називаються *висячими*. Вони тримають важливі центральні поля й "
            "загрожують динамічним проривом (`d4–d5` чи `c4–c5`).\n\n"
            "Проти висячих пішаків змусьте одного з них піти вперед, щоб другий став слабкою "
            "мішенню, а поруч відкрилися дірки."
        ),
        fen="r2q1rk1/pb2bppp/1pn1pn2/2pp4/8/1PN1PN2/PB2BPPP/R2Q1RK1 w - - 0 11",
        highlights=("c5", "d5", "a1", "c1"),
        arrow_from="a1",
        arrow_to="c1",
        en_prompt="Place a rook opposite Black's hanging c5-d5 pawns to pressure their alignment.",
        uk_prompt="Поставте туру навпроти висячих пішаків c5-d5, щоб створити тиск по вертикалі.",
        valid_ucis=("a1c1", "d1c2"),
        en_success="Sharp pressure! Rc1 eyes the c5 pawn and dares Black to commit the duo.",
        uk_success="Точний тиск! Rc1 націлюється на пішака c5 і змушує дует визначатися.",
        en_hint="Slide your a1 rook to the semi-open c1 file aimed straight at c5.",
        uk_hint="Поставте туру з a1 на напіввідкриту вертикаль c1 просто проти c5.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_3_6",
        en_title="Pawn Structure & Space Gauntlet",
        uk_title="Випробування структури та простору",
        en_body=(
            "**Structural Mastery Check:** Recognize every major pawn skeleton on sight: IQP, "
            "Carlsbad chains, backward d6/c6 pawns, hanging central duos, and kingside vs. "
            "queenside space advantages.\n\n"
            "Your pawn structure is the permanent skeleton of the game—align your piece trades "
            "and pawn breaks directly with what the skeleton demands."
        ),
        uk_body=(
            "**Перевірка структурної майстерності:** Розпізнавайте з першого погляду кожен "
            "пішаковий скелет: ІФП, карлсбадські ланцюги, відсталі пішаки d6/c6, висячі дуети "
            "та просторові переваги.\n\n"
            "Пішакова структура — це постійний каркас партії: узгоджуйте всі розміни й підриви "
            "із вимогами цього каркаса."
        ),
        fen="r2q1rk1/pp2bppp/2p1pn2/3p4/2PP4/2N1PN2/PP3PPP/R1BQ1RK1 b - - 0 10",
        highlights=("c6", "d5", "c5", "e5"),
        arrow_from="c6",
        arrow_to="c5",
        en_prompt="Black is slightly cramped. Strike at the center with a timely pawn break.",
        uk_prompt="Чорним дещо тісно. Звільніть позицію своєчасним центральним підривом.",
        valid_ucis=("c6c5", "d5c4"),
        en_success="Great liberating break! ...c5 immediately contests White's central space.",
        uk_success="Чудовий звільнювальний підрив! ...c5 одразу оскаржує простір білих.",
        en_hint="Push ...c5 to challenge White's d4 pawn and free your queenside pieces.",
        uk_hint="Зіграйте ...c5, атакуючи d4 та звільняючи фігури ферзевого флангу.",
    ),
    # --- Tier 4.4: Files, Development, Initiative, Positional Sacrifices, Move-12 & Boss ---
    _Phase4LessonSeed(
        module_id="im_4_4_1",
        en_title="Open Files, 7th Rank & Key Squares",
        uk_title="Відкриті вертикалі, 7-ма горизонталь і ключові поля",
        en_body=(
            "**Roads for Heavy Pieces:** Controlling an open file only pays off when your rooks "
            "penetrate onto an entry square (especially the 7th or 8th rank) to attack base "
            "pawns and trap the enemy king.\n\n"
            "Double rooks (or build a queen-rook battery) before invading so the defender cannot "
            "easily neutralize your control with a single rook trade."
        ),
        uk_body=(
            "**Дороги для важких фігур:** Контроль відкритої вертикалі приносить плоди лише тоді, "
            "коли тури прориваються на поля вторгнення (особливо на 7-му або 8-му горизонталь), "
            "атакуючи пішаки й сковуючи короля.\n\n"
            "Подвоюйте тури або будуйте батарею з ферзем перед вторгненням, щоб суперник не "
            "міг легко нейтралізувати лінію одним розміном."
        ),
        fen="2r2rk1/pp3ppp/4p3/3p4/3P4/4P3/PP3PPP/2R2RK1 w - - 0 18",
        highlights=("c1", "c7", "c8", "f1"),
        arrow_from="c1",
        arrow_to="c8",
        en_prompt="Contest the only open file cleanly so your second rook can seize the c-file.",
        uk_prompt="Захопіть єдину відкриту вертикаль c, щоб друга тура отримала контроль.",
        valid_ucis=("c1c8",),
        en_success="Precise! Trading one pair lets your remaining rook dominate or invade c7.",
        uk_success="Точно! Розмін однієї пари відкриває шлях другій турі на вертикаль c.",
        en_hint="Capture Black's c8 rook with your c1 rook to challenge the open file.",
        uk_hint="Заберіть туру на c8 своєю турою з c1, борючись за відкриту вертикаль.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_4_2",
        en_title="Lead in Development & Opening the Center",
        uk_title="Випередження у розвитку та розкриття центру",
        en_body=(
            "**Time Is Perishable:** A lead of 2–3 tempi in development is a classic dynamic "
            "imbalance. To cash it in before the enemy king castles to safety, **open central "
            "lines immediately**—even at the price of a pawn!\n\n"
            "Closed positions forgive slow development; open files punish an uncastled king "
            "mercilessly."
        ),
        uk_body=(
            "**Час швидко минає:** Перевага в 2–3 темпи розвитку — класичний динамічний "
            "дисбаланс. Щоб реалізувати її до рокірування суперника, **негайно розкривайте "
            "центральні лінії**, навіть ціною пішака!\n\n"
            "Закриті позиції пробачають повільний розвиток; відкриті лінії безжально карають "
            "нерокірованого короля."
        ),
        fen="r1bqk2r/ppp2ppp/2n2n2/2b1p3/2B1P3/2P2N2/PP1P1PPP/RNBQ1RK1 w kq - 1 6",
        highlights=("d2", "d4", "e5", "e8"),
        arrow_from="d2",
        arrow_to="d4",
        en_prompt="White is already castled while Black's king sits on e8. Rip open the center!",
        uk_prompt="Білі вже зробили рокірування, а король чорних ще на e8. Розкрийте центр!",
        valid_ucis=("d2d4",),
        en_success="Energy! d4 strikes the bishop with tempo and blasts open central files.",
        uk_success="Енергійно! d4 атакує слона з темпом і розкриває центральні лінії.",
        en_hint="Advance your d2 pawn two squares to d4 to attack c5 and e5.",
        uk_hint="Посуньте пішака d2 на два поля вперед на d4, атакуючи c5 та e5.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_4_3",
        en_title="Initiative & Forcing the Pace",
        uk_title="Ініціатива та нав'язування темпу",
        en_body=(
            "**Keep the Opponent Reacting:** Initiative means *you* pose the questions while your "
            "opponent spends every move answering threats. Sustain the initiative by creating "
            "new threats on a second front or improving your worst piece with tempo.\n\n"
            "Never pause for an aimless waiting move when you hold the initiative—one lost tempo "
            "lets the defender untangle and seize the steering wheel."
        ),
        uk_body=(
            "**Змушуйте суперника реагувати:** Ініціатива означає, що *ви* ставите запитання, "
            "а суперник щоходу гасить загрози. Підтримуйте її, створюючи загрози на другому "
            "фланзі або вводячи нову фігуру в бій із темпом.\n\n"
            "Не робіть млявих вичікувальних ходів за наявності ініціативи — один втрачений "
            "темп дозволяє захиснику розкрутитися."
        ),
        fen="r1bq1rk1/pp2bppp/2n1pn2/3p2B1/3P4/2NBPN2/PP3PPP/R2Q1RK1 w - - 4 10",
        highlights=("f3", "e5", "g5", "h7"),
        arrow_from="f3",
        arrow_to="e5",
        en_prompt="Seize the initiative by driving your knight into the central e5 square now.",
        uk_prompt="Захопіть ініціативу, вриваючись конем на центральне поле e5 просто зараз.",
        valid_ucis=("f3e5",),
        en_success="Forcing pace! Ne5 immediately pressures c6 and opens the f-pawn advance.",
        uk_success="Нав'язаний темп! Ne5 одразу тисне на c6 і відкриває шлях пішаку f.",
        en_hint="Jump your f3 knight forward onto e5 to dictate the middlegame tempo.",
        uk_hint="Стрибніть конем із f3 на e5, нав'язуючи супернику активну боротьбу.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_4_4",
        en_title="Positional Sacrifices for Imbalance",
        uk_title="Позиційні жертви заради дисбалансу",
        en_body=(
            "**Material Is Only One Imbalance:** Sometimes sacrificing a pawn or the exchange "
            "(rook for minor piece) buys two massive permanent imbalances: an unchallenged color "
            "complex, a monster outpost, shattered enemy pawns, and relentless initiative.\n\n"
            "Before sacrificing, confirm the compensation is *lasting*—not just a one-move trick "
            "that fizzles after a single defense."
        ),
        uk_body=(
            "**Матеріал — лише один із дисбалансів:** Інколи жертва пішака чи якості (тури за "
            "легку фігуру) купує два потужні постійні козирі: панування на комплексі полів, "
            "неприступний форпост, розбиті пішаки та тривалу ініціативу.\n\n"
            "Перед жертвою переконайтеся, що компенсація є *довготривалою*, а не одноходовим "
            "трюком."
        ),
        fen="r1bq1rk1/pp2bppp/2n1p3/3pP3/3P4/P1N2N2/1P2BPPP/R1BQ1RK1 b - - 0 11",
        highlights=("f7", "f6", "e5", "d4"),
        arrow_from="f7",
        arrow_to="f6",
        en_prompt="Challenge White's central bind with ...f6, accepting dynamic pawn tension.",
        uk_prompt="Киньте виклик центральному затиску білих ходом ...f6 із динамічною напругою.",
        valid_ucis=("f7f6",),
        en_success="Courageous imbalance play! ...f6 opens the f-file and activates Black's rooks.",
        uk_success="Смілива гра на дисбаланс! ...f6 відкриває вертикаль f і оживляє тури чорних.",
        en_hint="Break at the head of White's chain with ...f6 to activate your f8 rook.",
        uk_hint="Підірвіть вершину ланцюга білих ходом ...f6, активуючи туру f8.",
    ),
    _Phase4LessonSeed(
        module_id="im_4_4_5",
        en_title="Move-12 Rapid Check-In Protocol",
        uk_title="Протокол перевірки на 12-му ході в рапіді",
        en_body=(
            "**Bridge Study to Live Games:** Around Move 10–12, the opening ends and the true "
            "middlegame begins. Take a deliberate 60-second check-in: tag the **top 2 active "
            "imbalances**, decide who stands slightly better, and commit to a concrete 3-move plan."
            "\n\n"
            "After your Rapid game finishes, compare your Move-12 plan against what actually "
            "happened—before ever turning on an engine."
        ),
        uk_body=(
            "**Міст між теорією та живими партіями:** Близько 10–12-го ходу дебют завершується й "
            "починається справжній мітельшпіль. Візьміть 60-секундну паузу: зафіксуйте **2 головні "
            "дисбаланси**, оцініть позицію й оберіть конкретний план на 3 ходи.\n\n"
            "Після завершення рапід-партії порівняйте свій план на 12-му ході з реальним "
            "перебігом гри ще до ввімкнення рушія."
        ),
        fen="r1bq1rk1/pp2bppp/2np1n2/2p1p3/2P1P3/2NP1N2/PP2BPPP/R1BQ1RK1 w - - 2 9",
        highlights=("d5", "c3", "a2", "b2", "f2"),
        arrow_from="a2",
        arrow_to="a3",
        en_prompt="Move-12 check-in: prepare queenside expansion (...b5 / b4) or clamp d5.",
        uk_prompt="Перевірка на 12-му ході: підготуйте розширення b4 або контроль над d5.",
        valid_ucis=("a2a3", "f3e1", "c3d5"),
        en_success="Great habit! Preparing b4 or planting Nd5 aligns your move with the structure.",
        uk_success="Чудова звичка! Підготовка b4 або стрибок Nd5 точно відповідає структурі.",
        en_hint="Play a3 to prepare the b4 break (or leap into the d5 outpost with Nd5).",
        uk_hint="Зіграйте a3 для підготовки прориву b4 (або займіть форпост ходом Nd5).",
    ),
    _Phase4LessonSeed(
        module_id="im_4_4_6",
        en_title="Grand Imbalances Synthesis Boss (Phase 4 Exit)",
        uk_title="Великий синтез-іспит дисбалансів (вихід з Етапу 4)",
        en_body=(
            "**Full Strategic Independence:** This 15-position unguided exam tests all seven "
            "imbalances—superior minor pieces, pawn structure, space, material, key files & "
            "squares, lead in development, and initiative—with zero hints under a 60s/item pace."
            "\n\n"
            "Trust the 4-step Reassessment Loop: diagnose both sides honestly, pick the decisive "
            "plan, and verify tactical safety before locking your answer."
        ),
        uk_body=(
            "**Повна стратегічна самостійність:** Цей іспит із 15 позицій без підказок перевіряє "
            "всі сім дисбалансів — легкі фігури, пішакову структуру, простір, матеріал, ключові "
            "вертикалі й поля, розвиток та ініціативу — у темпі 60 с/завдання.\n\n"
            "Довіряйте 4-кроковому циклу: чесно оцініть обидві сторони, оберіть головний план "
            "і перевірте тактичну безпеку перед підтвердженням."
        ),
        fen="r2q1rk1/pp2bppp/2n1pn2/2pp4/3P4/2PBPN2/PP1N1PPP/R1BQ1RK1 w - - 2 9",
        highlights=("d4", "c5", "e4", "f1", "e1"),
        arrow_from="f1",
        arrow_to="e1",
        en_prompt="Complete mobilization and prepare the e4 central lever before committing.",
        uk_prompt="Завершіть мобілізацію й підготуйте центральний підрив e4 перед атакою.",
        valid_ucis=("f1e1", "d1e2"),
        en_success="Mastery ready! Re1 prepares e4 and connects your strategic plan cleanly.",
        uk_success="Готово до іспиту! Re1 готує e4 та гармонійно поєднує стратегічний план.",
        en_hint="Bring your rook to e1 (or queen to e2) to support the central e4 push.",
        uk_hint="Поставте туру на e1 (або ферзя на e2) для підтримки прориву e4.",
    ),
)


def build_phase4_lessons(catalog_revision: str) -> LessonsCatalogFile:
    """Build all 24 bilingual Phase 4 Imbalance-Based Thinking lesson cards."""
    lessons: list[LessonBlockSpec] = []
    for seed in _PHASE4_LESSON_SEEDS:
        lessons.append(
            LessonBlockSpec(
                lesson_id=f"les_{seed.module_id}_a",
                module_id=seed.module_id,
                phase_id="phase_4",
                order=1,
                content_type="IMBALANCE_GUIDE",
                title=LocalizedText(en=seed.en_title, uk=seed.uk_title),
                body_markdown=LocalizedText(en=seed.en_body, uk=seed.uk_body),
                board_state=LessonBoardState(
                    initial_fen=seed.fen,
                    highlight_squares=list(seed.highlights),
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
