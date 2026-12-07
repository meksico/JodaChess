"""Verified Phase 4 Tiers 4.1-4.2 exercise seeds (12 modules, 138 distinct FENs, #62)."""

from __future__ import annotations

from typing import Any


def get_phase4_tier12_seeds() -> list[dict[str, Any]]:
    """Return verified Phase 4 exercise seed payloads (138 distinct-FEN items)."""
    return [
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 1,
            "fen": "r3kbnr/pp1b1ppp/1q2p3/n2pP3/2pP4/P1P2N2/1P1NBPPP/R1BQ1RK1 b kq - 5 9",
            "rating": 1250,
            "tags": ["space", "bad_bishop", "french_advance"],
            "en_prompt": (
                "French Advance structure. Identify the top 2 imbalances and choose "
                "Black's best plan."
            ),
            "uk_prompt": (
                "Структура французького захисту. Визначте 2 головні дисбаланси та оберіть "
                "план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Notice White's e5 space wedge and how Black's c8/d7 bishop is hemmed in "
                "by e6 and d5."
            ),
            "uk_hint": (
                "Зверніть увагу на клин білих e5 та обмеженого слона чорних d7 за пішаками "
                "e6 і d5."
            ),
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["e5", "c4", "d7", "f4"],
            "safety_ucis": ["g8e7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g8e7",
                    "refutation_uci": [],
                    "en_label": (
                        "Reroute ...Ne7-c8-b6 or ...Ng6 to contest key squares around the "
                        "blocked chain"
                    ),
                    "uk_label": (
                        "Перевести коня ...Ne7-g6 або ...Nc8 для боротьби за ключові поля"
                    ),
                    "en_exp": (
                        "Black respects White's kingside space and improves the passive g8 "
                        "knight flexibly."
                    ),
                    "uk_exp": (
                        "Чорні враховують простір білих і гнучко покращують пасивного коня "
                        "g8."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f7f6",
                    "refutation_uci": ["e5f6"],
                    "en_label": (
                        "Immediately rip open the center with ...f6 while still uncastled"
                    ),
                    "uk_label": "Негайно підірвати центр ходом ...f6 із нерокірованим королем",
                    "en_exp": (
                        "Playing ...f6 before developing g8 weakens e6 and invites exf6 "
                        "with an exposed king."
                    ),
                    "uk_exp": (
                        "Хід ...f6 до розвитку g8 послаблює e6 і відкриває короля після "
                        "exf6."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a5b3",
                    "refutation_uci": ["d2b3"],
                    "en_label": "Jump ...Nb3 to force an immediate queenside piece trade",
                    "uk_label": "Стрибнути ...Nb3 для негайного розміну фігур",
                    "en_exp": (
                        "Trading the knight on b3 lets White recapture Nxb3, opening the "
                        "c-file or weakening c4."
                    ),
                    "uk_exp": (
                        "Розмін на b3 дозволяє білим побити Nxb3 і послабити структуру "
                        "чорних."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 2,
            "fen": "r1bqkb1r/5ppp/p1np1n2/1p2p1B1/4P3/N1N5/PPP2PPP/R2QKB1R w KQkq - 0 9",
            "rating": 1270,
            "tags": ["outpost", "backward_pawn", "sveshnikov"],
            "en_prompt": (
                "Sicilian Sveshnikov. Spot the top 2 imbalances and pick White's thematic "
                "move."
            ),
            "uk_prompt": (
                "Сицилійський Свєшніков. Визначте 2 головні дисбаланси та тематичний хід "
                "білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black pushed ...e5 leaving d5 as a permanent hole and d6 backward. Who "
                "guards d5?"
            ),
            "uk_hint": (
                "Після ...e5 поле d5 стало діркою, а d6 — відсталим. Хто захищає поле d5?"
            ),
            "imbalances": ["control_of_key_files_squares", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["d5", "d6", "f6", "c3"],
            "safety_ucis": ["g5f6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g5f6",
                    "refutation_uci": [],
                    "en_label": (
                        "Eliminate the f6 knight to seize undisputed control of the d5 "
                        "outpost"
                    ),
                    "uk_label": (
                        "Усунути коня f6, щоб захопити повний контроль над форпостом d5"
                    ),
                    "en_exp": (
                        "Bxf6 removes a key defender of d5 and saddles Black with doubled "
                        "f-pawns or queen deflection."
                    ),
                    "uk_exp": (
                        "Bxf6 прибирає головного захисника d5 і відкриває білому коню шлях "
                        "на опорне поле."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3d5",
                    "refutation_uci": ["f6d5"],
                    "en_label": (
                        "Leap Nd5 immediately while Black still has two defenders of the "
                        "square"
                    ),
                    "uk_label": "Стрибнути Nd5 одразу, доки чорні ще контролюють це поле",
                    "en_exp": (
                        "After Nd5 Nxd5 Black relieves pressure and can still fight for "
                        "the central squares."
                    ),
                    "uk_exp": (
                        "Після Nd5 Nxd5 чорні знімають тиск і спрощують боротьбу за центр."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a3b5",
                    "refutation_uci": ["a6b5"],
                    "en_label": "Sacrifice the knight on b5 immediately for two pawns",
                    "uk_label": "Одразу пожертвувати коня на b5 за пішака",
                    "en_exp": (
                        "Naxb5 axb5 drops a piece unnecessarily before White has completed "
                        "development."
                    ),
                    "uk_exp": (
                        "Naxb5 axb5 віддає фігуру без достатньої компенсації до завершення "
                        "розвитку."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 3,
            "fen": "r1bq1rk1/ppp1npbp/3p1np1/3Pp3/2P1P3/2N2N2/PP2BPPP/R1BQ1RK1 w - - 1 9",
            "rating": 1280,
            "tags": ["space", "pawn_chain", "kings_indian"],
            "en_prompt": (
                "King's Indian Classical locked center. Tag the top 2 imbalances and "
                "White's wing plan."
            ),
            "uk_prompt": (
                "Староіндійський закритий центр. Визначте 2 головні дисбаланси та "
                "фланговий план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Pawn chains point where you should attack: White's d5 chain points toward "
                "the queenside."
            ),
            "uk_hint": (
                "Пішаковий ланцюг вказує напрямок атаки: білий клин d5 дивиться на "
                "ферзевий фланг."
            ),
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["c5", "d5", "e5", "f5"],
            "safety_ucis": ["f3e1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3e1",
                    "refutation_uci": [],
                    "en_label": (
                        "Reroute Ne1-d3 to prepare the queenside c5 pawn break where White "
                        "holds space"
                    ),
                    "uk_label": (
                        "Перевести Ne1-d3, готуючи фланговий прорив c5 на ферзевому фланзі"
                    ),
                    "en_exp": (
                        "Ne1 clears f3-d3 to back up c4-c5 and also covers kingside "
                        "squares defensively."
                    ),
                    "uk_exp": (
                        "Ne1 звільняє шлях на d3 для підтримки підриву c4-c5 та контролю "
                        "важливих полів."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h2h4",
                    "refutation_uci": ["f6h5"],
                    "en_label": (
                        "Launch a flank pawn storm with h4 on Black's stronger kingside"
                    ),
                    "uk_label": "Почати пішаковий штурм h4 на сильнішому фланзі чорних",
                    "en_exp": (
                        "Pushing h4 weakens White's own castled king on the wing where "
                        "Black prepares ...f5."
                    ),
                    "uk_exp": (
                        "Хід h4 ослаблює власного короля білих саме там, де чорні готують "
                        "...f5."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Sacrifice the knight on e5 to shatter Black's center",
                    "uk_label": "Пожертвувати коня на e5 для руйнування центру",
                    "en_exp": (
                        "Nxe5 dxe5 simply loses a full piece for a pawn with zero tactical "
                        "follow-up."
                    ),
                    "uk_exp": (
                        "Nxe5 dxe5 просто віддає чисту фігуру за пішака без жодної "
                        "тактики."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 4,
            "fen": "r1bqr1k1/pp1nbppp/2p2n2/3p2B1/3P4/2NBPN2/PPQ2PPP/R3K2R w KQ - 6 10",
            "rating": 1290,
            "tags": ["carlsbad", "minority_attack", "semi_open_file"],
            "en_prompt": (
                "QGD Exchange Carlsbad. Identify the top 2 imbalances and select White's "
                "classic plan."
            ),
            "uk_prompt": (
                "Розмінний ферзевий гамбіт (Карлсбад). Визначте 2 дисбаланси й класичний "
                "план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "White has a 2-vs-3 queenside minority and a semi-open c-file targeting "
                "Black's c6 pawn."
            ),
            "uk_hint": (
                "У білих меншість на ферзевому фланзі та напіввідкрита вертикаль c проти "
                "пішака c6."
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["b5", "c5", "c6", "e5"],
            "safety_ucis": ["e1g1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e1g1",
                    "refutation_uci": [],
                    "en_label": (
                        "Castle kingside and launch the queenside minority attack (Rab1, "
                        "b4-b5) against c6"
                    ),
                    "uk_label": (
                        "Зробити рокірування й почати атаку меншості (Rab1, b4-b5) проти "
                        "c6"
                    ),
                    "en_exp": (
                        "Safely castling connects the rooks so White can swing Rab1 and "
                        "advance b4-b5."
                    ),
                    "uk_exp": (
                        "Рокірування з'єднує тури для подальшої атаки меншості Rab1 і "
                        "b4-b5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g5f6",
                    "refutation_uci": ["d7f6"],
                    "en_label": "Immediately surrender the strong dark-squared bishop on f6",
                    "uk_label": "Негайно віддати сильного чорнопольного слона на f6",
                    "en_exp": (
                        "Bxf6 Nxf6 relieves Black's slight cramp and hands Black the "
                        "bishop pair for free."
                    ),
                    "uk_exp": (
                        "Bxf6 Nxf6 знімає скутість чорних і дарує їм перевагу двох слонів."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d3h7",
                    "refutation_uci": ["f6h7"],
                    "en_label": (
                        "Sacrifice the bishop on h7 immediately for a speculative attack"
                    ),
                    "uk_label": "Одразу пожертвувати слона на h7 заради спекулятивної атаки",
                    "en_exp": (
                        "Black's knight on f6 guards h7 cleanly, so Bxh7+ simply loses a "
                        "piece."
                    ),
                    "uk_exp": "Кінь f6 захищає h7, тому Bxh7+ просто програє фігуру.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 5,
            "fen": "r1bqk2r/pppp1ppp/2n5/2b1P3/2Bp2n1/5N2/PPP2PPP/RNBQ1RK1 w kq - 1 7",
            "rating": 1300,
            "tags": ["development_lead", "initiative", "open_center"],
            "en_prompt": (
                "White is castled with an open e-file while Black's king stays on e8. Pick "
                "the imbalances & plan."
            ),
            "uk_prompt": (
                "Білі вже рокірувалися на відкритій лінії e, а король чорних на e8. "
                "Оберіть дисбаланси й план."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "A lead in development is dynamic—strike the uncastled king or loose "
                "pieces with tempo."
            ),
            "uk_hint": (
                "Перевага в розвитку динамічна — атакуйте нерокірованого короля або "
                "незахищені фігури."
            ),
            "imbalances": ["lead_in_development", "initiative"],
            "favored_side": "w",
            "key_squares": ["e1", "e8", "f7", "c5"],
            "safety_ucis": ["c1f4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1f4",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop rapidly with Bf4 (or c3/Re1) to reinforce e5 and keep "
                        "Black's king stranded"
                    ),
                    "uk_label": (
                        "Швидко розвивати фігури (Bf4) для підтримки e5 та тиску на короля "
                        "e8"
                    ),
                    "en_exp": (
                        "Bf4 develops a new piece with purpose, bolsters e5, and prepares "
                        "h3 or Nbd2-Re1."
                    ),
                    "uk_exp": (
                        "Bf4 вводить нову фігуру, зміцнює e5 і готує тиск по вертикалі e."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["e8g8"],
                    "en_label": "Play a slow flank move like a3 to prevent ...Nb4",
                    "uk_label": "Зробити повільний фланговий хід a3 проти ...Nb4",
                    "en_exp": (
                        "Wasting a tempo on a3 lets Black castle immediately and "
                        "neutralize White's dynamic lead."
                    ),
                    "uk_exp": (
                        "Втрата темпу на a3 дозволяє чорним рокіруватися й погасити "
                        "ініціативу."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c4f7",
                    "refutation_uci": ["e8f7"],
                    "en_label": "Sacrifice on f7 right away before rooks or knights can join",
                    "uk_label": "Одразу пожертвувати на f7 без підтримки тур і конів",
                    "en_exp": (
                        "After Bxf7+ Kxf7 Ng5+ Kg8 Black keeps the extra piece and "
                        "consolidates."
                    ),
                    "uk_exp": (
                        "Після Bxf7+ Kxf7 чорні зберігають зайву фігуру й поступово "
                        "консолідуються."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 6,
            "fen": "r1bqkb1r/1p3ppp/p1n1pn2/2p5/P1BP4/4PN2/1P3PPP/RNBQ1RK1 w kq - 1 8",
            "rating": 1300,
            "tags": ["qga", "central_space", "development"],
            "en_prompt": (
                "Queen's Gambit Accepted. Material is equal now; tag the two competing "
                "factors and White's best move."
            ),
            "uk_prompt": (
                "Прийнятий ферзевий гамбіт. Матеріал рівний; визначте два фактори та "
                "найкращий хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Watch the d-file tension and piece mobilization before Black frees the c8 "
                "bishop."
            ),
            "uk_hint": "Стежте за напругою по лінії d та швидким завершенням розвитку фігур.",
            "imbalances": ["material", "lead_in_development"],
            "favored_side": "equal",
            "key_squares": ["d5", "b4", "e2", "d1"],
            "safety_ucis": ["d1e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Connect rooks with Qe2 and prepare Rd1 to seize the open d-file "
                        "and lead in development"
                    ),
                    "uk_label": (
                        "З'єднати тури ходом Qe2 і підготувати Rd1 для контролю лінії d"
                    ),
                    "en_exp": (
                        "Qe2 steps off the d-file so Rd1 arrives with tempo against "
                        "Black's queen and center."
                    ),
                    "uk_exp": (
                        "Qe2 звільняє вертикаль d для тури Rd1, посилюючи перевагу у "
                        "розвитку."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["d8d1"],
                    "en_label": (
                        "Trade queens immediately with dxc5 Qxd1 to enter a sterile "
                        "endgame"
                    ),
                    "uk_label": "Одразу розміняти ферзів ходом dxc5 Qxd1",
                    "en_exp": (
                        "dxc5 Qxd1 Rxd1 Bxc5 helps Black develop the f8 bishop with tempo "
                        "and equalizes easily."
                    ),
                    "uk_exp": (
                        "dxc5 Qxd1 Rxd1 Bxc5 допомагає чорним вивести слона з темпом і "
                        "легко зрівняти гру."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b1c3",
                    "refutation_uci": ["c5d4"],
                    "en_label": (
                        "Develop Nc3 blindly into ...cxd4 without checking the resulting "
                        "isolated pawn"
                    ),
                    "uk_label": "Автоматично зіграти Nc3 під ...cxd4 без підготовки тури на d1",
                    "en_exp": (
                        "While playable, Qe2 first avoids allowing Black an early "
                        "comfortable blockade on d5."
                    ),
                    "uk_exp": (
                        "Qe2 точніше, бо одразу готує Rd1 і не дає чорним комфортно "
                        "заблокувати центр."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 7,
            "fen": "r1b1kbnr/1pp3pp/p4p2/2p5/4P3/1N6/PPP2PPP/RNBR2K1 b kq - 0 9",
            "rating": 1310,
            "tags": ["ruy_exchange", "bishop_pair", "pawn_majority"],
            "en_prompt": (
                "Ruy Lopez Exchange endgame. Tag the classic imbalance trade-off and "
                "Black's best plan."
            ),
            "uk_prompt": (
                "Розмінний іспанський ендшпіль. Визначте класичний обмін дисбалансів і "
                "план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "White owns a healthy 4-vs-3 kingside majority; Black owns the bishop "
                "pair."
            ),
            "uk_hint": (
                "Білі мають здорову більшість 4-на-3 на королівському фланзі, а чорні — "
                "двох слонів."
            ),
            "imbalances": ["pawn_structure", "superior_minor_piece"],
            "favored_side": "equal",
            "key_squares": ["f4", "e5", "c5", "d8"],
            "safety_ucis": ["c8d7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c8d7",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop swiftly (...Bd7, ...O-O-O) so the bishop pair stays "
                        "active on open diagonals"
                    ),
                    "uk_label": (
                        "Швидко розвиватися (...Bd7, ...O-O-O), активуючи пару слонів по "
                        "відкритих лініях"
                    ),
                    "en_exp": (
                        "Black's bishop pair compensates for the doubled c-pawns only when "
                        "both bishops are active."
                    ),
                    "uk_exp": (
                        "Пара слонів чорних компенсує здвоєні пішаки лише за активної гри "
                        "по діагоналях."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c8e6",
                    "refutation_uci": ["c1f4"],
                    "en_label": "Park the bishop on e6 before securing the c7 pawn against Bf4",
                    "uk_label": (
                        "Поставити слона на e6, залишивши пішака c7 без захисту від Bf4"
                    ),
                    "en_exp": (
                        "After ...Be6 Bf4 White hits c7 immediately and disrupts Black's "
                        "queenside."
                    ),
                    "uk_exp": (
                        "Після ...Be6 Bf4 білі одразу атакують c7 та порушують координацію "
                        "чорних."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c5c4",
                    "refutation_uci": ["b3a5"],
                    "en_label": "Push ...c4 to chase White's knight away from b3",
                    "uk_label": "Штовхнути ...c4, щоб прогнати білого коня з b3",
                    "en_exp": (
                        "...c4 hands White's knight a strong post on a5 attacking b7 and "
                        "weakens Black's structure."
                    ),
                    "uk_exp": (
                        "...c4 віддає білому коню сильне поле a5 з атакою на b7 і "
                        "послаблює пішаки."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 8,
            "fen": "r1bqnrk1/p2p1ppp/1pn1p3/2p5/2PPP3/P1PB4/4NPPP/R1BQK2R w KQ - 1 10",
            "rating": 1320,
            "tags": ["nimzo_samisch", "bishop_pair", "doubled_pawns"],
            "en_prompt": (
                "Nimzo-Indian Sämisch. White has doubled c-pawns vs bishop pair & center. "
                "Choose White's plan."
            ),
            "uk_prompt": (
                "Захист Німцовича (Земіш). У білих здвоєні пішаки c проти двох слонів і "
                "центру. Оберіть план."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black eyes c4 with ...Ba6 and ...Na5. White wants rapid kingside "
                "mobilization."
            ),
            "uk_hint": (
                "Чорні націлюються на c4 ходами ...Ba6 та ...Na5. Білим потрібна швидка "
                "гра на королівському фланзі."
            ),
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["c4", "a6", "f4", "e4"],
            "safety_ucis": ["e1g1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e1g1",
                    "refutation_uci": [],
                    "en_label": (
                        "Castle and launch kingside expansion (f4-f5, Ng3) using the "
                        "bishop pair and central space"
                    ),
                    "uk_label": (
                        "Рокіруватися й почати атаку на королівському фланзі (f4-f5, Ng3) "
                        "за підтримки двох слонів"
                    ),
                    "en_exp": (
                        "White's doubled c4 pawn is weak statically, so White must press "
                        "dynamically on the kingside."
                    ),
                    "uk_exp": (
                        "Статичну слабкість c4 білі компенсують потужним наступом на "
                        "королівському фланзі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4d5",
                    "refutation_uci": ["c6a5"],
                    "en_label": "Lock the center early with d5 before castling",
                    "uk_label": "Рано закрити центр ходом d5 ще до рокірування",
                    "en_exp": (
                        "d5 closes diagonals for White's bishop pair and gives Black's "
                        "knight a dream square on a5-c4."
                    ),
                    "uk_exp": (
                        "d5 закриває діагоналі власним слонам і дарує коню чорних ідеальну "
                        "стоянку на a5."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e4e5",
                    "refutation_uci": ["d7d6"],
                    "en_label": (
                        "Push e5 immediately to chase nothing while leaving d4 and c4 "
                        "rigid"
                    ),
                    "uk_label": "Штовхнути e5 одразу, фіксуючи власну пішакову структуру",
                    "en_exp": (
                        "e5 lets Black strike back with ...d6 and undermines White's "
                        "overextended center."
                    ),
                    "uk_exp": (
                        "e5 дозволяє чорним підірвати центр ходом ...d6 і послаблює "
                        "пішаковий клин."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 9,
            "fen": "r1b1k2r/ppppnppp/6q1/2b1n3/3NP3/2P1B3/PP2BPPP/RN1Q1RK1 b kq - 6 9",
            "rating": 1320,
            "tags": ["scotch", "initiative", "central_control"],
            "en_prompt": (
                "Scotch Game middlegame. Black's queen jumped to g6 attacking e4. Diagnose "
                "and choose Black's reply."
            ),
            "uk_prompt": (
                "Шотландська партія. Ферзь чорних вийшов на g6, атакуючи e4. Оцініть "
                "позицію й оберіть хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": "Is grabbing the e4 pawn safe while Black's king is still on e8?",
            "uk_hint": "Чи безпечно брати пішака e4, доки король чорних усе ще на e8?",
            "imbalances": ["lead_in_development", "initiative"],
            "favored_side": "w",
            "key_squares": ["e4", "g6", "f4", "d4"],
            "safety_ucis": ["d7d6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d7d6",
                    "refutation_uci": [],
                    "en_label": (
                        "Consolidate with ...d6 and prepare ...O-O instead of greedily "
                        "grabbing e4"
                    ),
                    "uk_label": (
                        "Зміцнитися ходом ...d6 і підготувати ...O-O замість жадібного "
                        "взяття e4"
                    ),
                    "en_exp": (
                        "Completing development respects White's lead in development and "
                        "keeps the position balanced."
                    ),
                    "uk_exp": (
                        "Завершення розвитку поважає перевагу білих у часі та утримує "
                        "рівновагу."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g6e4",
                    "refutation_uci": ["b1d2"],
                    "en_label": "Snatch the free central pawn with ...Qxe4",
                    "uk_label": "Забрати центрального пішака ходом ...Qxe4",
                    "en_exp": (
                        "Grabbing e4 walks into Nd2 and f4/Re1 tempo gains while Black's "
                        "king is stranded on e8."
                    ),
                    "uk_exp": (
                        "Взяття ...Qxe4 потрапляє під темпи Nd2 та Re1 при нерокірованому "
                        "королі чорних."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e5g4",
                    "refutation_uci": ["e2g4"],
                    "en_label": "Jump ...Ng4 attacking the e3 bishop immediately",
                    "uk_label": "Стрибнути ...Ng4, атакуючи слона e3",
                    "en_exp": "White simply captures Bxg4 winning a clean minor piece!",
                    "uk_exp": "Білі просто забирають Bxg4, виграючи чисту легку фігуру!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 10,
            "fen": "r2qkb1r/pp2nppp/2n1p3/3pPb2/3N4/4B3/PPP1BPPP/RN1Q1RK1 w kq - 3 9",
            "rating": 1330,
            "tags": ["caro_kann_advance", "space", "minor_piece"],
            "en_prompt": (
                "Caro-Kann Advance. Black got the light bishop outside the chain, while "
                "White holds e5 space."
            ),
            "uk_prompt": (
                "Каро-Канн, закритий варіант. Чорні вивели слона f5, білі мають простір "
                "e5. Оберіть план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Should White keep tension or trade off Black's prized light-squared "
                "bishop on f5?"
            ),
            "uk_hint": (
                "Чи варто білим зберегти напругу або розміняти активного білопольного "
                "слона чорних на f5?"
            ),
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["f5", "e5", "c5", "d4"],
            "safety_ucis": ["e2b5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e2b5",
                    "refutation_uci": [],
                    "en_label": (
                        "Pin the c6 knight with Bb5 (or play f4) to fight for central "
                        "space and initiative"
                    ),
                    "uk_label": (
                        "Зв'язати коня c6 ходом Bb5, підтримуючи простір і тиск у центрі"
                    ),
                    "en_exp": (
                        "Bb5 develops actively, defends e5 indirectly, and prepares c4 or "
                        "Nd2-f3."
                    ),
                    "uk_exp": (
                        "Bb5 активно розвиває тиск, побічно захищає e5 і готує підрив c4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c6",
                    "refutation_uci": ["e7c6"],
                    "en_label": "Trade knights on c6 immediately to simplify",
                    "uk_label": "Негайно розміняти конів на c6 для спрощення",
                    "en_exp": (
                        "Nxc6 Nxc6 improves Black's passive e7 knight and leaves e5 under "
                        "heavy attack."
                    ),
                    "uk_exp": (
                        "Nxc6 Nxc6 покращує пасивного коня e7 і посилює тиск чорних на e5."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e2g4",
                    "refutation_uci": ["f5g4"],
                    "en_label": "Offer a light-squared bishop trade via Bg4",
                    "uk_label": "Запропонувати розмін слонів ходом Bg4",
                    "en_exp": (
                        "Bg4 drops the e5 pawn after ...Bxg4 Qxg4 Nxe5—always check "
                        "tactical safety!"
                    ),
                    "uk_exp": (
                        "Після Bg4 Bxg4 Qxg4 Nxe5 білі втрачають центрального пішака e5!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 11,
            "fen": "r1bqk1nr/ppp2ppp/1bnp4/8/2BPP3/5N2/P4PPP/RNBQ1RK1 w kq - 1 9",
            "rating": 1340,
            "tags": ["evans_gambit", "material_vs_dev", "initiative"],
            "en_prompt": (
                "Evans Gambit. White is down a pawn for a huge center and lead in "
                "development. Choose White's plan."
            ),
            "uk_prompt": (
                "Гамбіт Еванса. Білі без пішака за потужний центр і випередження в "
                "розвитку. Оберіть план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Down a pawn, White must keep Black's king uncastled and pieces tied down "
                "with rapid development."
            ),
            "uk_hint": (
                "Без пішака білі мусять швидко розвивати фігури й тиснути на центр до "
                "рокірування чорних."
            ),
            "imbalances": ["material", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["d5", "b2", "a3", "e5"],
            "safety_ucis": ["b1c3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b1c3",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop Nc3 (preparing Ba3, Re1, d5) to turn the development lead "
                        "into a direct attack"
                    ),
                    "uk_label": (
                        "Розвинути Nc3 (з ідеєю Ba3, Re1, d5), перетворюючи темпи на атаку"
                    ),
                    "en_exp": (
                        "Nc3 reinforces d4/e4, prepares Nd5 or Ba3, and keeps maximum "
                        "dynamic pressure."
                    ),
                    "uk_exp": (
                        "Nc3 зміцнює центр, готує Nd5 або Ba3 і зберігає високу динаміку."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4f7",
                    "refutation_uci": ["e8f7"],
                    "en_label": (
                        "Sacrifice a piece on f7 immediately before bringing the queenside "
                        "into play"
                    ),
                    "uk_label": (
                        "Одразу пожертвувати слона на f7 без участі фігур ферзевого флангу"
                    ),
                    "en_exp": (
                        "Bxf7+ Kxf7 leaves White down a whole piece with the b1 knight and "
                        "c1 bishop still asleep."
                    ),
                    "uk_exp": (
                        "Bxf7+ Kxf7 залишає білих без фігури при нерозвиненому ферзевому "
                        "фланзі."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d1b3",
                    "refutation_uci": ["c6a5"],
                    "en_label": (
                        "Attack f7 prematurely with Qb3 allowing Black to fork queen and "
                        "bishop"
                    ),
                    "uk_label": (
                        "Передчасно атакувати f7 ходом Qb3, дозволяючи вилку на ферзя й "
                        "слона"
                    ),
                    "en_exp": (
                        "After Qb3 Na5! Black trades off White's prized c4 attacking "
                        "bishop with tempo."
                    ),
                    "uk_exp": (
                        "Після Qb3 Na5! чорні з темпом знищують головного атакувального "
                        "слона c4."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_1",
            "idx": 12,
            "fen": "rnbqr1k1/pp3pbp/3p1np1/2pP4/4P3/2N2N2/PP2BPPP/R1BQ1RK1 w - - 6 10",
            "rating": 1350,
            "tags": ["benoni", "pawn_majority", "space"],
            "en_prompt": (
                "Modern Benoni. White has central space (d5+e4); Black eyes the e-file and "
                "queenside majority."
            ),
            "uk_prompt": (
                "Модерн-Беноні. Білі володіють центром (d5+e4), чорні тиснуть на e4 і "
                "ферзевий фланг."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black's ...Re8 attacks e4; defend it harmoniously while keeping the c4 "
                "square for a knight."
            ),
            "uk_hint": (
                "Чорна тура ...Re8 атакує e4; захистіть пішака гармонійно, готуючи коня на "
                "c4."
            ),
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "w",
            "key_squares": ["e4", "e5", "c4", "b5"],
            "safety_ucis": ["f3d2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3d2",
                    "refutation_uci": [],
                    "en_label": (
                        "Defend e4 with Nd2, eyeing the ideal c4 outpost and supporting f4 "
                        "or a4"
                    ),
                    "uk_label": "Захистити e4 ходом Nd2, націлюючи коня на ідеальне поле c4",
                    "en_exp": (
                        "Nd2 guards e4 solidly, avoids blocking the f-pawn, and heads for "
                        "the classic c4 square."
                    ),
                    "uk_exp": (
                        "Nd2 надійно захищає e4 і прямує на класичний форпост c4 проти d6."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e4e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Push e5 prematurely before supporting the central break",
                    "uk_label": "Передчасно штовхнути e5 без підтримки фігур",
                    "en_exp": (
                        "e5 dxe5 simply drops a central pawn and awakens Black's g7 "
                        "bishop."
                    ),
                    "uk_exp": (
                        "e5 dxe5 просто віддає центрального пішака й оживляє чорного слона "
                        "g7."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e2d3",
                    "refutation_uci": ["c5c4"],
                    "en_label": "Defend e4 with Bd3, stepping into Black's queenside pawn fork",
                    "uk_label": "Захистити e4 слоном на d3 під темпове просування чорних",
                    "en_exp": (
                        "After Bd3 c4! Black gains queenside space with tempo against the "
                        "d3 bishop."
                    ),
                    "uk_exp": (
                        "Після Bd3 c4! чорні з темпом захоплюють простір на ферзевому "
                        "фланзі."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 1,
            "fen": "r1bq1rk1/pp2bppp/2n2n2/2pp4/3P4/2N2NP1/PP2PPBP/R1BQ1RK1 w - - 5 9",
            "rating": 1280,
            "tags": ["tarrasch_iqp", "static_vs_dynamic", "pawn_structure"],
            "en_prompt": (
                "Tarrasch Defense IQP. Black accepts a static d5 weakness for dynamic "
                "piece activity. White to move."
            ),
            "uk_prompt": (
                "Захист Тарраша (ІФП). Чорні приймають статичну слабкість d5 заради "
                "активності. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Increase pressure on the static d5 pawn before Black's pieces become too "
                "active."
            ),
            "uk_hint": (
                "Посилюйте тиск на статичну слабкість d5, доки фігури чорних не розгорнули "
                "ініціативу."
            ),
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "w",
            "key_squares": ["d4", "d5", "c5", "g2"],
            "safety_ucis": ["c1g5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1g5",
                    "refutation_uci": [],
                    "en_label": (
                        "Pin the f6 defender of d5 with Bg5 to target Black's static "
                        "isolated pawn"
                    ),
                    "uk_label": (
                        "Зв'язати захисника d5 ходом Bg5, посилюючи тиск на ізольованого "
                        "пішака"
                    ),
                    "en_exp": (
                        "Bg5 develops actively and directly attacks Black's control over "
                        "the d5 and d4 squares."
                    ),
                    "uk_exp": "Bg5 розвиває слона й підриває захист ключового поля d5.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["e7c5"],
                    "en_label": (
                        "Capture dxc5 immediately to help Black develop the e7 bishop with "
                        "tempo"
                    ),
                    "uk_label": "Одразу побити dxc5, допомагаючи чорному слону вийти з темпом",
                    "en_exp": (
                        "Premature dxc5 frees Black's pieces before White has built "
                        "pressure on d5."
                    ),
                    "uk_exp": "Передчасне dxc5 звільняє фігури чорних без створення тиску.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["c5d4"],
                    "en_label": "Jump Ne5 immediately ignoring the tension on d4",
                    "uk_label": "Стрибнути Ne5, ігноруючи напругу на d4",
                    "en_exp": (
                        "Ne5 cxd4 Nxc6 bxc6 Qxd4 leaves Black's structure repaired and "
                        "active."
                    ),
                    "uk_exp": (
                        "Після Ne5 cxd4 чорні виправляють структуру й отримують активну "
                        "гру."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 2,
            "fen": "r1bq1rk1/pp2nppp/2n1p3/2ppP3/3P2Q1/P1PB4/2P2PPP/R1B1K1NR w KQ - 5 9",
            "rating": 1300,
            "tags": ["winawer", "static_vs_dynamic", "kingside_attack"],
            "en_prompt": (
                "French Winawer. White's c-pawns are statically damaged, but White has "
                "kingside dynamics."
            ),
            "uk_prompt": (
                "Французький Вінавер. Пішаки c білих статично зіпсовані, але є динаміка на "
                "короля. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Never sit passively with damaged pawns—develop kingside attackers toward "
                "Black's king."
            ),
            "uk_hint": (
                "Із зіпсованою структурою не можна грати пасивно — вводьте фігури в атаку "
                "на короля."
            ),
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "w",
            "key_squares": ["g7", "h7", "c3", "f6"],
            "safety_ucis": ["g4h5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g4h5",
                    "refutation_uci": [],
                    "en_label": (
                        "Press dynamically with Qh5 (or Nf3) creating immediate threats "
                        "against h7 and dark squares"
                    ),
                    "uk_label": (
                        "Тиснути динамічно ходом Qh5, створюючи прямі загрози на h7 і "
                        "чорних полях"
                    ),
                    "en_exp": (
                        "Qh5 threatens Qxh7# and forces ...Ng6 or ...h6, creating concrete "
                        "kingside hooks."
                    ),
                    "uk_exp": (
                        "Qh5 загрожує матом на h7 і змушує чорних ослабити прикриття "
                        "короля."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["c6e5"],
                    "en_label": "Trade pawns with dxc5 to undouble the c-pawns",
                    "uk_label": "Побити dxc5, намагаючись роздвоїти пішаки c",
                    "en_exp": (
                        "dxc5 drops the crucial e5 wedge to ...Nxe5 and hands Black the "
                        "initiative."
                    ),
                    "uk_exp": (
                        "dxc5 віддає ключового пішака e5 після ...Nxe5 і передає "
                        "ініціативу чорним."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d3h7",
                    "refutation_uci": ["g8h7"],
                    "en_label": "Sacrifice Bxh7+ before the g1 knight can reach g5",
                    "uk_label": "Пожертвувати Bxh7+ доки кінь g1 не може підтримати атаку",
                    "en_exp": (
                        "Bxh7+ Kxh7 Qh5+ Kg8 loses a bishop cleanly because no knight "
                        "supports the attack."
                    ),
                    "uk_exp": (
                        "Bxh7+ Kxh7 віддає слона без матової атаки, бо білі фігури ще не в "
                        "грі."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 3,
            "fen": "r1bq1rk1/pp2ppbp/2n3p1/2p5/2BPP3/2P1B3/P3NPPP/R2Q1RK1 b - - 5 10",
            "rating": 1320,
            "tags": ["grunfeld", "static_vs_dynamic", "center_pressure"],
            "en_prompt": (
                "Grünfeld Exchange. White has a static broad center; Black has dynamic "
                "piece pressure on d4."
            ),
            "uk_prompt": (
                "Розмінний Грюнфельд. Білі мають широкий центр, чорні — динамічний тиск на "
                "d4. Хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black must keep undermining White's d4-c3 center before White "
                "consolidates."
            ),
            "uk_hint": (
                "Чорні мусять постійно підривати центр d4-c3, не даючи білим закріпитися."
            ),
            "imbalances": ["space", "initiative"],
            "favored_side": "equal",
            "key_squares": ["d4", "c3", "a5", "c5"],
            "safety_ucis": ["c8g4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c8g4",
                    "refutation_uci": [],
                    "en_label": (
                        "Increase pressure on d4 with ...Bg4 (or ...Qc7/...Na5) to provoke "
                        "...f3 weaknesses"
                    ),
                    "uk_label": "Посилити тиск на d4 ходом ...Bg4, провокуючи ослаблення ...f3",
                    "en_exp": (
                        "...Bg4 forces f3, weakening White's dark squares and keeping d4 "
                        "under dynamic fire."
                    ),
                    "uk_exp": (
                        "...Bg4 викликає хід f3, що ослаблює чорні поля й зберігає тиск на "
                        "центр."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["d4d5"],
                    "en_label": "Play slowly with ...b6 ignoring White's central advance",
                    "uk_label": "Грати повільно ...b6, ігноруючи загрозу просування центру",
                    "en_exp": (
                        "Slow play lets White push d5! gaining space and locking out "
                        "Black's g7 bishop."
                    ),
                    "uk_exp": (
                        "Повільна гра дозволяє білим зіграти d5! із затиском чорного слона "
                        "g7."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c6d4",
                    "refutation_uci": ["c3d4"],
                    "en_label": "Sacrifice the knight on d4 immediately",
                    "uk_label": "Одразу пожертвувати коня на d4",
                    "en_exp": (
                        "...Nxd4 cxd4 simply drops a full piece because White recaptures "
                        "solidly."
                    ),
                    "uk_exp": "...Nxd4 cxd4 просто віддає фігуру без компенсації.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 4,
            "fen": "r2q1rk1/pp1bppbp/2np1np1/8/2BNP3/2N1BP2/PPPQ2PP/2KR3R b - - 6 10",
            "rating": 1330,
            "tags": ["sicilian_dragon", "opposite_castling", "dynamic_race"],
            "en_prompt": (
                "Sicilian Dragon opposite-side castling. Pure dynamic race! Identify the "
                "imbalances and Black's move."
            ),
            "uk_prompt": (
                "Варіант Дракона, різносторонні рокірування. Чиста динамічна гонка! "
                "Оберіть хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "In opposite-side castling, seize the semi-open c-file immediately—never "
                "play timidly."
            ),
            "uk_hint": (
                "При різносторонніх рокіруваннях негайно захоплюйте напіввідкриту "
                "вертикаль c."
            ),
            "imbalances": ["initiative", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["c4", "h5", "c8", "h6"],
            "safety_ucis": ["a8c8"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a8c8",
                    "refutation_uci": [],
                    "en_label": (
                        "Place the rook on the semi-open c-file (...Rc8) threatening "
                        "...Ne5-c4 counterplay"
                    ),
                    "uk_label": (
                        "Поставити туру на напіввідкриту лінію c (...Rc8) із загрозою "
                        "...Ne5-c4"
                    ),
                    "en_exp": (
                        "...Rc8 activates Black's rook directly against White's king and "
                        "c4 bishop."
                    ),
                    "uk_exp": (
                        "...Rc8 спрямовує туру просто на короля білих і готує вторгнення "
                        "на c4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h7h5",
                    "refutation_uci": ["c4b3"],
                    "en_label": (
                        "Defend passively on the kingside with ...h5 before mobilizing the "
                        "queenside"
                    ),
                    "uk_label": (
                        "Пасивно оборонятися ...h5, затримуючи контргру на ферзевому "
                        "фланзі"
                    ),
                    "en_exp": (
                        "Slow defensive pawn pushes on the kingside create hooks for g4 "
                        "while stalling Black's attack."
                    ),
                    "uk_exp": (
                        "Повільні ходи пішаками на королівському фланзі лише створюють "
                        "зачіпки для білої атаки."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c6d4",
                    "refutation_uci": ["e3d4"],
                    "en_label": "Trade knights on d4 without activating the c8 rook",
                    "uk_label": "Розміняти конів на d4 без активізації тури на c8",
                    "en_exp": (
                        "...Nxd4 Bxd4 centralizes White's bishop and speeds up White's "
                        "h4-h5 attack."
                    ),
                    "uk_exp": (
                        "...Nxd4 Bxd4 централізує білого слона й прискорює штурм h4-h5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 5,
            "fen": "r1bq1rk1/ppp1bppp/8/3p4/1nPPn3/5N2/PP2BPPP/RNBQ1RK1 w - - 3 10",
            "rating": 1310,
            "tags": ["petroff", "dynamic_vs_static", "central_tension"],
            "en_prompt": (
                "Petroff Defense. Black has a dynamic knight on e4; White has queenside "
                "space and central tension."
            ),
            "uk_prompt": (
                "Російська партія. У чорних активний кінь e4, у білих — простір і напруга "
                "в центрі. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop with tempo and contest Black's outpost on e4 rather than "
                "retreating."
            ),
            "uk_hint": "Розвивайте фігури з темпом і тисніть на центр замість пасивних ходів.",
            "imbalances": ["space", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["d5", "e4", "c3", "e1"],
            "safety_ucis": ["b1c3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b1c3",
                    "refutation_uci": [],
                    "en_label": (
                        "Challenge the e4 outpost immediately with Nc3 while developing "
                        "harmoniously"
                    ),
                    "uk_label": "Одразу кинути виклик коню e4 ходом Nc3, завершуючи розвиток",
                    "en_exp": (
                        "Nc3 puts direct pressure on e4 and d5, preventing Black from "
                        "cementing the outpost."
                    ),
                    "uk_exp": (
                        "Nc3 створює прямий тиск на e4 та d5, не даючи чорним закріпити "
                        "коня."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["b4c6"],
                    "en_label": (
                        "Waste time chasing the b4 knight with a3 before challenging e4"
                    ),
                    "uk_label": "Витратити темп на a3 проти коня b4 до боротьби за e4",
                    "en_exp": (
                        "a3 helps Black's knight return smoothly to c6 with extra pressure "
                        "on d4."
                    ),
                    "uk_exp": (
                        "a3 лише повертає чорного коня на корисне поле c6 із тиском на d4."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c4c5",
                    "refutation_uci": ["b7b6"],
                    "en_label": "Push c5 to close the queenside and release central tension",
                    "uk_label": "Зіграти c5, знімаючи напругу в центрі",
                    "en_exp": (
                        "c5 releases pressure on d5 and gives Black a solid unchallenged "
                        "outpost on e4."
                    ),
                    "uk_exp": (
                        "c5 знімає тиск на d5 і дозволяє чорним легко підірвати фланг "
                        "ходом ...b6."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 6,
            "fen": "rn1qk2r/p3bppp/bpp1pn2/3p4/2PP4/1P3NP1/P2BPPBP/RN1Q1RK1 w kq - 0 9",
            "rating": 1320,
            "tags": ["queens_indian", "static_vs_dynamic", "central_tension"],
            "en_prompt": (
                "Queen's Indian Defense. Black attacks c4 dynamically; White has the long "
                "g2 diagonal."
            ),
            "uk_prompt": (
                "Новоіндійський захист. Чорні тиснуть на c4, білі контролюють діагональ "
                "g2. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Keep central flexibility and defend c4 dynamically without conceding a "
                "weak pawn."
            ),
            "uk_hint": "Збережіть гнучкість центру й захистіть c4 без структурних поступок.",
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["c4", "e4", "d5", "g2"],
            "safety_ucis": ["f3e5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3e5",
                    "refutation_uci": [],
                    "en_label": (
                        "Centralize with Ne5 to unleash the g2 bishop and pressure c6 "
                        "immediately"
                    ),
                    "uk_label": "Централізувати коня Ne5, відкриваючи слона g2 і тиснучи на c6",
                    "en_exp": (
                        "Ne5 dynamically uses the long diagonal and prevents Black from "
                        "easily equalizing."
                    ),
                    "uk_exp": (
                        "Ne5 розкриває батарею по діагоналі h1-a8 і створює неприємний "
                        "тиск на c6."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4d5",
                    "refutation_uci": ["c6d5"],
                    "en_label": (
                        "Release the tension with cxd5 giving Black a solid central wall"
                    ),
                    "uk_label": "Зняти напругу ходом cxd5, зміцнюючи центр чорних",
                    "en_exp": (
                        "cxd5 cxd5 blunts White's g2 bishop and gives Black easy "
                        "development along the c-file."
                    ),
                    "uk_exp": "cxd5 cxd5 притуплює слона g2 і відкриває чорним вертикаль c.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b1a3",
                    "refutation_uci": ["e7a3"],
                    "en_label": "Defend c4 awkwardly with Na3 on the rim",
                    "uk_label": "Незграбно захистити c4 конем на краю дошки Na3",
                    "en_exp": "Na3 simply loses a piece to ...Bxa3!",
                    "uk_exp": "Na3 просто втрачає фігуру після ...Bxa3!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 7,
            "fen": "r1bq1rk1/2p1bppp/p1n2n2/1p1pp3/4P3/1BP2N2/PP1P1PPP/RNBQR1K1 w - - 0 9",
            "rating": 1350,
            "tags": ["marshall_attack", "dynamic_gambit", "initiative"],
            "en_prompt": (
                "Marshall Attack! Black sacrifices the e5 pawn for rapid kingside "
                "initiative. White to respond."
            ),
            "uk_prompt": (
                "Контратака Маршалла! Чорні жертвують пішака e5 за ініціативу. Як грати "
                "білим?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Accepting the central pawn keeps material if White immediately "
                "consolidates the center."
            ),
            "uk_hint": (
                "Прийняття центрального пішака виправдане, якщо білі чітко тримають центр."
            ),
            "imbalances": ["material", "initiative"],
            "favored_side": "equal",
            "key_squares": ["e5", "d5", "h2", "e1"],
            "safety_ucis": ["e4d5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e4d5",
                    "refutation_uci": [],
                    "en_label": (
                        "Accept exd5 Nxd5 Nxe5 with concrete calculation rather than "
                        "retreating passively"
                    ),
                    "uk_label": (
                        "Прийняти виклик exd5 із конкретним розрахунком замість пасивного "
                        "відступу"
                    ),
                    "en_exp": (
                        "exd5 is the principled response—White accepts the static pawn and "
                        "prepares solid defense."
                    ),
                    "uk_exp": (
                        "exd5 — принципова відповідь: білі беруть статичний матеріал і "
                        "готують точний захист."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d2d3",
                    "refutation_uci": ["d5e4"],
                    "en_label": "Decline passively with d3 and allow Black free central space",
                    "uk_label": "Пасивно відхилити жертву ходом d3",
                    "en_exp": (
                        "d3 dxe4 dxe4 Qxd1 Bxd1 hands Black an effortless queenside and "
                        "central edge."
                    ),
                    "uk_exp": (
                        "d3 dxe4 спрощує гру на користь чорних із комфортним простором."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["c6e5"],
                    "en_label": "Grab e5 with the knight before trading on d5",
                    "uk_label": "Взяти e5 конем ще до розміну на d5",
                    "en_exp": (
                        "Nxe5 Nxe5 exd5 Nd3! hands Black a crushing initiative for free."
                    ),
                    "uk_exp": "Nxe5 Nxe5 exd5 Nd3! дає чорним руйнівну ініціативу.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 8,
            "fen": "rn1qkb1r/ppp2ppp/8/3pP3/6b1/2P2N2/P1PPQ1PP/R1B1KB1R b KQkq - 0 7",
            "rating": 1310,
            "tags": ["vienna_gambit", "static_vs_dynamic", "development"],
            "en_prompt": (
                "Vienna Game. White has doubled c-pawns statically, but a central e5 wedge "
                "and open b-file."
            ),
            "uk_prompt": (
                "Віденська партія. У білих здвоєні пішаки c, але клин e5 і відкрита лінія "
                "b. Хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black's king is still in the center—finish kingside development before "
                "White attacks."
            ),
            "uk_hint": "Король чорних ще в центрі — завершіть розвиток королівського флангу.",
            "imbalances": ["lead_in_development", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["b2", "d4", "c3", "e8"],
            "safety_ucis": ["f8e7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f8e7",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop ...Be7 to castle quickly and neutralize White's dynamic "
                        "e-file pressure"
                    ),
                    "uk_label": (
                        "Розвинути ...Be7 для швидкого рокірування й нейтралізації тиску "
                        "по лінії e"
                    ),
                    "en_exp": (
                        "...Be7 prepares ...O-O so Black can later exploit White's static "
                        "c-pawn weaknesses."
                    ),
                    "uk_exp": (
                        "...Be7 готує ...O-O, після чого чорні зможуть атакувати статичну "
                        "слабкість c3."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g4f3",
                    "refutation_uci": ["e2f3"],
                    "en_label": "Trade off the active g4 bishop on f3 right away",
                    "uk_label": "Негайно розміняти активного слона g4 на f3",
                    "en_exp": (
                        "...Bxf3 Qxf3 hands White the bishop pair and an active queen "
                        "targeting d5 and b7."
                    ),
                    "uk_exp": (
                        "...Bxf3 Qxf3 дарує білим пару слонів і активного ферзя проти d5 "
                        "та b7."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d5d4",
                    "refutation_uci": ["c3d4"],
                    "en_label": (
                        "Sacrifice the d5 pawn with ...d4 to open lines while still "
                        "uncastled"
                    ),
                    "uk_label": (
                        "Пожертвувати пішака ходом ...d4, відкриваючи лінії при королі на "
                        "e8"
                    ),
                    "en_exp": (
                        "...d4 cxd4 simply drops a central pawn and repairs White's "
                        "doubled c-pawns!"
                    ),
                    "uk_exp": (
                        "...d4 cxd4 просто віддає пішака і виправляє здвоєні пішаки білих!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 9,
            "fen": "r2qkb1r/pp1bpppp/5n2/n2p4/Q2P1B2/2N1P3/PP3PPP/R3KBNR w KQkq - 5 9",
            "rating": 1320,
            "tags": ["exchange_slav", "initiative", "piece_coordination"],
            "en_prompt": (
                "Exchange Slav. Black's knight stepped to the rim on a5 to defend b7. "
                "White to keep the initiative."
            ),
            "uk_prompt": (
                "Розмінна слов'янська. Чорний кінь відійшов на край a5 для захисту b7. Хід "
                "білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Use the pin and Black's misplaced a5 knight to seize key squares with "
                "tempo."
            ),
            "uk_hint": (
                "Використайте невдале розташування коня на a5 для активного тиску з "
                "темпом."
            ),
            "imbalances": ["initiative", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["b5", "c5", "a5", "b7"],
            "safety_ucis": ["a4c2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a4c2",
                    "refutation_uci": [],
                    "en_label": (
                        "Retreat Qc2 keeping pressure on c-file squares while Black's a5 "
                        "knight stays offside"
                    ),
                    "uk_label": (
                        "Відійти Qc2, зберігаючи тиск по лінії c, доки кінь a5 на краю "
                        "дошки"
                    ),
                    "en_exp": (
                        "Qc2 stays safe, eyes h7/c5, and leaves Black working hard to "
                        "untangle the a5 knight."
                    ),
                    "uk_exp": "Qc2 залишає чорного коня a5 поза грою та готує Bd3 і Nf3.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f1b5",
                    "refutation_uci": ["a5c6"],
                    "en_label": (
                        "Pin with Bb5 right away allowing Black's knight to jump back to "
                        "c6"
                    ),
                    "uk_label": "Зв'язати ходом Bb5, дозволяючи коню повернутися на c6",
                    "en_exp": (
                        "Bb5 Nc6 solves Black's main problem by returning the rim knight "
                        "to a great square!"
                    ),
                    "uk_exp": (
                        "Bb5 Nc6 вирішує головну проблему чорних, повертаючи коня з краю в "
                        "центр!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3b5",
                    "refutation_uci": ["a8c8"],
                    "en_label": "Jump Nb5 prematurely before developing the kingside",
                    "uk_label": "Передчасно стрибнути Nb5 без розвитку королівського флангу",
                    "en_exp": (
                        "Nb5 Rc8 exposes White's queen on a4 and hands Black quick "
                        "queenside counterplay."
                    ),
                    "uk_exp": (
                        "Nb5 Rc8 створює небезпечні загрози білому ферзю й віддає "
                        "ініціативу чорним."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 10,
            "fen": "rn1q1rk1/1p2bppp/p2pbn2/4p3/4P3/1NN1BP2/PPPQ2PP/2KR1B1R b - - 4 10",
            "rating": 1340,
            "tags": ["najdorf_english_attack", "static_vs_dynamic", "space"],
            "en_prompt": (
                "Sicilian Najdorf English Attack. White has the static d5 hole; Black "
                "seeks dynamic queenside play."
            ),
            "uk_prompt": (
                "Найдорф, англійська атака. У білих статичне поле d5; чорні шукають "
                "динаміку. Хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop the queenside rapidly to launch ...b5-b4 or ...Rc8 before g4-g5 "
                "arrives."
            ),
            "uk_hint": (
                "Швидко розвивайте ферзевий фланг для контргри ...b5 або ...Rc8 до атаки "
                "g4-g5."
            ),
            "imbalances": ["control_of_key_files_squares", "initiative"],
            "favored_side": "equal",
            "key_squares": ["d5", "c4", "d6", "g4"],
            "safety_ucis": ["b8d7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b8d7",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop ...Nbd7 preparing ...b5 and ...Rc8 to counter White's "
                        "kingside storm"
                    ),
                    "uk_label": (
                        "Розвинути ...Nbd7, готуючи ...b5 і ...Rc8 проти королівського "
                        "штурму білих"
                    ),
                    "en_exp": (
                        "...Nbd7 connects the rooks, keeps the c-file open, and supports "
                        "...b5 or ...Nb6-c4."
                    ),
                    "uk_exp": (
                        "...Nbd7 з'єднує тури, не перекриває лінію c і готує контргру "
                        "...Nb6-c4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d6d5",
                    "refutation_uci": ["e4d5"],
                    "en_label": (
                        "Force ...d5 immediately while the b8 knight is still undeveloped"
                    ),
                    "uk_label": "Негайно штовхнути ...d5 при нерозвиненому ферзевому фланзі",
                    "en_exp": (
                        "...d5 exd5 Nxd5 Nxd5 drops a clean pawn to White's heavy central "
                        "control."
                    ),
                    "uk_exp": (
                        "...d5 exd5 Nxd5 Nxd5 втрачає пішака через перевагу білих по лінії "
                        "d."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b8c6",
                    "refutation_uci": ["g2g4"],
                    "en_label": (
                        "Block the c-file with ...Nc6 allowing White's g4-g5 storm with "
                        "zero c-file counterplay"
                    ),
                    "uk_label": "Перекрити вертикаль c ходом ...Nc6, гальмуючи власну контргру",
                    "en_exp": (
                        "While legal, ...Nbd7 keeps the c-file unobstructed for ...Rc8 and "
                        "targets c4 faster."
                    ),
                    "uk_exp": (
                        "...Nbd7 точніше: вертикаль c залишається відкритою для ...Rc8 і "
                        "контргри на c4."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 11,
            "fen": "rnbqk2r/pp3pp1/5n1p/2Pp4/1b5B/2N5/PPQ1PPPP/R3KBNR b KQkq - 0 8",
            "rating": 1340,
            "tags": ["nimzo_classical", "dynamic_tension", "development"],
            "en_prompt": (
                "Nimzo-Indian Classical. White grabbed c5 while still uncastled. Choose "
                "Black's dynamic response."
            ),
            "uk_prompt": (
                "Класичний Німцович. Білі забрали c5, ще не рокірувавшись. Оберіть "
                "динамічну відповідь чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Use your lead in development to seize space and punish White's uncastled "
                "king."
            ),
            "uk_hint": (
                "Використайте перевагу в розвитку, щоб створити загрози нерокірованому "
                "королю."
            ),
            "imbalances": ["lead_in_development", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["c5", "e4", "d5", "a5"],
            "safety_ucis": ["g7g5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g7g5",
                    "refutation_uci": [],
                    "en_label": (
                        "Break the pin with ...g5 and ...Ne4 to seize dynamic initiative "
                        "against White's king"
                    ),
                    "uk_label": (
                        "Скинути зв'язку ходами ...g5 та ...Ne4, захоплюючи динамічну "
                        "ініціативу"
                    ),
                    "en_exp": (
                        "...g5 Bg3 Ne4 exploits White's uncastled king and puts massive "
                        "pressure on c3 and c5."
                    ),
                    "uk_exp": (
                        "...g5 Bg3 Ne4 карає білих за затримку рокірування й тисне на c3 "
                        "та c5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b4c5",
                    "refutation_uci": ["e2e3"],
                    "en_label": (
                        "Passively recapture ...Bxc5 allowing White to solidify with e3 "
                        "and Nf3"
                    ),
                    "uk_label": "Спокійно відіграти ...Bxc5, даючи білим укріпитися e3 та Nf3",
                    "en_exp": (
                        "Immediate ...Bxc5 leaves Black with an isolated d5 pawn and lets "
                        "White consolidate calmly."
                    ),
                    "uk_exp": (
                        "Одразу ...Bxc5 залишає чорним ізольований d5 і дає білим "
                        "комфортно завершити розвиток."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b8c6",
                    "refutation_uci": ["e2e3"],
                    "en_label": "Develop ...Nc6 leaving the pin intact and c5 unchallenged",
                    "uk_label": "Зіграти ...Nc6, залишаючи зв'язку й пішака c5 недоторканими",
                    "en_exp": (
                        "Allowing e3 and Nf3 without contesting the center hands White a "
                        "clean extra pawn."
                    ),
                    "uk_exp": (
                        "Дозволяючи e3 та Nf3, чорні просто віддають пішака без динаміки."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_2",
            "idx": 12,
            "fen": "r1bq1rk1/ppp1bppp/1nn5/4p3/1P6/P1N2NP1/3PPPBP/R1BQ1RK1 b - - 0 9",
            "rating": 1350,
            "tags": ["english_reversed_dragon", "space", "queenside_expansion"],
            "en_prompt": (
                "English Reversed Dragon. White grabbed queenside space with b4. Diagnose "
                "Black's best reaction."
            ),
            "uk_prompt": (
                "Англійський початок. Білі захопили простір ходом b4. Оберіть найкращу "
                "реакцію чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black must safeguard e5 and prepare counterplay before b5 kicks the c6 "
                "knight."
            ),
            "uk_hint": (
                "Чорні мусять зміцнити e5 та активувати фігури, доки b5 не відтіснить коня "
                "c6."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c5", "b4", "e5", "c1"],
            "safety_ucis": ["c8e6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c8e6",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop ...Be6 to control c4/d5 and prepare ...f6 or ...a5 "
                        "countering White's wing"
                    ),
                    "uk_label": (
                        "Розвинути ...Be6 для контролю c4/d5 та підготовки контргри ...f6 "
                        "або ...a5"
                    ),
                    "en_exp": (
                        "...Be6 develops smoothly, eyes the c4 weakness left by b4, and "
                        "prepares central solidity."
                    ),
                    "uk_exp": (
                        "...Be6 гармонійно розвивається, контролює ослаблене поле c4 і "
                        "готує контргру."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a7a5",
                    "refutation_uci": ["b4b5"],
                    "en_label": "Immediately counter with ...a5 while e5 is loosely defended",
                    "uk_label": "Негайно підірвати ...a5, коли пішак e5 слабо захищений",
                    "en_exp": (
                        "...a5 b5 Nd4 Nxe5! drops the central e5 pawn because the c6 "
                        "knight gets kicked."
                    ),
                    "uk_exp": (
                        "...a5 b5 Nd4 Nxe5! віддає центрального пішака e5 через темп на "
                        "коня c6."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c8g4",
                    "refutation_uci": ["b4b5"],
                    "en_label": "Pin the f3 knight with ...Bg4 ignoring White's b5 threat",
                    "uk_label": "Зв'язати коня ходом ...Bg4, ігноруючи загрозу b5",
                    "en_exp": "After ...Bg4 b5! Nd4 Nxe5 White wins the e5 pawn cleanly.",
                    "uk_exp": (
                        "Після ...Bg4 b5! Nd4 Nxe5 білі чисто виграють центрального пішака "
                        "e5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 1,
            "fen": "rnb2rk1/p1p1qpp1/1p2p2p/3n4/3P4/2N1PN2/PP3PPP/R2QKB1R w KQ - 0 10",
            "rating": 1320,
            "tags": ["qgd_tartakower", "reassessment_loop", "c_file"],
            "en_prompt": (
                "QGD Tartakower. Run the 4-step loop: inventory imbalances, pick sector, "
                "check tactics."
            ),
            "uk_prompt": (
                "Ферзевий гамбіт (Тартаковер). Застосуйте 4-кроковий цикл і виберіть план "
                "білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black's hanging-to-be c7 pawn and c5 square sit on the c-file; clarify "
                "the center cleanly."
            ),
            "uk_hint": (
                "Слабкості чорних на вертикалі c — проясніть центр і підготуйте тиск по "
                "лінії c."
            ),
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c5", "d5", "c1", "e4"],
            "safety_ucis": ["c3d5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c3d5",
                    "refutation_uci": [],
                    "en_label": (
                        "Trade Nxd5 exd5 to fix Black's queenside pawns as targets along "
                        "the c-file (Rc1)"
                    ),
                    "uk_label": (
                        "Побити Nxd5 exd5, фіксуючи пішакову структуру для тиску по "
                        "вертикалі c (Rc1)"
                    ),
                    "en_exp": (
                        "Nxd5 exd5 leaves Black's c7/b6 pawns exposed to Rc1 and Qa4 "
                        "pressure."
                    ),
                    "uk_exp": "Nxd5 exd5 робить пішак c7 хронічною мішенню для тури на c1.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f1d3",
                    "refutation_uci": ["d5c3"],
                    "en_label": (
                        "Leave the d5 knight alive allowing Black to saddle White with "
                        "...Nxc3 bxc3"
                    ),
                    "uk_label": "Залишити коня d5 живим, допускаючи ...Nxc3 bxc3",
                    "en_exp": (
                        "Allowing ...Nxc3 bxc3 ...c5 frees Black's queenside effortlessly."
                    ),
                    "uk_exp": (
                        "Після ...Nxc3 bxc3 ...c5 чорні легко розв'язують усі проблеми "
                        "ферзевого флангу."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d1a4",
                    "refutation_uci": ["d5c3"],
                    "en_label": "Swing Qa4 before resolving the d5 knight tension",
                    "uk_label": "Вийти Qa4 до прояснення коня на d5",
                    "en_exp": (
                        "Qa4 Nxc3 bxc3 lets Black equalize easily with ...Bb7 and ...c5."
                    ),
                    "uk_exp": (
                        "Qa4 Nxc3 bxc3 дозволяє чорним комфортно провести ...Bb7 та ...c5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 2,
            "fen": "r1bq1rk1/4bppp/p2p1n2/npp1p3/3PP3/2P2N1P/PPB2PP1/RNBQR1K1 b - - 0 11",
            "rating": 1330,
            "tags": ["ruy_chigorin", "reassessment_loop", "center_tension"],
            "en_prompt": (
                "Ruy Lopez Chigorin. Apply the 4-step loop for Black facing White's d4 "
                "central strike."
            ),
            "uk_prompt": (
                "Іспанська партія (Чигорін). Застосуйте 4-кроковий цикл за чорних проти "
                "удару d4."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Maintain central tension on e5 and coordinate the queen and rooks on the "
                "c-file."
            ),
            "uk_hint": "Утримуйте центр на e5 і координуйте ферзя та тури по вертикалі c.",
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d5", "c5", "f5", "c4"],
            "safety_ucis": ["d8c7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d8c7",
                    "refutation_uci": [],
                    "en_label": (
                        "Overprotect e5 and align with the c-file via ...Qc7 before "
                        "committing the pawns"
                    ),
                    "uk_label": (
                        "Надзахистити e5 та стати на лінію c ходом ...Qc7, зберігаючи "
                        "напругу"
                    ),
                    "en_exp": (
                        "...Qc7 strengthens e5, avoids conceding the center, and prepares "
                        "...Nc6 or ...cxd4."
                    ),
                    "uk_exp": (
                        "...Qc7 зміцнює e5 і готує гнучку контргру на ферзевому фланзі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e5d4",
                    "refutation_uci": ["c3d4"],
                    "en_label": "Surrender the center immediately with ...exd4 cxd4",
                    "uk_label": "Одразу здати центр ходом ...exd4 cxd4",
                    "en_exp": (
                        "...exd4 cxd4 hands White a broad, mobile d4-e4 pawn center and "
                        "easy attack."
                    ),
                    "uk_exp": "...exd4 cxd4 дарує білим потужний рухливий центр d4-e4.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a5c4",
                    "refutation_uci": ["b2b3"],
                    "en_label": "Jump ...Nc4 into an unsupported square",
                    "uk_label": "Стрибнути ...Nc4 на непідкріплене поле",
                    "en_exp": (
                        "White simply kicks the knight with b3 and gains queenside space "
                        "with tempo."
                    ),
                    "uk_exp": (
                        "Білі просто відганяють коня ходом b3 із виграшем темпу й "
                        "простору."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 3,
            "fen": "r2qkbnr/pp1nppp1/2p4p/7P/3P4/3Q1NN1/PPP2PP1/R1B1K2R b KQkq - 0 10",
            "rating": 1330,
            "tags": ["caro_kann_classical", "reassessment_loop", "space"],
            "en_prompt": (
                "Caro-Kann Classical. Black traded the light bishops cleanly. Run the "
                "4-step loop for Black."
            ),
            "uk_prompt": (
                "Класичний Каро-Канн. Чорні розміняли білопольних слонів. Застосуйте цикл "
                "за чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Complete kingside development solidly before launching the ...c5 "
                "counterbreak."
            ),
            "uk_hint": (
                "Завершіть розвиток королівського флангу, перш ніж проводити підрив ...c5."
            ),
            "imbalances": ["space", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["e5", "f5", "e4", "c5"],
            "safety_ucis": ["e7e6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e7e6",
                    "refutation_uci": [],
                    "en_label": (
                        "Play ...e6 to free the f8 bishop, guard f5/d5, and prepare "
                        "...Ngf6 and ...Be7"
                    ),
                    "uk_label": (
                        "Зіграти ...e6, відкриваючи слона f8 і готуючи надійний розвиток "
                        "...Ngf6 та ...Be7"
                    ),
                    "en_exp": (
                        "...e6 completes Black's solid pawn triangle while keeping the "
                        "king safe."
                    ),
                    "uk_exp": (
                        "...e6 створює міцний пішаковий каркас і готує швидкий розвиток "
                        "королівського флангу."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c6c5",
                    "refutation_uci": ["d4d5"],
                    "en_label": (
                        "Rush ...c5 immediately while the f8 bishop and g8 knight are "
                        "undeveloped"
                    ),
                    "uk_label": "Поспішити з ...c5 при нерозвиненому королівському фланзі",
                    "en_exp": (
                        "...c5 before ...e6 lets White seize space with d5! cramping "
                        "Black's uncastled king."
                    ),
                    "uk_exp": (
                        "...c5 до ...e6 дозволяє білим захопити простір ходом d5! проти "
                        "нерокірованого короля."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d8a5",
                    "refutation_uci": ["c1d2"],
                    "en_label": "Check early with ...Qa5+ to disrupt White's pieces",
                    "uk_label": "Дати ранній шах ...Qa5+, намагаючись збити білих",
                    "en_exp": (
                        "...Qa5+ Bd2 helps White develop the bishop with tempo and prepare "
                        "O-O-O."
                    ),
                    "uk_exp": (
                        "...Qa5+ Bd2 допомагає білим вивести слона з темпом і підготувати "
                        "довгу рокіровку."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 4,
            "fen": "r2q1rk1/pp1n1ppp/2p1pn2/5b2/PbBP4/2N1PN2/1P2QPPP/R1B2RK1 w - - 5 10",
            "rating": 1340,
            "tags": ["slav_mainline", "reassessment_loop", "central_break"],
            "en_prompt": (
                "Slav Defense Mainline. White has a central majority and strong square "
                "control. Pick White's plan."
            ),
            "uk_prompt": (
                "Слов'янський захист. У білих центральна більшість і контроль ключових "
                "полів. Оберіть план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "White's dream break in the Slav is e4—check if it is tactically ready "
                "right now!"
            ),
            "uk_hint": (
                "Головний прорив білих у слов'янській — e4. Перевірте тактичну готовність "
                "зараз!"
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["e4", "b4", "e5", "d5"],
            "safety_ucis": ["e3e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e3e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Expand in the center with e4 kicking the f5 bishop and claiming "
                        "central space"
                    ),
                    "uk_label": (
                        "Захопити центр ходом e4, відтісняючи слона f5 і розкриваючи слона "
                        "c1"
                    ),
                    "en_exp": (
                        "e4 is tactically sound, wins space with tempo, and activates "
                        "White's entire army."
                    ),
                    "uk_exp": (
                        "e4 тактично коректний, здобуває простір із темпом і включає в гру "
                        "слона c1."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f1d1",
                    "refutation_uci": ["f5g6"],
                    "en_label": (
                        "Delay e4 with Rd1 giving Black time to retreat and reinforce e5"
                    ),
                    "uk_label": "Відкласти e4 ходом Rd1, даючи чорним час на перегрупування",
                    "en_exp": (
                        "Playing e4 immediately is much crisper before Black consolidates "
                        "on the e4 square."
                    ),
                    "uk_exp": (
                        "Негайне e4 набагато енергійніше, доки чорні не закріпили контроль "
                        "над полем e4."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c1d2",
                    "refutation_uci": ["f5g6"],
                    "en_label": (
                        "Develop passively with Bd2 before securing central space with e4"
                    ),
                    "uk_label": "Пасивно зіграти Bd2 ще до захоплення центру пішаком e4",
                    "en_exp": (
                        "Bd2 lets Black retreat ...Bg6 and fight for e4 on comfortable "
                        "terms."
                    ),
                    "uk_exp": (
                        "Bd2 дозволяє чорним відійти ...Bg6 та зручно боротися за поле e4."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 5,
            "fen": "rn1q1rk1/1bp1bppp/p3pn2/1p6/3P4/5NP1/PPQ1PPBP/RNB2RK1 w - - 2 10",
            "rating": 1350,
            "tags": ["catalan", "reassessment_loop", "long_diagonal"],
            "en_prompt": (
                "Closed Catalan. Black pushed ...b5 leaving the c5 square and c-file "
                "slightly airy. White to move."
            ),
            "uk_prompt": (
                "Каталонський початок. Чорні зіграли ...b5, послабивши поле c5 і лінію c. "
                "Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop the c1 bishop cleanly and contest the a1-h8 diagonal or target "
                "c7."
            ),
            "uk_hint": "Гармонійно виведіть слона c1, борючись за ключові поля c5 та c7.",
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c5", "c7", "g2", "b7"],
            "safety_ucis": ["c1d2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1d2",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop Bd2 (or Bf4) eyeing a5/c5 and preparing Rc1 against "
                        "Black's queenside"
                    ),
                    "uk_label": (
                        "Вивести Bd2 (з ідеєю Ba5 і Rc1), націлюючись на ослаблені поля "
                        "ферзевого флангу"
                    ),
                    "en_exp": (
                        "Bd2 prepares Ba5 and Rc1, exploiting the dark-square holes left "
                        "by ...a6 and ...b5."
                    ),
                    "uk_exp": (
                        "Bd2 готує Ba5 та Rc1, використовуючи ослаблення чорних полів "
                        "після ...a6 і ...b5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["b7g2"],
                    "en_label": "Jump Ne5 trading off White's prized g2 Catalan bishop",
                    "uk_label": (
                        "Стрибнути Ne5, допускаючи розмін головного каталонського слона g2"
                    ),
                    "en_exp": (
                        "Ne5 Bxg2 Kxg2 Qd5+! lets Black trade off the monster g2 bishop "
                        "and attack d4."
                    ),
                    "uk_exp": (
                        "Ne5 Bxg2 Kxg2 Qd5+! розмінює найсильнішу фігуру білих і дає "
                        "чорним контргру."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a2a4",
                    "refutation_uci": ["b7e4"],
                    "en_label": (
                        "Push a4 immediately allowing Black's bishop to jump into e4 with "
                        "tempo"
                    ),
                    "uk_label": "Штовхнути a4 одразу під темпове вторгнення слона ...Be4",
                    "en_exp": (
                        "After a4 Be4! Black attacks White's queen and disrupts "
                        "coordination."
                    ),
                    "uk_exp": (
                        "Після a4 Be4! чорні атакують ферзя з темпом і перехоплюють "
                        "ініціативу."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 6,
            "fen": "r1bq1rk1/p4ppp/1pnbpn2/2pp4/3P4/2PBPNB1/PP1N1PPP/R2QK2R w KQ - 0 9",
            "rating": 1320,
            "tags": ["london_system", "reassessment_loop", "central_lever"],
            "en_prompt": (
                "London System. Black played ...b6 to develop ...Bb7. Run the 4-step loop "
                "for White."
            ),
            "uk_prompt": (
                "Лондонська система. Чорні зіграли ...b6 для ...Bb7. Застосуйте 4-кроковий "
                "цикл за білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Before Black finishes ...Bb7 and ...Qc7, claim the central e5/e4 squares "
                "actively."
            ),
            "uk_hint": (
                "Доки чорні не завершили ...Bb7 та ...Qc7, активно боріться за центр на e4 "
                "і e5."
            ),
            "imbalances": ["control_of_key_files_squares", "space"],
            "favored_side": "equal",
            "key_squares": ["e5", "e4", "d6", "b7"],
            "safety_ucis": ["e3e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e3e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Strike the center with e4! contesting Black's d6 bishop and "
                        "opening lines"
                    ),
                    "uk_label": (
                        "Вдарити по центру ходом e4!, оскаржуючи слона d6 і захоплюючи "
                        "простір"
                    ),
                    "en_exp": (
                        "e4 threatens e5 forking d6 and f6, seizing immediate central "
                        "initiative."
                    ),
                    "uk_exp": (
                        "e4 створює загрозу вилки e5 і перехоплює центральну ініціативу."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g3d6",
                    "refutation_uci": ["d8d6"],
                    "en_label": (
                        "Trade bishops on d6 immediately helping Black's queen centralize"
                    ),
                    "uk_label": (
                        "Одразу розміняти слонів на d6, допомагаючи ферзю чорних вийти в "
                        "центр"
                    ),
                    "en_exp": (
                        "Bxd6 Qxd6 surrenders the tension and lets Black prepare ...e5 "
                        "comfortably."
                    ),
                    "uk_exp": (
                        "Bxd6 Qxd6 знімає напругу й допомагає чорним комфортно підготувати "
                        "...e5."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["c8b7"],
                    "en_label": (
                        "Play a waiting move a3 allowing Black to complete ...Bb7 and "
                        "...Ne7"
                    ),
                    "uk_label": "Зробити вичікувальний хід a3, даючи чорним завершити розвиток",
                    "en_exp": (
                        "Passive waiting hands Black full equality after ...Bb7 and "
                        "...Qc7."
                    ),
                    "uk_exp": (
                        "Пасивне очікування дозволяє чорним легко зрівняти гру ходом "
                        "...Bb7."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 7,
            "fen": "r1bq1rk1/pp2npbp/2np2p1/2p1p3/2P1P3/2NP2P1/PP2NPBP/R1BQ1RK1 w - - 3 9",
            "rating": 1330,
            "tags": ["botvinnik_english", "reassessment_loop", "flank_breaks"],
            "en_prompt": (
                "Botvinnik English symmetrical pawn skeleton. Pick White's constructive "
                "flank preparation."
            ),
            "uk_prompt": (
                "Система Ботвинника в англійському початку. Оберіть конструктивний "
                "фланговий план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "In the Botvinnik setup, prepare either the f4 or b4 wing break before "
                "committing."
            ),
            "uk_hint": (
                "У системі Ботвинника готують флангові підриви f4 або b4 без ослаблення "
                "центру."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["d5", "d4", "f4", "b4"],
            "safety_ucis": ["a2a3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a2a3",
                    "refutation_uci": [],
                    "en_label": (
                        "Prepare queenside expansion (a3, Rb1, b4) or kingside f4 without "
                        "weakening d4"
                    ),
                    "uk_label": (
                        "Підготувати розширення a3-Rb1-b4, не послаблюючи центрального "
                        "поля d4"
                    ),
                    "en_exp": "a3 flexibly prepares Rb1 and b4 while keeping f4 in reserve.",
                    "uk_exp": (
                        "a3 гнучко готує Rb1 і b4, залишаючи в резерві також підрив f4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3d5",
                    "refutation_uci": ["e7d5"],
                    "en_label": "Jump Nd5 immediately inviting ...Nxd5 cxd5 with blocked lines",
                    "uk_label": "Стрибнути Nd5 одразу, погоджуючись на розмін конів",
                    "en_exp": (
                        "Premature Nd5 Nxd5 cxd5 lets Black hit ...f5 or ...b5 cleanly "
                        "without resistance."
                    ),
                    "uk_exp": (
                        "Передчасне Nd5 Nxd5 cxd5 дозволяє чорним спокійно розгорнути гру "
                        "на фланзі."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["e5f4"],
                    "en_label": (
                        "Push f4 immediately allowing Black to seize the e5 outpost after "
                        "...exf4"
                    ),
                    "uk_label": "Штовхнути f4 одразу, відкриваючи чорним поле e5",
                    "en_exp": (
                        "Without Be3/h3 preparation, immediate f4 lets Black counter with "
                        "...f5 or ...exf4."
                    ),
                    "uk_exp": (
                        "Без підготовки Be3/a3 негайне f4 дає чорним зручну контргру по "
                        "чорних полях."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 8,
            "fen": "r1b1k2r/1pqp1ppp/p1n1pn2/8/1b1NP3/2N1B3/PPP1BPPP/R2Q1RK1 w kq - 4 9",
            "rating": 1340,
            "tags": ["sicilian_taimanov", "reassessment_loop", "tactical_safety"],
            "en_prompt": (
                "Sicilian Taimanov. Black pinned c3 threatening ...Bxc3 and ...Nxe4. Check "
                "Step 4 (tactics)!"
            ),
            "uk_prompt": (
                "Сицилійський Тайманов. Чорні зв'язали c3, загрожуючи виграти e4. "
                "Перевірте крок 4 (тактику)!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Your e4 pawn is threatened via ...Bxc3 bxc3 ...Nxe4. Resolve c6 with "
                "tempo!"
            ),
            "uk_hint": (
                "Пішак e4 під загрозою через ...Bxc3 та ...Nxe4. Вирішіть проблему коня c6 "
                "з темпом!"
            ),
            "imbalances": ["lead_in_development", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["c6", "e4", "d5", "b4"],
            "safety_ucis": ["c3a4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c3a4",
                    "refutation_uci": [],
                    "en_label": (
                        "Side-step with Na4 eyeing b6/c5 while defending e4 indirectly via "
                        "c3"
                    ),
                    "uk_label": "Відійти Na4 з погрозою Nb6 і підготовкою c3, захищаючи центр",
                    "en_exp": (
                        "Na4 sidesteps ...Bxc3, threatens Nb6/Nxc6, and keeps White's "
                        "bishop pair & space edge."
                    ),
                    "uk_exp": (
                        "Na4 уникає здвоєння пішаків, створює загрозу Nb6 і зберігає "
                        "перевагу білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["b4c3"],
                    "en_label": (
                        "Push f4 greedily ignoring Black's threat against the c3 defender "
                        "of e4"
                    ),
                    "uk_label": "Агресивно штовхнути f4, ігноруючи загрозу пішаку e4",
                    "en_exp": (
                        "f4 Bxc3 bxc3 Nxe4 drops the central e4 pawn and wrecks White's "
                        "queenside."
                    ),
                    "uk_exp": (
                        "f4 Bxc3 bxc3 Nxe4 віддає центрального пішака й руйнує пішаки "
                        "білих."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d1d3",
                    "refutation_uci": ["c6e5"],
                    "en_label": (
                        "Defend e4 passively with Qd3 right into Black's knight fork tempo"
                    ),
                    "uk_label": "Пасивно захистити e4 ходом Qd3 під темп коня",
                    "en_exp": (
                        "Qd3 Ne5! attacks the queen and forces White's pieces backward."
                    ),
                    "uk_exp": "Qd3 Ne5! атакує ферзя з темпом і відкидає білі фігури назад.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 9,
            "fen": (
                "r1bq1rk1/bpp2ppp/p1np1n2/4p3/P1B1P3/2PP1N2/1P1N1PPP/R1BQR1K1 b - - 4 9"
            ),
            "rating": 1320,
            "tags": ["italian_giuoco_pianissimo", "reassessment_loop", "maneuvering"],
            "en_prompt": (
                "Italian Giuoco Pianissimo. Both kings are castled cleanly. Choose Black's "
                "typical strategic plan."
            ),
            "uk_prompt": (
                "Італійська партія. Обидва королі надійно рокіровані. Оберіть типовий "
                "стратегічний план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "In the slow Italian, improve your worst piece or prepare central "
                "counterplay with ...h6/...Re8."
            ),
            "uk_hint": (
                "У спокійній італійській покращуйте пасивні фігури й готуйте ...Be6 або "
                "...Re8."
            ),
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "equal",
            "key_squares": ["f5", "d5", "e6", "g6"],
            "safety_ucis": ["h7h6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h7h6",
                    "refutation_uci": [],
                    "en_label": (
                        "Play prophylactic ...h6 (stopping Bg5) and prepare ...Re8/...Be6 "
                        "for central play"
                    ),
                    "uk_label": (
                        "Зіграти профілактичне ...h6 (проти Bg5) і підготувати "
                        "...Re8/...Be6"
                    ),
                    "en_exp": (
                        "...h6 keeps White's bishop off g5 and lets Black smoothly contest "
                        "the center."
                    ),
                    "uk_exp": (
                        "...h6 забирає поле g5 у слона білих і готує гармонійну гру в "
                        "центрі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d6d5",
                    "refutation_uci": ["e4d5"],
                    "en_label": (
                        "Force ...d5 immediately while White has three pieces aimed at "
                        "e5/d5"
                    ),
                    "uk_label": "Негайно провести ...d5 під повний контроль білих над центром",
                    "en_exp": (
                        "Premature ...d5 exd5 Nxd5 Nxe5! drops a central pawn tactically."
                    ),
                    "uk_exp": (
                        "Передчасне ...d5 exd5 Nxd5 Nxe5! тактично втрачає центрального "
                        "пішака."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6g4",
                    "refutation_uci": ["e1e2"],
                    "en_label": "Launch a one-piece ...Ng4 raid against f2 without backup",
                    "uk_label": "Почати атаку однією фігурою ...Ng4 на f2 без підтримки",
                    "en_exp": (
                        "After ...Ng4 Re2 White defends f2 effortlessly and kicks the "
                        "knight away with h3."
                    ),
                    "uk_exp": (
                        "Після ...Ng4 Re2 білі легко захищають f2 і проганяють коня ходом "
                        "h3."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 10,
            "fen": "r1b2rk1/pp3ppp/2n1pn2/q1bp4/2P2B2/P1N1PN2/1PQ2PPP/R3KB1R w KQ - 1 10",
            "rating": 1340,
            "tags": ["qgd_bf4", "reassessment_loop", "pin_safety"],
            "en_prompt": (
                "QGD Bf4 line. Black's queen pins a3 to the a1 rook. Check Step 4 tactics "
                "and pick White's move."
            ),
            "uk_prompt": (
                "Ферзевий гамбіт із Bf4. Ферзь чорних зв'язав пішака a3 із турою a1. "
                "Оберіть точний хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Unpin cleanly and fight for the open d-file while neutralizing ...Qa5."
            ),
            "uk_hint": (
                "Зніміть зв'язку й захопіть відкриту вертикаль d, нейтралізуючи ...Qa5."
            ),
            "imbalances": ["lead_in_development", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d1", "c5", "e4", "b4"],
            "safety_ucis": ["a1d1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a1d1",
                    "refutation_uci": [],
                    "en_label": (
                        "Step off the a-file with Rd1! seizing the open d-file and "
                        "unpinning b2-b4"
                    ),
                    "uk_label": (
                        "Прибрати туру ходом Rd1!, захоплюючи вертикаль d і розв'язуючи "
                        "b2-b4"
                    ),
                    "en_exp": (
                        "Rd1 activates the rook on the open file and makes ...Qa5 look "
                        "misplaced."
                    ),
                    "uk_exp": (
                        "Rd1 активізує туру по відкритій вертикалі й робить ферзя на a5 "
                        "вразливим."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b2b4",
                    "refutation_uci": ["c5b4"],
                    "en_label": (
                        "Immediately kick the c5 bishop with b4 overlooking the a-file pin"
                    ),
                    "uk_label": "Негайно штовхнути b4, забувши про зв'язку по вертикалі a",
                    "en_exp": (
                        "b4?? Bxb4! wins a pawn and wrecks White's queenside because a3 is "
                        "pinned to a1."
                    ),
                    "uk_exp": (
                        "b4?? Bxb4! виграє пішака й руйнує фланг, бо пішак a3 зв'язаний із "
                        "турою a1."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f1e2",
                    "refutation_uci": ["f6e4"],
                    "en_label": "Develop Be2 slowly allowing ...Ne4 to pile onto c3",
                    "uk_label": "Повільно зіграти Be2, допускаючи ...Ne4 із тиском на c3",
                    "en_exp": (
                        "Rd1 is far sharper, seizing the d-file immediately and "
                        "threatening b4."
                    ),
                    "uk_exp": (
                        "Rd1 значно сильніше: захоплює лінію d і реально створює загрозу "
                        "b4."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 11,
            "fen": "r1bqkb1r/pp1n2pp/2n1pp2/3pP3/3P4/3B4/PP1NNPPP/R1BQK2R w KQkq - 0 9",
            "rating": 1350,
            "tags": ["french_tarrasch", "reassessment_loop", "pawn_chain"],
            "en_prompt": (
                "French Tarrasch. Black strikes the e5 chain with ...f6. Apply the 4-step "
                "loop for White."
            ),
            "uk_prompt": (
                "Французький Тарраш. Чорні підривають клин e5 ходом ...f6. Застосуйте цикл "
                "за білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Should White capture exf6 or bolster e5 with f4? Check Black's backward "
                "e6 pawn."
            ),
            "uk_hint": (
                "Побити exf6 чи підкріпити e5 ходом f4? Оцініть ослаблення пішака e6 після "
                "exf6."
            ),
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["f4", "e6", "e5", "d4"],
            "safety_ucis": ["e5f6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e5f6",
                    "refutation_uci": [],
                    "en_label": (
                        "Capture exf6 Nxf6 to leave Black's e6 pawn backward on an open "
                        "e-file"
                    ),
                    "uk_label": (
                        "Побити exf6 Nxf6, залишаючи пішак e6 відсталим на відкритій лінії "
                        "e"
                    ),
                    "en_exp": (
                        "exf6 fixes e6 as a permanent target while White develops Nf3, "
                        "O-O, and Bf4 cleanly."
                    ),
                    "uk_exp": (
                        "exf6 фіксує e6 як мішень, а білі комфортно розвивають Nf3, O-O та "
                        "Bf4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["f6e5"],
                    "en_label": "Over-support e5 with f4 leaving the d4 pawn overloaded",
                    "uk_label": "Підтримати e5 ходом f4, перевантажуючи захист пішака d4",
                    "en_exp": (
                        "f4 fxe5 fxe5 Qh4+! creates nasty tactical trouble along the e1-h4 "
                        "diagonal."
                    ),
                    "uk_exp": (
                        "f4 fxe5 fxe5 Qh4+! створює серйозні тактичні проблеми по "
                        "діагоналі e1-h4."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e2f4",
                    "refutation_uci": ["c6d4"],
                    "en_label": "Jump Nf4 attacking e6 while abandoning the d4 pawn",
                    "uk_label": "Стрибнути Nf4 на e6, кинувши пішака d4 без захисту",
                    "en_exp": "Nf4 Nxd4 drops the central d4 pawn cleanly!",
                    "uk_exp": "Nf4 Nxd4 просто віддає центрального пішака d4!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_3",
            "idx": 12,
            "fen": "rnbq1rk1/pp3pbp/3p1np1/3Pp3/4P3/2N1BP2/PP1Q2PP/R3KBNR b KQ - 0 9",
            "rating": 1360,
            "tags": ["kid_samisch", "reassessment_loop", "c_file"],
            "en_prompt": (
                "King's Indian Sämisch. The c-file just opened while White has a huge "
                "center. Black to plan."
            ),
            "uk_prompt": (
                "Староіндійський Земіш. Щойно відкрилася вертикаль c, білі мають простір. "
                "План чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop the queenside pieces cleanly and prepare ...a6/...b5 or "
                "...Nh5/...f5."
            ),
            "uk_hint": (
                "Розвиньте фігури ферзевого флангу та підготуйте активну контргру ...a6 "
                "або ...Nh5."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c6", "c1", "d6", "f5"],
            "safety_ucis": ["a7a6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a7a6",
                    "refutation_uci": [],
                    "en_label": (
                        "Secure b5 with ...a6 (stopping Nb5-c7) and prepare ...Nbd7 and "
                        "...b5 counterplay"
                    ),
                    "uk_label": (
                        "Прикрити b5 ходом ...a6 (проти Nb5-c7) і підготувати контргру "
                        "...Nbd7 та ...b5"
                    ),
                    "en_exp": (
                        "...a6 prevents Nb5 targeting d6/a7 and prepares active queenside "
                        "counterplay."
                    ),
                    "uk_exp": (
                        "...a6 зупиняє вторгнення Nb5 на d6 і готує контргру на ферзевому "
                        "фланзі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b8d7",
                    "refutation_uci": ["c3b5"],
                    "en_label": (
                        "Develop ...Nbd7 right away allowing White's knight to raid b5-d6"
                    ),
                    "uk_label": "Одразу вийти ...Nbd7, дозволяючи вторгнення Nb5-d6",
                    "en_exp": (
                        "After ...Nbd7 Nb5! White immediately attacks the weak d6 pawn."
                    ),
                    "uk_exp": "Після ...Nbd7 Nb5! білі негайно атакують слабкого пішака d6.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6e4",
                    "refutation_uci": ["f3e4"],
                    "en_label": "Sacrifice the knight on e4 to break White's center",
                    "uk_label": "Пожертвувати коня на e4 для руйнування центру білих",
                    "en_exp": "...Nxe4 fxe4 simply loses a full piece for a pawn!",
                    "uk_exp": "...Nxe4 fxe4 просто віддає чисту фігуру за пішака!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 1,
            "fen": "r2qk2r/3bbppp/p1nppn2/1p4B1/4PP2/2N2N2/PPPQ2PP/2KR1B1R w kq - 0 11",
            "rating": 1350,
            "tags": ["richter_rauzer", "key_imbalance", "central_break"],
            "en_prompt": (
                "Richter-Rauzer Sicilian. Multiple factors compete—Black's king is still "
                "on e8! Pick White's key lever."
            ),
            "uk_prompt": (
                "Атака Ріхтера-Раузера. Король чорних усе ще на e8! Оберіть головний "
                "важіль білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black's uncastled king and pin on f6 outweigh Black's queenside ...b5 "
                "push."
            ),
            "uk_hint": (
                "Нерокірований король чорних і зв'язка по f6 важливіші за фланговий випад "
                "...b5."
            ),
            "imbalances": ["initiative", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["f6", "e5", "d6", "b4"],
            "safety_ucis": ["g5f6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g5f6",
                    "refutation_uci": [],
                    "en_label": (
                        "Shatter the center with Bxf6 gxf6 (or Bxf6 Bxf6 Qxd6) while "
                        "Black's king sits on e8"
                    ),
                    "uk_label": (
                        "Розбити центр ходом Bxf6, користуючись нерокірованим королем "
                        "чорних"
                    ),
                    "en_exp": (
                        "Bxf6 either wins the d6 pawn after ...Bxf6 Qxd6 or ruins Black's "
                        "king shelter with ...gxf6."
                    ),
                    "uk_exp": (
                        "Bxf6 або виграє d6 після ...Bxf6 Qxd6, або руйнує укриття короля "
                        "після ...gxf6."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["e8g8"],
                    "en_label": "Play defensively with a3 to slow down Black's ...b4",
                    "uk_label": "Оборонятися ходом a3 проти ...b4",
                    "en_exp": (
                        "a3 wastes time and lets Black castle ...O-O safely out of the "
                        "center."
                    ),
                    "uk_exp": "a3 марнує темп і дозволяє чорним спокійно рокіруватися.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e4e5",
                    "refutation_uci": ["b5b4"],
                    "en_label": (
                        "Push e5 immediately without resolving the c3 knight's safety "
                        "against ...b4"
                    ),
                    "uk_label": "Штовхнути e5 одразу, не враховуючи контрудар ...b4",
                    "en_exp": (
                        "e5 b4! forces sharp counterplay against c3 before White damages "
                        "d6."
                    ),
                    "uk_exp": "e5 b4! дає чорним гостру контргру на коня c3.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 2,
            "fen": "r2q1rk1/pb1n1ppp/2pbpn2/1p6/3P4/2NBPN2/PPQ2PPP/R1B2RK1 w - - 2 11",
            "rating": 1360,
            "tags": ["semi_slav_meran", "key_imbalance", "central_break"],
            "en_prompt": (
                "Semi-Slav Meran. Black gained queenside space with ...b5; White eyes the "
                "central e4 lever."
            ),
            "uk_prompt": (
                "Меранський варіант. Чорні здобули простір ходом ...b5; білі готують "
                "центр. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "A flank advance (...b5) is best met by striking or seizing control in the "
                "center."
            ),
            "uk_hint": (
                "Найкраща відповідь на фланговий випад (...b5) — активна боротьба за "
                "центр."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["e4", "c5", "b7", "e5"],
            "safety_ucis": ["e3e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e3e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Seize central space immediately with e4 threatening e5 to outpace "
                        "Black's flank play"
                    ),
                    "uk_label": (
                        "Негайно захопити центр ходом e4 із загрозою e5, випереджаючи гру "
                        "на фланзі"
                    ),
                    "en_exp": (
                        "e4 claims the key central imbalance and forces Black to answer e5 "
                        "immediately."
                    ),
                    "uk_exp": (
                        "e4 створює головний центральний дисбаланс і змушує чорних "
                        "реагувати на e5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["a7a6"],
                    "en_label": "Play passively on Black's stronger wing with a3",
                    "uk_label": "Грати пасивно a3 на фланзі, де сильніші чорні",
                    "en_exp": (
                        "a3 lets Black play ...c5 next with effortless central equality "
                        "and space."
                    ),
                    "uk_exp": (
                        "a3 дозволяє чорним провести ...c5 із повною рівноправністю й "
                        "простором."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3e4",
                    "refutation_uci": ["f6e4"],
                    "en_label": "Trade knights on e4 before pushing the e-pawn",
                    "uk_label": "Розміняти конів на e4 ще до просування центрального пішака",
                    "en_exp": (
                        "Ne4 Nxe4 Bxe4 leaves White's e-pawn stuck behind the bishop while "
                        "Black plays ...Nf6."
                    ),
                    "uk_exp": (
                        "Ne4 Nxe4 Bxe4 блокує власного пішака e3 і дає чорним темп ...Nf6."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 3,
            "fen": "r1bk1b1r/ppp2ppp/2p5/4Pn2/8/5N2/PPP2PPP/RNB2RK1 w - - 0 9",
            "rating": 1360,
            "tags": ["berlin_endgame", "key_imbalance", "pawn_majority"],
            "en_prompt": (
                "Berlin Endgame! Black has the bishop pair vs White's healthy 4-vs-3 "
                "kingside majority."
            ),
            "uk_prompt": (
                "Берлінський ендшпіль! У чорних два слони проти здорової більшості білих "
                "4-на-3. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop rapidly with tempo so Black's uncastled king and c8 bishop cannot "
                "coordinate easily."
            ),
            "uk_hint": (
                "Розвивайте фігури з темпом, заважаючи чорному королю та слону c8 "
                "скоординуватися."
            ),
            "imbalances": ["pawn_structure", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["e5", "f5", "d1", "c3"],
            "safety_ucis": ["b1c3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b1c3",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop Nc3 (preparing Rd1+, h3, and Bf4) to dominate the open "
                        "d-file and restrain the bishops"
                    ),
                    "uk_label": (
                        "Вивести Nc3 (з ідеєю Rd1+, h3, Bf4), захоплюючи лінію d і "
                        "сковуючи слонів"
                    ),
                    "en_exp": (
                        "Nc3 brings out a piece immediately and prepares Rd1+ with strong "
                        "central control."
                    ),
                    "uk_exp": (
                        "Nc3 прискорює мобілізацію та готує Rd1+ із тиском на чорного "
                        "короля."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f3g5",
                    "refutation_uci": ["d8e8"],
                    "en_label": "Jump Ng5 hunting f7 while queenside pieces remain undeveloped",
                    "uk_label": "Стрибнути Ng5 на f7 при нерозвиненому ферзевому фланзі",
                    "en_exp": (
                        "Ng5 Ke8 simply helps Black's king step off the d-file while White "
                        "loses time."
                    ),
                    "uk_exp": (
                        "Ng5 Ke8 лише допомагає чорному королю зійти з небезпечної "
                        "вертикалі d."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "g2g4",
                    "refutation_uci": ["f5e7"],
                    "en_label": "Overextend the kingside with g4 before completing development",
                    "uk_label": "Ослабити королівський фланг ходом g4 до завершення розвитку",
                    "en_exp": (
                        "g4 weakens the light squares and hands Black's bishops open "
                        "targets."
                    ),
                    "uk_exp": (
                        "g4 ослаблює білі поля й створює мішені для пари слонів чорних."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 4,
            "fen": "r1b2rk1/ppp1qppp/2nppn2/8/2PP4/5NP1/PP1NPPBP/R2Q1RK1 w - - 2 9",
            "rating": 1350,
            "tags": ["bogo_indian", "key_imbalance", "central_space"],
            "en_prompt": (
                "Bogo-Indian. Black traded dark-squared bishops and prepares ...e5. "
                "Identify White's key plan."
            ),
            "uk_prompt": (
                "Захист Боголюбова. Чорні розміняли чорнопольних слонів і готують ...e5. "
                "План білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "White holds more central space and the unopposed g2 bishop—claim e4 "
                "immediately."
            ),
            "uk_hint": "У білих простір і сильний слон g2 — захоплюйте центр ходом e4.",
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["e4", "e5", "d5", "g2"],
            "safety_ucis": ["e2e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e2e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Claim full central space with e4 before Black clamps down on the "
                        "light squares"
                    ),
                    "uk_label": "Захопити центр ходом e4, посилюючи простір і підготовку d5",
                    "en_exp": (
                        "e4 establishes a broad central pawn duo and restricts Black's "
                        "pieces."
                    ),
                    "uk_exp": (
                        "e4 формує потужну центральну пару пішаків і обмежує фігури "
                        "чорних."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4d5",
                    "refutation_uci": ["e6d5"],
                    "en_label": "Push d5 prematurely sacrificing the d5 pawn",
                    "uk_label": "Передчасно штовхнути d5, віддаючи центрального пішака",
                    "en_exp": "d5 exd5 cxd5 Nxd5 simply loses a clean central pawn!",
                    "uk_exp": "d5 exd5 cxd5 Nxd5 просто втрачає центрального пішака!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d1c2",
                    "refutation_uci": ["e6e5"],
                    "en_label": "Play Qc2 first letting Black strike ...e5 on equal terms",
                    "uk_label": (
                        "Повільно зіграти Qc2, дозволяючи чорним комфортно провести ...e5"
                    ),
                    "en_exp": (
                        "Immediate e4 seizes central space a full tempo faster than Qc2."
                    ),
                    "uk_exp": "Негайне e4 захоплює простір на цілий темп швидше, ніж Qc2.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 5,
            "fen": "r1bqk1nr/bp1p1ppp/p1n1p3/8/4P1Q1/1N1B4/PPP2PPP/RNB2RK1 b kq - 7 8",
            "rating": 1360,
            "tags": ["kan_sicilian", "key_imbalance", "kingside_pressure"],
            "en_prompt": (
                "Sicilian Kan. White swung Qg4 targeting g7 while Black's king sits on e8. "
                "Choose Black's reply."
            ),
            "uk_prompt": (
                "Сицилійський Кан. Білі вийшли Qg4 з атакою на g7 при королі на e8. "
                "Оберіть відповідь чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Defend g7 without creating permanent dark-square holes around your "
                "kingside."
            ),
            "uk_hint": (
                "Захистіть g7 розвитком фігури, не створюючи постійних дірок на "
                "королівському фланзі."
            ),
            "imbalances": ["lead_in_development", "initiative"],
            "favored_side": "w",
            "key_squares": ["g7", "e8", "f6", "a7"],
            "safety_ucis": ["g8f6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g8f6",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter-develop with ...Nf6! hitting the queen with tempo and "
                        "preparing ...O-O"
                    ),
                    "uk_label": (
                        "Контратакувати ферзя розвитком ...Nf6!, готуючи швидке "
                        "рокірування"
                    ),
                    "en_exp": (
                        "...Nf6 develops a crucial kingside defender while winning a tempo "
                        "on the g4 queen."
                    ),
                    "uk_exp": (
                        "...Nf6 розвиває головного захисника з темпом проти білого ферзя."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g7g6",
                    "refutation_uci": ["b1c3"],
                    "en_label": (
                        "Push ...g6 creating severe dark-square weaknesses with no "
                        "dark-squared bishop"
                    ),
                    "uk_label": (
                        "Зіграти ...g6, створюючи тяжкі слабкості по чорних полях без "
                        "чорнопольного слона"
                    ),
                    "en_exp": (
                        "With Black's dark-squared bishop parked on a7, ...g6 leaves f6 "
                        "and h6 fatally weak."
                    ),
                    "uk_exp": (
                        "Оскільки слон чорних на a7, ...g6 залишає поля f6 і h6 критично "
                        "вразливими."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e8f8",
                    "refutation_uci": ["b1c3"],
                    "en_label": "Move the king to f8 giving up castling rights unnecessarily",
                    "uk_label": "Відійти королем на f8, відмовляючись від рокірування",
                    "en_exp": (
                        "...Kf8 traps the h8 rook needlessly when ...Nf6 solves everything "
                        "with tempo."
                    ),
                    "uk_exp": (
                        "...Kf8 замикає туру h8 без потреби, коли ...Nf6 вирішує проблему "
                        "з темпом."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 6,
            "fen": "rnb1qrk1/ppp1b1pp/3ppn2/5p2/2PP4/2N2NP1/PP2PPBP/R1BQ1RK1 w - - 2 8",
            "rating": 1360,
            "tags": ["classical_dutch", "key_imbalance", "central_break"],
            "en_prompt": (
                "Classical Dutch. Black swings ...Qe8-h5 for kingside play; White "
                "dominates central squares."
            ),
            "uk_prompt": (
                "Класичний голландський захист. Чорні готують ...Qe8-h5; білі домінують у "
                "центрі. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Counter Black's flank buildup by striking in the center or seizing the "
                "e-file."
            ),
            "uk_hint": "Відповідайте на флангову підготовку чорних активною грою в центрі.",
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["e4", "e5", "h5", "d5"],
            "safety_ucis": ["f1e1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1e1",
                    "refutation_uci": [],
                    "en_label": (
                        "Prepare the e4 central strike with Re1 (or Qc2) to punish Black's "
                        "weakened e-file"
                    ),
                    "uk_label": (
                        "Підготувати центральний удар e4 ходом Re1, використовуючи слабку "
                        "вертикаль e"
                    ),
                    "en_exp": (
                        "Re1 sets up e4, blasting open the center right onto Black's queen "
                        "on e8."
                    ),
                    "uk_exp": "Re1 готує прорив e4, розкриваючи центр просто проти ферзя e8.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h2h4",
                    "refutation_uci": ["e8h5"],
                    "en_label": "Push h4 to stop ...Qh5, weakening White's own castled king",
                    "uk_label": "Штовхнути h4 проти ...Qh5, послаблюючи власного короля",
                    "en_exp": "h4 weakens g4 and gives Black concrete kingside targets.",
                    "uk_exp": (
                        "h4 послаблює поле g4 і створює чорним конкретні зачіпки для "
                        "атаки."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d4d5",
                    "refutation_uci": ["e6e5"],
                    "en_label": (
                        "Close the center with d5 allowing ...e5 and a free kingside "
                        "attack"
                    ),
                    "uk_label": (
                        "Закрити центр ходом d5, дозволяючи ...e5 і безкарну атаку на "
                        "короля"
                    ),
                    "en_exp": (
                        "Closing the center with d5 e5 hands Black exactly the locked "
                        "structure they want for ...Qh5."
                    ),
                    "uk_exp": (
                        "d5 e5 закриває центр і розв'язує чорним руки для атаки на "
                        "королівському фланзі."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 7,
            "fen": "r3kb1r/pp1qpppp/3p4/2pPn3/4n3/2P2N2/PP3PPP/RNBQ1RK1 w kq - 1 9",
            "rating": 1370,
            "tags": ["moscow_sicilian", "key_imbalance", "open_e_file"],
            "en_prompt": (
                "Moscow Sicilian. Black grabbed e4 while uncastled. White is castled—find "
                "the key dynamic move."
            ),
            "uk_prompt": (
                "Московський варіант. Чорні забрали e4 без рокірування. Білі рокіровані — "
                "знайдіть головний хід."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Clear the e-file and attack Black's loose e4 knight while the e8 king is "
                "still stuck."
            ),
            "uk_hint": (
                "Розкрийте вертикаль e й атакуйте незахищеного коня e4 при королі на e8."
            ),
            "imbalances": ["lead_in_development", "initiative"],
            "favored_side": "w",
            "key_squares": ["e5", "e8", "d5", "c6"],
            "safety_ucis": ["f1e1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1e1",
                    "refutation_uci": [],
                    "en_label": (
                        "Seize the open e-file with Re1! threatening Nxe5 and Rxe4 against "
                        "the uncastled king"
                    ),
                    "uk_label": (
                        "Захопити лінію e ходом Re1!, загрожуючи Nxe5 і Rxe4 проти короля "
                        "e8"
                    ),
                    "en_exp": (
                        "Re1 immediately puts Black's e4 knight and e8 king in a deadly "
                        "tactical vise."
                    ),
                    "uk_exp": (
                        "Re1 миттєво створює смертельний тиск по лінії e на коня e4 та "
                        "короля e8."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Capture Nxe5 before bringing the rook to e1",
                    "uk_label": "Побити Nxe5 ще до виходу тури на e1",
                    "en_exp": (
                        "Nxe5 dxe5 lets Black's knight escape cleanly and keep the extra "
                        "pawn."
                    ),
                    "uk_exp": (
                        "Nxe5 dxe5 дозволяє чорним зберегти зайвого пішака без проблем."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b1d2",
                    "refutation_uci": ["e4d2"],
                    "en_label": "Trade knights quietly with Nbd2 helping Black simplify",
                    "uk_label": (
                        "Спокійно запропонувати розмін Nbd2, допомагаючи чорним "
                        "розвантажитися"
                    ),
                    "en_exp": (
                        "Nbd2 Nxd2 Nxd2 lets Black trade pieces and castle smoothly a pawn "
                        "up."
                    ),
                    "uk_exp": "Nbd2 Nxd2 полегшує захист чорних із зайвим пішаком.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 8,
            "fen": "r2q1rk1/ppp1npbp/3p1np1/3Pp3/4P1b1/2N1BN2/PPPQBPPP/R4RK1 w - - 1 10",
            "rating": 1350,
            "tags": ["pirc_classical", "key_imbalance", "queenside_space"],
            "en_prompt": (
                "Pirc Classical closed center. Identify the dominant sector and White's "
                "best strategic move."
            ),
            "uk_prompt": (
                "Захист Пірца-Уфімцева із закритим центром. Визначте головний сектор і "
                "план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Your d5 pawn points queenside, while Black wants ...f5 on the kingside. "
                "Seize queenside space."
            ),
            "uk_hint": (
                "Пішак d5 спрямований на ферзевий фланг; чорні готують ...f5. Дійте на "
                "ферзевому фланзі."
            ),
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["c4", "c5", "e5", "f5"],
            "safety_ucis": ["a1d1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a1d1",
                    "refutation_uci": [],
                    "en_label": (
                        "Centralize Rad1 (or a4/h3) preparing queenside expansion and "
                        "countering ...f5 cleanly"
                    ),
                    "uk_label": (
                        "Централізувати Rad1 (або a4), готуючи наступ на ферзевому фланзі"
                    ),
                    "en_exp": (
                        "Rad1 keeps the center rock-solid and prepares c4-c5 or h3 without "
                        "overcommitting."
                    ),
                    "uk_exp": (
                        "Rad1 зміцнює центр і готує queenside-наступ без ослаблення "
                        "короля."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f3h4",
                    "refutation_uci": ["g4e2"],
                    "en_label": (
                        "Jump Nh4 to trade dark bishops while abandoning the e4/f5 control"
                    ),
                    "uk_label": (
                        "Стрибнути Nh4 для розміну чорнопольних слонів, ослаблюючи центр"
                    ),
                    "en_exp": (
                        "Nh4 Bxe2 Qxe2 lets Black follow up with ...Nh5 and ...f5 freely."
                    ),
                    "uk_exp": (
                        "Nh4 Bxe2 Qxe2 дозволяє чорним спокійно провести ...Nh5 і ...f5."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e3h6",
                    "refutation_uci": ["g7h6"],
                    "en_label": "Force Bh6 trading dark bishops while leaving f3 and e4 loose",
                    "uk_label": "Форсувати Bh6, допускаючи розмін без підготовки",
                    "en_exp": (
                        "After Bh6 Bxh6 Qxh6 White's queen gets sidetracked while Black "
                        "plays ...Bxf3 and ...f5."
                    ),
                    "uk_exp": (
                        "Після Bh6 Bxh6 Qxh6 білий ферзь опиняється на краю, а чорні "
                        "перехоплюють ініціативу."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 9,
            "fen": (
                "rn2k2r/ppq1bppp/2p1pnb1/3p4/2PP3N/1QN1PP2/PP1B2PP/R3KB1R w KQkq - 5 10"
            ),
            "rating": 1360,
            "tags": ["slav_nh4", "key_imbalance", "bishop_pair"],
            "en_prompt": (
                "Slav Nh4 line. White hunted the f5 bishop and can claim the bishop pair & "
                "central space."
            ),
            "uk_prompt": (
                "Слов'янська з Nh4. Білі загнали слона на g6 і можуть забрати пару слонів. "
                "Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Capture the g6 bishop cleanly so Black's h-pawn structure stays "
                "compromised and you own two bishops."
            ),
            "uk_hint": (
                "Заберіть слона на g6, отримуючи пару слонів та відкриваючи простір для "
                "e4."
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["g6", "e4", "c1", "c5"],
            "safety_ucis": ["h4g6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h4g6",
                    "refutation_uci": [],
                    "en_label": (
                        "Claim the bishop pair with Nxg6 hxg6 and then build central space "
                        "with O-O-O and e4"
                    ),
                    "uk_label": "Забрати пару слонів ходом Nxg6 hxg6 і готувати центр e4",
                    "en_exp": (
                        "Nxg6 secures the long-term bishop pair while keeping Black's "
                        "kingside slightly drafty."
                    ),
                    "uk_exp": (
                        "Nxg6 закріплює перевагу двох слонів як головний довгостроковий "
                        "дисбаланс."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e3e4",
                    "refutation_uci": ["d5e4"],
                    "en_label": "Push e4 while the h4 knight is still dangling on the rim",
                    "uk_label": "Штовхнути e4, залишивши коня на h4 без діла",
                    "en_exp": (
                        "e4 dxe4 leaves White's h4 knight loose and lets Black "
                        "counterattack ...Nxe4."
                    ),
                    "uk_exp": (
                        "e4 dxe4 залишає коня h4 під загрозою й дозволяє чорним тактику "
                        "...Nxe4."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c4d5",
                    "refutation_uci": ["e6d5"],
                    "en_label": (
                        "Release c-file tension with cxd5 before harvesting the g6 bishop"
                    ),
                    "uk_label": "Побити cxd5, даючи чорним закріпити слона",
                    "en_exp": (
                        "cxd5 exd5 allows Black's pieces to breathe before White secures "
                        "the bishop pair."
                    ),
                    "uk_exp": (
                        "cxd5 exd5 знімає напругу перед отриманням головного дисбалансу — "
                        "двох слонів."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 10,
            "fen": "r3kb1r/p1ppqppp/b1p5/3nP3/2P5/8/PP2QPPP/RNB1KB1R w KQkq - 1 9",
            "rating": 1370,
            "tags": ["scotch_mieses", "key_imbalance", "pin_tension"],
            "en_prompt": (
                "Scotch Mieses. Black's ...Ba6 pins c4 to White's queen while White holds "
                "the e5 space wedge."
            ),
            "uk_prompt": (
                "Шотландська (Мізес). Слон ...Ba6 зв'язав пішака c4 з ферзем. Оберіть "
                "головний план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Break the pin solidly while keeping Black's d5 knight and doubled c-pawns "
                "under pressure."
            ),
            "uk_hint": (
                "Надійно захистіть c4 і змусьте коня d5 відступити на менш активне поле."
            ),
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "equal",
            "key_squares": ["c4", "d5", "e5", "b6"],
            "safety_ucis": ["b2b3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b2b3",
                    "refutation_uci": [],
                    "en_label": (
                        "Solidify c4 with b3, maintaining central space and preparing "
                        "Bb2/g3"
                    ),
                    "uk_label": (
                        "Зміцнити c4 ходом b3, зберігаючи простір e5 і готуючи розвиток "
                        "Bb2/g3"
                    ),
                    "en_exp": (
                        "b3 removes tactical tricks on c4 and lets White develop smoothly "
                        "with a structural edge."
                    ),
                    "uk_exp": (
                        "b3 нейтралізує зв'язку по a6-f1 і дозволяє спокійно реалізувати "
                        "кращу структуру."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4d5",
                    "refutation_uci": ["a6e2"],
                    "en_label": "Grab the d5 knight immediately forgetting the pin on e2",
                    "uk_label": "Забрати коня на d5, забувши про зв'язку ферзя e2",
                    "en_exp": "cxd5?? Bxe2 loses White's queen on the spot!",
                    "uk_exp": "cxd5?? Bxe2 миттєво програє білого ферзя!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b1c3",
                    "refutation_uci": ["d5c3"],
                    "en_label": (
                        "Develop Nc3 allowing ...Nxc3 bxc3 to ruin White's own queenside "
                        "pawns"
                    ),
                    "uk_label": "Вийти Nc3, дозволяючи ...Nxc3 bxc3 зіпсувати власні пішаки",
                    "en_exp": (
                        "Nc3 Nxc3 bxc3 ruins White's structural advantage and leaves c4 "
                        "permanently weak."
                    ),
                    "uk_exp": (
                        "Nc3 Nxc3 bxc3 руйнує структурну перевагу білих і робить c4 "
                        "хронічною слабкістю."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 11,
            "fen": "rn1qk2r/4ppbp/3p1np1/2pP4/4P3/2N3P1/PP3PKP/R1BQ2NR b kq - 2 10",
            "rating": 1380,
            "tags": ["benko_gambit", "key_imbalance", "open_files"],
            "en_prompt": (
                "Benko Gambit Accepted. White has an extra pawn; Black has permanent open "
                "a- and b-files."
            ),
            "uk_prompt": (
                "Волзький гамбіт. У білих зайвий пішак, у чорних — постійні відкриті лінії "
                "a і b. Хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Black's compensation is long-term pressure down the a- and "
                "b-files—complete castling & pile up!"
            ),
            "uk_hint": (
                "Компенсація чорних — довготривалий тиск по лініях a і b. Завершіть "
                "рокірування й тисніть!"
            ),
            "imbalances": ["material", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["a2", "b2", "a8", "b8"],
            "safety_ucis": ["e8g8"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e8g8",
                    "refutation_uci": [],
                    "en_label": (
                        "Castle ...O-O so both rooks and the queen can swarm the open a- "
                        "and b-files"
                    ),
                    "uk_label": (
                        "Рокіруватися ...O-O, щоб спрямувати обидві тури й ферзя на лінії "
                        "a і b"
                    ),
                    "en_exp": (
                        "Castling connects the rooks for ...Nbd7, ...Qa5, and ...Rfb8 "
                        "pressure against a2/b2."
                    ),
                    "uk_exp": (
                        "Рокірування з'єднує тури для подальшого тиску ...Qa5 та ...Rfb8 "
                        "на пішаки a2/b2."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e7e6",
                    "refutation_uci": ["d5e6"],
                    "en_label": (
                        "Open the center with ...e6 while White's extra pawn and central "
                        "knights dominate"
                    ),
                    "uk_label": (
                        "Відкрити центр ходом ...e6 на користь центральної переваги білих"
                    ),
                    "en_exp": (
                        "...e6 dxe6 weakens d6 and distracts Black from their true "
                        "open-file asset."
                    ),
                    "uk_exp": (
                        "...e6 dxe6 послаблює d6 і відволікає чорних від головної сили — "
                        "відкритих ліній a і b."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d8a5",
                    "refutation_uci": ["g1f3"],
                    "en_label": (
                        "Rush ...Qa5 before castling allowing White easy kingside "
                        "consolidation"
                    ),
                    "uk_label": "Поспішити з ...Qa5 до рокірування",
                    "en_exp": (
                        "...O-O first is cleaner so the f8 rook joins the b-file "
                        "immediately."
                    ),
                    "uk_exp": (
                        "...O-O спершу точніше, щоб одразу підключити туру f8 на вертикаль "
                        "b."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_4",
            "idx": 12,
            "fen": "r2q1rk1/pp1bppbp/2np1np1/8/2PNP3/2N1B3/PP2BPPP/R2Q1RK1 w - - 2 10",
            "rating": 1370,
            "tags": ["maroczy_bind", "key_imbalance", "space_clamp"],
            "en_prompt": (
                "Maróczy Bind! White's c4+e4 clamp denies ...d5 and ...b5. Pick White's "
                "ideal continuation."
            ),
            "uk_prompt": (
                "Кільце Мароці! Затиск c4+e4 забирає у чорних поля d5 і b5. Оберіть план "
                "білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "With a huge space advantage, keep pieces on the board and coordinate the "
                "queen and rooks."
            ),
            "uk_hint": (
                "З великою перевагою в просторі уникайте зайвих розмінів і гармонійно "
                "координуйте фігури."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d5", "b5", "c4", "e4"],
            "safety_ucis": ["d1d2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1d2",
                    "refutation_uci": [],
                    "en_label": (
                        "Connect rooks with Qd2, reinforcing e3 and preparing f3/Rac1 to "
                        "tighten the space bind"
                    ),
                    "uk_label": (
                        "З'єднати тури ходом Qd2, зміцнюючи e3 та готуючи f3 і Rac1 для "
                        "посилення затиску"
                    ),
                    "en_exp": (
                        "Qd2 keeps pieces on the board, stops ...Ng4 tricks, and supports "
                        "both wings."
                    ),
                    "uk_exp": (
                        "Qd2 зберігає фігури на дошці, захищає e3 і дозволяє тиснути на "
                        "обох флангах."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c6",
                    "refutation_uci": ["d7c6"],
                    "en_label": "Trade knights on c6 helping Black's cramped pieces breathe",
                    "uk_label": "Розміняти конів на c6, розвантажуючи стиснену позицію чорних",
                    "en_exp": (
                        "Nxc6 Bxc6 frees Black's bishop and increases Black's counterplay "
                        "on e4."
                    ),
                    "uk_exp": (
                        "Nxc6 Bxc6 звільняє слона чорних і підсилює їхній тиск на пішак "
                        "e4."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c4c5",
                    "refutation_uci": ["d6c5"],
                    "en_label": "Push c5 releasing the Maróczy clamp prematurely",
                    "uk_label": "Штовхнути c5, передчасно руйнуючи кільце Мароці",
                    "en_exp": (
                        "c5 dxc5 lets Black break free and activates the g7 bishop down "
                        "the long diagonal."
                    ),
                    "uk_exp": (
                        "c5 dxc5 випускає чорних із затиску та відкриває діагональ слону "
                        "g7."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_5",
            "idx": 1,
            "fen": "r1r3k1/pp1bppbp/2np1np1/q7/3NP3/1BN1BP2/PPPQ2PP/2KR3R w - - 9 12",
            "rating": 1380,
            "tags": ["prophylaxis", "king_safety", "dragon"],
            "en_prompt": (
                "Dragon attack. Black doubled on the c-file and eyes ...Ne5-c4. Find "
                "White's prophylactic move!"
            ),
            "uk_prompt": (
                "Варіант Дракона. Чорні готують тиск по лінії c і ...Ne5-c4. Знайдіть "
                "профілактику білих!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Before pushing h4-h5, tuck your king off the vulnerable c1-h6 diagonal "
                "and protect a2."
            ),
            "uk_hint": (
                "Перед штурмом h4-h5 сховайте короля з небезпечної діагоналі й захистіть "
                "пішака a2."
            ),
            "imbalances": ["initiative", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["b1", "c4", "h6", "d5"],
            "safety_ucis": ["c1b1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1b1",
                    "refutation_uci": [],
                    "en_label": (
                        "Play prophylactic Kb1! stepping off the c-file and guarding a2 "
                        "before launching h4-h5"
                    ),
                    "uk_label": (
                        "Зіграти профілактичне Kb1!, відводячи короля з лінії c і "
                        "захищаючи a2"
                    ),
                    "en_exp": (
                        "Kb1 neutralizes ...Rxc3 / ...Qxa2 tactical tricks and lets White "
                        "attack safely."
                    ),
                    "uk_exp": (
                        "Kb1 нейтралізує тактичні удари по лінії c і готує безпечний "
                        "наступ h4-h5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h2h4",
                    "refutation_uci": ["c6e5"],
                    "en_label": "Rush h4 ignoring Black's ...Ne5-c4 and c-file pressure",
                    "uk_label": "Поспішити з h4, ігноруючи загрози по вертикалі c",
                    "en_exp": (
                        "Without Kb1, Black's ...Ne5-c4 hits White's unguarded king zone "
                        "much faster."
                    ),
                    "uk_exp": (
                        "Без Kb1 контргра чорних ...Ne5-c4 приходить швидше проти короля "
                        "на c1."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e3h6",
                    "refutation_uci": ["g7h6"],
                    "en_label": "Trade bishops on h6 immediately without checking ...Nxd4",
                    "uk_label": "Одразу розміняти слонів на h6 без профілактики короля",
                    "en_exp": (
                        "Kb1 first neutralizes Black's counterplay while keeping Bh6 in "
                        "reserve."
                    ),
                    "uk_exp": "Спершу Kb1 нейтралізує контргру, залишаючи Bh6 у запасі.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_5",
            "idx": 2,
            "fen": "r1bq1rk1/ppp1npbp/3p2p1/3Pp2n/1PP1P3/2N2N2/P3BPPP/R1BQ1RK1 w - - 1 10",
            "rating": 1380,
            "tags": ["prophylaxis", "kid_bayonet", "restraining_f5"],
            "en_prompt": (
                "KID Bayonet Attack. Black played ...Nh5 aiming for ...Nf4 and ...f5. "
                "Neutralize Black's threat!"
            ),
            "uk_prompt": (
                "Штикова атака в староіндійській. Чорні зіграли ...Nh5 з ідеєю ...Nf4 і "
                "...f5. Зупиніть це!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "How can White restrain ...Nf4 and slow down Black's kingside counterplay "
                "cleanly?"
            ),
            "uk_hint": (
                "Як білим обмежити стрибок ...Nf4 і сповільнити королівську контргру "
                "чорних?"
            ),
            "imbalances": ["space", "initiative"],
            "favored_side": "w",
            "key_squares": ["f4", "c5", "f5", "g3"],
            "safety_ucis": ["f1e1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1e1",
                    "refutation_uci": [],
                    "en_label": (
                        "Play Re1 (or g3) controlling e4/f1 so ...Nf4 loses its sting "
                        "while c5 gets ready"
                    ),
                    "uk_label": (
                        "Зіграти Re1 (готуючи Bf1 і c5), знешкоджуючи ...Nf4 та зберігаючи "
                        "фланг"
                    ),
                    "en_exp": (
                        "Re1 clears f1 for the bishop to defend g2 and prepares c5 without "
                        "weakening light squares."
                    ),
                    "uk_exp": (
                        "Re1 готує захист Bf1 проти ...Nf4 і зберігає швидкий темп наступу "
                        "c5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4c5",
                    "refutation_uci": ["h5f4"],
                    "en_label": (
                        "Push c5 blindly allowing ...Nf4 to land with full kingside "
                        "momentum"
                    ),
                    "uk_label": "Одразу штовхнути c5, впускаючи ...Nf4 із сильною атакою",
                    "en_exp": (
                        "Letting ...Nf4 land before fortifying e2-f1 gives Black immediate "
                        "tactical pressure."
                    ),
                    "uk_exp": (
                        "Впускаючи ...Nf4 без Re1/Bf1, білі дозволяють чорним перехопити "
                        "ініціативу."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["g7e5"],
                    "en_label": "Grab e5 forgetting the long diagonal of the g7 bishop",
                    "uk_label": "Забрати пішака e5, забувши про діагональ слона g7",
                    "en_exp": "Nxe5 Bxe5 simply drops a full piece to Black's bishop!",
                    "uk_exp": "Nxe5 Bxe5 просто програє фігуру через діагональ слона g7!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_5",
            "idx": 3,
            "fen": "r1bqrnk1/pp2bppp/2p2n2/3p2B1/3P4/2NBPN2/PPQ2PPP/R4RK1 w - - 8 11",
            "rating": 1370,
            "tags": ["prophylaxis", "carlsbad", "restraining_ne4"],
            "en_prompt": (
                "Carlsbad structure. Black played ...Nf8 to fortify h7 and eyes ...Ne4. "
                "Apply prophylaxis!"
            ),
            "uk_prompt": (
                "Карлсбад. Чорні перевели ...Nf8 і готують ...Ne4. Знайдіть профілактичний "
                "хід білих!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Control e4 and deny Black's freeing ...Ne4 / ...Bg4 maneuvers before "
                "launching b4-b5."
            ),
            "uk_hint": (
                "Заберіть у чорних звільнювальний маневр ...Ne4 або ...Bg4 перед атакою "
                "b4-b5."
            ),
            "imbalances": ["pawn_structure", "space"],
            "favored_side": "w",
            "key_squares": ["e4", "b4", "c5", "e6"],
            "safety_ucis": ["h2h3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h2h3",
                    "refutation_uci": [],
                    "en_label": (
                        "Play prophylactic h3 (denying ...Bg4 and ...Ng4) before rolling "
                        "Rab1 and b4-b5"
                    ),
                    "uk_label": (
                        "Зіграти профілактичне h3 (проти ...Bg4), готуючи спокійний наступ "
                        "Rab1 і b4"
                    ),
                    "en_exp": (
                        "h3 keeps Black's c8 bishop passive and leaves White's queenside "
                        "minority attack unchallenged."
                    ),
                    "uk_exp": (
                        "h3 залишає чорного слона c8 пасивним і забезпечує чисту атаку "
                        "меншості."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b2b4",
                    "refutation_uci": ["e7b4"],
                    "en_label": "Rush b4 immediately without supporting the pawn",
                    "uk_label": "Поспішити з b4 без підтримки пішака",
                    "en_exp": "b4?? Bxb4 simply drops the b4 pawn on the spot!",
                    "uk_exp": "b4?? Bxb4 просто віддає пішака b4 задарма!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e3e4",
                    "refutation_uci": ["d5e4"],
                    "en_label": "Push e4 voluntarily creating an isolated d4 pawn for yourself",
                    "uk_label": "Штовхнути e4, добровільно створюючи собі ізольований пішак d4",
                    "en_exp": (
                        "After e4 dxe4 Nxe4 Nxe4 Bxe4 Bxg5 White's structure softens "
                        "needlessly."
                    ),
                    "uk_exp": "e4 dxe4 дає чорним зручні розміни й контргру проти центру.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_5",
            "idx": 4,
            "fen": "r1bq1rk1/2pnbppp/p2p1n2/1p2p3/3PP3/1BP2N1P/PP3PP1/RNBQR1K1 w - - 1 11",
            "rating": 1380,
            "tags": ["ruy_breyer", "prophylaxis", "restraining_c5"],
            "en_prompt": (
                "Ruy Lopez Breyer. Black rerouted ...Nb8-d7 and wants ...Bb7 and ...c5. "
                "Restrain Black's counterplay."
            ),
            "uk_prompt": (
                "Іспанська (Бреєр). Чорні перевели ...Nb8-d7 і готують ...Bb7 та ...c5. "
                "Обмежте контргру."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your queenside knight cleanly while keeping maximum pressure on "
                "e5 and c5."
            ),
            "uk_hint": (
                "Розвивайте ферзевого коня, утримуючи гнучкий контроль над e5 та ферзевим "
                "флангом."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c4", "b4", "e5", "d5"],
            "safety_ucis": ["b1d2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b1d2",
                    "refutation_uci": [],
                    "en_label": (
                        "Complete the classic Nbd2-f1-g3 maneuver while keeping tension "
                        "against ...c5"
                    ),
                    "uk_label": (
                        "Провести класичний маневр Nbd2-f1-g3, зберігаючи напругу проти "
                        "...c5"
                    ),
                    "en_exp": (
                        "Nbd2 keeps all options open (Bc2, Nf1, a4) and avoids premature "
                        "concessions."
                    ),
                    "uk_exp": (
                        "Nbd2 зберігає максимальну гнучкість (Nf1, Bc2, a4) без "
                        "передчасних поступок."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4d5",
                    "refutation_uci": ["d7c5"],
                    "en_label": (
                        "Lock the center early with d5 letting Black jump into c5 with "
                        "tempo"
                    ),
                    "uk_label": "Рано закрити центр ходом d5, відкриваючи коню поле c5",
                    "en_exp": (
                        "d5 Nc5! gives Black's knight an ideal post attacking b3 and e4."
                    ),
                    "uk_exp": "d5 Nc5! дарує чорному коню чудове поле з нападом на b3 та e4.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d4e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Trade pawns dxe5 releasing all central pressure",
                    "uk_label": "Побити dxe5, знімаючи весь центральний тиск",
                    "en_exp": (
                        "dxe5 dxe5 frees Black's d7 knight and bishops with total "
                        "equality."
                    ),
                    "uk_exp": (
                        "dxe5 dxe5 звільняє коня d7 та слонів чорних із повним зрівнянням."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_5",
            "idx": 5,
            "fen": "r1b2rk1/ppq2ppp/2n1pn2/2p5/2BP4/P1P1PN2/5PPP/R1BQ1RK1 w - - 1 11",
            "rating": 1380,
            "tags": ["nimzo_rubinstein", "prophylaxis", "preventing_e5"],
            "en_prompt": (
                "Nimzo-Indian Rubinstein. Black threatens ...cxd4 and ...e5 to liquidate "
                "White's bishop pair."
            ),
            "uk_prompt": (
                "Німцович (Рубінштейн). Чорні готують ...e5, щоб погасити пару слонів "
                "білих. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Preserve your prized light-squared bishop on a safe diagonal while "
                "preparing e4."
            ),
            "uk_hint": (
                "Збережіть цінного білопольного слона на безпечній діагоналі та підготуйте "
                "e4."
            ),
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["d3", "e4", "c5", "e5"],
            "safety_ucis": ["c4d3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c4d3",
                    "refutation_uci": [],
                    "en_label": (
                        "Tuck the bishop back to Bd3 anticipating ...e5 and aiming "
                        "directly at h7"
                    ),
                    "uk_label": "Відвести слона на Bd3, готуючись до ...e5 і націлюючись на h7",
                    "en_exp": (
                        "Bd3 steps away from ...cxd4/c-file discovery tricks and supports "
                        "e4 cleanly."
                    ),
                    "uk_exp": (
                        "Bd3 виходить із-під загроз по вертикалі c і підтримує прорив e4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e3e4",
                    "refutation_uci": ["c5d4"],
                    "en_label": "Push e4 immediately without checking the loose c4 bishop",
                    "uk_label": "Штовхнути e4 одразу, забувши про незахищеного слона c4",
                    "en_exp": (
                        "e4 cxd4 cxd4 Nxd4! wins a central pawn because the c4 bishop "
                        "hangs."
                    ),
                    "uk_exp": (
                        "e4 cxd4 cxd4 Nxd4! виграє пішака через незахищеного слона на c4."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["c6e5"],
                    "en_label": (
                        "Give up the center with dxc5 handing Black's knights juicy dark "
                        "squares"
                    ),
                    "uk_label": "Здати центр ходом dxc5, віддаючи чорним коням темні поля",
                    "en_exp": (
                        "dxc5 Ne5! forks c4 and f3 while wrecking White's pawn structure."
                    ),
                    "uk_exp": (
                        "dxc5 Ne5! створює подвійний удар і руйнує перевагу двох слонів."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_5",
            "idx": 6,
            "fen": "r2q1rk1/pp1bbppp/2nppn2/8/3NPP2/2N1B3/PPP1B1PP/R2Q1RK1 w - - 3 10",
            "rating": 1370,
            "tags": ["scheveningen", "prophylaxis", "restraining_queenside"],
            "en_prompt": (
                "Sicilian Scheveningen. Black wants ...Nxd4 and ...Bc6 to undermine e4. "
                "Neutralize it!"
            ),
            "uk_prompt": (
                "Схевенінген. Чорні планують ...Nxd4 і ...Bc6 проти e4. Нейтралізуйте "
                "контргру!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Overprotect e4 and tuck the king or queen harmoniously so ...Bc6 hits "
                "concrete."
            ),
            "uk_hint": (
                "Надійно захистіть e4 та виведіть ферзя на активне поле до появи ...Bc6."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["b4", "d5", "g4", "e5"],
            "safety_ucis": ["d1e1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1e1",
                    "refutation_uci": [],
                    "en_label": (
                        "Swing Qe1-g3 (or Kh1) reinforcing e4 and preparing a smooth "
                        "kingside buildup"
                    ),
                    "uk_label": (
                        "Перевести ферзя Qe1-g3, зміцнюючи e4 і готуючи атаку на "
                        "королівському фланзі"
                    ),
                    "en_exp": (
                        "Qe1 keeps e4 rock-solid, avoids ...Nxd4 tactics, and points "
                        "toward g3."
                    ),
                    "uk_exp": "Qe1 надійно зміцнює e4 й готує переведення ферзя на g3.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e4e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Push e5 immediately into Black's well-defended center",
                    "uk_label": "Штовхнути e5 одразу в добре захищений центр чорних",
                    "en_exp": (
                        "e5 dxe5 Nxc6 Bxc6 fxe5 Nd5 gives Black active piece play and "
                        "ruins White's bind."
                    ),
                    "uk_exp": "e5 dxe5 розкриває позицію на користь активних слонів чорних.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d4c6",
                    "refutation_uci": ["d7c6"],
                    "en_label": (
                        "Trade on c6 voluntarily placing Black's bishop on its dream c6 "
                        "square"
                    ),
                    "uk_label": (
                        "Добровільно побити на c6, ставлячи слона чорних на ідеальне поле "
                        "c6"
                    ),
                    "en_exp": (
                        "Nxc6 Bxc6 hands Black free pressure on e4 without making them "
                        "spend a move."
                    ),
                    "uk_exp": "Nxc6 Bxc6 дарує чорним ідеальну діагональ проти пішака e4.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_5",
            "idx": 7,
            "fen": "r1bq1rk1/pp1n1ppp/2pb1n2/4p3/2BP4/2N1PN2/PPQ2PPP/R1B2RK1 w - - 0 10",
            "rating": 1380,
            "tags": ["semi_slav_e5", "prophylaxis", "central_restraint"],
            "en_prompt": (
                "Semi-Slav. Black freed the c8 bishop with ...e5. Neutralize Black's "
                "central activity cleanly."
            ),
            "uk_prompt": (
                "Напівслов'янська. Чорні звільнили слона c8 ходом ...e5. Нейтралізуйте "
                "їхню активність."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your last pieces and control the d-file before Black builds a "
                "kingside attack."
            ),
            "uk_hint": (
                "Введіть у гру тури по центру, нейтралізуючи ініціативу чорних після "
                "...e5."
            ),
            "imbalances": ["space", "lead_in_development"],
            "favored_side": "equal",
            "key_squares": ["e5", "d5", "e4", "d1"],
            "safety_ucis": ["h2h3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h2h3",
                    "refutation_uci": [],
                    "en_label": (
                        "Play prophylactic h3 (stopping ...Bg4) or Rd1 to keep central "
                        "balance cleanly"
                    ),
                    "uk_label": (
                        "Зіграти профілактичне h3 (проти ...Bg4), утримуючи надійний "
                        "баланс у центрі"
                    ),
                    "en_exp": (
                        "h3 denies Black the annoying ...Bg4 pin while preparing Rd1 and "
                        "Bd2."
                    ),
                    "uk_exp": "h3 прибирає неприємну зв'язку ...Bg4 і готує Rd1.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4e5",
                    "refutation_uci": ["d7e5"],
                    "en_label": (
                        "Trade dxe5 immediately allowing Black's knight onto e5 with tempo"
                    ),
                    "uk_label": "Побити dxe5 одразу, впускаючи коня чорних на e5 із темпом",
                    "en_exp": (
                        "dxe5 Nxe5 Nxe5 Bxe5 hands Black two active bishops aimed straight "
                        "at White's king."
                    ),
                    "uk_exp": "dxe5 Nxe5 активує слонів чорних просто проти білого короля.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3g5",
                    "refutation_uci": ["h7h6"],
                    "en_label": "Launch a premature Ng5 raid before developing the queenside",
                    "uk_label": "Передчасно кинути коня Ng5 без розвитку ферзевого флангу",
                    "en_exp": "Ng5 h6 simply kicks the knight back after ...exd4 or ...Nb6.",
                    "uk_exp": "Ng5 h6 легко відкидає коня назад, втрачаючи дорогоцінний час.",
                },
            ],
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_1_5",
            "idx": 8,
            "fen": "r1bqrnk1/pp2bp1p/2p2np1/3p2B1/3P4/2NBPN1P/PPQ2PP1/R4RK1 w - - 0 12",
            "rating": 1380,
            "tags": ["prophylaxis", "carlsbad", "sparring"],
            "en_prompt": (
                "Restraint Sparring: Neutralize Black's ...Bf5/...Ne4 counterplay and "
                "convert your Carlsbad edge without hanging a piece."
            ),
            "uk_prompt": (
                "Спаринг стримування: нейтралізуйте контргру чорних (...Bf5/...Ne4) та "
                "реалізуйте перевагу в Карлсбаді без зівків."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_1_5",
            "idx": 9,
            "fen": "r2q1rk1/1p2ppbp/2bp1np1/p7/2PBP3/2N2P2/PP1QB1PP/R4RK1 w - - 0 13",
            "rating": 1400,
            "tags": ["prophylaxis", "maroczy_bind", "sparring"],
            "en_prompt": (
                "Restraint Sparring: Hold the Maróczy Bind, stop ...a4/...b5 counterplay, "
                "and outplay the engine cleanly."
            ),
            "uk_prompt": (
                "Спаринг стримування: утримайте кільце Мароці, зупиніть контргру "
                "...a4/...b5 і переграйте рушій."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_1_5",
            "idx": 10,
            "fen": "2rqk2r/pp1bbppp/2n1p3/3pPn2/3P4/5N2/PPN1BPPP/R1BQ1RK1 w k - 5 11",
            "rating": 1400,
            "tags": ["prophylaxis", "french_restraint", "sparring"],
            "en_prompt": (
                "Restraint Sparring: Neutralize Black's pressure on d4 and the c-file, "
                "then convert your space advantage."
            ),
            "uk_prompt": (
                "Спаринг стримування: нейтралізуйте тиск чорних на d4 і вертикаль c, а "
                "потім реалізуйте простір."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 1,
            "fen": "r1b2rk1/1pq1bppp/p1nppn2/8/P2NPP2/2N1B3/1PP1B1PP/R2Q1R1K b - - 2 11",
            "rating": 1380,
            "tags": ["diagnostic_4_1", "space", "sicilian"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate who stands "
                "better, and select Black's sound plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть перевагу "
                "й оберіть план чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c4", "d5", "b5", "e5"],
            "safety_ucis": ["c6a5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c6a5",
                    "refutation_uci": [],
                    "en_label": (
                        "Reroute ...Na5-c4 to contest White's space and seize the c4 "
                        "outpost"
                    ),
                    "uk_label": (
                        "Перевести ...Na5-c4, оскаржуючи простір і захоплюючи форпост c4"
                    ),
                    "en_exp": "...Na5 targets the c4 square weakened by White's a4 advance.",
                    "uk_exp": "...Na5 використовує ослаблене поле c4 після ходу білих a4.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e6e5",
                    "refutation_uci": ["d4f5"],
                    "en_label": "Push ...e5 immediately creating a massive hole on d5 and f5",
                    "uk_label": "Штовхнути ...e5 одразу, віддаючи дірки на d5 та f5",
                    "en_exp": (
                        "...e5 weakens d5 and lets White's knight jump into f5 with strong "
                        "kingside pressure."
                    ),
                    "uk_exp": "...e5 послаблює d5 і дозволяє білому коню вторгнутися на f5.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["e2f3"],
                    "en_label": "Play ...b6 leaving the a8-h1 diagonal exposed to e5",
                    "uk_label": "Зіграти ...b6, оголюючи діагональ a8-h1 під удар e5",
                    "en_exp": (
                        "...b6 walks into Bf3 and e5 tactics hitting the c6 knight and a8 "
                        "rook."
                    ),
                    "uk_exp": "...b6 потрапляє під небезпечну діагональ Bf3 та прорив e5.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 2,
            "fen": "r2q1rk1/pbpnbpp1/1p3n1p/3p4/3P3B/2NBPN2/PP3PPP/R2Q1RK1 w - - 4 11",
            "rating": 1380,
            "tags": ["diagnostic_4_1", "hanging_pawns", "c_file"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the side "
                "favored, and choose White's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c5", "e5", "c1", "d5"],
            "safety_ucis": ["a1c1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a1c1",
                    "refutation_uci": [],
                    "en_label": (
                        "Claim the semi-open c-file with Rc1 preparing pressure against c7 "
                        "and ...c5"
                    ),
                    "uk_label": (
                        "Зайняти напіввідкриту вертикаль c ходом Rc1 із тиском на c7 та "
                        "...c5"
                    ),
                    "en_exp": (
                        "Rc1 aligns against Black's future hanging pawns and prepares "
                        "Qe2/Bb1."
                    ),
                    "uk_exp": (
                        "Rc1 націлюється на пішак c7 та готує зустріч можливих висячих "
                        "пішаків."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h4f6",
                    "refutation_uci": ["d7f6"],
                    "en_label": (
                        "Give up the bishop pair with Bxf6 without gaining any structural "
                        "concession"
                    ),
                    "uk_label": "Віддати слона на f6 без жодних структурних вигод",
                    "en_exp": (
                        "Bxf6 Nxf6 eases Black's slight cramp and gives Black two active "
                        "bishops."
                    ),
                    "uk_exp": "Bxf6 Nxf6 полегшує гру чорних і дарує їм пару слонів.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["d7e5"],
                    "en_label": (
                        "Jump Ne5 immediately inviting trades that liberate Black's b7 "
                        "bishop"
                    ),
                    "uk_label": "Стрибнути Ne5 одразу, дозволяючи вигідні для чорних розміни",
                    "en_exp": (
                        "Ne5 Nxe5 dxe5 Ne4 frees Black's position and opens the long "
                        "diagonal."
                    ),
                    "uk_exp": "Ne5 Nxe5 dxe5 Ne4 розв'язує руки чорним фігурам.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 3,
            "fen": "r1bqkb1r/p4pp1/2p2n1p/n3N3/4p3/8/PPPPBPPP/RNBQK2R b KQkq - 1 10",
            "rating": 1390,
            "tags": ["diagnostic_4_1", "two_knights", "material_vs_dev"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and pick Black's continuation."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["material", "lead_in_development"],
            "favored_side": "equal",
            "key_squares": ["e5", "c5", "d4", "f3"],
            "safety_ucis": ["f8d6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f8d6",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop with tempo via ...Bd6 hitting e5 and maximizing Black's "
                        "dynamic compensation"
                    ),
                    "uk_label": (
                        "Розвинути фігуру з темпом ...Bd6, атакуючи e5 і підтримуючи "
                        "динаміку"
                    ),
                    "en_exp": (
                        "Down a pawn, Black must develop rapidly with ...Bd6 and ...Qc7 "
                        "keeping initiative alive."
                    ),
                    "uk_exp": (
                        "Без пішака чорні мусять швидко розвивати фігури з темпом ...Bd6 і "
                        "...Qc7."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d8d4",
                    "refutation_uci": ["f2f4"],
                    "en_label": (
                        "Chase the e5 knight with ...Qd4 before developing the kingside "
                        "bishops"
                    ),
                    "uk_label": (
                        "Ганятися за конем ходом ...Qd4 до розвитку королівського флангу"
                    ),
                    "en_exp": (
                        "...Qd4 f4! supports the knight and lets White seize tempo against "
                        "Black's queen."
                    ),
                    "uk_exp": (
                        "...Qd4 f4! зміцнює коня й дає білим темпи проти чорного ферзя."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f8e7",
                    "refutation_uci": ["d2d4"],
                    "en_label": (
                        "Develop timidly with ...Be7 letting White consolidate with d4 and "
                        "O-O"
                    ),
                    "uk_label": (
                        "Скромно зіграти ...Be7, даючи білим спокійно закріпити зайвого "
                        "пішака"
                    ),
                    "en_exp": (
                        "Passive ...Be7 fails to pressure e5 and leaves Black simply down "
                        "a pawn."
                    ),
                    "uk_exp": "Пасивне ...Be7 залишає чорних без пішака і без ініціативи.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 4,
            "fen": "r1b2rk1/pp1nqppp/2n1p3/2ppP3/3P1P2/2N2N2/PPPQ2PP/R3KB1R w KQ - 2 10",
            "rating": 1390,
            "tags": ["diagnostic_4_1", "french_classical", "space"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose White's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "equal",
            "key_squares": ["d4", "c5", "f5", "e6"],
            "safety_ucis": ["e1c1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e1c1",
                    "refutation_uci": [],
                    "en_label": (
                        "Castle queenside (O-O-O) or play dxc5/g3 to reinforce d4 and keep "
                        "space control"
                    ),
                    "uk_label": (
                        "Зробити довгу рокіровку O-O-O, зміцнюючи лінію d і підтримуючи "
                        "простір"
                    ),
                    "en_exp": (
                        "O-O-O puts the rook behind the d4 pawn and prepares Kb1 or g4/h4."
                    ),
                    "uk_exp": (
                        "O-O-O ставить туру на захист d4 та готує активну гру на "
                        "королівському фланзі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3b5",
                    "refutation_uci": ["c5d4"],
                    "en_label": "Jump Nb5 for d6 before defending the d4 pawn properly",
                    "uk_label": "Стрибнути Nb5 на d6, послаблюючи захист d4",
                    "en_exp": (
                        "Nb5 cxd4 allows Black to shatter White's center and activate "
                        "...f6."
                    ),
                    "uk_exp": (
                        "Nb5 cxd4 руйнує центр білих і відкриває чорним сильну контргру."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f4f5",
                    "refutation_uci": ["c5d4"],
                    "en_label": (
                        "Launch f5 prematurely while the king is still on e1 and d4 is "
                        "attacked"
                    ),
                    "uk_label": "Поспішити з f5 при королі на e1 і тиску на d4",
                    "en_exp": (
                        "f5 cxd4 drops central control and exposes White's king on the "
                        "e-file."
                    ),
                    "uk_exp": (
                        "f5 cxd4 втрачає центр і відкриває білого короля на вертикалі e."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 5,
            "fen": "r2q1rk1/pbpn1ppp/1p1ppn2/6B1/2PP4/P1Q1P3/1P2NPPP/R3KB1R w KQ - 2 10",
            "rating": 1400,
            "tags": ["diagnostic_4_1", "bishop_pair", "nimzo"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the favored "
                "side, and choose White's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть перевагу "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["e4", "e5", "f3", "b7"],
            "safety_ucis": ["f2f3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f2f3",
                    "refutation_uci": [],
                    "en_label": (
                        "Blunt the b7 bishop with f3 and prepare e4 to open lines for "
                        "White's bishop pair"
                    ),
                    "uk_label": (
                        "Притупити слона b7 ходом f3 і підготувати e4 для розкриття двох "
                        "слонів"
                    ),
                    "en_exp": (
                        "f3 neutralizes ...Ne4 and ...Bb7 while building a massive central "
                        "pawn mass."
                    ),
                    "uk_exp": (
                        "f3 зупиняє ...Ne4, притуплює слона b7 і готує захоплення центру "
                        "ходом e4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e2g3",
                    "refutation_uci": ["h7h6"],
                    "en_label": "Move Ng3 leaving e4 unguarded against Black's ...Ne4",
                    "uk_label": "Зіграти Ng3, дозволяючи чорним перехопити контроль над e4",
                    "en_exp": (
                        "Ng3 lets Black kick the bishop with ...h6 and seize ...c5 "
                        "counterplay."
                    ),
                    "uk_exp": (
                        "Ng3 дозволяє чорним зіграти ...h6 та ...c5, активізуючи всі "
                        "фігури."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "g5f6",
                    "refutation_uci": ["d7f6"],
                    "en_label": "Surrender the bishop pair immediately with Bxf6",
                    "uk_label": "Негайно віддати перевагу двох слонів ходом Bxf6",
                    "en_exp": (
                        "Trading away the bishop pair hands Black an effortless, equal "
                        "game."
                    ),
                    "uk_exp": "Добровільна віддача пари слонів знищує головний козир білих.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 6,
            "fen": "r3kb1r/pp1q1ppp/2n1pn2/3p4/3P1B2/1QPB1N2/PP3PPP/R3K2R b KQkq - 0 10",
            "rating": 1390,
            "tags": ["diagnostic_4_1", "caro_exchange", "bishop_pair"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate who stands "
                "better, and choose Black's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть перевагу "
                "й оберіть план чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["e5", "c5", "b7", "e1"],
            "safety_ucis": ["f8d6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f8d6",
                    "refutation_uci": [],
                    "en_label": (
                        "Challenge White's active f4 bishop with ...Bd6 to reduce the "
                        "power of White's bishop pair"
                    ),
                    "uk_label": (
                        "Оскаржити активного слона f4 ходом ...Bd6, зменшуючи силу пари "
                        "слонів білих"
                    ),
                    "en_exp": (
                        "...Bd6 neutralizes White's light-squared bishop and prepares "
                        "...O-O cleanly."
                    ),
                    "uk_exp": (
                        "...Bd6 нейтралізує сильного слона білих і готує надійне "
                        "рокірування."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f8e7",
                    "refutation_uci": ["f3e5"],
                    "en_label": (
                        "Develop passively with ...Be7 allowing White's knight to jump "
                        "into e5 unchallenged"
                    ),
                    "uk_label": "Пасивно зіграти ...Be7, впускаючи білого коня на e5",
                    "en_exp": (
                        "...Be7 lets White seize e5 immediately and keep both strong "
                        "bishops alive."
                    ),
                    "uk_exp": (
                        "...Be7 дозволяє білим захопити e5 і зберегти обидва активні "
                        "слони."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e8c8",
                    "refutation_uci": ["d3b5"],
                    "en_label": (
                        "Castle queenside into White's open b-file and queen-bishop "
                        "battery"
                    ),
                    "uk_label": "Зробити довгу рокіровку під білого ферзя на b3 і слона",
                    "en_exp": (
                        "...O-O-O walks straight into Bb5 and Ne5 with a crushing "
                        "queenside attack!"
                    ),
                    "uk_exp": (
                        "...O-O-O потрапляє під нищівний тиск Bb5 та Ne5 по ферзевому "
                        "флангу!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 7,
            "fen": "r2qkb1r/ppp2ppp/1nn1p3/4Pb2/3P4/1BN5/PP2NPPP/R1BQ1RK1 b kq - 1 9",
            "rating": 1400,
            "tags": ["diagnostic_4_1", "qga_e4", "space_vs_blockade"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate who stands "
                "better, and pick Black's move."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть перевагу "
                "й оберіть хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d5", "e5", "b4", "e3"],
            "safety_ucis": ["d8d7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d8d7",
                    "refutation_uci": [],
                    "en_label": (
                        "Prepare ...O-O-O or ...Be7 with ...Qd7, fighting for the d5 "
                        "blockade square"
                    ),
                    "uk_label": (
                        "Зіграти ...Qd7, готуючи рокірування й боротьбу за блокадне поле "
                        "d5"
                    ),
                    "en_exp": (
                        "...Qd7 clears the back rank, eyes d4, and keeps Black's pieces "
                        "coordinated against e5."
                    ),
                    "uk_exp": "...Qd7 гармонійно координує фігури для контролю над полем d5.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c6b4",
                    "refutation_uci": ["a2a3"],
                    "en_label": (
                        "Jump ...Nb4 to d3 before developing the f8 bishop or safeguarding "
                        "the king"
                    ),
                    "uk_label": "Стрибнути ...Nb4 до розвитку королівського флангу",
                    "en_exp": (
                        "a3 kicks the knight or prepares Ng3 while Black lags in kingside "
                        "development."
                    ),
                    "uk_exp": (
                        "a3 відтісняє коня, доки король чорних усе ще застряг у центрі."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f7f6",
                    "refutation_uci": ["e5f6"],
                    "en_label": "Strike ...f6 while Black's king is still uncastled on e8",
                    "uk_label": "Підірвати ...f6 при нерокірованому королі на e8",
                    "en_exp": (
                        "...f6 exf6 Qxf6 Re1 rips open the e-file directly against Black's "
                        "uncastled king."
                    ),
                    "uk_exp": (
                        "...f6 exf6 розкриває вертикаль e просто проти нерокірованого "
                        "короля чорних."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 8,
            "fen": "r1bqk2r/ppp2ppp/2n5/3n4/2BP4/5N2/PP1N1PPP/R2QK2R w KQkq - 0 10",
            "rating": 1390,
            "tags": ["diagnostic_4_1", "iqp_italian", "initiative"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and select White's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["pawn_structure", "initiative"],
            "favored_side": "w",
            "key_squares": ["d5", "e1", "b3", "d4"],
            "safety_ucis": ["d1b3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1b3",
                    "refutation_uci": [],
                    "en_label": (
                        "Press immediately with Qb3! attacking the d5 blockader while "
                        "Black is still uncastled"
                    ),
                    "uk_label": (
                        "Одразу тиснути ходом Qb3!, атакуючи блокатора на d5 до "
                        "рокірування чорних"
                    ),
                    "en_exp": (
                        "Qb3 forces Black onto the defensive (Nce7) and prepares O-O + "
                        "Rfe1 with strong initiative."
                    ),
                    "uk_exp": (
                        "Qb3 змушує чорних пасивно захищати коня d5, доки білі готують O-O "
                        "і Rfe1."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4d5",
                    "refutation_uci": ["d8d5"],
                    "en_label": "Trade off the c4 bishop for the d5 knight right away",
                    "uk_label": "Одразу розміняти слона c4 на коня d5",
                    "en_exp": (
                        "Bxd5 Qxd5 helps Black centralize the queen and trade down toward "
                        "a great anti-IQP endgame."
                    ),
                    "uk_exp": (
                        "Bxd5 Qxd5 централізує чорного ферзя й спрощує гру на користь "
                        "сторони проти ІФП."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["e8g8"],
                    "en_label": "Play a slow move like a3 allowing Black to castle safely",
                    "uk_label": "Зробити повільний хід a3, даючи чорним спокійно рокіруватися",
                    "en_exp": (
                        "Slow play with an IQP lets Black consolidate the d5 blockade "
                        "effortlessly."
                    ),
                    "uk_exp": (
                        "Повільна гра з ІФП дозволяє чорним надійно зацементувати блокаду "
                        "d5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 9,
            "fen": (
                "r1bq1rk1/ppp1n1bp/3p1pp1/3Pp3/2P1P1nB/2N2N2/PP2BPPP/R2QK2R w KQ - 1 11"
            ),
            "rating": 1400,
            "tags": ["diagnostic_4_1", "kid_gligoric", "space"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate who stands "
                "better, and pick White's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть перевагу "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["c5", "d5", "g5", "f5"],
            "safety_ucis": ["f3d2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3d2",
                    "refutation_uci": [],
                    "en_label": (
                        "Challenge the g4 knight with Nd2 while clearing f3/c4 for "
                        "queenside expansion"
                    ),
                    "uk_label": (
                        "Прогнати коня g4 ходом Nd2, готуючи f3 та розширення на ферзевому "
                        "фланзі"
                    ),
                    "en_exp": (
                        "Nd2 forces Black's knight back and keeps White's dark-squared "
                        "bishop and space intact."
                    ),
                    "uk_exp": (
                        "Nd2 відтісняє коня g4 і зберігає просторову та фігурну перевагу "
                        "білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h2h3",
                    "refutation_uci": ["g4h6"],
                    "en_label": "Kick the knight with h3 weakening the g3 square prematurely",
                    "uk_label": "Прогнати коня ходом h3, послаблюючи поле g3",
                    "en_exp": (
                        "Nd2 is more constructive—it hits g4 without creating a hook on h3 "
                        "for Black's ...f5/...g5."
                    ),
                    "uk_exp": (
                        "Nd2 конструктивніше, бо не створює зачіпки h3 для королівського "
                        "штурму чорних."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["g4e5"],
                    "en_label": "Sacrifice on e5 to open the center",
                    "uk_label": "Пожертвувати на e5 для розкриття центру",
                    "en_exp": "Nxe5 Nxe5 drops a full knight cleanly.",
                    "uk_exp": "Nxe5 Nxe5 просто віддає чисту фігуру.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 10,
            "fen": "r2q1rk1/2p1bppp/p1np1n2/1p6/3PP1b1/1B2BN2/PP3PPP/RN1QR1K1 b - - 0 11",
            "rating": 1400,
            "tags": ["diagnostic_4_1", "ruy_center", "space"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose Black's best move."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c3", "d5", "e4", "c1"],
            "safety_ucis": ["c6a5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c6a5",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter White's broad center with ...Na5 and ...c5 to undermine "
                        "d4 immediately"
                    ),
                    "uk_label": (
                        "Контратакувати широкий центр білих маневром ...Na5 і ...c5 проти "
                        "d4"
                    ),
                    "en_exp": (
                        "...Na5 gains a tempo on the b3 bishop and unlocks the crucial "
                        "...c5 lever."
                    ),
                    "uk_exp": (
                        "...Na5 виграє темп проти слона b3 і відкриває необхідний підрив "
                        "...c5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g4f3",
                    "refutation_uci": ["d1f3"],
                    "en_label": (
                        "Trade ...Bxf3 handing White the bishop pair alongside their huge "
                        "center"
                    ),
                    "uk_label": (
                        "Побити ...Bxf3, віддаючи білим пару слонів на додачу до центру"
                    ),
                    "en_exp": (
                        "...Bxf3 Qxf3 leaves White with both a dream center and the bishop "
                        "pair."
                    ),
                    "uk_exp": "...Bxf3 Qxf3 дарує білим і центр, і перевагу двох слонів.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d6d5",
                    "refutation_uci": ["e4e5"],
                    "en_label": "Push ...d5 allowing e5 with a crushing kingside space bind",
                    "uk_label": "Зіграти ...d5, дозволяючи білим отримати затиск після e5",
                    "en_exp": (
                        "...d5 e5 Ne4 lets White build a massive kingside wedge and pin "
                        "pressure."
                    ),
                    "uk_exp": (
                        "...d5 e5 створює білим потужний простір на королівському фланзі."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 11,
            "fen": "r1bq1rk1/1p1nppbp/p1p2np1/2Pp4/3P4/2NBPN2/PP1B1PPP/R2Q1RK1 w - - 4 11",
            "rating": 1410,
            "tags": ["diagnostic_4_1", "slav_c5", "central_break"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and pick White's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["e5", "b6", "e4", "c5"],
            "safety_ucis": ["b2b4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b2b4",
                    "refutation_uci": [],
                    "en_label": (
                        "Expand queenside space with b4-a4 (or h3/Qc2) backing up the c5 "
                        "bind before ...e5"
                    ),
                    "uk_label": (
                        "Розширити простір ходом b4-a4, закріплюючи затиск на c5 перед "
                        "...e5"
                    ),
                    "en_exp": (
                        "b4 secures c5 and claims permanent queenside territory while "
                        "preparing Qc2/e4."
                    ),
                    "uk_exp": (
                        "b4 надійно підкріплює c5 і фіксує просторову перевагу на "
                        "ферзевому фланзі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e3e4",
                    "refutation_uci": ["d5e4"],
                    "en_label": "Push e4 immediately without supporting d4 properly",
                    "uk_label": "Штовхнути e4 одразу без належної підтримки центру",
                    "en_exp": (
                        "e4 dxe4 Nxe4 Nxe4 Bxe4 leaves White's d4 pawn soft against "
                        "...Nf6."
                    ),
                    "uk_exp": "e4 dxe4 дозволяє чорним легко активізувати фігури проти d4.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3a4",
                    "refutation_uci": ["f6e4"],
                    "en_label": (
                        "Send the knight to the rim with Na4 before securing the center"
                    ),
                    "uk_label": "Відправити коня на край дошки Na4 до зміцнення центру",
                    "en_exp": (
                        "Na4 lets Black seize the central e4 outpost immediately with "
                        "...Ne4."
                    ),
                    "uk_exp": "Na4 віддає чорним активне поле e4 після ...Ne4.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_1_6",
            "idx": 12,
            "fen": "rn1q1rk1/1p2bppp/p2pbn2/4p3/4P3/1NN1B3/PPP1BPPP/R2Q1RK1 w - - 6 10",
            "rating": 1400,
            "tags": ["diagnostic_4_1", "najdorf_be2", "d5_hole"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose White's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["control_of_key_files_squares", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["d5", "d6", "f4", "c4"],
            "safety_ucis": ["d1d2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1d2",
                    "refutation_uci": [],
                    "en_label": (
                        "Connect rooks with Qd2 (preparing Rfd1 and Nd5) to fight for the "
                        "d5 square and d6 pawn"
                    ),
                    "uk_label": (
                        "З'єднати тури ходом Qd2 (готуючи Rfd1 і Nd5) для тиску на d5 та "
                        "d6"
                    ),
                    "en_exp": (
                        "Qd2 prepares Rfd1 and a4/f4, keeping full pressure on Black's "
                        "backward d6 pawn."
                    ),
                    "uk_exp": (
                        "Qd2 готує Rfd1 і тримає під постійним тиском слабке поле d5 і "
                        "пішак d6."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c3d5",
                    "refutation_uci": ["f6d5"],
                    "en_label": (
                        "Jump Nd5 immediately allowing ...Nxd5 exd5 which closes the "
                        "d-file"
                    ),
                    "uk_label": "Стрибнути Nd5 одразу, закриваючи лінію d після ...Nxd5 exd5",
                    "en_exp": (
                        "Immediate Nd5 Nxd5 exd5 Bf5 leaves Black's d6 pawn safe and "
                        "activates the e6 bishop."
                    ),
                    "uk_exp": (
                        "Одразу Nd5 Nxd5 exd5 Bf5 знімає тиск із d6 й активізує слона "
                        "чорних."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["e5f4"],
                    "en_label": (
                        "Push f4 prematurely handing Black the e5 outpost for their pieces"
                    ),
                    "uk_label": "Передчасно зіграти f4, віддаючи чорним опорне поле e5",
                    "en_exp": (
                        "f4 exf4 Bxf4 Nc6 lets Black fight comfortably for the e5 square."
                    ),
                    "uk_exp": "f4 exf4 дає чорним чудову гру на чорних полях навколо e5.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 1,
            "fen": "2r1kb1r/pp1b1ppp/1qn1p3/3pPn2/1P1P4/P4N2/4BPPP/RNBQ1RK1 w k - 5 11",
            "rating": 1380,
            "tags": ["good_vs_bad_bishop", "french", "color_complex"],
            "en_prompt": (
                "French Advance. Black's d7 bishop is boxed in by e6-d5 while White's c1 "
                "bishop aims at c5."
            ),
            "uk_prompt": (
                "Французький захист. Чорний слон d7 запертий за e6-d5. Як білим покращити "
                "слона c1?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your c1 bishop onto an active diagonal that defends d4 and eyes "
                "Black's queenside."
            ),
            "uk_hint": (
                "Поставте слона c1 на активну діагональ із захистом d4 і тиском на фланг."
            ),
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["d7", "b2", "c5", "d4"],
            "safety_ucis": ["c1b2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c1b2",
                    "refutation_uci": [],
                    "en_label": (
                        "Fianchetto Bb2 to reinforce d4 solidly while keeping Black's d7 "
                        "bishop passive"
                    ),
                    "uk_label": (
                        "Поставити слона на Bb2, надійно захищаючи d4 і тримаючи слона d7 "
                        "пасивним"
                    ),
                    "en_exp": (
                        "Bb2 defends d4, eyes the long diagonal, and prepares Nbd2-b3-c5."
                    ),
                    "uk_exp": (
                        "Bb2 захищає d4, контролює діагональ і готує маневр коня на c5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c1e3",
                    "refutation_uci": ["f5e3"],
                    "en_label": "Put the bishop on e3 allowing Black's knight to chop it off",
                    "uk_label": "Поставити слона на e3 просто під розмін конем ...Nxe3",
                    "en_exp": (
                        "Be3 Nxe3 fxe3 ruins White's pawn structure and gives Black easy "
                        "counterplay."
                    ),
                    "uk_exp": (
                        "Be3 Nxe3 fxe3 псує пішакову структуру білих без жодної вигоди."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b1c3",
                    "refutation_uci": ["c6d4"],
                    "en_label": "Develop Nc3 leaving the d4 pawn underdefended",
                    "uk_label": "Вивести Nc3, залишаючи пішак d4 без достатнього захисту",
                    "en_exp": "Nc3 Ncxd4 Nxd4 Qxd4 wins a clean central pawn for Black!",
                    "uk_exp": "Nc3 Ncxd4 Nxd4 Qxd4 втрачає центрального пішака d4!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 2,
            "fen": "r1bq1rk1/pp1n2pp/2pbp3/3p1p2/2PPn3/1PNBPN2/PB3PPP/R2Q1RK1 w - - 3 10",
            "rating": 1390,
            "tags": ["stonewall_dutch", "bad_bishop", "color_complex"],
            "en_prompt": (
                "Stonewall structure! Black's c8 bishop is locked behind f5-e6-d5-c6. Pick "
                "White's strategic plan."
            ),
            "uk_prompt": (
                "Кам'яна стіна! Чорний слон c8 замурований за пішаками f5-e6-d5-c6. "
                "Оберіть план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Trade off Black's GOOD dark-squared bishop (d6) so Black is stuck with "
                "the bad c8 bishop!"
            ),
            "uk_hint": (
                "Розміняйте ХОРОШОГО чорнопольного слона чорних (d6), залишивши їм "
                "поганого c8!"
            ),
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["a3", "c8", "e5", "e4"],
            "safety_ucis": ["d1c1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1c1",
                    "refutation_uci": [],
                    "en_label": (
                        "Prepare Ba3 (via Qc1 or a4) to trade off Black's good d6 bishop, "
                        "leaving the bad c8 bishop"
                    ),
                    "uk_label": (
                        "Підготувати Ba3 (ходом Qc1), щоб розміняти хорошого слона d6 на "
                        "користь білих"
                    ),
                    "en_exp": (
                        "Trading dark-squared bishops via Qc1-Ba3 leaves Black saddled "
                        "with a crippled c8 bishop."
                    ),
                    "uk_exp": (
                        "Розмін чорнопольних слонів через Qc1-Ba3 залишає чорних із "
                        "заблокованим слоном c8."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d3e4",
                    "refutation_uci": ["f5e4"],
                    "en_label": "Trade White's good d3 bishop for Black's e4 knight",
                    "uk_label": "Віддати свого хорошого слона d3 за коня e4",
                    "en_exp": (
                        "Bxe4 fxe4 opens the f-file for Black's rook and gives Black a "
                        "vicious kingside attack."
                    ),
                    "uk_exp": (
                        "Bxe4 fxe4 відкриває чорним вертикаль f для потужної атаки на "
                        "короля."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c4d5",
                    "refutation_uci": ["e6d5"],
                    "en_label": "Capture cxd5 exd5 unlocking Black's trapped c8 bishop",
                    "uk_label": "Побити cxd5 exd5, випускаючи замурованого слона c8 на волю",
                    "en_exp": (
                        "cxd5 exd5 immediately frees Black's bad c8 bishop along the c8-h3 "
                        "diagonal!"
                    ),
                    "uk_exp": (
                        "cxd5 exd5 миттєво оживляє поганого слона c8 по діагоналі c8-h3!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 3,
            "fen": "r1bq1rk1/3nbppp/1pp1pn2/p1Pp4/1P1P1B2/P1NBPN2/5PPP/R2QK2R b KQ - 0 10",
            "rating": 1390,
            "tags": ["good_vs_bad_bishop", "qgd", "trading_bad_bishop"],
            "en_prompt": (
                "QGD closed queenside. Black's c8 bishop is bad behind e6-d5-c6. Find "
                "Black's freeing plan!"
            ),
            "uk_prompt": (
                "Ферзевий гамбіт. Слон чорних c8 поганий за e6-d5-c6. Знайдіть "
                "звільнювальний план чорних!"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Use the a6 square to swap off your bad light-squared bishop for White's "
                "strong d3 bishop!"
            ),
            "uk_hint": (
                "Використайте поле a6, щоб розміняти свого поганого слона на сильного "
                "білого слона d3!"
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["a6", "d3", "c8", "c5"],
            "safety_ucis": ["c8a6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c8a6",
                    "refutation_uci": [],
                    "en_label": (
                        "Play ...Ba6! immediately trading Black's bad c8 bishop for "
                        "White's prized d3 bishop"
                    ),
                    "uk_label": (
                        "Зіграти ...Ba6!, одразу міняючи поганого слона c8 на сильного "
                        "слона d3"
                    ),
                    "en_exp": (
                        "...Ba6 solves Black's #1 strategic problem and relieves White's "
                        "kingside attacking potential."
                    ),
                    "uk_exp": (
                        "...Ba6 вирішує головну проблему чорних і усуває найнебезпечнішу "
                        "фігуру білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c8b7",
                    "refutation_uci": ["e1g1"],
                    "en_label": (
                        "Park the bishop passively on ...Bb7 staring into its own c6/d5 "
                        "pawns"
                    ),
                    "uk_label": "Поставити слона пасивно на ...Bb7, упираючись у власні пішаки",
                    "en_exp": (
                        "On b7 the bishop stays entombed while White keeps the monster d3 "
                        "bishop."
                    ),
                    "uk_exp": (
                        "На b7 слон залишається замурованим, а білі зберігають сильного "
                        "слона d3."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a5b4",
                    "refutation_uci": ["a3b4"],
                    "en_label": "Trade ...axb4 opening the a-file straight into White's rook",
                    "uk_label": "Побити ...axb4, віддаючи білій турі відкриту лінію a",
                    "en_exp": (
                        "Opening the a-file without trading bishops first lets White "
                        "dominate the queenside."
                    ),
                    "uk_exp": (
                        "Розкриття лінії a без розміну слонів дає білим вільний контроль "
                        "ферзевого флангу."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 4,
            "fen": "r3kbnr/pp3ppp/1q2p3/n2pPb2/2pP4/P1P2N2/1P1NBPPP/R1BQ1RK1 w kq - 2 10",
            "rating": 1400,
            "tags": ["caro_kann_good_bishop", "color_complex", "space"],
            "en_prompt": (
                "Caro-Kann Advance. Unlike the French, Black's light bishop is OUTSIDE on "
                "f5! Pick White's plan."
            ),
            "uk_prompt": (
                "Каро-Канн. На відміну від французького, білопольний слон чорних уже на "
                "f5! Оберіть план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Watch the b3 hole and fight to activate your pieces or challenge Black's "
                "f5 bishop."
            ),
            "uk_hint": "Захистіть поле b3 та підготуйте перегрупування коня на f1-g3 або Nh4.",
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "equal",
            "key_squares": ["f5", "b3", "c4", "e2"],
            "safety_ucis": ["f3h4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3h4",
                    "refutation_uci": [],
                    "en_label": (
                        "Hunt down Black's good light-squared bishop with Nh4! (forcing "
                        "...Bg6 or Nxg6)"
                    ),
                    "uk_label": (
                        "Полювати на хорошого слона чорних ходом Nh4!, позбавляючи їх "
                        "головного козиря"
                    ),
                    "en_exp": (
                        "Nh4 immediately challenges Black's prized f5 bishop and opens "
                        "f4-f5 counterplay."
                    ),
                    "uk_exp": (
                        "Nh4 одразу атакує найкращу фігуру чорних і відкриває шлях пішаку "
                        "f."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b2b4",
                    "refutation_uci": ["c4b3"],
                    "en_label": "Push b4 forgetting en passant ...cxb3",
                    "uk_label": "Штовхнути b4, забувши про взяття на проході ...cxb3",
                    "en_exp": (
                        "b4 cxb3 leaves Black with a monster passed b3 pawn right in "
                        "White's camp!"
                    ),
                    "uk_exp": "b4 cxb3 створює чорним небезпечного прохідного пішака на b3!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f1e1",
                    "refutation_uci": ["a5b3"],
                    "en_label": "Play slowly with Re1 ignoring Black's ...Nb3 invasion",
                    "uk_label": "Зробити повільний хід Re1, впускаючи вторгнення ...Nb3",
                    "en_exp": (
                        "Slow moves let Black clamp down on b3 and keep the strong f5 "
                        "bishop untouched."
                    ),
                    "uk_exp": (
                        "Повільна гра дозволяє чорним закріпитися на b3 й зберегти "
                        "сильного слона f5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 5,
            "fen": "r1b1qrk1/1pp2pb1/n2p1npp/p2Pp3/2P1P2B/2N5/PP1NBPPP/R2QK2R w KQ - 4 11",
            "rating": 1410,
            "tags": ["kid_bad_bishop", "good_vs_bad_bishop", "space"],
            "en_prompt": (
                "KID Petrosian/Locked center. Black's g7 bishop is currently blocked by "
                "e5-d6. White to maintain the bind."
            ),
            "uk_prompt": (
                "Староіндійський закритий центр. Слон чорних g7 заблокований пішаками "
                "e5-d6. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Castle safely and keep the center locked so Black's g7 bishop remains a "
                "tall pawn."
            ),
            "uk_hint": (
                "Рокіруйтеся й тримайте центр закритим, щоб слон g7 залишався «великим "
                "пішаком»."
            ),
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["g7", "e5", "d6", "c5"],
            "safety_ucis": ["e1g1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e1g1",
                    "refutation_uci": [],
                    "en_label": (
                        "Castle O-O and prepare b3/a3/Rb1 keeping Black's g7 bishop "
                        "entombed behind e5"
                    ),
                    "uk_label": (
                        "Рокіруватися O-O й готувати гру на ферзевому фланзі, тримаючи "
                        "слона g7 запертим"
                    ),
                    "en_exp": (
                        "O-O safeguards the king so White can roll queenside play while g7 "
                        "stays passive."
                    ),
                    "uk_exp": (
                        "O-O убезпечує короля і готує гру на ферзевому фланзі при "
                        "пасивному слоні g7."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["e5f4"],
                    "en_label": (
                        "Open the long diagonal with f4 letting Black's g7 bishop roar to "
                        "life"
                    ),
                    "uk_label": "Відкрити діагональ ходом f4, пробуджуючи слона g7",
                    "en_exp": (
                        "f4 exf4 unleashes the g7 monster and hands Black the dream e5 "
                        "outpost!"
                    ),
                    "uk_exp": "f4 exf4 оживляє слона g7 і дарує чорним ідеальний форпост e5!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3b5",
                    "refutation_uci": ["c8d7"],
                    "en_label": "Jump Nb5 prematurely before castling",
                    "uk_label": "Передчасно стрибнути Nb5 до рокірування",
                    "en_exp": "Castle first—Nb5 is easily met by ...Bd7 and ...Nh7/...f5.",
                    "uk_exp": "Спершу рокірування — ранній Nb5 не створює реальних загроз.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 6,
            "fen": "r1b1kb1r/pp3ppp/3qpn2/8/2BN4/8/PPP2PPP/R1BQ1RK1 b kq - 0 10",
            "rating": 1400,
            "tags": ["french_tarrasch_iqp", "bishop_activity", "development"],
            "en_prompt": (
                "French Tarrasch open board. White's bishops have crisp open diagonals "
                "while Black's c8 bishop lags."
            ),
            "uk_prompt": (
                "Відкритий французький Тарраш. Слони білих активні, а чорний c8 відстає. "
                "Хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Stop Nb5 threats and prepare to develop your queenside without "
                "surrendering dark squares."
            ),
            "uk_hint": "Зупиніть загрозу Nb5 і підготуйте вихід фігур ферзевого флангу.",
            "imbalances": ["superior_minor_piece", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["c4", "e3", "a6", "d6"],
            "safety_ucis": ["a7a6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a7a6",
                    "refutation_uci": [],
                    "en_label": (
                        "Prevent Nb5 with ...a6 and prepare ...Qc7/...Bd7/...Be7 to "
                        "untangle safely"
                    ),
                    "uk_label": (
                        "Зупинити Nb5 ходом ...a6 і підготувати ...Qc7 та ...Be7 для "
                        "гармонійного виходу"
                    ),
                    "en_exp": (
                        "...a6 denies White's knight the b5 square and gives Black's queen "
                        "a safe retreat on c7."
                    ),
                    "uk_exp": (
                        "...a6 забирає у білого коня поле b5 і дозволяє спокійно вивести "
                        "слонів."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c8d7",
                    "refutation_uci": ["d4b5"],
                    "en_label": "Develop ...Bd7 immediately allowing Nb5 hitting queen and c7",
                    "uk_label": "Одразу вийти ...Bd7 під неприємний стрибок Nb5",
                    "en_exp": "...Bd7 Nb5! Qc6 Be2 leaves Black tangled on the queenside.",
                    "uk_exp": "...Bd7 Nb5! створює неприємні загрози ферзю й полю c7.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f8e7",
                    "refutation_uci": ["d4b5"],
                    "en_label": "Develop ...Be7 leaving b5 unguarded against White's knight",
                    "uk_label": "Зіграти ...Be7, залишаючи поле b5 без нагляду",
                    "en_exp": "...Be7 Nb5! Qc5 Qe2 keeps Black's queenside under heavy fire.",
                    "uk_exp": "...Be7 Nb5! одразу атакує ферзя з темпом.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 7,
            "fen": "r2q1rk1/pp1n1ppp/2p1pn2/3p4/1bPP4/2NQPN2/PP1B1PPP/R4RK1 w - - 5 10",
            "rating": 1390,
            "tags": ["slav_good_bishop", "bishop_activity", "central_break"],
            "en_prompt": (
                "Slav Defense. Black successfully traded off their light-squared bishop on "
                "d3. White to plan."
            ),
            "uk_prompt": (
                "Слов'янська. Чорні вдало розміняли свого білопольного слона на d3. "
                "Оберіть план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Now White's remaining c1/d2 bishop wants open diagonals—prepare e4 "
                "cleanly!"
            ),
            "uk_hint": (
                "Слону d2 потрібні відкриті діагоналі — підготуйте центральний прорив e4!"
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "equal",
            "key_squares": ["e4", "d5", "c1", "b4"],
            "safety_ucis": ["f1e1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1e1",
                    "refutation_uci": [],
                    "en_label": (
                        "Prepare e4 with Rfe1 (or a3/Rad1) to open the center for White's "
                        "d2 bishop"
                    ),
                    "uk_label": (
                        "Підготувати прорив e4 ходом Rfe1, відкриваючи лінії для слона d2"
                    ),
                    "en_exp": (
                        "Rfe1 backs up the e4 push so White's bishop gets full scope "
                        "across the board."
                    ),
                    "uk_exp": "Rfe1 підкріплює e4, звільняючи слона d2 і захоплюючи простір.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4c5",
                    "refutation_uci": ["b4a5"],
                    "en_label": "Lock the queenside with c5 blunting White's own bishop",
                    "uk_label": "Закрити фланг ходом c5, погіршуючи власного слона",
                    "en_exp": (
                        "c5 releases pressure on d5 and lets Black prepare ...e5 or ...Bc7 "
                        "freely."
                    ),
                    "uk_exp": "c5 знімає тиск на d5 і дозволяє чорним легко провести ...e5.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3d5",
                    "refutation_uci": ["f6d5"],
                    "en_label": "Trade on d5 prematurely losing a piece on d2",
                    "uk_label": "Передчасно побити на d5, забувши про зв'язку",
                    "en_exp": (
                        "Nxd5 Nxd5 leaves White's bishop on d2 under attack or trades away "
                        "White's active knight."
                    ),
                    "uk_exp": (
                        "Nxd5 Nxd5 спрощує гру на користь чорних і втрачає центральний "
                        "тиск."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 8,
            "fen": "r1bq1rk1/p2pppbp/2p3pn/8/3PP3/5N2/PP3PPP/RNBQR1K1 b - - 0 9",
            "rating": 1410,
            "tags": ["rossolimo", "good_vs_bad_bishop", "pawn_center"],
            "en_prompt": (
                "Rossolimo Sicilian. White gave up the b5 bishop for doubled c-pawns and a "
                "broad center."
            ),
            "uk_prompt": (
                "Россолімо. Білі віддали слона на c6 за здвоєні пішаки та центр. Оберіть "
                "хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Strike White's broad center with ...d5 before White restricts both of "
                "Black's bishops."
            ),
            "uk_hint": "Підірвіть центр білих ходом ...d5, щоб оживити своїх слонів.",
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["d5", "e5", "g7", "c6"],
            "safety_ucis": ["d7d5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d7d5",
                    "refutation_uci": [],
                    "en_label": (
                        "Strike the center with ...d5! opening diagonals for Black's "
                        "bishop pair"
                    ),
                    "uk_label": (
                        "Вдарити по центру ходом ...d5!, розкриваючи діагоналі для двох "
                        "слонів"
                    ),
                    "en_exp": (
                        "...d5 immediately challenges White's center and activates both c8 "
                        "and g7 bishops."
                    ),
                    "uk_exp": (
                        "...d5 підриває центр білих і відкриває гру для пари слонів "
                        "чорних."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d7d6",
                    "refutation_uci": ["b1c3"],
                    "en_label": (
                        "Play passively with ...d6 allowing White to consolidate d4-e4 "
                        "comfortably"
                    ),
                    "uk_label": "Пасивно зіграти ...d6, дозволяючи білим закріпити центр d4-e4",
                    "en_exp": (
                        "Slow ...d6 lets White build Nc3, h3, and Bf4 with an unchallenged "
                        "central bind."
                    ),
                    "uk_exp": (
                        "Повільне ...d6 дає білим комфортний контроль над центром без "
                        "контргри."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f7f5",
                    "refutation_uci": ["e4e5"],
                    "en_label": "Push ...f5 letting White lock the g7 bishop behind e5",
                    "uk_label": (
                        "Штовхнути ...f5, дозволяючи білим замурувати слона g7 ходом e5"
                    ),
                    "en_exp": (
                        "...f5 e5! turns Black's g7 bishop into a spectator while "
                        "weakening e6."
                    ),
                    "uk_exp": (
                        "...f5 e5! вимикає слона g7 із гри й створює слабкості на "
                        "королівському фланзі."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 9,
            "fen": "rn1q1rk1/pb2bppp/1pp1pn2/3p4/2PP1B2/5NP1/PPQ1PPBP/RN3RK1 w - - 2 10",
            "rating": 1410,
            "tags": ["closed_catalan", "good_vs_bad_bishop", "bishop_scope"],
            "en_prompt": (
                "Closed Catalan. Black's b7 bishop is currently blunted by d5-c6 while "
                "White's g2 bishop gleams."
            ),
            "uk_prompt": (
                "Закритий Каталон. Слон чорних b7 упирається в c6-d5, а білий g2 домінує. "
                "Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop the b1 knight and connect rooks so your bishops outshine Black's "
                "blocked b7 bishop."
            ),
            "uk_hint": (
                "Виведіть ферзевого коня та з'єднайте тури, зберігаючи перевагу слонів."
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["c4", "e4", "g2", "b7"],
            "safety_ucis": ["b1d2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b1d2",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop Nbd2 (supporting e4 and Rac1) keeping Black's b7 bishop "
                        "restricted behind c6"
                    ),
                    "uk_label": (
                        "Розвинути Nbd2 (підтримуючи e4 і Rac1), тримаючи слона b7 "
                        "заблокованим"
                    ),
                    "en_exp": (
                        "Nbd2 keeps the c-file open for Rac1 and prepares e4 when the "
                        "timing is right."
                    ),
                    "uk_exp": "Nbd2 не перекриває вертикаль c і готує підрив e4.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4d5",
                    "refutation_uci": ["c6d5"],
                    "en_label": (
                        "Trade cxd5 cxd5 freeing Black's b7 bishop and handing them the "
                        "c-file"
                    ),
                    "uk_label": "Побити cxd5 cxd5, відкриваючи лінію c чорним",
                    "en_exp": (
                        "cxd5 cxd5 relieves all pressure on Black's queenside and "
                        "equalizes immediately."
                    ),
                    "uk_exp": (
                        "cxd5 cxd5 знімає тиск на ферзевий фланг чорних і полегшує їм "
                        "розвиток."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["f6d7"],
                    "en_label": "Jump Ne5 before developing the queenside knight and rooks",
                    "uk_label": "Стрибнути Ne5 ще до розвитку ферзевого флангу",
                    "en_exp": "Complete mobilization with Nbd2 first so Ne5 has real backup.",
                    "uk_exp": (
                        "Спершу завершіть розвиток ходом Nbd2, щоб центральні маневри мали "
                        "підтримку."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 10,
            "fen": "r2q1rk1/3bbppp/p2p1n2/npp1p3/P3P3/2PP1N2/1PB2PPP/RNBQR1K1 w - - 0 12",
            "rating": 1410,
            "tags": ["ruy_d3", "bishop_activation", "pawn_structure"],
            "en_prompt": (
                "Ruy Lopez d3. White preserved the prized light-squared bishop on c2. Pick "
                "White's constructive plan."
            ),
            "uk_prompt": (
                "Іспанська з d3. Білі зберегли цінного слона на c2. Оберіть конструктивний "
                "план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop Nbd2-f1 and prepare d4 so your c2 bishop springs to life across "
                "the b1-h7 diagonal."
            ),
            "uk_hint": (
                "Розвиньте Nbd2-f1 і підготуйте d4, щоб активізувати слона c2 по діагоналі "
                "b1-h7."
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "equal",
            "key_squares": ["c2", "d4", "a5", "b5"],
            "safety_ucis": ["b1d2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b1d2",
                    "refutation_uci": [],
                    "en_label": (
                        "Maneuver Nbd2-f1-g3 (and prepare d4) to unleash both bishops on "
                        "the kingside"
                    ),
                    "uk_label": (
                        "Провести Nbd2-f1-g3 і підготувати d4 для розкриття обох слонів"
                    ),
                    "en_exp": (
                        "Nbd2 completes development and prepares Nf1-g3/e3 and d4 cleanly."
                    ),
                    "uk_exp": (
                        "Nbd2 завершує розвиток і готує класичне переведення коня на "
                        "королівський фланг."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a4b5",
                    "refutation_uci": ["a6b5"],
                    "en_label": "Trade axb5 handing Black an open a-file without compensation",
                    "uk_label": "Побити axb5, віддаючи чорним відкриту вертикаль a",
                    "en_exp": "Premature axb5 axb5 lets Black's a8 rook activate for free.",
                    "uk_exp": "Передчасне axb5 axb5 безкоштовно активізує чорну туру a8.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b2b4",
                    "refutation_uci": ["c5b4"],
                    "en_label": (
                        "Push b4 weakening the c3 pawn and handing Black open queenside "
                        "lines"
                    ),
                    "uk_label": "Штовхнути b4, послаблюючи c3 і відкриваючи фланг чорним",
                    "en_exp": (
                        "b4 cxb4 cxb4 Nc6 attacks b4 immediately and gives Black free "
                        "counterplay."
                    ),
                    "uk_exp": (
                        "b4 cxb4 cxb4 Nc6 одразу атакує b4 та віддає чорним активну гру."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 11,
            "fen": "rn1q1rk1/pp1bb1pp/2p1p3/3p1p2/2PPnB2/2NBPN2/PPQ2PPP/R4RK1 w - - 7 10",
            "rating": 1420,
            "tags": ["stonewall_be7", "good_vs_bad_bishop", "e5_outpost"],
            "en_prompt": (
                "Stonewall vs Bf4. Notice White's light-squared bishop stands OUTSIDE the "
                "pawn chain while Black's d7 bishop is trapped."
            ),
            "uk_prompt": (
                "Кам'яна стіна проти Bf4. Білий слон f4 поза ланцюгом, а чорний d7 "
                "запертий. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Seize the permanent e5 hole left by ...f5 and keep Black's d7 bishop "
                "useless."
            ),
            "uk_hint": (
                "Використайте вічну дірку e5 після ...f5 і тримайте слона d7 без роботи."
            ),
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["e5", "e4", "d7", "c1"],
            "safety_ucis": ["f3e5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3e5",
                    "refutation_uci": [],
                    "en_label": (
                        "Occupy the permanent e5 outpost with Ne5! dominating the board "
                        "against Black's bad bishop"
                    ),
                    "uk_label": (
                        "Зайняти вічний форпост Ne5!, домінуючи проти поганого слона "
                        "чорних"
                    ),
                    "en_exp": (
                        "Ne5 anchors a monster knight on e5 supported by f4/d4 while "
                        "Black's d7 bishop sleeps."
                    ),
                    "uk_exp": (
                        "Ne5 закріплює могутнього коня на e5, доки слон чорних d7 "
                        "залишається пасивним."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d3e4",
                    "refutation_uci": ["f5e4"],
                    "en_label": "Trade White's good d3 bishop on e4 opening Black's f-file",
                    "uk_label": "Розміняти хорошого слона d3 на e4, відкриваючи чорним лінію f",
                    "en_exp": (
                        "Bxe4 fxe4 repairs Black's center and gives them a strong kingside "
                        "attack."
                    ),
                    "uk_exp": "Bxe4 fxe4 віддає чорним відкриту вертикаль f і сильну атаку.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c4d5",
                    "refutation_uci": ["e6d5"],
                    "en_label": "Open the c8-h3 diagonal for Black's bad bishop via cxd5",
                    "uk_label": "Відкрити діагональ для поганого слона чорних ходом cxd5",
                    "en_exp": "cxd5 exd5 immediately frees Black's bad d7 bishop!",
                    "uk_exp": "cxd5 exd5 миттєво звільняє поганого слона d7!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_1",
            "idx": 12,
            "fen": "r2q1rk1/pp1nbppp/3pbn2/4p3/2P1P3/1NN1BP2/PP4PP/R2QKB1R w KQ - 5 10",
            "rating": 1420,
            "tags": ["maroczy_e5", "good_vs_bad_bishop", "d5_outpost"],
            "en_prompt": (
                "Boleslavsky/Maróczy structure. Black's e7 bishop hits its own d6 pawn; "
                "White controls d5."
            ),
            "uk_prompt": (
                "Структура Болеславського. Чорний слон e7 обмежений пішаком d6; білі "
                "тримають d5. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop calmly and lock down the d5 outpost without trading pieces "
                "needlessly."
            ),
            "uk_hint": (
                "Розвивайтеся спокійно, закріплюючи контроль над d5 і зберігаючи кращого "
                "слона."
            ),
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d5", "d6", "e7", "c4"],
            "safety_ucis": ["f1e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop Be2 and O-O, preparing Qd2 and Nd5 to dominate the light "
                        "squares"
                    ),
                    "uk_label": (
                        "Розвинути Be2 та O-O, готуючи Qd2 і Nd5 для панування на білих "
                        "полях"
                    ),
                    "en_exp": (
                        "Be2 prepares O-O and keeps total control over d5 while Black's e7 "
                        "bishop stays passive."
                    ),
                    "uk_exp": "Be2 готує рокірування та повний контроль над полем d5.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4c5",
                    "refutation_uci": ["d6c5"],
                    "en_label": "Give away the d5 clamp by pushing c5",
                    "uk_label": "Зруйнувати затиск d5 ходом c5",
                    "en_exp": (
                        "c5 dxc5 liberates Black's e7 bishop and solves Black's d6 "
                        "weakness!"
                    ),
                    "uk_exp": "c5 dxc5 визволяє слона e7 і прибирає відсталість пішака d6!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3d5",
                    "refutation_uci": ["e6d5"],
                    "en_label": (
                        "Jump Nd5 before castling allowing ...Bxd5 cxd5 when Black gets "
                        "...f5"
                    ),
                    "uk_label": "Стрибнути Nd5 до рокірування, даючи чорним ...Bxd5 і ...f5",
                    "en_exp": (
                        "Complete development with Be2-O-O first so you can recapture on "
                        "d5 with pieces."
                    ),
                    "uk_exp": (
                        "Спершу завершіть розвиток Be2-O-O, щоб тримати максимальний тиск "
                        "на d5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_2",
            "idx": 1,
            "fen": "r1bqk2r/5ppp/p1np1b2/1p1Np3/4P3/N7/PPP2PPP/R2QKB1R w KQkq - 0 11",
            "rating": 1400,
            "tags": ["knight_outpost", "sveshnikov", "anchor_square"],
            "en_prompt": (
                "Sveshnikov dream outpost! White planted a monster knight on d5. How "
                "should White anchor it?"
            ),
            "uk_prompt": (
                "Ідеальний форпост у Свєшнікові! Білий кінь закріпився на d5. Як білим "
                "підтримати його?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Use c2-c3 to solidify d5 AND give the offside a3 knight a pathway to "
                "c2-e3."
            ),
            "uk_hint": "Ходом c3 зміцніть форпост d5 та відкрийте коню a3 маршрут на c2-e3.",
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d5", "c2", "b4", "a3"],
            "safety_ucis": ["c2c3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c2c3",
                    "refutation_uci": [],
                    "en_label": (
                        "Play c3! shutting down ...b4, reinforcing d5, and opening "
                        "a3-c2-e3 for the second knight"
                    ),
                    "uk_label": (
                        "Зіграти c3!, зупиняючи ...b4 і відкриваючи другому коню маршрут "
                        "a3-c2-e3"
                    ),
                    "en_exp": (
                        "c3 secures the d5 anchor forever and brings the sidelined a3 "
                        "knight back into the game."
                    ),
                    "uk_exp": (
                        "c3 цементує форпост d5 і повертає коня a3 у боротьбу через c2."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d5f6",
                    "refutation_uci": ["d8f6"],
                    "en_label": (
                        "Trade off your glorious d5 outpost knight for Black's f6 bishop"
                    ),
                    "uk_label": "Розміняти свого могутнього коня d5 на слона f6",
                    "en_exp": (
                        "Nxf6+ Qxf6 gives up your #1 asset and leaves Black's queen active "
                        "with zero weaknesses."
                    ),
                    "uk_exp": (
                        "Nxf6+ Qxf6 віддає головний козир білих і активує чорного ферзя."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f1e2",
                    "refutation_uci": ["e8g8"],
                    "en_label": (
                        "Develop Be2 leaving the a3 knight stranded and allowing ...Bg5"
                    ),
                    "uk_label": "Зіграти Be2, залишаючи коня a3 поза грою",
                    "en_exp": (
                        "c3 immediately unlocks Nc2 before Black organizes counterplay on "
                        "the queenside."
                    ),
                    "uk_exp": "Негайне c3 точніше, бо одразу вмикає в гру коня a3.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_2",
            "idx": 2,
            "fen": "r1bq1rk1/pp1nbppp/2p1p3/3n4/2BP4/2N1PNB1/PP3PPP/2RQK2R b K - 2 10",
            "rating": 1400,
            "tags": ["knight_outpost", "qgd", "central_anchor"],
            "en_prompt": (
                "QGD. Black planted a knight on d5; White's pieces aim at e4 and e5. "
                "Choose Black's best follow-up."
            ),
            "uk_prompt": (
                "Ферзевий гамбіт. Чорні поставили коня на d5; білі готують e4. Оберіть "
                "продовження чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Before White plays e4 kicking d5, trade or secure counterplay against "
                "White's center."
            ),
            "uk_hint": (
                "Доки білі не відтіснили коня ходом e4, зміцніть позицію або зменште тиск."
            ),
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["e5", "d5", "e4", "c4"],
            "safety_ucis": ["d5c3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d5c3",
                    "refutation_uci": [],
                    "en_label": (
                        "Trade ...Nxc3 bxc3 and strike with ...c5 to fight for central "
                        "squares"
                    ),
                    "uk_label": (
                        "Побити ...Nxc3 bxc3 і підготувати контрудар ...c5 проти центру "
                        "білих"
                    ),
                    "en_exp": (
                        "...Nxc3 avoids being pushed back by e4 and opens the door for the "
                        "liberating ...c5 break."
                    ),
                    "uk_exp": (
                        "...Nxc3 запобігає втраті темпу після e4 і готує звільнювальний "
                        "підрив ...c5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["c3d5"],
                    "en_label": "Play ...b6 leaving the d5 knight and c6 pawn tactically loose",
                    "uk_label": "Зіграти ...b6, залишаючи коня d5 і пішака c6 вразливими",
                    "en_exp": (
                        "...b6 Nxd5 exd5 Bd3 leaves c6 under fierce attack on the c-file!"
                    ),
                    "uk_exp": (
                        "...b6 Nxd5 exd5 залишає пішак c6 під сильним тиском по вертикалі "
                        "c!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a7a6",
                    "refutation_uci": ["e1g1"],
                    "en_label": "Play a slow ...a6 allowing White to castle and crush with e4",
                    "uk_label": "Повільно зіграти ...a6, даючи білим підготувати потужне e4",
                    "en_exp": (
                        "Passive wing moves hand White a huge unchallenged center after "
                        "O-O and e4."
                    ),
                    "uk_exp": (
                        "Повільна гра дозволяє білим безперешкодно захопити центр ходом "
                        "e4."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_2",
            "idx": 3,
            "fen": "r1bq1rk1/pp2npbp/3pp1p1/2p5/3nPP2/2NPBNP1/PPP3BP/R2Q1RK1 w - - 6 10",
            "rating": 1410,
            "tags": ["closed_sicilian", "knight_outpost", "d4_anchor"],
            "en_prompt": (
                "Closed Sicilian. Black jumped into the d4 outpost! Decide how White "
                "should handle the intruder."
            ),
            "uk_prompt": (
                "Закритий сицилійський. Чорні стрибнули на форпост d4! Як білим реагувати?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Should White leave Black's monster on d4 or challenge it cleanly before "
                "advancing kingside?"
            ),
            "uk_hint": "Залишити коня на d4 чи вибити його перед королівською грою?",
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["d4", "f5", "e3", "b5"],
            "safety_ucis": ["a1b1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a1b1",
                    "refutation_uci": [],
                    "en_label": (
                        "Defend b2 with Rb1 (or Qd2/Bf2) preparing Nxd4 or Ne2 to "
                        "challenge d4 cleanly"
                    ),
                    "uk_label": (
                        "Захистити b2 ходом Rb1 (готуючи Ne2 або Qd2), щоб вибити коня з "
                        "d4"
                    ),
                    "en_exp": (
                        "Rb1 stops ...Qb6/...Nxf3 tricks and prepares Ne2 or Bf2 to "
                        "undermine d4."
                    ),
                    "uk_exp": "Rb1 нейтралізує тиск на b2 і готує Ne2 для усунення коня d4.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e3d4",
                    "refutation_uci": ["c5d4"],
                    "en_label": "Give up the dark-squared bishop immediately via Bxd4 cxd4",
                    "uk_label": "Одразу віддати чорнопольного слона ходом Bxd4 cxd4",
                    "en_exp": (
                        "Bxd4 cxd4 kicks the c3 knight and opens the c-file straight into "
                        "White's queenside."
                    ),
                    "uk_exp": "Bxd4 cxd4 відтісняє коня c3 і відкриває чорним вертикаль c.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f4f5",
                    "refutation_uci": ["e6f5"],
                    "en_label": "Push f5 immediately neglecting the central knight on d4",
                    "uk_label": "Штовхнути f5 одразу, ігноруючи центрального коня на d4",
                    "en_exp": (
                        "Premature f5 lets Black counterattack ...exf5 or ...Nxf3+ winning "
                        "material."
                    ),
                    "uk_exp": (
                        "Передчасне f5 наражається на контрудар у центрі з втратою "
                        "пішаків."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_2",
            "idx": 4,
            "fen": "r1b2rk1/pp1nqppp/2p5/4p3/2BP4/2R1PN2/PP3PPP/3Q1RK1 w - - 0 13",
            "rating": 1410,
            "tags": ["qgd_pillsbury", "knight_outpost", "central_control"],
            "en_prompt": (
                "QGD Capablanca freeing maneuver. Black played ...e5; White's rook sits "
                "active on c3. White to move."
            ),
            "uk_prompt": (
                "Ферзевий гамбіт. Чорні провели ...e5; біла тура активна на c3. Оберіть "
                "точний хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Keep pressure on the center and prepare Bb3/Qc2 so Black cannot equalize "
                "cleanly."
            ),
            "uk_hint": (
                "Збережіть напругу по центру й активність фігур проти ослабленого "
                "королівського флангу."
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["e5", "e4", "c3", "d6"],
            "safety_ucis": ["c4b3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c4b3",
                    "refutation_uci": [],
                    "en_label": (
                        "Preserve the active light-squared bishop with Bb3 (avoiding ...e4 "
                        "forks) and keep central pressure"
                    ),
                    "uk_label": (
                        "Зберегти активного слона ходом Bb3 (уникаючи вилки ...e4) із "
                        "тиском у центрі"
                    ),
                    "en_exp": (
                        "Bb3 avoids ...e4/dxc4 tactics and aims straight at f7 while "
                        "preparing Re1/Qc2."
                    ),
                    "uk_exp": "Bb3 виходить з-під ...e4 та зберігає сильну діагональ на f7.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4e5",
                    "refutation_uci": ["d7e5"],
                    "en_label": (
                        "Trade dxe5 immediately giving Black's knight a free e5 outpost"
                    ),
                    "uk_label": "Одразу побити dxe5, даруючи чорному коню форпост e5",
                    "en_exp": (
                        "dxe5 Nxe5 hands Black effortless equality and an active knight on "
                        "e5."
                    ),
                    "uk_exp": "dxe5 Nxe5 дає чорним комфортний форпост і повне зрівняння.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3e5",
                    "refutation_uci": ["d7e5"],
                    "en_label": (
                        "Capture Nxe5 letting Black liquidate into an equal rook endgame"
                    ),
                    "uk_label": "Побити Nxe5, спрощуючи позицію до рівного ендшпілю",
                    "en_exp": (
                        "Nxe5 Nxe5 dxe5 Qxe5 solves all of Black's remaining development "
                        "issues."
                    ),
                    "uk_exp": "Nxe5 Nxe5 dxe5 Qxe5 вирішує всі проблеми чорних із розвитком.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_2",
            "idx": 5,
            "fen": "r1bqr1k1/pppp1ppp/2n2n2/6N1/2P1p3/2P3P1/P2PPPBP/R1BQ1RK1 w - - 1 9",
            "rating": 1420,
            "tags": ["english_four_knights", "outpost", "undermining_e4"],
            "en_prompt": (
                "English Four Knights. Black traded on c3 and pushed ...e4. How should "
                "White undermine Black's center?"
            ),
            "uk_prompt": (
                "Англійський початок. Чорні просунули ...e4. Як білим підірвати передовий "
                "пішак чорних?"
            ),
            "is_diagnostic": False,
            "en_hint": "Use f3 to shatter Black's e4 wedge and unleash your bishop pair!",
            "uk_hint": "Ходом f3 підірвіть клин e4 та розкрийте силу своєї пари слонів!",
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "w",
            "key_squares": ["e4", "d5", "f3", "b1"],
            "safety_ucis": ["f2f3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f2f3",
                    "refutation_uci": [],
                    "en_label": (
                        "Strike Black's e4 spearhead with f3! opening the f-file and "
                        "unleashing the bishop pair"
                    ),
                    "uk_label": (
                        "Підірвати клин e4 ходом f3!, відкриваючи вертикаль f і пару "
                        "слонів"
                    ),
                    "en_exp": (
                        "f3 exf3 Nxf3 gives White a sweeping center, active f-file, and "
                        "two strong bishops."
                    ),
                    "uk_exp": (
                        "f3 exf3 Nxf3 дає білим відкриту лінію f, центр і двох потужних "
                        "слонів."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d1c2",
                    "refutation_uci": ["d7d6"],
                    "en_label": "Gang up on e4 slowly with Qc2 allowing Black to fortify it",
                    "uk_label": "Повільно атакувати e4 ходом Qc2, даючи чорним укріпитися",
                    "en_exp": (
                        "f3 is much sharper, immediately blasting open the position for "
                        "White's bishops."
                    ),
                    "uk_exp": (
                        "f3 набагато енергійніше, бо негайно розкриває лінії для слонів."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d2d3",
                    "refutation_uci": ["e4d3"],
                    "en_label": (
                        "Play d3 allowing ...exd3 exd3 where White's c3 pawn stays "
                        "permanently awkward"
                    ),
                    "uk_label": "Зіграти d3, погоджуючись на ...exd3 із пасивною структурою",
                    "en_exp": (
                        "f3 keeps the c- and d-pawns flexible and activates the f1 rook "
                        "immediately."
                    ),
                    "uk_exp": "f3 зберігає гнучкість центру й миттєво включає в гру туру f1.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_2",
            "idx": 6,
            "fen": "rnbqnrk1/pp3pbp/3p2p1/2pP4/2N2B2/2N5/PP2PPPP/R2QKB1R w KQ - 6 10",
            "rating": 1420,
            "tags": ["benoni_nc4", "knight_outpost", "d6_target"],
            "en_prompt": (
                "Modern Benoni! White's knight is anchored on the textbook c4 outpost "
                "aiming straight at d6."
            ),
            "uk_prompt": (
                "Модерн-Беноні! Білий кінь стоїть на класичному форпості c4, атакуючи d6. "
                "Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Prevent Black's ...b5 from kicking your c4 knight, then dominate the "
                "center with e4."
            ),
            "uk_hint": "Не дайте чорним прогнати коня ходом ...b5 — закріпіть форпост на c4!",
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c4", "d6", "b5", "e4"],
            "safety_ucis": ["a2a4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a2a4",
                    "refutation_uci": [],
                    "en_label": (
                        "Lock the c4 outpost permanently with a4! stopping ...b5 and "
                        "keeping d6 under siege"
                    ),
                    "uk_label": (
                        "Закріпити форпост c4 ходом a4!, зупиняючи ...b5 і зберігаючи тиск "
                        "на d6"
                    ),
                    "en_exp": (
                        "a4 guarantees the c4 knight can never be chased by a pawn, "
                        "cementing White's dominance."
                    ),
                    "uk_exp": (
                        "a4 гарантує, що жоден пішак не прожене коня з c4, фіксуючи "
                        "перевагу білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e2e4",
                    "refutation_uci": ["b7b5"],
                    "en_label": (
                        "Push e4 immediately overlooking Black's ...b5 queenside "
                        "counterstrike"
                    ),
                    "uk_label": "Штовхнути e4 одразу, дозволяючи контрудар ...b5",
                    "en_exp": (
                        "Allowing ...b5 chases White's monster c4 knight away and sparks "
                        "Black's counterplay."
                    ),
                    "uk_exp": (
                        "Допускаючи ...b5, білі втрачають ідеальну стоянку для коня на c4."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3b5",
                    "refutation_uci": ["a7a6"],
                    "en_label": "Double attack d6 with Nb5 right into Black's ...a6 and ...b5",
                    "uk_label": "Одразу стрибнути Nb5 під темпові ходи ...a6 і ...b5",
                    "en_exp": (
                        "Nb5 a6 Nc3 b5 gains massive queenside space for Black with tempo."
                    ),
                    "uk_exp": (
                        "Nb5 a6 Nc3 b5 дарує чорним простір на ферзевому фланзі з темпом."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_2",
            "idx": 7,
            "fen": "r1bqk2r/1p3ppp/p1p1pn2/8/1bP1P3/2NB4/PP3PPP/R1BQK2R w KQkq - 0 9",
            "rating": 1410,
            "tags": ["maroczy_kan", "outpost", "central_space"],
            "en_prompt": (
                "Maróczy Kan. Black recaptured ...dxc6 to open the d-file and prepare "
                "...e5. White to move."
            ),
            "uk_prompt": (
                "Кільце Мароці. Чорні побили ...dxc6, готуючи ...e5. Як білим зберегти "
                "перевагу?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Push e5 immediately or castle so Black cannot easily seize the central "
                "dark squares."
            ),
            "uk_hint": (
                "Захопіть простір ходом e5 або рокіруйтеся, не даючи чорним закріпити "
                "центр."
            ),
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["e5", "d5", "c5", "e4"],
            "safety_ucis": ["e4e5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e4e5",
                    "refutation_uci": [],
                    "en_label": (
                        "Drive Black's f6 knight back with e5! seizing kingside space and "
                        "d6 dark squares"
                    ),
                    "uk_label": (
                        "Відтіснити коня f6 ходом e5!, захоплюючи простір і слабке поле d6"
                    ),
                    "en_exp": (
                        "e5 kicks the knight, claims space, and prepares O-O and Ne4-d6!"
                    ),
                    "uk_exp": "e5 відкидає коня й відкриває білому коню маршрут Ne4-d6!",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c1d2",
                    "refutation_uci": ["e6e5"],
                    "en_label": (
                        "Play passively with Bd2 letting Black lock the dark squares with "
                        "...e5"
                    ),
                    "uk_label": (
                        "Пасивно зіграти Bd2, дозволяючи чорним зафіксувати центр ходом "
                        "...e5"
                    ),
                    "en_exp": (
                        "...e5 clamps down on d4 and gives Black an active, comfortable "
                        "middlegame."
                    ),
                    "uk_exp": "...e5 відбирає у білих простір і дає чорним комфортну гру.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "d1b3",
                    "refutation_uci": ["d8d3"],
                    "en_label": (
                        "Attack the b4 bishop with Qb3 forgetting the d3 bishop is "
                        "undefended"
                    ),
                    "uk_label": "Атакувати слона b4 ходом Qb3, залишивши слона d3 без захисту",
                    "en_exp": "Qb3?? Qxd3 drops White's d3 bishop on the spot!",
                    "uk_exp": "Qb3?? Qxd3 миттєво втрачає білого слона на d3!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_2",
            "idx": 8,
            "fen": "r3kb1r/pp1bnppp/1q2p3/n2pP3/2pP4/P1P2N2/1P1NBPPP/R1BQ1RK1 w kq - 6 10",
            "rating": 1420,
            "tags": ["french_b3_outpost", "knight_outpost", "queenside"],
            "en_prompt": (
                "French Advance. Black's c4 pawn creates a permanent b3 outpost for "
                "Black's knights. White to react."
            ),
            "uk_prompt": (
                "Французький захист. Пішак c4 створює чорним форпост b3. Як білим "
                "перегрупуватися?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Challenge Black's queenside clamp or build kingside play before ...Nb3-a4 "
                "arrives."
            ),
            "uk_hint": (
                "Перегрупуйте коня та готуйте контргру на королівському фланзі, "
                "контролюючи b3."
            ),
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["b3", "c4", "f5", "e5"],
            "safety_ucis": ["a1b1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a1b1",
                    "refutation_uci": [],
                    "en_label": (
                        "Guard b3 and prepare b3/Ne1-f4 via Rb1 to contest Black's "
                        "queenside outpost"
                    ),
                    "uk_label": (
                        "Узяти під контроль поле b3 ходом Rb1 і готувати контргру по лінії "
                        "b або королівському флангу"
                    ),
                    "en_exp": (
                        "Rb1 anticipates ...Nb3, defends b2, and lets White fight back on "
                        "both wings."
                    ),
                    "uk_exp": "Rb1 нейтралізує загрозу ...Nb3 та готує боротьбу за поле b3.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b2b4",
                    "refutation_uci": ["c4b3"],
                    "en_label": (
                        "Push b4 handing Black a protected passed b3 pawn via en passant"
                    ),
                    "uk_label": "Зіграти b4, віддаючи чорним прохідного пішака на b3",
                    "en_exp": (
                        "b4 cxb3 gives Black a monster passed pawn supported by the a5 "
                        "knight!"
                    ),
                    "uk_exp": (
                        "b4 cxb3 створює чорним сильного прохідного пішака під захистом "
                        "фігур!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3g5",
                    "refutation_uci": ["h7h6"],
                    "en_label": "Jump Ng5 prematurely without supporting kingside pieces",
                    "uk_label": "Передчасно стрибнути Ng5 без підтримки інших фігур",
                    "en_exp": (
                        "Ng5 h6 simply forces the knight back while Black finishes ...Nf5."
                    ),
                    "uk_exp": (
                        "Ng5 h6 легко відганяє коня, допомагаючи чорним зміцнити "
                        "королівський фланг."
                    ),
                },
            ],
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_2",
            "idx": 9,
            "fen": "r1bq1rk1/5ppp/p1np4/1p1Np1b1/4P3/2P5/PPN2PPP/R2QKB1R w KQ - 3 13",
            "rating": 1420,
            "tags": ["knight_outpost", "sveshnikov", "sparring"],
            "en_prompt": (
                "Outpost Sparring: Leverage your monster d5 knight and c2-e3 reroute to "
                "outplay Stockfish cleanly."
            ),
            "uk_prompt": (
                "Спаринг форпосту: використайте домінуючого коня d5 та маневр c2-e3 для "
                "перемоги без зівків."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_2",
            "idx": 10,
            "fen": "r1bqnrk1/pp3pbp/3p2p1/2pP4/PnN2B2/2N1P3/1P3PPP/R2QKB1R w KQ - 1 12",
            "rating": 1430,
            "tags": ["knight_outpost", "benoni", "sparring"],
            "en_prompt": (
                "Outpost Sparring: Your c4 knight is anchored for life against d6. Convert "
                "your Benoni advantage!"
            ),
            "uk_prompt": (
                "Спаринг форпосту: ваш кінь навічно закріплений на c4 проти d6. Реалізуйте "
                "перевагу в Беноні!"
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_2",
            "idx": 11,
            "fen": "rn1qbrk1/pp2b1pp/2p1p3/3pNp2/2PP1B2/2PBPP2/P1Q3PP/R4RK1 b - - 0 12",
            "rating": 1430,
            "tags": ["knight_outpost", "stonewall", "sparring"],
            "en_prompt": (
                "Outpost Sparring: Use your eternal e5 knight and central majority to "
                "crush Black's Stonewall."
            ),
            "uk_prompt": (
                "Спаринг форпосту: реалізуйте вічного коня e5 та центральну більшість "
                "проти Кам'яної стіни."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_2",
            "idx": 12,
            "fen": "2rq1rk1/1p2bppp/p2p1n2/P3p3/2b1P3/1NN1B3/1PPQ1PPP/R2R2K1 w - - 0 15",
            "rating": 1440,
            "tags": ["knight_outpost", "najdorf", "sparring"],
            "en_prompt": (
                "Outpost Sparring: Invade the d5 hole and target Black's backward d6 pawn "
                "in this Najdorf structure."
            ),
            "uk_prompt": (
                "Спаринг форпосту: займіть дірку d5 і тисніть на відсталого пішака d6 у "
                "структурі Найдорфа."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_3",
            "idx": 1,
            "fen": "r2q1rk1/pbpn1ppp/1p1ppn2/8/2PP4/P1Q1PN2/1P2BPPP/R1B2RK1 b - - 3 10",
            "rating": 1420,
            "tags": ["bishop_pair", "nimzo", "opening_lines"],
            "en_prompt": (
                "Nimzo-Indian. White owns the bishop pair; Black fianchettoed ...Bb7. "
                "Choose Black's active counterplan."
            ),
            "uk_prompt": (
                "Захист Німцовича. У білих два слони; чорні вивели ...Bb7. Оберіть активну "
                "контргру чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Against the bishop pair, contest central squares immediately with ...Ne4 "
                "before White plays b4/Bb2."
            ),
            "uk_hint": (
                "Проти пари слонів одразу оскаржуйте центр ходом ...Ne4, не даючи білим "
                "розкрити діагоналі."
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["e4", "b2", "d5", "c4"],
            "safety_ucis": ["f6e4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f6e4",
                    "refutation_uci": [],
                    "en_label": (
                        "Seize the e4 outpost with ...Ne4! restricting White's bishop pair "
                        "and preparing ...f5"
                    ),
                    "uk_label": (
                        "Зайняти форпост ...Ne4!, обмежуючи пару слонів білих і готуючи "
                        "...f5"
                    ),
                    "en_exp": (
                        "...Ne4 attacks the queen with tempo and fights to keep lines "
                        "closed against White's bishops."
                    ),
                    "uk_exp": (
                        "...Ne4 виграє темп проти ферзя й обмежує активність білих слонів."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c7c5",
                    "refutation_uci": ["d4c5"],
                    "en_label": (
                        "Open the center wide with ...c5 letting White's bishops sweep the "
                        "board"
                    ),
                    "uk_label": (
                        "Широко розкрити центр ходом ...c5 на радість двом слонам білих"
                    ),
                    "en_exp": (
                        "Opening lines with ...c5 dxc5 without ...Ne4 gives White's bishop "
                        "pair open highways!"
                    ),
                    "uk_exp": (
                        "Розкриття ліній ходом ...c5 дає двом слонам білих повну свободу "
                        "дій!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a7a5",
                    "refutation_uci": ["b2b4"],
                    "en_label": (
                        "Play passively on the flank with ...a5 allowing b4 and Bb2 freely"
                    ),
                    "uk_label": (
                        "Грати на фланзі ...a5, дозволяючи білим спокійно розгорнути "
                        "слонів"
                    ),
                    "en_exp": (
                        "Ignoring the center lets White expand with b4 and Bb2 with a "
                        "crushing bishop pair."
                    ),
                    "uk_exp": (
                        "Ігноруючи центр, чорні дозволяють білим розкрити обидва слони на "
                        "повну силу."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_3",
            "idx": 2,
            "fen": (
                "r3kb1r/1pp2pp1/p1p2qn1/4p2p/4P1b1/3P1N1P/PPPN1PP1/R1BQR1K1 w kq - 5 10"
            ),
            "rating": 1430,
            "tags": ["ruy_exchange_bg4", "bishop_pair", "tactical_safety"],
            "en_prompt": (
                "Ruy Exchange ...Bg4/...h5 trap! Black offers the g4 bishop to blast open "
                "the h-file. White to respond."
            ),
            "uk_prompt": (
                "Пастка ...Bg4/...h5 у розмінній іспанській! Чорні підставляють слона g4. "
                "Як грати білим?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Never take on g4 when Black's h-file opens directly onto your "
                "king—develop calmly instead!"
            ),
            "uk_hint": (
                "Не беріть на g4 під розкриття вертикалі h на вашого короля — розвивайтеся "
                "спокійно!"
            ),
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["g4", "f4", "d4", "h5"],
            "safety_ucis": ["d2f1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d2f1",
                    "refutation_uci": [],
                    "en_label": (
                        "Refuse the bait with Nf1-h2 (or d4) keeping the kingside "
                        "rock-solid and targeting f5"
                    ),
                    "uk_label": (
                        "Не брати приманку: зіграти Nf1 (з ідеєю Nh2 або d4), зберігаючи "
                        "короля в безпеці"
                    ),
                    "en_exp": (
                        "Nf1 defends h2/g3 and lets White challenge Black's bishop pair "
                        "calmly without self-destruction."
                    ),
                    "uk_exp": (
                        "Nf1 надійно прикриває короля і не дозволяє чорним розкрити "
                        "вертикаль h."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h3g4",
                    "refutation_uci": ["h5g4"],
                    "en_label": "Grab the bishop with hxg4 thinking you win a free piece",
                    "uk_label": "Забрати слона ходом hxg4, сподіваючись виграти чисту фігуру",
                    "en_exp": (
                        "hxg4?? hxg4 unleashes the h8 rook and queen onto h2/h4 with a "
                        "devastating mating attack!"
                    ),
                    "uk_exp": (
                        "hxg4?? hxg4 відкриває вертикаль h для тури й ферзя з нищівною "
                        "матовою атакою!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b2b3",
                    "refutation_uci": ["g6f4"],
                    "en_label": "Ignore the kingside completely with b3 allowing ...Nf4",
                    "uk_label": "Повністю ігнорувати королівський фланг ходом b3",
                    "en_exp": (
                        "Allowing ...Nf4 before defending with Nf1/d4 lets Black swarm "
                        "White's king."
                    ),
                    "uk_exp": (
                        "Ігнорування ...Nf4 дозволяє чорним створити небезпечний тиск на "
                        "короля."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_3",
            "idx": 3,
            "fen": "r1bq1rk1/ppp2ppp/2nb1n2/4p3/Q1BP4/2N1PN2/PP1B1PPP/R4RK1 w - - 0 10",
            "rating": 1430,
            "tags": ["ragozin", "bishop_pair", "central_tension"],
            "en_prompt": (
                "Ragozin Defense. Black played ...e5 opening the center. Pick White's "
                "principled strategic move."
            ),
            "uk_prompt": (
                "Захист Рагозіна. Чорні зіграли ...e5, відкриваючи центр. Оберіть "
                "принциповий хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Keep central tension or seize space with d5/Nb5 rather than helping Black "
                "simplify."
            ),
            "uk_hint": "Не спрощуйте центр на користь чорних — збережіть активну фігурну гру.",
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "equal",
            "key_squares": ["e5", "d5", "b5", "c4"],
            "safety_ucis": ["d4d5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d4d5",
                    "refutation_uci": [],
                    "en_label": (
                        "Seize central space with d5 Ne7 e4 to build a strong protected "
                        "pawn center"
                    ),
                    "uk_label": "Захопити простір ходом d5 Ne7 e4, будуючи міцний центр",
                    "en_exp": (
                        "d5 kicks the c6 knight and clears e4 so White's pieces control "
                        "both wings."
                    ),
                    "uk_exp": (
                        "d5 відтісняє коня c6 і відкриває білим сильний центральний "
                        "контроль."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4e5",
                    "refutation_uci": ["c6e5"],
                    "en_label": (
                        "Trade dxe5 letting Black's knight jump into e5 hitting c4 and f3"
                    ),
                    "uk_label": "Побити dxe5, пускаючи коня чорних на e5 із темпом",
                    "en_exp": (
                        "dxe5 Nxe5 Nxe5 Bxe5 activates both of Black's bishops cleanly."
                    ),
                    "uk_exp": (
                        "dxe5 Nxe5 активує обидва слони чорних на відкритих діагоналях."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a1c1",
                    "refutation_uci": ["e5d4"],
                    "en_label": "Play Rac1 ignoring Black's ...e4 fork threat on f3",
                    "uk_label": "Повільно зіграти Rac1, пропускаючи центральний тиск чорних",
                    "en_exp": (
                        "d5 claims space immediately and prevents Black from seizing the "
                        "initiative with ...exd4 or ...e4."
                    ),
                    "uk_exp": "d5 одразу забирає ініціативу й не дає чорним просунути ...e4.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_3",
            "idx": 4,
            "fen": "rnb1kb1r/1p3ppp/p2ppn2/6B1/3NPP2/q1N5/P1PQ2PP/1R2KB1R w Kkq - 2 10",
            "rating": 1450,
            "tags": ["poisoned_pawn", "bishop_activity", "development_lead"],
            "en_prompt": (
                "Najdorf Poisoned Pawn! Black grabbed b2; White has a massive lead in "
                "development and two active bishops."
            ),
            "uk_prompt": (
                "Варіант отруєного пішака! Чорні взяли b2; у білих величезне випередження "
                "у розвитку. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Open lines immediately with e5 or f5 while Black's queen is stuck on a3 "
                "and king sits on e8!"
            ),
            "uk_hint": (
                "Негайно розкривайте лінії ходом f5 або e5, доки чорний ферзь на a3, а "
                "король на e8!"
            ),
            "imbalances": ["material", "lead_in_development"],
            "favored_side": "w",
            "key_squares": ["b7", "f6", "e5", "b3"],
            "safety_ucis": ["f4f5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f4f5",
                    "refutation_uci": [],
                    "en_label": (
                        "Blast open the center with f5! (or e5) targeting e6 before Black "
                        "can finish development"
                    ),
                    "uk_label": (
                        "Розкрити центр ударом f5! (або e5) проти e6, доки чорні не "
                        "розвинулися"
                    ),
                    "en_exp": (
                        "f5 attacks e6 and unleashes both bishops and the d2 queen against "
                        "Black's uncastled king."
                    ),
                    "uk_exp": (
                        "f5 атакує e6 й відкриває діагоналі обох слонів просто проти "
                        "короля e8."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b1b3",
                    "refutation_uci": ["a3a5"],
                    "en_label": (
                        "Chase the queen passively with Rb3 helping it return to safety on "
                        "a5"
                    ),
                    "uk_label": (
                        "Проганяти ферзя ходом Rb3, допомагаючи йому повернутися в центр"
                    ),
                    "en_exp": (
                        "Rb3 Qa5 actually improves Black's queen while White loses dynamic "
                        "momentum."
                    ),
                    "uk_exp": "Rb3 Qa5 лише повертає чорного ферзя на корисну позицію.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f1e2",
                    "refutation_uci": ["f8e7"],
                    "en_label": (
                        "Develop quietly with Be2 allowing Black to finish ...Be7 and "
                        "...O-O a pawn up"
                    ),
                    "uk_label": (
                        "Спокійно розвиватися Be2, дозволяючи чорним рокіруватися із "
                        "зайвим пішаком"
                    ),
                    "en_exp": (
                        "Quiet moves waste White's dynamic lead and let Black consolidate "
                        "the extra b2 pawn."
                    ),
                    "uk_exp": (
                        "Спокійна гра розтринькує динаміку й дозволяє чорним закріпити "
                        "зайвого пішака."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_3",
            "idx": 5,
            "fen": "rnb2rk1/ppq2ppp/4pn2/2p5/3P4/P1PBPN2/5PPP/R1BQK2R b KQ - 3 10",
            "rating": 1430,
            "tags": ["nimzo_bishop_pair", "central_expansion", "open_diagonals"],
            "en_prompt": (
                "Nimzo-Indian classic structure. White owns the bishop pair and eyes e4. "
                "How should Black counter?"
            ),
            "uk_prompt": (
                "Класичний Німцович. Білі мають два слони й готують e4. Як чорним "
                "нейтралізувати центр?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop actively and prepare ...e5 before White builds a crushing e4-d4 "
                "pawn roller."
            ),
            "uk_hint": (
                "Активно розвивайтеся й готуйте ...e5, доки білі не розгорнули центр "
                "e4-d4."
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["e4", "c1", "b2", "h7"],
            "safety_ucis": ["b8c6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b8c6",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop ...Nc6 (preparing ...e5) to fight directly for the "
                        "central squares against the bishops"
                    ),
                    "uk_label": (
                        "Розвинути ...Nc6 (готуючи ...e5), борючись за центр проти двох "
                        "слонів"
                    ),
                    "en_exp": (
                        "...Nc6 puts immediate pressure on d4 and prepares the freeing "
                        "...e5 break."
                    ),
                    "uk_exp": "...Nc6 тисне на d4 і готує звільнювальний прорив ...e5.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c5c4",
                    "refutation_uci": ["d3c2"],
                    "en_label": "Push ...c4 relieving all tension against White's d4 pawn",
                    "uk_label": "Штовхнути ...c4, знімаючи весь тиск із центру білих",
                    "en_exp": (
                        "...c4 Bc2 lets White roll e4-e5 unhindered with a devastating "
                        "kingside attack!"
                    ),
                    "uk_exp": "...c4 Bc2 розв'язує білим руки для руйнівного наступу e4-e5!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["e1g1"],
                    "en_label": "Play ...b6 slowly before challenging e4/d4 with ...Nc6",
                    "uk_label": "Повільно зіграти ...b6 без контролю над полем e5",
                    "en_exp": (
                        "...Nc6 fights for e5 immediately, whereas ...b6 allows O-O and e4 "
                        "cleanly."
                    ),
                    "uk_exp": (
                        "...Nc6 одразу бореться за e5, не віддаючи білим вільний центр."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_3",
            "idx": 6,
            "fen": "rnbq1rk1/pp1pbppp/4p3/4P3/3N2Q1/2P5/P1PB1PPP/R3KB1R w KQ - 3 10",
            "rating": 1440,
            "tags": ["sicilian_pin", "bishop_pair", "kingside_attack"],
            "en_prompt": (
                "Sicilian Pin Variation. White's two bishops aim at Black's castled king "
                "while White holds e5 space."
            ),
            "uk_prompt": (
                "Сицилійський захист. Два слони й ферзь білих націлені на чорного короля. "
                "Оберіть план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Aim both bishops at the kingside with Bd3 or Bh6 to punish Black's lack "
                "of kingside defenders!"
            ),
            "uk_hint": "Спрямуйте обидва слони на короля ходом Bd3 або Bh6!",
            "imbalances": ["superior_minor_piece", "initiative"],
            "favored_side": "w",
            "key_squares": ["h6", "d3", "g7", "f6"],
            "safety_ucis": ["f1d3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1d3",
                    "refutation_uci": [],
                    "en_label": (
                        "Aim the second bishop at h7 with Bd3! (preparing Bh6, Qe4, and "
                        "O-O) for a fierce attack"
                    ),
                    "uk_label": (
                        "Націлити другого слона на h7 ходом Bd3! для потужної атаки обома "
                        "слонами"
                    ),
                    "en_exp": (
                        "Bd3 develops with deadly intent against h7 and keeps both bishops "
                        "raking Black's king."
                    ),
                    "uk_exp": (
                        "Bd3 включає в атаку другого слона проти ослабленого королівського "
                        "флангу."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d2h6",
                    "refutation_uci": ["g7g6"],
                    "en_label": "Jump Bh6 immediately before developing the f1 bishop",
                    "uk_label": "Поспішити з Bh6, не розвинувши білопольного слона f1",
                    "en_exp": (
                        "After Bh6 g6 Bxf8 Bxf8 White wins the exchange only if Black "
                        "doesn't counter, wait: Bd3 first keeps all threats!"
                    ),
                    "uk_exp": (
                        "Bd3 спершу вводить усі фігури й створює значно сильнішу атаку по "
                        "обох діагоналях."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c3c4",
                    "refutation_uci": ["d7d6"],
                    "en_label": "Push c4 worrying about doubled c-pawns while Black catches up",
                    "uk_label": "Зіграти c4, переймаючись пішаками на ферзевому фланзі",
                    "en_exp": (
                        "Slow queenside moves let Black strike ...d6 and extinguish "
                        "White's kingside attack."
                    ),
                    "uk_exp": (
                        "Повільна гра на ферзевому фланзі дозволяє чорним підірвати центр "
                        "ходом ...d6."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_3",
            "idx": 7,
            "fen": "r1b2rk1/pp2bppp/2n1pn2/q2p4/2P2B2/P1N1PN2/1PQ2PPP/3RKB1R w K - 5 11",
            "rating": 1430,
            "tags": ["qgd_open", "bishop_activity", "central_files"],
            "en_prompt": (
                "Open QGD. White's rooks and bishops eye the center cleanly. Choose "
                "White's most active plan."
            ),
            "uk_prompt": (
                "Відкритий ферзевий гамбіт. Тури й слони білих дивляться в центр. Оберіть "
                "найактивніший план."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Keep lines open and complete kingside development swiftly while Black's "
                "queen sits offside on a5."
            ),
            "uk_hint": (
                "Завершіть розвиток королівського флангу, зберігаючи активність обох "
                "слонів."
            ),
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["d1", "c5", "e4", "d5"],
            "safety_ucis": ["f1e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop Be2 and O-O to connect rooks and dominate the open d-file "
                        "with both bishops"
                    ),
                    "uk_label": (
                        "Вивести Be2 та O-O, з'єднуючи тури й домінуючи по вертикалі d "
                        "обома слонами"
                    ),
                    "en_exp": (
                        "Be2 keeps d4 safe, prepares O-O, and leaves Black's a5 queen "
                        "awkwardly placed."
                    ),
                    "uk_exp": (
                        "Be2 гармонійно завершує розвиток, залишаючи чорного ферзя a5 поза "
                        "центром."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "c4d5",
                    "refutation_uci": ["f6d5"],
                    "en_label": "Trade cxd5 immediately allowing ...Nxd5 to hit c3 with a pin",
                    "uk_label": "Одразу побити cxd5, допускаючи сильний тиск ...Nxd5 на c3",
                    "en_exp": "cxd5 Nxd5 activates Black's knight along the a5-e1 pin!",
                    "uk_exp": (
                        "cxd5 Nxd5 використовує зв'язку по діагоналі a5-e1 і активує чорні "
                        "фігури!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b2b4",
                    "refutation_uci": ["a5a3"],
                    "en_label": "Push b4 forgetting the a3 pawn is undefended",
                    "uk_label": "Штовхнути b4, забувши, що пішак a3 залишиться без захисту",
                    "en_exp": "b4?? Qxa3 drops a clean pawn and exposes White's queenside!",
                    "uk_exp": (
                        "b4?? Qxa3 просто втрачає пішака a3 і розкриває ферзевий фланг!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_3",
            "idx": 8,
            "fen": "r1bq1rk1/1ppnb1pp/p1p2p2/4p3/2N1P3/3P1N2/PPP2PPP/R1BQ1RK1 w - - 0 10",
            "rating": 1440,
            "tags": ["delayed_exchange_ruy", "bishop_pair", "restriction"],
            "en_prompt": (
                "Delayed Exchange Ruy. Black owns the bishop pair behind a solid "
                "...f6/...c6 shell. Black to plan later—White to move!"
            ),
            "uk_prompt": (
                "Відкладений розмінний іспанський. У чорних пара слонів за міцним щитом "
                "...f6/...c6. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "To combat Black's bishop pair, keep the center closed or plant knights on "
                "key squares like c4/f5."
            ),
            "uk_hint": (
                "Проти двох слонів тримайте позицію контрольованою й покращуйте коней "
                "через e3/f5."
            ),
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["c4", "e5", "f6", "d6"],
            "safety_ucis": ["f3h4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f3h4",
                    "refutation_uci": [],
                    "en_label": (
                        "Head for the f5 outpost with Nh4 (or Be3/a4) to challenge Black's "
                        "dark-squared bishop"
                    ),
                    "uk_label": (
                        "Направити коня на f5 ходом Nh4 (або зміцнити a4), обмежуючи "
                        "слонів чорних"
                    ),
                    "en_exp": (
                        "Nh4-f5 targets the light/dark squares around Black's king and "
                        "restricts Black's bishop pair."
                    ),
                    "uk_exp": (
                        "Nh4-f5 створює потужний тиск на королівський фланг і сковує пару "
                        "слонів чорних."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d3d4",
                    "refutation_uci": ["e5d4"],
                    "en_label": (
                        "Rip open the center with d4 exd4 helping Black's two bishops "
                        "awaken"
                    ),
                    "uk_label": "Розкрити центр ходом d4 exd4 на користь двом слонам чорних",
                    "en_exp": (
                        "Opening the board with d4 exd4 Nxd4 Nc5 activates both Black "
                        "bishops immediately!"
                    ),
                    "uk_exp": (
                        "Розкриття центру ходом d4 миттєво пробуджує пару слонів чорних!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c4e5",
                    "refutation_uci": ["d7e5"],
                    "en_label": "Sacrifice on e5 to win a pawn",
                    "uk_label": "Пожертвувати коня на e5",
                    "en_exp": "Ncxe5 Nxe5 Nxe5 fxe5 simply drops a full piece!",
                    "uk_exp": "Ncxe5 Nxe5 просто віддає чисту фігуру!",
                },
            ],
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_3",
            "idx": 9,
            "fen": (
                "r2q1rk1/pb1n1ppp/1p1ppn2/2p3B1/2PPP3/P1QB1P2/1P2N1PP/R3K2R b KQ - 1 11"
            ),
            "rating": 1440,
            "tags": ["bishop_pair", "nimzo", "sparring"],
            "en_prompt": (
                "Bishop Pair Sparring: Open diagonals with your central pawns and convert "
                "your two-bishop advantage."
            ),
            "uk_prompt": (
                "Спаринг двох слонів: розкрийте діагоналі центральними пішаками й "
                "реалізуйте пару слонів."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_3",
            "idx": 10,
            "fen": "2kr1bnr/1ppb2pp/p4p2/2p5/4PB2/1NN5/PPP2PPP/R2R2K1 b - - 4 11",
            "rating": 1450,
            "tags": ["bishop_pair", "ruy_exchange", "sparring"],
            "en_prompt": (
                "Bishop Pair Sparring (Black): Activate both bishops on open diagonals to "
                "neutralize White's kingside majority!"
            ),
            "uk_prompt": (
                "Спаринг двох слонів (чорні): активізуйте пару слонів по відкритих "
                "діагоналях!"
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_3",
            "idx": 11,
            "fen": "r2qk2r/pp1n1pp1/2pbpnp1/3p4/2PP1P2/2NBP3/PP4PP/R1BQ1RK1 b kq - 0 11",
            "rating": 1440,
            "tags": ["bishop_pair", "slav_bishop_pair", "sparring"],
            "en_prompt": (
                "Bishop Pair Sparring: Use your bishop pair and central control to open "
                "the board and win cleanly."
            ),
            "uk_prompt": (
                "Спаринг двох слонів: використайте пару слонів і центр, щоб розкрити "
                "позицію й перемогти."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_3",
            "idx": 12,
            "fen": "r1bqr1k1/ppp2ppp/2np1n2/8/2P5/2PP1NP1/P3P1BP/R1BQ1RK1 b - - 0 11",
            "rating": 1450,
            "tags": ["bishop_pair", "english_open", "sparring"],
            "en_prompt": (
                "Bishop Pair Sparring: Pair your sweeping bishops with the open f-file and "
                "central pawns to outplay Stockfish."
            ),
            "uk_prompt": (
                "Спаринг двох слонів: поєднайте силу двох слонів із відкритою вертикаллю f "
                "для перемоги."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 1,
            "fen": (
                "r1bq1rk1/ppp1n1bp/3p1np1/3PppN1/1PP1P3/2N2B2/P4PPP/R1BQR1K1 b - - 3 12"
            ),
            "rating": 1440,
            "tags": ["trading_to_shift", "kid_ng5", "minor_pieces"],
            "en_prompt": (
                "KID Bayonet. White's g5 knight targets the e6 hole; Black pushes ...f5. "
                "Decide Black's best trade/plan."
            ),
            "uk_prompt": (
                "Староіндійська. Білий кінь g5 дивиться на дірку e6. Як чорним "
                "перебудуватися?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Kick the annoying g5 knight or secure e6 before White plants Ne6 "
                "permanently."
            ),
            "uk_hint": "Відтісніть набридливого коня g5, перш ніж він назавжди сяде на e6.",
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["e6", "c5", "f5", "g5"],
            "safety_ucis": ["h7h6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "h7h6",
                    "refutation_uci": [],
                    "en_label": (
                        "Drive the knight out with ...h6 (meeting Ne6 with ...Bxe6 dxe6) "
                        "to neutralize the e6 hole"
                    ),
                    "uk_label": (
                        "Прогнати коня ходом ...h6, нейтралізуючи загрозу вічного форпосту "
                        "на e6"
                    ),
                    "en_exp": (
                        "...h6 challenges White's best knight immediately before White "
                        "consolidates c5."
                    ),
                    "uk_exp": "...h6 одразу кидає виклик найнебезпечнішому коню білих на g5.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f5e4",
                    "refutation_uci": ["g5e4"],
                    "en_label": (
                        "Capture ...fxe4 handing White a gorgeous e4 outpost for both "
                        "knights"
                    ),
                    "uk_label": "Побити ...fxe4, віддаючи білим ідеальне поле e4 для коней",
                    "en_exp": (
                        "...fxe4 Ngxe4 gives White dominant central squares while killing "
                        "Black's kingside attack."
                    ),
                    "uk_exp": "...fxe4 Ngxe4 знищує атаку чорних і віддає білим центр.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f5f4",
                    "refutation_uci": ["c4c5"],
                    "en_label": "Close the kingside with ...f4 leaving e6 wide open for Ne6",
                    "uk_label": "Закрити фланг ходом ...f4, залишаючи e6 беззахисним перед Ne6",
                    "en_exp": (
                        "...f4 lets White roll c5 unopposed and drop a knight onto e6 at "
                        "will."
                    ),
                    "uk_exp": (
                        "...f4 дозволяє білим безперешкодно провести c5 і закріпити коня "
                        "на e6."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 2,
            "fen": "2rq1rk1/pp1bppbp/3p1npB/4n3/3NP3/1BN2P2/PPPQ2PP/2KR3R b - - 10 12",
            "rating": 1450,
            "tags": ["trading_to_shift", "dragon_bishop", "king_defense"],
            "en_prompt": (
                "Sicilian Dragon! White played Bh6 to eliminate Black's priceless g7 "
                "defender. Black to respond."
            ),
            "uk_prompt": (
                "Варіант Дракона! Білі зіграли Bh6, щоб усунути головного захисника g7. "
                "Хід чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Never passively accept trading your dragon bishop without "
                "counterplay—strike c4 with tempo!"
            ),
            "uk_hint": (
                "Не віддавайте драконівського слона без контргри — вривайтеся на c4 з "
                "темпом!"
            ),
            "imbalances": ["superior_minor_piece", "initiative"],
            "favored_side": "w",
            "key_squares": ["g7", "h6", "c4", "h5"],
            "safety_ucis": ["g7h6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g7h6",
                    "refutation_uci": [],
                    "en_label": (
                        "Trade ...Bxh6 Qxh6 and immediately counterattack with ...Rxc3 / "
                        "...Qa5 on the c-file"
                    ),
                    "uk_label": (
                        "Прийняти розмін ...Bxh6 Qxh6 і негайно розгорнути контргру по "
                        "вертикалі c"
                    ),
                    "en_exp": (
                        "Since Bh6 already arrived, ...Bxh6 avoids losing a tempo and lets "
                        "...Rxc3 or ...Qa5 hit fast."
                    ),
                    "uk_exp": (
                        "Після ...Bxh6 Qxh6 чорні зберігають темп для негайної контргри на "
                        "ферзевому фланзі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g7h8",
                    "refutation_uci": ["h6f8"],
                    "en_label": "Retreat ...Bh8 forgetting the f8 rook sits behind the bishop",
                    "uk_label": "Відійти ...Bh8, забувши про туру на f8",
                    "en_exp": "...Bh8?? Bxf8 loses a full exchange on the spot!",
                    "uk_exp": "...Bh8?? Bxf8 миттєво втрачає цілу якість!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e7e6",
                    "refutation_uci": ["h6g7"],
                    "en_label": "Play a slow ...e6 allowing Bxg7 Kxg7 Qxd6",
                    "uk_label": "Повільно зіграти ...e6, допускаючи Bxg7 і взяття на d6",
                    "en_exp": (
                        "...e6 Bxg7 Kxg7 leaves d6 fatally weak with White's queen ready "
                        "to invade."
                    ),
                    "uk_exp": "...e6 Bxg7 залишає пішака d6 під прямим ударом білих фігур.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 3,
            "fen": "r1b1k2r/pp1nqppp/2p5/3p3n/3P4/2NBP3/PPQ2PPP/R3K1NR w KQkq - 0 10",
            "rating": 1440,
            "tags": ["trading_to_shift", "carlsbad_nh5", "simplification"],
            "en_prompt": (
                "Carlsbad ...Nh5 maneuver! Black traded dark bishops to ease their cramp. "
                "Choose White's plan."
            ),
            "uk_prompt": (
                "Карлсбад із ...Nh5! Чорні розміняли чорнопольних слонів, знявши затиск. "
                "Оберіть план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Since dark bishops are off, prepare O-O-O or Nge2-g3 while keeping the "
                "b4-b5 minority plan alive."
            ),
            "uk_hint": (
                "Розвивайте королівського коня (Nge2), зберігаючи гнучкість для f3/e4 або "
                "b4-b5."
            ),
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["e7", "h5", "g6", "b5"],
            "safety_ucis": ["g1e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "g1e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop Nge2 (keeping f3-e4 and O-O flexible) while Black's h5 "
                        "knight sits on the rim"
                    ),
                    "uk_label": (
                        "Розвинути Nge2 (зберігаючи плани f3-e4 та b4-b5), доки кінь h5 "
                        "стоїть на краю"
                    ),
                    "en_exp": (
                        "Nge2 avoids blocking the f-pawn and lets White choose between "
                        "central e4 or queenside b4."
                    ),
                    "uk_exp": (
                        "Nge2 не перекриває пішака f і дає білим вибір між e4 та атакою "
                        "меншості."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d3h7",
                    "refutation_uci": ["g7g6"],
                    "en_label": (
                        "Snatch the h7 pawn immediately walking into a trapped-bishop "
                        "tactic"
                    ),
                    "uk_label": "Жадібно забрати пішака h7, потрапляючи в пастку",
                    "en_exp": "Bxh7 g6! traps White's light-squared bishop on h7!",
                    "uk_exp": "Bxh7 g6! наглухо ловить білого слона на полі h7!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "g1f3",
                    "refutation_uci": ["h5f4"],
                    "en_label": (
                        "Play Nf3 allowing Black's h5 knight to leap into f4 targeting g2 "
                        "and d3"
                    ),
                    "uk_label": (
                        "Зіграти Nf3, впускаючи чорного коня на f4 з нападом на d3 і g2"
                    ),
                    "en_exp": (
                        "Nf3 Nf4! forces White to give up the strong d3 bishop or defend "
                        "awkwardly."
                    ),
                    "uk_exp": "Nf3 Nf4! атакує сильного слона d3 і пішака g2 одночасно.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 4,
            "fen": "r1b2rk1/pp2bppp/3ppn2/q5B1/3QPP2/2N5/PPP3PP/2KR1B1R w - - 1 11",
            "rating": 1450,
            "tags": ["trading_to_shift", "richter_rauzer", "development"],
            "en_prompt": (
                "Richter-Rauzer after ...Nxd4 Qxd4. Black traded a pair of knights to "
                "reduce White's attack. White to move."
            ),
            "uk_prompt": (
                "Ріхтер-Раузер після ...Nxd4 Qxd4. Чорні розміняли коней. Як білим "
                "зберегти тиск?"
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Develop your f1 bishop cleanly to c4 so all White pieces point at Black's "
                "kingside and d6."
            ),
            "uk_hint": (
                "Виведіть слона на c4, спрямовуючи всі фігури на королівський фланг і "
                "пішак d6."
            ),
            "imbalances": ["superior_minor_piece", "control_of_key_files_squares"],
            "favored_side": "w",
            "key_squares": ["c4", "d6", "f6", "b1"],
            "safety_ucis": ["f1c4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1c4",
                    "refutation_uci": [],
                    "en_label": (
                        "Activate Bc4! aiming at f7/e6 and preparing Rhe1 and Kb1 with "
                        "strong central control"
                    ),
                    "uk_label": "Активувати Bc4!, націлюючись на f7/e6 та готуючи Rhe1 і Kb1",
                    "en_exp": (
                        "Bc4 develops the last minor piece aggressively while stopping "
                        "...Qc5 simplifications."
                    ),
                    "uk_exp": (
                        "Bc4 виводить останню легку фігуру і заважає чорним спростити гру."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g5f6",
                    "refutation_uci": ["e7f6"],
                    "en_label": (
                        "Trade Bxf6 Bxf6 allowing Black's bishop to skewer White's queen "
                        "and c3 knight"
                    ),
                    "uk_label": "Побити Bxf6, дозволяючи слону ...Bxf6 атакувати ферзя і c3",
                    "en_exp": (
                        "Bxf6 Bxf6 leaves Black's bishop pair roaring down the a1-h8 "
                        "diagonal!"
                    ),
                    "uk_exp": (
                        "Bxf6 Bxf6 активізує слона чорних по великій діагоналі проти c3!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "e4e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Push e5 immediately dropping control of the d-file",
                    "uk_label": "Поспішити з e5, віддаючи контроль по лінії d",
                    "en_exp": (
                        "Bc4 first keeps Black's pieces pinned down before opening the "
                        "center."
                    ),
                    "uk_exp": (
                        "Спершу Bc4 тримає всі фігури чорних у напрузі до центрального "
                        "прориву."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 5,
            "fen": "r2qkb1r/1b1n1ppp/p3pn2/1pp5/3PP3/2NB1N2/PP3PPP/R1BQ1RK1 w kq - 0 11",
            "rating": 1460,
            "tags": ["meran_d5", "trading_to_shift", "central_break"],
            "en_prompt": (
                "Meran Semi-Slav! Black just struck with ...c5 to open the b7 bishop. "
                "Choose White's dynamic reply."
            ),
            "uk_prompt": (
                "Меранський варіант! Чорні вдарили ...c5, відкриваючи слона b7. Оберіть "
                "динамічну відповідь білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Push d5 to gain central space and blunt the b7 bishop instead of trading "
                "passively on c5."
            ),
            "uk_hint": "Штовхніть d5, захоплюючи простір і притуплюючи слона b7.",
            "imbalances": ["space", "initiative"],
            "favored_side": "equal",
            "key_squares": ["d5", "c5", "e5", "b7"],
            "safety_ucis": ["d4d5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d4d5",
                    "refutation_uci": [],
                    "en_label": (
                        "Counter-thrust with d5! grabbing space and attacking e6 while "
                        "blunting the b7 bishop"
                    ),
                    "uk_label": (
                        "Контратакувати ходом d5!, захоплюючи простір і притуплюючи слона "
                        "b7"
                    ),
                    "en_exp": (
                        "d5 is the heart of the Meran—White opens lines against Black's "
                        "uncastled king."
                    ),
                    "uk_exp": (
                        "d5 — серце Мерана: білі відкривають лінії проти нерокірованого "
                        "короля чорних."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["d7c5"],
                    "en_label": (
                        "Capture dxc5 letting Black's d7 knight jump into c5 hitting the "
                        "d3 bishop"
                    ),
                    "uk_label": "Побити dxc5, дозволяючи коню ...Nxc5 атакувати слона d3",
                    "en_exp": (
                        "dxc5 Nxc5 activates Black's knight with tempo and frees the "
                        "entire black army."
                    ),
                    "uk_exp": (
                        "dxc5 Nxc5 виводить чорного коня з темпом і дає чорним чудову гру."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "c1g5",
                    "refutation_uci": ["c5d4"],
                    "en_label": "Pin with Bg5 ignoring Black's central tension on d4",
                    "uk_label": "Зіграти Bg5, ігноруючи напругу на d4",
                    "en_exp": (
                        "Bg5 cxd4 Nxd4 Ne5 gives Black active piece play and targets d3."
                    ),
                    "uk_exp": "Bg5 cxd4 віддає чорним центр і активну фігурну гру.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 6,
            "fen": "r1b1k2r/pp2nppp/2n1p3/q2pP3/2pP4/P1P2N2/2PBBPPP/R2QK2R b KQkq - 1 10",
            "rating": 1450,
            "tags": ["winawer_closed", "trading_to_shift", "wing_play"],
            "en_prompt": (
                "Closed French Winawer. Black locked the queenside with ...c4. Identify "
                "Black's strategic plan."
            ),
            "uk_prompt": (
                "Закритий Вінавер після ...c4. Визначте головний стратегічний план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "With the center locked, Black's c8 bishop is bad—trade it off via "
                "...Bd7-a4 or attack a3!"
            ),
            "uk_hint": (
                "У закритому центрі слон c8 поганий — виведіть його на a4 для тиску на c2 "
                "або активізації!"
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "equal",
            "key_squares": ["a4", "b3", "f4", "h4"],
            "safety_ucis": ["a5a4"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "a5a4",
                    "refutation_uci": [],
                    "en_label": (
                        "Clamp down on the queenside with ...Qa4! (or ...Bd7) freezing c2 "
                        "and targeting a3"
                    ),
                    "uk_label": (
                        "Зафіксувати ферзевий фланг ходом ...Qa4! (або ...Bd7), сковуючи "
                        "c2 і a3"
                    ),
                    "en_exp": (
                        "...Qa4 ties White's pieces to c2 and prepares ...Bd7 and ...O-O-O "
                        "cleanly."
                    ),
                    "uk_exp": (
                        "...Qa4 прив'язує білі фігури до захисту c2 та готує гру на "
                        "ферзевому фланзі."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e8g8",
                    "refutation_uci": ["h2h4"],
                    "en_label": "Castle into White's kingside pawn storm right away",
                    "uk_label": "Одразу рокіруватися на королівський фланг під штурм білих",
                    "en_exp": (
                        "Castling kingside invites h4-h5 and Ng5 against a target with no "
                        "dark-squared bishop."
                    ),
                    "uk_exp": (
                        "Коротка рокіровка без чорнопольного слона підставляє короля під "
                        "штурм h4-h5."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f7f6",
                    "refutation_uci": ["e5f6"],
                    "en_label": (
                        "Open the center with ...f6 while White's bishop pair is waiting "
                        "to pounce"
                    ),
                    "uk_label": "Розкрити центр ходом ...f6 на радість двом слонам білих",
                    "en_exp": (
                        "...f6 exf6 gxf6 opens diagonals for White's bishops while "
                        "exposing Black's king."
                    ),
                    "uk_exp": (
                        "...f6 exf6 відкриває лінії для пари слонів білих проти слабкого "
                        "короля чорних."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 7,
            "fen": "r2qkb1r/p2b1ppp/4pn2/1p6/1npP4/5NP1/PP2PPBP/RNBQ1RK1 b kq - 3 11",
            "rating": 1450,
            "tags": ["catalan_queenside", "trading_to_shift", "outpost"],
            "en_prompt": (
                "Open Catalan. Black grabbed queenside space with ...b5/...c4/...Nb4. "
                "Choose Black's best follow-up."
            ),
            "uk_prompt": (
                "Відкритий Каталон. Чорні захопили простір ...b5/...c4/...Nb4. Оберіть "
                "продовження чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Lock down the d5 square and develop your bishop so White's e4 break "
                "doesn't crush you."
            ),
            "uk_hint": (
                "Закріпіть контроль над d5 і завершіть розвиток перед проривом білих e4."
            ),
            "imbalances": ["space", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["d5", "e4", "c4", "b4"],
            "safety_ucis": ["d7c6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d7c6",
                    "refutation_uci": [],
                    "en_label": (
                        "Contest the long diagonal immediately with ...Bc6! neutralizing "
                        "White's g2 Catalan bishop"
                    ),
                    "uk_label": (
                        "Оскаржити велику діагональ ходом ...Bc6!, нейтралізуючи "
                        "каталонського слона g2"
                    ),
                    "en_exp": (
                        "...Bc6 trades or neutralizes White's strongest piece and cements "
                        "control over d5."
                    ),
                    "uk_exp": (
                        "...Bc6 нейтралізує найсильнішу фігуру білих і цементує поле d5."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f8e7",
                    "refutation_uci": ["f3e5"],
                    "en_label": (
                        "Develop ...Be7 leaving the a8 rook exposed along the h1-a8 "
                        "diagonal"
                    ),
                    "uk_label": "Зіграти ...Be7, залишаючи туру a8 під рентгеном слона g2",
                    "en_exp": (
                        "...Be7 Ne5! hits d7 and a8 simultaneously along the open "
                        "diagonal."
                    ),
                    "uk_exp": (
                        "...Be7 Ne5! використовує рентген по великій діагоналі на a8 і d7."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a7a5",
                    "refutation_uci": ["f3e5"],
                    "en_label": "Push ...a5 ignoring the open h1-a8 diagonal",
                    "uk_label": "Штовхнути ...a5, ігноруючи велику діагональ h1-a8",
                    "en_exp": (
                        "...a5 Ne5! puts unbearable pressure on the long diagonal and d7 "
                        "bishop."
                    ),
                    "uk_exp": "...a5 Ne5! створює критичний тиск по діагоналі h1-a8.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 8,
            "fen": "r1bq1rk1/bpp2ppp/p2p1nn1/4p3/B3P3/2PP1N1P/PP3PP1/R1BQRNK1 b - - 4 11",
            "rating": 1440,
            "tags": ["ruy_anti_berlin", "trading_to_shift", "maneuvering"],
            "en_prompt": (
                "Ruy Lopez Anti-Berlin. Both sides completed knight reroutes (Nf1 vs Ng6). "
                "Pick Black's active plan."
            ),
            "uk_prompt": (
                "Іспанська (Анти-Берлін). Обидві сторони перевели коней. Оберіть активний "
                "план чорних."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Prevent White from getting an unchallenged d4 center—contest the center "
                "or activate ...c6/...d5!"
            ),
            "uk_hint": (
                "Не віддавайте центр без бою — підготуйте ...c6 і ...d5 або активну гру по "
                "лінії e."
            ),
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "equal",
            "key_squares": ["d4", "f4", "e6", "g6"],
            "safety_ucis": ["c7c6"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c7c6",
                    "refutation_uci": [],
                    "en_label": (
                        "Prepare ...d5 (or ...Re8) with ...c6 to meet d4 on equal central "
                        "terms"
                    ),
                    "uk_label": (
                        "Підготувати ...d5 ходом ...c6, зустрічаючи d4 рівноправною "
                        "боротьбою за центр"
                    ),
                    "en_exp": (
                        "...c6 secures b5/d5 and prepares to contest the center before "
                        "White takes over."
                    ),
                    "uk_exp": "...c6 зміцнює d5 і готує своєчасний центральний удар ...d5.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g6f4",
                    "refutation_uci": ["c1f4"],
                    "en_label": (
                        "Jump ...Nf4 prematurely inviting Bxf4 exf4 with a damaged pawn "
                        "structure"
                    ),
                    "uk_label": "Передчасно стрибнути ...Nf4 під розмін Bxf4 exf4",
                    "en_exp": (
                        "...Nf4 Bxf4 exf4 d4! hands White a massive pawn center and leaves "
                        "f4 weak."
                    ),
                    "uk_exp": (
                        "...Nf4 Bxf4 exf4 d4! віддає білим сильний центр і робить f4 "
                        "слабким."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6h5",
                    "refutation_uci": ["f3e5"],
                    "en_label": "Jump ...Nh5 leaving the e5 pawn undefended",
                    "uk_label": "Стрибнути ...Nh5, залишивши пішака e5 без захисту",
                    "en_exp": "...Nh5?? Nxe5 Nxe5 Qxh5 drops a central pawn on the spot!",
                    "uk_exp": "...Nh5?? Nxe5 просто втрачає центрального пішака!",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 9,
            "fen": "r2q1rk1/pb1nbppp/1p3n2/2pp2B1/3P4/2NBPN2/PP3PPP/2RQ1RK1 w - - 0 11",
            "rating": 1450,
            "tags": ["qgd_hanging_pawns", "trading_to_shift", "central_plan"],
            "en_prompt": (
                "QGD Tartakower. Black just created hanging pawns with ...c5. Pick White's "
                "strategic plan."
            ),
            "uk_prompt": (
                "Ферзевий гамбіт. Чорні створили висячі пішаки ходом ...c5. Оберіть "
                "стратегічний план білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Keep tension against the hanging pawns and coordinate your queen/rooks "
                "cleanly before committing."
            ),
            "uk_hint": "Збережіть тиск на висячі пішаки й гармонійно з'єднайте тури.",
            "imbalances": ["pawn_structure", "superior_minor_piece"],
            "favored_side": "equal",
            "key_squares": ["c5", "d5", "e5", "f5"],
            "safety_ucis": ["d1e2"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d1e2",
                    "refutation_uci": [],
                    "en_label": (
                        "Connect rooks with Qe2 (preparing Rfd1 and Ba6 to trade Black's "
                        "prized b7 bishop)"
                    ),
                    "uk_label": (
                        "З'єднати тури ходом Qe2 (готуючи Rfd1 і Ba6 для розміну сильного "
                        "слона b7)"
                    ),
                    "en_exp": (
                        "Qe2 enables Ba6—trading off Black's good b7 bishop strips away "
                        "the hanging pawns' main protector!"
                    ),
                    "uk_exp": (
                        "Qe2 відкриває ідею Ba6: розмін слона b7 позбавляє висячі пішаки "
                        "головного захисника!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4c5",
                    "refutation_uci": ["b6c5"],
                    "en_label": "Capture dxc5 giving Black a dynamic central duo immediately",
                    "uk_label": (
                        "Одразу побити dxc5, створюючи чорним рухливий центральний дует"
                    ),
                    "en_exp": (
                        "Premature dxc5 bxc5 lets Black seize central space with ...Qb6 "
                        "and ...Rfd8."
                    ),
                    "uk_exp": "Передчасне dxc5 bxc5 активізує центральний дует чорних.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "g5f6",
                    "refutation_uci": ["d7f6"],
                    "en_label": "Give up the g5 bishop on f6 for no reason",
                    "uk_label": "Віддати слона g5 на f6 без видимої причини",
                    "en_exp": (
                        "Bxf6 Nxf6 hands Black the bishop pair supporting their hanging "
                        "pawns!"
                    ),
                    "uk_exp": (
                        "Bxf6 Nxf6 дарує чорним пару слонів на підтримку висячих пішаків!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 10,
            "fen": "r1b1k2r/1pqp1ppp/p3pn2/4n3/1b1NP3/2N1BP2/PPPQ2PP/2KR1B1R w kq - 1 10",
            "rating": 1460,
            "tags": ["taimanov_ne5", "trading_to_shift", "prophylaxis"],
            "en_prompt": (
                "Sicilian Taimanov. Black eyes ...Nc4 forking queen and e3 bishop. Choose "
                "White's purposeful move."
            ),
            "uk_prompt": (
                "Тайманов. Чорні загрожують ...Nc4 із вилкою на ферзя й слона e3. Оберіть "
                "точний хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Prevent ...Nc4 or neutralize the pin while keeping your kingside attack "
                "ready."
            ),
            "uk_hint": "Запобіжіть вторгненню ...Nc4 і зміцніть оборону ферзевого флангу.",
            "imbalances": ["superior_minor_piece", "initiative"],
            "favored_side": "equal",
            "key_squares": ["c4", "e5", "b1", "b4"],
            "safety_ucis": ["d4b3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d4b3",
                    "refutation_uci": [],
                    "en_label": (
                        "Retreat Nb3! covering c5/c4 and unblocking the d-file while "
                        "preparing Bd4 or Kb1"
                    ),
                    "uk_label": "Відійти Nb3!, прикриваючи c5 та лінію d і готуючи Bd4 або Kb1",
                    "en_exp": (
                        "Nb3 protects c1/a1 indirectly, eyes c5, and keeps White's pieces "
                        "coordinated."
                    ),
                    "uk_exp": (
                        "Nb3 контролює важливі поля на ферзевому фланзі й координує атаку."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g2g4",
                    "refutation_uci": ["b4c3"],
                    "en_label": "Push g4 ignoring Black's ...Bxc3 and ...Nc4 threats",
                    "uk_label": "Поспішити з g4, ігноруючи загрози на ферзевому фланзі",
                    "en_exp": (
                        "g4 Bxc3 Qxc3 Qxc3 bxc3 allows Black to wreck White's king shelter "
                        "cleanly!"
                    ),
                    "uk_exp": (
                        "g4 Bxc3 Qxc3 Qxc3 bxc3 розбиває пішакове прикриття білого короля!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "a2a3",
                    "refutation_uci": ["b4c3"],
                    "en_label": (
                        "Play a3 forcing ...Bxc3 bxc3 which shatters White's king shelter"
                    ),
                    "uk_label": "Зіграти a3, викликаючи ...Bxc3 із руйнуванням укриття короля",
                    "en_exp": (
                        "a3 Bxc3 Qxc3 Qxc3 bxc3 ruins White's castled king structure for "
                        "free."
                    ),
                    "uk_exp": (
                        "a3 Bxc3 руйнує пішакове прикриття білого короля на ферзевому "
                        "фланзі."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 11,
            "fen": "r2q1rk1/ppp1ppbp/1nn3p1/8/3PP1b1/1QN1BN2/PP3PPP/3RKB1R w K - 7 11",
            "rating": 1460,
            "tags": ["grunfeld_russian", "trading_to_shift", "center_defense"],
            "en_prompt": (
                "Grünfeld Russian System. Black piles onto d4 with ...Nc6 and ...Bg4. Pick "
                "White's principled response."
            ),
            "uk_prompt": (
                "Російська система Грюнфельда. Чорні тиснуть на d4 ходами ...Nc6 і ...Bg4. "
                "Оберіть хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Seize central space with d5 rather than letting Black win d4 or wreck "
                "your kingside."
            ),
            "uk_hint": "Захопіть простір ходом d5, відтісняючи коня c6 і захищаючи центр.",
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["d5", "d4", "c4", "e4"],
            "safety_ucis": ["d4d5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d4d5",
                    "refutation_uci": [],
                    "en_label": (
                        "Advance d5! kicking the c6 knight and securing a massive central "
                        "space advantage"
                    ),
                    "uk_label": (
                        "Просунути d5!, відтісняючи коня c6 і закріплюючи просторову "
                        "перевагу"
                    ),
                    "en_exp": (
                        "d5 stops ...Bxf3/...Nxd4 tricks and clamps down on Black's "
                        "queenside."
                    ),
                    "uk_exp": "d5 зупиняє тактику на d4 і закріплює сильний центр білих.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "f1e2",
                    "refutation_uci": ["g4f3"],
                    "en_label": "Play quietly with Be2 allowing ...Bxf3 gxf3 or ...Nxd4",
                    "uk_label": "Тихо зіграти Be2, дозволяючи ...Bxf3 і тактику на d4",
                    "en_exp": "Be2 Bxf3 Bxf3 Nxd4! snatches the central d4 pawn cleanly.",
                    "uk_exp": "Be2 Bxf3 Bxf3 Nxd4! виграє центрального пішака d4!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "h2h3",
                    "refutation_uci": ["g4f3"],
                    "en_label": "Kick the bishop with h3 inviting ...Bxf3 gxf3",
                    "uk_label": (
                        "Прогнати слона ходом h3, допускаючи руйнування структури ...Bxf3 "
                        "gxf3"
                    ),
                    "en_exp": (
                        "h3 Bxf3 gxf3 shatters White's kingside pawns while d4 stays under "
                        "siege."
                    ),
                    "uk_exp": (
                        "h3 Bxf3 gxf3 псує королівський фланг білих, а тиск на d4 "
                        "зберігається."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_4",
            "idx": 12,
            "fen": "2r1kbnr/pp3ppp/2n1p3/1NppPb2/3P4/4BN2/PqP1BPPP/R2Q1RK1 w k - 2 10",
            "rating": 1460,
            "tags": ["caro_short_qb6", "trading_to_shift", "initiative"],
            "en_prompt": (
                "Caro-Kann Advance ...Qb6/...Qxb2. Black grabbed b2 while uncastled; "
                "White's pieces swarm in!"
            ),
            "uk_prompt": (
                "Каро-Канн із ...Qxb2. Чорні взяли пішака b2 без рокірування; білі фігури "
                "вже поруч. Хід білих."
            ),
            "is_diagnostic": False,
            "en_hint": (
                "Rip open the c-file and dark squares around Black's stranded queen and "
                "uncastled king!"
            ),
            "uk_hint": (
                "Розкрийте центр і ферзевий фланг проти відірваного ферзя й нерокірованого "
                "короля!"
            ),
            "imbalances": ["lead_in_development", "initiative"],
            "favored_side": "w",
            "key_squares": ["c5", "d6", "b5", "a7"],
            "safety_ucis": ["d4c5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d4c5",
                    "refutation_uci": [],
                    "en_label": (
                        "Open lines with dxc5! locking in the d6 outpost and threatening "
                        "Nd6+ / Rb1"
                    ),
                    "uk_label": (
                        "Розкрити лінії ходом dxc5!, закріплюючи поле d6 і загрожуючи Rb1 "
                        "/ Nd6+"
                    ),
                    "en_exp": (
                        "dxc5 gives White's pieces raging open files against Black's "
                        "stranded queen and king."
                    ),
                    "uk_exp": (
                        "dxc5 відкриває лінії для нищівної атаки проти чорного ферзя та "
                        "короля."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "a1b1",
                    "refutation_uci": ["b2c2"],
                    "en_label": "Chase the queen with Rb1 immediately dropping c2",
                    "uk_label": "Одразу напасти Rb1, віддаючи пішака c2",
                    "en_exp": (
                        "Rb1 Qxc2 Qxc2 Bxc2 trades queens and leaves Black cleanly up two "
                        "pawns!"
                    ),
                    "uk_exp": (
                        "Rb1 Qxc2 Qxc2 Bxc2 міняє ферзів і залишає чорних із двома зайвими "
                        "пішаками!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b5d6",
                    "refutation_uci": ["f8d6"],
                    "en_label": (
                        "Jump Nd6+ immediately trading off White's active knight for "
                        "Black's undeveloped f8 bishop"
                    ),
                    "uk_label": (
                        "Одразу стрибнути Nd6+, міняючи активного коня на нерозвиненого "
                        "слона"
                    ),
                    "en_exp": (
                        "dxc5 first keeps Black's king trapped and builds far stronger "
                        "lasting pressure."
                    ),
                    "uk_exp": (
                        "Спершу dxc5 зберігає максимальну напругу й не допомагає чорним "
                        "розвинутися."
                    ),
                },
            ],
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_5",
            "idx": 1,
            "fen": "r4rk1/pp1bbppp/1q2p1n1/n2pP3/2pP4/P1P2N2/1P2BPPP/1RBQRNK1 w - - 12 13",
            "rating": 1440,
            "tags": ["knight_vs_bishop", "closed_center", "sparring"],
            "en_prompt": (
                "Closed-Center Knight vs. Bishop (White): Keep the center locked, maneuver "
                "your knights to active outposts, and outplay Stockfish."
            ),
            "uk_prompt": (
                "Кінь проти слона в закритому центрі (білі): тримайте центр закритим і "
                "переграйте рушій маневрами конів."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_5",
            "idx": 2,
            "fen": (
                "r1b1qrk1/1pp2pbn/n2p2p1/p2Pp2p/2P1P2B/2N2P2/PP1NB1PP/R2Q1RK1 w - - 0 13"
            ),
            "rating": 1450,
            "tags": ["knight_vs_bishop", "closed_chain", "sparring"],
            "en_prompt": (
                "Closed-Center Knight vs. Bishop (White): Keep Black's g7 bishop entombed "
                "behind e5 while exploiting queenside holes."
            ),
            "uk_prompt": (
                "Кінь проти слона в закритому центрі (білі): тримайте слона g7 "
                "заблокованим і тисніть на ферзевому фланзі."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_5",
            "idx": 3,
            "fen": "2rq1rk1/1p2bppp/p1npbn2/4p3/2P1P3/2N5/PPN1BPPP/R1BQ1RK1 w - - 8 12",
            "rating": 1450,
            "tags": ["knight_vs_bishop", "d5_outpost", "sparring"],
            "en_prompt": (
                "Knight Outpost vs. Passive Bishop: Dominate the d5 square and convert "
                "your structural control cleanly."
            ),
            "uk_prompt": (
                "Форпост коня проти пасивного слона: пануйте на d5 і доведіть перевагу до "
                "перемоги."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_5",
            "idx": 4,
            "fen": "r1b2rk1/pp1n3p/2pbpq2/3p1pp1/2PPn3/1P1BPN2/PB2NPPP/R1Q2RK1 w - - 0 12",
            "rating": 1460,
            "tags": ["knight_vs_bishop", "stonewall", "sparring"],
            "en_prompt": (
                "Stonewall Minor-Piece Battle: Trade off Black's good d6 bishop via Ba3 "
                "and dominate with your knights against c8!"
            ),
            "uk_prompt": (
                "Битва легких фігур у Кам'яній стіні: розміняйте хорошого слона d6 через "
                "Ba3 і переграйте чорних!"
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_5",
            "idx": 5,
            "fen": "r1bq1rk1/1pp1n1pp/p1pb1p2/8/2NQP3/4BN2/PPP2PPP/R4RK1 b - - 5 10",
            "rating": 1460,
            "tags": ["bishop_vs_knight", "open_wings", "sparring"],
            "en_prompt": (
                "Open-Board Bishop Battle (Black): Use your sweeping bishop pair across "
                "both wings to outplay White's knights."
            ),
            "uk_prompt": (
                "Відкрита дошка — слони проти конів (чорні): використайте далекобійність "
                "двох слонів на обох флангах."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_5",
            "idx": 6,
            "fen": "r1bq1rk1/1p2bppp/p3pn2/8/PnBP4/2N2N2/1P2QPPP/R1BR2K1 w - - 3 12",
            "rating": 1460,
            "tags": ["bishop_vs_knight", "open_iqp", "sparring"],
            "en_prompt": (
                "Open-Board Bishop Advantage (White): Leverage your active bishops and "
                "central space in this open IQP middlegame."
            ),
            "uk_prompt": (
                "Перевага слонів на відкритій дошці (білі): використайте відкриті "
                "діагоналі та простір в ІФП."
            ),
            "is_diagnostic": False,
            "bot_level": 5,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_5",
            "idx": 7,
            "fen": "rnb2rk1/1pq2pbp/p2ppnp1/8/2PNP3/2NBB3/PP2QPPP/2R2RK1 b - - 5 11",
            "rating": 1470,
            "tags": ["bishop_vs_knight", "two_flanks", "sparring"],
            "en_prompt": (
                "Two-Flank Minor-Piece Sparring: Coordinate your bishops and rooks across "
                "both wings without a single blunder."
            ),
            "uk_prompt": (
                "Спаринг на двох флангах: скоординуйте слонів і тури по всій дошці без "
                "жодного зівка."
            ),
            "is_diagnostic": False,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_5",
            "idx": 8,
            "fen": "r2q1rk1/1ppnbppp/p1b1pn2/6B1/P1QP4/2N2NP1/1P2PPBP/R4RK1 b - - 4 11",
            "rating": 1470,
            "tags": ["bishop_vs_knight", "catalan_open", "sparring"],
            "en_prompt": (
                "Catalan Diagonal Mastery: Maximize your long-range bishops across the "
                "open board against Stockfish Lv 6."
            ),
            "uk_prompt": (
                "Майстерність каталонського слона: реалізуйте далекобійні слони на "
                "відкритій дошці проти Lv 6."
            ),
            "is_diagnostic": False,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_6",
            "idx": 1,
            "fen": (
                "r1bqr1k1/1p1nbppp/p1p1pn2/2Pp2B1/3P4/P1N1PN2/1PQ2PPP/3RKB1R b K - 0 10"
            ),
            "rating": 1460,
            "tags": ["diagnostic_4_2", "bad_bishop", "space"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the side "
                "favored, and choose Black's best plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть перевагу "
                "й оберіть план чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["e5", "c5", "e4", "c8"],
            "safety_ucis": ["e6e5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "e6e5",
                    "refutation_uci": [],
                    "en_label": (
                        "Strike back immediately with ...e5! freeing the c8 bishop and "
                        "challenging White's queenside lock"
                    ),
                    "uk_label": (
                        "Негайно вдарити ...e5!, звільняючи слона c8 і розбиваючи затиск "
                        "білих"
                    ),
                    "en_exp": (
                        "Once White releases central tension with c5, ...e5 is the classic "
                        "thematic counterstrike!"
                    ),
                    "uk_exp": (
                        "Щойно білі знімають напругу ходом c5, ...e5 — класичний "
                        "тематичний контрудар!"
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["b2b4"],
                    "en_label": "Play ...b6 immediately into White's queenside clamp",
                    "uk_label": "Зіграти ...b6 просто під затиск білих на ферзевому фланзі",
                    "en_exp": (
                        "...b6 b4 keeps Black's c8 bishop trapped while White maintains a "
                        "lasting bind."
                    ),
                    "uk_exp": "...b6 b4 залишає слона c8 пасивним під затиском білих.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "h7h6",
                    "refutation_uci": ["g5f4"],
                    "en_label": (
                        "Play slowly with ...h6 allowing White to lock down e5 with Bf4 "
                        "and Bd3"
                    ),
                    "uk_label": (
                        "Повільно зіграти ...h6, дозволяючи білим заблокувати e5 ходом Bf4"
                    ),
                    "en_exp": (
                        "Delaying ...e5 lets White play Bf4 and Bd3, clamping down on e5 "
                        "permanently."
                    ),
                    "uk_exp": (
                        "Затримка з ...e5 дозволяє білим ходом Bf4 назавжди забрати поле "
                        "e5."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_6",
            "idx": 2,
            "fen": "rnb2rk1/2q1bppp/p2ppn1B/1p6/3NP3/1BN3Q1/PPP2PPP/R4RK1 b - - 7 11",
            "rating": 1470,
            "tags": ["diagnostic_4_2", "fischer_sozin", "king_defense"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose Black's only defense."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й знайдіть захист чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "initiative"],
            "favored_side": "w",
            "key_squares": ["g7", "e8", "h6", "d5"],
            "safety_ucis": ["f6e8"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f6e8",
                    "refutation_uci": [],
                    "en_label": (
                        "Defend g7 cleanly with ...Ne8! keeping the pawn shield intact "
                        "against White's bishops"
                    ),
                    "uk_label": (
                        "Надійно захистити g7 ходом ...Ne8!, зберігаючи пішакове прикриття "
                        "короля"
                    ),
                    "en_exp": (
                        "...Ne8 holds g7 without creating dark-square holes and keeps "
                        "...Nc6/...Kh8 available."
                    ),
                    "uk_exp": "...Ne8 тримає g7 без ослаблення чорних полів навколо короля.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "g7g6",
                    "refutation_uci": ["h6f8"],
                    "en_label": "Block the mate threat with ...g6 forgetting the f8 rook",
                    "uk_label": "Закритися від мату ходом ...g6, забувши про туру на f8",
                    "en_exp": "...g6?? Bxf8 drops a full exchange on the spot!",
                    "uk_exp": "...g6?? Bxf8 миттєво втрачає якість!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f6h5",
                    "refutation_uci": ["g3g4"],
                    "en_label": "Attack White's queen with ...Nh5 forgetting g7 is pinned",
                    "uk_label": "Напасти на ферзя ходом ...Nh5",
                    "en_exp": (
                        "...Nh5 Qg4 keeps massive pressure on g7 and h5 simultaneously."
                    ),
                    "uk_exp": "...Nh5 Qg4 створює подвійну загрозу на g7 і коня h5.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_6",
            "idx": 3,
            "fen": "r1bq1rk1/pp1n1pbp/3p2p1/1BpP4/Pn2PP2/2N2N2/1P4PP/R1BQ1RK1 w - - 5 12",
            "rating": 1470,
            "tags": ["diagnostic_4_2", "benoni_four_pawns", "central_space"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose White's best plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["e5", "b4", "c4", "d6"],
            "safety_ucis": ["f1e1"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "f1e1",
                    "refutation_uci": [],
                    "en_label": (
                        "Reinforce the central e5 break with Re1 (supporting e4-e5) while "
                        "Black's knight sits on b4"
                    ),
                    "uk_label": (
                        "Підготувати центральний удар e5 ходом Re1, поки чорний кінь на b4"
                    ),
                    "en_exp": "Re1 prepares e5 with full rook backing right down the e-file.",
                    "uk_exp": (
                        "Re1 готує нищівний прорив e5 із підтримкою тури по вертикалі e."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "e4e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": "Rush e5 immediately before connecting rooks",
                    "uk_label": "Поспішити з e5 ще до виходу тури на e1",
                    "en_exp": (
                        "Re1 first makes e5 dramatically stronger without letting Black "
                        "simplify comfortably."
                    ),
                    "uk_exp": "Спершу Re1 робить прорив e5 набагато потужнішим.",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b5d7",
                    "refutation_uci": ["c8d7"],
                    "en_label": "Trade White's active b5 bishop on d7 voluntarily",
                    "uk_label": "Добровільно віддати активного слона b5 за коня d7",
                    "en_exp": (
                        "Bxd7 Bxd7 gives Black the bishop pair and activates the passive "
                        "c8 bishop for free!"
                    ),
                    "uk_exp": (
                        "Bxd7 Bxd7 дарує чорним пару слонів і миттєво активізує слона c8!"
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_6",
            "idx": 4,
            "fen": "r4rk1/pppqb1pp/2nppn2/4p3/P3P3/3P1N2/1PPN1PPP/R1BQR1K1 w - - 2 10",
            "rating": 1460,
            "tags": ["diagnostic_4_2", "italian_bxe6", "f_file"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose White's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["pawn_structure", "control_of_key_files_squares"],
            "favored_side": "equal",
            "key_squares": ["f4", "d5", "c4", "f8"],
            "safety_ucis": ["c2c3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c2c3",
                    "refutation_uci": [],
                    "en_label": (
                        "Prepare d4 and queenside space (c3, b4, Nc4) while keeping "
                        "Black's f-file controlled"
                    ),
                    "uk_label": (
                        "Підготувати d4 та гру на ферзевому фланзі (c3, b4, Nc4), "
                        "стримуючи лінію f"
                    ),
                    "en_exp": (
                        "c3 restricts ...Nd4 and prepares b4/d4 while Black's doubled "
                        "e-pawns limit their own bishop."
                    ),
                    "uk_exp": (
                        "c3 забирає поле d4 у чорних і готує гармонійну експансію b4/d4."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d3d4",
                    "refutation_uci": ["e5d4"],
                    "en_label": "Push d4 immediately without c3 backing it up",
                    "uk_label": "Штовхнути d4 одразу без підтримки c3",
                    "en_exp": (
                        "d4 exd4 Nxd4 Nxd4 Qxd4 undoubles Black's e-pawns and opens lines "
                        "for Black's rooks!"
                    ),
                    "uk_exp": "d4 exd4 роздвоює пішаки чорних і відкриває їм вертикалі!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f3g5",
                    "refutation_uci": ["h7h6"],
                    "en_label": "Leap Ng5 hunting e6 with a single unsupported piece",
                    "uk_label": "Стрибнути Ng5 на e6 без підтримки інших фігур",
                    "en_exp": (
                        "Ng5 h6 Nf3 wastes two tempi and pushes White's knight backward."
                    ),
                    "uk_exp": "Ng5 h6 просто марнує два темпи.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_6",
            "idx": 5,
            "fen": "r1bq1rk1/pp3ppp/2np1n2/2p1p3/2PP4/2PBP3/P2N1PPP/R1BQ1RK1 w - - 2 10",
            "rating": 1470,
            "tags": ["diagnostic_4_2", "hubner_nimzo", "bishop_pair_vs_structure"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose White's plan."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть план білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "pawn_structure"],
            "favored_side": "equal",
            "key_squares": ["e4", "f4", "d5", "c4"],
            "safety_ucis": ["d4d5"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "d4d5",
                    "refutation_uci": [],
                    "en_label": (
                        "Push d5 Ne7 and prepare f4 to open kingside lines for the bishop "
                        "pair before Black locks c4"
                    ),
                    "uk_label": (
                        "Зіграти d5 Ne7 і готувати f4 для розкриття гри парі слонів на "
                        "королівському фланзі"
                    ),
                    "en_exp": (
                        "d5 kicks c6 away and unlocks White's f4/e4 kingside plan to "
                        "activate both bishops."
                    ),
                    "uk_exp": (
                        "d5 відтісняє коня c6 і відкриває білим план f4 для активізації "
                        "двох слонів."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d4e5",
                    "refutation_uci": ["d6e5"],
                    "en_label": (
                        "Trade dxe5 dxe5 leaving White's c3/c4 pawns permanently crippled"
                    ),
                    "uk_label": "Побити dxe5 dxe5, залишаючи здвоєні пішаки c3/c4 без динаміки",
                    "en_exp": (
                        "dxe5 dxe5 hands Black a dream symmetrical center while White's "
                        "c-pawns stay fatally weak."
                    ),
                    "uk_exp": (
                        "dxe5 dxe5 залишає білих із постійною слабкістю пішаків c без "
                        "компенсації."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f2f4",
                    "refutation_uci": ["e5d4"],
                    "en_label": (
                        "Play f4 immediately letting Black win a central pawn via ...exd4 "
                        "cxd4 ...cxd4"
                    ),
                    "uk_label": "Зіграти f4 одразу під розкриття центру ...exd4",
                    "en_exp": (
                        "f4 exd4 cxd4 cxd4 exposes e3 and leaves White's center crumbling."
                    ),
                    "uk_exp": "f4 exd4 підриває пішак e3 й руйнує центр білих.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_6",
            "idx": 6,
            "fen": "r1b1k2r/1pq1bppp/p1nppn2/8/2B1PP2/1NN1B3/PPP3PP/R2Q1RK1 w kq - 0 11",
            "rating": 1470,
            "tags": ["diagnostic_4_2", "sozin_classical", "bishop_preservation"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and pick White's key prophylactic move."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть хід білих."
            ),
            "is_diagnostic": True,
            "imbalances": ["space", "superior_minor_piece"],
            "favored_side": "w",
            "key_squares": ["d3", "b5", "e5", "c4"],
            "safety_ucis": ["c4d3"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "c4d3",
                    "refutation_uci": [],
                    "en_label": (
                        "Retreat Bd3! keeping the prized light-squared bishop safe from "
                        "...b5/...Na5 trades"
                    ),
                    "uk_label": (
                        "Відвести Bd3!, рятуючи цінного білопольного слона від розміну "
                        "після ...b5/...Na5"
                    ),
                    "en_exp": (
                        "Bd3 aims directly at h7 and anticipates Black's ...b5 queenside "
                        "expansion cleanly."
                    ),
                    "uk_exp": "Bd3 націлюється на h7 і завчасно виходить із-під темпу ...b5.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "d1e2",
                    "refutation_uci": ["b7b5"],
                    "en_label": (
                        "Leave the bishop on c4 allowing ...b5 Bd3 and losing a clean "
                        "tempo"
                    ),
                    "uk_label": "Залишити слона на c4 під темповий накат ...b5",
                    "en_exp": (
                        "Allowing ...b5 forces Bd3 anyway while giving Black free "
                        "queenside space."
                    ),
                    "uk_exp": (
                        "Допускаючи ...b5, білі віддають чорним простір на фланзі з "
                        "темпом."
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "f4f5",
                    "refutation_uci": ["c6e5"],
                    "en_label": (
                        "Push f5 immediately handing Black the dominant e5 square for "
                        "their knight"
                    ),
                    "uk_label": "Штовхнути f5 одразу, даруючи чорному коню ідеальне поле e5",
                    "en_exp": (
                        "f5 Ne5! hits the c4 bishop and plants a monster black knight on "
                        "e5."
                    ),
                    "uk_exp": "f5 Ne5! атакує слона c4 і закріплює могутнього коня на e5.",
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_6",
            "idx": 7,
            "fen": "rn2k2r/ppq1bpp1/2p1pnp1/3p4/2PP4/1QN1PPP1/PP1B3P/R3KB1R b KQkq - 0 11",
            "rating": 1470,
            "tags": ["diagnostic_4_2", "slav_bishop_pair", "counterplay"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose Black's counterplay."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["e4", "c4", "d5", "h2"],
            "safety_ucis": ["b8d7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b8d7",
                    "refutation_uci": [],
                    "en_label": (
                        "Develop ...Nbd7 preparing ...dxc4 and ...e5 or ...c5 to keep "
                        "knights active against the bishops"
                    ),
                    "uk_label": (
                        "Розвинути ...Nbd7, готуючи центральну контргру ...c5 або ...dxc4 "
                        "проти двох слонів"
                    ),
                    "en_exp": (
                        "...Nbd7 connects rooks and prepares timely central breaks before "
                        "White castles safely."
                    ),
                    "uk_exp": (
                        "...Nbd7 завершує розвиток і готує контргру в центрі до "
                        "консолідації білих."
                    ),
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "h8h2",
                    "refutation_uci": ["h1h2"],
                    "en_label": "Sacrifice the rook on h2 hoping for ...Qxg3+",
                    "uk_label": "Пожертвувати туру на h2, сподіваючись на атаку ...Qxg3+",
                    "en_exp": (
                        "...Rxh2 Rxh2 Qxg3+ Rf2 leaves Black simply down a rook for two "
                        "pawns!"
                    ),
                    "uk_exp": "...Rxh2 Rxh2 Qxg3+ Rf2 залишає чорних просто без тури!",
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b7b6",
                    "refutation_uci": ["c4d5"],
                    "en_label": "Weaken the c6 square with ...b6 allowing cxd5 and Rc1",
                    "uk_label": "Послабити поле c6 ходом ...b6 під тиск cxd5 і Rc1",
                    "en_exp": (
                        "...b6 cxd5 opens the c-file straight against Black's queen and "
                        "weak c6 pawn."
                    ),
                    "uk_exp": (
                        "...b6 cxd5 відкриває лінію c просто проти чорного ферзя й пішака "
                        "c6."
                    ),
                },
            ],
        },
        {
            "kind": "tagger",
            "module_id": "im_4_2_6",
            "idx": 8,
            "fen": "r1b1k2r/pppp1ppp/2n5/4p3/1qPP4/3QP3/PP1B1PPP/R3KB1R b KQkq - 0 10",
            "rating": 1480,
            "tags": ["diagnostic_4_2", "english_bishop_pair", "tactical_safety"],
            "en_prompt": (
                "Unlabeled Diagnostic: Tag the top 2 imbalances, evaluate the position, "
                "and choose Black's best move."
            ),
            "uk_prompt": (
                "Діагностика без підказок: визначте 2 головні дисбаланси, оцініть позицію "
                "й оберіть хід чорних."
            ),
            "is_diagnostic": True,
            "imbalances": ["superior_minor_piece", "space"],
            "favored_side": "w",
            "key_squares": ["c3", "d5", "b2", "e5"],
            "safety_ucis": ["b4e7"],
            "plans": [
                {
                    "option_id": "a",
                    "is_correct": True,
                    "candidate_uci": "b4e7",
                    "refutation_uci": [],
                    "en_label": (
                        "Retreat ...Qe7 solidly (avoiding greedy ...Qxb2 Bc3 traps) and "
                        "prepare ...d6/...O-O"
                    ),
                    "uk_label": (
                        "Надійно відійти ...Qe7 (уникаючи пастки ...Qxb2 Bc3) і завершити "
                        "розвиток"
                    ),
                    "en_exp": (
                        "...Qe7 keeps Black's queen safe and solidifies the center against "
                        "White's bishop pair."
                    ),
                    "uk_exp": "...Qe7 зберігає ферзя в безпеці й готує ...d6 і ...O-O.",
                },
                {
                    "option_id": "b",
                    "is_correct": False,
                    "candidate_uci": "b4b2",
                    "refutation_uci": ["d2c3"],
                    "en_label": "Grab the b2 pawn with ...Qxb2 while still uncastled",
                    "uk_label": "Схопити пішака b2 ходом ...Qxb2 при нерокірованому королі",
                    "en_exp": (
                        "...Qxb2 Bc3 Qa3 dxe5 leaves Black's queen offside while White's "
                        "bishop pair dominates!"
                    ),
                    "uk_exp": (
                        "...Qxb2 Bc3 Qa3 dxe5 вимикає чорного ферзя, а два слони білих "
                        "панують по всій дошці!"
                    ),
                },
                {
                    "option_id": "c",
                    "is_correct": False,
                    "candidate_uci": "b4a4",
                    "refutation_uci": ["f1e2"],
                    "en_label": "Park the queen on the edge ...Qa4 away from the kingside",
                    "uk_label": "Відвести ферзя на край дошки ...Qa4",
                    "en_exp": (
                        "On a4 the queen helps nothing while White castles and unleashes "
                        "d5/f4."
                    ),
                    "uk_exp": (
                        "На a4 ферзь стоїть пасивно, дозволяючи білим спокійно розгорнути "
                        "центр."
                    ),
                },
            ],
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_6",
            "idx": 9,
            "fen": "rn1q1rk1/p1p2ppp/bp2pn2/6B1/Q2P4/P4N2/1P2PPPP/R3KB1R b KQ - 3 10",
            "rating": 1470,
            "tags": ["diagnostic_4_2", "bishop_pair", "sparring"],
            "en_prompt": (
                "Diagnostic Minor-Piece Sparring: Convert your strategic position cleanly "
                "against Stockfish Lv 6 with zero hints."
            ),
            "uk_prompt": (
                "Діагностичний спаринг легких фігур: реалізуйте перевагу проти Lv 6 без "
                "жодних підказок."
            ),
            "is_diagnostic": True,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_6",
            "idx": 10,
            "fen": "r1bq1rk1/5ppp/p1np4/1p1Np1b1/P3P3/2P5/1PN2PPP/R2QKB1R b KQ - 0 13",
            "rating": 1480,
            "tags": ["diagnostic_4_2", "knight_outpost", "sparring"],
            "en_prompt": (
                "Diagnostic Minor-Piece Sparring: Outplay Stockfish Lv 6 using your "
                "superior minor piece coordination and zero hints."
            ),
            "uk_prompt": (
                "Діагностичний спаринг легких фігур: переграйте Lv 6 завдяки кращій "
                "координації легких фігур."
            ),
            "is_diagnostic": True,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_6",
            "idx": 11,
            "fen": (
                "r3k2r/pp1bbppp/1q2p1n1/n2pP3/2pP4/P1P2NN1/1P2BPPP/R1BQR1K1 b kq - 11 12"
            ),
            "rating": 1480,
            "tags": ["diagnostic_4_2", "closed_minor_pieces", "sparring"],
            "en_prompt": (
                "Diagnostic Minor-Piece Sparring: Navigate this closed minor-piece battle "
                "cleanly against Stockfish Lv 6."
            ),
            "uk_prompt": (
                "Діагностичний спаринг легких фігур: проведіть закриту стратегічну битву "
                "проти Lv 6 без зівків."
            ),
            "is_diagnostic": True,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
        {
            "kind": "sandbox",
            "module_id": "im_4_2_6",
            "idx": 12,
            "fen": "r1b2rk1/pp1nq1pp/2pbp3/3p1p2/P1PPn3/1PNBPN2/1B3PPP/R1Q2RK1 b - - 0 11",
            "rating": 1480,
            "tags": ["diagnostic_4_2", "good_vs_bad_bishop", "sparring"],
            "en_prompt": (
                "Diagnostic Minor-Piece Sparring: Trade off the opponent's best bishop and "
                "win cleanly against Stockfish Lv 6."
            ),
            "uk_prompt": (
                "Діагностичний спаринг легких фігур: усуньте найкращого слона суперника й "
                "виграйте проти Lv 6."
            ),
            "is_diagnostic": True,
            "bot_level": 6,
            "win_condition": "zero_hang_win",
        },
    ]
