import { AlertTriangle, BrainCircuit, RotateCcw } from 'lucide-react';
import type { LoadedCatalog, LoadProgress } from '../data/loadCatalog';
import { t } from '../i18n/translations';
import type { Lang } from '../types/catalog';

export function LoadingView({ lang }: { lang: Lang }) {
  return (
    <div className="relative max-w-[1360px] mx-auto px-4 sm:px-8 py-12 space-y-6" aria-busy="true">
      <div className="text-center space-y-2">
        <BrainCircuit className="w-8 h-8 mx-auto animate-pulse" style={{ color: 'var(--accent-primary)' }} aria-hidden="true" />
        <h2 className="text-base font-semibold">{t(lang, 'loadingTitle')}</h2>
        <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
          {t(lang, 'loadingDesc')}
        </p>
      </div>
      <div className="space-y-3 max-w-4xl mx-auto">
        {Array.from({ length: 6 }).map((_, i) => (
          <div
            key={i}
            className="h-24 rounded-2xl border animate-pulse"
            style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-default)' }}
          />
        ))}
      </div>
    </div>
  );
}

export function ErrorView({ lang, message, onRetry }: { lang: Lang; message: string; onRetry: () => void }) {
  return (
    <div
      role="alert"
      className="relative max-w-lg mx-auto my-16 p-8 rounded-3xl border text-center space-y-3"
      style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-default)' }}
    >
      <AlertTriangle className="w-8 h-8 mx-auto" style={{ color: 'var(--accent-amber)' }} aria-hidden="true" />
      <h2 className="text-base font-semibold">{t(lang, 'errorTitle')}</h2>
      <p className="text-xs font-mono-num break-words" style={{ color: 'var(--text-muted)' }}>
        {message}
      </p>
      <button
        type="button"
        onClick={onRetry}
        className="press px-5 h-10 rounded-full text-[13px] font-semibold cursor-pointer hover:opacity-90"
        style={{ backgroundColor: 'var(--accent-primary)', color: 'var(--accent-primary-fg)' }}
      >
        {t(lang, 'retry')}
      </button>
    </div>
  );
}

/** Shown above the list while the rest of the catalog arrives in the background. */
export function RestLoading({
  lang,
  catalog,
  progress,
  failed,
  onRetry,
}: {
  lang: Lang;
  catalog: LoadedCatalog;
  progress: LoadProgress | null;
  failed: boolean;
  onRetry: () => void;
}) {
  if (catalog.complete) return null;
  const total = catalog.meta.total_repos;
  const pct = Math.round((100 * (progress?.loaded ?? catalog.repos.length)) / total);
  return (
    <div
      role="status"
      className="mb-3 rounded-2xl border px-4 py-3 text-[13px]"
      style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-default)', color: 'var(--text-secondary)' }}
    >
      {failed ? (
        <span className="flex flex-wrap items-center gap-x-3 gap-y-1">
          <span>{t(lang, 'loadRestFailed', { loaded: catalog.repos.length })}</span>
          <button type="button" onClick={onRetry} className="font-semibold underline underline-offset-4 cursor-pointer">
            {t(lang, 'retry')}
          </button>
        </span>
      ) : (
        <>
          <span className="flex items-baseline justify-between gap-3">
            <span>{t(lang, 'loadingRest', { loaded: catalog.repos.length, total })}</span>
            <span className="font-mono-num text-[12px]">{pct}%</span>
          </span>
          <span aria-hidden="true" className="mt-2 block h-1 overflow-hidden rounded-full" style={{ backgroundColor: 'var(--accent-primary-soft)' }}>
            <span className="block h-full rounded-full transition-[width] duration-300" style={{ width: `${pct}%`, backgroundColor: 'var(--accent-link)' }} />
          </span>
        </>
      )}
    </div>
  );
}

export function EmptyView({ lang, onReset, note }: { lang: Lang; onReset: () => void; note?: string }) {
  return (
    <div
      role="status"
      className="p-10 sm:p-14 rounded-3xl border text-center space-y-3"
      style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-default)' }}
    >
      <BrainCircuit className="w-8 h-8 mx-auto" style={{ color: 'var(--text-muted)' }} aria-hidden="true" />
      <h3 className="text-sm font-semibold">{t(lang, 'emptyTitle')}</h3>
      <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
        {note ?? t(lang, 'emptyDesc')}
      </p>
      <button
        type="button"
        onClick={onReset}
        className="press inline-flex items-center gap-1.5 px-4 h-10 rounded-full text-[13px] font-semibold cursor-pointer hover:opacity-90"
        style={{ backgroundColor: 'var(--accent-primary)', color: 'var(--accent-primary-fg)' }}
      >
        <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
        <span>{t(lang, 'resetFilters')}</span>
      </button>
    </div>
  );
}
