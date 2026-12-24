/**
 * Model size read from a model's name ("Qwen3.5-4B", "Mixtral-8x7B", "Qwen3-30B-A3B", "stories15M").
 * It is an estimate for filtering and planning, not a measurement: the UI always says so.
 */
export interface ModelSize {
  /** Total parameters in billions. */
  params: number;
  /** Active parameters per token of a mixture-of-experts model, in billions. */
  active?: number;
}

/** Bytes per parameter of common weight formats. Q4_K_M mixes 4- and 6-bit blocks, hence more than 0.5. */
export const BYTES_PER_PARAM = { fp16: 2, q8: 1.06, q4: 0.61 } as const;
/** Room for the KV cache and runtime buffers at a moderate context length. */
export const RUNTIME_OVERHEAD = 1.15;

const MOE_RE = /(?:^|[^a-z0-9.])(\d{1,2})x(\d+(?:\.\d+)?)b(?![a-z])/i;
const BILLION_RE = /(?:^|[^a-z0-9.])e?(\d+(?:\.\d+)?)b(?![a-z])/i;
const ACTIVE_RE = /(?:^|[^a-z0-9.])a(\d+(?:\.\d+)?)b(?![a-z])/i;
const TRILLION_RE = /(?:^|[^a-z0-9.])(\d(?:\.\d+)?)t(?![a-z0-9])/i;
const MILLION_RE = /(?:^|[^a-z0-9.]|[a-z])(\d{2,4})m(?![a-z0-9])/i;

export function parseModelSize(name: string): ModelSize | null {
  // The owner may contain digits too ("01-ai/…"), so only the model's own name counts.
  const own = name.slice(name.lastIndexOf('/') + 1).replace(/_/g, '-');
  const moe = MOE_RE.exec(own);
  if (moe) {
    const per = Number(moe[2]);
    return { params: Number(moe[1]) * per, active: per * 2 };
  }
  const active = ACTIVE_RE.exec(own);
  const b = BILLION_RE.exec(own);
  if (b) {
    const params = Number(b[1]);
    if (params > 0 && params <= 3000) return active ? { params, active: Number(active[1]) } : { params };
  }
  const t = TRILLION_RE.exec(own);
  if (t) return { params: Number(t[1]) * 1000 };
  const m = MILLION_RE.exec(own);
  if (m) return { params: Number(m[1]) / 1000 };
  return null;
}

/** Sizes listed in an Ollama description: "Sizes: 0.8b, 2b, 27b." */
export function parseSizeList(desc: string): number[] {
  const at = desc.indexOf('Sizes:');
  if (at < 0) return [];
  const out: number[] = [];
  for (const m of desc.slice(at).matchAll(/e?(\d+(?:\.\d+)?)([bm])\b/gi)) {
    out.push(m[2].toLowerCase() === 'm' ? Number(m[1]) / 1000 : Number(m[1]));
  }
  return out;
}

export function weightGb(params: number, format: keyof typeof BYTES_PER_PARAM): number {
  return params * BYTES_PER_PARAM[format];
}

/** Memory needed to run the model at Q4, in GB, including runtime overhead. */
export function q4MemoryGb(params: number): number {
  return weightGb(params, 'q4') * RUNTIME_OVERHEAD;
}

export function formatParams(params: number): string {
  if (params >= 1000) return `${+(params / 1000).toFixed(2)}T`;
  if (params >= 1) return `${+params.toFixed(1)}B`;
  return `${Math.round(params * 1000)}M`;
}

export function formatGb(gb: number): string {
  if (gb < 1) return `${Math.max(1, Math.round(gb * 1000))} MB`;
  return `${gb < 10 ? gb.toFixed(1) : Math.round(gb).toLocaleString()} GB`;
}
