import { ANCHORS } from '../shared/anchors';
import type { CopyDictionary } from '../shared/i18n';
import type { ToastMessage } from '../shared/types';

interface ToastBannerProps {
  toast: ToastMessage | null;
  t: CopyDictionary;
  onDismiss: () => void;
}

const TONE_CLASSES: Record<ToastMessage['tone'], string> = {
  info: 'border-sky-400 bg-slate-950/95 text-slate-50',
  success: 'border-emerald-400 bg-slate-950/95 text-emerald-50',
  warning: 'border-amber-400 bg-slate-950/95 text-amber-50',
  error: 'border-rose-400 bg-slate-950/95 text-rose-50',
};

export function ToastBanner({ toast, t, onDismiss }: ToastBannerProps) {
  if (!toast) {
    return null;
  }

  return (
    <div
      id={ANCHORS.toastBanner}
      role="status"
      aria-live="polite"
      className={`fixed bottom-2.5 left-1/2 z-50 flex max-w-[92vw] -translate-x-1/2 items-center gap-2.5 rounded-full border px-3.5 py-1.5 text-xs font-semibold shadow-2xl ${TONE_CLASSES[toast.tone]}`}
    >
      <span className="truncate">{toast.message}</span>
      <button
        type="button"
        onClick={onDismiss}
        aria-label={t.dismissNotification}
        className="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-slate-700/70 text-[11px] font-bold text-slate-100 hover:bg-slate-600"
      >
        ✕
      </button>
    </div>
  );
}
