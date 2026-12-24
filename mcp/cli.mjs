#!/usr/bin/env node
/** Command line for the atlas: the MCP tools with short names and readable output. */
import { loadIndex, SITE } from './engine.mjs';
import { TOOLS } from './tools.mjs';

const USAGE = `OpenAIIndex command line

  oai-index search <words and operators>   e.g. search "rag lang:python stars:>1000"
  oai-index show <name>                    e.g. show vllm-project/vllm
  oai-index compare <name> <name> ...
  oai-index alternatives <name>
  oai-index fits <GB> [words]              models that run in that much memory at Q4
  oai-index guide [id]                     task guides
  oai-index new [rising|new|releases|gems]
  oai-index fields [domain]

Options: --limit N  --sort relevance|quality|stars|updated  --zh  --json
Website: ${SITE}`;

const argv = process.argv.slice(2);
const opt = { json: false, zh: false };
const pos = [];
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--json') opt.json = true;
  else if (a === '--zh') opt.zh = true;
  else if (a === '--limit') opt.limit = Number(argv[++i]);
  else if (a === '--sort') opt.sort = argv[++i];
  else if (a === '-h' || a === '--help') pos.unshift('help');
  else pos.push(a);
}
const [cmd, ...rest] = pos;
const tool = (name) => TOOLS.find((t) => t.name === name);
const plan = {
  search: () => [tool('search_atlas'), { query: rest.join(' '), limit: opt.limit, sort: opt.sort }],
  show: () => [tool('get_entry'), { name: rest[0] }],
  compare: () => [tool('compare_entries'), { names: rest }],
  alternatives: () => [tool('find_alternatives'), { name: rest[0], limit: opt.limit }],
  fits: () => [tool('models_for_memory'), { memory_gb: parseFloat(rest[0]), query: rest.slice(1).join(' '), limit: opt.limit }],
  guide: () => [tool('task_guides'), { id: rest[0], lang: opt.zh ? 'zh' : 'en' }],
  new: () => [tool('whats_new'), { section: rest[0], limit: opt.limit }],
  fields: () => [tool('list_fields'), { domain: rest[0] }],
}[cmd];

if (!plan) {
  console.log(USAGE);
  process.exit(cmd && cmd !== 'help' ? 2 : 0);
}

const n = (v) => Number(v).toLocaleString('en-US');
function printEntry(e, i) {
  const pop = e.stars !== undefined ? `★ ${n(e.stars)}` : e.likes !== undefined ? `♥ ${n(e.likes)}` : '';
  const size = e.fits ? `${e.fits.billions_of_parameters}B, ${e.fits.q4_memory_gb} GB at Q4` : '';
  if (e.choose_when) console.log(`\n${e.choose_when}`);
  console.log(`${i === undefined || e.choose_when ? '' : `${String(i + 1).padStart(2)}. `}${e.name}  ${[pop, size, e.license, e.stars_gained ? `+${n(e.stars_gained)}` : '', e.release].filter(Boolean).join(' · ')}`);
  const what = (opt.zh && e.what_zh) || e.what;
  if (what) console.log(`    ${what.slice(0, 160)}`);
}

try {
  const [t, args] = plan();
  const out = t.run(await loadIndex(), args);
  if (opt.json || cmd === 'show' || cmd === 'compare') console.log(JSON.stringify(out, null, 2));
  else if (out.domains) out.domains.forEach((d) => { console.log(`${d.id}  ${n(d.entries)}`); d.subfields.forEach((s) => console.log(`    ${s.id}  ${n(s.entries)}`)); });
  else if (out.guides) out.guides.forEach((g) => console.log(`${g.id.padEnd(20)} ${g.title}`));
  else {
    if (out.title) console.log(`${out.title}\n${out.summary}`);
    if (out.total_matches !== undefined) console.log(`${n(out.total_matches)} matches`);
    (out.entries || out.picks).forEach(printEntry);
    if (out.caveat) console.log(`\n${out.caveat}`);
  }
} catch (e) {
  console.error(e.message);
  process.exit(1);
}
