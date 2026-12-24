import { useEffect, useRef, useState } from 'react';
import { ArrowUpRight, Check, Link2, Scale, X } from 'lucide-react';
import { getBilingualDescription } from '../data/bilingualDesc';
import type { LoadedCatalog } from '../data/loadCatalog';
import { formatGb, formatParams } from '../data/modelSize';
import { safeHttpUrl } from '../data/safeUrl';
import { t } from '../i18n/translations';
import type { Lang, RepoRecord } from '../types/catalog';
import { metricLabel } from './MetricValue';
import { RepoName } from './RepoRow';

interface CompareProps {
  repos: RepoRecord[];
  catalog: LoadedCatalog;
  lang: Lang;
  open: boolean;
  onOpen: () => void;
  onClose: () => void;
  onRemove: (fullName: string) => void;
  onClear: () => void;
  onInspect: (repo: RepoRecord) => void;
}

/** Tray that follows the page while entries are being picked. */
export function CompareTray({ repos, lang, onOpen, onRemove, onClear }: CompareProps) {
  if (repos.length === 0) return null;
  return (
    <div className="fixed inset-x-0 bottom-0 z-40 flex justify-center px-3 pb-3 pointer-events-none">
      <div
        role="region"
        aria-label={t(lang, 'compareTitle')}
        className="pointer-events-auto flex w-full max-w-3xl items-center gap-2 rounded-2xl border p-2 pl-3"
        style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-strong)', boxShadow: 'var(--shadow-pop)' }}
      >
        <ul className="flex min-w-0 flex-1 gap-1.5 overflow-x-auto">
          {repos.map((r) => (
            <li key={r.fullNameLower} className="shrink-0">
              <button
                type="button"
                onClick={() => onRemove(r.fullName)}
                aria-label={`${t(lang, 'removeFromCompare')}: ${r.fullName}`}
                className="press inline-flex h-8 max-w-[11rem] items-center gap-1 rounded-full border px-2.5 text-[12px] font-medium cursor-pointer"
                style={{ borderColor: 'var(--border-default)', color: 'var(--text-primary)' }}
              >
                <span className="truncate">{r.fullName.slice(r.fullName.lastIndexOf('/') + 1)}</span>
                <X className="w-3 h-3 shrink-0" aria-hidden="true" />
              </button>
            </li>
          ))}
        </ul>
        <button
          type="button"
          onClick={onClear}
          className="press hidden sm:inline-flex h-9 items-center px-2.5 text-[12px] cursor-pointer hover:underline underline-offset-4"
          style={{ color: 'var(--text-muted)' }}
        >
          {t(lang, 'clearAll')}
        </button>
        <button
          type="button"
          disabled={repos.length < 2}
          onClick={onOpen}
          className="press inline-flex h-9 shrink-0 items-center gap-1.5 rounded-full px-4 text-[13px] font-semibold cursor-pointer disabled:cursor-not-allowed disabled:opacity-50"
          style={{ backgroundColor: 'var(--accent-primary)', color: 'var(--accent-primary-fg)' }}
        >
          <Scale className="w-3.5 h-3.5" aria-hidden="true" />
          {repos.length < 2 ? t(lang, 'comparePickMore') : `${t(lang, 'compareNow')} (${repos.length})`}
        </button>
      </div>
    </div>
  );
}

interface Row {
  label: string;
  cell: (r: RepoRecord) => React.ReactNode;
  /** Bigger is better: the best value among comparable entries is marked. */
  score?: (r: RepoRecord) => number;
}

export function CompareDialog({ repos, catalog, lang, open, onClose, onRemove, onInspect }: CompareProps) {
  const closeRef = useRef<HTMLButtonElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!open) return;
    const prevFocus = document.activeElement as HTMLElement | null;
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    closeRef.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
      if (e.key !== 'Tab' || !panelRef.current) return;
      const els = panelRef.current.querySelectorAll<HTMLElement>('a[href], button:not([disabled])');
      if (els.length === 0) return;
      const first = els[0];
      const last = els[els.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => {
      document.body.style.overflow = prevOverflow;
      window.removeEventListener('keydown', onKey);
      prevFocus?.focus();
    };
  }, [open, onClose]);

  if (!open || repos.length === 0) return null;
  const zh = lang === 'zh';
  // Stars, likes and votes are different units: only entries that share one are ranked against each other
  const sameMetric = repos.every((r) => r.metric === repos[0].metric);
  const popcount = (n: number) => {
    let c = 0;
    for (let v = n >>> 0; v; v &= v - 1) c++;
    return c;
  };

  const rows: Row[] = [
    {
      label: t(lang, 'cmpWhat'),
      cell: (r) => {
        const d = getBilingualDescription(r, catalog, catalog.descZhMap);
        return <span className="text-[12px] leading-relaxed">{(zh ? d.zh || d.en : d.en || d.zh) || '—'}</span>;
      },
    },
    { label: t(lang, 'platformLabel'), cell: (r) => (zh ? r.platformNameZh : r.platformNameEn) },
    {
      label: t(lang, 'cmpPopularity'),
      cell: (r) => (r.stars > 0 ? `${r.stars.toLocaleString()} ${metricLabel(r.metric, lang)}` : '—'),
      score: sameMetric ? (r) => r.stars : undefined,
    },
    { label: t(lang, 'cmpQuality'), cell: (r) => r.quality.toFixed(1), score: (r) => r.quality },
    {
      label: t(lang, 'cmpUpdated'),
      cell: (r) => (r.pushedDays < 9000 ? (r.pushedDays === 0 ? t(lang, 'today') : `${r.pushedDays}${t(lang, 'daysAgo')}`) : '—'),
      score: (r) => -r.pushedDays,
    },
    { label: t(lang, 'cmpRelease'), cell: (r) => r.releaseTag || '—' },
    { label: t(lang, 'createdLabel'), cell: (r) => r.createdDate || '—' },
    { label: t(lang, 'cmpLicense'), cell: (r) => r.license || t(lang, 'cmpLicenseUnknown') },
    { label: t(lang, 'languageFacet'), cell: (r) => r.language },
    {
      label: t(lang, 'cmpSubfields'),
      cell: (r) => (
        <ul className="space-y-0.5 text-[12px]">
          {r.subIdxs.slice(0, 4).map((i) => {
            const s = catalog.subcategories[i];
            return s ? <li key={s.id}>{zh ? s.name_zh : s.name_en}</li> : null;
          })}
        </ul>
      ),
    },
    {
      label: t(lang, 'cmpChannels'),
      cell: (r) => String(popcount(r.srcMask)),
      score: (r) => popcount(r.srcMask),
    },
    { label: t(lang, 'installCommand'), cell: (r) => <code className="text-[11px] break-all">{r.installCmd || '—'}</code> },
  ];
  if (repos.some((r) => r.maxParams > 0)) {
    rows.splice(3, 0, {
      label: t(lang, 'modelSizeLabel'),
      cell: (r) =>
        r.maxParams > 0
          ? `${r.minParams === r.maxParams ? formatParams(r.maxParams) : `${formatParams(r.minParams)}–${formatParams(r.maxParams)}`} · Q4 ≈ ${formatGb(r.memGbQ4)}`
          : '—',
    });
  }

  const share = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // clipboard blocked: the address bar already holds the same link
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center sm:p-6" role="dialog" aria-modal="true" aria-label={t(lang, 'compareTitle')}>
      <div className="fixed inset-0 bg-black/40 backdrop-blur-[2px]" onClick={onClose} aria-hidden="true" />
      <div
        ref={panelRef}
        className="relative z-10 flex max-h-[92dvh] w-full max-w-5xl flex-col rounded-t-3xl sm:rounded-3xl border"
        style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-default)', boxShadow: 'var(--shadow-pop)' }}
      >
        <div className="flex items-center justify-between gap-3 border-b p-4 sm:px-6" style={{ borderColor: 'var(--border-default)' }}>
          <h2 className="font-display text-xl">{t(lang, 'compareTitle')}</h2>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={share}
              className="press inline-flex h-9 items-center gap-1.5 rounded-full border px-3.5 text-[13px] font-medium cursor-pointer hover:bg-[var(--accent-primary-soft)]"
              style={{ borderColor: 'var(--border-default)', color: 'var(--text-secondary)' }}
            >
              {copied ? <Check className="w-3.5 h-3.5" aria-hidden="true" /> : <Link2 className="w-3.5 h-3.5" aria-hidden="true" />}
              {t(lang, copied ? 'copied' : 'copyLink')}
            </button>
            <button
              ref={closeRef}
              type="button"
              onClick={onClose}
              aria-label={t(lang, 'close')}
              className="press rounded-full border p-2 cursor-pointer hover:bg-[var(--accent-primary-soft)]"
              style={{ borderColor: 'var(--border-default)', color: 'var(--text-secondary)' }}
            >
              <X className="w-4 h-4" aria-hidden="true" />
            </button>
          </div>
        </div>

        <div className="overflow-auto overscroll-contain">
          <table className="w-full border-collapse text-left text-[13px]" style={{ minWidth: `${7 + repos.length * 11}rem` }}>
            <thead className="sticky top-0 z-10" style={{ backgroundColor: 'var(--bg-surface)' }}>
              <tr className="border-b" style={{ borderColor: 'var(--border-default)' }}>
                <td className="w-28 p-3 sm:pl-6" />
                {repos.map((r) => {
                  const href = safeHttpUrl(r.url);
                  return (
                    <th key={r.fullNameLower} scope="col" className="p-3 align-top font-semibold">
                      <div className="flex items-start justify-between gap-2">
                        <button type="button" onClick={() => onInspect(r)} className="break-all text-left cursor-pointer hover:underline underline-offset-4">
                          <RepoName fullName={r.fullName} query="" />
                        </button>
                        <span className="flex shrink-0 items-center gap-1" style={{ color: 'var(--text-muted)' }}>
                          {href && (
                            <a href={href} target="_blank" rel="noopener noreferrer" aria-label={`${t(lang, 'openLink')}: ${r.fullName}`} className="p-0.5">
                              <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
                            </a>
                          )}
                          <button
                            type="button"
                            onClick={() => onRemove(r.fullName)}
                            aria-label={`${t(lang, 'removeFromCompare')}: ${r.fullName}`}
                            className="p-0.5 cursor-pointer"
                          >
                            <X className="w-3.5 h-3.5" aria-hidden="true" />
                          </button>
                        </span>
                      </div>
                    </th>
                  );
                })}
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => {
                const scores = row.score ? repos.map(row.score) : [];
                const best = scores.length > 1 ? Math.max(...scores) : NaN;
                const tie = scores.filter((s) => s === best).length === scores.length;
                return (
                  <tr key={row.label} className="border-b last:border-0" style={{ borderColor: 'var(--border-default)' }}>
                    <th scope="row" className="p-3 sm:pl-6 align-top text-[12px] font-medium" style={{ color: 'var(--text-muted)' }}>
                      {row.label}
                    </th>
                    {repos.map((r, i) => {
                      const wins = !tie && scores[i] === best;
                      return (
                        <td
                          key={r.fullNameLower}
                          className="p-3 align-top"
                          style={{ color: wins ? 'var(--text-primary)' : 'var(--text-secondary)', fontWeight: wins ? 650 : 400 }}
                        >
                          <span className="inline-flex items-start gap-1.5">
                            <span className="min-w-0">{row.cell(r)}</span>
                            {wins && (
                              <Check className="mt-0.5 w-3.5 h-3.5 shrink-0" style={{ color: 'var(--accent-teal)' }} aria-label={t(lang, 'cmpBest')} />
                            )}
                          </span>
                        </td>
                      );
                    })}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <p className="border-t p-4 sm:px-6 text-[12px]" style={{ borderColor: 'var(--border-default)', color: 'var(--text-muted)' }}>
          {t(lang, 'compareNote')}
        </p>
      </div>
    </div>
  );
}
