import { useCallback, useEffect, useRef, useState } from 'react';
import { defaultAuthAdapter } from './adapters/firebaseAuthAdapter';
import { defaultApiAdapter } from './adapters/httpApiAdapter';
import { AdminFeedbackShell } from './components/AdminFeedbackShell';
import { LessonCardRunner } from './components/LessonCardRunner';
import { MistakeVaultView } from './components/MistakeVaultView';
import { PlayArenaShell } from './components/PlayArenaShell';
import { PortraitGuard } from './components/PortraitGuard';
import { RoadmapView } from './components/RoadmapView';
import { ScorecardViewShell } from './components/ScorecardViewShell';
import { SignInView } from './components/SignInView';
import { ToastBanner } from './components/ToastBanner';
import { useAppRouter } from './hooks/useAppRouter';
import { useLandscapeGuard } from './hooks/useLandscapeGuard';
import { useToast } from './hooks/useToast';
import { AuthForbiddenError, AuthUnauthorizedError, type ApiPort } from './ports/apiPort';
import {
  AuthCancelledError,
  AuthConfigurationError,
  type AuthPort,
  type AuthState,
} from './ports/authPort';
import type { ChessEnginePort } from './ports/chessEnginePort';
import { COPY } from './shared/i18n';
import {
  DEFAULT_PLAY_ROUTE,
  DEFAULT_ROADMAP_ROUTE,
  type AppRoute,
  type EtudeId,
  type RouteNoticeKey,
} from './shared/routes';
import {
  DEFAULT_VISUAL_AIDS,
  type DebriefNote,
  type Lang,
  type Persona,
  type Scores5D,
  type ToastTone,
  type UserSession,
  type VisualAidsState,
} from './shared/types';

interface AppProps {
  api?: ApiPort;
  auth?: AuthPort;
  engine?: ChessEnginePort;
}

const DEFAULT_USER: UserSession = {
  uid: 'dev-local-player',
  email: 'player@jodachess.local',
  displayName: 'Local Tester',
  isAdmin: true,
};

export function App({
  api = defaultApiAdapter,
  auth = defaultAuthAdapter,
  engine,
}: AppProps) {
  const [lang, setLang] = useState<Lang>('en');
  const [persona, setPersona] = useState<Persona>('academy');
  const [visualAids, setVisualAids] = useState<VisualAidsState>(DEFAULT_VISUAL_AIDS);
  const [user, setUser] = useState<UserSession>(DEFAULT_USER);
  const [authState, setAuthState] = useState<AuthState>(() => auth.getState());
  const [authInitialized, setAuthInitialized] = useState<boolean>(false);
  const [isSigningIn, setIsSigningIn] = useState<boolean>(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const [solvedEtudes, setSolvedEtudes] = useState<EtudeId[]>([]);
  const [lastSavedGameId, setLastSavedGameId] = useState<string | null>(null);
  const [debriefNotesByGameId, setDebriefNotesByGameId] = useState<
    Record<string, readonly DebriefNote[]>
  >({});

  const pendingRouteRef = useRef<AppRoute | null>(null);
  const langRef = useRef<Lang>(lang);
  langRef.current = lang;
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

  // Initialize AuthPort and subscribe to auth state / ID-token transitions
  useEffect(() => {
    let active = true;
    const unsubscribe = auth.subscribe((nextState) => {
      if (active) {
        setAuthState(nextState);
      }
    });
    void auth
      .initialize()
      .then((initialState) => {
        if (active) {
          setAuthState(initialState);
          setAuthInitialized(true);
        }
      })
      .catch((err: unknown) => {
        // Refs #26: Never swallow auth initialization failures silently.
        console.error('[JodaChess Auth] initialize() rejected:', err);
        if (active) {
          const fallback = auth.getState();
          setAuthState(
            fallback.status === 'loading'
              ? { ...fallback, status: 'unauthenticated' }
              : fallback,
          );
          setAuthError(err instanceof Error ? err.message : COPY[langRef.current].signinFailed);
          setAuthInitialized(true);
        }
      });
    return () => {
      active = false;
      unsubscribe();
    };
  }, [auth]);

  // Enforce upfront Google Sign-In gate when AUTH_PROVIDER=firebase
  const requiresFirebaseGate =
    authState.provider === 'firebase' && authState.status !== 'authenticated';

  useEffect(() => {
    if (authState.provider === 'firebase' && authState.status === 'unauthenticated') {
      if (route.name !== 'signin') {
        pendingRouteRef.current = route;
        navigate({ name: 'signin' }, { replace: true });
      }
    }
  }, [authState.provider, authState.status, navigate, route]);

  // Sync user profile via /api/me whenever authenticated (upserts Firestore users/{uid})
  useEffect(() => {
    if (!authInitialized) {
      return;
    }
    if (authState.provider === 'firebase' && authState.status !== 'authenticated') {
      return;
    }
    let active = true;
    void api
      .getMe()
      .then((loadedUser) => {
        if (!active) {
          return;
        }
        setUser(loadedUser);
        setAuthError(null);
        if (authState.provider === 'firebase' && route.name === 'signin' && !isSigningIn) {
          const target = pendingRouteRef.current ?? DEFAULT_PLAY_ROUTE;
          pendingRouteRef.current = null;
          navigate(target, { replace: true });
        }
      })
      .catch((err: unknown) => {
        if (!active) {
          return;
        }
        if (err instanceof AuthForbiddenError) {
          setAuthError(COPY[lang].signinNotAllowed);
          void auth.signOut();
          navigate({ name: 'signin' }, { replace: true });
          return;
        }
        if (err instanceof AuthUnauthorizedError && authState.provider === 'firebase') {
          void auth.signOut();
          navigate({ name: 'signin' }, { replace: true });
        }
      });
    return () => {
      active = false;
    };
  }, [
    api,
    auth,
    authInitialized,
    authState.identity?.uid,
    authState.provider,
    authState.status,
    isSigningIn,
    lang,
    navigate,
    route.name,
  ]);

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
    setAuthError(null);
    setIsSigningIn(true);
    try {
      await auth.signInWithGoogle();
      const loadedUser = await api.getMe();
      setUser(loadedUser);
      const toastMsg =
        auth.provider === 'firebase'
          ? t.toasts.signedInGoogle(loadedUser.email)
          : t.toasts.signedIn;
      showToast(toastMsg, 'success');
      const target = pendingRouteRef.current ?? DEFAULT_PLAY_ROUTE;
      pendingRouteRef.current = null;
      navigate(target);
    } catch (err: unknown) {
      if (err instanceof AuthCancelledError) {
        showToast(t.signinCancelled, 'info');
      } else if (err instanceof AuthForbiddenError) {
        setAuthError(t.signinNotAllowed);
        await auth.signOut();
      } else if (err instanceof AuthConfigurationError) {
        setAuthError(t.signinConfigMissing);
      } else {
        console.error('[JodaChess Auth] Google Sign-In failed:', err);
        const detail =
          err instanceof Error && err.message.trim() ? ` (${err.message.trim()})` : '';
        setAuthError(`${t.signinFailed}${detail}`);
      }
    } finally {
      setIsSigningIn(false);
    }
  };

  const handleSignOut = () => {
    setAuthError(null);
    pendingRouteRef.current = null;
    void auth.signOut();
    setUser(DEFAULT_USER);
    showToast(t.toasts.signedOut, 'info');
    navigate({ name: 'signin' });
  };

  const handleMissingGame = useCallback(() => {
    showToast(COPY[lang].toasts.routeNotices.missingGame, 'warning');
    navigate(DEFAULT_PLAY_ROUTE, { replace: true });
  }, [lang, navigate, showToast]);

  const handleMissingModule = useCallback(() => {
    showToast(COPY[langRef.current].toasts.routeNotices.missingModule, 'warning');
    navigate(DEFAULT_ROADMAP_ROUTE, { replace: true });
  }, [navigate, showToast]);

  const handlePulseSaved = () => {
    showToast(t.toasts.pulseSubmitted, 'success');
    navigate(DEFAULT_PLAY_ROUTE);
  };

  const handlePulseError = () => {
    showToast(t.toasts.pulseError, 'error');
  };

  const handleGameSaved = useCallback(
    (gameId: string, scores5d: Scores5D, debriefNotes: readonly DebriefNote[]) => {
      setLastSavedGameId(gameId);
      setUser((prev) => ({ ...prev, latestScores5d: scores5d }));
      if (debriefNotes.length > 0) {
        setDebriefNotesByGameId((prev) => ({ ...prev, [gameId]: debriefNotes }));
      }
      showToast(COPY[lang].toasts.gameSaved, 'success');
      navigate({ name: 'scorecard', gameId });
    },
    [lang, navigate, showToast],
  );

  return (
    <>
      {isPortraitBlocked ? (
        <PortraitGuard t={t} lang={lang} onToggleLang={handleToggleLang} />
      ) : requiresFirebaseGate || route.name === 'signin' ? (
        <SignInView
          t={t}
          lang={lang}
          authProvider={authState.provider}
          isLoadingSession={authState.provider === 'firebase' && authState.status === 'loading'}
          isSubmitting={isSigningIn}
          configMissing={authState.provider === 'firebase' && !authState.configReady}
          errorMessage={authError ?? authState.initError ?? null}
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
          lastSavedGameId={lastSavedGameId}
          onEtudeSolved={handleEtudeSolved}
          onGameSaved={handleGameSaved}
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
          lang={lang}
          gameId={route.gameId}
          api={api}
          debriefNotes={debriefNotesByGameId[route.gameId] ?? []}
          onToggleLang={handleToggleLang}
          onPlayAgain={() => navigate(DEFAULT_PLAY_ROUTE)}
          onMissingGame={handleMissingGame}
          onPulseSaved={handlePulseSaved}
          onPulseError={handlePulseError}
        />
      ) : route.name === 'roadmap' ? (
        <RoadmapView
          t={t}
          lang={lang}
          selectedPhase={route.phase}
          api={api}
          onSelectPhase={(phase) => navigate({ name: 'roadmap', phase })}
          onOpenModule={(moduleId, tab = 'lesson') =>
            navigate({ name: 'learn', moduleId, tab })
          }
          onOpenMistakeVault={(moduleId) =>
            navigate(moduleId ? { name: 'mistakeVault', moduleId } : { name: 'mistakeVault' })
          }
          onToggleLang={handleToggleLang}
          onBackToBoard={() => navigate(DEFAULT_PLAY_ROUTE)}
        />
      ) : route.name === 'learn' ? (
        <LessonCardRunner
          t={t}
          lang={lang}
          moduleId={route.moduleId}
          tab={route.tab}
          visualAids={visualAids}
          api={api}
          engine={engine}
          onChangeTab={(tab) => navigate({ name: 'learn', moduleId: route.moduleId, tab })}
          onToggleLang={handleToggleLang}
          onBackToRoadmap={(phase = 'phase_1') => navigate({ name: 'roadmap', phase })}
          onBackToBoard={() => navigate(DEFAULT_PLAY_ROUTE)}
          onOpenModule={(nextModuleId, nextTab = 'lesson') =>
            navigate({ name: 'learn', moduleId: nextModuleId, tab: nextTab })
          }
          onOpenMistakeVault={(moduleId) =>
            navigate(moduleId ? { name: 'mistakeVault', moduleId } : { name: 'mistakeVault' })
          }
          onMissingModule={handleMissingModule}
          onNotify={(msg: string, tone: ToastTone = 'info') => showToast(msg, tone)}
        />
      ) : route.name === 'mistakeVault' ? (
        <MistakeVaultView
          t={t}
          lang={lang}
          moduleIdFilter={route.moduleId}
          visualAids={visualAids}
          api={api}
          onClearModuleFilter={() => navigate({ name: 'mistakeVault' })}
          onOpenModule={(nextModuleId, nextTab = 'practice') =>
            navigate({ name: 'learn', moduleId: nextModuleId, tab: nextTab })
          }
          onBackToRoadmap={(phase = 'phase_2') => navigate({ name: 'roadmap', phase })}
          onBackToBoard={() => navigate(DEFAULT_PLAY_ROUTE)}
          onToggleLang={handleToggleLang}
          onNotify={(msg: string, tone: ToastTone = 'info') => showToast(msg, tone)}
        />
      ) : (
        <AdminFeedbackShell
          t={t}
          lang={lang}
          filter={route.filter}
          fromDate={route.fromDate}
          limit={route.limit}
          api={api}
          onChangeFilter={(nextFilter) =>
            navigate({
              name: 'admin',
              filter: nextFilter,
              ...(route.fromDate ? { fromDate: route.fromDate } : {}),
              ...(route.limit !== undefined ? { limit: route.limit } : {}),
            })
          }
          onChangeQuery={(next) =>
            navigate({
              name: 'admin',
              filter: next.filter,
              ...(next.fromDate ? { fromDate: next.fromDate } : {}),
              ...(next.limit !== undefined && next.limit !== 25 ? { limit: next.limit } : {}),
            })
          }
          onToggleLang={handleToggleLang}
          onBackToBoard={() => navigate(DEFAULT_PLAY_ROUTE)}
          onOpenScorecard={(gameId) => navigate({ name: 'scorecard', gameId })}
          onNotify={(msg: string, tone: ToastTone = 'info') => showToast(msg, tone)}
        />
      )}
      <ToastBanner toast={toast} t={t} onDismiss={dismissToast} />
    </>
  );
}

export default App;
