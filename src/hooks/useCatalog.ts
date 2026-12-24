import { useCallback, useEffect, useRef, useState } from 'react';
import { fetchCatalogData, type LoadedCatalog, type LoadProgress } from '../data/loadCatalog';
import type { WeeklyChangelog } from '../types/catalog';

export function useCatalog() {
  const [catalog, setCatalog] = useState<LoadedCatalog | null>(null);
  const [changelog, setChangelog] = useState<WeeklyChangelog | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState<LoadProgress | null>(null);
  /** The first slice loaded but the rest did not: the page stays usable and says so. */
  const [restFailed, setRestFailed] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  const load = useCallback(async () => {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;
    setLoading(true);
    setError(null);
    setRestFailed(false);
    let partial = false;
    try {
      const data = await fetchCatalogData(
        controller.signal,
        (head, log) => {
          if (controller.signal.aborted) return;
          partial = true;
          setCatalog(head);
          setChangelog(log);
          setLoading(false);
        },
        (p) => {
          if (!controller.signal.aborted) setProgress(p);
        },
      );
      if (controller.signal.aborted) return;
      setCatalog(data.catalog);
      setChangelog(data.changelog);
      setProgress(null);
    } catch (e) {
      if (controller.signal.aborted) return;
      if (partial) setRestFailed(true);
      else setError(e instanceof Error ? e.message : String(e));
    } finally {
      if (!controller.signal.aborted) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    load();
    return () => {
      abortRef.current?.abort();
    };
  }, [load]);

  return { catalog, changelog, loading, error, progress, restFailed, reload: load };
}
