import synonymGroups from './synonyms.json';
import type { FilterState, RepoRecord } from '../types/catalog';
import type { LoadedCatalog } from './loadCatalog';
import { markLabelHits, textHits } from './searchIndex';

const SYSTEMS_LANGS = new Set(['rust', 'julia', 'c++', 'c', 'zig', 'fortran']);

const SYNONYM_GROUPS: string[][] = synonymGroups;

const SYNONYM_MAP = new Map<string, string[]>();
for (const group of SYNONYM_GROUPS) {
  for (const term of group) {
    const existing = SYNONYM_MAP.get(term) || [];
    for (const peer of group) {
      if (peer !== term && !existing.includes(peer)) existing.push(peer);
    }
    SYNONYM_MAP.set(term, existing);
  }
}

interface ParsedQuery {
  termGroups: string[][];
  negTerms: string[];
  opLang: string;
  opLicense: string;
  opPlatform: string;
  opDomainBit: number;
  opDomainImpossible: boolean;
  starsMin: number;
  starsMax: number;
  excludeArchivedOp: boolean;
  /** Billions of parameters; a model matches when any size it offers lies in the range. */
  paramsMin: number;
  paramsMax: number;
  memMax: number;
}

function parseSearchQuery(rawQ: string, catalog: LoadedCatalog): ParsedQuery {
  const parsed: ParsedQuery = {
    termGroups: [],
    negTerms: [],
    opLang: '',
    opLicense: '',
    opPlatform: '',
    opDomainBit: 0,
    opDomainImpossible: false,
    starsMin: -1,
    starsMax: Infinity,
    excludeArchivedOp: false,
    paramsMin: -1,
    paramsMax: Infinity,
    memMax: Infinity,
  };
  const trimmed = rawQ.trim();
  if (!trimmed) return parsed;

  const tokens: string[] = [];
  const tokenRe = /"([^"]+)"|(\S+)/g;
  let m: RegExpExecArray | null;
  while ((m = tokenRe.exec(trimmed)) !== null) {
    const val = (m[1] ?? m[2] ?? '').trim().toLowerCase();
    if (val) tokens.push(val);
  }

  for (const tok of tokens) {
    if (tok === '-archived' || tok === 'is:unarchived') {
      parsed.excludeArchivedOp = true;
      continue;
    }
    const colonIdx = tok.indexOf(':');
    if (colonIdx > 0 && !tok.startsWith('-')) {
      const op = tok.slice(0, colonIdx);
      const val = tok.slice(colonIdx + 1);
      if (val) {
        if (op === 'lang' || op === 'language') {
          parsed.opLang = val === 'cpp' ? 'c++' : val === 'js' ? 'javascript' : val === 'ts' ? 'typescript' : val;
          continue;
        }
        if (op === 'license' || op === 'lic') {
          parsed.opLicense = val;
          continue;
        }
        if (op === 'platform' || op === 'plat') {
          parsed.opPlatform = val;
          continue;
        }
        if (op === 'domain' || op === 'dom') {
          let domIdx = catalog.domainIdxById[val];
          if (domIdx === undefined) {
            const found = catalog.meta.domains.find(
              (d) => d.id.includes(val) || d.name_en.toLowerCase().includes(val) || d.name_zh.toLowerCase().includes(val),
            );
            if (found) domIdx = catalog.domainIdxById[found.id];
          }
          if (domIdx !== undefined) {
            parsed.opDomainBit = 1 << domIdx;
          } else {
            parsed.opDomainImpossible = true;
          }
          continue;
        }
        if (op === 'params' || op === 'size') {
          const pm = /^(>=|<=|>|<)?(\d+(?:\.\d+)?)(b|m|t)?$/.exec(val);
          if (pm) {
            const n = Number(pm[2]) * (pm[3] === 'm' ? 0.001 : pm[3] === 't' ? 1000 : 1);
            const cmp = pm[1] || '=';
            if (cmp[0] === '>') parsed.paramsMin = Math.max(parsed.paramsMin, cmp === '>' ? n + 1e-9 : n);
            else if (cmp[0] === '<') parsed.paramsMax = Math.min(parsed.paramsMax, cmp === '<' ? n - 1e-9 : n);
            else {
              // "params:8b" means the 8B class, not exactly 8.000B
              parsed.paramsMin = n * 0.9;
              parsed.paramsMax = n * 1.1;
            }
            continue;
          }
        }
        if (op === 'mem' || op === 'vram' || op === 'ram') {
          const mm = /^(?:<=|<)?(\d+(?:\.\d+)?)(?:gb?)?$/.exec(val);
          if (mm) {
            parsed.memMax = Math.min(parsed.memMax, Number(mm[1]));
            continue;
          }
        }
        if (op === 'stars' || op === 'star') {
          const sm = /^(>=|<=|>|<)?(\d+)$/.exec(val);
          if (sm) {
            const cmp = sm[1] || '>=';
            const n = Number(sm[2]);
            if (cmp === '>') parsed.starsMin = Math.max(parsed.starsMin, n + 1);
            else if (cmp === '>=') parsed.starsMin = Math.max(parsed.starsMin, n);
            else if (cmp === '<') parsed.starsMax = Math.min(parsed.starsMax, n - 1);
            else if (cmp === '<=') parsed.starsMax = Math.min(parsed.starsMax, n);
            continue;
          }
        }
      }
    }

    if (tok.startsWith('-') && tok.length > 1) {
      parsed.negTerms.push(tok.slice(1));
      continue;
    }

    const syns = SYNONYM_MAP.get(tok);
    parsed.termGroups.push(syns ? [tok, ...syns] : [tok]);
  }

  return parsed;
}

export const DEFAULT_FILTERS: FilterState = {
  q: '',
  domain: '',
  sub: '',
  platform: '',
  preset: 'all',
  lang: '',
  stars: 'all',
  freshness: 'all',
  hideArchived: true,
  source: '',
  license: '',
  memory: '',
  sort: 'quality',
  viewMode: 'list',
  page: 1,
  pageSize: 30,
};

interface LabelMatch {
  any: boolean;
  domBits: number;
  subs: Uint8Array;
  plats: Uint8Array;
  srcBits: number;
  langs: Uint8Array;
}

/** Which shared labels contain any variant of one term group; computed once per query. */
function matchSharedLabels(catalog: LoadedCatalog, variants: string[]): LabelMatch {
  const L = catalog.searchLabels;
  const hit = (label: string) => {
    for (let v = 0; v < variants.length; v++) if (label.includes(variants[v])) return true;
    return false;
  };
  let any = false;
  let domBits = 0;
  L.domains.forEach((d, i) => {
    if (hit(d)) {
      domBits |= 1 << i;
      any = true;
    }
  });
  const subs = new Uint8Array(L.subcategories.length);
  L.subcategories.forEach((sub, i) => {
    if (hit(sub)) {
      subs[i] = 1;
      any = true;
    }
  });
  const plats = new Uint8Array(L.platforms.length);
  L.platforms.forEach((p, i) => {
    if (hit(p)) {
      plats[i] = 1;
      any = true;
    }
  });
  let srcBits = 0;
  for (const src of L.registrySources) {
    if (hit(src.token)) {
      srcBits |= src.bit;
      any = true;
    }
  }
  const langs = new Uint8Array(L.languages.length);
  L.languages.forEach((l, i) => {
    if (hit(l)) {
      langs[i] = 1;
      any = true;
    }
  });
  return { any, domBits, subs, plats, srcBits, langs };
}

export function filterAndSortRepos(catalog: LoadedCatalog, filters: FilterState, saved?: ReadonlySet<string>): RepoRecord[] {
  const pq = parseSearchQuery(filters.q, catalog);
  if (pq.opDomainImpossible) return [];

  const domIdx = filters.domain ? catalog.domainIdxById[filters.domain] : undefined;
  const domBit = domIdx !== undefined ? 1 << domIdx : 0;

  const subIdx = filters.sub ? catalog.subIdxById[filters.sub] : undefined;

  let platIdx: number | undefined;
  if (filters.platform) {
    platIdx = catalog.platformIdxById[filters.platform];
    if (platIdx === undefined) return [];
  }

  let opPlatIdx: number | undefined;
  if (pq.opPlatform) {
    opPlatIdx = catalog.platformIdxById[pq.opPlatform];
    if (opPlatIdx === undefined) {
      const matchedPlat = catalog.platforms.find((p) => p.id.includes(pq.opPlatform));
      if (matchedPlat) opPlatIdx = catalog.platformIdxById[matchedPlat.id];
      else return [];
    }
  }

  const srcIdx = filters.source ? catalog.sourceIdxById[filters.source] : undefined;
  const srcBit = srcIdx !== undefined ? 1 << srcIdx : 0;

  const langFilter = filters.lang ? filters.lang.toLowerCase() : '';
  const licFilter = filters.license ? filters.license.toLowerCase() : '';

  const memLimit = Math.min(pq.memMax, filters.memory ? Number(filters.memory) : Infinity);
  const hasSizeOp = pq.paramsMin >= 0 || pq.paramsMax < Infinity;

  const out: RepoRecord[] = [];
  const list = catalog.repos;
  const termGroupCount = pq.termGroups.length;
  const labelMatches = pq.termGroups.map((variants) => matchSharedLabels(catalog, variants));
  const pieceCache = new Map<string, Uint8Array>();
  // Records that pass every term group (own text or a shared label), worked out with the text index
  // so the main loop below only visits candidates.
  let candidates: Uint8Array | null = null;
  for (let g = 0; g < pq.termGroups.length; g++) {
    const hits = textHits(list, pq.termGroups[g], pieceCache);
    const lm = labelMatches[g];
    if (lm.any) markLabelHits(list, lm, hits);
    if (candidates === null) candidates = hits;
    else for (let i = 0; i < hits.length; i++) candidates[i] &= hits[i];
  }
  // Negative terms look only at name, description and topics; the index narrows who to check.
  let negHits: Uint8Array | null = null;
  if (pq.negTerms.length > 0) {
    negHits = textHits(list, pq.negTerms, pieceCache);
    for (let i = 0; i < negHits.length; i++) {
      if (negHits[i] === 0) continue;
      const r = list[i];
      let hit = false;
      for (const neg of pq.negTerms) {
        if (r.fullNameLower.includes(neg) || r.descLower.includes(neg) || r.topicsLower.includes(neg)) {
          hit = true;
          break;
        }
      }
      if (!hit) negHits[i] = 0;
    }
  }
  const hasStarOp = pq.starsMin >= 0 || pq.starsMax < Infinity;

  for (let i = 0; i < list.length; i++) {
    if (candidates !== null && candidates[i] === 0) continue;
    if (negHits !== null && negHits[i] === 1) continue;
    const r = list[i];

    if ((filters.hideArchived || pq.excludeArchivedOp) && r.isArchived) continue;
    if (domBit && (r.domMask & domBit) === 0) continue;
    if (pq.opDomainBit && (r.domMask & pq.opDomainBit) === 0) continue;
    if (subIdx !== undefined && !r.subIdxs.includes(subIdx)) continue;
    if (platIdx !== undefined && r.platformIdx !== platIdx) continue;
    if (opPlatIdx !== undefined && r.platformIdx !== opPlatIdx) continue;
    if (srcBit && (r.srcMask & srcBit) === 0) continue;
    if (langFilter && r.langLower !== langFilter) continue;
    if (pq.opLang && (pq.opLang.length < 3 ? r.langLower !== pq.opLang : !r.langLower.includes(pq.opLang))) continue;
    if (licFilter && r.licenseLower !== licFilter) continue;
    if (pq.opLicense && r.licenseLower !== pq.opLicense && !r.licenseLower.includes(pq.opLicense)) continue;
    // `stars` holds citations for papers: star filters only apply to repository stars / likes.
    const sv = r.metric === 'citations' ? -1 : r.stars;
    if (hasStarOp && (sv < 0 || sv < pq.starsMin || sv > pq.starsMax)) continue;

    if (memLimit < Infinity && (r.memGbQ4 <= 0 || r.memGbQ4 > memLimit)) continue;
    if (hasSizeOp && (r.maxParams <= 0 || r.maxParams < pq.paramsMin || r.minParams > pq.paramsMax)) continue;

    // Quick preset
    switch (filters.preset) {
      case 'saved':
        if (!saved?.has(r.fullNameLower)) continue;
        break;
      case 'beyond-github':
        if (!r.isNonGithub) continue;
        break;
      case 'niche':
        if (!r.isNicheGem) continue;
        break;
      case 'new':
        if (!r.isNew) continue;
        break;
      case 'active90':
        if (r.pushedDays > 90 || r.isArchived) continue;
        break;
      case 'joss':
        if (!r.isJoss) continue;
        break;
      case 'systems':
        if (!SYSTEMS_LANGS.has(r.langLower)) continue;
        break;
      case 'awesome':
        if (!r.isAwesome) continue;
        break;
    }

    // Star buckets
    switch (filters.stars) {
      case '500+':
        if (sv < 500) continue;
        break;
      case '100-499':
        if (sv < 100 || sv > 499) continue;
        break;
      case '20-99':
        if (sv < 20 || sv > 99) continue;
        break;
      case '1-19':
        if (sv < 1 || sv > 19) continue;
        break;
    }

    // Freshness
    if (filters.freshness === '30d' && r.pushedDays > 30) continue;
    if (filters.freshness === '180d' && r.pushedDays > 180) continue;
    if (filters.freshness === '365d' && r.pushedDays > 365) continue;

    out.push(r);
  }

  // Sort
  if (filters.sort === 'quality') {
    if (termGroupCount === 0) {
      // Already pre-sorted by quality desc
      return out;
    }
    // Precompute relevance boost once per match (O(M)) for instant sorting on 20k+ catalogs
    const primaryTerms = pq.termGroups.map((g) => g[0]);
    const qJoined = primaryTerms.join(' ');
    const slashQ = `/${qJoined}`;
    const boost = new Uint8Array(list.length);
    // A record whose own text lacks a primary term cannot match it in its name, description or topics
    // (only its language is left to check), so the index answers those cases without string scans.
    const primaryHits = primaryTerms.map((t) => textHits(list, [t], pieceCache));
    for (let i = 0; i < out.length; i++) {
      const r = out[i];
      let b = 0;
      if (r.fullNameLower === qJoined || r.fullNameLower.endsWith(slashQ)) {
        b += 60;
      } else if (r.fullNameLower.includes(qJoined)) {
        b += 40;
      }
      let nameHits = 0;
      let directAll = true;
      for (let t = 0; t < termGroupCount; t++) {
        const primary = pq.termGroups[t][0];
        if (primaryHits[t][r.id] === 0) {
          if (!r.langLower.includes(primary)) directAll = false;
        } else if (r.fullNameLower.includes(primary)) {
          nameHits++;
        } else if (!r.descLower.includes(primary) && !r.topicsLower.includes(primary) && !r.langLower.includes(primary)) {
          directAll = false;
        }
      }
      b += nameHits > 3 ? 30 : nameHits * 10;
      if (directAll) b += 15;
      if (r.id >= 0 && r.id < boost.length) {
        boost[r.id] = b;
      }
    }
    // `out` keeps catalog order, which is already quality desc then stars desc, so a stable bucket
    // pass by boost (highest first) gives exactly the order of sorting by (boost, quality, stars).
    const buckets: RepoRecord[][] = [];
    for (let i = 0; i < out.length; i++) {
      const b = boost[out[i].id];
      (buckets[b] ??= []).push(out[i]);
    }
    let w = 0;
    for (let b = buckets.length - 1; b >= 0; b--) {
      const bucket = buckets[b];
      if (!bucket) continue;
      for (let j = 0; j < bucket.length; j++) out[w++] = bucket[j];
    }
  } else if (filters.sort === 'stars') {
    // Stars and citations are different units: rank repository stars/likes first, papers by citations after.
    const starOf = (r: RepoRecord) => (r.metric === 'citations' ? -1 : r.stars);
    out.sort((a, b) => starOf(b) - starOf(a) || b.quality - a.quality);
  } else if (filters.sort === 'citations') {
    const citeOf = (r: RepoRecord) => (r.metric === 'citations' ? r.stars : -1);
    out.sort((a, b) => citeOf(b) - citeOf(a) || b.quality - a.quality);
  } else if (filters.sort === 'pushed') {
    out.sort((a, b) => a.pushedDays - b.pushedDays || b.stars - a.stars);
  } else if (filters.sort === 'rising') {
    out.sort((a, b) => b.starsDelta - a.starsDelta || a.pushedDays - b.pushedDays || b.stars - a.stars);
  } else if (filters.sort === 'created') {
    out.sort((a, b) => b.createdDate.localeCompare(a.createdDate) || b.stars - a.stars);
  } else if (filters.sort === 'name') {
    out.sort((a, b) => a.fullNameLower.localeCompare(b.fullNameLower));
  }

  return out;
}

const TOPIC_STOP = new Set(['ai', 'llm', 'python', 'machine-learning', 'deep-learning', 'pytorch', 'safetensors', 'transformers', 'dataset', 'space', 'demo']);
const topicDf = new WeakMap<RepoRecord[], Map<string, number>>();

function topicFrequency(repos: RepoRecord[]): Map<string, number> {
  let df = topicDf.get(repos);
  if (!df) {
    df = new Map();
    for (const r of repos) for (const tp of r.topics) df.set(tp, (df.get(tp) ?? 0) + 1);
    topicDf.set(repos, df);
  }
  return df;
}

/**
 * Alternatives to an entry. A shared rare topic says more than a shared domain, so topics are weighted by
 * how rare they are (inverse document frequency); subfields, platform kind and traction do the rest.
 */
export function findSimilarRepos(catalog: LoadedCatalog, target: RepoRecord, limit = 6): RepoRecord[] {
  const targetSubs = new Set(target.subIdxs);
  const df = topicFrequency(catalog.repos);
  const n = catalog.repos.length;
  const weights = new Map<string, number>();
  for (const tp of target.topics) {
    if (TOPIC_STOP.has(tp)) continue;
    weights.set(tp, Math.log(n / (df.get(tp) ?? 1)));
  }
  const ownName = target.fullNameLower.slice(target.fullNameLower.lastIndexOf('/') + 1);
  const scored: { repo: RepoRecord; sim: number }[] = [];

  for (const r of catalog.repos) {
    if (r.id === target.id || r.isArchived) continue;
    let sim = 0;
    for (let k = 0; k < r.subIdxs.length; k++) {
      // The first subfield is the main one on both sides
      if (targetSubs.has(r.subIdxs[k])) sim += r.subIdxs[k] === target.subIdxs[0] && k === 0 ? 9 : 4;
    }
    if (sim === 0) continue;
    for (const tp of r.topics) sim += weights.get(tp) ?? 0;
    if (r.platformIdx === target.platformIdx) sim += 3;
    if (r.isAwesome !== target.isAwesome) sim -= 6;
    sim += Math.min(5, Math.log10(r.stars + 1)) * 1.6 + r.quality / 25;
    // Re-uploads of the same model are not alternatives to it
    if (r.fullNameLower.endsWith(`/${ownName}`)) sim -= 12;
    scored.push({ repo: r, sim });
  }

  scored.sort((a, b) => b.sim - a.sim || a.repo.id - b.repo.id);
  return scored.slice(0, limit).map((x) => x.repo);
}

/**
 * CSV for spreadsheets. Descriptions and names are crawled third-party text, so a cell that starts
 * with = + - @ (or a tab/CR) is prefixed with ' to stop Excel/Sheets from running it as a formula.
 * A UTF-8 BOM makes Excel read Chinese and other non-ASCII text correctly.
 */
export function exportReposAsCsv(catalog: LoadedCatalog, repos: RepoRecord[]): string {
  const esc = (raw: string) => {
    const v = /^[=+\-@\t\r]/.test(raw) ? `'${raw}` : raw;
    return `"${v.replace(/"/g, '""')}"`;
  };
  const lines = [
    'full_name,platform,url,stars,forks,language,license,primary_domain,release_tag,install_cmd,pushed_days_ago,description',
  ];
  for (const r of repos) {
    const dom = catalog.domainIdByIdx[r.primaryDomIdx] || '';
    lines.push(
      [
        esc(r.fullName),
        esc(r.platformId),
        esc(r.url),
        r.stars,
        r.forks,
        esc(r.language),
        esc(r.license),
        esc(dom),
        esc(r.releaseTag),
        esc(r.installCmd),
        r.pushedDays,
        esc(r.desc),
      ].join(',')
    );
  }
  return '\uFEFF' + lines.join('\r\n');
}
