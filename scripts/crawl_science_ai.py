#!/usr/bin/env python3
"""
OpenAIIndex — AI Model Hubs, Dataset Hubs, Archives & Research-Software Crawler.

Writes normalized records to `.cache/ext_science_ai.json` (Python 3.12 stdlib only).

Sources (8):
  1. Hugging Face models   (ranked by downloads, likes, trending)   platform=huggingface  source=huggingface
  2. Hugging Face datasets (ranked by downloads, likes)             platform=hf-datasets  source=hfdatasets
  3. Hugging Face Spaces   (ranked by likes)                        platform=hf-spaces    source=hfspaces
  4. Ollama model library  (ranked by pulls)                        platform=model-hubs   source=ollama
  5. Kaggle Models         (ranked by downloads)                    platform=model-hubs   source=kaggle
  6. CRAN task views: MachineLearning, NLP, ModelDeployment         platform=packages     source=cran
  7. Research Software Directory + Helmholtz RSD (AI subset)        platform=zenodo       source=rsd
  8. Zenodo software records (AI queries)                           platform=zenodo       source=zenodo

The hubs hold millions of entries, almost all of them personal uploads. Every connector ranks by
community use (downloads, likes, pulls), drops quantized re-uploads, test fixtures, leaderboard dumps
and NSFW content, and keeps a capped head of the distribution.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ext_common import (  # noqa: E402
    CACHE_DIR,
    GENERIC_TRAP_RE,
    _pace,
    clean_html,
    extract_github_url,
    http_get_json,
    http_get_text,
    make_record,
    run_connectors,
)
from http_utils import DEFAULT_USER_AGENT  # noqa: E402
from taxonomy import STRONG_AI_TERMS_RE  # noqa: E402

DEFAULT_OUT = CACHE_DIR / "ext_science_ai.json"


def is_ai(*texts: Any) -> bool:
    return bool(STRONG_AI_TERMS_RE.search(" ".join(str(t or "") for t in texts)))


def _first_http(field: str) -> str:
    for tok in re.split(r"[\s,;]+", field or ""):
        if tok.startswith("http"):
            return tok.rstrip(",;.)")
    return ""


def _log_rank(likes: int, downloads: int) -> float:
    return math.log10(likes + 1) * 2.0 + math.log10(downloads + 1)


# ---------------------------------------------------------------------------
# Hugging Face Hub (cursor pagination via the Link header)
# ---------------------------------------------------------------------------

HF_API = "https://huggingface.co/api"
_LINK_NEXT_RE = re.compile(r'<([^>]+)>;\s*rel="next"')

# Re-uploads, test fixtures and auto-generated dumps that would otherwise crowd out real models
HF_NOISE_RE = re.compile(
    r"(?:^|/)(?:mradermacher|bartowski|thebloke|quantfactory|lmstudio-community|tensorblock|"
    r"featherless-ai-quants|maziyarpanahi|second-state|gaianet|nm-testing|"
    r"hf-internal-testing|trl-internal-testing|peft-internal-testing|optimum-internal-testing|"
    r"hf-tiny-model-private|fxmarty|katuni4ka|echarlaix|ybelkada|hf-doc-build|huggingface-course|"
    r"open-llm-leaderboard|open-llm-leaderboard-old|lmms-lab-eval|mteb-results|"
    r"llamafactory-test|unsloth-test|test-org|testorg)(?:/|$)|"
    r"-gguf\b|-awq\b|-gptq\b|-exl2\b|-mlx\b|-4bit\b|-8bit\b|-bnb-|\bgguf\b|"
    r"tiny-random|tiny-model|random-tiny|dummy|-test$|_test$|/test-|details_|-requests$|-results$|-private$",
    re.I,
)
HF_NSFW_TAGS = {"not-for-all-audiences", "nsfw"}
# Spaces are demos and leaderboards, so only test fixtures count as noise there
# (the open-llm-leaderboard org publishes noise datasets but its flagship Space)
HF_SPACE_NOISE_RE = re.compile(
    r"(?:^|/)(?:hf-internal-testing|trl-internal-testing|peft-internal-testing|optimum-internal-testing|"
    r"hf-doc-build|test-org|testorg)(?:/|$)|tiny-random|dummy|-test$|_test$|/test-|-private$",
    re.I,
)

HF_MODEL_FIELDS = ["downloads", "likes", "tags", "pipeline_tag", "library_name", "createdAt", "lastModified", "cardData"]
HF_DATASET_FIELDS = ["downloads", "likes", "tags", "createdAt", "lastModified", "cardData", "description"]
HF_SPACE_FIELDS = ["likes", "tags", "sdk", "createdAt", "lastModified", "cardData"]


def _hf_headers() -> dict[str, str]:
    hdrs = {"User-Agent": DEFAULT_USER_AGENT, "Accept": "application/json"}
    token = os.environ.get("HF_TOKEN", "").strip()
    if token:
        hdrs["Authorization"] = f"Bearer {token}"
    return hdrs


def _hf_pages(kind: str, params: dict[str, str], fields: list[str], max_pages: int, budget_s: float) -> list[dict[str, Any]]:
    """Walk up to `max_pages` pages of 1000 items, following the cursor in the Link header."""
    q = urllib.parse.urlencode(params) + "".join(f"&expand[]={f}" for f in fields)
    url = f"{HF_API}/{kind}?{q}&limit=1000"
    out: list[dict[str, Any]] = []
    t0 = time.monotonic()
    for _ in range(max_pages):
        if time.monotonic() - t0 > budget_s:
            print(f"  [hf:{kind}] time budget reached after {len(out)} items", flush=True)
            break
        body = ""
        link = ""
        for attempt in range(4):
            _pace(url, 1.0)
            try:
                req = urllib.request.Request(url, headers=_hf_headers())
                with urllib.request.urlopen(req, timeout=120) as resp:
                    body = resp.read().decode("utf-8", errors="replace")
                    link = resp.headers.get("Link") or ""
                break
            except Exception as e:
                code = getattr(e, "code", 0)
                if attempt < 3 and code in (0, 429, 500, 502, 503, 504):
                    time.sleep(10.0 * (attempt + 1) if code == 429 else 3.0 * (attempt + 1))
                    continue
                print(f"  [hf:{kind}] page failed: {e}", flush=True)
                return out
        try:
            items = json.loads(body)
        except Exception:
            break
        if not isinstance(items, list) or not items:
            break
        out.extend(i for i in items if isinstance(i, dict))
        m = _LINK_NEXT_RE.search(link)
        if not m:
            break
        url = m.group(1)
    return out


def _hf_tags(it: dict[str, Any]) -> tuple[list[str], set[str]]:
    raw = [t for t in (it.get("tags") or []) if isinstance(t, str)]
    plain = [t for t in raw if ":" not in t and t not in ("region", "endpoints_compatible")]
    keyed = {t.split(":", 1)[1] for t in raw if t.startswith(("task_categories:", "task_ids:"))}
    return plain, keyed


def _hf_license(card: dict[str, Any], tags: list[Any]) -> str:
    lic = card.get("license")
    if isinstance(lic, list):
        lic = lic[0] if lic else ""
    if not lic:
        for t in tags:
            if isinstance(t, str) and t.startswith("license:"):
                return t.split(":", 1)[1]
    return str(lic or "")


def _cap(records: dict[str, tuple[float, dict[str, Any]]], cap: int) -> list[dict[str, Any]]:
    ranked = sorted(records.values(), key=lambda kv: -kv[0])
    return [r for _, r in ranked[:cap]]


def crawl_huggingface(mode: str) -> list[dict[str, Any]]:
    full = mode == "full"
    budget = float(os.environ.get("CRAWLER_HF_BUDGET_MIN", "25" if full else "8")) * 60
    cap = int(os.environ.get("CRAWLER_HF_MODEL_CAP", "14000"))
    items: list[dict[str, Any]] = []
    for sort, pages in (("downloads", 18 if full else 5), ("likes", 10 if full else 3), ("trendingScore", 1)):
        items += _hf_pages("models", {"sort": sort, "direction": "-1"}, HF_MODEL_FIELDS, pages, budget / 3)
    out: dict[str, tuple[float, dict[str, Any]]] = {}
    for it in items:
        rid = str(it.get("id") or it.get("modelId") or "")
        key = f"hf:{rid.lower()}"
        if not rid or "/" not in rid or key in out:
            continue
        downloads = int(it.get("downloads") or 0)
        likes = int(it.get("likes") or 0)
        if likes < 10 and downloads < 5000:
            continue
        plain, _ = _hf_tags(it)
        if HF_NOISE_RE.search(rid) or HF_NSFW_TAGS & set(plain) or GENERIC_TRAP_RE.search(rid):
            continue
        card = it.get("cardData") or {}
        pipeline = str(it.get("pipeline_tag") or card.get("pipeline_tag") or "")
        library = str(it.get("library_name") or card.get("library_name") or "")
        base = card.get("base_model")
        base = base[0] if isinstance(base, list) and base else base
        parts = [f"{pipeline.replace('-', ' ').capitalize()} model" if pipeline else "Model"]
        if library:
            parts.append(f"for {library}")
        if isinstance(base, str) and base and base.lower() != rid.lower():
            parts.append(f"based on {base}")
        desc = " ".join(parts) + " on Hugging Face" + (" (tags: " + ", ".join(plain[:6]) + ")" if plain else "")
        topics = ([f"pipeline-{pipeline}"] if pipeline else []) + plain[:9]
        rec = make_record(
            rec_id=key,
            full_name=f"hf:{rid}",
            platform="huggingface",
            source="huggingface",
            url=f"https://huggingface.co/{rid}",
            description=desc,
            stars=likes,
            downloads=downloads,
            language="Python",
            license_str=_hf_license(card, it.get("tags") or []),
            topics=topics,
            created_at=str(it.get("createdAt") or ""),
            pushed_at=str(it.get("lastModified") or it.get("createdAt") or ""),
            install_cmd=f"hf download {rid}",
        )
        rec["pipeline_tag"] = pipeline
        out[key] = (_log_rank(likes, downloads), rec)
    return _cap(out, cap)


def crawl_hf_datasets(mode: str) -> list[dict[str, Any]]:
    full = mode == "full"
    budget = float(os.environ.get("CRAWLER_HF_BUDGET_MIN", "25" if full else "8")) * 60 / 2
    cap = int(os.environ.get("CRAWLER_HF_DATASET_CAP", "5000"))
    items: list[dict[str, Any]] = []
    for sort, pages in (("downloads", 6 if full else 2), ("likes", 4 if full else 1), ("trendingScore", 1)):
        items += _hf_pages("datasets", {"sort": sort, "direction": "-1"}, HF_DATASET_FIELDS, pages, budget / 3)
    out: dict[str, tuple[float, dict[str, Any]]] = {}
    for it in items:
        rid = str(it.get("id") or "")
        key = f"hf-datasets:{rid.lower()}"
        if not rid or "/" not in rid or key in out:
            continue
        downloads = int(it.get("downloads") or 0)
        likes = int(it.get("likes") or 0)
        if likes < 5 and downloads < 2000:
            continue
        plain, tasks = _hf_tags(it)
        if HF_NOISE_RE.search(rid) or HF_NSFW_TAGS & set(plain) or GENERIC_TRAP_RE.search(rid):
            continue
        card = it.get("cardData") or {}
        pretty = clean_html(card.get("pretty_name"), 100)
        body = clean_html(it.get("description"), 320)
        body = re.sub(r"See the full description on the dataset page:.*$", "", body).strip(" .…")
        if pretty and body.lower().startswith(pretty.lower()):
            body = body[len(pretty):].strip(" :.-")
        desc = f"{pretty}: {body}" if pretty and body else (body or pretty or "Dataset on Hugging Face")
        topics = [f"task-{t}" for t in sorted(tasks)][:4] + plain[:6]
        out[key] = (_log_rank(likes, downloads), make_record(
            rec_id=key,
            full_name=f"hf-datasets:{rid}",
            platform="hf-datasets",
            source="hfdatasets",
            url=f"https://huggingface.co/datasets/{rid}",
            description=desc,
            stars=likes,
            downloads=downloads,
            license_str=_hf_license(card, it.get("tags") or []),
            topics=topics + ["dataset"],
            created_at=str(it.get("createdAt") or ""),
            pushed_at=str(it.get("lastModified") or it.get("createdAt") or ""),
            install_cmd=f"hf download {rid} --repo-type dataset",
        ))
    return _cap(out, cap)


def crawl_hf_spaces(mode: str) -> list[dict[str, Any]]:
    full = mode == "full"
    budget = float(os.environ.get("CRAWLER_HF_BUDGET_MIN", "25" if full else "8")) * 60 / 3
    cap = int(os.environ.get("CRAWLER_HF_SPACE_CAP", "2000"))
    items = _hf_pages("spaces", {"sort": "likes", "direction": "-1"}, HF_SPACE_FIELDS, 3 if full else 1, budget)
    items += _hf_pages("spaces", {"sort": "trendingScore", "direction": "-1"}, HF_SPACE_FIELDS, 1, budget)
    out: dict[str, tuple[float, dict[str, Any]]] = {}
    for it in items:
        rid = str(it.get("id") or "")
        key = f"hf-spaces:{rid.lower()}"
        if not rid or "/" not in rid or key in out:
            continue
        likes = int(it.get("likes") or 0)
        if likes < 30:
            continue
        plain, _ = _hf_tags(it)
        card = it.get("cardData") or {}
        title = clean_html(card.get("title"), 100)
        short = clean_html(card.get("short_description"), 200)
        if HF_SPACE_NOISE_RE.search(rid) or HF_NSFW_TAGS & set(plain) or GENERIC_TRAP_RE.search(f"{rid} {title} {short}"):
            continue
        sdk = str(it.get("sdk") or card.get("sdk") or "")
        desc = f"{title}: {short}" if title and short else (short or title or rid.split("/", 1)[1])
        models = card.get("models") if isinstance(card.get("models"), list) else []
        if models:
            desc += " (uses " + ", ".join(str(m) for m in models[:3]) + ")"
        out[key] = (math.log10(likes + 1), make_record(
            rec_id=key,
            full_name=f"hf-spaces:{rid}",
            platform="hf-spaces",
            source="hfspaces",
            url=f"https://huggingface.co/spaces/{rid}",
            description=desc,
            stars=likes,
            language="Python" if sdk in ("gradio", "streamlit") else "",
            license_str=_hf_license(card, it.get("tags") or []),
            topics=[t for t in plain if t not in ("docker", "gradio", "streamlit", "static")][:7]
            + ([f"sdk-{sdk}"] if sdk else []) + ["space", "demo"],
            created_at=str(it.get("createdAt") or ""),
            pushed_at=str(it.get("lastModified") or it.get("createdAt") or ""),
        ))
    return _cap(out, cap)


# ---------------------------------------------------------------------------
# Ollama model library (HTML: one <li> per model)
# ---------------------------------------------------------------------------

_OL_ITEM_RE = re.compile(r'<li\s+class="flex items-baseline[^"]*">(.*?)</li>', re.S)
_OL_SLUG_RE = re.compile(r'href="/library/([A-Za-z0-9._-]+)"')
_OL_DESC_RE = re.compile(r'<p class="max-w-lg[^"]*">(.*?)</p>', re.S)
_OL_CHIP_RE = re.compile(r'<span\s+class="inline-flex items-center rounded-md[^"]*">([^<]+)</span>')
_OL_PULLS_RE = re.compile(r'<span\s*>([\d.,]+[KMB]?)</span>\s*<span class="hidden sm:flex">&nbsp;Pulls', re.S)
_OL_UPDATED_RE = re.compile(r'title="([A-Z][a-z]{2} \d{1,2}, \d{4})[^"]*"')


def _parse_count(txt: str) -> int:
    txt = txt.replace(",", "").strip()
    mult = {"K": 1e3, "M": 1e6, "B": 1e9}.get(txt[-1:].upper(), 1)
    try:
        return int(float(txt.rstrip("KMBkmb")) * mult)
    except ValueError:
        return 0


def parse_ollama_library(html_text: str) -> list[dict[str, Any]]:
    out = []
    for block in _OL_ITEM_RE.findall(html_text):
        m = _OL_SLUG_RE.search(block)
        if not m:
            continue
        slug = m.group(1)
        desc = clean_html((_OL_DESC_RE.search(block) or [None, ""])[1], 380)
        chips = [c.strip().lower() for c in _OL_CHIP_RE.findall(block)]
        pulls = _parse_count((_OL_PULLS_RE.search(block) or [None, "0"])[1])
        upd = _OL_UPDATED_RE.search(block)
        updated = ""
        if upd:
            try:
                updated = datetime.strptime(upd.group(1), "%b %d, %Y").strftime("%Y-%m-%d")
            except ValueError:
                updated = ""
        if pulls < 1000:
            continue
        sizes = [c for c in chips if re.fullmatch(r"(?:\d+x)?[\d.]+[bmk]|e[\d.]+b", c)]
        caps = [c for c in chips if c not in sizes]
        if sizes:
            desc = f"{desc} Sizes: {', '.join(sizes[:6])}."
        out.append(make_record(
            rec_id=f"ollama:{slug.lower()}",
            full_name=f"ollama:{slug}",
            platform="model-hubs",
            source="ollama",
            url=f"https://ollama.com/library/{slug}",
            description=desc,
            downloads=pulls,
            topics=caps[:6] + ["ollama", "local-llm"],
            pushed_at=updated,
            install_cmd=f"ollama run {slug}",
        ))
    return out


def crawl_ollama(mode: str) -> list[dict[str, Any]]:
    out = parse_ollama_library(http_get_text("https://ollama.com/library?sort=popular", accept="text/html", timeout=90))
    if not out:
        raise RuntimeError("no Ollama models parsed (page layout changed?)")
    return out


# ---------------------------------------------------------------------------
# Kaggle Models
# ---------------------------------------------------------------------------

def crawl_kaggle(mode: str) -> list[dict[str, Any]]:
    pages = 4 if mode == "weekly" else 20
    out: dict[str, dict[str, Any]] = {}
    token = ""
    for _ in range(pages):
        url = "https://www.kaggle.com/api/v1/models/list?pageSize=50&sortBy=downloadCount" + (
            f"&pageToken={urllib.parse.quote(token)}" if token else ""
        )
        try:
            d = http_get_json(url, min_interval=1.0, timeout=60)
        except Exception as e:
            print(f"  [kaggle] page failed: {e}", flush=True)
            break
        models = (d or {}).get("models") or []
        for mdl in models:
            ref = str(mdl.get("ref") or "")
            if not ref or mdl.get("isPrivate"):
                continue
            title = clean_html(mdl.get("title"), 100)
            sub = clean_html(mdl.get("subtitle"), 220)
            body = clean_html(mdl.get("description"), 300)
            if GENERIC_TRAP_RE.search(f"{ref} {title} {sub}"):
                continue
            desc = f"{title}: {sub}" if title and sub else (sub or title or body)
            votes = int(mdl.get("voteCountNullable") or mdl.get("voteCount") or 0)
            downloads = int(mdl.get("downloadCount") or mdl.get("downloadCountNullable") or 0)
            fw = [str(i.get("framework") or "").lower() for i in (mdl.get("instances") or []) if isinstance(i, dict)]
            out[ref.lower()] = make_record(
                rec_id=f"kaggle:{ref.lower()}",
                full_name=f"kaggle:{ref}",
                platform="model-hubs",
                source="kaggle",
                url=f"https://www.kaggle.com/models/{ref}",
                github_url=extract_github_url(mdl.get("description") or ""),
                description=desc,
                stars=votes,
                downloads=downloads,
                license_str=str(mdl.get("licenseName") or ""),
                topics=sorted({f for f in fw if f})[:4] + ["kaggle-models"],
                pushed_at=str(mdl.get("updateTime") or mdl.get("lastUpdated") or ""),
                install_cmd=f'kagglehub.model_download("{ref}")',
            )
        token = str((d or {}).get("nextPageToken") or "")
        if not token or not models:
            break
    return list(out.values())


# ---------------------------------------------------------------------------
# CRAN task views
# ---------------------------------------------------------------------------

CRAN_TASK_VIEWS = ["MachineLearning", "NaturalLanguageProcessing", "ModelDeployment"]
_CRAN_VIEW_TOPIC = {"MachineLearning": "machine-learning", "NaturalLanguageProcessing": "nlp", "ModelDeployment": "model-deployment"}


def crawl_cran(mode: str) -> list[dict[str, Any]]:
    pkgs: dict[str, str] = {}
    for view in CRAN_TASK_VIEWS:
        try:
            html_text = http_get_text(f"https://cran.r-project.org/web/views/{view}.html", accept="text/html", min_interval=0.5)
        except Exception as e:
            print(f"  [cran] task view {view} failed: {e}", flush=True)
            continue
        for m in re.finditer(r'href="\.\./packages/([A-Za-z][A-Za-z0-9.]*)/index\.html"', html_text):
            pkgs.setdefault(m.group(1), view)
    if not pkgs:
        raise RuntimeError("no CRAN task view reachable")
    names = sorted(pkgs)
    meta: dict[str, Any] = {}
    downloads: dict[str, int] = {}
    for i in range(0, len(names), 50):
        chunk = names[i : i + 50]
        try:
            d = http_get_json("https://crandb.r-pkg.org/-/latest?keys=" + urllib.parse.quote(json.dumps(chunk)), min_interval=0.3)
            if isinstance(d, dict):
                meta.update(d)
        except Exception as e:
            print(f"  [cran] crandb chunk {i} failed: {e}", flush=True)
        try:
            dl = http_get_json("https://cranlogs.r-pkg.org/downloads/total/last-month/" + ",".join(chunk), min_interval=0.3)
            for row in dl if isinstance(dl, list) else []:
                downloads[str(row.get("package"))] = int(row.get("downloads") or 0)
        except Exception:
            pass
    out = []
    for name in names:
        m = meta.get(name)
        if not isinstance(m, dict):
            continue
        title = clean_html(m.get("Title"), 180)
        body = clean_html(m.get("Description"), 360)
        desc = f"{title}: {body}" if title and body and title.lower() not in body.lower() else (body or title)
        view = pkgs[name]
        url_field = str(m.get("URL") or "")
        out.append(make_record(
            rec_id=f"cran:{name.lower()}",
            full_name=f"cran:{name}",
            platform="packages",
            source="cran",
            url=f"https://cran.r-project.org/package={name}",
            github_url=extract_github_url(url_field, m.get("BugReports") or ""),
            description=desc,
            downloads=downloads.get(name, 0),
            language="R",
            license_str=str(m.get("License") or ""),
            topics=["cran", "r-package", f"ctv-{view.lower()}", _CRAN_VIEW_TOPIC[view]],
            homepage=_first_http(url_field),
            release_tag=str(m.get("Version") or ""),
            pushed_at=str(m.get("Date/Publication") or m.get("date") or ""),
            install_cmd=f'install.packages("{name}")',
        ))
    return out


# ---------------------------------------------------------------------------
# Research Software Directory (NL eScience) + Helmholtz RSD — AI subset
# ---------------------------------------------------------------------------

def _crawl_one_rsd(base: str, label: str) -> list[dict[str, Any]]:
    sw = http_get_json(f"{base}/api/v1/software?select=id,slug,brand_name,short_statement,get_started_url&is_published=eq.true&limit=5000")
    try:
        repos = http_get_json(f"{base}/api/v1/repository_url?select=software,url&limit=10000")
    except Exception:
        repos = []
    try:
        kws = http_get_json(f"{base}/api/v1/keyword_for_software?select=software,keyword(value)&limit=50000")
    except Exception:
        kws = []
    repo_by_sw = {r.get("software"): r.get("url") for r in repos or []}
    kw_by_sw: dict[str, list[str]] = {}
    for k in kws or []:
        val = ((k.get("keyword") or {}).get("value") or "").strip()
        if val:
            kw_by_sw.setdefault(k.get("software"), []).append(val)
    out = []
    for s in sw or []:
        name = str(s.get("brand_name") or "").strip()
        desc = s.get("short_statement") or ""
        topics = kw_by_sw.get(s.get("id"), [])
        if not name or not is_ai(name, desc, " ".join(topics)):
            continue
        repo = str(repo_by_sw.get(s.get("id")) or "")
        out.append(make_record(
            rec_id=f"{label}:{s.get('slug')}",
            full_name=f"{label}:{name}",
            platform="zenodo",
            source="rsd",
            url=f"{base}/software/{s.get('slug')}",
            github_url=extract_github_url(repo, s.get("get_started_url") or ""),
            description=desc,
            topics=topics[:10],
            homepage=s.get("get_started_url") or "",
        ))
    return out


def crawl_rsd(mode: str) -> list[dict[str, Any]]:
    out = []
    for base, label in (("https://research-software-directory.org", "rsd"), ("https://helmholtz.software", "helmholtz")):
        try:
            out.extend(_crawl_one_rsd(base, label))
        except Exception as e:
            print(f"  [rsd] {base} failed: {e}", flush=True)
    return out


# ---------------------------------------------------------------------------
# Zenodo
# ---------------------------------------------------------------------------

ZENODO_QUERIES = [
    "machine learning", "deep learning", "neural network", "large language model", "LLM", "transformer model",
    "computer vision", "object detection", "image segmentation", "natural language processing",
    "speech recognition", "reinforcement learning", "graph neural network", "physics-informed neural network",
    "neural operator", "PyTorch", "TensorFlow", "JAX", "scikit-learn", "explainable AI", "federated learning",
    "AutoML", "generative model", "diffusion model", "machine learning potential", "benchmark dataset machine learning",
]


def crawl_zenodo(mode: str) -> list[dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    # Anonymous Zenodo requests are capped at 25 records/page (100 with ZENODO_TOKEN)
    token = os.environ.get("ZENODO_TOKEN", "").strip()
    size = 100 if token else 25
    pages = 1 if mode == "weekly" else (4 if token else 8)
    auth = {"Authorization": f"Bearer {token}"} if token else None
    for q in ZENODO_QUERIES:
        for page in range(1, pages + 1):
            url = (
                "https://zenodo.org/api/records?q=" + urllib.parse.quote(q)
                + f"&type=software&size={size}&page={page}&sort=mostviewed"
            )
            try:
                d = http_get_json(url, min_interval=1.1, headers=auth)
            except Exception:
                break
            hits = (d.get("hits") or {}).get("hits") or []
            for h in hits:
                md = h.get("metadata") or {}
                concept = str(h.get("conceptrecid") or h.get("id"))
                if concept in out:
                    continue
                title = clean_html(md.get("title"), 120)
                desc = clean_html(md.get("description"), 420)
                if not title or not is_ai(title, desc, " ".join(md.get("keywords") or [])):
                    continue
                related = [ri.get("identifier") for ri in (md.get("related_identifiers") or []) if isinstance(ri, dict)]
                stats = h.get("stats") or {}
                lic = md.get("license")
                concept_doi = h.get("conceptdoi") or ""
                out[concept] = make_record(
                    rec_id=f"zenodo:{concept}",
                    full_name=f"zenodo:{title}",
                    platform="zenodo",
                    source="zenodo",
                    url=f"https://doi.org/{concept_doi}" if concept_doi else str((h.get("links") or {}).get("self_html") or ""),
                    github_url=extract_github_url(related, md.get("description") or ""),
                    description=desc,
                    downloads=int(stats.get("unique_downloads") or stats.get("downloads") or 0),
                    license_str=(lic.get("id") if isinstance(lic, dict) else str(lic or "")),
                    topics=list(md.get("keywords") or [])[:10],
                    release_tag=str(md.get("version") or ""),
                    created_at=str(md.get("publication_date") or h.get("created") or ""),
                    pushed_at=str(h.get("modified") or ""),
                )
            if len(hits) < size:
                break
    return list(out.values())


CONNECTORS = [
    ("huggingface", crawl_huggingface),
    ("hfdatasets", crawl_hf_datasets),
    ("hfspaces", crawl_hf_spaces),
    ("ollama", crawl_ollama),
    ("kaggle", crawl_kaggle),
    ("cran", crawl_cran),
    ("rsd", crawl_rsd),
    ("zenodo", crawl_zenodo),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Crawl AI model hubs, dataset hubs, archives and research-software directories for OpenAIIndex.")
    parser.add_argument("--mode", choices=["full", "weekly"], default="full")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--sources", type=str, default="", help="Optional comma-separated subset of sources.")
    args = parser.parse_args()
    selected = {s.strip().lower() for s in args.sources.split(",") if s.strip()} or None
    return run_connectors("crawl_science_ai.py", CONNECTORS, args.mode, args.out, selected)


if __name__ == "__main__":
    sys.exit(main())
