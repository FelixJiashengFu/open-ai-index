/** The tools offered to AI agents. The command line runs the same functions. */
const S = (description, extra = {}) => ({ type: 'string', description, ...extra });
const N = (description, extra = {}) => ({ type: 'integer', description, ...extra });
const clamp = (v, lo, hi, d) => (Number.isFinite(Number(v)) && v !== null && v !== '' ? Math.min(hi, Math.max(lo, Math.trunc(Number(v)))) : d);

const OPERATORS =
  'Words are combined with AND; Chinese and English synonyms are linked. Operators: lang:python, license:mit, platform:huggingface, ' +
  'domain:agents-apps, sub:rag-knowledge, stars:>500, params:<=8b, mem:<=16gb (model fits at Q4), updated:<=90 (days), is:gem, is:new, -word.';

function mustFind(index, name) {
  const e = index.find(name);
  if (e) return e;
  const near = index.suggest(name);
  throw new Error(`"${name}" is not in the atlas.${near.length ? ` Close matches: ${near.join(', ')}` : ''}`);
}

export const TOOLS = [
  {
    name: 'search_atlas',
    title: 'Search open-source AI',
    description: `Search the OpenAIIndex atlas of open-source AI projects, models, datasets and demos. ${OPERATORS}`,
    inputSchema: {
      type: 'object',
      properties: {
        query: S('What to look for, e.g. "speech recognition lang:python stars:>1000" or "向量数据库"'),
        limit: N('Entries to return (1-50, default 10)', { minimum: 1, maximum: 50 }),
        offset: N('Entries to skip, for paging', { minimum: 0 }),
        sort: S('Order of the results', { enum: ['relevance', 'quality', 'stars', 'updated'] }),
      },
      required: ['query'],
    },
    run(index, a) {
      const limit = clamp(a.limit, 1, 50, 10);
      const offset = clamp(a.offset, 0, 1e6, 0);
      const r = index.search(a.query, { limit, offset, sort: a.sort || 'relevance' });
      return { total_matches: r.total, returned: r.entries.length, entries: r.entries.map((e) => index.card(e)) };
    },
  },
  {
    name: 'get_entry',
    title: 'Entry details',
    description: 'Full record of one entry: license, latest release, verified install command, subfields, model size. Accepts "owner/repo", "hf:org/model", a GitHub or Hugging Face URL, or a bare project name.',
    inputSchema: { type: 'object', properties: { name: S('Entry name or URL') }, required: ['name'] },
    run: (index, a) => index.card(mustFind(index, a.name), { full: true }),
  },
  {
    name: 'compare_entries',
    title: 'Compare entries',
    description: 'Put 2 to 6 entries side by side. Stars and likes are different units, so do not rank across them.',
    inputSchema: { type: 'object', properties: { names: { type: 'array', items: { type: 'string' }, minItems: 2, maxItems: 6, description: 'Entry names or URLs' } }, required: ['names'] },
    run(index, a) {
      if (!Array.isArray(a.names) || a.names.length < 2) throw new Error('Give at least two names');
      return { entries: a.names.slice(0, 6).map((n) => index.card(mustFind(index, n), { full: true })) };
    },
  },
  {
    name: 'find_alternatives',
    title: 'Find alternatives',
    description: 'Projects that do a similar job, ranked by shared subfields and rare shared topics.',
    inputSchema: { type: 'object', properties: { name: S('Entry name or URL'), limit: N('Entries to return (1-20, default 8)', { minimum: 1, maximum: 20 }) }, required: ['name'] },
    run(index, a) {
      const e = mustFind(index, a.name);
      return { for: e.name, entries: index.alternatives(e, clamp(a.limit, 1, 20, 8)).map((x) => index.card(x)) };
    },
  },
  {
    name: 'models_for_memory',
    title: 'Models that fit my device',
    description: 'Open models that fit into a given amount of RAM or VRAM at 4-bit quantization. Sizes are estimated from model names (0.61 GB per billion parameters plus 15% overhead); long contexts need more. Without a query it returns language models; community remixes rank below originals.',
    inputSchema: {
      type: 'object',
      properties: {
        memory_gb: { type: 'number', description: 'RAM or VRAM available for the model, in GB', exclusiveMinimum: 0 },
        query: S('Optional filter, e.g. "vision", "coder", "platform:model-hubs" for Ollama and Kaggle'),
        limit: N('Entries to return (1-30, default 10)', { minimum: 1, maximum: 30 }),
      },
      required: ['memory_gb'],
    },
    run(index, a) {
      const gb = Number(a.memory_gb);
      if (!(gb > 0)) throw new Error('memory_gb must be a positive number');
      return {
        memory_gb: gb,
        entries: index.modelsForMemory(gb, { query: a.query || '', limit: clamp(a.limit, 1, 30, 10) }).map((m) => ({
          ...index.card(m.entry), fits: { billions_of_parameters: m.params, q4_memory_gb: m.q4_gb },
        })),
      };
    },
  },
  {
    name: 'task_guides',
    title: 'Task guides',
    description: 'Hand-picked tools for common tasks (run a model locally, serve, fine-tune, RAG, agents, speech, vision, chemistry ...), each with when to choose it. Without an id it lists the guides.',
    inputSchema: { type: 'object', properties: { id: S('Guide id from the list, e.g. "rag"'), lang: S('Language of the advice', { enum: ['en', 'zh'] }) } },
    run(index, a) {
      const l = a.lang === 'zh' ? 'zh' : 'en';
      if (!a.id) return { guides: index.guides.map((g) => ({ id: g.id, title: g.title[l], summary: g.summary[l] })) };
      const g = index.guides.find((x) => x.id === a.id);
      if (!g) throw new Error(`No guide "${a.id}". Available: ${index.guides.map((x) => x.id).join(', ')}`);
      return {
        id: g.id, title: g.title[l], summary: g.summary[l], caveat: g.caveat[l],
        picks: g.picks.map((p) => { const e = index.find(p.name); return { choose_when: p.when[l], ...(e ? index.card(e) : { name: p.name }) }; }),
      };
    },
  },
  {
    name: 'whats_new',
    title: 'What changed this week',
    description: 'Digest of the last weekly sync: rising projects, new entries, recent releases or little-known gems.',
    inputSchema: {
      type: 'object',
      properties: { section: S('Which list', { enum: ['rising', 'new', 'releases', 'gems'] }), limit: N('Entries to return (1-50, default 15)', { minimum: 1, maximum: 50 }) },
    },
    run(index, a) {
      const key = { rising: 'rising_repos', new: 'new_repos', releases: 'recent_releases', gems: 'niche_highlights' }[a.section || 'rising'];
      if (!key) throw new Error('section must be rising, new, releases or gems');
      return {
        synced: index.weekly.generated_at.slice(0, 10), section: a.section || 'rising',
        entries: index.weekly[key].slice(0, clamp(a.limit, 1, 50, 15)).map((r) => ({ name: r.full_name, url: r.url, what: r.desc, stars: r.stars, stars_gained: r.stars_delta, release: r.release_tag || null })),
      };
    },
  },
  {
    name: 'list_fields',
    title: 'Domains and subfields',
    description: 'The 15 domains with their subfields and entry counts. Use the ids with domain: and sub: in search_atlas.',
    inputSchema: { type: 'object', properties: { domain: S('Only this domain id') } },
    run(index, a) {
      const ds = index.meta.domains.filter((d) => !a.domain || d.id === a.domain);
      if (!ds.length) throw new Error(`No domain "${a.domain}". Available: ${index.meta.domains.map((d) => d.id).join(', ')}`);
      return {
        total_entries: index.meta.total_repos, synced: index.meta.generated_at.slice(0, 10),
        domains: ds.map((d) => ({ id: d.id, name: d.name_en, name_zh: d.name_zh, entries: d.count, subfields: d.subcategories.map((s) => ({ id: s.id, name: s.name_en, entries: s.count })) })),
      };
    },
  },
];
