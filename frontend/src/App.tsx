import { useCallback, useState } from 'react';
import { defaultApiAdapter } from './adapters/httpApiAdapter';
import { AdminFeedbackShell } from './components/AdminFeedbackShell';
import { PlayArenaShell } from './components/PlayArenaShell';
import { PortraitGuard } from './components/PortraitGuard';
import { ScorecardViewShell } from './components/ScorecardViewShell';
import { SignInView } from './components/SignInView';
import { ToastBanner } from './components/ToastBanner';
import { useAppRouter } from './hooks/useAppRouter';
import { useLandscapeGuard } from './hooks/useLandscapeGuard';
import { useToast } from './hooks/useToast';
import type { ApiPort } from './ports/apiPort';
import type { ChessEnginePort } from './ports/chessEnginePort';
import { COPY } from './shared/i18n';
import { DEFAULT_PLAY_ROUTE, type EtudeId, type RouteNoticeKey } from './shared/routes';
import {
  DEFAULT_VISUAL_AIDS,
  type Lang,
  type Persona,
  type ToastTone,
  type UserSession,
  type VisualAidsState,
} from './shared/types';

interface AppProps {
  api?: ApiPort;
  engine?: ChessEnginePort;
}

const DEFAULT_USER: UserSession = {
  uid: 'dev-local-player',
  email: 'player@jodachess.local',
  displayName: 'Local Tester',
  isAdmin: true,
};

export function App({ api = defaultApiAdapter, engine }: AppProps) {
  const [lang, setLang] = useState<Lang>('en');
  const [persona, setPersona] = useState<Persona>('academy');
  const [visualAids, setVisualAids] = useState<VisualAidsState>(DEFAULT_VISUAL_AIDS);
  const [user, setUser] = useState<UserSession>(DEFAULT_USER);
  const [solvedEtudes, setSolvedEtudes] = useState<EtudeId[]>([]);

  const isPortraitBlocked = useLandscapeGuard();
  const { toast, showToast, dismissToast } = useToast();
  const t = COPY[lang];

  const handleEtudeSolved = useCallback((id: EtudeId) => {
    setSolvedEtudes((prev) => (prev.includes(id) ? prev : [...prev, id]));
  }, []);

  const handleRouteNotice = useCallback(
    (notice: RouteNoticeKey) => {
      showToast(COPY[lang].toasts.routeNotices[notice], 'warning');
    },
    [lang, showToast],
  );

  const { route, navigate } = useAppRouter(handleRouteNotice);

  const handleToggleLang = () => {
    const nextLang: Lang = lang === 'en' ? 'uk' : 'en';
    setLang(nextLang);
    showToast(COPY[nextLang].toasts.langSwitched, 'info');
  };

  const handleTogglePersona = () => {
    const nextPersona: Persona = persona === 'academy' ? 'hustler' : 'academy';
    setPersona(nextPersona);
    showToast(t.toasts.personaSwitched(t.coachNames[nextPersona]), 'info');
  };

  const handleToggleVisualAid = (key: keyof VisualAidsState) => {
    setVisualAids((prev) => {
      const nextValue = !prev[key];
      showToast(t.toasts.aidToggled(t.aidLabels[key], nextValue), 'info');
      return { ...prev, [key]: nextValue };
    });
  };

  const handleSignIn = async () => {
    const loadedUser = await api.getMe();
    setUser(loadedUser);
    showToast(t.toasts.signedIn, 'success');
    navigate(DEFAULT_PLAY_ROUTE);
  };

  const handleSignOut = () => {
    showToast(t.toasts.signedOut, 'info');
    navigate({ name: 'signin' });
  };

  const handleMissingGame = useCallback(() => {
    showToast(COPY[lang].toasts.routeNotices.missingGame, 'warning');
    navigate(DEFAULT_PLAY_ROUTE, { replace: true });
  }, [lang, navigate, showToast]);

  const handlePulseSaved = () => {
    showToast(t.toasts.pulseSubmitted, 'success');
    navigate(DEFAULT_PLAY_ROUTE);
  };

  return (
    <>
      {isPortraitBlocked ? (
        <PortraitGuard t={t} lang={lang} onToggleLang={handleToggleLang} />
      ) : route.name === 'signin' ? (
        <SignInView
          t={t}
          lang={lang}
          onToggleLang={handleToggleLang}
          onSignIn={() => void handleSignIn()}
        />
      ) : route.name === 'play' ? (
        <PlayArenaShell
          t={t}
          lang={lang}
          persona={persona}
          visualAids={visualAids}
          route={route}
          user={user}
          api={api}
          engine={engine}
          solvedEtudes={solvedEtudes}
          onEtudeSolved={handleEtudeSolved}
          onNavigate={(next) => navigate(next)}
          onToggleLang={handleToggleLang}
          onTogglePersona={handleTogglePersona}
          onToggleVisualAid={handleToggleVisualAid}
          onSignOut={handleSignOut}
          onNotify={(msg: string, tone: ToastTone = 'info') => showToast(msg, tone)}
        />
      ) : route.name === 'scorecard' ? (
        <ScorecardViewShell
          t={t}
          gameId={route.gameId}
          api={api}
          onPlayAgain={() => navigate(DEFAULT_PLAY_ROUTE)}
          onMissingGame={handleMissingGame}
          onPulseSaved={handlePulseSaved}
        />
      ) : (
        <AdminFeedbackShell
          t={t}
          filter={route.filter}
          api={api}
          onChangeFilter={(nextFilter) => navigate({ name: 'admin', filter: nextFilter })}
          onBackToBoard={() => navigate(DEFAULT_PLAY_ROUTE)}
        />
      )}
      <ToastBanner toast={toast} t={t} onDismiss={dismissToast} />
    </>
  );
}

export default App;
