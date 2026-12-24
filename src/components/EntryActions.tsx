import { Bookmark, Scale } from 'lucide-react';
import { createContext, useContext } from 'react';
import { t } from '../i18n/translations';
import type { Lang, RepoRecord } from '../types/catalog';

export const COMPARE_LIMIT = 4;

export interface EntryActionsValue {
  saved: ReadonlySet<string>;
  toggleSaved: (fullName: string) => void;
  /** Lower-cased full names, in the order they were added. */
  compare: readonly string[];
  toggleCompare: (fullName: string) => void;
}

/** Shared by rows, cards, the drawer and the guides, so none of them has to pass these through. */
export const EntryActionsContext = createContext<EntryActionsValue>({
  saved: new Set(),
  toggleSaved: () => {},
  compare: [],
  toggleCompare: () => {},
});

export function EntryActions({ repo, lang, labelled = false }: { repo: RepoRecord; lang: Lang; labelled?: boolean }) {
  const { saved, toggleSaved, compare, toggleCompare } = useContext(EntryActionsContext);
  const isSaved = saved.has(repo.fullNameLower);
  const inCompare = compare.includes(repo.fullNameLower);
  const full = !inCompare && compare.length >= COMPARE_LIMIT;
  const saveLabel = t(lang, isSaved ? 'unsaveEntry' : 'saveEntry');
  const compareLabel = t(lang, inCompare ? 'removeFromCompare' : full ? 'compareFull' : 'addToCompare');
  const cls = labelled
    ? 'press inline-flex items-center gap-1.5 h-10 px-4 rounded-full text-[13px] font-semibold border cursor-pointer hover:bg-[var(--accent-primary-soft)] disabled:opacity-40 disabled:cursor-not-allowed'
    : 'press inline-flex size-8 -my-1 items-center justify-center rounded-full cursor-pointer hover:bg-[var(--accent-primary-soft)] disabled:opacity-40 disabled:cursor-not-allowed';
  const style = (on: boolean) => ({
    borderColor: 'var(--border-default)',
    color: on ? 'var(--accent-link)' : labelled ? 'var(--text-primary)' : 'var(--text-muted)',
  });
  return (
    <span className={`inline-flex items-center ${labelled ? 'flex-wrap gap-2' : 'shrink-0'}`}>
      <button
        type="button"
        aria-pressed={isSaved}
        aria-label={`${saveLabel}: ${repo.fullName}`}
        title={saveLabel}
        onClick={() => toggleSaved(repo.fullName)}
        className={cls}
        style={style(isSaved)}
      >
        <Bookmark className="w-3.5 h-3.5" fill={isSaved ? 'currentColor' : 'none'} aria-hidden="true" />
        {labelled && <span>{saveLabel}</span>}
      </button>
      <button
        type="button"
        aria-pressed={inCompare}
        aria-label={`${compareLabel}: ${repo.fullName}`}
        title={compareLabel}
        disabled={full}
        onClick={() => toggleCompare(repo.fullName)}
        className={cls}
        style={style(inCompare)}
      >
        <Scale className="w-3.5 h-3.5" strokeWidth={inCompare ? 2.75 : 2} aria-hidden="true" />
        {labelled && <span>{compareLabel}</span>}
      </button>
    </span>
  );
}
