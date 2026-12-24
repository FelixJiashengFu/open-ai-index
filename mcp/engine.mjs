/**
 * Search engine over the OpenAIIndex catalog for the MCP server and the command line.
 * No dependencies: Node 18 or newer is enough.
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const SITE = 'https://felixjiashengfu.github.io/open-ai-index/';
const FILES = { meta: 'data/meta.json', repos: 'data/repos.json', zh: 'data/desc_zh.json', weekly: 'data/weekly_changelog.json', guides: 'api/v1/guides.json' };
const CACHE_TTL_MS = 24 * 3600 * 1000;

const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));

function localRoot() {
  const root = process.env.OPEN_AI_INDEX_DATA || path.resolve(HERE, '..');
  return fs.existsSync(path.join(root, 'public/data/repos.json')) ? root : null;
}

async function remote(key) {
  const dir = path.join(process.env.XDG_CACHE_HOME || path.join(os.homedir(), '.cache'), 'open-ai-index');
  const file = path.join(dir, FILES[key].replace(/\//g, '_'));
  const age = fs.existsSync(file) ? Date.now() - fs.statSync(file).mtimeMs : Infinity;
  if (age < CACHE_TTL_MS) return readJson(file);
  try {
    const res = await fetch(SITE + FILES[key], { signal: AbortSignal.timeout(120_000) });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const text = await res.text();
    const data = JSON.parse(text);
    fs.mkdirSync(dir, { recursive: true });
    const tmp = `${file}.${process.pid}.tmp`;
    fs.writeFileSync(tmp, text);
    fs.renameSync(tmp, file);
    return data;
  } catch (e) {
    if (age < Infinity) {
      console.error(`open-ai-index: using the cached ${key} (${e.message})`);
      return readJson(file);
    }
    throw new Error(`Cannot load ${SITE + FILES[key]}: ${e.message}`);
  }
}

/** Loads from a clone of the repository when there is one, else from the website with a one-day cache. */
export async function loadIndex() {
  const root = localRoot();
  const get = root
    ? async (k) => readJson(path.join(root, k === 'guides' ? 'src/data/guides.json' : `public/${FILES[k]}`))
    : remote;
  const [meta, raw, zh, weekly, guides] = await Promise.all(['meta', 'repos', 'zh', 'weekly', 'guides'].map(get));
  return new Index(meta, raw, zh, weekly, guides.guides, root ? 'local clone' : SITE);
}

function loadSynonyms() {
  for (const p of [path.join(HERE, 'synonyms.json'), path.resolve(HERE, '../src/data/synonyms.json')]) {
    if (fs.existsSync(p)) return readJson(p);
  }
  return [];
}

// Same rules as src/data/modelSize.ts; scripts/verify_mcp.mjs checks that both agree on every model name
export function parseModelSize(name) {
  const own = name.slice(name.lastIndexOf('/') + 1).replace(/_/g, '-');
  let m = /(?:^|[^a-z0-9.])(\d{1,2})x(\d+(?:\.\d+)?)b(?![a-z])/i.exec(own);
  if (m) return Number(m[1]) * Number(m[2]);
  m = /(?:^|[^a-z0-9.])e?(\d+(?:\.\d+)?)b(?![a-z])/i.exec(own);
  if (m && Number(m[1]) > 0 && Number(m[1]) <= 3000) return Number(m[1]);
  m = /(?:^|[^a-z0-9.])(\d(?:\.\d+)?)t(?![a-z0-9])/i.exec(own);
  if (m) return Number(m[1]) * 1000;
  m = /(?:^|[^a-z0-9.]|[a-z])(\d{2,4})m(?![a-z0-9])/i.exec(own);
  return m ? Number(m[1]) / 1000 : 0;
}
const Q4_GB_PER_B = 0.61 * 1.15;

function sizesOf(e) {
  if (e.platform === 'model-hubs') {
    const at = e.description.indexOf('Sizes:');
    if (at >= 0) {
      const list = [...e.description.slice(at).matchAll(/e?(\d+(?:\.\d+)?)([bm])\b/gi)].map((m) => (m[2].toLowerCase() === 'm' ? m[1] / 1000 : Number(m[1])));
      if (list.length) return list.sort((a, b) => a - b);
    }
  }
  if (e.platform !== 'huggingface' && e.platform !== 'model-hubs') return [];
  const p = parseModelSize(e.name);
  return p ? [p] : [];
}


export class Index {
  constructor(meta, raw, zh, weekly, guides, origin) {
    this.meta = meta;
    this.weekly = weekly;
    this.guides = guides;
    this.origin = origin;
    this.subs = meta.domains.flatMap((d) => d.subcategories.map((s) => ({ ...s, domain: d.id })));
    const F = Object.fromEntries(raw.fields.map((f, i) => [f, i]));
    this.entries = raw.rows.map((r, i) => {
      const name = r[F.fullName];
      const platform = meta.platforms[r[F.platformIdx]].id;
      const e = {
        id: i,
        name,
        platform,
        url: r[F.url] || `https://github.com/${name}`,
        description: r[F.desc],
        description_zh: zh[name.toLowerCase()] || '',
        metric: platform.startsWith('hf-') || platform === 'huggingface' || name.startsWith('kaggle:') ? 'likes' : 'stars',
        stars: r[F.stars],
        license: r[F.licIdx] > 0 ? meta.licenses[r[F.licIdx]].name : '',
        language: meta.languages[r[F.langIdx]].name,
        domMask: r[F.domMask],
        subIdxs: r[F.subIdxs],
        topics: r[F.topics],
        release: r[F.releaseTag],
        created: r[F.createdDate],
        updated_days_ago: r[F.pushedDays],
        quality: r[F.quality],
        install: r[F.installCmd],
        homepage: r[F.homepage],
        archived: (r[F.flags] & 1) !== 0,
        isNew: (r[F.flags] & 2) !== 0,
        gem: (r[F.flags] & 4) !== 0,
      };
      e.sizes = sizesOf(e);
      e.nameL = name.toLowerCase();
      e.text = `${e.nameL} ${e.description.toLowerCase()} ${e.topics.join(' ')} ${e.description_zh.toLowerCase()}`;
      return e;
    });
    this.byName = new Map(this.entries.map((e) => [e.nameL, e]));
    this.synonyms = new Map();
    for (const group of loadSynonyms()) for (const t of group) this.synonyms.set(t.toLowerCase(), group.map((x) => x.toLowerCase()));
    this.labelText = this.subs.map((s) => `${s.id} ${s.name_en} ${s.name_zh}`.toLowerCase());
  }

  /** Splits "rag lang:python stars:>500 -archived" into words and filters. */
  parse(query) {
    const q = { groups: [], not: [], filters: [] };
    const toks = [...String(query || '').toLowerCase().matchAll(/(-?)"([^"]+)"|(\S+)/g)].map((m) => (m[2] ? `${m[1]}${m[2]}` : m[3]));
    // Known phrases first, so "object detection" also finds 目标检测
    const words = [];
    for (let i = 0; i < toks.length; i++) {
      const pair = `${toks[i]} ${toks[i + 1] ?? ''}`.trim();
      const triple = `${pair} ${toks[i + 2] ?? ''}`.trim();
      if (i + 2 < toks.length && this.synonyms.has(triple)) { words.push(triple); i += 2; }
      else if (i + 1 < toks.length && this.synonyms.has(pair)) { words.push(pair); i += 1; }
      else words.push(toks[i]);
    }
    const cmp = (spec, scale = 1) => {
      const m = /^(>=|<=|>|<|=)?(\d+(?:\.\d+)?)(b|m|gb?|k)?$/.exec(spec);
      if (!m) return null;
      const n = Number(m[2]) * (m[3] === 'm' ? 0.001 : m[3] === 'k' ? 1000 : 1) * scale;
      return { op: m[1] || '', n };
    };
    const test = (c, v, dflt) => ({ '>': v > c.n, '>=': v >= c.n, '<': v < c.n, '<=': v <= c.n, '=': v === c.n })[c.op || dflt];
    for (const w of words) {
      if (w === '-archived') { q.filters.push((e) => !e.archived); continue; }
      const m = /^([a-z]+):(.+)$/.exec(w);
      if (m) {
        const [, k, v] = m;
        const c = cmp(v);
        if (k === 'lang' || k === 'language') { const l = { cpp: 'c++', js: 'javascript', ts: 'typescript' }[v] || v; q.filters.push((e) => e.language.toLowerCase() === l); continue; }
        if (k === 'license' || k === 'lic') { q.filters.push((e) => e.license.toLowerCase().includes(v)); continue; }
        if (k === 'platform' || k === 'plat') { q.filters.push((e) => e.platform.includes(v)); continue; }
        if (k === 'domain' || k === 'dom') { const bit = this.meta.domains.findIndex((d) => d.id.includes(v)); q.filters.push((e) => bit >= 0 && (e.domMask & (1 << bit)) !== 0); continue; }
        if (k === 'sub' || k === 'subfield') { const i = this.subs.findIndex((s) => s.id === v); const j = i >= 0 ? i : this.subs.findIndex((s) => s.id.includes(v)); q.filters.push((e) => e.subIdxs.includes(j)); continue; }
        if (k === 'is') { q.filters.push((e) => (v === 'gem' ? e.gem : v === 'new' ? e.isNew : v === 'archived' ? e.archived : true)); continue; }
        if (c && (k === 'stars' || k === 'star')) { q.filters.push((e) => test(c, e.stars, '>=')); continue; }
        if (c && k === 'params') { q.filters.push((e) => e.sizes.some((p) => (c.op ? test(c, p, '=') : p >= c.n * 0.9 && p <= c.n * 1.1))); continue; }
        if (c && (k === 'mem' || k === 'vram' || k === 'ram')) { q.filters.push((e) => e.sizes.length > 0 && e.sizes[0] * Q4_GB_PER_B <= c.n); continue; }
        if (c && k === 'updated') { q.filters.push((e) => test(c, e.updated_days_ago, '<=')); continue; }
      }
      if (w.startsWith('-') && w.length > 1) { q.not.push(w.slice(1)); continue; }
      q.groups.push([w, ...(this.synonyms.get(w) || []).filter((x) => x !== w)]);
    }
    return q;
  }

  search(query, { limit = 10, offset = 0, sort = 'relevance' } = {}) {
    const q = this.parse(query);
    const wantsArchived = /\bis:archived\b/.test(String(query).toLowerCase());
    // Short Latin words must match as words: "rag" is not in "storage", "asr" is not in "quasar"
    const matchers = q.groups.map((g) => g.map((v) => (v.length <= 4 && /^[a-z0-9]+$/.test(v) ? new RegExp(`(?<![a-z0-9])${v}(?:s|es)?(?![a-z0-9])`) : v)));
    const has = (text, v) => (typeof v === 'string' ? text.includes(v) : v.test(text));
    const labelHits = matchers.map((g) => this.labelText.map((t) => g.some((v) => has(t, v))));
    const out = [];
    for (const e of this.entries) {
      if (e.archived && !wantsArchived) continue;
      if (!q.filters.every((f) => f(e))) continue;
      if (q.not.some((n) => e.text.includes(n))) continue;
      let score = e.quality * 0.35 + Math.min(6, Math.log10(e.stars + 1)) * 2.5;
      let ok = true;
      for (let g = 0; g < matchers.length; g++) {
        const own = e.nameL.slice(e.nameL.lastIndexOf('/') + 1).replace(/^[a-z-]+:/, '');
        let best = e.subIdxs.some((i) => labelHits[g][i]) ? (labelHits[g][e.subIdxs[0]] ? 14 : 9) : 0;
        for (let v = 0; v < matchers[g].length; v++) {
          const m = matchers[g][v];
          const word = q.groups[g][v];
          let pts = 0;
          if (own === word || e.nameL === word) pts = 60;
          else if (has(e.nameL, m)) pts = 26 * Math.min(1, (word.length + 4) / own.length + 0.35);
          else if (e.topics.includes(word.replace(/ /g, '-'))) pts = 18;
          else if (has(e.text, m)) pts = 12;
          // A synonym counts almost as much as the word itself, but never as an exact name
          best = Math.max(best, v === 0 ? pts : Math.min(18, pts) * 0.9);
        }
        if (best === 0) { ok = false; break; }
        score += best;
        if (e.subIdxs.length && labelHits[g][e.subIdxs[0]]) score += 5;
      }
      if (ok) out.push([score, e]);
    }
    const by = {
      relevance: (a, b) => b[0] - a[0] || a[1].id - b[1].id,
      quality: (a, b) => a[1].id - b[1].id,
      stars: (a, b) => b[1].stars - a[1].stars || a[1].id - b[1].id,
      updated: (a, b) => a[1].updated_days_ago - b[1].updated_days_ago || a[1].id - b[1].id,
    }[sort];
    if (!by) throw new Error(`Unknown sort "${sort}"`);
    out.sort(q.groups.length === 0 && sort === 'relevance' ? (a, b) => a[1].id - b[1].id : by);
    return { total: out.length, entries: out.slice(offset, offset + limit).map((x) => x[1]) };
  }

  /** Exact name first, then the best-known entry whose own name matches. */
  find(name) {
    const k = String(name || '').trim().toLowerCase().replace(/^https?:\/\/(?:www\.)?github\.com\//, '').replace(/^https?:\/\/huggingface\.co\/(datasets\/|spaces\/)?/, (_, t) => (t === 'datasets/' ? 'hf-datasets:' : t === 'spaces/' ? 'hf-spaces:' : 'hf:')).replace(/\/$|\.git$/g, '');
    if (this.byName.has(k)) return this.byName.get(k);
    if (this.byName.has(`hf:${k}`)) return this.byName.get(`hf:${k}`);
    if (!k.includes('/')) {
      const hits = this.entries.filter((e) => e.nameL.slice(Math.max(e.nameL.lastIndexOf('/'), e.nameL.indexOf(':')) + 1) === k);
      const gh = hits.filter((e) => e.platform === 'github').sort((a, b) => b.stars - a.stars);
      return gh[0] || hits[0] || null;
    }
    return null;
  }

  suggest(name, n = 5) {
    const own = String(name).split('/').pop();
    return this.search(own, { limit: n }).entries.map((e) => e.name);
  }

  alternatives(entry, limit = 8) {
    this.df ??= this.entries.reduce((m, e) => { for (const t of e.topics) m.set(t, (m.get(t) || 0) + 1); return m; }, new Map());
    const stop = new Set(['ai', 'llm', 'python', 'machine-learning', 'deep-learning', 'pytorch', 'safetensors', 'transformers', 'dataset', 'space', 'demo']);
    const w = new Map(entry.topics.filter((t) => !stop.has(t)).map((t) => [t, Math.log(this.entries.length / (this.df.get(t) || 1))]));
    const own = entry.nameL.slice(entry.nameL.lastIndexOf('/'));
    return this.entries
      .filter((e) => e !== entry && !e.archived && !(own.startsWith('/') && e.nameL.endsWith(own)))
      .map((e) => {
        let s = 0;
        e.subIdxs.forEach((x, i) => { if (entry.subIdxs.includes(x)) s += i === 0 && x === entry.subIdxs[0] ? 9 : 4; });
        if (!s) return [0, e];
        for (const t of e.topics) s += w.get(t) || 0;
        if (e.platform === entry.platform) s += 3;
        return [s + Math.min(5, Math.log10(e.stars + 1)) * 1.6 + e.quality / 25, e];
      })
      .filter((x) => x[0] > 0)
      .sort((a, b) => b[0] - a[0] || a[1].id - b[1].id)
      .slice(0, limit)
      .map((x) => x[1]);
  }

  /**
   * Models with a size that fits into `memoryGb` at Q4. Bigger is usually better among models that fit, but
   * popularity decides first, and community remixes of a model rank below the original.
   */
  modelsForMemory(memoryGb, { query = '', limit = 10 } = {}) {
    const cap = memoryGb / Q4_GB_PER_B;
    const remix = /uncensored|abliterat|heretic|merge|roleplay|distill?ed-by|\bnsfw/i;
    const { entries } = this.search(query, { limit: Infinity });
    return entries
      // Without a query the question is about language models, not about image or speech models
      .filter((e) => e.sizes.length > 0 && e.sizes[0] <= cap && (query.trim() !== '' || (e.domMask & 1) !== 0))
      .map((e) => {
        const params = Math.max(...e.sizes.filter((p) => p <= cap));
        const ageMonths = e.created ? Math.max(0, (Date.parse(this.meta.generated_at) - Date.parse(e.created)) / 2.63e9) : 12;
        const score = 14 * Math.log10(e.stars + 1) + 5 * Math.log2(1 + params) + e.quality * 0.4 - Math.min(24, ageMonths) - (remix.test(e.name) && !remix.test(query) ? 18 : 0);
        return { entry: e, params, q4_gb: Number((params * Q4_GB_PER_B).toFixed(1)), score };
      })
      .sort((a, b) => b.score - a.score || a.entry.id - b.entry.id)
      .slice(0, limit);
  }

  card(e, { full = false } = {}) {
    const out = {
      name: e.name,
      url: e.url,
      what: e.description || e.description_zh,
      ...(e.description_zh ? { what_zh: e.description_zh } : {}),
      platform: e.platform,
      [e.metric]: e.stars,
      quality: e.quality,
      license: e.license || 'not stated',
      updated_days_ago: e.updated_days_ago < 9000 ? e.updated_days_ago : null,
    };
    if (e.sizes.length) out.model_size = { billions_of_parameters: e.sizes, q4_memory_gb_smallest: Number((e.sizes[0] * Q4_GB_PER_B).toFixed(1)), basis: 'estimated from the name' };
    if (full) {
      Object.assign(out, {
        language: e.language,
        domains: this.meta.domains.filter((_, i) => e.domMask & (1 << i)).map((d) => d.id),
        subfields: e.subIdxs.map((i) => this.subs[i].id),
        topics: e.topics,
        latest_release: e.release || null,
        created: e.created || null,
        install: e.install || null,
        homepage: e.homepage || null,
        archived: e.archived,
        atlas_page: `${SITE}?entry=${encodeURI(e.name)}`,
      });
    }
    return out;
  }
}
