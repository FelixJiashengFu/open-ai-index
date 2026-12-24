/**
 * Runs after `vite build` and adds the machine-readable side of the site to dist/:
 *
 *   data/shards/*            the catalog in slices, so the page is usable after the first one
 *   api/v1/*                 a small static JSON API (keyed objects, one file per domain and subfield)
 *   feed.xml                 Atom feed of the weekly digest
 *   llms.txt, sitemap.xml, robots.txt
 *
 * Nothing here is committed: every file is derived from public/data on each deploy.
 */
import fs from 'node:fs';
import path from 'node:path';

const ROOT = process.cwd();
const DIST = path.join(ROOT, 'dist');
const SITE = 'https://felixjiashengfu.github.io/open-ai-index/';
const REPO = 'https://github.com/FelixJiashengFu/open-ai-index';
export const HEAD_ROWS = 4000;
export const SHARD_ROWS = 10000;
const DOMAIN_TOP = 200;
const SUBFIELD_TOP = 100;

const readJson = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), 'utf8'));
const write = (rel, content) => {
  const p = path.join(DIST, rel);
  fs.mkdirSync(path.dirname(p), { recursive: true });
  fs.writeFileSync(p, typeof content === 'string' ? content : JSON.stringify(content));
  return p;
};
const xml = (s) =>
  String(s ?? '')
    // Characters XML 1.0 forbids would make the whole feed unreadable
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\ufffe\uffff]/g, '')
    .replace(/[\ud800-\udbff](?![\udc00-\udfff])|(?<![\ud800-\udbff])[\udc00-\udfff]/g, '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

if (!fs.existsSync(path.join(ROOT, 'public/data/repos.json'))) {
  console.log('build_static: public/data/repos.json is missing, nothing to derive');
  process.exit(0);
}

const meta = readJson('public/data/meta.json');
const raw = readJson('public/data/repos.json');
const zh = readJson('public/data/desc_zh.json');
const changelog = readJson('public/data/weekly_changelog.json');
const guides = readJson('src/data/guides.json');
const { rows, fields } = raw;

// 1. Shards -------------------------------------------------------------------------------------
fs.rmSync(path.join(DIST, 'data/shards'), { recursive: true, force: true });
const shards = [];
for (let from = 0; from < rows.length; ) {
  const to = Math.min(rows.length, from + (from === 0 ? HEAD_ROWS : SHARD_ROWS));
  const file = `rows-${String(shards.length).padStart(2, '0')}.json`;
  write(`data/shards/${file}`, rows.slice(from, to));
  shards.push({ file, rows: to - from });
  from = to;
}
write('data/shards/manifest.json', { v: 1, generated_at: meta.generated_at, total: rows.length, fields, shards });

// 2. JSON API -----------------------------------------------------------------------------------
const F = Object.fromEntries(fields.map((f, i) => [f, i]));
const subs = meta.domains.flatMap((d) => d.subcategories.map((s) => ({ ...s, domain: d.id })));
const entry = (row) => {
  const name = row[F.fullName];
  const platform = meta.platforms[row[F.platformIdx]].id;
  const likes = platform.startsWith('hf-') || platform === 'huggingface' || name.startsWith('kaggle:');
  return {
    name,
    platform,
    url: row[F.url] || `https://github.com/${name}`,
    description: row[F.desc],
    ...(zh[name.toLowerCase()] ? { description_zh: zh[name.toLowerCase()] } : {}),
    [likes ? 'likes' : 'stars']: row[F.stars],
    license: meta.licenses[row[F.licIdx]].name,
    language: meta.languages[row[F.langIdx]].name,
    domains: meta.domains.filter((_, i) => row[F.domMask] & (1 << i)).map((d) => d.id),
    subfields: row[F.subIdxs].map((i) => subs[i].id),
    release: row[F.releaseTag],
    updated_days_ago: row[F.pushedDays],
    quality: row[F.quality],
    install: row[F.installCmd],
  };
};
const envelope = { generated_at: meta.generated_at, license: 'MIT (catalog); each project keeps its own license', source: SITE };
const live = rows.filter((r) => !(r[F.flags] & 1));

meta.domains.forEach((d, i) => {
  const hits = live.filter((r) => r[F.domMask] & (1 << i));
  write(`api/v1/domains/${d.id}.json`, {
    ...envelope, id: d.id, name: d.name_en, name_zh: d.name_zh, total: d.count, returned: Math.min(DOMAIN_TOP, hits.length),
    entries: hits.slice(0, DOMAIN_TOP).map(entry),
  });
});
subs.forEach((s, i) => {
  const hits = live.filter((r) => r[F.subIdxs].includes(i));
  write(`api/v1/subfields/${s.id}.json`, {
    ...envelope, id: s.id, domain: s.domain, name: s.name_en, name_zh: s.name_zh, total: s.count, returned: Math.min(SUBFIELD_TOP, hits.length),
    entries: hits.slice(0, SUBFIELD_TOP).map(entry),
  });
});
write('api/v1/guides.json', { ...envelope, guides: guides.guides });
write('api/v1/weekly.json', { ...envelope, ...changelog });
// https://shields.io/badges/endpoint-badge
write('api/v1/badge.json', { schemaVersion: 1, label: 'open-source AI atlas', message: `${meta.total_repos.toLocaleString('en-US')} entries`, color: '7c3aed' });
write('api/v1/index.json', {
  ...envelope,
  name: 'OpenAIIndex static API',
  version: 1,
  total_entries: meta.total_repos,
  order: 'quality, best first; archived entries are left out',
  endpoints: {
    domains: meta.domains.map((d) => ({ id: d.id, name: d.name_en, count: d.count, url: `${SITE}api/v1/domains/${d.id}.json` })),
    subfields: subs.map((s) => ({ id: s.id, domain: s.domain, name: s.name_en, count: s.count, url: `${SITE}api/v1/subfields/${s.id}.json` })),
    guides: `${SITE}api/v1/guides.json`,
    weekly: `${SITE}api/v1/weekly.json`,
    badge: `${SITE}api/v1/badge.json`,
    full_catalog: { rows: `${SITE}data/repos.json`, meta: `${SITE}data/meta.json`, note: 'columnar; see "fields" for the column names' },
  },
});

// 3. Atom feed ----------------------------------------------------------------------------------
const date = changelog.generated_at.slice(0, 10);
const link = (name) => `${SITE}?entry=${encodeURI(name).replace(/&/g, '%26').replace(/#/g, '%23').replace(/\+/g, '%2B')}`;
const list = (items, n, fmt) => `<ul>${items.slice(0, n).map((x) => `<li><a href="${xml(link(x.full_name))}">${xml(x.full_name)}</a> ${xml(fmt(x))}</li>`).join('')}</ul>`;
const digest = [
  `<p>${meta.total_repos.toLocaleString('en-US')} entries, ${meta.weekly_new_count.toLocaleString('en-US')} new this week.</p>`,
  '<h3>Rising</h3>', list(changelog.rising_repos, 15, (x) => `+${x.stars_delta.toLocaleString('en-US')} · ${x.desc}`),
  '<h3>New</h3>', list(changelog.new_repos, 15, (x) => x.desc),
  '<h3>Niche gems</h3>', list(changelog.niche_highlights, 10, (x) => x.desc),
].join('');
const feedEntry = (id, title, href, body) =>
  `<entry><id>${xml(id)}</id><title>${xml(title)}</title><link href="${xml(href)}"/><updated>${changelog.generated_at}</updated><content type="html">${xml(body)}</content></entry>`;
write('feed.xml', [
  '<?xml version="1.0" encoding="utf-8"?>',
  '<feed xmlns="http://www.w3.org/2005/Atom">',
  `<id>${SITE}</id><title>OpenAIIndex weekly</title><subtitle>New and rising open-source AI, every Monday</subtitle>`,
  `<link href="${SITE}"/><link rel="self" href="${SITE}feed.xml"/><updated>${changelog.generated_at}</updated><author><name>OpenAIIndex</name></author>`,
  feedEntry(`${SITE}weekly/${date}`, `Open-source AI, week of ${date}`, `${SITE}?tab=weekly`, digest),
  ...changelog.new_repos.slice(0, 25).map((x) => feedEntry(`${SITE}new/${date}/${encodeURI(x.full_name)}`, `New: ${x.full_name}`, link(x.full_name), `<p>${xml(x.desc)}</p><p><a href="${xml(x.url)}">${xml(x.url)}</a></p>`)),
  '</feed>',
].join('\n'));

// 4. For crawlers and language models --------------------------------------------------------------
write('llms.txt', `# OpenAIIndex

> Bilingual (Chinese and English) atlas of ${meta.total_repos.toLocaleString('en-US')} open-source AI projects, models and datasets from ${meta.platforms.filter((p) => p.count > 0).length} platforms, synced every Monday. Last sync: ${date}.

Use the JSON API to look up tools. Entries are ordered by a documented quality score, best first. "stars" are repository stars; "likes" are Hugging Face likes or Kaggle votes.

## API
- [Endpoint index](${SITE}api/v1/index.json): every domain and subfield file with its entry count
- [Task guides](${SITE}api/v1/guides.json): ${guides.guides.length} tasks with hand-picked tools and when to choose each
- [Weekly digest](${SITE}api/v1/weekly.json): new, rising and recently released entries
- [MCP server](${REPO}/tree/main/mcp): search, compare and pick models from an AI agent

## Domains
${meta.domains.map((d) => `- [${d.name_en}](${SITE}api/v1/domains/${d.id}.json): ${d.desc_en} ${d.count.toLocaleString('en-US')} entries`).join('\n')}

## Docs
- [README](${REPO}#readme)
- [Methodology](${REPO}/blob/main/docs/METHODOLOGY_AND_ARCHITECTURE.md): ranking formula, noise filters and deduplication
`);
const pages = ['', '?tab=guides', '?tab=weekly', '?tab=insights', ...meta.domains.map((d) => `?domain=${d.id}`)];
write('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${pages.map((p) => `<url><loc>${xml(SITE + p)}</loc><lastmod>${date}</lastmod></url>`).join('\n')}\n</urlset>\n`);

console.log(`build_static: ${shards.length} shards, ${meta.domains.length} domain and ${subs.length} subfield API files, feed.xml, llms.txt, sitemap.xml`);
