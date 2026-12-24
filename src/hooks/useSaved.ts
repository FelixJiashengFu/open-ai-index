import { useCallback, useEffect, useState } from 'react';

const KEY = 'oai-index:saved';

function read(): Set<string> {
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) || '[]');
    if (Array.isArray(raw)) return new Set(raw.filter((x): x is string => typeof x === 'string'));
  } catch {
    // private mode or a damaged value: start empty
  }
  return new Set();
}

/** Saved entries (lower-cased full names), kept in this browser only and synced across its tabs. */
export function useSaved() {
  const [saved, setSaved] = useState<ReadonlySet<string>>(read);

  useEffect(() => {
    const onStorage = (e: StorageEvent) => {
      if (e.key === KEY) setSaved(read());
    };
    window.addEventListener('storage', onStorage);
    return () => window.removeEventListener('storage', onStorage);
  }, []);

  const toggleSaved = useCallback((fullName: string) => {
    setSaved((prev) => {
      const next = new Set(prev);
      const key = fullName.toLowerCase();
      if (!next.delete(key)) next.add(key);
      try {
        localStorage.setItem(KEY, JSON.stringify([...next]));
      } catch {
        // storage is full or blocked: the list still works until the page closes
      }
      return next;
    });
  }, []);

  return { saved, toggleSaved };
}
