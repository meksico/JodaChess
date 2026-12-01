import type { AuthProviderMode } from '../ports/authPort';
import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { Lang } from '../shared/types';
import { APP_VERSION } from '../shared/version';

interface SignInViewProps {
  t: CopyDictionary;
  lang: Lang;
  authProvider?: AuthProviderMode;
  isLoadingSession?: boolean;
  isSubmitting?: boolean;
  configMissing?: boolean;
  errorMessage?: string | null;
  onToggleLang: () => void;
  onSignIn: () => void;
}

export function SignInView({
  t,
  lang,
  authProvider = 'dev',
  isLoadingSession = false,
  isSubmitting = false,
  configMissing = false,
  errorMessage = null,
  onToggleLang,
  onSignIn,
}: SignInViewProps) {
  const buttonDisabled = isLoadingSession || isSubmitting || configMissing;
  const activeAlert = configMissing ? t.signinConfigMissing : errorMessage;

  return (
    <main
      id={ANCHORS.signinView}
      aria-label={t.signinAria}
      className="flex h-dvh w-full items-center justify-center bg-gradient-to-br from-slate-950 via-slate-900 to-blue-950 px-4 py-3"
    >
      <div className="grid w-full max-w-3xl grid-cols-1 items-center gap-4 sm:grid-cols-[1.15fr_0.85fr] sm:gap-6">
        <div className="min-w-0 space-y-2">
          <div className="inline-flex flex-wrap items-center gap-2 rounded-full border border-sky-500/30 bg-sky-500/10 px-2.5 py-0.5 text-[11px] font-bold text-sky-300">
            <span>♟️ JodaChess</span>
            <span>v{APP_VERSION}</span>
            <span className="text-slate-400">·</span>
            <span data-testid="signin-provider-badge">{t.signinModeBadge[authProvider]}</span>
          </div>
          <h1 className="text-[clamp(1.05rem,2.5vw,1.65rem)] font-extrabold leading-tight text-slate-50">
            {t.signinHeading}
          </h1>
          <p className="text-[clamp(0.75rem,1.4vw,0.9rem)] leading-snug text-slate-300">
            {t.signinSub}
          </p>
          <ul className="space-y-1 text-[clamp(0.72rem,1.3vw,0.82rem)] text-slate-200">
            {t.signinBullets.map((bullet) => (
              <li key={bullet} className="flex items-start gap-1.5">
                <span aria-hidden="true" className="text-emerald-400">
                  ✓
                </span>
                <span>{bullet}</span>
              </li>
            ))}
          </ul>
        </div>

        <section
          id={ANCHORS.signinViewCard}
          aria-label={t.signinCardTitle}
          className="flex min-w-0 flex-col gap-3 rounded-2xl border border-slate-700/70 bg-slate-800/90 p-4 shadow-xl"
        >
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-xs font-bold text-slate-100">{t.signinCardTitle}</h2>
            <button
              type="button"
              onClick={onToggleLang}
              aria-label={t.switchLangAria}
              className="min-h-8 rounded-lg border border-slate-600 bg-slate-700/80 px-2.5 text-[11px] font-bold text-slate-100 hover:bg-slate-600"
            >
              {lang === 'en' ? 'EN / UK' : 'UK / EN'}
            </button>
          </div>
          <button
            type="button"
            onClick={onSignIn}
            disabled={buttonDisabled}
            aria-busy={isLoadingSession || isSubmitting}
            className="flex min-h-11 w-full items-center justify-center gap-2.5 rounded-xl bg-white px-4 py-2 text-xs font-bold text-slate-900 shadow-md hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <span aria-hidden="true" className="text-sm font-black text-sky-600">
              G
            </span>
            <span>
              {isLoadingSession
                ? t.signinLoading
                : isSubmitting
                  ? t.signinSubmitting
                  : t.googleLabel}
            </span>
          </button>
          {activeAlert ? (
            <p
              role="alert"
              data-testid="signin-error-alert"
              className="rounded-lg border border-rose-500/40 bg-rose-950/60 px-2.5 py-1.5 text-[11px] leading-snug text-rose-200"
            >
              {activeAlert}
            </p>
          ) : null}
          <p className="text-center text-[11px] text-slate-400">{t.signinQuota}</p>
        </section>
      </div>
    </main>
  );
}
