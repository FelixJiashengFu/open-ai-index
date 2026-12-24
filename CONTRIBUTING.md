# Contributing to OpenAIIndex

Thank you for helping make **OpenAIIndex** a complete, accurate and accessible atlas of open-source AI software, models and datasets across 10 platforms.

## Ways to Contribute

### 1. Recommend an AI project, model or dataset (no code required)
- Use the [**Submit an AI Project**](https://github.com/FelixJiashengFu/open-ai-index/issues/new?template=submit-repo.yml) issue template.
- Any of the **10 platforms** is accepted: GitHub, Hugging Face models, datasets and Spaces, Ollama and Kaggle models, PyPI/conda-forge, npm/crates.io/CRAN/Julia, GitLab/Codeberg/SourceForge, Zenodo, and paper code or project websites.
- AI is noisy, so a submission needs some sign of real use (stars, likes, downloads or a paper). Tutorials, homework repos, wrappers around one API call and re-uploaded weights are not accepted.

### 2. Submit curated seeds or bilingual descriptions via pull request
- **GitHub seeds**: edit [`data/seeds.json`](data/seeds.json) using valid domain and subfield IDs from [`scripts/taxonomy.py`](scripts/taxonomy.py). Add `"added": "YYYY-MM-DD"`: the project enters the catalog, with its live stars, at the next sync.
- **Non-GitHub seeds**: edit [`data/non_github_seeds.json`](data/non_github_seeds.json) with a verified live canonical URL and metadata.
- **Curated Chinese summaries**: add lowercase `full_name` keys (`owner/repo` or `platform:tool`) to a shard in [`data/zh_shards/`](data/zh_shards/), then run `python3 scripts/merge_zh_shards.py --check-seeds` to rebuild [`public/data/desc_zh.json`](public/data/desc_zh.json).

- **Task guides**: edit [`src/data/guides.json`](src/data/guides.json). Every pick must already be in the catalog and needs one honest sentence, in English and Chinese, on when to choose it.
- **Install commands**: add the command to [`data/official_installs.json`](data/official_installs.json), then run `python3 scripts/verify_installs.py`. It fails for any package whose own PyPI or npm page does not link back to the repository.
- **A repository was removed by mistake?** If it is listed in [`data/state/star_farms.json`](data/state/star_farms.json), open a pull request that adds its name to `allow` in that file and say why.

### 3. Editing the README or the Methodology Monograph
- `README.md`, `README.zh-CN.md` and `docs/METHODOLOGY_AND_ARCHITECTURE*.md` are **generated**. Edit their sources in [`docs/templates/`](docs/templates/) instead.
- Write live catalog numbers as placeholders (`{{total}}`, `{{gini}}`, `{{plat_gitlab}}` …); `python3 scripts/render_docs.py --print-stats` lists every key. The weekly sync re-renders them, so the docs never drift from `public/data/`.
- Wrap a table in `<!-- oci:sort-rows col=N -->` … `<!-- /oci:sort-rows -->` to keep its rows ordered by column `N`.

### 4. Local Development & Verification Checklist

Before opening a pull request, run the full local verification suite:

```bash
# 1. Python taxonomy, scoring, and deduplication unit tests
python3 -m unittest discover -s scripts/tests -v

# 2. Catalog schema, platform, domain, and trap-guard verification
python3 scripts/verify_catalog.py

# 2b. After changing taxonomy or cleaning rules: apply them to the committed catalog, offline
python3 scripts/merge_all_platforms.py --mode refresh

# 3. 20-check mathematical, conservation, and coverage verification
python3 scripts/verify_methodology.py

# 4. Deterministic SVG figure generation & XML validation
python3 scripts/gen_visuals.py

# 4b. README / methodology numbers are generated: edit docs/templates/*.tpl, then
python3 scripts/render_docs.py          # rewrite README*.md and docs/METHODOLOGY*.md
python3 scripts/render_docs.py --check  # what CI runs

# 5. MathJax & Markdown link integrity check
node scripts/check_math.mjs README.md README.zh-CN.md docs/METHODOLOGY_AND_ARCHITECTURE.md docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md

# 6. TypeScript build & search latency gate (< 60 ms per query)
npm ci && npm run build
node scripts/verify_frontend.mjs

# 7. MCP server and command line, end to end
node scripts/verify_mcp.mjs
```

All PRs are automatically validated by [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
