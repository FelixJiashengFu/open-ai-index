#!/usr/bin/env python3
"""
OpenAIIndex — Package Ecosystems Crawler.

Writes normalized records to `.cache/ext_ecosystems.json` (Python 3.12 stdlib only).

Sources:
  1. ecosyste.ms cross-registry keyword index (PyPI, conda, CRAN, npm, crates.io, Julia, Go, Maven, ...)
     for ~60 AI keywords                                   platform=pypi / packages
  2. conda-forge channel (channeldata.json, AI subset by summary)  platform=pypi  source=condaforge

AI keywords sit on hundreds of thousands of tutorial and wrapper packages, so the keyword crawl keeps
only packages with a description and some sign of use (stars, downloads or dependents).
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from package_metrics import is_mirror_package, is_placeholder_package, owns_repo_stars, repo_slug  # noqa: E402
from ext_common import (  # noqa: E402
    CACHE_DIR,
    GENERIC_TRAP_RE,
    clean_html,
    extract_github_url,
    http_get_json,
    make_record,
    run_connectors,
)
from taxonomy import STRONG_AI_TERMS_RE  # noqa: E402

DEFAULT_OUT = CACHE_DIR / "ext_ecosystems.json"


def is_ai(*texts: Any) -> bool:
    return bool(STRONG_AI_TERMS_RE.search(" ".join(str(t or "") for t in texts)))


ECOSYSTEM_KEYWORDS = [
    "machine-learning", "deep-learning", "artificial-intelligence", "ai", "neural-network", "neural-networks",
    "llm", "large-language-models", "language-model", "transformers", "transformer", "gpt", "chatgpt", "openai",
    "anthropic", "claude", "llama", "ollama", "langchain", "rag", "retrieval-augmented-generation", "embeddings",
    "vector-database", "agents", "ai-agents", "mcp", "model-context-protocol", "prompt-engineering",
    "nlp", "natural-language-processing", "computer-vision", "object-detection", "image-segmentation", "ocr",
    "speech-recognition", "text-to-speech", "asr", "diffusion", "stable-diffusion", "generative-ai", "gan",
    "reinforcement-learning", "graph-neural-networks", "pytorch", "tensorflow", "keras", "jax", "onnx",
    "scikit-learn", "xgboost", "automl", "hyperparameter-optimization", "mlops", "explainable-ai", "xai",
    "federated-learning", "time-series-forecasting", "anomaly-detection", "recommender-system",
    "inference", "quantization", "cuda", "gpu", "data-labeling", "mlflow", "huggingface",
]

# ecosyste.ms ecosystem → (platform, source, install template)
ECOSYSTEM_MAP: dict[str, tuple[str, str, str]] = {
    "pypi": ("pypi", "pypi", "pip install {name}"),
    "conda": ("pypi", "condaforge", "conda install -c conda-forge {name}"),
    "cran": ("packages", "cran", "install.packages(\"{name}\")"),
    "npm": ("packages", "npm", "npm install {name}"),
    "cargo": ("packages", "crates", "cargo add {name}"),
    "julia": ("packages", "julia", "] add {name}"),
    "go": ("packages", "ecosystems", "go get {name}"),
    "maven": ("packages", "ecosystems", ""),
    "nuget": ("packages", "ecosystems", "dotnet add package {name}"),
    "rubygems": ("packages", "ecosystems", "gem install {name}"),
    "hackage": ("packages", "ecosystems", "cabal install {name}"),
    "swiftpm": ("packages", "ecosystems", ""),
}


def crawl_ecosystems(mode: str) -> list[dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    pages = 2 if mode == "weekly" else 10
    for kw in ECOSYSTEM_KEYWORDS:
        for page in range(1, pages + 1):
            url = f"https://packages.ecosyste.ms/api/v1/keywords/{urllib.parse.quote(kw)}?per_page=100&page={page}"
            try:
                d = http_get_json(url, min_interval=0.35, timeout=60)
            except Exception:
                break
            pkgs = (d or {}).get("packages") or []
            if not pkgs:
                break
            for p in pkgs:
                eco = str(p.get("ecosystem") or "").lower()
                if eco not in ECOSYSTEM_MAP:
                    continue
                platform, source, tmpl = ECOSYSTEM_MAP[eco]
                name = str(p.get("name") or "").strip()
                if not name:
                    continue
                key = f"{eco}:{name.lower()}"
                if key in out:
                    continue
                desc = clean_html(p.get("description"), 400)
                kws = [k for k in (p.get("keywords_array") or []) if isinstance(k, str)]
                if GENERIC_TRAP_RE.search(f"{name} {desc} {' '.join(kws)}"):
                    continue
                repo_meta = p.get("repo_metadata") or {}
                # The Go module proxy lists any fetched GitHub repo; keep only repos written in Go
                repo_lang = str(repo_meta.get("language") or "").strip().lower()
                if eco == "go" and repo_lang and repo_lang != "go":
                    continue
                downloads = int(p.get("downloads") or 0)
                deps = int(p.get("dependent_repos_count") or 0) + int(p.get("dependent_packages_count") or 0)
                # The registry reports the stars of whatever repository a package links to
                repo_url = str(p.get("repository_url") or "")
                slug = repo_slug(repo_url) or str(repo_meta.get("full_name") or "")
                owns = owns_repo_stars(f"{eco}:{name}", slug)
                stars = int(repo_meta.get("stargazers_count") or 0) if owns else 0
                probe = {"full_name": f"{eco}:{name}", "description": desc}
                if is_mirror_package(probe) or is_placeholder_package(probe):
                    continue
                # AI keywords attract a flood of tutorial and wrapper uploads: keep packages that someone uses
                if not desc or (stars < 5 and downloads < 1000 and deps < 2):
                    continue
                rec = out[key] = make_record(
                    rec_id=key,
                    full_name=f"{eco}:{name}",
                    platform=platform,
                    source=source,
                    url=str(p.get("registry_url") or repo_url or p.get("homepage") or ""),
                    github_url=extract_github_url(repo_url, p.get("homepage") or ""),
                    description=desc or str(repo_meta.get("description") or ""),
                    stars=stars,
                    forks=int(repo_meta.get("forks_count") or 0) if owns else 0,
                    downloads=downloads,
                    language=str(repo_meta.get("language") or ""),
                    license_str=str(p.get("license_expression") or (p.get("normalized_licenses") or [""])[0] or ""),
                    topics=kws[:10] or [kw],
                    homepage=str(p.get("homepage") or ""),
                    release_tag=str(p.get("latest_release_number") or "")[:32],
                    created_at=str(p.get("first_release_published_at") or ""),
                    pushed_at=str(p.get("latest_release_published_at") or repo_meta.get("pushed_at") or ""),
                    install_cmd=(p.get("install_command") or tmpl.format(name=name)) if tmpl or p.get("install_command") else "",
                )
                rec["repo_slug"] = slug
            if len(pkgs) < 100:
                break
    return list(out.values())


# ---------------------------------------------------------------------------
# conda-forge
# ---------------------------------------------------------------------------

_CONDA_VARIANT_RE = re.compile(r"-(?:cpu|gpu|cuda\d*|cu\d+|dev|devel|static|headers|include|base|proc|tests|feedstock|abi|mpi|nompi|omp)(?:-|$)")


def crawl_condaforge(mode: str) -> list[dict[str, Any]]:
    """AI and machine-learning recipes from conda-forge's channeldata.json (one large request)."""
    d = http_get_json("https://conda.anaconda.org/conda-forge/channeldata.json", timeout=180)
    pkgs = (d or {}).get("packages") or {}
    out = []
    for name, meta in pkgs.items():
        if not isinstance(meta, dict):
            continue
        name = str(name).strip()
        # R and Perl library re-packages duplicate CRAN/Bioconductor and CPAN entries
        # Build variants (cpu/gpu/static/dev splits) repeat their parent recipe
        if not name or name.startswith(("r-", "perl-", "lib", "_")) or _CONDA_VARIANT_RE.search(name):
            continue
        summary = clean_html(meta.get("summary") or "", 260)
        longd = clean_html(meta.get("description") or "", 300)
        desc = summary if (not longd or longd.lower().startswith(summary.lower()[:40])) else f"{summary}. {longd}"
        desc = desc.strip(". ")
        if not desc or not is_ai(name.replace("-", " "), desc) or GENERIC_TRAP_RE.search(f"{name} {desc}"):
            continue
        home = str(meta.get("home") or "")
        dev = str(meta.get("dev_url") or "")
        ts = meta.get("timestamp")
        pushed = ""
        if isinstance(ts, (int, float)) and ts > 0:
            from datetime import datetime, timezone
            pushed = datetime.fromtimestamp(ts / (1000 if ts > 1e12 else 1), tz=timezone.utc).strftime("%Y-%m-%d")
        out.append(make_record(
            rec_id=f"conda-forge:{name.lower()}",
            full_name=f"conda-forge:{name}",
            platform="pypi",
            source="condaforge",
            url=f"https://anaconda.org/conda-forge/{name}",
            github_url=extract_github_url(dev, home),
            description=desc,
            license_str=str(meta.get("license") or ""),
            topics=["conda-forge"],
            homepage=home or dev,
            release_tag=str(meta.get("version") or ""),
            pushed_at=pushed,
            install_cmd=f"conda install -c conda-forge {name}",
        ))
    return out


CONNECTORS = [
    ("ecosystems", crawl_ecosystems),
    ("condaforge", crawl_condaforge),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Crawl package ecosystems for OpenAIIndex.")
    parser.add_argument("--mode", choices=["full", "weekly"], default="full")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--sources", type=str, default="", help="Optional comma-separated subset of sources.")
    args = parser.parse_args()
    selected = {s.strip().lower() for s in args.sources.split(",") if s.strip()} or None
    return run_connectors("crawl_ecosystems_ext.py", CONNECTORS, args.mode, args.out, selected)


if __name__ == "__main__":
    sys.exit(main())
