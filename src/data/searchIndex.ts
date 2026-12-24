import type { RepoRecord } from '../types/catalog';

/**
 * Word-level inverted index over each record's own search text.
 *
 * A query variant without whitespace occurs in a record's text exactly when it is a substring of one
 * of that record's whitespace-delimited tokens. So instead of scanning 18M characters of record text
 * per variant, a variant is scanned against the much smaller vocabulary of distinct tokens, and the
 * posting lists of the matching tokens give the records. Variants with spaces are narrowed by their
 * pieces and then confirmed with includes() on the few candidates, so results are identical to a full
 * substring scan.
 */
interface VocabBlob {
  blob: string;
  tokens: string[];
  /** starts[k] is where token k begins in blob; starts[tokens] is blob.length. */
  starts: Int32Array;
  postings: Int32Array[];
}

export interface TextIndex {
  size: number;
  texts: string[];
  /** Tokens made only of one-byte characters (kept apart so their blob stays a fast one-byte string). */
  narrow: VocabBlob;
  /**
   * Bigram index over the one-byte tokens, in compressed rows: the ids of the tokens holding the
   * bigram (a, b) are bigramTokens[bigramStart[k]..bigramStart[k+1]) with k = a * 256 + b.
   */
  bigramStart: Int32Array;
  bigramTokens: Int32Array;
  /** Tokens with any character above U+00FF, such as CJK. */
  wide: VocabBlob;
}

const SEP = '\u0000';
const SPLIT_RE = /[\s\u0000]+/;
const WIDE_RE = /[^\u0000-\u00ff]/;

// Kept on the records array under registry symbols (not a module-level WeakMap), so every copy of
// this module, such as separately bundled scripts, finds the index that hydration built.
const TEXT_KEY = Symbol.for('open-ai-index.textIndex');
const LABEL_KEY = Symbol.for('open-ai-index.labelLists');
type Holder = RepoRecord[] & { [TEXT_KEY]?: TextIndex; [LABEL_KEY]?: LabelLists };

function attach<K extends typeof TEXT_KEY | typeof LABEL_KEY>(repos: RepoRecord[], key: K, value: NonNullable<Holder[K]>): void {
  Object.defineProperty(repos, key, { value, enumerable: false, configurable: true });
}

/** Runs a step generator to its end without pausing. */
export function runSteps<T>(steps: Generator<void, T>): T {
  for (;;) {
    const r = steps.next();
    if (r.done) return r.value;
  }
}

/** Runs a step generator in short slices, so the page keeps answering taps while a big index is built. */
export async function runStepsAsync<T>(steps: Generator<void, T>, signal?: AbortSignal, sliceMs = 14): Promise<T> {
  let start = performance.now();
  for (;;) {
    const r = steps.next();
    if (r.done) return r.value;
    if (performance.now() - start > sliceMs) {
      await new Promise<void>((resolve) => setTimeout(resolve, 0));
      if (signal?.aborted) throw new DOMException('Aborted', 'AbortError');
      start = performance.now();
    }
  }
}

function* makeBlob(tokens: string[], lists: Map<string, number[]>): Generator<void, VocabBlob> {
  const starts = new Int32Array(tokens.length + 1);
  const postings: Int32Array[] = new Array(tokens.length);
  let pos = 0;
  for (let k = 0; k < tokens.length; k++) {
    starts[k] = pos;
    pos += tokens[k].length + 1;
    postings[k] = Int32Array.from(lists.get(tokens[k]) as number[]);
    if ((k & 2047) === 2047) yield;
  }
  starts[tokens.length] = pos;
  return { blob: tokens.join(SEP) + SEP, tokens, starts, postings };
}

function* buildBigrams(tokens: string[]): Generator<void, { bigramStart: Int32Array; bigramTokens: Int32Array }> {
  const counts = new Int32Array(65537);
  const lastSeen = new Int32Array(65536).fill(-1);
  for (let t = 0; t < tokens.length; t++) {
    if ((t & 4095) === 4095) yield;
    const tok = tokens[t];
    for (let c = 0; c + 1 < tok.length; c++) {
      const k = (tok.charCodeAt(c) << 8) | tok.charCodeAt(c + 1);
      if (lastSeen[k] !== t) {
        lastSeen[k] = t;
        counts[k + 1]++;
      }
    }
  }
  for (let k = 0; k < 65536; k++) counts[k + 1] += counts[k];
  const bigramStart = counts;
  const fill = bigramStart.slice(0, 65536);
  const bigramTokens = new Int32Array(bigramStart[65536]);
  lastSeen.fill(-1);
  for (let t = 0; t < tokens.length; t++) {
    if ((t & 4095) === 4095) yield;
    const tok = tokens[t];
    for (let c = 0; c + 1 < tok.length; c++) {
      const k = (tok.charCodeAt(c) << 8) | tok.charCodeAt(c + 1);
      if (lastSeen[k] !== t) {
        lastSeen[k] = t;
        bigramTokens[fill[k]++] = t;
      }
    }
  }
  return { bigramStart, bigramTokens };
}

export function buildTextIndex(repos: RepoRecord[]): TextIndex {
  return (repos as Holder)[TEXT_KEY] ?? runSteps(textIndexSteps(repos));
}

export function* textIndexSteps(repos: RepoRecord[]): Generator<void, TextIndex> {
  const lists = new Map<string, number[]>();
  const texts: string[] = new Array(repos.length);
  for (let i = 0; i < repos.length; i++) {
    if ((i & 511) === 511) yield;
    const text = repos[i].searchTextLower;
    texts[i] = text;
    const toks = text.split(SPLIT_RE);
    for (let t = 0; t < toks.length; t++) {
      const tok = toks[t];
      if (!tok) continue;
      const list = lists.get(tok);
      if (list === undefined) lists.set(tok, [i]);
      else if (list[list.length - 1] !== i) list.push(i);
    }
  }
  const narrowTokens: string[] = [];
  const wideTokens: string[] = [];
  for (const tok of lists.keys()) (WIDE_RE.test(tok) ? wideTokens : narrowTokens).push(tok);
  const { bigramStart, bigramTokens } = yield* buildBigrams(narrowTokens);
  const index: TextIndex = {
    size: repos.length,
    texts,
    narrow: yield* makeBlob(narrowTokens, lists),
    wide: yield* makeBlob(wideTokens, lists),
    bigramStart,
    bigramTokens,
  };
  attach(repos, TEXT_KEY, index);
  return index;
}

function markPiece(vb: VocabBlob, piece: string, hits: Uint8Array): void {
  const { blob, starts, postings } = vb;
  const last = starts.length - 2;
  if (last < 0) return;
  let from = 0;
  let tok = 0;
  for (;;) {
    const at = blob.indexOf(piece, from);
    if (at < 0) return;
    let lo = tok;
    let hi = last;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (starts[mid] <= at) lo = mid;
      else hi = mid - 1;
    }
    tok = lo;
    const list = postings[tok];
    for (let j = 0; j < list.length; j++) hits[list[j]] = 1;
    from = starts[tok + 1];
  }
}

/** One-byte tokens holding the piece, found through the piece's rarest bigram. */
function markNarrowByBigram(index: TextIndex, piece: string, hits: Uint8Array): void {
  const { bigramStart, bigramTokens, narrow } = index;
  let best = -1;
  let bestLen = Infinity;
  for (let c = 0; c + 1 < piece.length; c++) {
    const k = (piece.charCodeAt(c) << 8) | piece.charCodeAt(c + 1);
    const len = bigramStart[k + 1] - bigramStart[k];
    if (len < bestLen) {
      bestLen = len;
      best = k;
    }
  }
  if (best < 0 || bestLen === 0) return;
  const exact = piece.length === 2;
  for (let j = bigramStart[best]; j < bigramStart[best + 1]; j++) {
    const t = bigramTokens[j];
    if (!exact && !narrow.tokens[t].includes(piece)) continue;
    const list = narrow.postings[t];
    for (let q = 0; q < list.length; q++) hits[list[q]] = 1;
  }
}

function pieceHits(index: TextIndex, piece: string): Uint8Array {
  const hits = new Uint8Array(index.size);
  markPiece(index.wide, piece, hits);
  if (!WIDE_RE.test(piece)) {
    if (piece.length >= 2) markNarrowByBigram(index, piece, hits);
    else markPiece(index.narrow, piece, hits);
  }
  return hits;
}

/**
 * Drops variants that contain another variant of the same group: any record matching the longer one
 * also matches the shorter one, so the result is unchanged and the scan is cheaper.
 */
function minimalVariants(variants: string[]): string[] {
  const uniq = Array.from(new Set(variants.filter((v) => v && !v.includes(SEP))));
  return uniq.filter((v) => !uniq.some((o) => o !== v && o.length < v.length && v.includes(o)));
}

/** Marks every record whose own search text contains any of the variants as a substring. */
export function textHits(repos: RepoRecord[], variants: string[], pieceCache = new Map<string, Uint8Array>()): Uint8Array {
  const index = buildTextIndex(repos);
  const out = new Uint8Array(index.size);
  const piece = (p: string) => {
    let h = pieceCache.get(p);
    if (!h) {
      h = pieceHits(index, p);
      pieceCache.set(p, h);
    }
    return h;
  };
  for (const v of minimalVariants(variants)) {
    const pieces = v.split(SPLIT_RE).filter(Boolean);
    if (pieces.length === 0) continue;
    if (pieces.length === 1 && pieces[0] === v) {
      const h = piece(v);
      for (let i = 0; i < h.length; i++) out[i] |= h[i];
      continue;
    }
    // Phrase: records holding its longest piece (usually the rarest) are the candidates, and the
    // exact phrase is then confirmed in each candidate's text.
    let longest = pieces[0];
    for (const p of pieces) if (p.length > longest.length) longest = p;
    const cand = piece(longest);
    const texts = index.texts;
    for (let i = 0; i < cand.length; i++) {
      if (cand[i] && !out[i] && texts[i].includes(v)) out[i] = 1;
    }
  }
  return out;
}

/** Record ids per shared label, so a label match marks its records without visiting the whole catalog. */
export interface LabelLists {
  domains: Int32Array[];
  subs: Int32Array[];
  platforms: Int32Array[];
  sources: Int32Array[];
  languages: Int32Array[];
}


function pushTo(map: number[][], key: number, i: number): void {
  (map[key] ??= []).push(i);
}

function freeze(map: number[][]): Int32Array[] {
  const out: Int32Array[] = [];
  for (let k = 0; k < map.length; k++) out[k] = Int32Array.from(map[k] ?? []);
  return out;
}

export function buildLabelLists(repos: RepoRecord[]): LabelLists {
  const cached = (repos as Holder)[LABEL_KEY];
  if (cached) return cached;
  const domains: number[][] = [];
  const subs: number[][] = [];
  const platforms: number[][] = [];
  const sources: number[][] = [];
  const languages: number[][] = [];
  for (let i = 0; i < repos.length; i++) {
    const r = repos[i];
    const mask = r.domMask !== 0 ? r.domMask : 1 << r.primaryDomIdx;
    for (let b = 0; b < 31; b++) if (mask & (1 << b)) pushTo(domains, b, i);
    for (let b = 0; b < 31; b++) if (r.srcMask & (1 << b)) pushTo(sources, b, i);
    for (const s of r.subIdxs) pushTo(subs, s, i);
    pushTo(platforms, r.platformIdx, i);
    if (r.langIdx >= 0) pushTo(languages, r.langIdx, i);
  }
  const lists: LabelLists = {
    domains: freeze(domains),
    subs: freeze(subs),
    platforms: freeze(platforms),
    sources: freeze(sources),
    languages: freeze(languages),
  };
  attach(repos, LABEL_KEY, lists);
  return lists;
}

/** Marks into hits every record that carries one of the matched labels. */
export function markLabelHits(
  repos: RepoRecord[],
  lm: { domBits: number; subs: Uint8Array; plats: Uint8Array; srcBits: number; langs: Uint8Array },
  hits: Uint8Array,
): void {
  const L = buildLabelLists(repos);
  const mark = (ids: Int32Array | undefined) => {
    if (!ids) return;
    for (let j = 0; j < ids.length; j++) hits[ids[j]] = 1;
  };
  for (let b = 0; b < 31; b++) {
    if (lm.domBits & (1 << b)) mark(L.domains[b]);
    if (lm.srcBits & (1 << b)) mark(L.sources[b]);
  }
  for (let k = 0; k < lm.subs.length; k++) if (lm.subs[k] === 1) mark(L.subs[k]);
  for (let k = 0; k < lm.plats.length; k++) if (lm.plats[k] === 1) mark(L.platforms[k]);
  for (let k = 0; k < lm.langs.length; k++) if (lm.langs[k] === 1) mark(L.languages[k]);
}
