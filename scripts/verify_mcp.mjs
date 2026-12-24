/** End-to-end check of mcp/: starts the real server, speaks the protocol, and compares its rules with the website's. */
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import { build } from 'esbuild';
import { loadIndex, parseModelSize } from '../mcp/engine.mjs';

const failures = [];
const check = (cond, msg) => {
  if (!cond) {
    failures.push(msg);
    console.error(`FAIL: ${msg}`);
  }
};

const child = spawn(process.execPath, ['mcp/server.mjs'], { stdio: ['pipe', 'pipe', 'inherit'] });
const waiting = new Map();
const unsolicited = [];
let buf = '';
child.stdout.setEncoding('utf8');
child.stdout.on('data', (d) => {
  buf += d;
  for (let nl; (nl = buf.indexOf('\n')) >= 0; buf = buf.slice(nl + 1)) {
    const line = buf.slice(0, nl);
    let msg;
    try {
      msg = JSON.parse(line);
    } catch {
      check(false, `stdout carried something that is not a protocol message: ${line.slice(0, 80)}`);
      continue;
    }
    const done = waiting.get(msg.id);
    if (done) {
      waiting.delete(msg.id);
      done(msg);
    } else unsolicited.push(msg);
  }
});
let nextId = 1;
const raw = (s) => child.stdin.write(`${s}\n`);
const rpc = (method, params) =>
  new Promise((resolve, reject) => {
    const id = nextId++;
    const timer = setTimeout(() => reject(new Error(`${method} timed out`)), 60_000);
    waiting.set(id, (m) => { clearTimeout(timer); resolve(m); });
    raw(JSON.stringify({ jsonrpc: '2.0', id, method, params }));
  });
const call = async (name, args) => {
  const m = await rpc('tools/call', { name, arguments: args });
  return { error: m.result?.isError ? m.result.content[0].text : m.error?.message, data: m.result?.structuredContent };
};

// Handshake
const init = await rpc('initialize', { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'verify', version: '0' } });
check(init.result?.protocolVersion === '2025-06-18' && init.result.serverInfo.name === 'open-ai-index', 'initialize negotiates the protocol version');
raw(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }));
const { result: { tools } } = await rpc('tools/list', {});
check(tools.length === 8 && tools.every((t) => t.inputSchema.type === 'object' && t.description.length > 40), 'eight documented tools');

// Tools
const s = await call('search_atlas', { query: 'vllm' });
check(s.data?.entries[0].name === 'vllm-project/vllm', `search "vllm" finds the project first, got ${s.data?.entries[0]?.name}`);
const zh = await call('search_atlas', { query: '语音识别', limit: 10 });
check(zh.data?.entries.some((e) => /whisper|funasr/i.test(e.name)), 'Chinese query finds speech recognition flagships');
const ops = await call('search_atlas', { query: 'rag lang:python stars:>5000', limit: 30 });
check(ops.data?.returned > 5 && ops.data.entries.every((e) => (e.stars ?? 0) > 5000), 'operators filter the results');
const short = await call('search_atlas', { query: 'rag', limit: 50 });
check(short.data.entries.every((e) => !/^[^/]*\/[a-z-]*(?:storage|dragon)[a-z-]*$/i.test(e.name)), 'short words match whole words');
const page2 = await call('search_atlas', { query: 'agent', limit: 5, offset: 5 });
const page1 = await call('search_atlas', { query: 'agent', limit: 10 });
check(JSON.stringify(page1.data.entries.slice(5).map((e) => e.name)) === JSON.stringify(page2.data.entries.map((e) => e.name)), 'paging is stable');
const one = await call('get_entry', { name: 'https://github.com/vllm-project/vllm' });
check(one.data?.install === 'pip install vllm', `install command is the official one, got ${one.data?.install}`);
const bare = await call('get_entry', { name: 'ollama' });
check(bare.data?.name === 'ollama/ollama', 'a bare project name resolves to the flagship');
const cmp = await call('compare_entries', { names: ['vllm-project/vllm', 'sgl-project/sglang'] });
check(cmp.data?.entries.length === 2, 'compare returns both entries');
const alt = await call('find_alternatives', { name: 'qdrant/qdrant' });
check(alt.data?.entries.some((e) => /milvus|weaviate|chroma|lancedb/i.test(e.name)), 'alternatives to qdrant are vector databases');
const fit = await call('models_for_memory', { memory_gb: 8, limit: 20 });
check(fit.data?.entries.length === 20 && fit.data.entries.every((e) => e.fits.q4_memory_gb <= 8), 'models_for_memory respects the limit');
const guides = await call('task_guides', {});
check(guides.data?.guides.length >= 14, 'guides are listed');
for (const g of guides.data.guides) {
  const d = await call('task_guides', { id: g.id, lang: 'zh' });
  const gone = d.data.picks.filter((p) => !p.url).map((p) => p.name);
  if (gone.length) console.log(`  note: guide "${g.id}" recommends entries the catalog lacks: ${gone.join(', ')}`);
  check(gone.length <= 2, `guide "${g.id}" lost ${gone.length} picks`);
}
for (const section of ['rising', 'new', 'releases', 'gems']) check((await call('whats_new', { section })).data?.entries.length > 0, `whats_new ${section}`);
const fields = await call('list_fields', {});
check(fields.data?.domains.length === 15, 'list_fields returns 15 domains');

// Errors stay readable and never end the session
check(/not in the atlas/.test((await call('get_entry', { name: 'nobody/no-such-repo-xyz' })).error ?? ''), 'unknown entry explains itself');
check(/Missing argument: query/.test((await call('search_atlas', {})).error ?? ''), 'missing argument is named');
check((await rpc('tools/call', { name: 'nope' })).error?.code === -32602, 'unknown tool');
check((await rpc('no/such', {})).error?.code === -32601, 'unknown method');
raw('{not json');
await rpc('ping', {});
check(unsolicited.length === 1 && unsolicited[0].error?.code === -32700 && unsolicited[0].id === null, 'parse error is reported once, notifications are not answered');

// A request sent right before stdin closes is still answered
const last = spawnSync(process.execPath, ['mcp/server.mjs'], {
  input: `${JSON.stringify({ jsonrpc: '2.0', id: 7, method: 'tools/call', params: { name: 'search_atlas', arguments: { query: 'whisper', limit: 1 } } })}\n`, encoding: 'utf8',
});
check(JSON.parse(last.stdout.trim() || '{}').id === 7 && last.status === 0, 'pending requests are answered when stdin closes');

// The website and the server read the same size from every model name
const out = await build({ entryPoints: ['src/data/modelSize.ts'], bundle: true, write: false, format: 'esm' });
const site = await import(`data:text/javascript;base64,${Buffer.from(out.outputFiles[0].text).toString('base64')}`);
const index = await loadIndex();
const models = index.entries.filter((e) => e.platform === 'huggingface' || e.platform === 'model-hubs');
const differ = models.filter((e) => Math.abs((site.parseModelSize(e.name)?.params ?? 0) - parseModelSize(e.name)) > 1e-9);
check(differ.length === 0, `model size differs for ${differ.slice(0, 3).map((e) => e.name)}`);
for (const [name, want] of [['a/Qwen3-30B-A3B', 30], ['a/Mixtral-8x7B-v0.1', 56], ['a/SmolLM-135M', 0.135], ['01-ai/Yi', 0], ['google/gemma-4-E4B-it', 4], ['a/clip-ViT-B-32-laion2B-s34B', 0]])
  check(Math.abs(parseModelSize(name) - want) < 1e-9, `size of ${name}: ${parseModelSize(name)}, expected ${want}`);

// Command line
const cli = spawnSync(process.execPath, ['mcp/cli.mjs', 'search', 'vector database', '--limit', '3', '--json'], { encoding: 'utf8' });
check(cli.status === 0 && JSON.parse(cli.stdout).returned === 3, 'command line search');
check(spawnSync(process.execPath, ['mcp/cli.mjs', 'show', 'nobody/none'], { encoding: 'utf8' }).status === 1, 'command line reports failure');
check(fs.existsSync('mcp/README.md'), 'mcp/README.md exists');

const closed = new Promise((r) => child.on('close', r));
child.stdin.end();
check((await closed) === 0, 'server exits cleanly');
if (failures.length) {
  console.error(`verify_mcp: ${failures.length} failed`);
  process.exit(1);
}
console.log(`PASS: MCP server (${tools.length} tools), ${models.length.toLocaleString('en-US')} model names agree with the website, command line works.`);
