import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { Lang } from '../shared/types';
import { APP_VERSION } from '../shared/version';

interface PortraitGuardProps {
  t: CopyDictionary;
  lang: Lang;
  onToggleLang: () => void;
}

export function PortraitGuard({ t, lang, onToggleLang }: PortraitGuardProps) {
  return (
    <section
      id={ANCHORS.portraitGuard}
      aria-label={t.guardAria}
      className="flex min-h-dvh w-full flex-col items-center justify-center gap-4 bg-slate-950/95 px-6 py-8 text-center"
    >
      <div
        aria-hidden="true"
        className="portrait-tilt-icon flex h-12 w-16 items-center justify-center rounded-lg border-2 border-sky-400 text-2xl text-sky-300"
      >
        📱
      </div>
      <h1 className="max-w-xs text-lg font-bold text-slate-50">{t.guardTitle}</h1>
      <p className="max-w-xs text-sm leading-relaxed text-slate-300">{t.guardDesc}</p>
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onToggleLang}
          aria-label={t.switchLangAria}
          className="min-h-11 rounded-lg border border-slate-600 bg-slate-800 px-4 text-xs font-bold text-slate-100 hover:bg-slate-700"
        >
          {lang.toUpperCase()}
        </button>
        <span className="rounded-full border border-slate-700 bg-slate-900 px-3 py-1 text-xs font-semibold text-slate-400">
          v{APP_VERSION}
        </span>
      </div>
    </section>
  );
}
