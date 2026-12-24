import { useMemo } from 'react';
import {
  ArrowRight, Atom, Bot, Eye, Gauge, GraduationCap, Image, Joystick, Laptop, Library, Mic, Server, SlidersHorizontal, Table, Terminal,
  type LucideIcon,
} from 'lucide-react';
import guidesJson from '../data/guides.json';
import type { LoadedCatalog } from '../data/loadCatalog';
import { t } from '../i18n/translations';
import type { Lang, RepoRecord } from '../types/catalog';
import { EntryActions } from './EntryActions';
import { MetricIcon } from './MetricValue';
import { RepoName } from './RepoRow';

type Text = Record<Lang, string>;
interface Guide {
  id: string;
  icon: string;
  title: Text;
  summary: Text;
  subs: string[];
  picks: { name: string; when: Text }[];
  caveat: Text;
}

const GUIDES = (guidesJson as { guides: Guide[] }).guides;
const ICONS: Record<string, LucideIcon> = {
  Laptop, Server, SlidersHorizontal, Library, Bot, Terminal, Image, Mic, Eye, Table, Atom, Joystick, Gauge, GraduationCap,
};

interface GuidesViewProps {
  catalog: LoadedCatalog;
  lang: Lang;
  onInspect: (repo: RepoRecord) => void;
  onBrowseSub: (domainId: string, subId: string) => void;
}

export function GuidesView({ catalog, lang, onInspect, onBrowseSub }: GuidesViewProps) {
  const guides = useMemo(
    () => GUIDES.map((g) => ({ ...g, entries: g.picks.map((p) => ({ ...p, repo: catalog.repoByNameLower.get(p.name.toLowerCase()) })) })),
    [catalog],
  );

  return (
    <div className="relative max-w-[1360px] mx-auto px-4 sm:px-8 py-10">
      <h1 className="font-display text-3xl sm:text-[2.75rem] leading-tight">{t(lang, 'guidesTitle')}</h1>
      <p className="mt-2 max-w-2xl text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
        {t(lang, 'guidesSubtitle')}
      </p>

      <nav aria-label={t(lang, 'guidesTitle')} className="mt-6 flex flex-wrap gap-1.5">
        {guides.map((g) => (
          <button
            key={g.id}
            type="button"
            onClick={() => document.getElementById(`guide-${g.id}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' })}
            className="press rounded-full border px-3 py-1.5 text-[13px] font-medium cursor-pointer hover:bg-[var(--accent-primary-soft)]"
            style={{ borderColor: 'var(--border-default)', color: 'var(--text-secondary)', backgroundColor: 'var(--bg-surface)' }}
          >
            {g.title[lang]}
          </button>
        ))}
      </nav>

      <div className="mt-8 grid grid-cols-1 lg:grid-cols-2 gap-4 items-start">
        {guides.map((g) => {
          const Icon = ICONS[g.icon] ?? Bot;
          return (
            <section
              key={g.id}
              id={`guide-${g.id}`}
              aria-labelledby={`guide-${g.id}-title`}
              className="scroll-mt-24 min-w-0 rounded-3xl border p-5 sm:p-6"
              style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-default)' }}
            >
              <div className="flex items-start gap-3">
                <Icon className="mt-1 w-5 h-5 shrink-0" style={{ color: 'var(--text-muted)' }} aria-hidden="true" />
                <div className="min-w-0">
                  <h2 id={`guide-${g.id}-title`} className="font-display text-xl leading-snug">
                    {g.title[lang]}
                  </h2>
                  <p className="mt-1 text-[13px] leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
                    {g.summary[lang]}
                  </p>
                </div>
              </div>

              <ul className="mt-4 divide-y divide-[var(--border-default)]">
                {g.entries.map(({ name, when, repo }) => (
                  <li key={name} className="flex items-start gap-2 py-3">
                    <div className="min-w-0 flex-1">
                      <p className="text-[13px] leading-relaxed" style={{ color: 'var(--text-primary)' }}>
                        {when[lang]}
                      </p>
                      <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-0.5 text-[12px]" style={{ color: 'var(--text-muted)' }}>
                        {repo ? (
                          <button
                            type="button"
                            onClick={() => onInspect(repo)}
                            className="break-all text-left text-[13px] font-semibold cursor-pointer hover:underline underline-offset-4"
                          >
                            <RepoName fullName={repo.fullName} query="" />
                          </button>
                        ) : (
                          <a
                            href={`https://github.com/${name}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="break-all text-[13px] font-semibold hover:underline underline-offset-4"
                          >
                            <RepoName fullName={name} query="" />
                          </a>
                        )}
                        {repo && repo.stars > 0 && (
                          <span className="inline-flex items-center gap-1 font-mono-num">
                            <MetricIcon metric={repo.metric} className="w-3 h-3" />
                            {repo.stars.toLocaleString()}
                          </span>
                        )}
                        {repo?.license && <span>{repo.license}</span>}
                        {repo && repo.pushedDays > 365 && <span>{t(lang, 'quietSince', { days: repo.pushedDays })}</span>}
                      </div>
                    </div>
                    {repo && <EntryActions repo={repo} lang={lang} />}
                  </li>
                ))}
              </ul>

              <p className="mt-2 rounded-2xl p-3.5 text-[13px] leading-relaxed" style={{ backgroundColor: 'var(--bg-surface-alt)', color: 'var(--text-secondary)' }}>
                {g.caveat[lang]}
              </p>

              <div className="mt-4 flex flex-wrap gap-x-4 gap-y-1.5">
                {g.subs.map((id) => {
                  const s = catalog.subcategories[catalog.subIdxById[id]];
                  if (!s) return null;
                  return (
                    <button
                      key={id}
                      type="button"
                      onClick={() => onBrowseSub(s.domainId, id)}
                      className="press inline-flex items-center gap-1 text-[12px] font-medium cursor-pointer hover:underline underline-offset-4"
                      style={{ color: 'var(--text-secondary)' }}
                    >
                      {t(lang, 'browseAll', { n: s.count.toLocaleString(), name: lang === 'zh' ? s.name_zh : s.name_en })}
                      <ArrowRight className="w-3 h-3" aria-hidden="true" />
                    </button>
                  );
                })}
              </div>
            </section>
          );
        })}
      </div>
    </div>
  );
}
