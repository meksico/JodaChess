"""Verified Phase 4 Tiers 4.3-4.4 exercise seeds (12 modules, 139 distinct FENs, #62)."""

from __future__ import annotations

from typing import Any


def get_phase4_tier34_seeds() -> list[dict[str, Any]]:
    """Return verified Phase 4 exercise seed payloads (139 distinct-FEN items)."""
    return [
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 1,
            "fen": "r2q1rk1/1p2ppbp/2bp1np1/p7/2PBP3/1PN2P2/P2QB1PP/R4RK1 b - - 0 13",
            "rating": 1450,
            "tags": ["space_advantage", "maroczy_bind", "cramping"],
            "en_prompt": (
                "Maróczy Bind. Black is cramped behind c4+e4. Remember the Golden Space "
                "Rule—what should Black do?"
            ),
            "uk_prompt": (
                "Кільце Мароці. Чорні стиснені за c4+e4. За золотим правилом простору, як "
                "діяти чорним?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "The cramped side actively seeks piece trades (like ...Nd7 to swap "
                "dark-squared bishops or knights)."
            ),
            "uk_hint": (
                "Стиснена сторона прагне розмінів фігур (наприклад, ...Nd7 для розміну "
                "слонів або конів)."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d5", "c4", "e4", "b5"],
            "safety_ucis": ["f6d7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f6d7",
                    "refutation_uci": [],
                    "en_label": (
                        "Seek relieving trades via ...Nd7 (preparing ...Bxd4+ and ...Nc5) "
                        "to ease the cramp"
                    ),
                    "uk_label": (
                        "Шукати розвантажувальні розміни ходом ...Nd7 (із ...Bxd4+ та "
                        "...Nc5)"
                    ),
                    "en_exp": (
                        "Trading dark-squared bishops relieves Black's territorial cramp "
                        "and frees c5 for the knight."
                    ),
                    "uk_exp": (
                        "Розмін чорнопольних слонів звільняє простір чорним і відкриває "
                        "коню поле c5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a5a4",
                    "refutation_uci": ["b3b4"],
                    "en_label": (
                        "Sacrifice queenside tension with ...a4 allowing White's b4 clamp"
                    ),
                    "uk_label": "Зіграти ...a4, віддаючи білим затиск після b4",
                    "en_exp": (
                        "...a4 b4 leaves Black's a4 pawn isolated and lets White expand "
                        "effortlessly."
                    ),
                    "uk_exp": "...a4 b4 робить пішак a4 мішенню й посилює затиск білих.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f8e8",
                    "refutation_uci": ["f1d1"],
                    "en_label": (
                        "Shuffle ...Re8 passively keeping all pieces tangled on the back "
                        "two ranks"
                    ),
                    "uk_label": "Пасивно чекати ходом ...Re8, залишаючи фігури в тисняві",
                    "en_exp": (
                        "Keeping pieces on the board without trades only magnifies White's "
                        "space advantage."
                    ),
                    "uk_exp": (
                        "Пасивна гра без розмінів лише посилює просторову перевагу білих."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 2,
            "fen": "r1bq1rk1/1ppnn1bp/3p2p1/p2Ppp2/2P1P3/PPN5/3NBPPP/R1BQ1RK1 w - - 0 12",
            "rating": 1460,
            "tags": ["space_advantage", "kid_wings", "queenside_expansion"],
            "en_prompt": (
                "KID space duel! Black launched ...f5 on the kingside; White owns "
                "queenside space. White to move."
            ),
            "uk_prompt": (
                "Просторова дуель у староіндійській! Чорні штовхнули ...f5. Де діяти "
                "білим?"
            ),
            "is_diagnostic": False,
            "en_hint": "Push forward on the wing where YOU hold space—expand with Rb1 and b4!",
            "uk_hint": "Наступайте на тому фланзі, де ВАША просторова перевага — готуйте b4!",
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["b4", "c5", "f5", "f4"],
            "safety_ucis": ["a1b1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a1b1",
                    "refutation_uci": [],
                    "en_label": (
                        "Prepare b4 and c5 with Rb1! racing ahead on the queenside where "
                        "White has more space"
                    ),
                    "uk_label": (
                        "Підготувати b4 та c5 ходом Rb1!, розвиваючи наступ на ферзевому "
                        "фланзі"
                    ),
                    "en_exp": (
                        "Rb1 backs up b4 so White tears open Black's queenside before "
                        "...f4-g5 arrives."
                    ),
                    "uk_exp": (
                        "Rb1 підтримує прорив b4-c5 на фланзі, де білі володіють "
                        "простором."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e4f5",
                    "refutation_uci": ["g6f5"],
                    "en_label": (
                        "Capture exf5 giving Black a massive mobile pawn roller on the "
                        "kingside"
                    ),
                    "uk_label": "Побити exf5, даруючи чорним рухливий пішаковий каток",
                    "en_exp": (
                        "exf5 gxf5 (or ...Nxf5) hands Black open kingside files and "
                        "central squares for free!"
                    ),
                    "uk_exp": (
                        "exf5 gxf5 відкриває чорним вертикалі й активізує всі їхні фігури!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b3b4",
                    "refutation_uci": ["a5b4"],
                    "en_label": "Push b4 immediately forgetting the a1 rook sits on the a-file",
                    "uk_label": "Штовхнути b4 одразу, не захистивши туру a1",
                    "en_exp": "b4 axb4 leaves White's a3 pawn pinned to the a1 rook!",
                    "uk_exp": "b4 axb4 використовує зв'язку по вертикалі a проти тури a1!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 3,
            "fen": "r1b2rk1/2q1bppp/p1np1n2/1p2p3/3PP3/5N1P/PPBN1PP1/R1BQR1K1 w - - 1 14",
            "rating": 1470,
            "tags": ["ruy_space", "space_advantage", "keeping_tension"],
            "en_prompt": (
                "Ruy Lopez Chigorin. Black attacked d4 with ...Nc6. Choose White's "
                "space-preserving continuation."
            ),
            "uk_prompt": (
                "Іспанська (Чигорін). Чорні атакували d4 конем ...Nc6. Як білим зберегти "
                "простір?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Avoid retreating passively—defend d4 with Nb3 or advance d5 to keep Black "
                "cramped!"
            ),
            "uk_hint": (
                "Захистіть d4 активним ходом Nb3 (або d5), зберігаючи простір і перевагу."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d5", "b3", "f5", "c1"],
            "safety_ucis": ["d2b3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d2b3",
                    "refutation_uci": [],
                    "en_label": (
                        "Defend d4 actively with Nb3! keeping the center flexible and "
                        "eyeing a5/c5"
                    ),
                    "uk_label": (
                        "Активно захистити d4 ходом Nb3!, зберігаючи напругу й контроль "
                        "над c5"
                    ),
                    "en_exp": (
                        "Nb3 covers d4 cleanly, opens the c1 bishop, and keeps Black's "
                        "pieces restricted."
                    ),
                    "uk_exp": (
                        "Nb3 захищає d4, відкриває слона c1 і зберігає просторовий тиск "
                        "білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Capture dxe5 giving Black an open d-file and clean equality",
                    "uk_label": "Побити dxe5, відкриваючи чорним лінію d і повну рівність",
                    "en_exp": (
                        "dxe5 dxe5 dissolves White's space advantage and frees all of "
                        "Black's pieces."
                    ),
                    "uk_exp": "dxe5 dxe5 знищує просторову перевагу білих і звільняє чорних.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d2f1",
                    "refutation_uci": ["c6d4"],
                    "en_label": "Continue Nf1 blindly dropping the d4 pawn",
                    "uk_label": "Механічно зіграти Nf1, віддаючи пішака d4",
                    "en_exp": "Nf1?? Nxd4 drops the central d4 pawn immediately!",
                    "uk_exp": "Nf1?? Nxd4 миттєво віддає центрального пішака d4!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 4,
            "fen": "rnbq1rk1/p4ppp/1p3n2/2pp4/3P4/P1PBPN2/5PPP/R1BQ1RK1 b - - 0 10",
            "rating": 1460,
            "tags": ["nimzo_space", "bishop_pair", "cramping"],
            "en_prompt": (
                "Nimzo-Indian. White owns the bishop pair and central pawn mass. Choose "
                "Black's thematic plan."
            ),
            "uk_prompt": (
                "Захист Німцовича. У білих пара слонів і сильний центр. Оберіть тематичний "
                "план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Trade off White's dangerous d3 bishop via ...Ba6 before White launches "
                "e4-e5!"
            ),
            "uk_hint": (
                "Розміняйте небезпечного слона d3 ходом ...Ba6, перш ніж білі проведуть "
                "e4!"
            ),
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["e4", "c4", "a6", "d3"],
            "safety_ucis": ["c8a6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c8a6",
                    "refutation_uci": [],
                    "en_label": (
                        "Offer a bishop trade with ...Ba6! neutralizing White's prized "
                        "light-squared bishop"
                    ),
                    "uk_label": (
                        "Запропонувати розмін ...Ba6!, нейтралізуючи головного "
                        "білопольного слона білих"
                    ),
                    "en_exp": (
                        "...Ba6 strips away White's bishop pair and eases Black's kingside "
                        "defense."
                    ),
                    "uk_exp": (
                        "...Ba6 позбавляє білих пари слонів і знімає загрози королю "
                        "чорних."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c8b7",
                    "refutation_uci": ["f3e5"],
                    "en_label": (
                        "Put the bishop passively on ...Bb7 allowing White's Ne5 and f4-e4 "
                        "steamroller"
                    ),
                    "uk_label": (
                        "Поставити слона пасивно на ...Bb7, допускаючи Ne5 та атаку білих"
                    ),
                    "en_exp": (
                        "Leaving White's d3 bishop alive lets White build an unstoppable "
                        "kingside attack."
                    ),
                    "uk_exp": (
                        "Залишаючи слона d3 в живих, чорні потрапляють під потужну атаку "
                        "білих."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c5c4",
                    "refutation_uci": ["d3c2"],
                    "en_label": (
                        "Push ...c4 relieving central tension so White expands with e4 "
                        "freely"
                    ),
                    "uk_label": "Штовхнути ...c4, дозволяючи білим безперешкодно провести e4",
                    "en_exp": (
                        "...c4 Bc2 hands White a free hand to launch e4 and kingside play."
                    ),
                    "uk_exp": "...c4 Bc2 дає білим вільний центр для наступу e4.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 5,
            "fen": "r2qkb1r/pp1n1ppp/2n1p3/2p1Pb2/2NP4/5N2/PP2BPPP/R1BQ1RK1 w kq - 1 10",
            "rating": 1470,
            "tags": ["caro_space", "lead_in_development", "outpost"],
            "en_prompt": (
                "Caro-Kann Advance opened up. White is castled with a strong c4 knight and "
                "e5 space while Black is uncastled."
            ),
            "uk_prompt": (
                "Розкритий Каро-Канн. Білі рокіровані з конем c4 і простором e5, чорні ще "
                "ні. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Keep pieces active and seize open lines against Black's uncastled "
                "king—avoid retreating!"
            ),
            "uk_hint": "Розвивайте фігури з темпом і тисніть на нерокірованого короля чорних!",
            "imbalances": ["space", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["d6", "d4", "c4", "e5"],
            "safety_ucis": ["c1g5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1g5",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop with tempo via Bg5! (or Be3/dxc5) keeping Black's "
                        "uncastled king under fire"
                    ),
                    "uk_label": (
                        "Розвинути слона з темпом Bg5!, тиснучи на ферзя й нерокірованого "
                        "короля"
                    ),
                    "en_exp": (
                        "Bg5 hits Black's queen, eyes d8/d6, and accelerates White's "
                        "central initiative."
                    ),
                    "uk_exp": (
                        "Bg5 атакує ферзя з темпом і не дає чорним спокійно завершити "
                        "розвиток."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["f8c5"],
                    "en_label": "Trade dxc5 helping Black's f8 bishop develop cleanly on c5",
                    "uk_label": (
                        "Побити dxc5, допомагаючи чорному слону f8 вийти на c5 із темпом"
                    ),
                    "en_exp": (
                        "dxc5 Bxc5 lets Black catch up in development immediately and "
                        "prepare ...O-O."
                    ),
                    "uk_exp": (
                        "dxc5 Bxc5 дозволяє чорним швидко завершити розвиток і "
                        "рокіруватися."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c4d6",
                    "refutation_uci": ["f8d6"],
                    "en_label": (
                        "Jump Nd6+ prematurely trading off White's active knight for "
                        "Black's undeveloped bishop"
                    ),
                    "uk_label": (
                        "Одразу стрибнути Nd6+, міняючи активного коня на нерозвиненого "
                        "слона"
                    ),
                    "en_exp": (
                        "Bg5 first develops another piece with tempo instead of helping "
                        "Black develop."
                    ),
                    "uk_exp": (
                        "Спершу Bg5 вводить нову фігуру з темпом, не полегшуючи гру "
                        "чорним."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 6,
            "fen": "r2q1rk1/pb1nbppp/1p3n2/2pp4/3P1B2/2NBPN1P/PP3PP1/R2Q1RK1 w - - 0 11",
            "rating": 1460,
            "tags": ["qgd_space", "hanging_pawns", "restraining"],
            "en_prompt": (
                "QGD Tartakower. Black pushed ...c5 to grab central space. Pick White's "
                "constructive reply."
            ),
            "uk_prompt": (
                "Ферзевий гамбіт. Чорні зіграли ...c5 для боротьби за простір. Оберіть "
                "план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Keep central tension while deploying your rooks to c1/e1 rather than "
                "helping Black capture cleanly."
            ),
            "uk_hint": "Збережіть напругу в центрі й підключіть тури по лініях c та e.",
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["c5", "d5", "e5", "c1"],
            "safety_ucis": ["d1e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop Qe2 (preparing Rfd1 and Ba6/Rad1) keeping Black's hanging "
                        "pawns under tension"
                    ),
                    "uk_label": (
                        "Зіграти Qe2 (готуючи Rfd1 і Ba6), тримаючи висячі пішаки чорних у "
                        "напрузі"
                    ),
                    "en_exp": (
                        "Qe2 connects rooks, prepares Ba6 to eliminate the b7 bishop, and "
                        "avoids premature release."
                    ),
                    "uk_exp": (
                        "Qe2 з'єднує тури й готує Ba6 для нейтралізації сильного слона b7."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3b5",
                    "refutation_uci": ["a7a6"],
                    "en_label": "Jump Nb5 hunting c7 prematurely before connecting rooks",
                    "uk_label": "Передчасно стрибнути Nb5 на c7 без підтримки тур",
                    "en_exp": (
                        "Nb5 a6 Nc3 c4! lets Black gain huge queenside space with tempo."
                    ),
                    "uk_exp": (
                        "Nb5 a6 дозволяє чорним захопити простір на ферзевому фланзі з "
                        "темпом."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["d7c5"],
                    "en_label": (
                        "Capture dxc5 immediately letting Black's d7 knight hop into c5 "
                        "with tempo"
                    ),
                    "uk_label": "Одразу побити dxc5, впускаючи коня d7 на c5 із темпом",
                    "en_exp": (
                        "dxc5 Nxc5 activates Black's knight against d3 and frees Black's "
                        "entire camp."
                    ),
                    "uk_exp": (
                        "dxc5 Nxc5 активізує коня чорних проти слона d3 і звільняє всю "
                        "позицію."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 7,
            "fen": "r2q1rk1/ppp1b1pp/1nn1bp2/4p3/8/2NPBNP1/PP2PPBP/2RQ1RK1 w - - 0 11",
            "rating": 1470,
            "tags": ["english_reversed_dragon", "space", "outpost"],
            "en_prompt": (
                "English Reversed Dragon. Black built a solid ...e5/...f6 shell; White "
                "eyes the c5 square."
            ),
            "uk_prompt": (
                "Англійський початок. Чорні зміцнили центр ходом ...f6; білі дивляться на "
                "c5. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Use the c5 outpost with Ne4-c5 to cramp Black's queenside and pressure "
                "b7!"
            ),
            "uk_hint": (
                "Переведіть коня Ne4-c5, щоб тиснути на ферзевий фланг чорних і пішак b7!"
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["c5", "e4", "d5", "c4"],
            "safety_ucis": ["c3e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c3e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Head for the c5 outpost via Ne4! pressuring Black's queenside and "
                        "e6 bishop"
                    ),
                    "uk_label": (
                        "Направити коня на форпост c5 ходом Ne4!, тиснучи на фланг і слона "
                        "e6"
                    ),
                    "en_exp": (
                        "Ne4-c5 clamps down on Black's queenside and maximizes White's g2 "
                        "bishop and c1 rook."
                    ),
                    "uk_exp": (
                        "Ne4-c5 затискає ферзевий фланг чорних і посилює слона g2 та туру "
                        "c1."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d3d4",
                    "refutation_uci": ["e5d4"],
                    "en_label": (
                        "Push d4 prematurely letting Black liquidate central tension "
                        "easily"
                    ),
                    "uk_label": "Передчасно зіграти d4, спрощуючи гру на користь чорних",
                    "en_exp": (
                        "d4 exd4 Nxd4 Nxd4 Bxd4 c6 leaves Black completely comfortable."
                    ),
                    "uk_exp": (
                        "d4 exd4 спрощує боротьбу й дозволяє чорним легко зрівняти "
                        "позицію."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e3b6",
                    "refutation_uci": ["a7b6"],
                    "en_label": (
                        "Trade Bxb6 giving up White's dark-squared bishop and opening "
                        "Black's a-file"
                    ),
                    "uk_label": (
                        "Побити Bxb6, віддаючи чорнопольного слона й відкриваючи чорним "
                        "лінію a"
                    ),
                    "en_exp": (
                        "Bxb6 axb6 hands Black the bishop pair and an open a-file straight "
                        "at a2!"
                    ),
                    "uk_exp": "Bxb6 axb6 дарує чорним два слони й відкриту лінію a проти a2!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 8,
            "fen": "r1b1k2r/ppq3pp/2nbpn2/3p4/3P4/3B1N2/PP2NPPP/R1BQ1RK1 w kq - 4 12",
            "rating": 1470,
            "tags": ["french_tarrasch_space", "e5_control", "piece_activity"],
            "en_prompt": (
                "French Tarrasch. Black has a backward e6 pawn but active pieces aiming at "
                "h2 and e5. White to move."
            ),
            "uk_prompt": (
                "Французький Тарраш. У чорних відсталий e6, але активні фігури проти h2. "
                "Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your last minor piece actively (Bf4 or Bg5) to control e5 and "
                "blunt Black's d6 bishop."
            ),
            "uk_hint": (
                "Активно розвиньте слона c1 (Bf4 або Bg5) для контролю e5 і нейтралізації "
                "слона d6."
            ),
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["e5", "e6", "f4", "c1"],
            "safety_ucis": ["c1f4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1f4",
                    "refutation_uci": [],
                    "en_label": (
                        "Trade off Black's attacking d6 bishop with Bf4! leaving Black "
                        "with a weak e6 pawn and bad c8 bishop"
                    ),
                    "uk_label": (
                        "Розміняти небезпечного слона d6 ходом Bf4!, залишаючи чорним "
                        "слабкий e6 і поганого c8"
                    ),
                    "en_exp": (
                        "Bf4 swaps Black's best piece while cementing White's grip on the "
                        "e5 outpost."
                    ),
                    "uk_exp": (
                        "Bf4 усуває найкращу фігуру чорних і закріплює контроль білих над "
                        "e5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f3g5",
                    "refutation_uci": ["d6h2"],
                    "en_label": "Jump Ng5 hunting e6 while leaving the h2 pawn undefended",
                    "uk_label": "Стрибнути Ng5 на e6, кинувши пішака h2 без захисту",
                    "en_exp": "Ng5?? Bxh2+ Kh1 drops the h2 pawn with check!",
                    "uk_exp": "Ng5?? Bxh2+ втрачає пішака h2 із шахом!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["e8g8"],
                    "en_label": (
                        "Play a slow move a3 letting Black castle and seize e5 with ...e5"
                    ),
                    "uk_label": (
                        "Повільно зіграти a3, даючи чорним рокіруватися й провести ...e5"
                    ),
                    "en_exp": (
                        "Allowing Black to castle and push ...e5 eliminates their only "
                        "structural weakness!"
                    ),
                    "uk_exp": (
                        "Повільна гра дозволяє чорним провести ...e5 і позбутися єдиної "
                        "слабкості!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 9,
            "fen": (
                "r1bq1rk1/1p1n1pbp/p2p1np1/2pP4/P3P3/2NB1N1P/1P3PP1/R1BQ1RK1 b - - 2 11"
            ),
            "rating": 1480,
            "tags": ["benoni_h3", "space_clamp", "central_plan"],
            "en_prompt": (
                "Modern Benoni. White stopped ...b5 with a4 and prevented ...Bg4 with h3. "
                "Choose Black's active plan."
            ),
            "uk_prompt": (
                "Модерн-Беноні. Білі зупинили ...b5 ходом a4. Як чорним знайти активну "
                "контргру?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Use the e-file and c4/e5 squares with ...Re8 or ...Qc7 to fight White's "
                "central space."
            ),
            "uk_hint": "Використайте вертикаль e ходом ...Re8, створюючи тиск на центр білих.",
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["c4", "e5", "b5", "d6"],
            "safety_ucis": ["f8e8"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f8e8",
                    "refutation_uci": [],
                    "en_label": (
                        "Claim the semi-open e-file with ...Re8! pressuring e4 and "
                        "preparing ...Ne5 or ...c4"
                    ),
                    "uk_label": (
                        "Зайняти лінію e ходом ...Re8!, тиснучи на e4 і готуючи ...Ne5 або "
                        "...c4"
                    ),
                    "en_exp": (
                        "...Re8 targets e4 immediately and opens f8 for Black's minor "
                        "pieces if needed."
                    ),
                    "uk_exp": (
                        "...Re8 створює тиск на e4 і готує динамічну контргру в центрі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b7b5",
                    "refutation_uci": ["a4b5"],
                    "en_label": (
                        "Force ...b5 prematurely dropping a pawn when White controls b5 "
                        "twice"
                    ),
                    "uk_label": "Передчасно штовхнути ...b5, втрачаючи пішака",
                    "en_exp": (
                        "...b5 axb5 simply drops material because White's a4 pawn and c3 "
                        "knight guard b5."
                    ),
                    "uk_exp": (
                        "...b5 axb5 просто віддає пішака через подвійний контроль білих "
                        "над b5."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6h5",
                    "refutation_uci": ["g2g4"],
                    "en_label": (
                        "Park the knight on ...Nh5 allowing White to kick it away with g4"
                    ),
                    "uk_label": "Відвести коня на ...Nh5 під темповий накат g4",
                    "en_exp": (
                        "...Nh5 g4! Nhf6 Bf4 gains massive space for White while pushing "
                        "Black back."
                    ),
                    "uk_exp": (
                        "...Nh5 g4! відкидає чорного коня й дарує білим простір із темпом."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 10,
            "fen": "r2q1rk1/1p1nbppp/p2pbn2/4p3/4P1P1/1NN1BP2/PPPQ3P/2KR1B1R b - - 0 11",
            "rating": 1480,
            "tags": ["najdorf_space_race", "opposite_wings", "counterplay"],
            "en_prompt": (
                "Najdorf English Attack! White launched g4 to grab kingside space. Pick "
                "Black's principled counter."
            ),
            "uk_prompt": (
                "Найдорф! Білі штовхнули g4 для атаки на короля. Оберіть принципову "
                "контргру чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Never sit passively against a flank storm—seize queenside space with "
                "...b5!"
            ),
            "uk_hint": (
                "Не сидіть пасивно проти штурму g4 — захоплюйте простір на ферзевому "
                "фланзі ходом ...b5!"
            ),
            "imbalances": ["space", "initiative"],
            "favored_side": "equal",
            "key_squares": ["c4", "d5", "b5", "g5"],
            "safety_ucis": ["b7b5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b7b5",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter-expand immediately with ...b5! threatening ...b4 and "
                        "...Nb6-c4 counterplay"
                    ),
                    "uk_label": (
                        "Негайно контратакувати ходом ...b5!, готуючи ...b4 та ...Nb6-c4"
                    ),
                    "en_exp": (
                        "...b5 grabs queenside space at top speed, matching White's "
                        "kingside pawn storm."
                    ),
                    "uk_exp": (
                        "...b5 блискавично захоплює ферзевий фланг у відповідь на штурм "
                        "g4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h7h6",
                    "refutation_uci": ["h2h4"],
                    "en_label": "Play ...h6 giving White a ready-made target for g5!",
                    "uk_label": (
                        "Зіграти ...h6, створюючи білим ідеальну зачіпку для прориву g5!"
                    ),
                    "en_exp": (
                        "...h6 hands White a hook on g5 that opens the kingside twice as "
                        "fast."
                    ),
                    "uk_exp": (
                        "...h6 дарує білим мішень на h6 для швидкого розкриття короля "
                        "ходом g5."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d6d5",
                    "refutation_uci": ["e4d5"],
                    "en_label": "Push ...d5 sacrificing the central pawn prematurely",
                    "uk_label": "Передчасно зіграти ...d5, віддаючи центрального пішака",
                    "en_exp": (
                        "...d5 exd5 Nxd5 Nxd5 simply loses material to White's heavy "
                        "control of d5."
                    ),
                    "uk_exp": (
                        "...d5 exd5 просто втрачає матеріал через контроль білих по лінії "
                        "d."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 11,
            "fen": (
                "r2qk2r/pb1n1pp1/2pbpn1p/1p6/3P2P1/2NBPN2/PPQ2P1P/R1B1K1R1 w Qkq - 2 11"
            ),
            "rating": 1490,
            "tags": ["semi_slav_shabalov", "space", "central_counter"],
            "en_prompt": (
                "Shabalov-Shirov Gambit! White expanded g4 on the kingside; Black took "
                "queenside space. White to move."
            ),
            "uk_prompt": (
                "Атака Шабалова-Широва! Білі розширилися ходом g4, чорні — ...b5. Оберіть "
                "хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Open central and kingside lines with Ne4 or e4 before Black untangles "
                "with ...c5!"
            ),
            "uk_hint": (
                "Активізуйте центр ходом Ne4 або e4, не даючи чорним спокійно провести "
                "...c5!"
            ),
            "imbalances": ["space", "initiative"],
            "favored_side": "equal",
            "key_squares": ["g5", "e4", "c5", "b7"],
            "safety_ucis": ["c3e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c3e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Jump Ne4! challenging Black's strong d6 bishop and opening the "
                        "long diagonal/center"
                    ),
                    "uk_label": (
                        "Стрибнути Ne4!, оскаржуючи слона d6 і перехоплюючи контроль над "
                        "центром"
                    ),
                    "en_exp": (
                        "Ne4 attacks d6, clears c3, and keeps dynamic initiative on both "
                        "center and kingside."
                    ),
                    "uk_exp": "Ne4 атакує слона d6 і зберігає потужну ініціативу в центрі.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g4g5",
                    "refutation_uci": ["h6g5"],
                    "en_label": "Push g5 immediately leaving the h2 pawn hanging after ...hxg5",
                    "uk_label": "Штовхнути g5 одразу, віддаючи пішака h2 після ...hxg5",
                    "en_exp": (
                        "g5 hxg5 Rxg5 lets Black strike ...c5 with a raging attack down "
                        "the h1-a8 diagonal."
                    ),
                    "uk_exp": (
                        "g5 hxg5 дозволяє чорним контрудар ...c5 із сильним тиском на "
                        "білого короля."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a1b1",
                    "refutation_uci": ["c6c5"],
                    "en_label": (
                        "Play passively with Rb1 letting Black smash the center with "
                        "...c5!"
                    ),
                    "uk_label": (
                        "Пасивно зіграти Rb1, дозволяючи чорним розбити центр ходом ...c5!"
                    ),
                    "en_exp": (
                        "Rb1 wastes a crucial tempo and hands Black free counterplay via "
                        "...c5!"
                    ),
                    "uk_exp": "Rb1 марнує темп і віддає чорним вільну контргру ходом ...c5!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_1",
            "idx": 12,
            "fen": "r2q1rk1/ppp2ppp/1bn5/1B1pP3/3Pn1b1/2N1BN2/PP3PPP/R2QK2R w KQ - 5 11",
            "rating": 1470,
            "tags": ["italian_classical", "space", "pin_defense"],
            "en_prompt": (
                "Classical Italian center! White has the e5 wedge while Black's e4 knight "
                "and g4 pin create pressure."
            ),
            "uk_prompt": (
                "Класична італійська! У білих клин e5, у чорних активний кінь e4 і зв'язка "
                "g4. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Castle or reinforce f3/d4 solidly so ...f6 does not shatter your center."
            ),
            "uk_hint": (
                "Надійно захистіть зв'язку ходом h3 або рокіруванням, зберігаючи міцний "
                "центр."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["e4", "c3", "f6", "c5"],
            "safety_ucis": ["h2h3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h2h3",
                    "refutation_uci": [],
                    "en_label": (
                        "Ask the g4 bishop the question with h3! (preparing O-O and Rc1) "
                        "without weakening d4"
                    ),
                    "uk_label": (
                        "Поставити питання слону ходом h3! (готуючи O-O і Rc1), зберігаючи "
                        "міцність d4"
                    ),
                    "en_exp": (
                        "h3 forces Black to clarify ...Bh5 or ...Bxf3, keeping White's "
                        "central space intact."
                    ),
                    "uk_exp": (
                        "h3 змушує слона визначитися й зберігає контроль білих у центрі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3e4",
                    "refutation_uci": ["d5e4"],
                    "en_label": "Capture Nxe4 overlooking the pin on the f3 knight!",
                    "uk_label": "Побити Nxe4, забувши про зв'язку коня на f3!",
                    "en_exp": (
                        "Nxe4?? dxe4! attacks the pinned f3 knight and wins a full piece!"
                    ),
                    "uk_exp": "Nxe4?? dxe4! атакує зв'язаного коня f3 і виграє чисту фігуру!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b5c6",
                    "refutation_uci": ["b7c6"],
                    "en_label": (
                        "Surrender the bishop pair with Bxc6 strengthening Black's center "
                        "and open b-file"
                    ),
                    "uk_label": (
                        "Віддати слона Bxc6, зміцнюючи центр чорних і відкриваючи їм лінію "
                        "b"
                    ),
                    "en_exp": (
                        "Bxc6 bxc6 repairs Black's center and hands them the bishop pair "
                        "for free."
                    ),
                    "uk_exp": "Bxc6 bxc6 підсилює центр чорних і дарує їм пару слонів.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_2",
            "idx": 1,
            "fen": "r1b1rnk1/pp2qppp/2p5/3p4/3Pn3/2NBPN1P/PPQ2PP1/R4RK1 w - - 0 13",
            "rating": 1470,
            "tags": ["iqp_transformation", "pawn_structure", "minor_trades"],
            "en_prompt": (
                "Carlsbad-to-IQP tension! Black planted ...Ne4. Should White trade on e4 "
                "or keep tension?"
            ),
            "uk_prompt": (
                "Напруга навколо e4! Чорні поставили коня ...Ne4. Мінятися на e4 чи "
                "зберігати тиск?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Capturing Bxe4 dxe4 saddles Black with a weak e4 pawn or lets White use "
                "c5/d5—check carefully!"
            ),
            "uk_hint": (
                "Перевірте: після Bxe4 dxe4 білі можуть активно контратакувати пішака e4 "
                "конем Nd2!"
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["e4", "c5", "e5", "b4"],
            "safety_ucis": ["d3e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d3e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Capture Bxe4 dxe4 Nd2! attacking the overextended e4 pawn and "
                        "targeting Black's center"
                    ),
                    "uk_label": (
                        "Побити Bxe4 dxe4 Nd2!, атакуючи ослабленого пішака e4 і тиснучи "
                        "на центр"
                    ),
                    "en_exp": (
                        "Bxe4 dxe4 Nd2 hits e4 and forces Black to defend passively with "
                        "...f5."
                    ),
                    "uk_exp": "Bxe4 dxe4 Nd2 створює прямий тиск на ізольованого пішака e4.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["e4c3"],
                    "en_label": "Jump Ne5 ignoring Black's ...Nxc3 bxc3",
                    "uk_label": "Стрибнути Ne5, дозволяючи ...Nxc3 bxc3",
                    "en_exp": (
                        "Ne5 Nxc3 bxc3 lets Black strike ...f6 and chase the e5 knight "
                        "comfortably."
                    ),
                    "uk_exp": "Ne5 Nxc3 дозволяє чорним легко відігнати коня ходом ...f6.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3e4",
                    "refutation_uci": ["d5e4"],
                    "en_label": (
                        "Capture with the knight Nxe4 walking into a pawn fork on d3 and "
                        "f3!"
                    ),
                    "uk_label": "Побити конем Nxe4 просто під пішакову вилку ...dxe4!",
                    "en_exp": (
                        "Nxe4?? dxe4! forks White's d3 bishop and f3 knight, winning a "
                        "full piece!"
                    ),
                    "uk_exp": "Nxe4?? dxe4! ставить пішакову вилку на слона d3 та коня f3!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_2",
            "idx": 2,
            "fen": "r1bq1rk1/pp2bppp/2n1p3/3n4/3P4/2NB1N2/PP3PPP/R1BQR1K1 b - - 5 10",
            "rating": 1480,
            "tags": ["panov_iqp", "playing_against_iqp", "blockade"],
            "en_prompt": (
                "Panov-Botvinnik IQP! White has a dynamic d4 IQP aimed at kingside attack. "
                "Choose Black's anti-IQP plan."
            ),
            "uk_prompt": (
                "Атака Панова (ІФП)! Білі мають динамічний пішак d4. Оберіть класичний "
                "план чорних проти ІФП."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Against an IQP, keep d5 firmly blockaded, develop smoothly (...Bf6 or "
                "...Nf6), and welcome trades!"
            ),
            "uk_hint": (
                "Проти ІФП надійно блокуйте d5, спокійно розвивайтеся (...Bf6) і вітайте "
                "розміни!"
            ),
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "equal",
            "key_squares": ["d5", "e5", "h7", "d4"],
            "safety_ucis": ["e7f6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e7f6",
                    "refutation_uci": [],
                    "en_label": (
                        "Reinforce the d5 blockade and pressure d4 with ...Bf6! (preparing "
                        "...Nce7 and ...b6)"
                    ),
                    "uk_label": (
                        "Посилити блокаду d5 і тиск на d4 ходом ...Bf6! (готуючи ...Nce7 і "
                        "...b6)"
                    ),
                    "en_exp": (
                        "...Bf6 directly attacks d4, prevents d4-d5 breaks, and sets up a "
                        "rock-solid anti-IQP setup."
                    ),
                    "uk_exp": (
                        "...Bf6 тисне на ізольований d4, зупиняє прорив d5 і цементує "
                        "оборону."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d5b4",
                    "refutation_uci": ["d3b1"],
                    "en_label": (
                        "Abandon the d5 blockade with ...Ndb4 allowing White to launch a3 "
                        "and d5"
                    ),
                    "uk_label": "Покинути блокаду d5 ходом ...Ndb4, дозволяючи прорив d5",
                    "en_exp": (
                        "Leaving d5 unguarded invites Bb1 and d4-d5, unleashing White's "
                        "pieces!"
                    ),
                    "uk_exp": (
                        "Залишення d5 дозволяє білим зіграти Bb1 і провести нищівний "
                        "прорив d5!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d5c3",
                    "refutation_uci": ["b2c3"],
                    "en_label": (
                        "Trade ...Nxc3 bxc3 repairing White's isolated pawn into a strong "
                        "hanging center!"
                    ),
                    "uk_label": "Побити ...Nxc3 bxc3, виправляючи ізольований пішак білих!",
                    "en_exp": (
                        "...Nxc3 bxc3 gives White a formidable c3-d4 central phalanx and "
                        "open b-file!"
                    ),
                    "uk_exp": (
                        "...Nxc3 bxc3 знищує слабкість білих і створює потужний пішаковий "
                        "центр!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_2",
            "idx": 3,
            "fen": "r1bqr1k1/pp2bpp1/2n2n1p/3p4/3N4/2N1B1P1/PP2PPBP/R2Q1RK1 w - - 2 12",
            "rating": 1480,
            "tags": ["tarrasch_iqp", "playing_against_iqp", "blockade"],
            "en_prompt": (
                "Tarrasch IQP! Black has the isolated d5 pawn; White already blockades d4. "
                "Choose White's plan."
            ),
            "uk_prompt": (
                "Захист Тарраша (ІФП)! У чорних ізольований d5, білі блокують d4. Оберіть "
                "план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Strengthen the d4 blockade and pile heavy pieces onto the d5 pawn while "
                "avoiding weakening pushes."
            ),
            "uk_hint": (
                "Зміцніть блокаду d4 та готуйте тиск на ізольований пішак d5 по вертикалі "
                "d."
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d4", "d5", "c5", "g2"],
            "safety_ucis": ["a1c1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a1c1",
                    "refutation_uci": [],
                    "en_label": (
                        "Activate Rc1! pressuring the c6 knight (key defender of d5) and "
                        "preparing Na4-c5"
                    ),
                    "uk_label": (
                        "Активувати Rc1!, тиснучи на коня c6 (захисника d5) і готуючи "
                        "Na4-c5"
                    ),
                    "en_exp": (
                        "Rc1 targets c6 and prepares Qa4/Rfd1 so Black's d5 pawn comes "
                        "under crushing siege."
                    ),
                    "uk_exp": (
                        "Rc1 тисне на коня c6 і готує перевантаження захисту ізольованого "
                        "пішака d5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c6",
                    "refutation_uci": ["b7c6"],
                    "en_label": "Trade Nxc6 bxc6 repairing Black's isolated d5 pawn!",
                    "uk_label": "Побити Nxc6 bxc6, виправляючи ізольованого пішака d5 чорних!",
                    "en_exp": (
                        "Nxc6 bxc6 connects Black's c6 and d5 pawns—a classic anti-IQP "
                        "mistake!"
                    ),
                    "uk_exp": (
                        "Nxc6 bxc6 з'єднує пішаки чорних і знищує головну слабкість d5!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3d5",
                    "refutation_uci": ["f6d5"],
                    "en_label": "Grab d5 prematurely forgetting Black's knights guard it twice",
                    "uk_label": "Поспішити з Nxd5, забувши про подвійний захист d5",
                    "en_exp": "Nxd5 Nxd5 Bxd5 Qxd5 simply drops a clean minor piece!",
                    "uk_exp": "Nxd5 Nxd5 Bxd5 Qxd5 просто втрачає чисту легку фігуру!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_2",
            "idx": 4,
            "fen": "r1bq1rk1/pp2nppp/1bn5/1B1p4/8/1N3N2/PPP2PPP/R1BQR1K1 w - - 6 11",
            "rating": 1480,
            "tags": ["french_tarrasch_iqp", "blockade", "simplification"],
            "en_prompt": (
                "French Tarrasch IQP! Black has a d5 IQP; White controls d4. Select "
                "White's anti-IQP move."
            ),
            "uk_prompt": (
                "Французький Тарраш (ІФП)! У чорних ІФП на d5; білі контролюють d4. "
                "Оберіть хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your c1 bishop cleanly (Be3 or Bg5) to control d4 and trade off "
                "Black's active b6 bishop!"
            ),
            "uk_hint": (
                "Розвиньте слона c1 (Be3 або Bg5), зміцнюючи блокаду d4 і міняючи "
                "активного слона b6!"
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d4", "d5", "c5", "e3"],
            "safety_ucis": ["c1e3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1e3",
                    "refutation_uci": [],
                    "en_label": (
                        "Play Be3! challenging Black's active b6 bishop and locking down "
                        "the d4 blockade forever"
                    ),
                    "uk_label": (
                        "Зіграти Be3!, оскаржуючи активного слона b6 і цементуючи блокаду "
                        "поля d4"
                    ),
                    "en_exp": (
                        "Trading light-squared bishops leaves Black with zero kingside "
                        "attack and a chronically weak d5."
                    ),
                    "uk_exp": (
                        "Розмін білопольних слонів позбавляє чорних атаки й залишає "
                        "хронічно слабкий d5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b5c6",
                    "refutation_uci": ["b7c6"],
                    "en_label": "Capture Bxc6 bxc6 repairing Black's isolated pawn structure",
                    "uk_label": "Побити Bxc6 bxc6, зміцнюючи ізольований пішак чорних",
                    "en_exp": (
                        "Never take on c6 in an IQP when ...bxc6 reconnects Black's "
                        "center!"
                    ),
                    "uk_exp": (
                        "Ніколи не бийте на c6 в ІФП, якщо ...bxc6 з'єднує центр "
                        "суперника!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c2c4",
                    "refutation_uci": ["d5c4"],
                    "en_label": "Push c4 voluntarily liquidating Black's isolated d5 pawn",
                    "uk_label": "Зіграти c4, добровільно допомагаючи чорним позбутися ІФП d5",
                    "en_exp": (
                        "c4 dxc4 helps Black trade off their main structural weakness "
                        "cleanly!"
                    ),
                    "uk_exp": "c4 dxc4 позбавляє чорних їхньої головної статичної слабкості!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_2",
            "idx": 5,
            "fen": "rn1q1rk1/1b2bppp/p3pn2/1p6/3P4/1BN2N2/PP2QPPP/R1BR2K1 w - - 2 12",
            "rating": 1490,
            "tags": ["qga_iqp", "playing_with_iqp", "d5_break"],
            "en_prompt": (
                "QGA IQP! White plays WITH the d4 IQP. Notice Black's b7 bishop and e7 "
                "bishop. Find White's dynamic plan!"
            ),
            "uk_prompt": (
                "ІФП із прийнятого ферзевого! Білі грають З ІФП d4. Знайдіть активний "
                "динамічний план білих!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "With an IQP, keep pieces on the board, pin f6 with Bg5, or prepare the "
                "liberating d4-d5 thrust!"
            ),
            "uk_hint": (
                "Граючи з ІФП, тримайте фігури на дошці: зв'яжіть f6 ходом Bg5 і готуйте "
                "прорив d4-d5!"
            ),
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "equal",
            "key_squares": ["d5", "e5", "g5", "d4"],
            "safety_ucis": ["c1g5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1g5",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop actively with Bg5! (preparing d5 or Ne5) keeping maximum "
                        "attacking energy"
                    ),
                    "uk_label": (
                        "Активно розвинути Bg5! (готуючи d5 або Ne5) із максимальним "
                        "динамічним тиском"
                    ),
                    "en_exp": (
                        "Bg5 develops the final minor piece, pressures f6/d5, and prepares "
                        "Rac1 + d5!"
                    ),
                    "uk_exp": (
                        "Bg5 вводить останню фігуру, зв'язує захисника d5 і готує прорив "
                        "d4-d5!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4d5",
                    "refutation_uci": ["e6d5"],
                    "en_label": (
                        "Push d5 immediately without enough piece support behind the break"
                    ),
                    "uk_label": "Поспішити з d5 ще до виходу слона c1",
                    "en_exp": (
                        "Premature d5 exd5 drops a pawn or lets Black trade down "
                        "comfortably."
                    ),
                    "uk_exp": (
                        "Передчасне d5 exd5 віддає пішака без достатньої тактичної "
                        "підтримки."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["b8c6"],
                    "en_label": (
                        "Jump Ne5 before developing the c1 bishop allowing Black to "
                        "challenge cleanly"
                    ),
                    "uk_label": "Стрибнути Ne5 до розвитку слона c1",
                    "en_exp": (
                        "Bg5 first develops a new piece and weakens Black's control of d5 "
                        "simultaneously."
                    ),
                    "uk_exp": (
                        "Спершу Bg5 виводить нову фігуру й послаблює контроль чорних над "
                        "полем d5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_2",
            "idx": 6,
            "fen": "r1bq1rk1/p3bppp/1pn1pn2/8/3P4/P1N2N2/1PB2PPP/R1BQR1K1 b - - 1 12",
            "rating": 1490,
            "tags": ["iqp_battery", "playing_with_iqp", "kingside_attack"],
            "en_prompt": (
                "Classic IQP attacking setup! White tucked Bc2 to build the Qd3 battery "
                "against h7. Choose White's plan later—Black to move!"
            ),
            "uk_prompt": (
                "Класична атака в ІФП! Білі відвели Bc2 для батареї Qd3 на h7. Як чорним "
                "нейтралізувати атаку?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black must develop ...Bb7 to control d5 and e4, ready to meet Qd3 with "
                "...g6 or ...Rc8!"
            ),
            "uk_hint": "Розвиньте слона ...Bb7, беручи під контроль поля d5 і e4!",
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "w",
            "key_squares": ["h7", "d3", "e5", "d5"],
            "safety_ucis": ["c8b7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c8b7",
                    "refutation_uci": [],
                    "en_label": (
                        "Fianchetto ...Bb7! controlling d5/e4 and preparing ...Rc8 and "
                        "...g6 against the Qd3 battery"
                    ),
                    "uk_label": (
                        "Фіанкетувати ...Bb7!, контролюючи d5/e4 та готуючи ...Rc8 проти "
                        "батареї Qd3"
                    ),
                    "en_exp": (
                        "...Bb7 completes development, eyes the d5 blockade, and defends "
                        "the kingside indirectly."
                    ),
                    "uk_exp": (
                        "...Bb7 завершує розвиток, зміцнює блокаду d5 і готує контргру по "
                        "лінії c."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h7h6",
                    "refutation_uci": ["d1d3"],
                    "en_label": (
                        "Weaken the kingside with ...h6 inviting Qd3 and Bxh6 sacrifices"
                    ),
                    "uk_label": (
                        "Послабити короля ходом ...h6, створюючи зачіпку для жертви Bxh6"
                    ),
                    "en_exp": (
                        "...h6 gives White an immediate tactical target on h6 after Qd3 "
                        "and Ne5!"
                    ),
                    "uk_exp": "...h6 дарує білим мішень на h6 для атаки Qd3 + Ne5!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6d5",
                    "refutation_uci": ["d1d3"],
                    "en_label": (
                        "Move the f6 knight off kingside defense right into Qd3 attacking "
                        "h7!"
                    ),
                    "uk_label": "Прибрати захисника f6 просто під атаку Qd3 на h7!",
                    "en_exp": (
                        "With f6 vacated, Qd3 threatens Qxh7# immediately and forces ...g6 "
                        "weakening dark squares!"
                    ),
                    "uk_exp": (
                        "Без коня f6 хід Qd3 одразу загрожує матом на h7 і вимушує "
                        "ослаблення ...g6!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_2",
            "idx": 7,
            "fen": "r1b2rk1/pp2bppp/2nqpn2/8/3P4/2N1BN2/PP2BPPP/R2Q1RK1 w - - 5 11",
            "rating": 1480,
            "tags": ["alapin_iqp", "playing_with_iqp", "piece_activity"],
            "en_prompt": (
                "Alapin Sicilian IQP! Black's queen sits on d6; White wants active piece "
                "play. Pick White's best move."
            ),
            "uk_prompt": (
                "Сицилійський Алапін (ІФП)! Ферзь чорних на d6. Оберіть найактивніший хід "
                "білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your rooks cleanly (Rc1) and eye Nb5 or d5 breaks while keeping "
                "pieces active."
            ),
            "uk_hint": "Активуйте туру на c1 і готуйте Nb5 або центральний тиск.",
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["d5", "b4", "e5", "c1"],
            "safety_ucis": ["a1c1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a1c1",
                    "refutation_uci": [],
                    "en_label": (
                        "Claim the open c-file with Rc1! eyeing Nb5 and preparing active "
                        "piece coordination"
                    ),
                    "uk_label": (
                        "Зайняти відкриту вертикаль c ходом Rc1!, готуючи Nb5 і активну "
                        "гру фігур"
                    ),
                    "en_exp": (
                        "Rc1 places the rook on the open file and prepares Nb5 or a3/Qd2 "
                        "cleanly."
                    ),
                    "uk_exp": (
                        "Rc1 ставить туру на відкриту лінію та створює загрозу вторгнення "
                        "Nb5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3b5",
                    "refutation_uci": ["d6d8"],
                    "en_label": "Jump Nb5 prematurely before connecting rooks",
                    "uk_label": "Передчасно стрибнути Nb5 до активації тур",
                    "en_exp": (
                        "Nb5 Qd8 lets Black retreat safely and later kick the knight with "
                        "...a6."
                    ),
                    "uk_exp": (
                        "Nb5 Qd8 просто відганяє ферзя на надійне поле, не даючи білим "
                        "вигоди."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d4d5",
                    "refutation_uci": ["e6d5"],
                    "en_label": "Push d5 immediately dropping a central pawn",
                    "uk_label": "Штовхнути d5 одразу, втрачаючи центрального пішака",
                    "en_exp": (
                        "d5 exd5 simply drops the d-pawn for nothing because Black guards "
                        "d5 three times!"
                    ),
                    "uk_exp": (
                        "d5 exd5 просто віддає центрального пішака без жодної компенсації!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_2",
            "idx": 8,
            "fen": "r1bq1rk1/pp2bppp/2n2n2/3p4/N7/4BNP1/PP2PPBP/R2Q1RK1 b - - 3 11",
            "rating": 1500,
            "tags": ["tarrasch_na4", "playing_against_iqp", "d4_control"],
            "en_prompt": (
                "Tarrasch IQP! White drove Black's bishop back and aims for Bc5/Nd4. How "
                "should Black keep IQP counterplay?"
            ),
            "uk_prompt": (
                "Захист Тарраша! Білі націлилися на d4 та c5. Як чорним зберегти динамічну "
                "контргру з ІФП?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "With an IQP, activate your rooks and knights dynamically (...Re8 or "
                "...Ne4) before White locks d4!"
            ),
            "uk_hint": (
                "З ІФП негайно активізуйте фігури (...Re8 або ...Ne4), доки білі не "
                "зацементували d4!"
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d4", "d5", "c5", "e4"],
            "safety_ucis": ["f8e8"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f8e8",
                    "refutation_uci": [],
                    "en_label": (
                        "Activate ...Re8! (preparing ...Bg4/...Ne4) to keep dynamic piece "
                        "play alive with the IQP"
                    ),
                    "uk_label": (
                        "Активувати ...Re8! (готуючи ...Bg4 і ...Ne4), підтримуючи "
                        "динаміку ІФП"
                    ),
                    "en_exp": (
                        "...Re8 brings the rook to the open e-file and prepares active "
                        "piece pressure against e2/d4."
                    ),
                    "uk_exp": (
                        "...Re8 виводить туру на відкриту вертикаль e для активної "
                        "фігурної гри."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d5d4",
                    "refutation_uci": ["f3d4"],
                    "en_label": "Sacrifice the IQP immediately with ...d4",
                    "uk_label": "Одразу віддати пішака ходом ...d4",
                    "en_exp": "...d4 Nxd4 Nxd4 Qxd4 simply drops a clean central pawn!",
                    "uk_exp": "...d4 Nxd4 Nxd4 Qxd4 просто втрачає центрального пішака!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["a1c1"],
                    "en_label": "Weaken the c6 knight and dark squares with ...b6",
                    "uk_label": "Послабити коня c6 і чорні поля ходом ...b6",
                    "en_exp": (
                        "...b6 Rc1 Bb7 Nd4 exposes Black's queenside to devastating c-file "
                        "pressure!"
                    ),
                    "uk_exp": "...b6 Rc1 відкриває коня c6 під нищівний тиск по лінії c!",
                },
            ],
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_2",
            "idx": 9,
            "fen": "r2q1rk1/pb2bp1p/1pn1pnp1/8/3P4/P1NQ1N2/1PB2PPP/R1B1R1K1 w - - 0 14",
            "rating": 1490,
            "tags": ["iqp_with", "kingside_attack", "sparring"],
            "en_prompt": (
                "Playing WITH IQP (White): Keep pieces on the board, use the e5 outpost "
                "and kingside attack to outplay Stockfish!"
            ),
            "uk_prompt": (
                "Гра З ІФП (білі): уникайте зайвих розмінів, використайте форпост e5 і "
                "атаку на короля!"
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_2",
            "idx": 10,
            "fen": "r2q1rk1/1b2bppp/p1n1pn2/1p4B1/3P4/1BN2N2/PP2QPPP/2RR2K1 b - - 5 13",
            "rating": 1500,
            "tags": ["iqp_with", "d5_break", "sparring"],
            "en_prompt": (
                "Playing WITH IQP (White): Use your dynamic piece activity and prepare a "
                "timely d4-d5 thrust to win cleanly!"
            ),
            "uk_prompt": (
                "Гра З ІФП (білі): реалізуйте активність фігур і своєчасний прорив d4-d5 "
                "без зівків!"
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_2",
            "idx": 11,
            "fen": "r1bqrbk1/pp3pp1/2n2n1p/3p4/3N4/2N1B1P1/PP2PPBP/2RQ1RK1 w - - 4 13",
            "rating": 1500,
            "tags": ["iqp_against", "blockade", "sparring"],
            "en_prompt": (
                "Playing AGAINST IQP (White): Maintain the iron d4 blockade, trade minor "
                "pieces, and harvest Black's d5 pawn!"
            ),
            "uk_prompt": (
                "Гра ПРОТИ ІФП (білі): утримайте блокаду d4, розміняйте легкі фігури й "
                "виграйте слабкий d5!"
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_2",
            "idx": 12,
            "fen": "r1bq1rk1/pp2nppp/4pb2/3n4/3PB3/2N2N2/PP3PPP/R1BQR1K1 w - - 8 12",
            "rating": 1500,
            "tags": ["iqp_against", "blockade_black", "sparring"],
            "en_prompt": (
                "Playing AGAINST IQP (Black): Hold the d5 blockade, neutralize White's "
                "attack, and target d4 in the endgame!"
            ),
            "uk_prompt": (
                "Гра ПРОТИ ІФП (чорні): тримайте блокаду d5, погасіть атаку білих і "
                "заберіть d4 в ендшпілі!"
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_3",
            "idx": 1,
            "fen": "r1b1kb1r/pp3ppp/1qn1p3/3pPn2/1P1P4/P4N2/1B3PPP/RN1QKB1R b KQkq - 2 9",
            "rating": 1480,
            "tags": ["pawn_chains", "french_advance", "base_attack"],
            "en_prompt": (
                "French Advance pawn chain! White's d4 base is well-defended. How should "
                "Black continue pressuring the chain?"
            ),
            "uk_prompt": (
                "Пішаковий ланцюг у французькому захисті! База d4 захищена. Як чорним "
                "продовжити тиск?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your f8 bishop cleanly and prepare ...a5 or ...f6 to attack "
                "White's queenside/center chain."
            ),
            "uk_hint": (
                "Виведіть слона f8 й підготуйте підрив ...a5 або ...f6 проти пішакового "
                "ланцюга білих."
            ),
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "equal",
            "key_squares": ["d4", "e5", "f6", "a5"],
            "safety_ucis": ["c8d7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c8d7",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop ...Bd7 (preparing ...Be7, ...O-O, and ...a5 or ...f6) to "
                        "undermine White's chain"
                    ),
                    "uk_label": (
                        "Розвинути ...Bd7 (готуючи ...Be7, ...O-O та підрив ...a5 або "
                        "...f6) проти ланцюга білих"
                    ),
                    "en_exp": (
                        "...Bd7 connects queenside pieces and prepares a timely ...a5 "
                        "lever against White's b4 pawn."
                    ),
                    "uk_exp": (
                        "...Bd7 завершує розвиток і готує точний фланговий підрив ...a5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f7f6",
                    "refutation_uci": ["f1d3"],
                    "en_label": "Push ...f6 prematurely while f8 and e8 remain undeveloped",
                    "uk_label": (
                        "Передчасно підірвати ...f6 при нерозвиненому королівському фланзі"
                    ),
                    "en_exp": (
                        "Developing ...Bd7/...Be7 first ensures Black's king is safe "
                        "before ripping open the center."
                    ),
                    "uk_exp": (
                        "Спершу варто завершити розвиток, перш ніж розкривати лінії на "
                        "нерокірованого короля."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f5d4",
                    "refutation_uci": ["f3d4"],
                    "en_label": (
                        "Grab d4 prematurely with ...Nfxd4 overlooking White's defenders"
                    ),
                    "uk_label": "Передчасно побити ...Nfxd4, прорахувавшись у захисниках d4",
                    "en_exp": "...Nfxd4 Nxd4 Nxd4 Bxd4 drops a full knight!",
                    "uk_exp": "...Nfxd4 Nxd4 Nxd4 Bxd4 просто віддає чисту фігуру!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_3",
            "idx": 2,
            "fen": "r1bq1rk1/pppnn1bp/3p2p1/3Ppp2/2P1P3/2NN4/PP2BPPP/R1BQ1RK1 w - - 0 11",
            "rating": 1490,
            "tags": ["pawn_chains", "kid_mar_del_plata", "lever_timing"],
            "en_prompt": (
                "KID Mar del Plata! Black struck the e4 base with ...f5. Pick White's "
                "thematic chain response."
            ),
            "uk_prompt": (
                "Мар-дель-Плата! Чорні вдарили по базі e4 ходом ...f5. Оберіть тематичну "
                "відповідь білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Bolster the e4 base solidly with f3 (or Bd2) before launching your own c5 "
                "break!"
            ),
            "uk_hint": "Надійно підкріпіть базу e4 ходом f3 перед власним проривом c5!",
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "equal",
            "key_squares": ["c5", "f5", "e4", "f4"],
            "safety_ucis": ["f2f3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f2f3",
                    "refutation_uci": [],
                    "en_label": (
                        "Fortify the e4 base with f3! (preparing Bd2, Rc1, and c5) so "
                        "Black's ...f5 cannot break e4"
                    ),
                    "uk_label": (
                        "Зміцнити базу e4 ходом f3! (готуючи Bd2, Rc1 і c5) проти підриву "
                        "...f5"
                    ),
                    "en_exp": (
                        "f3 reinforces e4, gives the c1 bishop/f2 square flexibility, and "
                        "lets c4-c5 roll safely."
                    ),
                    "uk_exp": (
                        "f3 цементує базу e4 і дозволяє білим спокійно готувати прорив "
                        "c4-c5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e4f5",
                    "refutation_uci": ["e7f5"],
                    "en_label": (
                        "Surrender the e4 base with exf5 handing Black's knights and "
                        "bishops full central life"
                    ),
                    "uk_label": "Здати базу ходом exf5, оживляючи всі фігури чорних у центрі",
                    "en_exp": (
                        "exf5 Nxf5 (or ...gxf5) destroys White's chain and hands Black "
                        "dynamic central control."
                    ),
                    "uk_exp": (
                        "exf5 Nxf5 руйнує ланцюг білих і активізує чорні фігури по всій "
                        "дошці."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["e5f4"],
                    "en_label": (
                        "Push f4 recklessly opening the long diagonal for Black's g7 "
                        "bishop!"
                    ),
                    "uk_label": "Необачно зіграти f4, відкриваючи діагональ чорному слону g7!",
                    "en_exp": (
                        "f4 exf4 Nxf4 Ne5 hands Black a dream dark-square empire and weak "
                        "e4 pawn!"
                    ),
                    "uk_exp": (
                        "f4 exf4 дарує чорним ідеальний форпост e5 і розкриває слона g7!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_3",
            "idx": 3,
            "fen": (
                "r1b1kb1r/pp1n1ppp/2n1p3/q1ppP3/N2P1P2/2P1BN2/PP4PP/R2QKB1R b KQkq - 0 9"
            ),
            "rating": 1490,
            "tags": ["pawn_chains", "french_steinitz", "base_attack"],
            "en_prompt": (
                "French Steinitz! White's knight stands on a4 defending c3/b2. How should "
                "Black attack White's chain?"
            ),
            "uk_prompt": (
                "Французький Стейніц! Білий кінь на a4. Як чорним продовжити тиск на "
                "пішаковий ланцюг білих?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Eliminate tension on d4 or clamp c4/b5 before White consolidates with b4!"
            ),
            "uk_hint": (
                "Посилюйте тиск на d4 ходом ...cxd4, не даючи білим закріпитися ходом b4!"
            ),
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "w",
            "key_squares": ["d4", "c5", "c4", "a4"],
            "safety_ucis": ["c5d4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c5d4",
                    "refutation_uci": [],
                    "en_label": (
                        "Strike ...cxd4 Nxd4 Nxd4 Bxd4 to trade defenders and prepare "
                        "...b5 kicking the a4 knight"
                    ),
                    "uk_label": "Побити ...cxd4 Nxd4 Nxd4 Bxd4, готуючи ...b5 проти коня на a4",
                    "en_exp": (
                        "...cxd4 prevents b4, forces trades, and leaves White's a4 knight "
                        "awkward against ...b5."
                    ),
                    "uk_exp": (
                        "...cxd4 зриває b4 і робить білого коня a4 вразливим після ...b5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b7b5",
                    "refutation_uci": ["a4c5"],
                    "en_label": "Kick the knight with ...b5 forgetting c5 is undefended",
                    "uk_label": "Прогнати коня ходом ...b5, забувши про незахищений пішак c5",
                    "en_exp": (
                        "...b5 Nxc5 Nxc5 dxc5 simply drops a clean pawn to White's center!"
                    ),
                    "uk_exp": "...b5 Nxc5 просто втрачає пішака c5 без жодної компенсації!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f8e7",
                    "refutation_uci": ["d4c5"],
                    "en_label": (
                        "Play quietly with ...Be7 letting White capture dxc5 and lock down "
                        "d4 with b4"
                    ),
                    "uk_label": (
                        "Тихо зіграти ...Be7, дозволяючи білим закріпити ферзевий фланг "
                        "ходом dxc5"
                    ),
                    "en_exp": (
                        "Allowing dxc5 and b4 gives White an extra queenside bind and safe "
                        "center."
                    ),
                    "uk_exp": (
                        "Допускаючи dxc5 і b4, чорні віддають білим повний контроль над "
                        "центром."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_3",
            "idx": 4,
            "fen": (
                "r2qkb1r/pb1n1p2/2p1pn1p/1p4p1/2pPP3/2N2NB1/PP2BPPP/R2Q1RK1 w kq - 4 11"
            ),
            "rating": 1510,
            "tags": ["botvinnik_slav", "pawn_breaks", "center_vs_flank"],
            "en_prompt": (
                "Botvinnik/Moscow Slav! Black grabbed c4 and expanded ...g5/...b5 while "
                "uncastled. White to break!"
            ),
            "uk_prompt": (
                "Слов'янська! Чорні розширилися ходами ...g5/...b5 при нерокірованому "
                "королі. Хід білих!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Open the center with Ne5 or d5 while Black's king is still stranded on "
                "e8!"
            ),
            "uk_hint": "Ударте в центрі ходом Ne5 (або d5), доки король чорних застряг на e8!",
            "imbalances": ["material", "initiative"],
            "favored_side": "equal",
            "key_squares": ["d5", "e5", "c5", "b4"],
            "safety_ucis": ["f3e5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3e5",
                    "refutation_uci": [],
                    "en_label": (
                        "Centralize with Ne5! preparing f4 or Bh5 to rip open Black's "
                        "weakened kingside chain"
                    ),
                    "uk_label": (
                        "Вторгнутися в центр Ne5!, готуючи f4 або Bh5 проти ослабленого "
                        "флангу чорних"
                    ),
                    "en_exp": (
                        "Ne5 eyes f7, clears the f-pawn for f4, and punishes Black's "
                        "overextended flank pawns."
                    ),
                    "uk_exp": (
                        "Ne5 відкриває дорогу пішаку f4 і націлюється на слабке поле f7."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a2a4",
                    "refutation_uci": ["b5b4"],
                    "en_label": (
                        "Attack the queenside chain with a4 letting Black push ...b4 with "
                        "tempo"
                    ),
                    "uk_label": "Атакувати фланг ходом a4, дозволяючи чорним ...b4 із темпом",
                    "en_exp": (
                        "a4 b4 kicks the c3 knight and lets Black's queenside majority "
                        "steamroll."
                    ),
                    "uk_exp": "a4 b4 відтісняє коня c3 і розганяє пішакову більшість чорних.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d4d5",
                    "refutation_uci": ["c6d5"],
                    "en_label": "Push d5 immediately without enough piece backing on e5/d5",
                    "uk_label": "Поспішити з d5 без підтримки коня e5",
                    "en_exp": (
                        "Ne5 first creates far sharper threats against f7 and prepares f4 "
                        "cleanly."
                    ),
                    "uk_exp": "Спершу Ne5 створює гострі загрози на f7 та готує удар f4.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_3",
            "idx": 5,
            "fen": "rnb1qrk1/ppp3pp/3ppn2/5p2/2PP4/2Q2NP1/PP2PPBP/R1B2RK1 b - - 0 9",
            "rating": 1490,
            "tags": ["dutch_pawn_break", "pawn_chains", "central_lever"],
            "en_prompt": (
                "Dutch Defense. Black gave up the dark-squared bishop; White owns the "
                "bishop pair. Black's thematic break?"
            ),
            "uk_prompt": (
                "Голландський захист. У білих пара слонів. Який тематичний центральний "
                "підрив готують чорні?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "In the Classical Dutch, Black fights for the e4 square with ...Ne4 or "
                "prepares ...e5 via ...Nc6."
            ),
            "uk_hint": (
                "У класичній голландській чорні борються за поле e4 ходом ...Ne4 або "
                "готують ...e5."
            ),
            "imbalances": ["pawn_structure", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["e5", "e4", "c5", "d5"],
            "safety_ucis": ["f6e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f6e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Occupy e4 with ...Ne4! gaining tempo on the queen and preparing "
                        "...Nd7/...e5"
                    ),
                    "uk_label": (
                        "Зайняти e4 ходом ...Ne4!, виграючи темп на ферзі й готуючи ...e5"
                    ),
                    "en_exp": (
                        "...Ne4 seizes the key central square and restricts White's bishop "
                        "pair."
                    ),
                    "uk_exp": (
                        "...Ne4 захоплює головне центральне поле й обмежує пару слонів "
                        "білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e6e5",
                    "refutation_uci": ["d4e5"],
                    "en_label": "Push ...e5 immediately dropping the central pawn!",
                    "uk_label": "Штовхнути ...e5 одразу, втрачаючи центрального пішака!",
                    "en_exp": (
                        "...e5 dxe5 Ne4 Qd3 dxe5 leaves Black's center overextended and "
                        "weak on f5/e5."
                    ),
                    "uk_exp": "...e5 dxe5 розкриває позицію на користь двох слонів білих.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["f3e5"],
                    "en_label": (
                        "Play ...b6 opening the long a8-h1 diagonal right into White's g2 "
                        "bishop!"
                    ),
                    "uk_label": (
                        "Зіграти ...b6, відкриваючи велику діагональ просто під слона g2!"
                    ),
                    "en_exp": (
                        "...b6 Ne5! exposes Black's a8 rook to White's monster g2 bishop!"
                    ),
                    "uk_exp": "...b6 Ne5! підставляє туру a8 під рентген білого слона g2!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_3",
            "idx": 6,
            "fen": "r2q1rk1/1p2bppp/2npbn2/p3p3/P3P3/1NN1B3/1PPQBPPP/R4RK1 b - - 0 11",
            "rating": 1500,
            "tags": ["boleslavsky_chain", "pawn_breaks", "d5_lever"],
            "en_prompt": (
                "Boleslavsky Sicilian. White stopped ...a4 with a4, leaving b4 slightly "
                "soft. How should Black break?"
            ),
            "uk_prompt": (
                "Структура Болеславського. Білі зупинили ...a4 ходом a4. Як чорним "
                "перехопити активність?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Use the newly weakened b4 square with ...Nb4 and prepare the liberating "
                "...d5 break!"
            ),
            "uk_hint": (
                "Використайте ослаблене поле b4 ходом ...Nb4 і готуйте визвольний підрив "
                "...d5!"
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["b4", "d5", "b5", "d6"],
            "safety_ucis": ["c6b4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c6b4",
                    "refutation_uci": [],
                    "en_label": (
                        "Plant ...Nb4! exploiting the hole left by a4 and preparing the "
                        "freeing ...d5 pawn break"
                    ),
                    "uk_label": (
                        "Зайняти ...Nb4!, використовуючи дірку після a4, і готувати підрив "
                        "...d5"
                    ),
                    "en_exp": (
                        "...Nb4 targets c2, clears c6, and sets up ...d5 or ...Rc8 with "
                        "active counterplay."
                    ),
                    "uk_exp": (
                        "...Nb4 тисне на c2 і створює плацдарм для центрального підриву "
                        "...d5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d6d5",
                    "refutation_uci": ["e4d5"],
                    "en_label": (
                        "Push ...d5 prematurely before reinforcing d5 or activating ...Nb4"
                    ),
                    "uk_label": "Поспішити з ...d5 до активації ...Nb4",
                    "en_exp": (
                        "Preparing ...Nb4 first gives Black much stronger piece "
                        "coordination for the ...d5 lever."
                    ),
                    "uk_exp": (
                        "Спершу ...Nb4 посилює координацію фігур і робить підрив ...d5 "
                        "значно ефективнішим."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6g4",
                    "refutation_uci": ["e2g4"],
                    "en_label": (
                        "Trade ...Ng4 Bxg4 Bxg4 allowing White's Nd5 without resistance"
                    ),
                    "uk_label": "Зіграти ...Ng4, віддаючи захисника ключового поля d5",
                    "en_exp": (
                        "Trading the f6 knight lets White land an eternal knight on d5 "
                        "unchallenged!"
                    ),
                    "uk_exp": (
                        "Розмін коня f6 відкриває білому коню вільну дорогу на вічний "
                        "форпост d5!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_3",
            "idx": 7,
            "fen": "r1bqrnk1/1p2bppp/2p2n2/p2p2B1/3P4/P1NBPN2/1PQ2PPP/1R3RK1 b - - 0 12",
            "rating": 1500,
            "tags": ["carlsbad_minority", "pawn_breaks", "b4_lever"],
            "en_prompt": (
                "Carlsbad Minority Attack! Black played ...a5 to deter b4; White replied "
                "a3. Choose Black's best setup."
            ),
            "uk_prompt": (
                "Атака меншості в Карлсбаді! Чорні зіграли ...a5, білі відповіли a3. "
                "Оберіть план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your c8 bishop cleanly (...Be6 or ...Ng6) to cover c4/e4 before "
                "b4 arrives."
            ),
            "uk_hint": (
                "Розвивайте фігури (...Ng6 або ...Be6) для контролю e4 та зустрічі атаки "
                "на ферзевому фланзі."
            ),
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "w",
            "key_squares": ["b4", "b5", "c6", "e4"],
            "safety_ucis": ["f8g6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f8g6",
                    "refutation_uci": [],
                    "en_label": (
                        "Activate ...Ng6 (preparing ...Ne4 or ...Bd6) to build counterplay "
                        "on the kingside"
                    ),
                    "uk_label": (
                        "Активувати ...Ng6 (готуючи ...Ne4 або ...Bd6) для контргри на "
                        "королівському фланзі"
                    ),
                    "en_exp": (
                        "...Ng6 eyes e4/f4 and prepares kingside piece activity to balance "
                        "White's b4-b5 break."
                    ),
                    "uk_exp": (
                        "...Ng6 готує активність ...Ne4 на королівському фланзі у "
                        "відповідь на b4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b7b5",
                    "refutation_uci": ["f3e5"],
                    "en_label": (
                        "Push ...b5 trying to stop b4, leaving a massive permanent hole on "
                        "c5 and weak c6!"
                    ),
                    "uk_label": (
                        "Штовхнути ...b5 проти b4, залишаючи величезну дірку на c5 і "
                        "слабкий c6!"
                    ),
                    "en_exp": (
                        "...b5 leaves c6 permanently backward and opens c5 for White's "
                        "knights forever!"
                    ),
                    "uk_exp": (
                        "...b5 робить c6 вічно відсталим і дарує білим форпост c5 "
                        "назавжди!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "h7h6",
                    "refutation_uci": ["g5h4"],
                    "en_label": (
                        "Play a slow ...h6 helping White keep the pin intact while b4 "
                        "prepares"
                    ),
                    "uk_label": "Зробити повільний хід ...h6, не створюючи контргри",
                    "en_exp": "...Ng6 actively fights for e4/h4 rather than wasting time.",
                    "uk_exp": "...Ng6 одразу створює активну контргру в центрі.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_3",
            "idx": 8,
            "fen": "r1b2rk1/1pqp1ppp/p1n1pn2/8/1bPNP3/2NQ4/PP2BPPP/R1B2RK1 w - - 9 10",
            "rating": 1500,
            "tags": ["hedgehog_maroczy", "pawn_breaks", "restraining_d5"],
            "en_prompt": (
                "Maróczy vs Kan/Hedgehog! Black targets c3 and e4 with ...Bb4 and ...Nc6. "
                "Choose White's solid move."
            ),
            "uk_prompt": (
                "Кільце Мароці проти Кана! Чорні тиснуть на c3 та e4 ходами ...Bb4 і "
                "...Nc6. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Preserve your structure and c4+e4 clamp cleanly—resolve c6 without "
                "letting ...Bxc3 wreck your pawns."
            ),
            "uk_hint": (
                "Збережіть структуру й кільце c4+e4 без руйнування пішаків після ...Bxc3."
            ),
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["d5", "c6", "e4", "b4"],
            "safety_ucis": ["d4c6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d4c6",
                    "refutation_uci": [],
                    "en_label": (
                        "Trade Nxc6 bxc6 (or dxc6) and play f4/Be3 to preserve White's "
                        "space and structure"
                    ),
                    "uk_label": (
                        "Побити Nxc6 і продовжити f4/Be3, зберігаючи простір і здорову "
                        "структуру"
                    ),
                    "en_exp": (
                        "Nxc6 stops ...Bxc3 tricks cleanly and keeps White's bishop pair + "
                        "central grip intact."
                    ),
                    "uk_exp": (
                        "Nxc6 нейтралізує зв'язку на c3 і зберігає просторову перевагу "
                        "білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["c6d4"],
                    "en_label": (
                        "Push f4 immediately allowing ...Nxd4 Qxd4 ...Bc5 pinning and "
                        "winning White's queen!"
                    ),
                    "uk_label": (
                        "Штовхнути f4 одразу, пропускаючи ...Nxd4 Qxd4 ...Bc5 зі зв'язкою "
                        "ферзя!"
                    ),
                    "en_exp": "f4?? Nxd4 Qxd4 Bc5! skewers White's queen to the king on g1!",
                    "uk_exp": (
                        "f4?? Nxd4 Qxd4 Bc5! зв'язує білого ферзя з королем і виграє "
                        "ферзя!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["b4c3"],
                    "en_label": "Kick the bishop with a3 inviting ...Bxc3 Qxc3 Nxe4!",
                    "uk_label": "Прогнати слона ходом a3, втрачаючи пішака e4!",
                    "en_exp": "a3 Bxc3 Qxc3 Nxe4! loses the central e4 pawn on the spot!",
                    "uk_exp": "a3 Bxc3 Qxc3 Nxe4! миттєво віддає центрального пішака e4!",
                },
            ],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_3_3",
            "idx": 9,
            "fen": "r1bq1rk1/pp2bppp/2n1pn2/2ppP3/3P4/2PB1N2/PP3PPP/RNBQ1RK1 w - - 0 9",
            "rating": 1490,
            "tags": ["pawn_break", "greek_gift", "french_chain"],
            "en_prompt": (
                "Pawn Break + Tactical Strike: Clear the d3-h7 diagonal or open lines "
                "against Black's castled king (3-ply)."
            ),
            "uk_prompt": (
                "Пішаковий підрив + тактика: розчистьте діагональ d3-h7 для удару по "
                "королю чорних (3 півходи)."
            ),
            "en_hint": (
                "Capture dxc5 first (deflecting the e7 bishop from f6/g5) or launch the "
                "classic h7 strike!"
            ),
            "uk_hint": (
                "Побийте dxc5, відволікаючи слона e7, а потім вдарте по слабкому полю h7!"
            ),
            "solution": ["d4c5", "e7c5", "d3h7"],
            "alt_moves": ["d3h7"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_3_3",
            "idx": 10,
            "fen": "r1bq1rk1/pp1n1ppp/2p1p3/3pP3/3P4/2P2N2/PP2BPPP/R1BQ1RK1 b - - 0 11",
            "rating": 1480,
            "tags": ["pawn_break", "attacking_the_base", "french_chain"],
            "en_prompt": (
                "Attack the Base: White's d4-e5 pawn chain is unchallenged. Strike the "
                "base immediately!"
            ),
            "uk_prompt": (
                "Удар по базі: пішаковий ланцюг білих d4-e5 стоїть без тиску. Підірвіть "
                "його базу зараз!"
            ),
            "en_hint": (
                "Push ...c5 to directly undermine White's d4 base (or ...f6 against the "
                "tip)."
            ),
            "uk_hint": "Зіграйте ...c5, щоб атакувати базу d4 (або ...f6 по вершині ланцюга).",
            "solution": ["c6c5"],
            "alt_moves": ["f7f6"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_3_3",
            "idx": 11,
            "fen": "r2q1rk1/pp1nbppp/2p1pn2/3p4/2PP4/2N1PN2/PP2BPPP/R1BQ1RK1 w - - 2 10",
            "rating": 1490,
            "tags": ["pawn_break", "carlsbad_lever", "minority_attack"],
            "en_prompt": (
                "Carlsbad Lever: Fix Black's d5 pawn and launch the queenside minority "
                "break (3-ply)."
            ),
            "uk_prompt": (
                "Карлсбадський важіль: зафіксуйте пішака d5 й розпочніть атаку меншості (3 "
                "півходи)."
            ),
            "en_hint": (
                "Clarify the center with cxd5 exd5, then advance b4 toward the c6 base!"
            ),
            "uk_hint": "Проясніть центр ходом cxd5 exd5, а потім штовхніть b4 проти бази c6!",
            "solution": ["c4d5", "e6d5", "b2b4"],
            "alt_moves": ["c4d5"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_3_3",
            "idx": 12,
            "fen": (
                "r1bqr1k1/pp3pbp/2np1np1/2p1p3/2P1P3/2NP1NP1/PP2BP1P/R1BQ1RK1 b - - 0 11"
            ),
            "rating": 1500,
            "tags": ["pawn_break", "f5_preparation", "kid_chain"],
            "en_prompt": (
                "Prepare the Break: Unblock Black's f-pawn so ...f5 can smash White's e4 "
                "chain."
            ),
            "uk_prompt": (
                "Підготовка прориву: звільніть дорогу пішаку f, щоб підірвати ланцюг білих "
                "ходом ...f5."
            ),
            "en_hint": (
                "Move the f6 knight out of the way (...Nh5) to unlock the thematic ...f5 "
                "lever!"
            ),
            "uk_hint": (
                "Приберіть коня з f6 ходом ...Nh5, відкриваючи тематичний підрив ...f5!"
            ),
            "solution": ["f6h5"],
            "alt_moves": ["c8h3"],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 1,
            "fen": "r1bq1rk1/5ppp/p1np4/3Np1b1/R3P3/2P5/1PN2PPP/3QKB1R b K - 0 14",
            "rating": 1490,
            "tags": ["backward_pawn", "sveshnikov", "fixation"],
            "en_prompt": (
                "Sveshnikov after a4 bxa4 Rxa4! Black has a backward d6 pawn AND an "
                "isolated a6 pawn. Pick Black's plan."
            ),
            "uk_prompt": (
                "Свєшніков після Rxa4! У чорних відсталий d6 та ізольований a6. Як чорним "
                "шукати контргру?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Activate your rook on b8 or prepare ...f5/...Ne7 to challenge White's "
                "dominant d5 knight!"
            ),
            "uk_hint": (
                "Активуйте фігури (...a5, ...Rb8 або ...Ne7), оскаржуючи домінування "
                "білих."
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d6", "d5", "a6", "b4"],
            "safety_ucis": ["a6a5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a6a5",
                    "refutation_uci": [],
                    "en_label": (
                        "Advance ...a5! stopping Nb4 and preparing ...Rb8/...Bd7 to "
                        "contest the queenside"
                    ),
                    "uk_label": "Просунути ...a5!, зупиняючи Nb4 і готуючи ...Rb8 та ...Bd7",
                    "en_exp": (
                        "...a5 saves the a-pawn from immediate attack and opens b8/d7 for "
                        "active counterplay."
                    ),
                    "uk_exp": (
                        "...a5 виводить пішака з-під удару й готує контргру по лінії b."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a8b8",
                    "refutation_uci": ["c2b4"],
                    "en_label": (
                        "Play ...Rb8 immediately allowing White's knights to swarm onto "
                        "b4-c6!"
                    ),
                    "uk_label": "Зіграти ...Rb8 одразу, впускаючи білого коня на b4-c6!",
                    "en_exp": "...Rb8 Ncb4 Nxb4 Nxb4 leaves the a6 pawn falling immediately!",
                    "uk_exp": "...Rb8 Ncb4 залишає пішака a6 беззахисним!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f7f5",
                    "refutation_uci": ["e4f5"],
                    "en_label": (
                        "Push ...f5 prematurely while the a6 pawn hangs and kingside "
                        "pieces lag"
                    ),
                    "uk_label": "Передчасно штовхнути ...f5, залишаючи пішака a6 під боєм",
                    "en_exp": (
                        "...f5 exf5 Bxf5 leaves a6 weak and hands White active play across "
                        "both wings!"
                    ),
                    "uk_exp": "...f5 exf5 залишає a6 без захисту й посилює активність білих!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 2,
            "fen": "2rq1rk1/1p1nbppp/p2pbn2/4p3/P3P3/1NN1B3/1PPQBPPP/R4RK1 w - - 1 12",
            "rating": 1490,
            "tags": ["backward_pawn", "najdorf_d6", "semi_open_file"],
            "en_prompt": (
                "Najdorf Boleslavsky! Black's d6 pawn is backward on the semi-open d-file. "
                "Choose White's plan."
            ),
            "uk_prompt": (
                "Найдорф! Чорний пішак d6 відсталий на напіввідкритій вертикалі d. Оберіть "
                "план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Put a rook on d1 immediately to pin down the backward d6 pawn and guard "
                "d5!"
            ),
            "uk_hint": "Поставте туру на d1, фіксуючи відсталого пішака d6 по вертикалі d!",
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["d5", "d6", "c4", "d1"],
            "safety_ucis": ["f1d1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1d1",
                    "refutation_uci": [],
                    "en_label": (
                        "Place Rfd1! opposing Black's backward d6 pawn and preparing a5 or "
                        "Nd5"
                    ),
                    "uk_label": (
                        "Поставити Rfd1! проти відсталого d6, готуючи a5 і контроль над d5"
                    ),
                    "en_exp": (
                        "Rfd1 stops Black's freeing ...d5 break and puts lasting pressure "
                        "on the backward pawn."
                    ),
                    "uk_exp": (
                        "Rfd1 перешкоджає звільнювальному ...d5 і фіксує слабкість на d6."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["e5f4"],
                    "en_label": (
                        "Push f4 recklessly letting Black capture ...exf4 and claim the e5 "
                        "outpost!"
                    ),
                    "uk_label": (
                        "Зіграти f4, віддаючи чорним ідеальний форпост e5 після ...exf4!"
                    ),
                    "en_exp": (
                        "f4 exf4 Bxf4 Ne5 hands Black's knights a monster square on e5!"
                    ),
                    "uk_exp": "f4 exf4 Bxf4 Ne5 дарує чорним коням домінуюче поле e5!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3d5",
                    "refutation_uci": ["f6d5"],
                    "en_label": (
                        "Jump Nd5 prematurely letting ...Nxd5 exd5 seal the d-file forever"
                    ),
                    "uk_label": (
                        "Передчасно стрибнути Nd5, закриваючи лінію d після ...Nxd5 exd5"
                    ),
                    "en_exp": (
                        "Closing the d-file removes all pressure against Black's backward "
                        "d6 pawn!"
                    ),
                    "uk_exp": (
                        "Закриття вертикалі d знімає весь тиск із відсталого пішака d6!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 3,
            "fen": "r1bqr1k1/1p2bppp/2p2nn1/3p2B1/1P1P4/2NBPN2/2Q2PPP/1R3RK1 b - - 0 14",
            "rating": 1500,
            "tags": ["backward_pawn", "carlsbad_c6", "minority_attack"],
            "en_prompt": (
                "Carlsbad after axb4! White threatens b5 to leave Black's c6 pawn backward "
                "on the c-file. Black to react!"
            ),
            "uk_prompt": (
                "Карлсбад після axb4! Білі загрожують b5, роблячи c6 відсталим. Як "
                "реагувати чорним?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Activate your c8 bishop or f6 knight (...Ne4 or ...Bg4) to generate "
                "kingside counterplay!"
            ),
            "uk_hint": (
                "Активуйте фігури (...Ne4 або ...Bg4), щоб компенсувати тиск білих на c6!"
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c6", "b5", "c5", "e4"],
            "safety_ucis": ["f6e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f6e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Seize counterplay with ...Ne4! (trading pieces and eyeing f5/g5) "
                        "to offset White's b5 plan"
                    ),
                    "uk_label": (
                        "Перехопити контргру ходом ...Ne4!, розмінюючи фігури й створюючи "
                        "тиск на королівському фланзі"
                    ),
                    "en_exp": (
                        "...Ne4 is Black's classic active antidote to the Carlsbad "
                        "minority attack."
                    ),
                    "uk_exp": "...Ne4 — класична активна протиотрута проти атаки меншості.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b7b5",
                    "refutation_uci": ["c3e2"],
                    "en_label": (
                        "Stop b5 by playing ...b5 yourself, freezing c6 as a permanent "
                        "backward target!"
                    ),
                    "uk_label": (
                        "Зупинити b5 ходом ...b5, назавжди залишаючи c6 відсталим пішаком!"
                    ),
                    "en_exp": (
                        "...b5 fixes c6 forever and leaves the c5 square wide open for "
                        "White's pieces!"
                    ),
                    "uk_exp": "...b5 робить c6 вічно відсталим і дарує білим форпост c5!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c8e6",
                    "refutation_uci": ["b4b5"],
                    "en_label": (
                        "Defend passively with ...Be6 allowing b5 with zero counterplay"
                    ),
                    "uk_label": "Пасивно зіграти ...Be6, дозволяючи b5 без контргри",
                    "en_exp": (
                        "Active ...Ne4 immediately creates counter-threats before White "
                        "crashes through on c6."
                    ),
                    "uk_exp": "Активне ...Ne4 створює реальну контргру до удару білих по c6.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 4,
            "fen": "2kr1bnr/1ppq2pp/p1p2p2/4p2b/4P3/3PBN1P/PPPN1PP1/R2Q1RK1 w - - 4 10",
            "rating": 1500,
            "tags": ["doubled_pawns", "ruy_exchange", "dynamic_compensation"],
            "en_prompt": (
                "Ruy Exchange! Black's doubled c-pawns are NOT weak here—they guard d5/b5 "
                "and open the d-file for ...O-O-O."
            ),
            "uk_prompt": (
                "Розмінна іспанська! Здвоєні пішаки c тут захищають d5/b5, а чорні зробили "
                "...O-O-O. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Don't blindly attack c6—build your own queenside/central plan with Rb1/b4 "
                "or Nc4/Qe2!"
            ),
            "uk_hint": (
                "Розвивайте власну гру (Qe2, Rfb1, b4 або Nc4), а не зациклюйтесь на "
                "міцних пішаках c!"
            ),
            "imbalances": ["pawn_structure", "superior_minor_piece"],
            "favored_side": "equal",
            "key_squares": ["c5", "b4", "g5", "e4"],
            "safety_ucis": ["d1e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Connect rooks with Qe2 (preparing Rfb1, b4, and Nc4) to attack "
                        "Black's castled king"
                    ),
                    "uk_label": (
                        "З'єднати тури ходом Qe2 (готуючи Rfb1, b4, Nc4) для гри проти "
                        "чорного короля"
                    ),
                    "en_exp": (
                        "Qe2 keeps White's pieces flexible for b4-b5 or f4 without falling "
                        "for ...g5 tricks."
                    ),
                    "uk_exp": (
                        "Qe2 гармонійно координує фігури для наступу b4-b5 проти короля "
                        "c8."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g2g4",
                    "refutation_uci": ["h5f7"],
                    "en_label": "Throw g4 forward weakening White's own castled king severely",
                    "uk_label": (
                        "Кинути вперед g4, оголюючи власного короля на королівському "
                        "фланзі"
                    ),
                    "en_exp": (
                        "g4 Bf7 leaves White's kingside full of holes for Black's ...h5 "
                        "counterattack!"
                    ),
                    "uk_exp": "g4 Bf7 створює чорним готову мішень для прориву ...h5!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["h5d1"],
                    "en_label": "Grab e5 forgetting the pinned queen behind the f3 knight!",
                    "uk_label": "Побити e5, забувши про зв'язку ферзя d1!",
                    "en_exp": (
                        "Nxe5?? Bxd1 Nxd7 Rxd7 leaves Black a whole queen or exchange up? "
                        "Wait: Bxd1 wins the queen!"
                    ),
                    "uk_exp": "Nxe5?? Bxd1 втрачає ферзя через зв'язку слона h5!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 5,
            "fen": "r1bqk2r/pp2nppp/3p1n2/2pPp3/2P1P3/2PB1N2/P4PPP/R1BQ1RK1 b kq - 0 10",
            "rating": 1510,
            "tags": ["doubled_pawns", "hubner_nimzo", "fixation"],
            "en_prompt": (
                "Hübner Nimzo-Indian! White's c3/c4 pawns are doubled and fixed. How "
                "should Black plan?"
            ),
            "uk_prompt": (
                "Німцович (Гюбнер)! Пішаки c3/c4 білих здвоєні й зафіксовані. Оберіть "
                "класичний план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Castle cleanly (...O-O or ...h6) and target c4 via ...Qa5/...Ba6 or "
                "blockade kingside with ...Ng6!"
            ),
            "uk_hint": "Переведіть ...h6/...Ng6 та націльтеся на слабкий пішак c4!",
            "imbalances": ["pawn_structure", "superior_minor_piece"],
            "favored_side": "equal",
            "key_squares": ["c4", "a4", "f4", "g6"],
            "safety_ucis": ["h7h6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h7h6",
                    "refutation_uci": [],
                    "en_label": (
                        "Stop Bg5 with ...h6 (preparing ...Ng6, ...O-O, and ...Qa5/...Ba6 "
                        "targeting c4)"
                    ),
                    "uk_label": (
                        "Зупинити Bg5 ходом ...h6 (готуючи ...Ng6 та ...Qa5/...Ba6 проти "
                        "c4)"
                    ),
                    "en_exp": (
                        "...h6 keeps Black's knights flexible to defend the kingside while "
                        "piling onto White's weak c4 pawn."
                    ),
                    "uk_exp": (
                        "...h6 забирає поле g5 і готує перегрупування проти зафіксованої "
                        "слабкості c4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c8g4",
                    "refutation_uci": ["h2h3"],
                    "en_label": (
                        "Pin with ...Bg4 and trade on f3 giving White open kingside files"
                    ),
                    "uk_label": "Зв'язати ...Bg4, віддаючи хорошого слона за коня f3",
                    "en_exp": (
                        "Trading the c8 bishop weakens Black's light squares and helps "
                        "White attack."
                    ),
                    "uk_exp": (
                        "Розмін слона c8 послаблює світлі поля чорних на користь білих."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6e4",
                    "refutation_uci": ["d3e4"],
                    "en_label": "Sacrifice the knight on e4 to break the center",
                    "uk_label": "Пожертвувати коня на e4",
                    "en_exp": "...Nxe4 Bxe4 simply drops a clean minor piece!",
                    "uk_exp": "...Nxe4 Bxe4 просто віддає чисту фігуру!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 6,
            "fen": "r1b1kb1r/pppp1ppp/5q2/1B6/8/2P5/PPP2PPP/R1BQK2R b KQkq - 0 8",
            "rating": 1480,
            "tags": ["doubled_pawns", "four_knights", "dynamic_open_lines"],
            "en_prompt": (
                "Four Knights Rubinstein! White has doubled c-pawns, but notice how they "
                "open the d-file and c1 bishop!"
            ),
            "uk_prompt": (
                "Дебют чотирьох коней! У білих здвоєні пішаки c, але відкриті лінії для "
                "фігур. Хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop cleanly (...Qe5+ or ...Be7) and castle quickly—don't get greedy "
                "while uncastled!"
            ),
            "uk_hint": (
                "Розвивайте королівський фланг (...Be7 або ...Qe5+) для швидкого "
                "рокірування!"
            ),
            "imbalances": ["pawn_structure", "lead_in_development"],
            "favored_side": "equal",
            "key_squares": ["e1", "d4", "c3", "e7"],
            "safety_ucis": ["f8e7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f8e7",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop ...Be7 and castle ...O-O so Black can target White's "
                        "static c-pawns later"
                    ),
                    "uk_label": (
                        "Розвинути ...Be7 та рокіруватися ...O-O, щоб згодом тиснути на "
                        "пішаки c"
                    ),
                    "en_exp": (
                        "Completing development safely neutralizes White's open lines "
                        "while preserving Black's structural edge."
                    ),
                    "uk_exp": (
                        "Швидке рокірування нейтралізує активність білих і дозволяє "
                        "використати кращу структуру."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f6e5",
                    "refutation_uci": ["d1e2"],
                    "en_label": (
                        "Give ...Qe5+ allowing Qe2 forcing a queen trade that leaves Black "
                        "slightly behind in dev"
                    ),
                    "uk_label": (
                        "Дати шах ...Qe5+, допомагаючи білим вирівняти розвиток ходом Qe2"
                    ),
                    "en_exp": (
                        "...Be7 keeps pieces harmonious without letting White gain a tempo "
                        "with Qe2."
                    ),
                    "uk_exp": "...Be7 розвиває нову фігуру без втрати темпу на ходи ферзем.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6g6",
                    "refutation_uci": ["e1g1"],
                    "en_label": "Hunt g2 with ...Qg6 while leaving the king stranded on e8",
                    "uk_label": "Полювати на g2 ферзем ...Qg6 при королі на e8",
                    "en_exp": "...Qg6 O-O leaves Black's king stuck on e8 facing Re1+!",
                    "uk_exp": "...Qg6 O-O залишає чорного короля в центрі під Re1+!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 7,
            "fen": "3q1rk1/3nbppp/rpp1pn2/p1Pp4/1P1P1B2/P1N1PN1P/5PP1/R2QK2R w KQ - 0 12",
            "rating": 1510,
            "tags": ["backward_pawn", "qgd_b5", "space_bind"],
            "en_prompt": (
                "QGD closed queenside! White has a massive queenside space bind against "
                "Black's c6 pawn. White to move."
            ),
            "uk_prompt": (
                "Ферзевий гамбіт. Білі стиснули ферзевий фланг чорних і ціляться на c6. "
                "Оберіть хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Castle safely and push b5 when ready so Black's c6 pawn becomes fatally "
                "backward!"
            ),
            "uk_hint": "Рокіруйтеся й готуйте b5, щоб перетворити c6 на хронічну слабкість!",
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "w",
            "key_squares": ["c6", "b5", "a6", "c5"],
            "safety_ucis": ["e1g1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e1g1",
                    "refutation_uci": [],
                    "en_label": (
                        "Castle O-O! connecting rooks so b5 (or Qe2) hits Black's "
                        "queenside at full strength"
                    ),
                    "uk_label": (
                        "Зробити рокірування O-O!, з'єднуючи тури перед вирішальним "
                        "наступом b5"
                    ),
                    "en_exp": "O-O safeguards the king and prepares b5 or Qe2 cleanly.",
                    "uk_exp": "O-O убезпечує короля і готує потужний тиск b5 або Qe2.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b4b5",
                    "refutation_uci": ["c6b5"],
                    "en_label": "Push b5 immediately before castling, allowing ...cxb5 ...bxc5",
                    "uk_label": "Поспішити з b5 ще до рокірування",
                    "en_exp": (
                        "b5 cxb5 Nxb5 bxc5 leaves Black with connected central pawns and "
                        "active counterplay."
                    ),
                    "uk_exp": (
                        "b5 cxb5 дає чорним активну контргру в центрі до рокірування "
                        "білих."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c5b6",
                    "refutation_uci": ["d7b6"],
                    "en_label": "Capture cxb6 releasing the entire queenside bind for free",
                    "uk_label": (
                        "Побити cxb6, безкоштовно знімаючи весь затиск на ферзевому фланзі"
                    ),
                    "en_exp": (
                        "cxb6 Nxb6 lets Black's knight hop into c4 and dissolves White's "
                        "space edge!"
                    ),
                    "uk_exp": "cxb6 Nxb6 відкриває коню поле c4 і знищує перевагу білих!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 8,
            "fen": "rnbqr1k1/pp3ppp/2pb1p2/8/3P4/2PB4/PPQ1NPPP/R1B1K2R b KQ - 6 9",
            "rating": 1490,
            "tags": ["doubled_pawns", "caro_korchnoi", "open_e_file"],
            "en_prompt": (
                "Caro-Kann Korchnoi/Tartakower! Black accepted doubled f-pawns (...exf6) "
                "for rapid piece play. Black to defend h7."
            ),
            "uk_prompt": (
                "Каро-Канн (Тартаковер)! Чорні пішли на здвоєні пішаки (...exf6) заради "
                "активності. Захистіть h7."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Defend h7 cleanly without creating lasting dark-square holes around your "
                "king!"
            ),
            "uk_hint": (
                "Захистіть h7 так, щоб зберегти надійне прикриття короля й активність "
                "фігур!"
            ),
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "equal",
            "key_squares": ["h7", "e8", "d6", "f5"],
            "safety_ucis": ["h7h6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h7h6",
                    "refutation_uci": [],
                    "en_label": (
                        "Play ...h6! cleanly stopping Qxh7+ while keeping g7 and dark "
                        "squares solid"
                    ),
                    "uk_label": (
                        "Зіграти ...h6!, надійно захищаючи h7 без ослаблення чорних полів"
                    ),
                    "en_exp": (
                        "...h6 defends h7 solidly and lets Black finish development with "
                        "...Nd7 and ...Nf8."
                    ),
                    "uk_exp": (
                        "...h6 надійно прикриває h7 і дозволяє завершити розвиток "
                        "...Nd7-f8."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g7g6",
                    "refutation_uci": ["h2h4"],
                    "en_label": (
                        "Play ...g6 creating permanent dark-square weaknesses on f6 and h6"
                    ),
                    "uk_label": (
                        "Зіграти ...g6, створюючи постійні дірки на чорних полях навколо "
                        "короля"
                    ),
                    "en_exp": (
                        "...g6 invites h4-h5 opening the h-file straight into Black's "
                        "king!"
                    ),
                    "uk_exp": "...g6 викликає штурм h4-h5 зі швидким розкриттям вертикалі h!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "g8h8",
                    "refutation_uci": ["d3h7"],
                    "en_label": "Step ...Kh8 abandoning the h7 pawn completely!",
                    "uk_label": "Відійти ...Kh8, кинувши пішака h7 напризволяще!",
                    "en_exp": "...Kh8?? Bxh7 drops a clean pawn and exposes the king!",
                    "uk_exp": "...Kh8?? Bxh7 просто віддає пішака й оголює короля!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 9,
            "fen": "r2q1rk1/pbpn1ppp/1p1ppn2/8/2PP4/PP2PN2/3QBPPP/R1B2RK1 b - - 0 10",
            "rating": 1490,
            "tags": ["bogo_indian_structure", "bishop_pair", "pawn_breaks"],
            "en_prompt": (
                "Bogo-Indian. White kept healthy pawns and the bishop pair; Black has "
                "flexible knights. Black to plan."
            ),
            "uk_prompt": (
                "Захист Боголюбова. У білих здорові пішаки й два слони. Оберіть активний "
                "план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Prevent White from dominating both long diagonals—fight for e4 with "
                "...Ne4 or ...Qe7/...e5!"
            ),
            "uk_hint": "Боротьба за центр! Займіть поле e4 ходом ...Ne4 або готуйте ...e5!",
            "imbalances": ["pawn_structure", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["e4", "c5", "b2", "d5"],
            "safety_ucis": ["f6e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f6e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Seize e4 with ...Ne4! hitting the queen and preparing ...f5 to "
                        "blunt White's bishops"
                    ),
                    "uk_label": (
                        "Зайняти e4 ходом ...Ne4!, атакуючи ферзя і готуючи ...f5 проти "
                        "білих слонів"
                    ),
                    "en_exp": (
                        "...Ne4 gains a tempo on the d2 queen and prepares active kingside "
                        "play."
                    ),
                    "uk_exp": (
                        "...Ne4 виграє темп і готує активну гру ...f5 на королівському "
                        "фланзі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c7c5",
                    "refutation_uci": ["d4c5"],
                    "en_label": (
                        "Open the d-file with ...c5 leaving d6 backward against White's "
                        "queen and rooks"
                    ),
                    "uk_label": "Відкрити лінію d ходом ...c5, залишаючи d6 відсталим пішаком",
                    "en_exp": (
                        "...c5 dxc5 Nxc5 Bb2 gives White's bishop pair open highways and "
                        "pressure on d6!"
                    ),
                    "uk_exp": (
                        "...c5 dxc5 відкриває діагоналі парі слонів білих проти пішака d6!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a7a5",
                    "refutation_uci": ["c1b2"],
                    "en_label": (
                        "Play a flank move ...a5 letting White complete Bb2 and d5 "
                        "unhindered"
                    ),
                    "uk_label": (
                        "Зіграти на фланзі ...a5, дозволяючи білим спокійно розставити "
                        "слонів"
                    ),
                    "en_exp": (
                        "Ignoring e4 lets White take total control of the center and both "
                        "diagonals."
                    ),
                    "uk_exp": (
                        "Ігноруючи e4, чорні віддають білим повний контроль над центром і "
                        "діагоналями."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 10,
            "fen": "r1bq1rk1/p3bppp/2p1p1n1/2pp4/N3P3/BP1P1N2/P1P2PPP/R2Q1RK1 b - - 6 10",
            "rating": 1510,
            "tags": ["doubled_pawns", "fixation", "c5_target"],
            "en_prompt": (
                "Rossolimo doubled c-pawns! White piled Ba3 + Na4 onto Black's fixed c5 "
                "pawn. Black to react!"
            ),
            "uk_prompt": (
                "Россолімо! Білі націлили Ba3 і Na4 просто на слабкого пішака c5. Як "
                "чорним рятуватися?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Never sit passively losing c5—counterattack in the center with ...e5 or "
                "defend dynamically with ...Qa5!"
            ),
            "uk_hint": "Захистіть c5 активно ходом ...Qa5 або контратакуйте в центрі!",
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c5", "c6", "a3", "e5"],
            "safety_ucis": ["d8a5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d8a5",
                    "refutation_uci": [],
                    "en_label": (
                        "Defend c5 actively with ...Qa5! (eying ...Ba6 and ...c4) while "
                        "keeping the bishop pair"
                    ),
                    "uk_label": (
                        "Активно захистити c5 ходом ...Qa5!, готуючи звільнення через "
                        "...e5 або ...Ba6"
                    ),
                    "en_exp": (
                        "...Qa5 defends c5 immediately without conceding the pawn and "
                        "prepares ...f6/...e5."
                    ),
                    "uk_exp": (
                        "...Qa5 миттєво захищає c5 і готує динамічну контргру в центрі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e6e5",
                    "refutation_uci": ["a3c5"],
                    "en_label": "Push ...e5 immediately abandoning the c5 pawn for free!",
                    "uk_label": "Штовхнути ...e5 одразу, віддаючи пішака c5 без компенсації!",
                    "en_exp": (
                        "...e5 Bxc5 drops a key queenside pawn and trades off Black's "
                        "dark-squared bishop!"
                    ),
                    "uk_exp": (
                        "...e5 Bxc5 просто втрачає пішака c5 й розмінює чорнопольного "
                        "слона!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f8e8",
                    "refutation_uci": ["a3c5"],
                    "en_label": "Play ...Re8 overlooking the double attack on c5",
                    "uk_label": "Зіграти ...Re8, забувши про подвійний удар на c5",
                    "en_exp": "...Re8 Bxc5 drops the c5 pawn cleanly!",
                    "uk_exp": "...Re8 Bxc5 просто віддає пішака c5!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 11,
            "fen": "r1b1k2r/1p2ppbp/p1n3p1/q1p5/3PP3/2P1BN2/P2Q1PPP/1R2KB1R w Kkq - 0 11",
            "rating": 1510,
            "tags": ["grunfeld_c3", "backward_pawn", "c_file_tension"],
            "en_prompt": (
                "Grünfeld Exchange! Black targets the c3/d4 base while White's rook sits "
                "on the open b-file. White to move."
            ),
            "uk_prompt": (
                "Грюнфельд! Чорні тиснуть на базу c3/d4; біла тура активна на лінії b. "
                "Оберіть хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop calmly (Rc1 or Be2) to defend c3/d4 and prepare O-O while keeping "
                "the center intact."
            ),
            "uk_hint": "Надійно захистіть c3 і завершіть розвиток ходом Rc1 або Be2!",
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["c3", "d4", "b7", "c5"],
            "safety_ucis": ["b1c1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b1c1",
                    "refutation_uci": [],
                    "en_label": (
                        "Overprotect c3 with Rc1! (preparing d5 or Be2/O-O) keeping "
                        "White's broad center solid"
                    ),
                    "uk_label": (
                        "Надзахистити c3 ходом Rc1! (готуючи Be2, O-O і d5), зберігаючи "
                        "міцний центр"
                    ),
                    "en_exp": (
                        "Rc1 stops ...cxd4/...Qxa2 tactical tricks and keeps White's "
                        "center unshakable."
                    ),
                    "uk_exp": (
                        "Rc1 нейтралізує тактику по лінії c і зберігає потужний центр "
                        "білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4d5",
                    "refutation_uci": ["g7c3"],
                    "en_label": "Push d5 immediately forgetting the pin on the c3 pawn!",
                    "uk_label": "Штовхнути d5 одразу, забувши про зв'язку пішака c3!",
                    "en_exp": (
                        "d5?? Bxc3! pins White's queen to the king and wins huge material!"
                    ),
                    "uk_exp": (
                        "d5?? Bxc3! зв'язує ферзя з королем і виграє величезний матеріал!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f1e2",
                    "refutation_uci": ["c5d4"],
                    "en_label": (
                        "Play Be2 allowing ...cxd4 cxd4 Qxd2+ Kxd2 leaving White's king "
                        "awkwardly placed"
                    ),
                    "uk_label": "Зіграти Be2, допускаючи вигідні для чорних розміни ...cxd4",
                    "en_exp": (
                        "Rc1 first overprotects c3 and prepares Be2 + O-O with zero "
                        "tactical loose ends."
                    ),
                    "uk_exp": "Спершу Rc1 надійно страхує c3 перед виходом слона Be2.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_4",
            "idx": 12,
            "fen": "r1b1kb1r/pp3pp1/2n1p2p/3q4/3N2PP/8/PPP2P2/R1BQKBR1 w Qkq - 0 11",
            "rating": 1520,
            "tags": ["keres_attack", "open_center", "lead_in_development"],
            "en_prompt": (
                "Keres Attack opened up! Black freed the backward d6 pawn with ...d5, but "
                "Black's king is uncastled."
            ),
            "uk_prompt": (
                "Атака Кереса! Чорні провели ...d5, але їхній король ще на e8. Оберіть "
                "найсильніший хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop with tempo (Bg2 hitting the d5 queen) to unleash devastating "
                "pressure along the long diagonal!"
            ),
            "uk_hint": "Розвивайтеся з темпом ходом Bg2 по чорному ферзю d5!",
            "imbalances": ["pawn_structure", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["g2", "d5", "b5", "e8"],
            "safety_ucis": ["f1g2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1g2",
                    "refutation_uci": [],
                    "en_label": (
                        "Fianchetto Bg2! hitting the d5 queen with tempo and raking "
                        "Black's queenside"
                    ),
                    "uk_label": (
                        "Розвинути Bg2!, атакуючи ферзя d5 із темпом і прострілюючи "
                        "діагональ"
                    ),
                    "en_exp": (
                        "Bg2 develops a new piece with tempo and dominates the h1-a8 "
                        "diagonal."
                    ),
                    "uk_exp": (
                        "Bg2 виводить слона з темпом і бере під контроль велику діагональ."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c6",
                    "refutation_uci": ["d5d1"],
                    "en_label": (
                        "Trade Nxc6 letting Black swap queens and reach an easy endgame"
                    ),
                    "uk_label": "Побити Nxc6, дозволяючи чорним розміняти ферзів і зняти атаку",
                    "en_exp": (
                        "Nxc6 Qxd1+ Kxd1 bxc6 kills White's initiative and exposes White's "
                        "king."
                    ),
                    "uk_exp": "Nxc6 Qxd1+ гасить усю ініціативу білих.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c1e3",
                    "refutation_uci": ["c6d4"],
                    "en_label": "Develop Be3 quietly allowing ...Nxd4 and simplifications",
                    "uk_label": "Спокійно вивести Be3, дозволяючи чорним спростити гру",
                    "en_exp": "Bg2 gains a full tempo against Black's centralized queen!",
                    "uk_exp": "Bg2 виграє цілий темп проти централізованого ферзя чорних!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_5",
            "idx": 1,
            "fen": "rn3rk1/p3qpp1/1p2b2p/2pp4/Q2P4/4PN2/PP3PPP/2R1KB1R w K - 0 13",
            "rating": 1510,
            "tags": ["hanging_pawns", "tartakower", "provocation"],
            "en_prompt": (
                "Textbook Hanging Pawns! Black's c5-d5 duo just appeared. Choose White's "
                "principled anti-hanging-pawns move."
            ),
            "uk_prompt": (
                "Класичні висячі пішаки! Щойно з'явився дует чорних c5-d5. Оберіть "
                "принциповий хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop actively (Qa3 or Bb5) to pile onto c5 and provoke one of the "
                "hanging pawns to advance!"
            ),
            "uk_hint": (
                "Тисніть на c5 (Qa3 або Bb5), провокуючи один із висячих пішаків піти "
                "вперед!"
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["c5", "d5", "c4", "a3"],
            "safety_ucis": ["a4a3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a4a3",
                    "refutation_uci": [],
                    "en_label": (
                        "Pin c5 to the e7 queen with Qa3! provoking ...c4 or ...Rc8 to "
                        "expose permanent holes"
                    ),
                    "uk_label": (
                        "Зв'язати c5 із ферзем ходом Qa3!, провокуючи ...c4 і появу "
                        "постійних дірок"
                    ),
                    "en_exp": (
                        "Qa3 attacks c5 directly and forces Black onto the defensive "
                        "around the hanging duo."
                    ),
                    "uk_exp": (
                        "Qa3 створює прямий тиск на c5 і змушує висячий дует визначатися."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["b6c5"],
                    "en_label": (
                        "Capture dxc5 immediately helping Black reconnect c5-d5 into a "
                        "mobile duo"
                    ),
                    "uk_label": "Побити dxc5 одразу, допомагаючи чорним зміцнити дует",
                    "en_exp": (
                        "Qa3 first puts far heavier pressure on c5 before Black can play "
                        "...Nd7 and ...Rfc8."
                    ),
                    "uk_exp": (
                        "Спершу Qa3 створює значно сильніший тиск, заважаючи чорним "
                        "гармонійно захиститися."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f1e2",
                    "refutation_uci": ["c5c4"],
                    "en_label": (
                        "Play quietly with Be2 letting Black push ...c4 and ...a6/...b5 "
                        "smoothly"
                    ),
                    "uk_label": (
                        "Спокійно зіграти Be2, даючи чорним захопити простір ходом ...c4"
                    ),
                    "en_exp": (
                        "Qa3 prevents Black from comfortably consolidating the queenside."
                    ),
                    "uk_exp": "Qa3 не дає чорним комфортно організувати ферзевий фланг.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_5",
            "idx": 2,
            "fen": "r2q1rk1/pb1nbppp/1p6/2pp4/3Pn3/1PNBPN2/PB2QPPP/R2R2K1 b - - 5 12",
            "rating": 1510,
            "tags": ["hanging_pawns", "queens_indian", "dynamic_duo"],
            "en_prompt": (
                "Queen's Indian Hanging Pawns battle! Black's knight stands on e4 "
                "supporting c5-d5. Choose Black's plan."
            ),
            "uk_prompt": (
                "Битва висячих пішаків! Чорний кінь e4 підтримує c5-d5. Оберіть активний "
                "план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Keep the hanging pawns dynamic by coordinating rooks (...Rc8 or ...Qc7) "
                "and avoiding needless pawn pushes."
            ),
            "uk_hint": (
                "Координуйте фігури (...Rc8 або ...Qc7) для підтримки динамічної напруги "
                "c5-d5."
            ),
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "equal",
            "key_squares": ["c5", "d5", "d4", "e4"],
            "safety_ucis": ["a8c8"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a8c8",
                    "refutation_uci": [],
                    "en_label": (
                        "Back up the hanging duo with ...Rc8 (or ...Qc7/...Ndf6) keeping "
                        "dynamic ...c4 and ...d4 threats alive"
                    ),
                    "uk_label": (
                        "Підтримати дует ходом ...Rc8, зберігаючи динамічні загрози в "
                        "центрі"
                    ),
                    "en_exp": (
                        "...Rc8 activates the rook along the c-file and prepares ...cxd4 "
                        "or ...f5 cleanly."
                    ),
                    "uk_exp": (
                        "...Rc8 підключає туру до боротьби за центр і зберігає гнучкість "
                        "висячих пішаків."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c5c4",
                    "refutation_uci": ["b3c4"],
                    "en_label": "Push ...c4 prematurely dropping a pawn to bxc4!",
                    "uk_label": "Передчасно штовхнути ...c4, втрачаючи пішака після bxc4!",
                    "en_exp": (
                        "...c4 bxc4 leaves Black down a central pawn with a shattered "
                        "center!"
                    ),
                    "uk_exp": "...c4 bxc4 просто віддає пішака й руйнує пішаковий дует!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e4c3",
                    "refutation_uci": ["b2c3"],
                    "en_label": (
                        "Trade ...Nxc3 giving White's b2 bishop an unobstructed monster "
                        "diagonal!"
                    ),
                    "uk_label": (
                        "Побити ...Nxc3, відкриваючи білому слону b2 смертельну діагональ!"
                    ),
                    "en_exp": (
                        "...Nxc3 Bxc3 gives White's bishops total dominance aimed straight "
                        "at Black's king!"
                    ),
                    "uk_exp": (
                        "...Nxc3 Bxc3 активує слона на великій діагоналі просто проти "
                        "короля чорних!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_5",
            "idx": 3,
            "fen": "r2q1rk1/pb1nbpp1/1p5p/2pp4/3Pn2B/2NBPN2/PP2QPPP/2R2RK1 w - - 2 13",
            "rating": 1520,
            "tags": ["hanging_pawns", "qgd_ne4", "minor_piece_trade"],
            "en_prompt": (
                "QGD Tartakower! Black jumped ...Ne4 to shield the hanging pawns and "
                "simplify. Choose White's best move."
            ),
            "uk_prompt": (
                "Тартаковер! Чорні зіграли ...Ne4 для захисту висячих пішаків. Оберіть "
                "найкращий хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Trade dark-squared bishops cleanly (Bg3 or Bxe7) and target Black's c5-d5 "
                "structure!"
            ),
            "uk_hint": (
                "Розміняйте чорнопольних слонів (Bxe7) та готуйте Ba6 або Rfd1 проти "
                "висячих пішаків!"
            ),
            "imbalances": ["pawn_structure", "superior_minor_piece"],
            "favored_side": "equal",
            "key_squares": ["e4", "c5", "d5", "a6"],
            "safety_ucis": ["h4e7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h4e7",
                    "refutation_uci": [],
                    "en_label": (
                        "Trade Bxe7 Qxe7 and then attack the hanging pawns with Rfd1 / "
                        "Ba6!"
                    ),
                    "uk_label": (
                        "Побити Bxe7 Qxe7 і посилити тиск на висячі пішаки ходами Rfd1 / "
                        "Ba6!"
                    ),
                    "en_exp": (
                        "Simplifying one pair of pieces reduces Black's attacking chances "
                        "while keeping c5-d5 vulnerable."
                    ),
                    "uk_exp": (
                        "Розмін зменшує динаміку чорних і залишає висячі пішаки під "
                        "тиском."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3e4",
                    "refutation_uci": ["d5e4"],
                    "en_label": "Capture Nxe4 overlooking the pawn fork ...dxe4 on d3 and f3!",
                    "uk_label": "Побити Nxe4, пропускаючи пішакову вилку ...dxe4!",
                    "en_exp": "Nxe4?? dxe4! forks White's bishop on d3 and knight on f3!",
                    "uk_exp": "Nxe4?? dxe4! ставить пішакову вилку на слона d3 та коня f3!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["e4c3"],
                    "en_label": (
                        "Capture dxc5 allowing ...Nxc3 Rxc3 bxc5 with a comfortable Black "
                        "center"
                    ),
                    "uk_label": "Побити dxc5, дозволяючи чорним зручні розміни ...Nxc3",
                    "en_exp": (
                        "Bxe7 first avoids tactical intermezzos and keeps White's pieces "
                        "super coordinated."
                    ),
                    "uk_exp": (
                        "Спершу Bxe7 уникає проміжного ...Nxc3 і зберігає ініціативу "
                        "білих."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_5",
            "idx": 4,
            "fen": "r1bq1rk1/p3bppp/1pn5/3p4/3P4/3B1N2/PP3PPP/R1BQR1K1 w - - 0 12",
            "rating": 1510,
            "tags": ["hanging_pawns", "c_file", "piece_activity"],
            "en_prompt": (
                "QGD Semi-Tarrasch! After Nxd5 exd5, Black's d5 pawn is isolated while "
                "White has open c- and e-files."
            ),
            "uk_prompt": (
                "Напівтарраш після Nxd5 exd5! У білих відкриті лінії c і e. Оберіть "
                "активний план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Pin the c6 knight or seize the c-file (Bb5 or Bf4/Rc1) before Black "
                "coordinates."
            ),
            "uk_hint": "Зв'яжіть коня c6 ходом Bb5 або активуйте фігури по центру!",
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c6", "b5", "e5", "c1"],
            "safety_ucis": ["d3b5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d3b5",
                    "refutation_uci": [],
                    "en_label": (
                        "Attack c6 with tempo via Bb5! (preparing Ne5 or Qa4) targeting "
                        "Black's queenside"
                    ),
                    "uk_label": "Атакувати c6 із темпом ходом Bb5! (готуючи Ne5 або Qa4)",
                    "en_exp": (
                        "Bb5 forces ...Bd7 or ...Nb4 while White seizes the c-file and e5 "
                        "square."
                    ),
                    "uk_exp": (
                        "Bb5 виграє темп і відкриває білим контроль над вертикаллю c та "
                        "полем e5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d3h7",
                    "refutation_uci": ["g8h7"],
                    "en_label": (
                        "Sacrifice Bxh7+ without any knight able to check on g5 cleanly"
                    ),
                    "uk_label": "Пожертвувати Bxh7+ без достатніх ресурсів атаки",
                    "en_exp": "Bxh7+ Kxh7 Ng5+ Bxg5 leaves White simply down a piece!",
                    "uk_exp": "Bxh7+ Kxh7 Ng5+ Bxg5 залишає білих просто без фігури!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["c8g4"],
                    "en_label": (
                        "Play a slow ...a3 waiting move allowing Black to pin f3 with "
                        "...Bg4"
                    ),
                    "uk_label": "Зробити повільний хід a3, допускаючи активну зв'язку ...Bg4",
                    "en_exp": (
                        "Bb5 immediately takes the initiative instead of handing Black "
                        "free development."
                    ),
                    "uk_exp": (
                        "Bb5 одразу захоплює ініціативу, не даючи чорним розгорнути "
                        "фігури."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_5",
            "idx": 5,
            "fen": "r2q1rk1/pb1nbpp1/5n1p/2pp4/7B/2NBPN2/PP3PPP/2RQ1RK1 w - - 0 13",
            "rating": 1520,
            "tags": ["hanging_pawns", "central_duo", "prophylaxis"],
            "en_prompt": (
                "Pure Hanging Pawns (c5+d5)! Black threatens ...d4 or ...c4 + ...Qb6. How "
                "should White restrain the duo?"
            ),
            "uk_prompt": (
                "Чисті висячі пішаки (c5+d5)! Чорні готують прорив ...d4 або ...c4. Як "
                "білим стримати дует?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop calmly (Qe2 or Bb1/Bf5) aiming at d5 and c5 while blocking the "
                "...d4 advance!"
            ),
            "uk_hint": "Стримуйте прорив ...d4 і тисніть на c5/d5 ходом Qe2 (готуючи Rfd1)!",
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "equal",
            "key_squares": ["c5", "d5", "c4", "d4"],
            "safety_ucis": ["d1e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Connect rooks with Qe2! (preparing Rfd1 and Ba6) to blockade and "
                        "pressure the hanging duo"
                    ),
                    "uk_label": (
                        "З'єднати тури ходом Qe2! (готуючи Rfd1 і Ba6) для блокади й тиску "
                        "на висячі пішаки"
                    ),
                    "en_exp": (
                        "Qe2 enables Rfd1 opposing d5 and Ba6 to swap off the b7 bishop "
                        "protecting the duo."
                    ),
                    "uk_exp": (
                        "Qe2 готує Rfd1 проти d5 та Ba6 для усунення головного захисника "
                        "b7."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3a4",
                    "refutation_uci": ["c5c4"],
                    "en_label": "Jump Na4 hunting c5 right into Black's tempo advance ...c4!",
                    "uk_label": "Стрибнути Na4 на c5 просто під темпове ...c4!",
                    "en_exp": (
                        "Na4 c4 Bf5 allows Black to gain space and keep c4 well-supported."
                    ),
                    "uk_exp": (
                        "Na4 c4 допомагає чорним захопити простір із темпом проти слона "
                        "d3."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "h4f6",
                    "refutation_uci": ["d7f6"],
                    "en_label": (
                        "Trade Bxf6 handing Black the bishop pair right behind their "
                        "hanging pawns!"
                    ),
                    "uk_label": (
                        "Побити Bxf6, даруючи чорним пару слонів на підтримку висячих "
                        "пішаків!"
                    ),
                    "en_exp": (
                        "Never give the bishop pair to the owner of hanging pawns—their "
                        "central break becomes deadly!"
                    ),
                    "uk_exp": (
                        "Ніколи не віддавайте пару слонів стороні з висячими пішаками — її "
                        "прорив стає нищівним!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_5",
            "idx": 6,
            "fen": "r1bqkb1r/3n1ppp/p3pn2/1ppP4/4P3/2NB1N2/PP3PPP/R1BQK2R b KQkq - 0 10",
            "rating": 1520,
            "tags": ["hanging_pawns", "meran_break", "dynamic_mobilization"],
            "en_prompt": (
                "Meran Semi-Slav! White unleashed d5 against Black's ...c5. How must Black "
                "respond dynamically?"
            ),
            "uk_prompt": (
                "Меранський варіант! Білі просунули d5 у відповідь на ...c5. Як чорним "
                "відповідати?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Push ...c4! kicking White's d3 bishop and seizing dark squares before "
                "White captures dxe6!"
            ),
            "uk_hint": "Штовхніть ...c4!, відтісняючи слона d3 і захоплюючи поле c5 для коня!",
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "w",
            "key_squares": ["d5", "c5", "e6", "b4"],
            "safety_ucis": ["c5c4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c5c4",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter-advance ...c4! Bc2 exd5 seizing the c5 outpost and "
                        "kingside counterplay"
                    ),
                    "uk_label": (
                        "Контратакувати ...c4!, відтісняючи слона й відкриваючи коню "
                        "форпост c5"
                    ),
                    "en_exp": (
                        "...c4 gains vital tempo on d3 and clears c5 for the d7 knight!"
                    ),
                    "uk_exp": (
                        "...c4 виграє темп проти слона d3 і відкриває коню ідеальне поле "
                        "c5!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e6d5",
                    "refutation_uci": ["e4e5"],
                    "en_label": (
                        "Capture ...exd5 immediately letting White crash through with e5!"
                    ),
                    "uk_label": (
                        "Одразу побити ...exd5, дозволяючи білим розтрощити центр ходом "
                        "e5!"
                    ),
                    "en_exp": (
                        "...exd5 e5! kicks the f6 knight and launches a vicious central "
                        "attack."
                    ),
                    "uk_exp": (
                        "...exd5 e5! відкидає коня f6 і починає нищівну атаку в центрі."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f8e7",
                    "refutation_uci": ["d5e6"],
                    "en_label": (
                        "Develop quietly with ...Be7 letting White wreck Black's pawns via "
                        "dxe6 fxe6"
                    ),
                    "uk_label": (
                        "Спокійно зіграти ...Be7, дозволяючи dxe6 fxe6 з руйнуванням "
                        "пішаків"
                    ),
                    "en_exp": "...Be7 dxe6 fxe6 Ng5! creates immediate tactical havoc on e6!",
                    "uk_exp": "...Be7 dxe6 fxe6 Ng5! створює миттєву катастрофу на полі e6!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_5",
            "idx": 7,
            "fen": "r2q1rk1/pb1nbppp/1p2pn2/8/2PP4/2NB1N2/PB2QPPP/R4RK1 b - - 0 12",
            "rating": 1520,
            "tags": ["hanging_pawns", "white_hanging_duo", "mobilization"],
            "en_prompt": (
                "White now owns the c4-d4 hanging pawns! Black must prevent White's d4-d5 "
                "crush. Pick Black's best move."
            ),
            "uk_prompt": (
                "Тепер висячі пішаки c4-d4 у білих! Чорні мусять зупинити прорив d5. "
                "Оберіть хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your rooks (...Rc8 or ...Re8) to target c4 and control d5/e5 "
                "before White pushes d5!"
            ),
            "uk_hint": (
                "Поставте туру на c8 (...Rc8) проти пішака c4 і візьміть центр під "
                "контроль!"
            ),
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "w",
            "key_squares": ["c4", "d4", "d5", "e5"],
            "safety_ucis": ["a8c8"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a8c8",
                    "refutation_uci": [],
                    "en_label": (
                        "Put a rook opposite the hanging c4 pawn with ...Rc8! (preparing "
                        "...Qc7 and ...Rfd8)"
                    ),
                    "uk_label": (
                        "Поставити туру навпроти висячого пішака c4 ходом ...Rc8! (готуючи "
                        "...Qc7 і ...Rfd8)"
                    ),
                    "en_exp": (
                        "...Rc8 puts immediate pressure on c4 and deters White from "
                        "pushing d5 recklessly."
                    ),
                    "uk_exp": (
                        "...Rc8 створює прямий тиск на c4 і стримує центральний прорив "
                        "білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b7f3",
                    "refutation_uci": ["e2f3"],
                    "en_label": "Trade Black's priceless b7 bishop on f3 for a knight!",
                    "uk_label": "Віддати цінного слона b7 на f3 за коня!",
                    "en_exp": (
                        "...Bxf3 Qxf3 hands White an unstoppable bishop pair + mobile "
                        "hanging pawns!"
                    ),
                    "uk_exp": (
                        "...Bxf3 Qxf3 дарує білим пару слонів на підтримку висячих "
                        "пішаків!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e6e5",
                    "refutation_uci": ["d4e5"],
                    "en_label": "Push ...e5 prematurely dropping a central pawn!",
                    "uk_label": "Передчасно зіграти ...e5, втрачаючи центрального пішака!",
                    "en_exp": (
                        "...e5 dxe5 Ng4 Nd5 drops material and activates White's entire "
                        "army!"
                    ),
                    "uk_exp": "...e5 dxe5 віддає пішака й активізує всі фігури білих!",
                },
            ],
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_5",
            "idx": 8,
            "fen": "2r2rk1/pbqnbppp/1p2pn2/8/2PP4/2NB1N2/PB2QPPP/2RR2K1 b - - 4 14",
            "rating": 1520,
            "tags": ["hanging_pawns", "with_hanging", "sparring"],
            "en_prompt": (
                "Hanging Pawns Sparring (White): Mobilize your c4-d4 central duo with a "
                "well-timed d5 break and beat Stockfish!"
            ),
            "uk_prompt": (
                "Спаринг висячих пішаків (білі): мобілізуйте дует c4-d4 своєчасним "
                "проривом d5 і переможіть!"
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_5",
            "idx": 9,
            "fen": "r2qr1k1/pb1nbpp1/5n1p/2pp4/7B/2NBPN2/PP2QPPP/2RR2K1 b - - 3 14",
            "rating": 1530,
            "tags": ["hanging_pawns", "against_hanging", "sparring"],
            "en_prompt": (
                "Against Hanging Pawns (White): Provoke Black's c5-d5 duo to advance, "
                "seize the resulting holes, and convert!"
            ),
            "uk_prompt": (
                "Проти висячих пішаків (білі): змусьте дует c5-d5 посунутися, займіть "
                "дірки й виграйте!"
            ),
            "is_diagnostic": False,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_5",
            "idx": 10,
            "fen": "rnr3k1/p3qpp1/1p2b2p/2pp4/3P4/Q3PN2/PP3PPP/2R1KB1R w K - 2 14",
            "rating": 1530,
            "tags": ["hanging_pawns", "tartakower_sparring", "sparring"],
            "en_prompt": (
                "Hanging Pawns Sparring (White): Keep the c5-d5 duo under relentless file "
                "pressure and outplay Stockfish Lv 6!"
            ),
            "uk_prompt": (
                "Спаринг висячих пішаків (білі): тримайте c5-d5 під безперервним тиском і "
                "переграйте Lv 6!"
            ),
            "is_diagnostic": False,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_6",
            "idx": 1,
            "fen": "r1b1r1k1/1p2qppp/2p3n1/1P1p4/3Pn3/2NBPN2/2Q2PPP/1R3RK1 b - - 0 16",
            "rating": 1530,
            "tags": ["diagnostic_4_3", "carlsbad_b5", "minority_attack"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the favored "
                "side, and select Black's soundest response."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть перевагу "
                "й оберіть хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "w",
            "key_squares": ["c6", "b5", "c5", "e4"],
            "safety_ucis": ["c8g4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c8g4",
                    "refutation_uci": [],
                    "en_label": (
                        "Generate active kingside counterplay with ...Bg4! (or ...Bd7) "
                        "instead of passively defending c6"
                    ),
                    "uk_label": (
                        "Створити активну контргру ходом ...Bg4! замість пасивного захисту "
                        "c6"
                    ),
                    "en_exp": (
                        "...Bg4 challenges the f3 knight and creates kingside threats to "
                        "offset White's b5 pressure."
                    ),
                    "uk_exp": (
                        "...Bg4 створює конкретні загрози на королівському фланзі у "
                        "відповідь на b5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c6b5",
                    "refutation_uci": ["c3d5"],
                    "en_label": "Capture ...cxb5 allowing Nxd5 hitting queen and c7!",
                    "uk_label": "Побити ...cxb5, пропускаючи тактичний удар Nxd5!",
                    "en_exp": "...cxb5 Nxd5! forks Black's queen and threatens Nc7!",
                    "uk_exp": "...cxb5 Nxd5! атакує ферзя й загрожує вилкою Nc7!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c6c5",
                    "refutation_uci": ["c3d5"],
                    "en_label": "Push ...c5 dropping the d5 pawn cleanly!",
                    "uk_label": "Зіграти ...c5, просто віддаючи центрального пішака d5!",
                    "en_exp": "...c5?? Nxd5 drops d5 with tempo on the e7 queen!",
                    "uk_exp": "...c5?? Nxd5 віддає пішака d5 із темпом по ферзю e7!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_6",
            "idx": 2,
            "fen": "r2qnrk1/3nbppp/p2pb3/4p1P1/1p2P3/1N2BP2/PPPQN2P/2KR1B1R w - - 2 14",
            "rating": 1540,
            "tags": ["diagnostic_4_3", "najdorf_race", "pawn_storms"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose White's best plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть хід білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "initiative"],
            "favored_side": "equal",
            "key_squares": ["c4", "a4", "f4", "d5"],
            "safety_ucis": ["f3f4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3f4",
                    "refutation_uci": [],
                    "en_label": (
                        "Continue the kingside storm with f4! (preparing f5) keeping "
                        "maximum attacking tempo"
                    ),
                    "uk_label": (
                        "Продовжити штурм ходом f4! (готуючи f5), підтримуючи максимальний "
                        "темп атаки"
                    ),
                    "en_exp": (
                        "f4 opens lines on the kingside while Black's pieces are still "
                        "pushed back on e8/d7."
                    ),
                    "uk_exp": (
                        "f4 розкриває королівський фланг, доки чорні фігури відтіснені "
                        "назад."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d2b4",
                    "refutation_uci": ["d6d5"],
                    "en_label": (
                        "Grab the b4 pawn with Qxb4 walking straight into Black's central "
                        "counterstrike ...d5!"
                    ),
                    "uk_label": "Жадібно побити Qxb4 просто під центральний контрудар ...d5!",
                    "en_exp": (
                        "Qxb4?? d5! unleashes the e7 bishop against the queen and blows "
                        "open White's king!"
                    ),
                    "uk_exp": (
                        "Qxb4?? d5! відкриває слона e7 по білому ферзю й розриває центр!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c1b1",
                    "refutation_uci": ["a6a5"],
                    "en_label": (
                        "Slow down with Kb1 allowing Black's ...a5-a4 avalanche to arrive "
                        "first"
                    ),
                    "uk_label": "Сповільнитися ходом Kb1, віддаючи чорним темп на ...a5-a4",
                    "en_exp": (
                        "In a direct race, f4 keeps the initiative firmly in White's "
                        "hands."
                    ),
                    "uk_exp": "У прямій гонці f4 утримує ініціативу в руках білих.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_6",
            "idx": 3,
            "fen": "r2qr1k1/pp1bbpp1/2n2n1p/3p4/Q2N4/2N1B1P1/PP2PPBP/R2R2K1 b - - 5 13",
            "rating": 1530,
            "tags": ["diagnostic_4_3", "tarrasch_iqp", "counterplay"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the side "
                "favored, and choose Black's best move."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть перевагу "
                "й оберіть хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d4", "d5", "b4", "e4"],
            "safety_ucis": ["c6a5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c6a5",
                    "refutation_uci": [],
                    "en_label": (
                        "Counterattack White's queen and aim for c4 via ...Na5! keeping "
                        "IQP piece activity alive"
                    ),
                    "uk_label": (
                        "Контратакувати ферзя і націлитися на c4 ходом ...Na5!, "
                        "підтримуючи активність ІФП"
                    ),
                    "en_exp": (
                        "...Na5 gains a tempo on the a4 queen and eyes the juicy c4 "
                        "outpost."
                    ),
                    "uk_exp": "...Na5 виграє темп проти ферзя й націлюється на форпост c4.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c6d4",
                    "refutation_uci": ["a4d4"],
                    "en_label": (
                        "Trade ...Nxd4 Qxd4 helping White simplify and attack d5 cleanly"
                    ),
                    "uk_label": "Побити ...Nxd4 Qxd4, допомагаючи білим спростити гру проти d5",
                    "en_exp": (
                        "Trading minor pieces voluntarily when holding an IQP leads "
                        "straight into a grim endgame."
                    ),
                    "uk_exp": (
                        "Добровільний розмін легких фігур в ІФП веде до важкого ендшпілю."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e7f8",
                    "refutation_uci": ["d4c6"],
                    "en_label": (
                        "Retreat passively ...Bf8 allowing Nxc6 Bxc6 Qd4 with a crushing "
                        "blockade"
                    ),
                    "uk_label": (
                        "Пасивно відійти ...Bf8, дозволяючи білим зацементувати блокаду d4"
                    ),
                    "en_exp": "Passive defense lets White win the d5 pawn effortlessly.",
                    "uk_exp": (
                        "Пасивна оборона дозволяє білим легко виграти ізольований пішак "
                        "d5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_6",
            "idx": 4,
            "fen": (
                "r3k2r/pp1bbppp/1q2p1n1/n2pP3/2pP4/P1P2NP1/1P2BP1P/R1BQRNK1 b kq - 0 12"
            ),
            "rating": 1530,
            "tags": ["diagnostic_4_3", "french_closed", "queenside_clamp"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and pick Black's thematic plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["b3", "h5", "f5", "c4"],
            "safety_ucis": ["a5b3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a5b3",
                    "refutation_uci": [],
                    "en_label": (
                        "Invade ...Nb3! Rb1 Ba4 clamping down on White's queenside squares "
                        "and tying down the a1 rook"
                    ),
                    "uk_label": (
                        "Вторгнутися ...Nb3! Rb1 Ba4, сковуючи ферзевий фланг білих і туру "
                        "a1"
                    ),
                    "en_exp": (
                        "...Nb3 exploits the permanent b3 hole created by c4 and ties down "
                        "White's queenside."
                    ),
                    "uk_exp": (
                        "...Nb3 використовує вічну дірку b3 після c4 і паралізує ферзевий "
                        "фланг білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e8g8",
                    "refutation_uci": ["h2h4"],
                    "en_label": (
                        "Castle straight into White's kingside pawn storm (h4-h5) before "
                        "creating queenside counterplay"
                    ),
                    "uk_label": (
                        "Рокіруватися під атаку білих h4-h5 без контргри на ферзевому "
                        "фланзі"
                    ),
                    "en_exp": (
                        "...Nb3 first creates immediate queenside pressure before "
                        "committing the king."
                    ),
                    "uk_exp": (
                        "Спершу ...Nb3 створює реальну контргру, не поспішаючи з "
                        "рокіруванням під атаку."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f7f6",
                    "refutation_uci": ["e5f6"],
                    "en_label": "Open the center with ...f6 while Black's king is still on e8",
                    "uk_label": "Розкрити центр ходом ...f6 при королі на e8",
                    "en_exp": (
                        "...f6 exf6 gxf6 weakens e6 and opens the e-file straight onto "
                        "Black's king."
                    ),
                    "uk_exp": (
                        "...f6 exf6 відкриває вертикаль e просто на нерокірованого короля "
                        "чорних."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_6",
            "idx": 5,
            "fen": (
                "r1bq1rk1/ppp1n1bp/3p1np1/2PPp3/4Pp2/2NN1P2/PP1BB1PP/R2Q1RK1 b - - 0 13"
            ),
            "rating": 1540,
            "tags": ["diagnostic_4_3", "kid_classic_race", "pawn_chains"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose Black's thematic plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["c5", "g5", "g4", "c7"],
            "safety_ucis": ["g6g5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g6g5",
                    "refutation_uci": [],
                    "en_label": (
                        "Launch the thematic kingside storm with ...g5! (preparing ...Ng6, "
                        "...Rf7, ...g4)"
                    ),
                    "uk_label": (
                        "Розпочати тематичний штурм ...g5! (готуючи ...Ng6, ...Rf7 і "
                        "...g4)"
                    ),
                    "en_exp": (
                        "In the locked KID chain, ...g5-g4 is Black's lifeblood "
                        "counterplay against White's c5-cxd6."
                    ),
                    "uk_exp": (
                        "У закритому староіндійському ланцюзі ...g5-g4 — головна ударна "
                        "сила чорних."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d6c5",
                    "refutation_uci": ["d3c5"],
                    "en_label": (
                        "Capture ...dxc5 letting White's knight jump into c5 and e6 with "
                        "crushing dominance!"
                    ),
                    "uk_label": "Побити ...dxc5, впускаючи білого коня на c5 та e6!",
                    "en_exp": (
                        "...dxc5 Nxc5 destroys Black's queenside defense and gives White "
                        "the e6 square!"
                    ),
                    "uk_exp": (
                        "...dxc5 Nxc5 руйнує оборону ферзевого флангу й віддає поле e6!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c7c6",
                    "refutation_uci": ["c5d6"],
                    "en_label": "Undermine on White's stronger queenside with ...c6",
                    "uk_label": "Підривати на сильнішому фланзі білих ходом ...c6",
                    "en_exp": (
                        "...c6 cxd6 Qxd6 dxc6 opens the c- and d-files directly in White's "
                        "favor!"
                    ),
                    "uk_exp": (
                        "...c6 cxd6 відкриває вертикалі на ферзевому фланзі на користь "
                        "білих!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_6",
            "idx": 6,
            "fen": "r1bqr1k1/pp3pbp/3p1n2/2pPn1p1/P3P3/2N5/1PQNBPPP/R1B2RK1 w - - 0 13",
            "rating": 1540,
            "tags": ["diagnostic_4_3", "benoni_g5", "space_control"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose White's calm plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["f5", "c4", "e4", "g5"],
            "safety_ucis": ["d2f3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d2f3",
                    "refutation_uci": [],
                    "en_label": (
                        "Challenge the e5 knight immediately with Nf3! (or Ra3/Nd1) "
                        "exploiting the f5/h5 holes left by ...g5"
                    ),
                    "uk_label": (
                        "Кинути виклик коню e5 ходом Nf3!, використовуючи ослаблені поля "
                        "після ...g5"
                    ),
                    "en_exp": (
                        "Nf3 forces Black to concede the e5 outpost or trade into a "
                        "weakened kingside structure."
                    ),
                    "uk_exp": (
                        "Nf3 позбавляє чорних опори на e5 і підкреслює ослаблення після "
                        "...g5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["g5f4"],
                    "en_label": (
                        "Push f4 opening the g-file and e5 square straight into Black's "
                        "pieces!"
                    ),
                    "uk_label": "Штовхнути f4, відкриваючи лінію g і поле e5 для чорних фігур!",
                    "en_exp": (
                        "f4 gxf4 lets Black cement e5 forever and attack down the g-file!"
                    ),
                    "uk_exp": "f4 gxf4 цементує поле e5 для чорних і відкриває їм лінію g!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b2b3",
                    "refutation_uci": ["g5g4"],
                    "en_label": "Play passively with b3 allowing ...g4 and ...Nh5-f4",
                    "uk_label": "Пасивно зіграти b3, допускаючи накат ...g4 та ...Nh5-f4",
                    "en_exp": (
                        "Nf3 directly challenges Black's active e5 knight instead of "
                        "drifting."
                    ),
                    "uk_exp": "Nf3 одразу б'є по головній активній фігурі чорних на e5.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_6",
            "idx": 7,
            "fen": "r4rk1/pp1bqppp/2n1p3/1BPp4/3Pn3/2N2N2/PP3PPP/2RQ1RK1 b - - 3 12",
            "rating": 1540,
            "tags": ["diagnostic_4_3", "panov_c5", "central_break"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and pick Black's best plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["e4", "c5", "b5", "e5"],
            "safety_ucis": ["e4c3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e4c3",
                    "refutation_uci": [],
                    "en_label": (
                        "Trade ...Nxc3 Rxc3 and prepare ...f6/...e5 (or ...a6) to strike "
                        "White's d4-c5 chain"
                    ),
                    "uk_label": (
                        "Побити ...Nxc3 Rxc3 і підготувати ...f6/...e5 проти пішакового "
                        "ланцюга білих"
                    ),
                    "en_exp": (
                        "...Nxc3 avoids losing space and opens the way for Black's "
                        "thematic central counter ...e5."
                    ),
                    "uk_exp": (
                        "...Nxc3 спрощує тиск і готує центральний контрудар ...f6/...e5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e6e5",
                    "refutation_uci": ["c3d5"],
                    "en_label": "Push ...e5 immediately dropping the d5 pawn!",
                    "uk_label": "Штовхнути ...e5 одразу, втрачаючи пішака d5!",
                    "en_exp": "...e5?? Nxd5 drops the d5 pawn with tempo on Black's queen!",
                    "uk_exp": "...e5?? Nxd5 втрачає пішака d5 із темпом на ферзя!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["d1a4"],
                    "en_label": "Play ...b6 overlooking White's double attack Qa4 on c6!",
                    "uk_label": "Зіграти ...b6, пропустивши подвійний удар Qa4 на c6!",
                    "en_exp": (
                        "...b6 Qa4! pins and overloads Black's c6 knight and queenside!"
                    ),
                    "uk_exp": "...b6 Qa4! зв'язує і перевантажує коня c6!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_3_6",
            "idx": 8,
            "fen": "r1b2rk1/pp2bppp/2n1pn2/q7/2B2B2/P1N1PN2/1PQ2PPP/3RK2R b K - 0 12",
            "rating": 1540,
            "tags": ["diagnostic_4_3", "qgd_open_d_file", "central_control"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose Black's cleanest reply."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["e5", "c5", "d1", "b4"],
            "safety_ucis": ["e6e5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e6e5",
                    "refutation_uci": [],
                    "en_label": (
                        "Claim central space with tempo via ...e5! freeing the c8 bishop "
                        "and contesting d4"
                    ),
                    "uk_label": (
                        "Захопити простір із темпом ...e5!, звільняючи слона c8 і борючись "
                        "за центр"
                    ),
                    "en_exp": (
                        "...e5 gains a tempo on the f4 bishop and brings Black's c8 bishop "
                        "cleanly into the game."
                    ),
                    "uk_exp": "...e5 відтісняє слона f4 і миттєво активізує слона c8.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["e1g1"],
                    "en_label": (
                        "Play ...b6 leaving the c6 knight exposed on the a4-e8 diagonal"
                    ),
                    "uk_label": "Зіграти ...b6, залишаючи коня c6 вразливим на діагоналі",
                    "en_exp": (
                        "...e5 is far stronger, seizing central space with tempo "
                        "immediately."
                    ),
                    "uk_exp": "...e5 набагато сильніше — одразу бере центр і темп.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6d5",
                    "refutation_uci": ["c4d5"],
                    "en_label": "Jump ...Nd5 walking into Bxd5 exd5 Rxd5!",
                    "uk_label": "Стрибнути ...Nd5 під втрату пішака Bxd5 exd5 Rxd5!",
                    "en_exp": (
                        "...Nd5 Bxd5 exd5 Rxd5 wins a clean central pawn with tempo on "
                        "Black's queen!"
                    ),
                    "uk_exp": (
                        "...Nd5 Bxd5 exd5 Rxd5 чисто виграє центрального пішака з темпом!"
                    ),
                },
            ],
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_6",
            "idx": 9,
            "fen": "r2q1rk1/1p2ppbp/2bp2p1/p1n5/2P1P3/1PN1BP2/P2QB1PP/R4RK1 w - - 3 15",
            "rating": 1540,
            "tags": ["diagnostic_4_3", "maroczy_sparring", "sparring"],
            "en_prompt": (
                "Diagnostic Space & Structure Sparring: Convert your Maróczy space "
                "advantage vs Stockfish Lv 6 with zero hints."
            ),
            "uk_prompt": (
                "Діагностичний спаринг структури й простору: реалізуйте кільце Мароці "
                "проти Lv 6 без підказок."
            ),
            "is_diagnostic": True,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_6",
            "idx": 10,
            "fen": "r1bqrbk1/p4pp1/2p2n1p/3p4/N7/4B1P1/PP2PPBP/2RQ1RK1 b - - 1 14",
            "rating": 1550,
            "tags": ["diagnostic_4_3", "hanging_pawns_sparring", "sparring"],
            "en_prompt": (
                "Diagnostic Space & Structure Sparring: Target Black's hanging c6-d5 pawns "
                "and win cleanly vs Stockfish Lv 6."
            ),
            "uk_prompt": (
                "Діагностичний спаринг структури: тисніть на пішаки c6-d5 і переможіть Lv "
                "6 без підказок."
            ),
            "is_diagnostic": True,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_6",
            "idx": 11,
            "fen": "r3r1k1/1p1bqppp/2p3n1/1P1p4/3Pn3/2NBPN2/2Q2PPP/1R3RK1 w - - 1 17",
            "rating": 1550,
            "tags": ["diagnostic_4_3", "carlsbad_sparring", "sparring"],
            "en_prompt": (
                "Diagnostic Space & Structure Sparring: Complete your Carlsbad minority "
                "attack and win cleanly vs Stockfish Lv 6."
            ),
            "uk_prompt": (
                "Діагностичний спаринг структури: завершіть атаку меншості в Карлсбаді "
                "проти Lv 6 без підказок."
            ),
            "is_diagnostic": True,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_3_6",
            "idx": 12,
            "fen": (
                "r1bq1rk1/ppp3bp/3p1nn1/1NPPp1p1/4Pp2/3N1P2/PP1BB1PP/2RQ1RK1 b - - 3 15"
            ),
            "rating": 1560,
            "tags": ["diagnostic_4_3", "kid_sparring", "sparring"],
            "en_prompt": (
                "Diagnostic Space & Structure Sparring: Break through on the queenside in "
                "this KID chain battle vs Stockfish Lv 6!"
            ),
            "uk_prompt": (
                "Діагностичний спаринг структури: прорвіться на ферзевому фланзі у "
                "староіндійській проти Lv 6!"
            ),
            "is_diagnostic": True,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 1,
            "fen": "2r3k1/1p3ppp/p3p3/3p4/3P4/P3P3/1P3PPP/2RR2K1 w - - 0 22",
            "rating": 1520,
            "tags": ["open_file", "rook_battery", "key_files"],
            "en_prompt": (
                "Open File Invasion: Black's c8 rook is undefended! Seize the c-file "
                "cleanly."
            ),
            "uk_prompt": (
                "Захоплення відкритої вертикалі: чорна тура c8 без захисту! Захопіть "
                "вертикаль c."
            ),
            "en_hint": "Capture the undefended c8 rook immediately with Rxc8.",
            "uk_hint": "Заберіть незахищену туру на c8 ходом Rxc8.",
            "solution": ["c1c8"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 2,
            "fen": "r4rk1/pp3ppp/2p5/8/8/2P5/PP3PPP/2R1R1K1 w - - 0 20",
            "rating": 1530,
            "tags": ["seventh_rank", "open_file", "rook_invasion"],
            "en_prompt": (
                "7th-Rank Invasion: White controls the open e-file. Invade the 7th rank "
                "targeting b7!"
            ),
            "uk_prompt": (
                "Вторгнення на 7-му горизонталь: білі контролюють вертикаль e. Вривайтеся "
                "на 7-му горизонталь!"
            ),
            "en_hint": "Plant your e1 rook directly on the 7th rank (Re7) hitting b7.",
            "uk_hint": "Поставте туру з e1 на 7-му горизонталь (Re7), атакуючи пішака b7.",
            "solution": ["e1e7"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 3,
            "fen": "2r2rk1/pp2qppp/4p3/3p4/3P4/2Q1P3/PP3PPP/2R2RK1 w - - 0 18",
            "rating": 1540,
            "tags": ["open_file", "queen_rook_battery", "overloading"],
            "en_prompt": (
                "Battery Overload: White's queen and rook double on the c-file. Exploit "
                "the back rank (3-ply)!"
            ),
            "uk_prompt": (
                "Перевантаження батареєю: ферзь і тура білих на вертикалі c. Використайте "
                "слабкість 8-ї горизонталі!"
            ),
            "en_hint": (
                "Capture Qxc8! After ...Rxc8 Rxc8+ White wins the exchange and dominates "
                "the back rank."
            ),
            "uk_hint": (
                "Бийте Qxc8! Після ...Rxc8 Rxc8+ білі виграють туру й панують по 8-й "
                "горизонталі."
            ),
            "solution": ["c3c8", "f8c8", "c1c8"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 4,
            "fen": "3r2k1/1p3ppp/p7/8/8/P7/1P2RPPP/3R2K1 w - - 0 24",
            "rating": 1530,
            "tags": ["open_file", "back_rank", "rook_invasion"],
            "en_prompt": (
                "Back-Rank Penetration: Black's d8 rook is the sole back-rank defender. "
                "Deliver checkmate!"
            ),
            "uk_prompt": (
                "Прорив по вертикалі d: тура d8 — єдиний захисник 8-ї горизонталі. "
                "Поставте мат!"
            ),
            "en_hint": "Capture Rxd8# right down the open d-file!",
            "uk_hint": "Заберіть туру ходом Rxd8# просто по відкритій вертикалі d!",
            "solution": ["d1d8"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 5,
            "fen": "1r3rk1/p4ppp/2p5/8/2B5/8/PP3PPP/3RR1K1 w - - 0 21",
            "rating": 1540,
            "tags": ["seventh_rank", "open_file", "f7_target"],
            "en_prompt": (
                "7th-Rank Pressure: Pair your open-file rook with the c4 bishop to hammer "
                "f7 and a7!"
            ),
            "uk_prompt": (
                "Тиск по 7-й горизонталі: об'єднайте туру на 7-й горизонталі зі слоном c4 "
                "проти f7!"
            ),
            "en_hint": (
                "Invade the 7th rank with Re7 (or Rd7) creating an unstoppable double "
                "attack on f7!"
            ),
            "uk_hint": (
                "Вривайтеся на 7-му горизонталь ходом Re7 (або Rd7), створюючи загрозу на "
                "f7!"
            ),
            "solution": ["e1e7"],
            "alt_moves": ["d1d7"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 6,
            "fen": "3r1rk1/pp3ppp/2p5/8/8/2P5/PP2RPPP/4R1K1 w - - 0 21",
            "rating": 1550,
            "tags": ["open_file", "rook_battery", "back_rank"],
            "en_prompt": (
                "Doubled Rook Battery: White's doubled e-file rooks overwhelm Black's back "
                "rank (3-ply)!"
            ),
            "uk_prompt": (
                "Подвоєні тури по лінії e: прорвіть 8-му горизонталь чорних (3 півходи)!"
            ),
            "en_hint": (
                "Invade with Re8! After ...Rxe8 Rxe8+ Black loses material on the back "
                "rank."
            ),
            "uk_hint": (
                "Вторгніться ходом Re8! Після ...Rxe8 Rxe8+ білі домінують по 8-й "
                "горизонталі."
            ),
            "solution": ["e2e8", "d8e8", "e1e8"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 7,
            "fen": "r4rk1/1p2bppp/p2p4/8/4N3/8/PPP2PPP/2R1R1K1 b - - 0 19",
            "rating": 1540,
            "tags": ["open_file", "contesting_file", "key_files"],
            "en_prompt": (
                "Contest the Open File: Never concede the c-file without a fight! "
                "Challenge White's c1 rook."
            ),
            "uk_prompt": (
                "Боротьба за відкриту вертикаль: не віддавайте лінію c без бою! Оскаржіть "
                "туру c1."
            ),
            "en_hint": (
                "Place a rook on c8 (...Rfc8 or ...Rac8) to contest the open c-file "
                "immediately."
            ),
            "uk_hint": (
                "Поставте туру на c8 (...Rfc8 або ...Rac8), щоб оскаржити відкриту "
                "вертикаль c."
            ),
            "solution": ["f8c8"],
            "alt_moves": ["a8c8"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 8,
            "fen": "2r3k1/pp1R1ppp/4p3/8/8/4P3/PP3PPP/2R3K1 w - - 0 24",
            "rating": 1540,
            "tags": ["open_file", "seventh_rank", "mating_net"],
            "en_prompt": (
                "7th Rank + Open File: White's d7 rook cuts off the king. Finish with the "
                "c-file rook!"
            ),
            "uk_prompt": (
                "7-ма горизонталь + відкрита лінія: тура d7 відрізала короля. Завершіть "
                "матом по лінії c!"
            ),
            "en_hint": "Capture Black's c8 rook with Rxc8#!",
            "uk_hint": "Заберіть чорну туру на c8 із матом Rxc8#!",
            "solution": ["c1c8"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 9,
            "fen": "5rk1/pp2Rppp/2p5/8/8/2P5/PP3PPP/4R1K1 w - - 0 25",
            "rating": 1530,
            "tags": ["seventh_rank", "harvesting_pawns", "pigs_on_seventh"],
            "en_prompt": (
                "Harvest on the 7th: White's rook already owns the 7th rank. Scoop up the "
                "undefended b7 pawn!"
            ),
            "uk_prompt": (
                "Урожай на 7-й горизонталі: біла тура вже на e7. Заберіть незахищеного "
                "пішака b7!"
            ),
            "en_hint": "Capture Rxb7 while keeping your rook active on the 7th rank.",
            "uk_hint": "Заберіть пішака ходом Rxb7, зберігаючи туру на 7-й горизонталі.",
            "solution": ["e7b7"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 10,
            "fen": "2r2rk1/1p3ppp/p3p3/3p4/3P4/P3PN2/1P3PPP/R4RK1 w - - 0 18",
            "rating": 1530,
            "tags": ["open_file", "contesting_file", "prophylaxis"],
            "en_prompt": (
                "Seize the Only Open File: Black has a rook on c8. Contest the c-file "
                "immediately!"
            ),
            "uk_prompt": (
                "Боротьба за єдину відкриту лінію: чорна тура на c8. Негайно оскаржіть "
                "вертикаль c!"
            ),
            "en_hint": (
                "Bring a rook to c1 (Rfc1 or Rac1) so Black never gets uncontested control "
                "of c2."
            ),
            "uk_hint": (
                "Поставте туру на c1 (Rfc1 або Rac1), щоб не віддати лінію c супернику."
            ),
            "solution": ["f1c1"],
            "alt_moves": ["a1c1"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 11,
            "fen": "r4rk1/pp2qppp/2p5/3n4/8/2N5/PP2QPPP/R3R1K1 w - - 0 18",
            "rating": 1560,
            "tags": ["open_file", "e_file_pin", "tactical_penetration"],
            "en_prompt": (
                "Open e-File Pin: Black's e7 queen is pinned to the e8/f8 back rank? "
                "Exploit the open e-file (3-ply)!"
            ),
            "uk_prompt": (
                "Відкрита вертикаль e: використайте активність по лінії e та неточність "
                "коня d5 (3 півходи)!"
            ),
            "en_hint": (
                "Capture Nxd5! If ...Qxe2 then Rxe2 recovers the queen while staying a "
                "piece ahead!"
            ),
            "uk_hint": "Бийте Nxd5! Після ...Qxe2 Rxe2 білі залишаються із зайвою фігурою!",
            "solution": ["c3d5", "e7e2", "e1e2"],
            "alt_moves": ["e2e7"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_1",
            "idx": 12,
            "fen": "1r4k1/p4ppp/2p5/3p4/3P4/2P5/P3RPPP/4R1K1 w - - 0 24",
            "rating": 1550,
            "tags": ["open_file", "back_rank_mate", "doubled_rooks"],
            "en_prompt": (
                "Open e-File Mate: White's doubled rooks own the open e-file. Deliver "
                "forced back-rank mate (3-ply)!"
            ),
            "uk_prompt": (
                "Мат по вертикалі e: подвоєні тури білих панують по лінії e. Форсуйте мат "
                "(3 півходи)!"
            ),
            "en_hint": "Play Re8+! After ...Rxe8 Rxe8# it's checkmate on the back rank.",
            "uk_hint": "Грайте Re8+! Після ...Rxe8 Rxe8# чорний король отримує мат.",
            "solution": ["e2e8", "b8e8", "e1e8"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 1,
            "fen": "r1bqk2r/ppp2ppp/2n2n2/3pp3/1bB1P3/2P2N2/PP1P1PPP/RNBQ1RK1 w kq - 0 6",
            "rating": 1520,
            "tags": ["lead_in_development", "opening_center", "uncastled_king"],
            "en_prompt": (
                "Open the Center: White is castled while Black's king sits on e8 and b4 "
                "bishop hangs. Strike!"
            ),
            "uk_prompt": (
                "Розкрийте центр: білі рокіровані, король чорних на e8, слон b4 "
                "незахищений. Вдарте зараз!"
            ),
            "en_hint": "Capture exd5 Nxd5 and exploit the hanging b4 bishop with cxb4!",
            "uk_hint": "Побийте exd5 Nxd5 і заберіть незахищеного слона ходом cxb4!",
            "solution": ["e4d5", "f6d5", "c3b4"],
            "alt_moves": ["d1a4"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 2,
            "fen": "r1bqk2r/pppp1ppp/2n5/2b1n3/2B5/5N2/PPP2PPP/RNBQR1K1 w kq - 0 7",
            "rating": 1530,
            "tags": ["lead_in_development", "open_e_file", "uncastled_king"],
            "en_prompt": (
                "Punish Slow Castling: White's rook already owns the e-file while Black's "
                "king is on e8 (3-ply)!"
            ),
            "uk_prompt": (
                "Покарання за затримку рокірування: біла тура вже на e1, король чорних на "
                "e8 (3 півходи)!"
            ),
            "en_hint": "Capture Nxe5! After ...Nxe5 Rxe5+ White forks the king and c5 bishop!",
            "uk_hint": (
                "Бийте Nxe5! Після ...Nxe5 Rxe5+ білі ставлять вилку на короля й слона c5!"
            ),
            "solution": ["f3e5", "c6e5", "e1e5"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 3,
            "fen": "r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/2P2N2/PP1P1PPP/RNBQK2R w KQkq - 1 5",
            "rating": 1510,
            "tags": ["lead_in_development", "center_strike", "italian"],
            "en_prompt": (
                "Seize the Center with Tempo: Rip open central lines immediately attacking "
                "Black's c5 bishop!"
            ),
            "uk_prompt": "Захопіть центр із темпом: негайно розкрийте лінії ударом по слону c5!",
            "en_hint": "Push d4! attacking c5 and e5 simultaneously to seize the initiative.",
            "uk_hint": "Штовхніть d4!, атакуючи c5 та e5 одночасно й перехоплюючи ініціативу.",
            "solution": ["d2d4"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 4,
            "fen": "r1bqk2r/ppp2ppp/2n5/3np3/2B5/5N2/PPP2PPP/RNBQ1RK1 w kq - 0 8",
            "rating": 1530,
            "tags": ["lead_in_development", "open_e_file", "pin"],
            "en_prompt": (
                "Exploit the Open e-File: White is castled; Black's e5 pawn and e8 king "
                "sit on the open file!"
            ),
            "uk_prompt": (
                "Використайте вертикаль e: білі рокіровані, а пішак e5 і король чорних на "
                "відкритій лінії!"
            ),
            "en_hint": (
                "Place your rook on e1 (Re1) pinning e5 to the uncastled king and "
                "threatening Nxe5!"
            ),
            "uk_hint": "Поставте туру на e1 (Re1), зв'язуючи e5 із нерокірованим королем!",
            "solution": ["f1e1"],
            "alt_moves": ["d1e2"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 5,
            "fen": "r1bqk2r/ppp2ppp/2n2n2/2b1p3/4P3/2NP1N2/PPP2PPP/R1BQR1K1 b kq - 0 8",
            "rating": 1520,
            "tags": ["lead_in_development", "king_safety", "consolidation"],
            "en_prompt": (
                "Neutralize Enemy Development: White's rook just arrived on e1. Get your "
                "king to safety now!"
            ),
            "uk_prompt": (
                "Нейтралізуйте розвиток суперника: біла тура вийшла на e1. Негайно "
                "убезпечте короля!"
            ),
            "en_hint": (
                "Castle kingside (...O-O) immediately so e-file tactics never materialize."
            ),
            "uk_hint": (
                "Зробіть коротку рокіровку (...O-O) негайно, прибираючи короля з вертикалі "
                "e."
            ),
            "solution": ["e8g8"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 6,
            "fen": "r1b1k2r/ppppqppp/2n2n2/2b5/2B5/5N2/PPP2PPP/RNBQR1K1 w kq - 2 8",
            "rating": 1540,
            "tags": ["lead_in_development", "pin_on_e_file", "initiative"],
            "en_prompt": (
                "Pile Onto the Uncastled King: Black's queen sits on e7 in front of the e8 "
                "king. Develop with maximum punch!"
            ),
            "uk_prompt": (
                "Тиск на нерокірованого короля: ферзь e7 перед королем e8. Розвивайтеся з "
                "максимальним тиском!"
            ),
            "en_hint": (
                "Pin the f6 knight with Bg5 (or develop Nc3) intensifying the e-file "
                "pressure!"
            ),
            "uk_hint": (
                "Зв'яжіть коня f6 ходом Bg5 (або виведіть Nc3), посилюючи тиск по центру!"
            ),
            "solution": ["c1g5"],
            "alt_moves": ["b1c3"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 7,
            "fen": "r1bqk2r/ppp2ppp/2n5/2b1p3/2BpP3/5N2/PPP2PPP/RNBQR1K1 w kq - 0 8",
            "rating": 1540,
            "tags": ["lead_in_development", "undermining_center", "initiative"],
            "en_prompt": (
                "Blast Open the Center: White is fully mobilized while Black's king stays "
                "on e8. Undermine d4!"
            ),
            "uk_prompt": (
                "Підірвіть центр: білі рокіровані, а король чорних на e8. Розкрийте лінії "
                "ходом c3!"
            ),
            "en_hint": (
                "Play c3! challenging d4 to open the c-, d-, and e-files against Black's "
                "uncastled king."
            ),
            "uk_hint": (
                "Зіграйте c3!, розкриваючи центральні вертикалі проти нерокірованого "
                "короля чорних."
            ),
            "solution": ["c2c3"],
            "alt_moves": ["f3g5"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 8,
            "fen": "r2qk2r/ppp2ppp/2n2n2/2b1p1B1/4P3/2NP4/PPP2PPP/R2Q1RK1 w kq - 2 9",
            "rating": 1550,
            "tags": ["lead_in_development", "outpost_pin", "f6_overload"],
            "en_prompt": (
                "Exploit the Pin Before Castling: Black's f6 knight is pinned to the queen "
                "while the king is on e8!"
            ),
            "uk_prompt": (
                "Використайте зв'язку до рокірування: чорний кінь f6 зв'язаний із ферзем!"
            ),
            "en_hint": "Jump Nd5! piling directly onto the pinned f6 knight!",
            "uk_hint": "Стрибніть Nd5!, створюючи подвійний удар на зв'язаного коня f6!",
            "solution": ["c3d5"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 9,
            "fen": "r1bqk2r/pppp1ppp/2n5/4p3/1bB1n3/5N2/PPPP1PPP/RNBQR1K1 w kq - 0 6",
            "rating": 1530,
            "tags": ["lead_in_development", "open_e_file", "winning_material"],
            "en_prompt": (
                "Open e-File Punishment: Black's e4 knight sits loose on the open e-file. "
                "Punish it immediately!"
            ),
            "uk_prompt": (
                "Покарання по лінії e: чорний кінь e4 без захисту на відкритій вертикалі "
                "e. Покарайте чорних!"
            ),
            "en_hint": "Capture Rxe4! winning the undefended knight with tempo!",
            "uk_hint": "Заберіть незахищеного коня ходом Rxe4!",
            "solution": ["e1e4"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 10,
            "fen": "r1bqk2r/pp3ppp/2n1pn2/2pp4/1bPP4/2N1PN2/PP3PPP/R1BQKB1R w KQkq - 0 7",
            "rating": 1530,
            "tags": ["lead_in_development", "center_clarification", "nimzo"],
            "en_prompt": (
                "Clarify & Mobilize: Resolve central tension cleanly and prepare kingside "
                "castling (3-ply)."
            ),
            "uk_prompt": (
                "Проясніть центр і завершіть розвиток: підготуйте швидке рокірування (3 "
                "півходи)."
            ),
            "en_hint": "Capture cxd5 exd5, then develop Bd3 ready for O-O!",
            "uk_hint": "Побийте cxd5 exd5, а потім розвиньте Bd3 для швидкого рокірування!",
            "solution": ["c4d5", "e6d5", "f1d3"],
            "alt_moves": ["a2a3"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 11,
            "fen": "r1bqk2r/ppp2ppp/2n2n2/3p4/1b1P4/2NBPN2/PP3PPP/R1BQ1RK1 w kq - 2 8",
            "rating": 1540,
            "tags": ["lead_in_development", "central_outpost", "initiative"],
            "en_prompt": (
                "Seize the Initiative: White is castled while Black's king stays on e8. "
                "Occupy the central e5 outpost!"
            ),
            "uk_prompt": (
                "Захопіть ініціативу: білі рокіровані, а король чорних ще на e8. Займіть "
                "поле e5!"
            ),
            "en_hint": (
                "Jump Ne5! pressuring c6 and opening the f-pawn advance before Black "
                "castles."
            ),
            "uk_hint": (
                "Стрибніть Ne5!, тиснучи на c6 і перехоплюючи ініціативу до рокірування "
                "чорних."
            ),
            "solution": ["f3e5"],
            "alt_moves": ["d1b3"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_2",
            "idx": 12,
            "fen": "r2qk2r/ppp2ppp/2np1n2/2b1p1B1/2B1P3/2NP4/PPP2PPP/R2Q1RK1 w kq - 0 8",
            "rating": 1550,
            "tags": ["lead_in_development", "pin_pressure", "initiative"],
            "en_prompt": (
                "Double Attack on the Pin: White has castled cleanly while Black's f6 "
                "knight is pinned. Strike d5!"
            ),
            "uk_prompt": (
                "Посилення зв'язки: білі рокіровані, чорний кінь f6 зв'язаний. Займіть "
                "ключове поле d5!"
            ),
            "en_hint": "Leap Nd5! threatening Bxf6 gxf6 to shatter Black's kingside forever!",
            "uk_hint": (
                "Стрибніть Nd5!, загрожуючи Bxf6 gxf6 із руйнуванням королівського флангу "
                "чорних!"
            ),
            "solution": ["c3d5"],
            "alt_moves": [],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_3",
            "idx": 1,
            "fen": "rnb1kb1r/1p3ppp/p2ppn2/5PB1/3NP3/q1N5/P1PQ2PP/1R2KB1R b Kkq - 0 10",
            "rating": 1550,
            "tags": ["initiative", "poisoned_pawn", "forcing_pace"],
            "en_prompt": (
                "Poisoned Pawn! White pushed f5 to blow open e6. How must Black respond to "
                "stay alive?"
            ),
            "uk_prompt": (
                "Отруєний пішак! Білі штовхнули f5 проти e6. Як чорним триматися під цією "
                "атакою?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop actively with ...Nc6 to contest d4 and e5—never grab more pawns "
                "or open e6 carelessly!"
            ),
            "uk_hint": (
                "Розвивайте фігури ходом ...Nc6 для контролю центру — не відкривайте e6 "
                "без потреби!"
            ),
            "imbalances": ["initiative", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["e6", "b7", "f5", "e5"],
            "safety_ucis": ["b8c6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b8c6",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter-develop with ...Nc6! challenging White's d4 knight and "
                        "fighting for the e5 square"
                    ),
                    "uk_label": (
                        "Розвинути ...Nc6!, оскаржуючи коня d4 і борючись за центральне "
                        "поле e5"
                    ),
                    "en_exp": (
                        "...Nc6 brings a critical defender into the center and keeps e6 "
                        "guarded."
                    ),
                    "uk_exp": (
                        "...Nc6 підключає важливого захисника в центр і стримує ініціативу "
                        "білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e6f5",
                    "refutation_uci": ["e4f5"],
                    "en_label": (
                        "Capture ...exf5 opening the e-file straight onto Black's "
                        "uncastled king!"
                    ),
                    "uk_label": (
                        "Побити ...exf5, відкриваючи лінію e просто на нерокірованого "
                        "короля!"
                    ),
                    "en_exp": "...exf5 exf5 leaves the e-file wide open for Re1+ against e8!",
                    "uk_exp": "...exf5 exf5 відкриває вертикаль e для нищівного Re1+!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "h7h6",
                    "refutation_uci": ["g5f6"],
                    "en_label": "Play a slow ...h6 while White's pieces swarm around e6",
                    "uk_label": "Зробити повільний хід ...h6 під час штурму e6",
                    "en_exp": "...h6 Bxf6 gxf6 fxe6 leaves Black's king shelter shattered.",
                    "uk_exp": "...h6 Bxf6 gxf6 руйнує прикриття короля чорних.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_3",
            "idx": 2,
            "fen": "r1bqkb1r/p2n1p2/2p1pn2/1p2P1B1/2pP4/2N5/PP3PPP/R2QKB1R w KQkq - 1 11",
            "rating": 1570,
            "tags": ["initiative", "botvinnik_variation", "forcing_moves"],
            "en_prompt": (
                "Botvinnik Semi-Slav! Sharpest forcing battle in chess. Pick White's "
                "principled initiative move."
            ),
            "uk_prompt": (
                "Система Ботвинника! Надгостра форсована боротьба. Оберіть принциповий хід "
                "білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Maintain the pin and recapture f6 cleanly—or open lines with g3/Bg2 "
                "without slowing down!"
            ),
            "uk_hint": (
                "Розвивайте королівський фланг ходом g3 або exf6, зберігаючи ініціативу!"
            ),
            "imbalances": ["initiative", "material"],
            "favored_side": "equal",
            "key_squares": ["f6", "e5", "c4", "g5"],
            "safety_ucis": ["e5f6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e5f6",
                    "refutation_uci": [],
                    "en_label": (
                        "Capture exf6! keeping a monster wedge on f6 and preparing g3 + "
                        "Bg2 at full tempo"
                    ),
                    "uk_label": (
                        "Побити exf6!, фіксуючи потужний клин на f6 та готуючи g3 і Bg2"
                    ),
                    "en_exp": (
                        "exf6 forces Black's c8 bishop and king onto awkward squares while "
                        "White unleashes g3-Bg2."
                    ),
                    "uk_exp": (
                        "exf6 створює вічний клин на f6 і відкриває білим швидкий розвиток "
                        "g3-Bg2."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3e4",
                    "refutation_uci": ["f6e4"],
                    "en_label": "Jump Ne4 immediately overlooking ...Nxe4 Bxd8 ...Bb4+!",
                    "uk_label": (
                        "Одразу стрибнути Ne4, пропустивши тактику ...Nxe4 Bxd8 ...Bb4+!"
                    ),
                    "en_exp": (
                        "Ne4 Nxe4! Bxd8 Bb4+ Ke2 Kxd8 leaves Black with an extra piece and "
                        "raging attack!"
                    ),
                    "uk_exp": (
                        "Ne4 Nxe4! Bxd8 Bb4+ дає чорним перевагу після відіграшу ферзя!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f1e2",
                    "refutation_uci": ["h8g8"],
                    "en_label": (
                        "Play passively with Be2 allowing ...Rg8 to attack g5 and untangle"
                    ),
                    "uk_label": (
                        "Пасивно зіграти Be2, даючи чорним перехопити лінію g ходом ...Rg8"
                    ),
                    "en_exp": (
                        "exf6 immediately forces Black to react rather than seizing the "
                        "g-file."
                    ),
                    "uk_exp": (
                        "Негайне exf6 зберігає ініціативу й не дає чорним розкрутитися."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_3",
            "idx": 3,
            "fen": "r1b2rk1/5ppp/p1pb4/1p1n4/3P4/1BP3Pq/PP3P1P/RNBQR1K1 w - - 1 15",
            "rating": 1580,
            "tags": ["initiative", "marshall_attack", "king_defense"],
            "en_prompt": (
                "Marshall Attack! White is up a pawn; Black's queen and bishops swarm h3. "
                "Find White's cool defense!"
            ),
            "uk_prompt": (
                "Контратака Маршалла! Білі мають зайвого пішака, але чорні штурмують h3. "
                "Знайдіть захист білих!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your c1 bishop cleanly (Be3 or Re4) to reinforce the kingside and "
                "challenge Black's initiative."
            ),
            "uk_hint": (
                "Розвивайте слона на e3 (або туру на e4), щоб підключити захисників до "
                "короля!"
            ),
            "imbalances": ["initiative", "material"],
            "favored_side": "equal",
            "key_squares": ["e3", "g2", "h3", "f3"],
            "safety_ucis": ["e1e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e1e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Lift Re4! (preparing Rh4 to evict the h3 queen and trade off "
                        "Black's attackers)"
                    ),
                    "uk_label": (
                        "Підняти туру Re4! (готуючи Rh4 для відтіснення ферзя h3 і гасіння "
                        "атаки)"
                    ),
                    "en_exp": (
                        "Re4-h4 is the legendary defensive maneuver that neutralizes "
                        "Black's Marshall kingside storm!"
                    ),
                    "uk_exp": (
                        "Re4-h4 — легендарний маневр, що витісняє чорного ферзя й гасить "
                        "ініціативу!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b1d2",
                    "refutation_uci": ["c8g4"],
                    "en_label": (
                        "Develop Nd2 allowing ...Bg4 hitting the queen and preparing "
                        "...Rae8"
                    ),
                    "uk_label": "Зіграти Nd2, впускаючи ...Bg4 із темпом проти ферзя",
                    "en_exp": (
                        "Re4 immediately tackles Black's h3 queen and frees the f1 square."
                    ),
                    "uk_exp": "Re4 негайно вирішує проблему ферзя h3 і перехоплює темп.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d1f3",
                    "refutation_uci": ["c8g4"],
                    "en_label": "Step Qf3 straight into ...Bg4 winning tempo on the queen!",
                    "uk_label": "Вийти Qf3 просто під темповий удар ...Bg4!",
                    "en_exp": (
                        "Qf3 Bg4 Qg2 Qh5 gives Black crushing dark-square control around "
                        "White's king!"
                    ),
                    "uk_exp": (
                        "Qf3 Bg4 віддає чорним повний контроль над чорними полями біля "
                        "короля!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_3",
            "idx": 4,
            "fen": "rnb2rk1/pp2ppbp/6p1/8/3PP3/5N2/q2BBPPP/1R1QK2R w K - 0 12",
            "rating": 1570,
            "tags": ["initiative", "grunfeld_rb1", "central_steamroller"],
            "en_prompt": (
                "Grünfeld Rb1! Black grabbed a2; White has a towering d4-e4 center and "
                "lead in development. White to move!"
            ),
            "uk_prompt": (
                "Грюнфельд із Rb1! Чорні забрали a2; у білих потужний центр і розвиток. "
                "Оберіть хід білих!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Castle immediately to bring the f1 rook to the center before Black "
                "coordinates!"
            ),
            "uk_hint": (
                "Негайно рокіруйтеся, вводячи всі важкі фігури в гру проти відірваного "
                "чорного ферзя!"
            ),
            "imbalances": ["initiative", "lead_in_development"],
            "favored_side": "equal",
            "key_squares": ["b7", "d5", "a2", "c1"],
            "safety_ucis": ["e1g1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e1g1",
                    "refutation_uci": [],
                    "en_label": (
                        "Castle O-O! activating all pieces at top speed while Black's "
                        "queen sits offside on a2"
                    ),
                    "uk_label": (
                        "Рокіруватися O-O!, миттєво мобілізуючи всі фігури, доки чорний "
                        "ферзь на краю a2"
                    ),
                    "en_exp": (
                        "O-O keeps maximum initiative—White threatens d5, Bg5, and Ra1 "
                        "trapping or harassing Black's queen."
                    ),
                    "uk_exp": (
                        "O-O зберігає потужну ініціативу з ідеями d5, Ra1 та атакою на "
                        "відірваного ферзя."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b1a1",
                    "refutation_uci": ["a2e6"],
                    "en_label": (
                        "Chase the queen with Ra1 immediately helping it return to the "
                        "center on e6!"
                    ),
                    "uk_label": (
                        "Одразу погнатися Ra1, допомагаючи ферзю повернутися в центр на "
                        "e6!"
                    ),
                    "en_exp": (
                        "Ra1 Qe6 actually improves Black's offside queen and attacks e4 "
                        "with tempo!"
                    ),
                    "uk_exp": "Ra1 Qe6 лише повертає ферзя в центр із нападом на пішака e4!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d2b4",
                    "refutation_uci": ["b8c6"],
                    "en_label": "Attack e7 with Bb4 before securing your own king with O-O",
                    "uk_label": "Зіграти Bb4 ще до рокірування",
                    "en_exp": (
                        "Castling first connects rooks and makes every central thrust "
                        "twice as dangerous."
                    ),
                    "uk_exp": (
                        "Спершу рокірування з'єднує тури й робить центральні загрози "
                        "значно сильнішими."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_3",
            "idx": 5,
            "fen": "r1b1k2r/1pq1nppp/p3pn2/3p4/1b1NP3/2N1BP2/PPPQ2PP/1K1R1B1R w kq - 0 11",
            "rating": 1560,
            "tags": ["initiative", "taimanov_d5", "forcing_pace"],
            "en_prompt": (
                "Sicilian Taimanov! Black struck back in the center with ...d5 while "
                "uncastled. White to keep the pace!"
            ),
            "uk_prompt": (
                "Тайманов! Чорні вдарили по центру ...d5, ще не рокірувавшись. Як білим "
                "утримати ініціативу?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Avoid letting Black open the center smoothly—challenge the pin or create "
                "concrete threats on e5!"
            ),
            "uk_hint": "Не віддавайте темп — створіть конкретну напругу ходом Bf4 or e5!",
            "imbalances": ["initiative", "space"],
            "favored_side": "equal",
            "key_squares": ["d5", "b4", "e5", "c3"],
            "safety_ucis": ["e3f4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e3f4",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter-strike with Bf4! hitting Black's queen with tempo before "
                        "resolving the center"
                    ),
                    "uk_label": (
                        "Контратакувати ходом Bf4!, виграючи темп проти чорного ферзя до "
                        "прояснення центру"
                    ),
                    "en_exp": (
                        "Bf4 gains a critical tempo on c7 and forces ...e5 or ...Bd6 "
                        "before Black can castle."
                    ),
                    "uk_exp": (
                        "Bf4 виграє важливий темп по ферзю й утримує ініціативу в руках "
                        "білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e4d5",
                    "refutation_uci": ["f6d5"],
                    "en_label": "Trade exd5 allowing ...Nfxd5 with a crushing pin on c3!",
                    "uk_label": (
                        "Побити exd5, дозволяючи ...Nfxd5 із нищівним тиском на зв'язаного "
                        "коня c3!"
                    ),
                    "en_exp": (
                        "exd5 Nfxd5 puts unbearable pressure on White's pinned c3 knight!"
                    ),
                    "uk_exp": "exd5 Nfxd5 створює нестерпний тиск на зв'язаного коня c3!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["b4c3"],
                    "en_label": (
                        "Play a3 forcing ...Bxc3 Qxc3 Qxc3 bxc3 with a damaged king "
                        "shelter"
                    ),
                    "uk_label": (
                        "Зіграти a3, викликаючи ...Bxc3 із руйнуванням прикриття короля"
                    ),
                    "en_exp": (
                        "a3 Bxc3 shatters White's king shelter and hands Black the "
                        "initiative."
                    ),
                    "uk_exp": (
                        "a3 Bxc3 руйнує захист білого короля й віддає ініціативу чорним."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_3",
            "idx": 6,
            "fen": "r1b1r1k1/pp3ppp/2n1pn2/q1bp4/2P2B2/P1N1PN2/1PQ2PPP/3RKB1R w K - 5 11",
            "rating": 1550,
            "tags": ["initiative", "qgd_re8", "prophylactic_tempo"],
            "en_prompt": (
                "QGD Bf4! Black played ...Re8 preparing ...e5 to seize the initiative. "
                "White to seize the pace first!"
            ),
            "uk_prompt": (
                "Ферзевий гамбіт із Bf4! Чорні зіграли ...Re8 з ідеєю ...e5. Перехопіть "
                "ініціативу першими!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop actively (Nd2 or Be2) controlling e4/b3 so ...e5 runs into "
                "White's coordinated pieces!"
            ),
            "uk_hint": (
                "Розвивайтеся активно (Nd2 або Be2), готуючи Nb3 проти ферзя a5 і слона "
                "c5!"
            ),
            "imbalances": ["initiative", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["e5", "d1", "b4", "c5"],
            "safety_ucis": ["f3d2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3d2",
                    "refutation_uci": [],
                    "en_label": (
                        "Play Nd2! threatening Nb3 forking queen and c5 bishop while "
                        "keeping e4 controlled"
                    ),
                    "uk_label": (
                        "Зіграти Nd2!, загрожуючи вилкою Nb3 на ферзя та слона c5 і "
                        "контролюючи e4"
                    ),
                    "en_exp": (
                        "Nd2 creates an immediate concrete threat (Nb3) and prepares "
                        "Be2-O-O with full initiative."
                    ),
                    "uk_exp": "Nd2 створює конкретну загрозу Nb3 і змушує чорних реагувати.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b2b4",
                    "refutation_uci": ["c6b4"],
                    "en_label": (
                        "Push b4 immediately overlooking Black's tactical ...Nxb4 axb4 "
                        "...Bxb4!"
                    ),
                    "uk_label": "Штовхнути b4 одразу, пропускаючи тактику ...Nxb4!",
                    "en_exp": (
                        "b4 Nxb4! axb4 Bxb4 creates a deadly pin against White's uncastled "
                        "king!"
                    ),
                    "uk_exp": (
                        "b4 Nxb4! axb4 Bxb4 створює небезпечну зв'язку проти білого "
                        "короля!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "h2h3",
                    "refutation_uci": ["e6e5"],
                    "en_label": (
                        "Play a slow prophylactic h3 letting Black smash through with "
                        "...e5!"
                    ),
                    "uk_label": (
                        "Зробити повільне h3, дозволяючи чорним перехопити центр ходом "
                        "...e5!"
                    ),
                    "en_exp": (
                        "Wasting a move lets Black seize the initiative immediately via "
                        "...e5 and ...d4!"
                    ),
                    "uk_exp": (
                        "Втрата темпу дозволяє чорним вирвати ініціативу ходами ...e5 та "
                        "...d4!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_3",
            "idx": 7,
            "fen": "r1bq1rk1/p5pp/2pb4/n2npp2/8/3B1N2/PPPP1PPP/RNBQR1K1 w - - 0 12",
            "rating": 1560,
            "tags": ["initiative", "two_knights_f5", "counterattack"],
            "en_prompt": (
                "Two Knights Defense! Black is down a pawn but just unleashed ...f5 "
                "threatening ...e4! White to answer!"
            ),
            "uk_prompt": (
                "Захист двох коней! Чорні без пішака щойно штовхнули ...f5 із загрозою "
                "...e4! Хід білих!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Meet Black's central steamroller with an immediate concrete counterstrike "
                "on e5!"
            ),
            "uk_hint": "Зустрічайте центральний накат чорних конкретним контрударом по e5!",
            "imbalances": ["initiative", "material"],
            "favored_side": "equal",
            "key_squares": ["e4", "e5", "f4", "c3"],
            "safety_ucis": ["f3e5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3e5",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter-strike Nxe5! stopping ...e4 cold and keeping White's "
                        "extra material active"
                    ),
                    "uk_label": (
                        "Контратакувати Nxe5!, зриваючи ...e4 й зберігаючи активну позицію"
                    ),
                    "en_exp": (
                        "Nxe5 grabs the key central pawn and breaks the backbone of "
                        "Black's ...e4 threat."
                    ),
                    "uk_exp": (
                        "Nxe5 знищує центральну опору чорних і не допускає вилки ...e4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b1c3",
                    "refutation_uci": ["e5e4"],
                    "en_label": "Develop Nc3 allowing Black's devastating pawn fork ...e4!",
                    "uk_label": "Спокійно вивести Nc3, допускаючи нищівну вилку ...e4!",
                    "en_exp": "Nc3?? e4! forks White's d3 bishop and f3 knight on the spot!",
                    "uk_exp": "Nc3?? e4! ставить пішакову вилку на слона d3 та коня f3!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d3f1",
                    "refutation_uci": ["e5e4"],
                    "en_label": (
                        "Retreat passively Bf1 letting Black's central pawns roll over "
                        "White!"
                    ),
                    "uk_label": "Пасивно відступити Bf1, віддаючи чорним нищівний центр!",
                    "en_exp": (
                        "Passive retreat hands Black a crushing kingside attack after "
                        "...e4 and ...Qh4."
                    ),
                    "uk_exp": (
                        "Пасивний відступ віддає чорним нищівну атаку після ...e4 і "
                        "...Qh4."
                    ),
                },
            ],
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_4_3",
            "idx": 8,
            "fen": "r1b1kb1r/6pp/p1pppn2/4P1B1/8/q1N5/P1PQ2PP/1R2KB1R b Kkq - 0 13",
            "rating": 1570,
            "tags": ["initiative", "poisoned_pawn_sparring", "sparring"],
            "en_prompt": (
                "Initiative Sparring (White): Keep the pressure boiling against Black's "
                "uncastled king and beat Stockfish Lv 6!"
            ),
            "uk_prompt": (
                "Спаринг ініціативи (білі): підтримуйте безперервний тиск проти "
                "нерокірованого короля чорних!"
            ),
            "is_diagnostic": False,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_4_3",
            "idx": 9,
            "fen": "rn3rk1/pp2ppbp/6p1/6B1/3PP1b1/5N2/q3BPPP/1R1Q1RK1 b - - 3 13",
            "rating": 1580,
            "tags": ["initiative", "grunfeld_initiative", "sparring"],
            "en_prompt": (
                "Initiative Sparring (White): Convert your central steamroller and active "
                "pieces before Black consolidates a2!"
            ),
            "uk_prompt": (
                "Спаринг ініціативи (білі): реалізуйте центральний тиск і розвиток до "
                "консолідації чорних!"
            ),
            "is_diagnostic": False,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_4_3",
            "idx": 10,
            "fen": "r1bq1rk1/ppp1nppp/1b1p4/n2P4/4P3/2NB1N2/PB3PPP/R2Q1RK1 b - - 2 12",
            "rating": 1570,
            "tags": ["initiative", "evans_initiative", "sparring"],
            "en_prompt": (
                "Initiative Sparring (White): Unleash your two bishops and central space "
                "in this Evans Gambit attack vs Lv 6!"
            ),
            "uk_prompt": (
                "Спаринг ініціативи (білі): розгорніть атаку двома слонами в гамбіті "
                "Еванса проти Lv 6!"
            ),
            "is_diagnostic": False,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_4",
            "idx": 1,
            "fen": "2r2rk1/1p1bppbp/p2p1np1/q3n3/4P3/1BN1BP2/PPPQ2PP/2KR3R b - - 0 14",
            "rating": 1570,
            "tags": ["positional_sacrifice", "exchange_sac", "sicilian_rxc3"],
            "en_prompt": (
                "Classic Sicilian Exchange Sacrifice! Smash White's queenside shelter and "
                "seize dark-square dominance (3-ply)."
            ),
            "uk_prompt": (
                "Класична сицилійська жертва якості! Розбийте укриття короля й захопіть "
                "чорні поля (3 півходи)."
            ),
            "en_hint": (
                "Sacrifice the exchange with ...Rxc3! After Qxc3 Qxc3 bxc3 Black ruins "
                "White's pawns and attacks e4!"
            ),
            "uk_hint": (
                "Пожертвуйте якість ходом ...Rxc3! Після Qxc3 Qxc3 білі залишаються зі "
                "зруйнованою структурою!"
            ),
            "solution": ["c8c3", "d2c3", "a5c3"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_4",
            "idx": 2,
            "fen": "r2q1rk1/pp2bppp/2n1pn2/3p4/3P4/2NB1N2/PP3PPP/R1BQR1K1 w - - 2 11",
            "rating": 1550,
            "tags": ["positional_sacrifice", "e5_outpost", "activity"],
            "en_prompt": (
                "Dynamic Imbalance: Plant your knight on e5, welcoming complications for "
                "dominant kingside piece play!"
            ),
            "uk_prompt": (
                "Динамічний дисбаланс: закріпіть коня на e5 заради домінуючої фігурної "
                "гри!"
            ),
            "en_hint": "Leap Ne5! eyeing c6 and opening the f-pawn or queen swing to h5.",
            "uk_hint": (
                "Стрибніть Ne5!, створюючи тиск на c6 і відкриваючи атаку на королівському "
                "фланзі."
            ),
            "solution": ["f3e5"],
            "alt_moves": ["c1f4"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_4",
            "idx": 3,
            "fen": "r4rk1/pp1q1ppp/2n1p3/3pP3/3P4/P1PB1N2/5PPP/R2Q1RK1 w - - 0 15",
            "rating": 1560,
            "tags": ["positional_sacrifice", "greek_gift", "king_exposure"],
            "en_prompt": (
                "Classic Positional/Tactical Sacrifice: Black's kingside has zero minor "
                "defenders. Launch the h7 strike (3-ply)!"
            ),
            "uk_prompt": (
                "Класична жертва слона: на королівському фланзі чорних немає захисників. "
                "Вдарте на h7 (3 півходи)!"
            ),
            "en_hint": (
                "Play Bxh7+! Kxh7 Ng5+ exposing Black's king to an unstoppable queen + "
                "rook attack!"
            ),
            "uk_hint": "Бийте Bxh7+! Kxh7 Ng5+ — король чорних потрапляє під нищівну атаку!",
            "solution": ["d3h7", "g8h7", "f3g5"],
            "alt_moves": [],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_4",
            "idx": 4,
            "fen": "r1bq1rk1/pp2bppp/2n2n2/2pp4/3P4/2PBPN2/PP3PPP/RNBQ1RK1 w - - 0 9",
            "rating": 1550,
            "tags": ["positional_sacrifice", "space_gain", "tempo"],
            "en_prompt": (
                "Tempo Space Expansion: Open lines and grab queenside territory with tempo "
                "against Black's bishop (3-ply)."
            ),
            "uk_prompt": (
                "Захоплення простору з темпом: проясніть центр і відтісніть чорного слона "
                "на ферзевому фланзі!"
            ),
            "en_hint": (
                "Capture dxc5 Bxc5, then expand with b4 gaining space and opening the b2 "
                "diagonal!"
            ),
            "uk_hint": "Побийте dxc5 Bxc5, а потім розширтеся ходом b4 із темпом проти слона!",
            "solution": ["d4c5", "e7c5", "b2b4"],
            "alt_moves": ["b1d2"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_4",
            "idx": 5,
            "fen": "2rq1rk1/pp2bppp/4pn2/3p4/3P1B2/2N1P3/PP2BPPP/2RQ1RK1 b - - 0 13",
            "rating": 1560,
            "tags": ["positional_sacrifice", "b2_pressure", "queen_activity"],
            "en_prompt": (
                "Seize Queenside Initiative: White's c1 bishop left b2 undefended. Target "
                "b2 immediately!"
            ),
            "uk_prompt": (
                "Перехопіть ініціативу на ферзевому фланзі: пішак b2 без захисту. Атакуйте "
                "b2 просто зараз!"
            ),
            "en_hint": "Swing ...Qb6! hitting b2 and tying down White's queenside pieces.",
            "uk_hint": "Вийдіть ...Qb6!, атакуючи b2 і прив'язуючи білі фігури до захисту.",
            "solution": ["d8b6"],
            "alt_moves": ["a7a6"],
        },
        {
            "kind": "puzzle",
            "module_id": "im_4_4_4",
            "idx": 6,
            "fen": "r2q1rk1/1p1nbppp/p2p1n2/2p1p3/4P3/2NP1N2/PPP1BPPP/R1BQ1RK1 b - - 0 10",
            "rating": 1550,
            "tags": ["positional_sacrifice", "queenside_expansion", "space"],
            "en_prompt": (
                "Dynamic Wing Expansion: Seize queenside space immediately to "
                "counterbalance White's d5 control!"
            ),
            "uk_prompt": (
                "Динамічна експансія: захопіть простір на ферзевому фланзі на противагу "
                "контролю білих над d5!"
            ),
            "en_hint": (
                "Advance ...b5! gaining queenside territory and preparing ...Nb6/...Bb7."
            ),
            "uk_hint": "Просуньте ...b5!, захоплюючи простір і готуючи ...Bb7.",
            "solution": ["b7b5"],
            "alt_moves": ["b7b6"],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_4",
            "idx": 7,
            "fen": "r2q1rk1/3nppbp/3p1np1/2pP4/4P3/2N2NP1/PP3PKP/R1BQ3R w - - 5 12",
            "rating": 1560,
            "tags": ["positional_sacrifice", "benko_compensation", "open_files"],
            "en_prompt": (
                "Benko Positional Pawn Sacrifice! Black gave a pawn for permanent a/b-file "
                "pressure. White's best consolidation?"
            ),
            "uk_prompt": (
                "Позиційна жертва пішака у Волзькому! Чорні мають вічні лінії a і b. Як "
                "білим консолідуватися?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop cleanly (Re1 or h3) preparing e5 or Nd2-c4 while keeping a2/b2 "
                "well-guarded!"
            ),
            "uk_hint": (
                "Спокійно завершіть розвиток (Re1 або h3), готуючи активність у центрі!"
            ),
            "imbalances": ["material", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["a2", "b2", "a8", "b8"],
            "safety_ucis": ["h1e1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h1e1",
                    "refutation_uci": [],
                    "en_label": (
                        "Centralize Re1! (preparing h3, e5, or Qc2) so White's extra pawn "
                        "and center shine"
                    ),
                    "uk_label": (
                        "Централізувати Re1! (готуючи h3 та e5), щоб реалізувати зайвого "
                        "пішака в центрі"
                    ),
                    "en_exp": (
                        "Re1 connects White's forces, reinforces e4, and prepares to "
                        "contest Black's wing pressure."
                    ),
                    "uk_exp": (
                        "Re1 зміцнює e4 й готує центральний контрнаступ проти тиску чорних "
                        "на фланзі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a2a4",
                    "refutation_uci": ["d8b6"],
                    "en_label": (
                        "Push a4 weakening the b4 square and giving Black's queen and "
                        "knights easy entry"
                    ),
                    "uk_label": "Штовхнути a4, послаблюючи b4 на радість фігурам чорних",
                    "en_exp": (
                        "a4 creates a permanent b4 hole and makes the a4 pawn an easy "
                        "target for ...Qb6/...Rfb8."
                    ),
                    "uk_exp": (
                        "a4 створює вічну дірку на b4 й робить пішака a4 зручною мішенню."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e4e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Push e5 prematurely dropping the central pawn!",
                    "uk_label": "Поспішити з e5, просто віддаючи центрального пішака!",
                    "en_exp": (
                        "e5 dxe5 gives back White's extra pawn and unleashes Black's g7 "
                        "bishop!"
                    ),
                    "uk_exp": (
                        "e5 dxe5 повертає пішака й відкриває діагональ чорному слону g7!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_4",
            "idx": 8,
            "fen": "3q1rk1/pp1bppb1/3p1np1/7p/2rNP2P/2N1BP2/PPPQ2P1/1K1R3R w - - 0 15",
            "rating": 1580,
            "tags": ["positional_sacrifice", "dragon_rxc3", "compensation"],
            "en_prompt": (
                "Dragon ...Nc4/...Rxc4! Black eyes the famous ...Rxc3 positional exchange "
                "sacrifice. Pick White's sharpest plan."
            ),
            "uk_prompt": (
                "Дракон! Чорні приглядаються до позиційної жертви якості ...Rxc3. Оберіть "
                "найгостріший хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Keep pieces flexible (Nde2 or Bg5) so ...Rxc3 doesn't shatter your king "
                "shelter for free!"
            ),
            "uk_hint": "Переведіть Nde2 або зіграйте Bg5, готуючись зустріти ...Rxc3 надійно!",
            "imbalances": ["material", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["c3", "c4", "d5", "g5"],
            "safety_ucis": ["d4e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d4e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Reinforce c3 with Nde2! neutralizing ...Rxc3 and preparing Bh6 or "
                        "g4 cleanly"
                    ),
                    "uk_label": (
                        "Зміцнити c3 ходом Nde2!, нейтралізуючи ...Rxc3 і готуючи Bh6 або "
                        "g4"
                    ),
                    "en_exp": (
                        "Nde2 lets White recapture Nxc3 if Black sacrifices, keeping the "
                        "b2-c3 king shield intact!"
                    ),
                    "uk_exp": (
                        "Nde2 дозволяє побити Nxc3 на випадок жертви, зберігаючи пішакове "
                        "прикриття короля!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g2g4",
                    "refutation_uci": ["h5g4"],
                    "en_label": "Push g4 immediately allowing ...hxg4 and ...Rxc3 counterplay",
                    "uk_label": (
                        "Штовхнути g4 одразу, відкриваючи чорним контргру ...hxg4 і "
                        "...Rxc3"
                    ),
                    "en_exp": (
                        "Nde2 first stops ...Rxc3 cold before resuming the kingside "
                        "attack."
                    ),
                    "uk_exp": (
                        "Спершу Nde2 надійно знешкоджує ...Rxc3 перед атакою на короля."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d2e2",
                    "refutation_uci": ["c4c3"],
                    "en_label": "Attack the c4 rook with Qe2 walking straight into ...Rxc3!",
                    "uk_label": "Напасти на туру ходом Qe2 просто під ...Rxc3!",
                    "en_exp": (
                        "Qe2?? Rxc3! bxc3 Qc7 gives Black devastating dark-square "
                        "compensation around White's king!"
                    ),
                    "uk_exp": (
                        "Qe2?? Rxc3! bxc3 розбиває прикриття білого короля з величезною "
                        "компенсацією!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_4",
            "idx": 9,
            "fen": "2rq1rk1/pb1n1ppp/2pbpn2/1p6/3P4/P1NBPN2/1PQ2PPP/R1B2RK1 w - - 1 12",
            "rating": 1570,
            "tags": ["positional_sacrifice", "meran_e4", "central_imbalance"],
            "en_prompt": (
                "Semi-Slav Meran! Black aligned ...Rc8 against c2. Choose White's active "
                "central continuation."
            ),
            "uk_prompt": (
                "Меранський варіант! Чорні поставили ...Rc8 проти ферзя c2. Оберіть "
                "активний хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Prevent ...c5 from hitting comfortably or seize central space with e4 / "
                "b4!"
            ),
            "uk_hint": (
                "Захопіть центр ходом e4 або зіграйте b4, зберігаючи активну фігурну гру!"
            ),
            "imbalances": ["material", "initiative"],
            "favored_side": "equal",
            "key_squares": ["e4", "c5", "b7", "e5"],
            "safety_ucis": ["b2b4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b2b4",
                    "refutation_uci": [],
                    "en_label": (
                        "Clamp down on c5 with b4! (or e4) restricting Black's ...c5 lever "
                        "and activating Bb2"
                    ),
                    "uk_label": (
                        "Прикрити поле c5 ходом b4!, стримуючи підрив ...c5 та відкриваючи "
                        "слона b2"
                    ),
                    "en_exp": (
                        "b4 stops ...c5 cleanly and gives White strong queenside/central "
                        "control."
                    ),
                    "uk_exp": (
                        "b4 заважає чорним провести ...c5 і відкриває діагональ слону c1."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e3e4",
                    "refutation_uci": ["c6c5"],
                    "en_label": (
                        "Push e4 allowing ...c5 directly along the c-file battery against "
                        "White's queen!"
                    ),
                    "uk_label": (
                        "Штовхнути e4, дозволяючи миттєвий контрудар ...c5 проти ферзя c2!"
                    ),
                    "en_exp": (
                        "After e4 c5! Black unleashes the c8 rook and b7 bishop at maximum "
                        "power."
                    ),
                    "uk_exp": (
                        "Після e4 c5! чорна тура c8 і слон b7 створюють величезну "
                        "контргру."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3e4",
                    "refutation_uci": ["f6e4"],
                    "en_label": "Trade knights on e4 before controlling c5",
                    "uk_label": "Розміняти конів на e4 ще до контролю над c5",
                    "en_exp": (
                        "Ne4 Nxe4 Bxe4 Nf6 lets Black play ...c5 next with easy equality."
                    ),
                    "uk_exp": "Ne4 Nxe4 дозволяє чорним легко провести ...c5 із рівністю.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_4",
            "idx": 10,
            "fen": "r1bqr1k1/pppp1ppp/8/3P4/1b1p4/6P1/PP1PPPBP/R1BQ1RK1 w - - 0 10",
            "rating": 1570,
            "tags": ["positional_sacrifice", "english_d4", "structural_pressure"],
            "en_prompt": (
                "English Four Knights! Black's doubled d4 pawn cramps e3 but is isolated. "
                "How should White attack it?"
            ),
            "uk_prompt": (
                "Англійський початок! Здвоєний пішак d4 чорних відрізаний від підтримки. "
                "Як білим його атакувати?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop calmly (e3 or Qb3/a3) to challenge the b4 bishop and surround the "
                "overextended d4 pawn!"
            ),
            "uk_hint": (
                "Розвивайтеся ходом a3 або e3, щоб оточити й виграти відірваного пішака "
                "d4!"
            ),
            "imbalances": ["material", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["d4", "c2", "b2", "e2"],
            "safety_ucis": ["a2a3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a2a3",
                    "refutation_uci": [],
                    "en_label": (
                        "Kick the b4 bishop with a3! (preparing b4, Bb2, and Qxd4) to "
                        "harvest the isolated d4 pawn"
                    ),
                    "uk_label": (
                        "Відтіснити слона ходом a3! (готуючи b4, Bb2 і взяття d4), "
                        "оточуючи відірваного пішака"
                    ),
                    "en_exp": (
                        "a3 Bf8 b4 Bb2 surrounds the weak d4 pawn while gaining queenside "
                        "space with tempo!"
                    ),
                    "uk_exp": (
                        "a3 Bf8 b4 Bb2 оточує слабкого пішака d4, виграючи простір із "
                        "темпом!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e2e3",
                    "refutation_uci": ["d4e3"],
                    "en_label": "Trade e3 dxe3 dxe3 dissolving Black's weak d4 pawn for free!",
                    "uk_label": (
                        "Побити e3 dxe3, безкоштовно позбавляючи чорних їхньої слабкості "
                        "на d4!"
                    ),
                    "en_exp": (
                        "e3 dxe3 dxe3 trades off Black's crippled d4 pawn and leaves Black "
                        "equal."
                    ),
                    "uk_exp": "e3 dxe3 знімає головну слабкість чорних і зрівнює гру.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d1a4",
                    "refutation_uci": ["b4f8"],
                    "en_label": (
                        "Attack b4 with Qa4 letting Black retreat ...Bf8 and keep d4 "
                        "defended via ...c5"
                    ),
                    "uk_label": "Атакувати Qa4, не відбираючи простір на ферзевому фланзі",
                    "en_exp": "a3 first gains space and prepares b4-Bb2 against d4 cleanly.",
                    "uk_exp": "a3 спершу виграє простір і готує оточення d4 ходом Bb2.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 1,
            "fen": (
                "r1b2rk1/2q1bppp/p1np1n2/1pp1p3/3PP3/2P2N1P/PPBN1PP1/R1BQR1K1 w - - 3 13"
            ),
            "rating": 1560,
            "tags": ["move12_checkin", "ruy_lopez", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (Ruy Lopez): In 60s, tag the top 2 imbalances, "
                "evaluate who stands better, and commit to White's plan."
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Іспанська): за 60 с визначте 2 дисбаланси, "
                "оцініть позицію й оберіть план білих."
            ),
            "is_diagnostic": False,
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d5", "f5", "c5", "d4"],
            "safety_ucis": ["d4d5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d4d5",
                    "refutation_uci": [],
                    "en_label": (
                        "Gain space with d5 Nd8 a4 (or Nf1) steering the game toward a "
                        "classic closed Ruy Lopez plan"
                    ),
                    "uk_label": (
                        "Захопити простір ходом d5 Nd8 a4 (або Nf1), переходячи до "
                        "класичного плану іспанської"
                    ),
                    "en_exp": (
                        "Closing with d5 gains central space, pushes Black's knight back, "
                        "and sets up queenside/kingside plans."
                    ),
                    "uk_exp": (
                        "d5 захоплює центральний простір і відкидає коня чорних на пасивне "
                        "поле d8."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Capture dxe5 giving Black an easy, symmetrical open d-file",
                    "uk_label": "Побити dxe5, даруючи чорним легку симетричну гру по лінії d",
                    "en_exp": (
                        "dxe5 dxe5 dissolves all White space advantage and frees Black's "
                        "pieces."
                    ),
                    "uk_exp": "dxe5 dxe5 знімає весь тиск і звільняє чорні фігури.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d2f1",
                    "refutation_uci": ["c5d4"],
                    "en_label": "Play Nf1 ignoring Black's pressure on d4",
                    "uk_label": "Зіграти Nf1, ігноруючи тиск чорних на d4",
                    "en_exp": (
                        "Nf1 cxd4 cxd4 exd4 lets Black win the central d4 pawn cleanly!"
                    ),
                    "uk_exp": "Nf1 cxd4 cxd4 exd4 втрачає центрального пішака d4!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 2,
            "fen": "2rq1rk1/1p2bppp/pn1pbn2/4p3/P3P3/1NN1B3/1PPQBPPP/R2R2K1 w - - 3 13",
            "rating": 1570,
            "tags": ["move12_checkin", "sicilian_najdorf", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (Najdorf): Black eyes ...Nc4. Tag the top 2 "
                "imbalances and commit to White's plan."
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Найдорф): чорні готують ...Nc4. Визначте 2 "
                "дисбаланси та план білих."
            ),
            "is_diagnostic": False,
            "imbalances": ["control_of_key_files_squares", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["c4", "d5", "d6", "a5"],
            "safety_ucis": ["a4a5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a4a5",
                    "refutation_uci": [],
                    "en_label": (
                        "Drive the knight forward on White's terms with a5 Nc4 Bxc4 Rxc4 "
                        "(or Bxc4)"
                    ),
                    "uk_label": (
                        "Зіграти a5!, змушуючи коня визначитися й відкриваючи поле b6 / "
                        "контроль над d5"
                    ),
                    "en_exp": (
                        "a5 keeps queenside initiative and stops Black from settling "
                        "comfortably on c4."
                    ),
                    "uk_exp": (
                        "a5 не дає чорним спокійно закріпитися й зберігає контроль білих "
                        "над d5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e3b6",
                    "refutation_uci": ["d8b6"],
                    "en_label": (
                        "Give up the e3 bishop on b6 handing Black the bishop pair and "
                        "active queen"
                    ),
                    "uk_label": (
                        "Віддати слона e3 на b6, даруючи чорним пару слонів і активного "
                        "ферзя"
                    ),
                    "en_exp": (
                        "Bxb6 Qxb6 surrenders White's control of the dark squares and "
                        "gives Black the bishop pair."
                    ),
                    "uk_exp": "Bxb6 Qxb6 віддає пару слонів і посилює активність чорних.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f2f3",
                    "refutation_uci": ["b6c4"],
                    "en_label": (
                        "Play a slow f3 letting ...Nc4 land with a double attack on d2 and "
                        "e3"
                    ),
                    "uk_label": (
                        "Зробити повільний хід f3, впускаючи ...Nc4 з подвійним нападом"
                    ),
                    "en_exp": (
                        "Allowing ...Nc4 forces White to trade the e3 bishop on Black's "
                        "terms."
                    ),
                    "uk_exp": (
                        "Допускаючи ...Nc4, білі змушені віддавати слона e3 на вигідних "
                        "для чорних умовах."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 3,
            "fen": "r1b2rk1/pp1nqpp1/2p4p/4p3/2BP4/2R1PN2/PP3PPP/3Q1RK1 w - - 0 14",
            "rating": 1570,
            "tags": ["move12_checkin", "qgd_capablanca", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (QGD Orthodox): Black just played ...e5. Tag the "
                "top 2 imbalances and White's plan."
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Ферзевий гамбіт): чорні зіграли ...e5. Визначте "
                "2 дисбаланси й план білих."
            ),
            "is_diagnostic": False,
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["e5", "c3", "b3", "d6"],
            "safety_ucis": ["d1c2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1c2",
                    "refutation_uci": [],
                    "en_label": (
                        "Coordinate Qc2 (or Bb3) keeping central tension, defending e4/c3, "
                        "and preparing Rd1"
                    ),
                    "uk_label": (
                        "Зіграти Qc2 (або Bb3), зберігаючи напругу в центрі та готуючи Rd1"
                    ),
                    "en_exp": (
                        "Qc2 connects rooks, sidesteps ...e4 forks, and keeps White's "
                        "slight spatial edge."
                    ),
                    "uk_exp": (
                        "Qc2 з'єднує тури, нейтралізує ...e4 і зберігає легку перевагу "
                        "білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4e5",
                    "refutation_uci": ["d7e5"],
                    "en_label": (
                        "Trade dxe5 immediately allowing ...Nxe5 with effortless equality"
                    ),
                    "uk_label": (
                        "Одразу побити dxe5, дозволяючи чорним легко зрівняти після "
                        "...Nxe5"
                    ),
                    "en_exp": (
                        "dxe5 Nxe5 hands Black an active central knight and solves all "
                        "Black's issues."
                    ),
                    "uk_exp": "dxe5 Nxe5 дарує чорним активного коня e5 і повне зрівняння.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f1e1",
                    "refutation_uci": ["e5e4"],
                    "en_label": "Play Re1 overlooking Black's ...e4 pushing the f3 knight back",
                    "uk_label": "Зіграти Re1, дозволяючи чорним захопити простір ходом ...e4",
                    "en_exp": (
                        "Re1 e4 Nd2 hands Black strong kingside space and easy "
                        "development."
                    ),
                    "uk_exp": (
                        "Re1 e4 відтісняє білого коня й дає чорним простір на "
                        "королівському фланзі."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 4,
            "fen": "r1bqk2r/5ppp/p1n1p3/1pnpP3/5P2/2N2N2/PPPQ2PP/R3KB1R w KQkq - 0 11",
            "rating": 1580,
            "tags": ["move12_checkin", "french_classical", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (French Classical): Black recaptured ...Nxc5 "
                "eyeing b4/d4. Commit to White's plan."
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Французька): чорні побили ...Nxc5. Визначте 2 "
                "дисбаланси й план білих."
            ),
            "is_diagnostic": False,
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "equal",
            "key_squares": ["d4", "c5", "e5", "b4"],
            "safety_ucis": ["f1d3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1d3",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop Bd3 (preparing O-O or Ne2-d4) fighting directly for the "
                        "d4 outpost and kingside"
                    ),
                    "uk_label": (
                        "Розвинути Bd3 (готуючи O-O та Ne2-d4) для контролю поля d4 й "
                        "атаки на короля"
                    ),
                    "en_exp": (
                        "Bd3 activates the bishop toward h7 and prepares O-O + Qf2/Nd4 "
                        "cleanly."
                    ),
                    "uk_exp": (
                        "Bd3 виводить слона на атакувальну діагональ і готує рокірування."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e1c1",
                    "refutation_uci": ["b5b4"],
                    "en_label": (
                        "Castle queenside directly into Black's ready-made ...b4 pawn "
                        "storm!"
                    ),
                    "uk_label": "Зробити довгу рокіровку просто під готовий штурм ...b4!",
                    "en_exp": (
                        "O-O-O b4 Ne2 Qa5 creates an immediate crushing attack against "
                        "White's king!"
                    ),
                    "uk_exp": (
                        "O-O-O b4 Ne2 Qa5 створює миттєву нищівну атаку на білого короля!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3d4",
                    "refutation_uci": ["c6d4"],
                    "en_label": (
                        "Jump Nd4 allowing ...Nxd4 Qxd4 forcing the queen to guard c2/b4 "
                        "awkwardly"
                    ),
                    "uk_label": (
                        "Стрибнути Nd4, дозволяючи чорним зручно розмінятися й тиснути "
                        "...b4"
                    ),
                    "en_exp": (
                        "Developing Bd3 first finishes mobilization before contesting d4."
                    ),
                    "uk_exp": "Спершу Bd3 завершує розвиток фігур перед боротьбою за d4.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 5,
            "fen": "r1b2rk1/ppq2ppp/2n2n2/2p1p3/3P4/P1PBPN2/5PPP/R1BQ1RK1 w - - 0 12",
            "rating": 1580,
            "tags": ["move12_checkin", "nimzo_rubinstein", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (Nimzo-Indian): Black just freed their game with "
                "...e5. Commit to White's plan!"
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Німцович): чорні щойно зіграли ...e5. Визначте 2 "
                "дисбаланси й план білих!"
            ),
            "is_diagnostic": False,
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "equal",
            "key_squares": ["e4", "e5", "c4", "d5"],
            "safety_ucis": ["d1c2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1c2",
                    "refutation_uci": [],
                    "en_label": (
                        "Maintain central tension with Qc2! (defending e4/c3 and preparing "
                        "e4/d5 for the bishop pair)"
                    ),
                    "uk_label": (
                        "Зберегти напругу ходом Qc2! (готуючи e4 та розкриття пари слонів)"
                    ),
                    "en_exp": (
                        "Qc2 stops ...e4 forks, keeps the bishop pair alive, and prepares "
                        "Re1/Bb2."
                    ),
                    "uk_exp": (
                        "Qc2 зупиняє ...e4, зберігає пару слонів і готує гармонійний "
                        "розвиток."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4e5",
                    "refutation_uci": ["c6e5"],
                    "en_label": (
                        "Capture dxe5 giving Black's knights a strong e5 square and "
                        "exposing White's c3 pawn"
                    ),
                    "uk_label": "Побити dxe5, віддаючи чорним поле e5 і оголюючи слабкість c3",
                    "en_exp": (
                        "dxe5 Nxe5 Nxe5 Qxe5 leaves White's bishop pair blunt while c3 "
                        "stays weak!"
                    ),
                    "uk_exp": "dxe5 Nxe5 послаблює c3 і позбавляє слонів білих динаміки!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e3e4",
                    "refutation_uci": ["e5d4"],
                    "en_label": "Push e4 immediately without checking the d4 pawn defense",
                    "uk_label": "Поспішити з e4 без підтримки ферзя на c2",
                    "en_exp": (
                        "e4 exd4 cxd4 cxd4 puts White's center under tactical fire before "
                        "Qc2/Bb2 is ready."
                    ),
                    "uk_exp": "e4 exd4 cxd4 cxd4 підставляє центр білих під тактичний тиск.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 6,
            "fen": (
                "r1bq1rk1/ppp1n1bp/3p1np1/3PppN1/1PP1P3/2N2P2/P3B1PP/R1BQR1K1 b - - 0 12"
            ),
            "rating": 1580,
            "tags": ["move12_checkin", "kings_indian", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (King's Indian): White fortified e4 with f3 and "
                "eyes Ne6/c5. Commit to Black's plan!"
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Староіндійська): білі зіграли f3 і дивляться на "
                "e6/c5. Оберіть план чорних!"
            ),
            "is_diagnostic": False,
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["c5", "e6", "f5", "f4"],
            "safety_ucis": ["c7c6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c7c6",
                    "refutation_uci": [],
                    "en_label": (
                        "Strike White's queenside chain with ...c6 (or ...f4/...h6) "
                        "contesting d5 before c5 lands"
                    ),
                    "uk_label": (
                        "Підірвати центр ходом ...c6 (або ...h6), заважаючи білим "
                        "розгорнути c5"
                    ),
                    "en_exp": (
                        "...c6 challenges White's d5 spearhead and prepares ...b5 or "
                        "...cxd5 counterplay."
                    ),
                    "uk_exp": "...c6 створює контртиск у центрі проти ланцюга d5 білих.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f5e4",
                    "refutation_uci": ["g5e4"],
                    "en_label": "Trade ...fxe4 handing White the monster e4 outpost!",
                    "uk_label": "Побити ...fxe4, даруючи білим ідеальне центральне поле e4!",
                    "en_exp": (
                        "...fxe4 Ngxe4 kills Black's kingside attack and hands White total "
                        "central dominance!"
                    ),
                    "uk_exp": "...fxe4 Ngxe4 знищує контргру чорних і віддає білим центр!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6e8",
                    "refutation_uci": ["c4c5"],
                    "en_label": "Retreat passively ...Ne8 giving White a free hand for c5-cxd6",
                    "uk_label": (
                        "Пасивно відступити ...Ne8, віддаючи білим безкоштовний прорив c5"
                    ),
                    "en_exp": (
                        "Passive retreat lets White crash through on the queenside "
                        "unopposed."
                    ),
                    "uk_exp": (
                        "Пасивний відступ дозволяє білим безперешкодно прорвати ферзевий "
                        "фланг."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 7,
            "fen": "r3k1nr/pp1nbpp1/2p1p2p/q6P/3P4/2PQ1NN1/PP1B1PP1/R3K2R w KQkq - 1 14",
            "rating": 1570,
            "tags": ["move12_checkin", "caro_kann", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (Caro-Kann Classical): White has space and faster "
                "mobilization. Commit to White's plan!"
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Каро-Канн): у білих простір і швидший розвиток. "
                "Оберіть план білих!"
            ),
            "is_diagnostic": False,
            "imbalances": ["space", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["c4", "e5", "d5", "e4"],
            "safety_ucis": ["c3c4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c3c4",
                    "refutation_uci": [],
                    "en_label": (
                        "Expand with c4! (driving the queen back and preparing O-O-O / Ne4 "
                        "with central space)"
                    ),
                    "uk_label": (
                        "Розширитися ходом c4! (відтісняючи ферзя й готуючи O-O-O та Ne4)"
                    ),
                    "en_exp": (
                        "c4 seizes central territory with tempo against Black's a5 queen "
                        "and opens c3 for the bishop."
                    ),
                    "uk_exp": (
                        "c4 здобуває простір із темпом проти ферзя a5 і відкриває "
                        "діагональ слону."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e1g1",
                    "refutation_uci": ["g8f6"],
                    "en_label": (
                        "Castle kingside lazily where White's own h4-h5 pawns are already "
                        "overextended"
                    ),
                    "uk_label": (
                        "Зробити коротку рокіровку туди, де пішаки h4-h5 вже ослабили "
                        "короля"
                    ),
                    "en_exp": (
                        "With h5 pushed, O-O-O is far safer while keeping kingside "
                        "attacking potential intact."
                    ),
                    "uk_exp": (
                        "Після h5 коротка рокіровка небезпечна — набагато надійніше c4 та "
                        "O-O-O."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "g3e4",
                    "refutation_uci": ["a5d5"],
                    "en_label": (
                        "Jump Ne4 before playing c4, allowing Black's queen to centralize "
                        "on d5"
                    ),
                    "uk_label": "Стрибнути Ne4 до c4, впускаючи чорного ферзя в центр на d5",
                    "en_exp": (
                        "c4 first grabs queenside space with tempo before centralizing the "
                        "knight."
                    ),
                    "uk_exp": (
                        "Спершу c4 виграє простір і темп, не даючи ферзю комфортно "
                        "централізуватися."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 8,
            "fen": "r2q1rk1/pp1n1ppp/2p1pn2/7b/Pb1PP3/2NB1N2/1P2QPPP/R1B2RK1 w - - 3 12",
            "rating": 1580,
            "tags": ["move12_checkin", "slav_mainline", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (Slav Mainline): Black pinned f3 with ...Bh5. "
                "Commit to White's central plan!"
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Слов'янська): чорні зв'язали f3 ходом ...Bh5. "
                "Оберіть план білих!"
            ),
            "is_diagnostic": False,
            "imbalances": ["space", "initiative"],
            "favored_side": "w",
            "key_squares": ["e5", "d5", "c4", "g4"],
            "safety_ucis": ["e4e5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e4e5",
                    "refutation_uci": [],
                    "en_label": (
                        "Seize kingside space with e5! kicking the f6 knight and preparing "
                        "Ne4 / Qe4"
                    ),
                    "uk_label": (
                        "Захопити простір ходом e5!, відтісняючи коня f6 і готуючи Ne4 / "
                        "Qe4"
                    ),
                    "en_exp": (
                        "e5 Nd5 Nxd5 cxd5 clamps down on Black's kingside while keeping "
                        "White's central edge."
                    ),
                    "uk_exp": (
                        "e5 відкидає коня f6 і закріплює просторову та атакувальну "
                        "перевагу білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c1g5",
                    "refutation_uci": ["h7h6"],
                    "en_label": (
                        "Pin passively with Bg5 allowing ...e5 to blow open White's "
                        "center!"
                    ),
                    "uk_label": "Зіграти Bg5, дозволяючи чорним розбити центр ходом ...e5!",
                    "en_exp": "e5 immediately prevents Black's freeing ...e5 counterbreak.",
                    "uk_exp": (
                        "Негайне e5 назавжди забирає у чорних звільнювальний прорив ...e5."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "h2h3",
                    "refutation_uci": ["e6e5"],
                    "en_label": "Play a slow h3 letting Black strike the center with ...e5!",
                    "uk_label": "Зробити повільне h3, пропускаючи центральний удар ...e5!",
                    "en_exp": (
                        "Slow moves hand Black effortless central counterplay via ...e5!"
                    ),
                    "uk_exp": "Повільна гра віддає чорним звільнювальний удар ...e5!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 9,
            "fen": "r2q1rk1/1pp1b1pp/1n2bp2/pP6/3pN3/P2P2P1/4PPBP/R1BQ1RK1 w - - 0 14",
            "rating": 1590,
            "tags": ["move12_checkin", "english_opening", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (English Opening): Sharp queenside clash! Tag the "
                "top 2 imbalances & White's move."
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Англійський початок): гостра боротьба на "
                "ферзевому фланзі. Оберіть план білих."
            ),
            "is_diagnostic": False,
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["c5", "b6", "d4", "a5"],
            "safety_ucis": ["d1c2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1c2",
                    "refutation_uci": [],
                    "en_label": (
                        "Control c5 and prepare Nc5/Bb2 via Qc2! keeping maximum pressure "
                        "on Black's queenside"
                    ),
                    "uk_label": (
                        "Взяти під контроль c5 ходом Qc2!, готуючи Nc5 та Bb2 проти "
                        "ферзевого флангу"
                    ),
                    "en_exp": (
                        "Qc2 connects rooks, eyes c5/c7, and prepares Bb2 attacking the "
                        "overextended d4 pawn."
                    ),
                    "uk_exp": (
                        "Qc2 посилює тиск по вертикалі c і готує Bb2 проти слабкого пішака "
                        "d4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e4c5",
                    "refutation_uci": ["e7c5"],
                    "en_label": "Jump Nc5 immediately forgetting the c5 square is undefended!",
                    "uk_label": "Одразу стрибнути Nc5, залишивши коня без підтримки!",
                    "en_exp": "Nc5?? Bxc5 drops a full minor piece on the spot!",
                    "uk_exp": "Nc5?? Bxc5 миттєво втрачає чисту легку фігуру!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a3a4",
                    "refutation_uci": ["e7b4"],
                    "en_label": (
                        "Push a4 weakening the b4 outpost for Black's bishop and knight!"
                    ),
                    "uk_label": "Штовхнути a4, створюючи чорним вічний форпост на b4!",
                    "en_exp": (
                        "a4 hands Black the permanent b4 hole for ...Bb4 and ...Nd5-c3!"
                    ),
                    "uk_exp": "a4 дарує чорним вічну дірку b4 для фігурного вторгнення!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_5",
            "idx": 10,
            "fen": "r2q2k1/bpp2pp1/p1nprn1p/4p3/P3P3/2PP1N1P/1P3PP1/R1BQRNK1 w - - 0 13",
            "rating": 1580,
            "tags": ["move12_checkin", "italian_game", "rapid_protocol"],
            "en_prompt": (
                "Move-12 Rapid Check-In (Italian Game): Bishops just traded on e6. Tag the "
                "top 2 imbalances & White's plan."
            ),
            "uk_prompt": (
                "Перевірка на 12-му ході (Італійська): слони розмінялися на e6. Визначте 2 "
                "дисбаланси й план білих."
            ),
            "is_diagnostic": False,
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["d5", "f5", "d4", "e3"],
            "safety_ucis": ["c1e3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1e3",
                    "refutation_uci": [],
                    "en_label": (
                        "Challenge Black's strong a7 bishop with Be3! (preparing Ng3 and "
                        "d4 for central space)"
                    ),
                    "uk_label": (
                        "Оскаржити сильного слона a7 ходом Be3! (готуючи Ng3 та d4 для "
                        "захоплення центру)"
                    ),
                    "en_exp": (
                        "Be3 neutralizes Black's prized a7 bishop and clears the back rank "
                        "for d4/Ng3."
                    ),
                    "uk_exp": (
                        "Be3 нейтралізує найкращого слона чорних і готує центральний "
                        "прорив d4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d3d4",
                    "refutation_uci": ["e5d4"],
                    "en_label": (
                        "Push d4 prematurely overlooking Black's pressure down the e-file "
                        "on e4!"
                    ),
                    "uk_label": "Передчасно штовхнути d4, пропустивши тиск чорних по лінії e!",
                    "en_exp": (
                        "d4 exd4 cxd4 d5! blows open White's center before the c1 bishop "
                        "is even developed!"
                    ),
                    "uk_exp": (
                        "d4 exd4 cxd4 d5! підриває центр білих ще до розвитку слона c1!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b2b4",
                    "refutation_uci": ["d6d5"],
                    "en_label": (
                        "Expand on the flank with b4 letting Black seize the center via "
                        "...d5!"
                    ),
                    "uk_label": (
                        "Розширятися на фланзі b4, дозволяючи чорним удар по центру ...d5!"
                    ),
                    "en_exp": (
                        "Flank pushes before developing c1 invite ...d5 with strong "
                        "central counterplay."
                    ),
                    "uk_exp": (
                        "Флангова гра до виходу c1 дозволяє чорним перехопити центр ходом "
                        "...d5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 1,
            "fen": "r3k2r/ppqbnppp/2n1p3/1BppP3/P2P4/2P2N2/2PB1PPP/R2Q1RK1 b kq - 6 11",
            "rating": 1600,
            "tags": ["boss_4_4_6", "winawer_boss", "superior_minor_piece"],
            "en_prompt": (
                "Phase 4 Boss Exam (1/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's strongest strategic plan."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (1/15): визначте 2 дисбаланси, перевагу й "
                "найкращий план чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["a4", "c3", "f6", "d6"],
            "safety_ucis": ["e8g8"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e8g8",
                    "refutation_uci": [],
                    "en_label": (
                        "Castle ...O-O (or ...h6/...a6) securing the king before "
                        "contesting White's bishop pair"
                    ),
                    "uk_label": (
                        "Рокіруватися ...O-O, убезпечуючи короля перед боротьбою проти "
                        "двох слонів білих"
                    ),
                    "en_exp": (
                        "With White's queen still on d1, ...O-O connects rooks and "
                        "prepares ...f6 or ...Na5."
                    ),
                    "uk_exp": "Рокірування з'єднує тури й готує контргру ...f6 або ...Na5.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c5d4",
                    "refutation_uci": ["c3d4"],
                    "en_label": (
                        "Capture ...cxd4 cxd4 repairing White's doubled c-pawns and "
                        "opening lines for both bishops!"
                    ),
                    "uk_label": (
                        "Побити ...cxd4 cxd4, виправляючи здвоєні пішаки й розкриваючи "
                        "двох слонів білих!"
                    ),
                    "en_exp": (
                        "Never repair White's Winawer c-pawns for free—both bishops become "
                        "unstoppable!"
                    ),
                    "uk_exp": (
                        "Ніколи не виправляйте здвоєні пішаки білих у Вінавері без "
                        "компенсації!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f7f6",
                    "refutation_uci": ["e5f6"],
                    "en_label": (
                        "Rip open the center with ...f6 while Black's king is still "
                        "stranded on e8!"
                    ),
                    "uk_label": "Розкрити центр ходом ...f6 при нерокірованому королі на e8!",
                    "en_exp": "...f6 exf6 gxf6 leaves Black's king exposed to Re1 and Qh5+!",
                    "uk_exp": "...f6 exf6 відкриває нерокірованого короля під Re1 та Qh5+!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 2,
            "fen": "rnb2rk1/pp2ppbp/6p1/8/3PP3/4B3/P2N1PPP/2R1KB1R b K - 0 12",
            "rating": 1610,
            "tags": ["boss_4_4_6", "grunfeld_endgame", "pawn_structure"],
            "en_prompt": (
                "Phase 4 Boss Exam (2/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's strongest endgame plan."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (2/15): визначте 2 дисбаланси, перевагу й "
                "найкращий план чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "equal",
            "key_squares": ["d4", "c5", "e4", "c1"],
            "safety_ucis": ["e7e6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e7e6",
                    "refutation_uci": [],
                    "en_label": (
                        "Play ...e6 (preparing ...Nc6, ...Rd8, and ...b6) to blockade d5 "
                        "and mobilize the queenside majority"
                    ),
                    "uk_label": (
                        "Зіграти ...e6 (готуючи ...Nc6, ...Rd8 і ...b6), блокуючи d5 і "
                        "готуючи більшість на фланзі"
                    ),
                    "en_exp": (
                        "...e6 stops d5 immediately and lets Black's rook and knight pile "
                        "onto d4 cleanly."
                    ),
                    "uk_exp": "...e6 зупиняє d5 і готує тиск ...Nc6 та ...Rd8 на пішака d4.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b8c6",
                    "refutation_uci": ["d4d5"],
                    "en_label": (
                        "Develop ...Nc6 allowing d5! chasing the knight and seizing "
                        "massive space"
                    ),
                    "uk_label": (
                        "Зіграти ...Nc6, допускаючи темпове d5! із захопленням простору"
                    ),
                    "en_exp": (
                        "...Nc6 d5 Ne5 leaves White's central pawns rolling effortlessly."
                    ),
                    "uk_exp": "...Nc6 d5 розганяє білі центральні пішаки з темпом.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["f1b5"],
                    "en_label": "Fianchetto ...b6 immediately without covering c6 or d5",
                    "uk_label": "Поспішити з ...b6 без контролю над полем d5",
                    "en_exp": "...b6 lets White play Bb5 and Rc7 invading Black's 7th rank!",
                    "uk_exp": (
                        "...b6 дозволяє білим зіграти Bb5 та Rc7 із вторгненням на 7-му "
                        "горизонталь!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 3,
            "fen": "r1bq1rk1/5ppp/2np4/p2Np1b1/R1B1P3/2P5/1PN2PPP/3QK2R b K - 1 15",
            "rating": 1620,
            "tags": ["boss_4_4_6", "sveshnikov_boss", "key_squares"],
            "en_prompt": (
                "Phase 4 Boss Exam (3/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's best defensive plan."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (3/15): визначте 2 дисбаланси, перевагу й "
                "найкращий захист чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["control_of_key_files_squares", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["d5", "b5", "a5", "c4"],
            "safety_ucis": ["a8b8"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a8b8",
                    "refutation_uci": [],
                    "en_label": (
                        "Activate ...Rb8! attacking b2 and preparing ...Bd7/...Kh8/...f5 "
                        "counterplay"
                    ),
                    "uk_label": (
                        "Активувати ...Rb8!, атакуючи b2 і готуючи контргру ...Bd7 та "
                        "...f5"
                    ),
                    "en_exp": (
                        "...Rb8 seizes the open b-file, ties down White's b2 pawn, and "
                        "creates active counterplay."
                    ),
                    "uk_exp": (
                        "...Rb8 захоплює відкриту лінію b і змушує білих рахуватися з "
                        "тиском на b2."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c8e6",
                    "refutation_uci": ["e1g1"],
                    "en_label": (
                        "Develop ...Be6 letting White castle and pile onto a5 without "
                        "contesting the b-file"
                    ),
                    "uk_label": (
                        "Пасивно зіграти ...Be6, не створюючи тиску по відкритій вертикалі "
                        "b"
                    ),
                    "en_exp": (
                        "...Rb8 immediately seizes counterplay on the b-file before White "
                        "consolidates."
                    ),
                    "uk_exp": (
                        "...Rb8 негайно створює контргру по лінії b до консолідації білих."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c6e7",
                    "refutation_uci": ["d5e7"],
                    "en_label": "Trade ...Ne7 allowing Nxe7+ Qxe7 Rxa5 losing the a5 pawn!",
                    "uk_label": "Запропонувати розмін ...Ne7, втрачаючи пішака a5!",
                    "en_exp": (
                        "...Ne7 Nxe7+ Bxe7 (or ...Qxe7) lets White scoop up the a5 pawn or "
                        "invade b5 cleanly."
                    ),
                    "uk_exp": (
                        "...Ne7 послаблює контроль ферзевого флангу і дозволяє білим "
                        "тиснути на a5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 4,
            "fen": "r1b2rk1/2q1bppp/2np1n2/1p2p3/p2PP3/4BN1P/PPBN1PP1/R2QR1K1 b - - 1 16",
            "rating": 1620,
            "tags": ["boss_4_4_6", "ruy_chigorin_boss", "space"],
            "en_prompt": (
                "Phase 4 Boss Exam (4/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's strongest strategic move."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (4/15): визначте 2 дисбаланси, перевагу й "
                "найсильніший хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["b4", "c5", "c1", "d5"],
            "safety_ucis": ["c8d7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c8d7",
                    "refutation_uci": [],
                    "en_label": (
                        "Complete development with ...Bd7 (preparing ...Rfc8 and ...Nb4) "
                        "contesting the c-file"
                    ),
                    "uk_label": (
                        "Завершити розвиток ...Bd7 (готуючи ...Rfc8 і ...Nb4) для боротьби "
                        "за вертикаль c"
                    ),
                    "en_exp": (
                        "...Bd7 connects rooks and prepares ...Rfc8 and ...Qb7/...Nb4 with "
                        "rich queenside play."
                    ),
                    "uk_exp": "...Bd7 з'єднує тури й готує активну гру по вертикалі c.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c6b4",
                    "refutation_uci": ["c2b1"],
                    "en_label": (
                        "Jump ...Nb4 before connecting rooks allowing White to trap or "
                        "kick it with a3"
                    ),
                    "uk_label": "Поспішити з ...Nb4 до з'єднання тур",
                    "en_exp": (
                        "...Bd7 first connects rooks cleanly and avoids early tactical "
                        "issues on c7."
                    ),
                    "uk_exp": (
                        "...Bd7 спершу з'єднує тури й готує ...Nb4 із повною підтримкою."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e5d4",
                    "refutation_uci": ["f3d4"],
                    "en_label": (
                        "Trade ...exd4 Nxd4 leaving Black's b5 and d6 pawns fatally weak!"
                    ),
                    "uk_label": (
                        "Побити ...exd4 Nxd4, залишаючи пішаки b5 та d6 критично слабкими!"
                    ),
                    "en_exp": (
                        "...exd4 Nxd4 hands White the f5 square and exposes b5 and d6 "
                        "immediately!"
                    ),
                    "uk_exp": (
                        "...exd4 Nxd4 віддає білим поле f5 і оголює слабкі пішаки b5 і d6!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 5,
            "fen": "r1b1rnk1/pp2qppp/2p5/8/3Pp3/2N1P2P/PPQN1PP1/R4RK1 b - - 1 14",
            "rating": 1620,
            "tags": ["boss_4_4_6", "carlsbad_boss", "pawn_structure"],
            "en_prompt": (
                "Phase 4 Boss Exam (5/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's essential move."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (5/15): визначте 2 дисбаланси, перевагу й "
                "необхідний хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "equal",
            "key_squares": ["e4", "f5", "c5", "b5"],
            "safety_ucis": ["f7f5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f7f5",
                    "refutation_uci": [],
                    "en_label": (
                        "Anchor the e4 wedge with ...f5! (preparing ...Be6 and kingside "
                        "counterattack ...Qg5)"
                    ),
                    "uk_label": (
                        "Закріпити клин e4 ходом ...f5! (готуючи ...Be6 та контратаку "
                        "...Qg5)"
                    ),
                    "en_exp": (
                        "...f5 defends e4 solidly and transforms the Carlsbad into a sharp "
                        "kingside race!"
                    ),
                    "uk_exp": "...f5 надійно захищає e4 і дає чорним шанси на атаку короля!",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c8f5",
                    "refutation_uci": ["f2f3"],
                    "en_label": (
                        "Defend e4 only with ...Bf5 allowing White to undermine it "
                        "immediately via f3!"
                    ),
                    "uk_label": "Захистити e4 лише слоном ...Bf5, допускаючи підрив f3!",
                    "en_exp": (
                        "...Bf5 f3! shatters Black's e4 pawn because it lacks pawn support "
                        "from f5!"
                    ),
                    "uk_exp": "...Bf5 f3! руйнує опору на e4 через відсутність пішака на f5!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f8g6",
                    "refutation_uci": ["d2e4"],
                    "en_label": "Move ...Ng6 forgetting the e4 pawn is attacked twice!",
                    "uk_label": "Зіграти ...Ng6, залишивши пішака e4 під подвійним ударом!",
                    "en_exp": "...Ng6 Ndxe4 simply drops the central e4 pawn cleanly!",
                    "uk_exp": "...Ng6 Ndxe4 просто втрачає центрального пішака e4!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 6,
            "fen": "r3kb1r/ppp2ppp/2n1b3/q5B1/3pN3/5N2/PPP2PPP/R2QR1K1 b kq - 2 10",
            "rating": 1610,
            "tags": ["boss_4_4_6", "scotch_gambit_boss", "lead_in_development"],
            "en_prompt": (
                "Phase 4 Boss Exam (6/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's principled plan."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (6/15): визначте 2 дисбаланси, перевагу й "
                "принциповий план чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["lead_in_development", "initiative"],
            "favored_side": "equal",
            "key_squares": ["e8", "d5", "g5", "e4"],
            "safety_ucis": ["f8b4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f8b4",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter-develop with ...Bb4! (or ...h6) keeping tempo while "
                        "preparing ...O-O or ...O-O-O"
                    ),
                    "uk_label": (
                        "Розвинутися з темпом ...Bb4! (або ...h6), готуючи швидку "
                        "евакуацію короля"
                    ),
                    "en_exp": (
                        "...Bb4 disrupts White's e1 rook and lets Black catch up in "
                        "development rapidly."
                    ),
                    "uk_exp": (
                        "...Bb4 збиває білу туру e1 і допомагає чорним миттєво завершити "
                        "розвиток."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f8e7",
                    "refutation_uci": ["g5e7"],
                    "en_label": (
                        "Play passively ...Be7 allowing Bxe7 Kxe7 Nxd4 with lasting "
                        "pressure against e7"
                    ),
                    "uk_label": (
                        "Пасивно зіграти ...Be7, залишаючи короля в центрі після Bxe7 Kxe7"
                    ),
                    "en_exp": (
                        "...Bb4 gains vital tempo instead of surrendering castling rights "
                        "meekly."
                    ),
                    "uk_exp": (
                        "...Bb4 виграє важливий темп замість пасивної втрати рокірування."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f7f6",
                    "refutation_uci": ["e4f6"],
                    "en_label": (
                        "Kick the g5 bishop with ...f6 forgetting the open e-file pin on "
                        "e6!"
                    ),
                    "uk_label": "Прогнати слона ходом ...f6, забувши про зв'язку по лінії e!",
                    "en_exp": (
                        "...f6?? Nxf6+! gxf6 Rxe6+ wrecks Black's entire position on the "
                        "spot!"
                    ),
                    "uk_exp": "...f6?? Nxf6+! gxf6 Rxe6+ миттєво розносить позицію чорних!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 7,
            "fen": "r2q1rk1/pb1n1ppp/1p1ppn2/2p3B1/2PP4/P1NQP3/1P3PPP/R3KB1R b KQ - 1 11",
            "rating": 1620,
            "tags": ["boss_4_4_6", "nimzo_boss", "bishop_pair"],
            "en_prompt": (
                "Phase 4 Boss Exam (7/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's strongest move."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (7/15): визначте 2 дисбаланси, перевагу й "
                "найсильніший хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["d5", "e4", "b7", "c5"],
            "safety_ucis": ["c5d4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c5d4",
                    "refutation_uci": [],
                    "en_label": (
                        "Clarify with ...cxd4 exd4 and strike ...d5 or ...Rc8 before White "
                        "consolidates the bishop pair"
                    ),
                    "uk_label": (
                        "Прояснити ...cxd4 exd4 і підготувати ...Rc8 або ...d5 проти пари "
                        "слонів білих"
                    ),
                    "en_exp": (
                        "...cxd4 prevents d5 and activates Black's rooks along the c-file "
                        "against White's uncastled king."
                    ),
                    "uk_exp": (
                        "...cxd4 зупиняє d5 і відкриває лінію c проти нерокірованого "
                        "короля білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e6e5",
                    "refutation_uci": ["d4d5"],
                    "en_label": (
                        "Push ...e5 letting White lock the center with d5! entombing "
                        "Black's b7 bishop forever"
                    ),
                    "uk_label": (
                        "Штовхнути ...e5, дозволяючи d5! із навічним блокуванням слона b7"
                    ),
                    "en_exp": (
                        "...e5 d5! turns Black's b7 bishop into a tall pawn while White "
                        "attacks the kingside!"
                    ),
                    "uk_exp": "...e5 d5! перетворює слона b7 на великого пішака!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a7a6",
                    "refutation_uci": ["d4d5"],
                    "en_label": "Play a slow ...a6 allowing White to advance d5 or e4 freely",
                    "uk_label": "Повільно зіграти ...a6, віддаючи білим вільну гру в центрі",
                    "en_exp": (
                        "Active central play with ...cxd4 is mandatory before White "
                        "finishes Be2 and O-O."
                    ),
                    "uk_exp": (
                        "Активне ...cxd4 необхідне до того, як білі завершать Be2 та O-O."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 8,
            "fen": "rr4k1/3nppbp/3p1np1/q1pP4/4P3/2N2NPP/PP3PK1/R1BQR3 w - - 3 14",
            "rating": 1630,
            "tags": ["boss_4_4_6", "benko_boss", "material_vs_files"],
            "en_prompt": (
                "Phase 4 Boss Exam (8/15): Diagnose the top 2 imbalances, favored side, "
                "and White's best strategic move."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (8/15): визначте 2 дисбаланси, перевагу й "
                "найкращий хід білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["material", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["b2", "e5", "c5", "b8"],
            "safety_ucis": ["e1e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e1e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Defend b2 flexibly with Re2! freeing the c1 bishop and queen "
                        "while preserving the extra pawn"
                    ),
                    "uk_label": (
                        "Гнучко захистити b2 ходом Re2!, звільняючи слона c1 та ферзя й "
                        "зберігаючи зайвого пішака"
                    ),
                    "en_exp": (
                        "Re2 overprotects b2 along the 2nd rank so White can develop "
                        "Bd2/Qc2 and push e5!"
                    ),
                    "uk_exp": (
                        "Re2 надійно захищає b2 по 2-й горизонталі й дозволяє розгорнути "
                        "фігури в центрі!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c1d2",
                    "refutation_uci": ["b8b2"],
                    "en_label": (
                        "Develop Bd2 immediately forgetting Black's b8 rook attacks b2!"
                    ),
                    "uk_label": "Вивести Bd2 одразу, забувши про напад чорної тури на b2!",
                    "en_exp": (
                        "Bd2?? Rxb2 drops White's b2 pawn and hands Black a monster rook "
                        "on the 2nd rank!"
                    ),
                    "uk_exp": (
                        "Bd2?? Rxb2 втрачає пішака b2 і впускає чорну туру на 2-гу "
                        "горизонталь!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b2b3",
                    "refutation_uci": ["a5c3"],
                    "en_label": "Advance b3 forgetting the long diagonal pin on c3!",
                    "uk_label": "Зіграти b3, забувши про рентген слона g7 на коня c3!",
                    "en_exp": "b3?? Qxc3 drops the c3 knight on the spot!",
                    "uk_exp": "b3?? Qxc3 миттєво втрачає коня на c3!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 9,
            "fen": "2rq1rk1/4bppp/pn1pb3/Np2p1Pn/4P3/2N1BP2/PPPQ3P/1K1R1B1R w - - 5 15",
            "rating": 1640,
            "tags": ["boss_4_4_6", "najdorf_boss", "initiative"],
            "en_prompt": (
                "Phase 4 Boss Exam (9/15): Diagnose the top 2 imbalances, favored side, "
                "and White's best move."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (9/15): визначте 2 дисбаланси, перевагу й "
                "найкращий хід білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["initiative", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["c4", "d5", "c3", "f5"],
            "safety_ucis": ["a2a3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a2a3",
                    "refutation_uci": [],
                    "en_label": (
                        "Restrain ...b4 with a3! (or Nd5) protecting White's queenside "
                        "while keeping kingside play active"
                    ),
                    "uk_label": (
                        "Стримати ...b4 ходом a3! (або Nd5), захищаючи короля та "
                        "зберігаючи ініціативу"
                    ),
                    "en_exp": (
                        "a3 slows ...b4/...Nc4 down while White prepares Nd5 or Rg1-g4 "
                        "cleanly."
                    ),
                    "uk_exp": (
                        "a3 гальмує ...b4 та готує Nd5 або переведення важких фігур по "
                        "лінії g."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a5b7",
                    "refutation_uci": ["d8c7"],
                    "en_label": (
                        "Grab d6 greedily with Nb7 allowing Black's queen and rooks to "
                        "swarm c3!"
                    ),
                    "uk_label": (
                        "Жадібно стрибнути Nb7 за пішаком d6, кинувши короля під штурм!"
                    ),
                    "en_exp": (
                        "Nb7 Qc7 Nxd6 Bxd6 Qxd6 Rfd8 traps or exposes White's queen to "
                        "devastating counterplay!"
                    ),
                    "uk_exp": (
                        "Nb7 Qc7 передає чорним небезпечну ініціативу по вертикалях c і d!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e3b6",
                    "refutation_uci": ["d8b6"],
                    "en_label": (
                        "Trade Bxb6 Qxb6 giving Black the bishop pair and an open a5-b2 "
                        "attack!"
                    ),
                    "uk_label": (
                        "Побити Bxb6, даруючи чорним два слони й відкриваючи атаку на "
                        "короля!"
                    ),
                    "en_exp": (
                        "Bxb6 Qxb6 surrenders the key e3 defender and puts a5 under "
                        "immediate fire!"
                    ),
                    "uk_exp": "Bxb6 Qxb6 віддає ключового захисника e3 і підставляє коня a5!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 10,
            "fen": "2kr3r/ppqnbpp1/2p1pnp1/3p4/2PP4/1QN1PP2/PP1B2PP/1K1R1B1R w - - 4 13",
            "rating": 1630,
            "tags": ["boss_4_4_6", "slav_boss", "bishop_pair"],
            "en_prompt": (
                "Phase 4 Boss Exam (10/15): Diagnose the top 2 imbalances, favored side, "
                "and White's best strategic break."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (10/15): визначте 2 дисбаланси, перевагу й "
                "найкращий хід білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["c4", "e4", "d5", "c1"],
            "safety_ucis": ["d1c1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1c1",
                    "refutation_uci": [],
                    "en_label": (
                        "Align Rc1! opposite Black's c7 queen and c8 king, preparing "
                        "cxd5/Nb5 and opening lines for two bishops"
                    ),
                    "uk_label": (
                        "Поставити Rc1! навпроти ферзя c7 і короля c8, відкриваючи лінії "
                        "для пари слонів"
                    ),
                    "en_exp": (
                        "Rc1 aims straight at Black's castled king and threatens tactical "
                        "cxd5/e4 breaks."
                    ),
                    "uk_exp": (
                        "Rc1 створює смертельний рентген проти короля c8 і готує розкриття "
                        "позиції."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4c5",
                    "refutation_uci": ["e6e5"],
                    "en_label": (
                        "Close the queenside with c5 letting Black strike ...e5 freely and "
                        "blunting White's bishops!"
                    ),
                    "uk_label": "Закрити ферзевий фланг ходом c5, притуплюючи власних слонів!",
                    "en_exp": (
                        "Closing the wing where Black's king sits helps Black defend and "
                        "counter with ...e5!"
                    ),
                    "uk_exp": (
                        "Закриття флангу, де стоїть чорний король, повністю гасить атаку "
                        "білих!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e3e4",
                    "refutation_uci": ["d5e4"],
                    "en_label": (
                        "Push e4 immediately before developing Rc1, letting Black counter "
                        "with ...dxe4 fxe4 ...e5"
                    ),
                    "uk_label": "Поспішити з e4 до виходу тури на c1",
                    "en_exp": (
                        "Rc1 first puts maximum pressure on Black's king before ripping "
                        "open the center."
                    ),
                    "uk_exp": (
                        "Спершу Rc1 максимізує тиск на короля c8 перед центральним "
                        "проривом."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 11,
            "fen": "rn3rk1/p3qpp1/4b2p/2pp4/8/3BPN2/PP3PPP/2RQ1RK1 b - - 1 14",
            "rating": 1630,
            "tags": ["boss_4_4_6", "hanging_pawns_boss", "pawn_structure"],
            "en_prompt": (
                "Phase 4 Boss Exam (11/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's strongest move."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (11/15): визначте 2 дисбаланси, перевагу й "
                "найкращий хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["c5", "d5", "c4", "d4"],
            "safety_ucis": ["b8d7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b8d7",
                    "refutation_uci": [],
                    "en_label": (
                        "Support the hanging c5-d5 duo harmoniously with ...Nd7 (preparing "
                        "...Rfc8 and ...Rab8)"
                    ),
                    "uk_label": (
                        "Гармонійно підтримати висячі пішаки ходом ...Nd7 (готуючи ...Rfc8 "
                        "та ...Rab8)"
                    ),
                    "en_exp": (
                        "...Nd7 guards c5, connects rooks, and keeps both ...c4 and ...d4 "
                        "dynamic breaks ready."
                    ),
                    "uk_exp": (
                        "...Nd7 захищає c5, з'єднує тури й зберігає динаміку висячого "
                        "дуету."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c5c4",
                    "refutation_uci": ["d3b1"],
                    "en_label": (
                        "Advance ...c4 prematurely handing White permanent control of the "
                        "d4 outpost!"
                    ),
                    "uk_label": (
                        "Передчасно просунути ...c4, навічно віддаючи білим опорне поле "
                        "d4!"
                    ),
                    "en_exp": (
                        "...c4 Bb1 leaves Black's d5 pawn fixed and gives White an eternal "
                        "knight post on d4!"
                    ),
                    "uk_exp": (
                        "...c4 Bb1 фіксує пішака d5 і дарує білим вічний форпост на d4!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d5d4",
                    "refutation_uci": ["e3d4"],
                    "en_label": "Push ...d4 prematurely dropping the c5 pawn after exd4 cxd4!",
                    "uk_label": (
                        "Передчасно штовхнути ...d4, ослаблюючи центр до розвитку "
                        "ферзевого флангу!"
                    ),
                    "en_exp": (
                        "...Nd7 first finishes mobilization before pushing either hanging "
                        "pawn."
                    ),
                    "uk_exp": (
                        "Спершу ...Nd7 завершує розвиток перед будь-яким просуванням "
                        "висячих пішаків."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 12,
            "fen": "r1bqk2r/pp3ppp/2n1p3/b7/3P4/P1PB1N2/2Q2PPP/R1B1K2R b KQkq - 0 11",
            "rating": 1620,
            "tags": ["boss_4_4_6", "panov_boss", "tactical_safety"],
            "en_prompt": (
                "Phase 4 Boss Exam (12/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's safest continuation."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (12/15): визначте 2 дисбаланси, перевагу й "
                "найнадійніший хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["lead_in_development", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["d4", "c4", "e5", "h7"],
            "safety_ucis": ["c6d4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c6d4",
                    "refutation_uci": [],
                    "en_label": (
                        "Spot the tactical safety refutation ...Nxd4! exploiting the pin "
                        "on White's c3 pawn (or ...h6/...O-O)"
                    ),
                    "uk_label": (
                        "Використати тактику ...Nxd4!, граючи на зв'язці пішака c3 по "
                        "діагоналі a5-e1!"
                    ),
                    "en_exp": (
                        "...Nxd4 Nxd4 Qxd4 wins a clean central pawn because c3 is pinned "
                        "to the c2 queen!"
                    ),
                    "uk_exp": (
                        "...Nxd4 Nxd4 Qxd4 виграє центрального пішака, бо c3 зв'язаний із "
                        "ферзем c2!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e8g8",
                    "refutation_uci": ["d3h7"],
                    "en_label": "Castle ...O-O mechanically overlooking White's Bxh7+ threat!",
                    "uk_label": "Автоматично зіграти ...O-O, пропустивши Bxh7+!",
                    "en_exp": "...O-O?? Bxh7+ Kh8 Bd3 drops the h7 pawn for free!",
                    "uk_exp": "...O-O?? Bxh7+ просто віддає пішака h7 задарма!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c8d7",
                    "refutation_uci": ["e1g1"],
                    "en_label": "Play passively ...Bd7 missing the clean tactical win on d4",
                    "uk_label": (
                        "Пасивно зіграти ...Bd7, пропустивши чистий виграш пішака на d4"
                    ),
                    "en_exp": (
                        "Always verify Step 4 (tactical safety)—...Nxd4 wins a pawn "
                        "outright!"
                    ),
                    "uk_exp": (
                        "Завжди перевіряйте тактику — ...Nxd4 одразу виграє центрального "
                        "пішака!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 13,
            "fen": (
                "r1bq1rnk/1ppn2bp/3p2p1/p2Ppp2/1PP1P3/P1N2P2/3NB1PP/1RBQ1RK1 w - - 1 14"
            ),
            "rating": 1640,
            "tags": ["boss_4_4_6", "kid_boss", "queenside_break"],
            "en_prompt": (
                "Phase 4 Boss Exam (13/15): Diagnose the top 2 imbalances, favored side, "
                "and White's strongest continuation."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (13/15): визначте 2 дисбаланси, перевагу й "
                "найсильніший хід білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "initiative"],
            "favored_side": "w",
            "key_squares": ["c5", "b5", "f5", "c7"],
            "safety_ucis": ["d1c2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1c2",
                    "refutation_uci": [],
                    "en_label": (
                        "Coordinate Qc2 (preparing Nb5 and c5) to crash through on White's "
                        "superior queenside"
                    ),
                    "uk_label": (
                        "Зіграти Qc2 (готуючи Nb5 і c5) для вирішального прориву на "
                        "ферзевому фланзі"
                    ),
                    "en_exp": (
                        "Qc2 supports e4/c5, defends b4 indirectly, and prepares Nb5 + c5 "
                        "at maximum speed."
                    ),
                    "uk_exp": "Qc2 підкріплює c5 і готує потужний прорив Nb5 + c5.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e4f5",
                    "refutation_uci": ["g6f5"],
                    "en_label": (
                        "Capture exf5 giving Black open kingside files and central squares"
                    ),
                    "uk_label": "Побити exf5, відкриваючи чорним королівський фланг і центр",
                    "en_exp": (
                        "exf5 gxf5 hands Black everything they dream of on the kingside!"
                    ),
                    "uk_exp": (
                        "exf5 gxf5 віддає чорним усе, про що вони мріють на королівському "
                        "фланзі!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b4a5",
                    "refutation_uci": ["a8a5"],
                    "en_label": "Trade bxa5 activating Black's a8 rook for free",
                    "uk_label": "Побити bxa5, безкоштовно активізуючи чорну туру a8",
                    "en_exp": (
                        "bxa5 Rxa5 hands Black counterplay on the a-file instead of "
                        "pushing c5!"
                    ),
                    "uk_exp": "bxa5 Rxa5 дарує чорним активну туру по вертикалі a!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 14,
            "fen": "r3k2r/1pp3pp/p1pb4/4N3/2N1n1b1/3R4/PPP2PPP/R1B3K1 b kq - 0 12",
            "rating": 1640,
            "tags": ["boss_4_4_6", "ruy_exchange_boss", "tactical_safety"],
            "en_prompt": (
                "Phase 4 Boss Exam (14/15): Diagnose the top 2 imbalances, favored side, "
                "and Black's strongest reply."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (14/15): визначте 2 дисбаланси, перевагу й "
                "найсильніший хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["material", "initiative"],
            "favored_side": "equal",
            "key_squares": ["e5", "c4", "d6", "f2"],
            "safety_ucis": ["g4f5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g4f5",
                    "refutation_uci": [],
                    "en_label": (
                        "Retreat actively with ...Bf5! (keeping the bishop pair and "
                        "creating discovered pin pressure on d3)"
                    ),
                    "uk_label": (
                        "Активно відійти ...Bf5!, зберігаючи два слони й створюючи тиск на "
                        "туру d3"
                    ),
                    "en_exp": (
                        "...Bf5 defends e4 indirectly, preserves the bishop pair, and "
                        "threatens ...O-O-O/...Nxf2!"
                    ),
                    "uk_exp": (
                        "...Bf5 зберігає пару слонів і створює тактичні загрози по "
                        "вертикалі d та лінії f!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d6e5",
                    "refutation_uci": ["c4e5"],
                    "en_label": (
                        "Surrender Black's good d6 bishop on e5 leaving White with active "
                        "knights and open lines"
                    ),
                    "uk_label": "Віддати хорошого слона на e5, активуючи білого коня й тури",
                    "en_exp": (
                        "...Bxe5 Nxe5 leaves Black's g4 bishop hanging and hands White a "
                        "crushing endgame!"
                    ),
                    "uk_exp": (
                        "...Bxe5 Nxe5 підставляє слона g4 і віддає білим виграшний "
                        "ендшпіль!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "g4e6",
                    "refutation_uci": ["c4d6"],
                    "en_label": (
                        "Retreat ...Be6 allowing Nxd6+ Nxd6 Re3 with a solid edge for "
                        "White"
                    ),
                    "uk_label": "Відійти ...Be6, дозволяючи Nxd6+ із руйнуванням структури",
                    "en_exp": (
                        "...Bf5 is far more active, keeping tactical pressure along the "
                        "h7-b1 diagonal."
                    ),
                    "uk_exp": "...Bf5 значно активніше, тримаючи білу туру d3 під рентгеном.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_4_6",
            "idx": 15,
            "fen": "2rq1rk1/pb1nbppp/1pp1pn2/3p4/2PPPB2/5NP1/PPQN1PBP/R2R2K1 b - - 0 12",
            "rating": 1650,
            "tags": ["boss_4_4_6", "catalan_boss", "full_synthesis"],
            "en_prompt": (
                "Phase 4 Boss Exam (15/15): Final synthesis! Diagnose the top 2 "
                "imbalances, favored side, and Black's best move."
            ),
            "uk_prompt": (
                "Фінальний іспит Етапу 4 (15/15): фінальний синтез! Визначте 2 дисбаланси, "
                "перевагу й хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["e4", "c5", "d5", "c8"],
            "safety_ucis": ["c6c5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c6c5",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter-strike immediately with ...c5! contesting White's center "
                        "and unleashing the c8 rook + b7 bishop"
                    ),
                    "uk_label": (
                        "Негайно контратакувати ...c5!, оскаржуючи центр і відкриваючи "
                        "слона b7 і туру c8"
                    ),
                    "en_exp": (
                        "...c5 is the classic dynamic lever that prevents White's e4-e5 "
                        "space bind and activates Black's entire army."
                    ),
                    "uk_exp": (
                        "...c5 — класичний динамічний удар, який не дає білим затиснути "
                        "дошку й оживляє слона b7."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d5e4",
                    "refutation_uci": ["d2e4"],
                    "en_label": (
                        "Release tension with ...dxe4 Nxe4 handing White effortless piece "
                        "centralization"
                    ),
                    "uk_label": (
                        "Зняти напругу ...dxe4 Nxe4, даруючи білим ідеальну централізацію"
                    ),
                    "en_exp": (
                        "...dxe4 Nxe4 lets White dominate d6/e5 while Black's b7 bishop "
                        "stays blocked by c6."
                    ),
                    "uk_exp": (
                        "...dxe4 Nxe4 віддає білим центр, а слон b7 залишається "
                        "заблокованим."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f8e8",
                    "refutation_uci": ["e4e5"],
                    "en_label": "Play passively ...Re8 allowing e5! cramping Black's kingside",
                    "uk_label": "Пасивно зіграти ...Re8, допускаючи затиск після e5!",
                    "en_exp": (
                        "...Re8 e5! kicks the f6 knight and clamps down on the entire "
                        "board!"
                    ),
                    "uk_exp": "...Re8 e5! відтісняє коня f6 і затискає всю позицію чорних!",
                },
            ],
        },
    ]
