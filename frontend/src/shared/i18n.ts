import type { BlunderReason } from '../domain/calibrator';
import type { TradeOutcome } from '../domain/chessTypes';
import type { EtudeId, RouteNoticeKey, SparringLevel } from './routes';
import type { Lang, Persona, VisualAidsState } from './types';

export interface EtudeMeta {
  id: EtudeId;
  title: string;
  objective: string;
  fen: string;
}

export interface CopyDictionary {
  guardAria: string;
  guardTitle: string;
  guardDesc: string;
  signinAria: string;
  signinHeading: string;
  signinSub: string;
  signinBullets: readonly string[];
  signinCardTitle: string;
  googleLabel: string;
  signinQuota: string;
  playArenaAria: string;
  scenarioAria: string;
  sparringOption: string;
  materialLabel: string;
  formatMaterialBalance: (balance: number) => string;
  formatAdPill: (
    square: string,
    attackers: number,
    defenders: number,
    outcome: TradeOutcome,
    netTradeValue: number,
  ) => string;
  visualAidsSettings: string;
  aidsBtn: string;
  aidsTitle: string;
  closeVisualAids: string;
  aidLabels: Record<keyof VisualAidsState, string>;
  chessboardAria: string;
  capturedPiecesAria: string;
  dismissAdPillAria: string;
  adPillSample: string;
  coachCornerAria: string;
  coachNames: Record<Persona, string>;
  switchPersonaAria: string;
  switchLangAria: string;
  cycleDifficultyAria: string;
  accountMenuAria: string;
  closeAccountMenuAria: string;
  navScorecard: string;
  navAdmin: string;
  navSignout: string;
  sparringObjective: string;
  coachWelcome: Record<Persona, string>;
  hintBtn: string;
  whyBtn: string;
  rewindBtn: string;
  rewindMoveBtn: string;
  finishBtn: string;
  keepMoveBtn: string;
  newGameBtn: string;
  blunderTitle: string;
  formatBlunderSummary: (
    moveSan: string,
    cpDelta: number,
    reasons: readonly BlunderReason[],
    hangingSquares: readonly string[],
  ) => string;
  formatBlunderSuggestion: (bestMoveSan: string | null, bestMoveUci: string) => string;
  statusEvaluating: string;
  statusAiThinking: string;
  formatAiMoveFeed: (moveSan: string, level: SparringLevel) => string;
  formatRewindFeed: (moveSan: string | null) => string;
  gameOverOutcomes: Record<'white_win' | 'black_win' | 'draw', string>;
  scorecardAria: string;
  scorecardTitle: string;
  playAgainBtn: string;
  bestMoveLbl: string;
  turningPtLbl: string;
  pulseTitle: string;
  pulseSub: string;
  pulseEasy: string;
  pulseRight: string;
  pulseHard: string;
  pulseNoteLabel: string;
  pulseNotePlaceholder: string;
  submitPulseBtn: string;
  dimLabels: {
    material: string;
    tactics: string;
    calculation: string;
    kingSafety: string;
    tempo: string;
  };
  adminAria: string;
  adminTitle: string;
  fltAll: string;
  fltConfusing: string;
  fltPulses: string;
  backBoard: string;
  kpiSessions: string;
  kpiHelpful: string;
  kpiRight: string;
  kpiConfused: string;
  dismissNotification: string;
  etudes: Record<EtudeId, EtudeMeta>;
  toasts: {
    signedIn: string;
    signedOut: string;
    aidToggled: (label: string, enabled: boolean) => string;
    langSwitched: string;
    personaSwitched: (name: string) => string;
    levelChanged: (level: number) => string;
    pulseSubmitted: string;
    coachScaffoldHint: string;
    engineHint: (moveSan: string | null, moveUci: string) => string;
    engineNoMoves: string;
    engineError: string;
    blunderDetected: (moveSan: string) => string;
    rewindSuccess: (moveSan: string | null) => string;
    rewindUnavailable: string;
    newGameStarted: string;
    aiError: string;
    routeNotices: Record<RouteNoticeKey, string>;
  };
}

export const COPY: Record<Lang, CopyDictionary> = {
  en: {
    guardAria: 'Orientation Guard',
    guardTitle: 'Rotate your phone to landscape',
    guardDesc:
      'JodaChess uses a side-by-side board and AI coach layout so you never scroll away from the pieces.',
    signinAria: 'Sign In',
    signinHeading: 'JodaChess — Your Open-Mind AI Coach',
    signinSub:
      'Learn piece values, safe captures, and real street intuition with an AI mentor that thinks out loud.',
    signinBullets: [
      'Live piece values (1/3/3/5/9) & hanging-piece danger halos',
      'Plain-language commentary + visual tactical arrows',
      '5 beginner micro-etudes + gentle Street Sparring',
    ],
    signinCardTitle: 'Tester Sign-In (v0.1 POC)',
    googleLabel: 'Continue with Google',
    signinQuota: 'Free POC access · Saves your 5D progress & feedback',
    playArenaAria: 'Play Arena',
    scenarioAria: 'Select Mode or Etude',
    sparringOption: 'Mode B: Street Sparring (Standard)',
    materialLabel: 'Even (0)',
    formatMaterialBalance: (balance) => {
      if (balance > 0) {
        return `You +${balance}`;
      }
      if (balance < 0) {
        return `Coach +${Math.abs(balance)}`;
      }
      return 'Even (0)';
    },
    formatAdPill: (square, attackers, defenders, outcome, netTradeValue) => {
      const outcomeLabels: Record<TradeOutcome, string> = {
        safe: 'Safe',
        free_capture: 'Free capture',
        winning_capture: 'Winning capture',
        even_trade: 'Even trade',
        losing_capture: 'Losing capture',
      };
      const deltaSuffix =
        netTradeValue !== 0
          ? ` (${netTradeValue > 0 ? `+${netTradeValue}` : netTradeValue})`
          : '';
      return `${square}: ${attackers}A vs ${defenders}D · ${outcomeLabels[outcome]}${deltaSuffix}`;
    },
    visualAidsSettings: 'Visual Aids Settings',
    aidsBtn: 'Aids',
    aidsTitle: 'Beginner Visual Aids',
    closeVisualAids: 'Close Visual Aids',
    aidLabels: {
      values: '1/3/3/5/9 Piece Values',
      halos: 'Danger Halos (Hanging)',
      arrows: 'Coach Tactical Arrows',
      ad: 'Attacker vs Defender Pill',
      sound: 'Tactile Sound Effects',
    },
    chessboardAria: 'Chessboard',
    capturedPiecesAria: 'Captured opponent pieces',
    dismissAdPillAria: 'Dismiss square inspection',
    adPillSample: 'Inspect square: 1 Attacker vs 1 Defender (Even trade)',
    coachCornerAria: "Coach's Corner",
    coachNames: {
      academy: 'Academy Coach',
      hustler: 'Park Hustler',
    },
    switchPersonaAria: 'Switch Coach Persona',
    switchLangAria: 'Switch Language',
    cycleDifficultyAria: 'Cycle Difficulty',
    accountMenuAria: 'Account Menu',
    closeAccountMenuAria: 'Close Account Menu',
    navScorecard: '5D Scorecard & Pulse',
    navAdmin: 'Admin Feedback Dashboard',
    navSignout: 'Sign Out',
    sparringObjective: 'Street Sparring: play a full game with live Open-Mind coaching.',
    coachWelcome: {
      academy:
        'Welcome to the board! Tap any square to inspect attackers vs defenders, or toggle your visual aids above.',
      hustler:
        'Alright rookie, eyes on the board. Count your guards before you swing—this park rewards sharp eyes!',
    },
    hintBtn: 'Hint',
    whyBtn: 'Why?',
    rewindBtn: 'Rewind',
    rewindMoveBtn: 'Rewind Move',
    finishBtn: 'Finish',
    keepMoveBtn: 'Keep Move',
    newGameBtn: 'New Game',
    blunderTitle: 'Blunder Alert',
    formatBlunderSummary: (moveSan, cpDelta, reasons, hangingSquares) => {
      if (reasons.includes('allows_mate_in_1')) {
        return `${moveSan} allows checkmate in 1 move. Want to take it back?`;
      }
      if (reasons.includes('hanging_piece') && hangingSquares.length > 0) {
        const sqText = hangingSquares.join(', ');
        return `${moveSan} leaves a piece undefended on ${sqText} (${cpDelta} cp).`;
      }
      return `${moveSan} drops material or advantage (${cpDelta} cp).`;
    },
    formatBlunderSuggestion: (bestMoveSan, bestMoveUci) =>
      bestMoveSan
        ? `Safer idea: ${bestMoveSan} (${bestMoveUci})`
        : `Safer idea: ${bestMoveUci}`,
    statusEvaluating: 'Checking your move…',
    statusAiThinking: 'Coach is thinking…',
    formatAiMoveFeed: (moveSan, level) => `Coach played ${moveSan} (Lv${level}).`,
    formatRewindFeed: (moveSan) =>
      moveSan ? `Rewound ${moveSan} — try another move.` : 'Position restored.',
    gameOverOutcomes: {
      white_win: 'Checkmate! You win the sparring game.',
      black_win: 'Checkmate — Coach wins this round.',
      draw: 'Game drawn.',
    },
    scorecardAria: '5D Skill Scorecard',
    scorecardTitle: 'Post-Game 5D Skill Scorecard',
    playAgainBtn: 'Play Again',
    bestMoveLbl: 'Best Move',
    turningPtLbl: 'Biggest Turning Point',
    pulseTitle: '5-Second Session Pulse',
    pulseSub: 'How did the coach & difficulty feel in this session?',
    pulseEasy: 'Too easy',
    pulseRight: 'Just right',
    pulseHard: 'Brain fried',
    pulseNoteLabel: 'Optional 1-line note',
    pulseNotePlaceholder: 'e.g. Loved the danger halos on my queen!',
    submitPulseBtn: 'Save Pulse & Continue',
    dimLabels: {
      material: 'Material Discipline',
      tactics: 'Tactical Vision',
      calculation: 'Calculation Depth',
      kingSafety: 'King Safety & Defense',
      tempo: 'Tempo & Initiative',
    },
    adminAria: 'Admin Feedback Dashboard',
    adminTitle: 'Tester Feedback & Transcript Review',
    fltAll: 'All',
    fltConfusing: 'Confusing',
    fltPulses: 'Pulses',
    backBoard: 'Back to Board',
    kpiSessions: 'Feedback Events',
    kpiHelpful: 'Helpful Rate',
    kpiRight: 'Just Right Pulses',
    kpiConfused: 'Confusing Flags',
    dismissNotification: 'Dismiss notification',
    etudes: {
      'etude-1': {
        id: 'etude-1',
        title: 'Etude 1: Free Lunch',
        objective: 'Spot and capture the undefended Black Rook (+5).',
        fen: '6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1',
      },
      'etude-2': {
        id: 'etude-2',
        title: 'Etude 2: Count Before You Bite',
        objective: 'Check attackers vs defenders on d5 before capturing.',
        fen: '6k1/5ppp/2p1p3/3r4/6b1/4N3/3Q1PPP/6K1 w - - 0 1',
      },
      'etude-3': {
        id: 'etude-3',
        title: 'Etude 3: Save Your Queen',
        objective: 'Move your Queen off the g7 Bishop diagonal to safety.',
        fen: '6k1/5pbp/6p1/8/3Q4/8/5PPP/6K1 w - - 0 1',
      },
      'etude-4': {
        id: 'etude-4',
        title: 'Etude 4: Back-Rank Rescue',
        objective: 'Spot the back-rank mate threat on e8.',
        fen: '6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1',
      },
      'etude-5': {
        id: 'etude-5',
        title: 'Etude 5: Your First Fork',
        objective: 'Fork King and Rook with your Knight from c7.',
        fen: 'r3k3/5pp1/8/3N4/8/8/5PPP/6K1 w - - 0 1',
      },
    },
    toasts: {
      signedIn: 'Signed in as local tester (offline dev mode).',
      signedOut: 'Signed out to Sign-In Gate.',
      aidToggled: (label, enabled) => `${label}: ${enabled ? 'ON' : 'OFF'}`,
      langSwitched: 'Interface switched to English (EN).',
      personaSwitched: (name) => `Coach persona switched to ${name}.`,
      levelChanged: (level) => `Sparring difficulty set to Lv${level}.`,
      pulseSubmitted: '5-second session pulse saved!',
      coachScaffoldHint: 'Engine & live move worker will activate in the next milestone (#10).',
      engineHint: (moveSan, moveUci) =>
        moveSan ? `Hint: ${moveSan} (${moveUci})` : `Hint: ${moveUci}`,
      engineNoMoves: 'No legal moves available in this position.',
      engineError: 'Engine hint failed — please try again.',
      blunderDetected: (moveSan) =>
        `Blunder alert on ${moveSan} — tap Rewind to try again.`,
      rewindSuccess: (moveSan) =>
        moveSan ? `Rewound ${moveSan} to prior position.` : 'Rewound to prior position.',
      rewindUnavailable: 'Nothing to rewind yet.',
      newGameStarted: 'Started a fresh Street Sparring game.',
      aiError: 'Coach engine hit an error — tap Rewind or try again.',
      routeNotices: {
        invalidEtude: 'Unknown etude ID — loaded Etude 1 instead.',
        missingGame: 'Scorecard game was not found — returned to Play Arena.',
        unknownRoute: 'Route not found — returned to Play Arena.',
      },
    },
  },
  uk: {
    guardAria: 'Контроль орієнтації екрана',
    guardTitle: 'Поверніть телефон горизонтально',
    guardDesc:
      'JodaChess показує дошку та AI-тренера поруч, щоб ви бачили фігури та підказки без прокрутки.',
    signinAria: 'Вхід у систему',
    signinHeading: 'JodaChess — Ваш відкритий AI-тренер',
    signinSub:
      'Вивчайте цінність фігур, безпечні взяття та тактичну інтуїцію з наставником, який пояснює кожен крок.',
    signinBullets: [
      'Підказки цінності фігур (1/3/3/5/9) і ореоли небезпеки',
      'Прості пояснення + стрілки тактики на дошці',
      '5 навчальних етюдів + спокійна тренувальна партія',
    ],
    signinCardTitle: 'Вхід тестера (v0.1 POC)',
    googleLabel: 'Продовжити з Google',
    signinQuota: 'Безкоштовний POC-доступ · Зберігає 5D прогрес і відгуки',
    playArenaAria: 'Ігрова арена',
    scenarioAria: 'Обрати режим або етюд',
    sparringOption: 'Режим B: Вуличний спаринг (Стандарт)',
    materialLabel: 'Рівно (0)',
    formatMaterialBalance: (balance) => {
      if (balance > 0) {
        return `Ви +${balance}`;
      }
      if (balance < 0) {
        return `Тренер +${Math.abs(balance)}`;
      }
      return 'Рівно (0)';
    },
    formatAdPill: (square, attackers, defenders, outcome, netTradeValue) => {
      const outcomeLabels: Record<TradeOutcome, string> = {
        safe: 'Безпечно',
        free_capture: 'Вільне взяття',
        winning_capture: 'Вигідне взяття',
        even_trade: 'Рівний розмін',
        losing_capture: 'Програшне взяття',
      };
      const deltaSuffix =
        netTradeValue !== 0
          ? ` (${netTradeValue > 0 ? `+${netTradeValue}` : netTradeValue})`
          : '';
      return `${square}: ${attackers}А vs ${defenders}З · ${outcomeLabels[outcome]}${deltaSuffix}`;
    },
    visualAidsSettings: 'Налаштування підказок',
    aidsBtn: 'Підказки',
    aidsTitle: 'Візуальні підказки новачка',
    closeVisualAids: 'Закрити налаштування підказок',
    aidLabels: {
      values: 'Цінність фігур (1/3/3/5/9)',
      halos: 'Ореоли загрози (незахищені)',
      arrows: 'Стрілки тактики тренера',
      ad: 'Лічильник Атака / Захист',
      sound: 'Звукові ефекти ходів',
    },
    chessboardAria: 'Шахова дошка',
    capturedPiecesAria: 'Захоплені фігури суперника',
    dismissAdPillAria: 'Закрити перевірку клітинки',
    adPillSample: 'Перевірка клітинки: 1 Атака проти 1 Захисту (Рівний розмін)',
    coachCornerAria: 'Куточок тренера',
    coachNames: {
      academy: 'Тренер Академії',
      hustler: 'Парковий Майстер',
    },
    switchPersonaAria: 'Змінити стиль тренера',
    switchLangAria: 'Змінити мову',
    cycleDifficultyAria: 'Змінити складність',
    accountMenuAria: 'Меню акаунта',
    closeAccountMenuAria: 'Закрити меню акаунта',
    navScorecard: '5D-картка навичок і пульс',
    navAdmin: 'Панель відгуків (Admin)',
    navSignout: 'Вийти',
    sparringObjective: 'Вуличний спаринг: зіграйте партію з живим коментарем тренера.',
    coachWelcome: {
      academy:
        'Вітаю за дошкою! Натисніть на клітинку для перевірки атак і захисту або налаштуйте підказки зліва.',
      hustler:
        'Ну що, новачку, дивись уважно на дошку. Рахуй захисників перед тим, як бити!',
    },
    hintBtn: 'Підказка',
    whyBtn: 'Чому?',
    rewindBtn: 'Назад',
    rewindMoveBtn: 'Повернути хід',
    finishBtn: 'Фініш',
    keepMoveBtn: 'Залишити хід',
    newGameBtn: 'Нова партія',
    blunderTitle: 'Обережно: позіх!',
    formatBlunderSummary: (moveSan, cpDelta, reasons, hangingSquares) => {
      if (reasons.includes('allows_mate_in_1')) {
        return `Хід ${moveSan} дозволяє мат в 1 хід. Повернути позицію?`;
      }
      if (reasons.includes('hanging_piece') && hangingSquares.length > 0) {
        const sqText = hangingSquares.join(', ');
        return `Хід ${moveSan} залишає фігуру без захисту на ${sqText} (${cpDelta} cp).`;
      }
      return `Хід ${moveSan} втрачає матеріал або перевагу (${cpDelta} cp).`;
    },
    formatBlunderSuggestion: (bestMoveSan, bestMoveUci) =>
      bestMoveSan
        ? `Надійніший хід: ${bestMoveSan} (${bestMoveUci})`
        : `Надійніший хід: ${bestMoveUci}`,
    statusEvaluating: 'Перевіряю ваш хід…',
    statusAiThinking: 'Тренер думає…',
    formatAiMoveFeed: (moveSan, level) => `Тренер зіграв ${moveSan} (Lv${level}).`,
    formatRewindFeed: (moveSan) =>
      moveSan ? `Скасовано ${moveSan} — спробуйте інший хід.` : 'Позицію відновлено.',
    gameOverOutcomes: {
      white_win: 'Мат! Ви перемогли у спарингу.',
      black_win: 'Мат — тренер переміг у цій партії.',
      draw: 'Партія завершилась унічию.',
    },
    scorecardAria: '5D-картка навичок',
    scorecardTitle: 'Післяматчева 5D-картка навичок',
    playAgainBtn: 'Зіграти ще',
    bestMoveLbl: 'Найкращий хід',
    turningPtLbl: 'Ключовий момент',
    pulseTitle: '5-секундний пульс сесії',
    pulseSub: 'Як відчувалися складність та пояснення тренера?',
    pulseEasy: 'Занадто легко',
    pulseRight: 'Саме те',
    pulseHard: 'Мозок кипить',
    pulseNoteLabel: 'Коротка нотатка (необовʼязково)',
    pulseNotePlaceholder: 'напр. Сподобалися ореоли загрози для ферзя!',
    submitPulseBtn: 'Зберегти відгук',
    dimLabels: {
      material: 'Дисципліна матеріалу',
      tactics: 'Тактичне бачення',
      calculation: 'Глибина розрахунку',
      kingSafety: 'Безпека короля',
      tempo: 'Темп і ініціатива',
    },
    adminAria: 'Панель відгуків адміністратора',
    adminTitle: 'Відгуки тестерів та аналіз коментарів',
    fltAll: 'Усі',
    fltConfusing: 'Незрозумілі',
    fltPulses: 'Пульси',
    backBoard: 'До дошки',
    kpiSessions: 'Події відгуку',
    kpiHelpful: 'Частка корисних',
    kpiRight: 'Пульсів «Саме те»',
    kpiConfused: 'Прапорців «Незрозуміло»',
    dismissNotification: 'Закрити сповіщення',
    etudes: {
      'etude-1': {
        id: 'etude-1',
        title: 'Етюд 1: Безкоштовний обід',
        objective: 'Знайдіть і заберіть незахищену туру чорних (+5).',
        fen: '6k1/5ppp/8/4r3/2N5/8/5PPP/6K1 w - - 0 1',
      },
      'etude-2': {
        id: 'etude-2',
        title: 'Етюд 2: Рахуй перед взяттям',
        objective: 'Перевірте баланс атак і захисту на d5 перед взяттям.',
        fen: '6k1/5ppp/2p1p3/3r4/6b1/4N3/3Q1PPP/6K1 w - - 0 1',
      },
      'etude-3': {
        id: 'etude-3',
        title: 'Етюд 3: Врятуй ферзя',
        objective: 'Відведіть ферзя з небезпечної діагоналі слона g7.',
        fen: '6k1/5pbp/6p1/8/3Q4/8/5PPP/6K1 w - - 0 1',
      },
      'etude-4': {
        id: 'etude-4',
        title: 'Етюд 4: Удар по 8-й горизонталі',
        objective: 'Знайдіть матову загрозу по останній горизонталі на e8.',
        fen: '6k1/r4ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1',
      },
      'etude-5': {
        id: 'etude-5',
        title: 'Етюд 5: Перша вилка конем',
        objective: 'Поставте вилку королю та турі конем з c7.',
        fen: 'r3k3/5pp1/8/3N4/8/8/5PPP/6K1 w - - 0 1',
      },
    },
    toasts: {
      signedIn: 'Вхід виконано як локальний тестер (офлайн-режим).',
      signedOut: 'Вихід виконано на екран входу.',
      aidToggled: (label, enabled) => `${label}: ${enabled ? 'УВІМК' : 'ВИМК'}`,
      langSwitched: 'Мову інтерфейсу змінено на українську (UK).',
      personaSwitched: (name) => `Стиль тренера змінено на «${name}».`,
      levelChanged: (level) => `Складність спарингу змінено на Lv${level}.`,
      pulseSubmitted: '5-секундний відгук збережено!',
      coachScaffoldHint: 'Рушій та живі ходи активуються у наступній історії (#10).',
      engineHint: (moveSan, moveUci) =>
        moveSan ? `Підказка: ${moveSan} (${moveUci})` : `Підказка: ${moveUci}`,
      engineNoMoves: 'У цій позиції немає легальних ходів.',
      engineError: 'Помилка рушія підказки — спробуйте ще раз.',
      blunderDetected: (moveSan) =>
        `Позіх на ході ${moveSan} — натисніть «Назад», щоб переходити.`,
      rewindSuccess: (moveSan) =>
        moveSan ? `Хід ${moveSan} скасовано.` : 'Попередню позицію відновлено.',
      rewindUnavailable: 'Поки що нічого скасовувати.',
      newGameStarted: 'Розпочато нову партію вуличного спарингу.',
      aiError: 'Збій рушія тренера — натисніть «Назад» або спробуйте знову.',
      routeNotices: {
        invalidEtude: 'Невідомий номер етюду — відкрито Етюд 1.',
        missingGame: 'Партію не знайдено — повернення на ігрову арену.',
        unknownRoute: 'Сторінку не знайдено — повернення на ігрову арену.',
      },
    },
  },
};
