import { safeHttpUrl } from './safeUrl';
import { parseModelSize, parseSizeList, q4MemoryGb } from './modelSize';
import { buildLabelLists, runSteps, runStepsAsync, textIndexSteps } from './searchIndex';
import type {
  CatalogMeta,
  PlatformMeta,
  RepoMetric,
  RepoRecord,
  SubcategoryMeta,
  WeeklyChangelog,
} from '../types/catalog';

export interface LoadedCatalog {
  meta: CatalogMeta;
  /** False while only the best-ranked slice of the catalog is in memory. */
  complete: boolean;
  repos: RepoRecord[];
  /** Lower-cased full_name -> record, built once at hydration (weekly digest jumps, deep links). */
  repoByNameLower: Map<string, RepoRecord>;
  descZhMap: Record<string, string>;
  platforms: PlatformMeta[];
  subcategories: (SubcategoryMeta & { domainId: string })[];
  domainIdByIdx: string[];
  domainIdxById: Record<string, number>;
  platformIdxById: Record<string, number>;
  subIdxById: Record<string, number>;
  sourceIdxById: Record<string, number>;
  /**
   * Lower-cased label strings shared by many records. The search engine matches a query against these
   * once per query instead of scanning a copy inside every record's haystack.
   */
  searchLabels: {
    domains: string[];
    subcategories: string[];
    platforms: string[];
    /** Registry channels that are searchable by name (generic GitHub channels are left out). */
    registrySources: { bit: number; token: string }[];
    languages: string[];
  };
}

interface RawReposJson {
  v: number;
  fields: string[];
  rows: any[][];
}

const DEFAULT_GITHUB_PLATFORM: PlatformMeta = {
  id: 'github',
  name_zh: 'GitHub',
  name_en: 'GitHub',
  count: 0,
};

// Generic GitHub discovery channels excluded from keyword searchMetaLower to avoid noisy hits
const GENERIC_SOURCES = new Set(['topic', 'readme', 'org', 'seed', 'awesome']);

export function hydrateCatalog(
  meta: CatalogMeta,
  raw: RawReposJson,
  descZhMap: Record<string, string> = {}
): LoadedCatalog {
  return runSteps(hydrateSteps(meta, raw.rows, descZhMap, true));
}

function* hydrateSteps(
  meta: CatalogMeta,
  rows: any[][],
  descZhMap: Record<string, string>,
  complete: boolean,
): Generator<void, LoadedCatalog> {
  const domainIdByIdx = meta.domains.map((d) => d.id);
  const domainIdxById: Record<string, number> = {};
  const subcategories: (SubcategoryMeta & { domainId: string })[] = [];
  const subIdxById: Record<string, number> = {};

  meta.domains.forEach((d, idx) => {
    domainIdxById[d.id] = idx;
    for (const s of d.subcategories) {
      subIdxById[s.id] = subcategories.length;
      subcategories.push({ ...s, domainId: d.id });
    }
  });

  const platforms: PlatformMeta[] =
    Array.isArray(meta.platforms) && meta.platforms.length > 0
      ? meta.platforms
      : [{ ...DEFAULT_GITHUB_PLATFORM, count: meta.total_repos || rows.length }];

  const platformIdxById: Record<string, number> = {};
  platforms.forEach((p, idx) => {
    platformIdxById[p.id] = idx;
  });

  const sourceIdxById: Record<string, number> = {};
  meta.sources.forEach((s, idx) => {
    sourceIdxById[s] = idx;
  });

  const langNames = meta.languages.map((l) => l.name);
  const langNamesLower = langNames.map((l) => l.toLowerCase());
  const licNames = meta.licenses.map((l) => l.name);
  const licNamesLower = licNames.map((l) => l.toLowerCase());

  const domainSearchStrings = meta.domains.map((d) =>
    `${d.id} ${d.name_zh} ${d.name_en}`.toLowerCase()
  );
  const subSearchStrings = subcategories.map((s) =>
    `${s.id} ${s.name_zh} ${s.name_en}`.toLowerCase()
  );
  const platformSearchStrings = platforms.map((p) =>
    `${p.id} ${p.name_zh} ${p.name_en}`.toLowerCase()
  );

  // Pre-build mask -> lowercase metadata caches for ultra-fast hydration
  const domMetaCache = new Map<number, string>();
  const getDomainMetaLower = (mask: number, fallbackIdx: number): string => {
    const effectiveMask = mask !== 0 ? mask : 1 << fallbackIdx;
    const cached = domMetaCache.get(effectiveMask);
    if (cached !== undefined) return cached;
    const parts: string[] = [];
    for (let di = 0; di < domainSearchStrings.length; di++) {
      if ((effectiveMask & (1 << di)) !== 0) {
        parts.push(domainSearchStrings[di]);
      }
    }
    const joined = parts.join(' ');
    domMetaCache.set(effectiveMask, joined);
    return joined;
  };

  const registrySourceIndices: { bit: number; token: string }[] = [];
  for (let si = 0; si < meta.sources.length; si++) {
    const srcId = meta.sources[si].toLowerCase();
    if (!GENERIC_SOURCES.has(srcId)) {
      registrySourceIndices.push({ bit: 1 << si, token: srcId });
    }
  }
  const srcMetaCache = new Map<number, string>();
  const getRegistrySourcesLower = (mask: number): string => {
    const cached = srcMetaCache.get(mask);
    if (cached !== undefined) return cached;
    const parts: string[] = [];
    for (let i = 0; i < registrySourceIndices.length; i++) {
      const entry = registrySourceIndices[i];
      if ((mask & entry.bit) !== 0) {
        parts.push(entry.token);
      }
    }
    const joined = parts.join(' ');
    srcMetaCache.set(mask, joined);
    return joined;
  };

  const toRecord = (row: any[], idx: number): RepoRecord => {
    const fullName = String(row[0] || '');
    const desc = String(row[1] || '');
    const stars = Number(row[2] || 0);
    const forks = Number(row[3] || 0);
    const langIdx = Number(row[4] || 0);
    const licIdx = Number(row[5] || 0);
    const pushedDays = Number(row[6] ?? 9999);
    const createdDate = String(row[7] || '');
    const flags = Number(row[8] || 0);
    const primaryDomIdx = Number(row[9] || 0);
    const domMask = Number(row[10] || 0);
    const subIdxs = Array.isArray(row[11]) ? (row[11] as number[]) : [];
    const srcMask = Number(row[12] || 0);
    const topics = Array.isArray(row[13]) ? (row[13] as string[]) : [];
    const rawHomepage = String(row[14] || '');
    const homepage = safeHttpUrl(rawHomepage);
    const releaseTag = String(row[15] || '');
    const starsDelta = Number(row[16] || 0);
    const quality = Number(row[17] || 0);

    // v2 multi-platform fields (backward-compatible with 18-column v1 rows)
    const rawPlatIdx = row.length > 18 ? Number(row[18] || 0) : 0;
    const platformIdx = rawPlatIdx >= 0 && rawPlatIdx < platforms.length ? rawPlatIdx : 0;
    const platformMeta = platforms[platformIdx] || DEFAULT_GITHUB_PLATFORM;
    const rawUrl = row.length > 19 ? String(row[19] || '') : '';
    const installCmd = row.length > 20 ? String(row[20] || '') : '';
    const fallbackUrl = platformIdx === 0 ? `https://github.com/${fullName}` : homepage;
    const url = safeHttpUrl(rawUrl) || safeHttpUrl(fallbackUrl);
    const isNonGithub = (flags & 32) !== 0 || platformIdx !== 0;
    const platformId = platformMeta.id;
    const metric: RepoMetric =
      platformId === 'huggingface' ||
      platformId === 'hf-datasets' ||
      platformId === 'hf-spaces' ||
      fullName.startsWith('kaggle:')
        ? 'likes'
        : 'stars';

    const language = langNames[langIdx] || 'Other';
    const langLower = langNamesLower[langIdx] || 'other';
    const license = licIdx > 0 ? licNames[licIdx] || '' : '';
    const licenseLower = licIdx > 0 ? licNamesLower[licIdx] || '' : '';

    const domMeta = getDomainMetaLower(domMask, primaryDomIdx);
    const platMeta = platformSearchStrings[platformIdx] || '';
    const srcMeta = getRegistrySourcesLower(srcMask);
    let searchMetaLower = domMeta;
    if (subIdxs.length > 0) {
      let subMeta = '';
      for (let k = 0; k < subIdxs.length; k++) {
        const sStr = subSearchStrings[subIdxs[k]];
        if (sStr) subMeta = subMeta ? `${subMeta} ${sStr}` : sStr;
      }
      if (subMeta) {
        searchMetaLower = searchMetaLower ? `${searchMetaLower} ${subMeta}` : subMeta;
      }
    }
    if (platMeta) {
      searchMetaLower = searchMetaLower ? `${searchMetaLower} ${platMeta}` : platMeta;
    }
    if (srcMeta) {
      searchMetaLower = searchMetaLower ? `${searchMetaLower} ${srcMeta}` : srcMeta;
    }
    if (langLower) {
      searchMetaLower = searchMetaLower ? `${searchMetaLower} ${langLower}` : langLower;
    }
    const fullNameLower = fullName.toLowerCase();
    const descLower = desc.toLowerCase();
    const topicsLower = topics.join(' ').toLowerCase();
    const curatedZh = descZhMap[fullNameLower];
    if (curatedZh) {
      searchMetaLower = searchMetaLower ? `${searchMetaLower} ${curatedZh.toLowerCase()}` : curatedZh.toLowerCase();
    }
    // Free text only; shared labels (domains, subfields, platform, registries, language) are matched
    // once per query in searchEngine.ts
    const searchTextLower = curatedZh
      ? `${fullNameLower} ${descLower} ${topicsLower} ${curatedZh.toLowerCase()}`
      : `${fullNameLower} ${descLower} ${topicsLower}`;

    // Smallest and largest variant this entry offers (an Ollama entry lists several sizes)
    let minParams = 0;
    let maxParams = 0;
    let activeParams = 0;
    if (platformId === 'huggingface' || platformId === 'model-hubs') {
      const list = platformId === 'model-hubs' ? parseSizeList(desc) : [];
      if (list.length > 0) {
        minParams = Math.min(...list);
        maxParams = Math.max(...list);
      } else {
        const size = parseModelSize(fullName);
        if (size) {
          minParams = size.params;
          maxParams = size.params;
          activeParams = size.active ?? 0;
        }
      }
    }

    return {
      id: idx,
      fullName,
      minParams,
      maxParams,
      activeParams,
      memGbQ4: minParams > 0 ? q4MemoryGb(minParams) : 0,
      fullNameLower,
      desc,
      descLower,
      stars,
      metric,
      forks,
      langIdx,
      language,
      langLower,
      licIdx,
      license,
      licenseLower,
      pushedDays,
      createdDate,
      flags,
      isArchived: (flags & 1) !== 0,
      isNew: (flags & 2) !== 0,
      isNicheGem: (flags & 4) !== 0,
      isJoss: (flags & 8) !== 0,
      isAwesome: (flags & 16) !== 0,
      isNonGithub,
      primaryDomIdx,
      domMask,
      subIdxs,
      srcMask,
      topics,
      topicsLower,
      searchMetaLower,
      searchTextLower,
      homepage,
      releaseTag,
      starsDelta,
      quality,
      platformIdx,
      platformId,
      platformNameZh: platformMeta.name_zh,
      platformNameEn: platformMeta.name_en,
      url,
      installCmd,
    };
  };

  const repos: RepoRecord[] = new Array(rows.length);
  for (let i = 0; i < rows.length; i++) {
    repos[i] = toRecord(rows[i], i);
    if ((i & 511) === 511) yield;
  }

  const repoByNameLower = new Map<string, RepoRecord>();
  for (const r of repos) repoByNameLower.set(r.fullNameLower, r);
  // Build the search index once here, so the first query is as fast as every later one.
  yield* textIndexSteps(repos);
  yield;
  buildLabelLists(repos);

  return {
    meta,
    complete,
    repos,
    repoByNameLower,
    descZhMap,
    platforms,
    subcategories,
    domainIdByIdx,
    domainIdxById,
    platformIdxById,
    subIdxById,
    sourceIdxById,
    searchLabels: {
      domains: domainSearchStrings,
      subcategories: subSearchStrings,
      platforms: platformSearchStrings,
      registrySources: registrySourceIndices,
      languages: langNamesLower,
    },
  };
}

async function fetchJsonWithRetry<T>(
  url: string,
  options?: { signal?: AbortSignal; optional?: boolean },
  retries = 2,
): Promise<T | null> {
  let lastError: unknown;
  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      const res = await fetch(url, { signal: options?.signal });
      if (!res.ok) {
        if (options?.optional && res.status >= 400 && res.status < 500) {
          return null;
        }
        throw new Error(`HTTP ${res.status} (${url})`);
      }
      return (await res.json()) as T;
    } catch (err) {
      if (options?.signal?.aborted) throw err;
      lastError = err;
      if (attempt < retries) {
        const delayMs = 250 * Math.pow(2, attempt);
        await new Promise((resolve) => setTimeout(resolve, delayMs));
      }
    }
  }
  if (options?.optional) return null;
  throw lastError instanceof Error ? lastError : new Error(String(lastError));
}

interface ShardManifest {
  v: number;
  generated_at: string;
  total: number;
  /** Rows per file, in catalog order (best quality first). */
  shards: { file: string; rows: number }[];
}

export interface LoadProgress {
  loaded: number;
  total: number;
}

/**
 * Loads the catalog in two phases when the build shipped shards: the best-ranked slice is usable after
 * about a tenth of the download, and the rest is parsed in the background in short time slices.
 * Without shards (dev server, older deployments) it loads repos.json in one request.
 */
export async function fetchCatalogData(
  signal?: AbortSignal,
  onPartial?: (catalog: LoadedCatalog, changelog: WeeklyChangelog | null) => void,
  onProgress?: (p: LoadProgress) => void,
): Promise<{
  catalog: LoadedCatalog;
  changelog: WeeklyChangelog | null;
}> {
  const changelogReq = fetchJsonWithRetry<WeeklyChangelog>('./data/weekly_changelog.json', { signal, optional: true });
  const [meta, descZh, manifest] = await Promise.all([
    fetchJsonWithRetry<CatalogMeta>('./data/meta.json', { signal }),
    fetchJsonWithRetry<Record<string, string>>('./data/desc_zh.json', { signal, optional: true }),
    fetchJsonWithRetry<ShardManifest>('./data/shards/manifest.json', { signal, optional: true }).catch(() => null),
  ]);
  if (!meta) throw new Error('Failed to load catalog metadata');
  const descZhMap = descZh ?? {};

  const usable = manifest && manifest.generated_at === meta.generated_at && manifest.total === meta.total_repos && manifest.shards.length > 1;
  if (!usable) {
    const [rawRepos, changelog] = await Promise.all([fetchJsonWithRetry<RawReposJson>('./data/repos.json', { signal }), changelogReq]);
    if (!rawRepos) throw new Error('Failed to load catalog rows');
    return { catalog: hydrateCatalog(meta, rawRepos, descZhMap), changelog };
  }

  const fetchShard = (i: number) => fetchJsonWithRetry<any[][]>(`./data/shards/${manifest.shards[i].file}`, { signal });
  const [head, changelog] = await Promise.all([fetchShard(0), changelogReq]);
  if (!head) throw new Error('Failed to load catalog rows');
  onPartial?.(await runStepsAsync(hydrateSteps(meta, head, descZhMap, false), signal), changelog);

  let loaded = head.length;
  onProgress?.({ loaded, total: manifest.total });
  const parts: any[][][] = [head];
  // Two at a time: enough to fill the connection, without parsing eight files in one long task
  let next = 1;
  const worker = async () => {
    while (next < manifest.shards.length) {
      const i = next++;
      const rows = await fetchShard(i);
      if (!rows) throw new Error(`Failed to load catalog shard ${i}`);
      parts[i] = rows;
      loaded += rows.length;
      onProgress?.({ loaded, total: manifest.total });
    }
  };
  await Promise.all([worker(), worker()]);
  const all = parts.flat();
  if (all.length !== manifest.total) throw new Error(`Catalog shards hold ${all.length} rows, expected ${manifest.total}`);
  return { catalog: await runStepsAsync(hydrateSteps(meta, all, descZhMap, true), signal), changelog };
}
