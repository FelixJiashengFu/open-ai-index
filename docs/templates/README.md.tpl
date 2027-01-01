<div align="center">

<img src="docs/assets/logo.svg" width="96" alt="OpenAIIndex logo">

<h1>OpenAIIndex</h1>

<p><b>A weekly-updated, multi-platform atlas of open-source AI: LLMs and foundation models, inference and serving, agents and RAG, deep learning frameworks, classical ML, computer vision, generative media, speech, NLP, reinforcement learning and robotics, MLOps, evaluation and safety, datasets, and AI for science</b><br>
{{total}} verified entries · {{platforms_n}} platforms · {{sources_n}} discovery channels · {{domains_n}} domains · {{subs_n}} subfields · bilingual ZH+EN search under 60 ms</p>

<p>
  <a href="https://felixjiashengfu.github.io/open-ai-index/"><img alt="Live Web Atlas" src="https://img.shields.io/badge/live%20atlas-{{total_url}}%20entries-7c3aed?style=flat-square"></a>
  <a href="#ecosystem-panorama-10-platforms"><img alt="platforms and channels" src="https://img.shields.io/badge/platforms-{{platforms_n}}%20%C2%B7%20{{sources_n}}%20channels-0f766e?style=flat-square"></a>
  <a href="#15-ai-domains"><img alt="domains and subfields" src="https://img.shields.io/badge/domains-{{domains_n}}%20%C2%B7%20{{subs_n}}%20subfields-ea580c?style=flat-square"></a>
  <a href="docs/METHODOLOGY_AND_ARCHITECTURE.md"><img alt="20 methodology checks" src="https://img.shields.io/badge/methodology-20%20checks-15803d?style=flat-square"></a>
  <a href=".github/workflows/ci.yml"><img alt="CI python math frontend" src="https://img.shields.io/badge/CI-python%20%2B%20math%20%2B%20vite-2563eb?style=flat-square"></a>
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/license-MIT-4f46e5?style=flat-square"></a>
</p>

<p><b>English</b> · <a href="README.zh-CN.md">简体中文</a></p>

<p>
  <a href="https://felixjiashengfu.github.io/open-ai-index/"><strong>▶ Live Web Atlas</strong></a> ·
  <a href="#what-this-is">What This Is</a> ·
  <a href="#ecosystem-panorama-10-platforms">Ecosystem</a> ·
  <a href="#15-ai-domains">Domains</a> ·
  <a href="#mathematical--algorithmic-foundations">Methodology &amp; Math</a> ·
  <a href="#architecture--weekly-automation">Architecture</a> ·
  <a href="#quick-start--programmatic-usage">Quick Start</a> ·
  <a href="#verification-ci--license">Verification &amp; License</a>
</p>

<p align="center"><a href="https://github.com/FelixJiashengFu/open-ai-index#start-of-content" title="Open the repository and select Star at the top right"><img src=".github/star.svg" width="192" height="36" alt="Star on GitHub · open-ai-index"></a></p>

<img src="docs/assets/hero-preview.svg" width="920" alt="Entry counts and shares for {{domains_n}} AI fields, with a heatmap of the number of entries shared by each pair.">

<sub>Panel A shows shares of all {{total}} entries. An entry can belong to several fields. Both axes in B use the field numbers from A. Slashes mark self-comparisons.</sub>

</div>

---

## What This Is

Open-source AI is enormous, and a list sorted by GitHub stars shows only a thin slice of it:

- **Hugging Face.** Most open weights, datasets and demos live on the Hub as models, datasets and Spaces, ranked by likes and downloads rather than stars.
- **Model hubs.** Ollama's library and Kaggle Models package ready-to-run models with their own pull and vote counts.
- **Package registries.** PyPI and conda-forge carry most of the Python stack; npm, crates.io, CRAN and Julia carry the rest.
- **Paper code.** arXiv, Hugging Face Papers and JOSS link thousands of research implementations that never gather many stars.
- **Other forges and archives.** GitLab, Codeberg, SourceForge and Zenodo, plus a few classics distributed from project pages (the original `word2vec` release).

AI is also the noisiest field on GitHub: tutorials, homework, thin API wrappers, prompt collections, re-uploaded weights and web apps that only mention "AI".

**`OpenAIIndex`** puts the useful part of all of this into one deduplicated atlas, synced every week. Every channel has a usage floor, every owner and Hugging Face author has a cap, and every candidate passes an AI relevance score with spam traps. The atlas adds bilingual (ZH + EN) descriptions, structured search operators, ZH↔EN AI synonyms and a documented ranking formula. Hugging Face likes and Kaggle votes are shown as likes, not stars.

<table>
  <tr>
    <td align="center" width="25%"><h3>{{total}}</h3><sub>Verified AI entries<br>{{gh}} GitHub · {{non_gh}} beyond GitHub</sub></td>
    <td align="center" width="25%"><h3>{{platforms_n}} × {{sources_n}}</h3><sub>Populated platforms<br>× discovery channels</sub></td>
    <td align="center" width="25%"><h3>{{niche}}</h3><sub>Active niche gems (&lt;150★)<br>from a G = {{gini}} long tail</sub></td>
    <td align="center" width="25%"><h3>&lt; 60 ms</h3><sub>Search latency gate (CI)<br>{{repos_mb}} MB columnar index ({{compression}}×)</sub></td>
  </tr>
</table>

| What you want to do | Entry point | What it gives you |
|---|---|---|
| **Pick a tool for a task** | [**Task guides**](https://felixjiashengfu.github.io/open-ai-index/?tab=guides) · [`guides.json`](src/data/guides.json) | {{guides_n}} tasks (run a model locally, serve, fine-tune, RAG, agents, speech, vision, chemistry …), each pick with when to choose it |
| **Explore and filter all {{total}} entries** | [**Live Web Atlas**](https://felixjiashengfu.github.io/open-ai-index/) (`src/`) | Search with `lang:`, `license:`, `platform:`, `stars:>`, `params:<=8b`, `mem:<=16gb` and `-negation`; side-by-side comparison, a saved list and a link for every entry; ZH↔EN synonyms such as 大模型 ↔ LLM; {{domains_n}} domains; {{platforms_n}} platforms; Lorenz and reliability analytics; CSV/JSON export |
| **Read the math & architecture notes** | [`docs/METHODOLOGY_AND_ARCHITECTURE.md`](docs/METHODOLOGY_AND_ARCHITECTURE.md) | Derivations from the {{sources_n}}-bit provenance mask and Gini $`G={{gini}}`$ to $`s^\star=8{,}184\star`$ saturation, with 20 checks |
| **Ask from an AI agent or a terminal** | [**MCP server and CLI**](mcp/README.md) (`mcp/`) | {{mcp_tools_n}} read-only tools for Claude Code, Codex and other MCP clients: search, compare, alternatives, models that fit your memory; no dependencies |
| **Fetch small JSON files** | [Static JSON API](https://felixjiashengfu.github.io/open-ai-index/api/v1/index.json) · [Atom feed](https://felixjiashengfu.github.io/open-ai-index/feed.xml) · [llms.txt](https://felixjiashengfu.github.io/open-ai-index/llms.txt) | One file per domain and subfield, the guides and the weekly digest, rebuilt on every sync |
| **Query the compact index from code** | [`public/data/repos.json`](public/data/repos.json) · [`meta.json`](public/data/meta.json) | {{fields_n}}-column dictionary/bitmask schema (`{{compression}}×` smaller than keyed JSON) plus {{desc_zh_n}} curated [`desc_zh.json`](public/data/desc_zh.json) summaries |
| **Suggest a missing project or run a local sync** | [Submit issue](https://github.com/FelixJiashengFu/open-ai-index/issues/new?template=submit-repo.yml) · [`scripts/sync_refresh.py`](scripts/sync_refresh.py) | Submissions from any of the {{platforms_n}} platforms, plus a batched refresh |

Four engineering guarantees:

1. **Noise is filtered before it reaches the catalog.** GitHub topics carry per-topic star floors; Hugging Face, Ollama, Kaggle, PyPI and the other registries carry like, pull or download floors; prolific low-star owners and Hugging Face authors are capped. [`score_ai_relevance`](scripts/taxonomy.py) rejects generic software that only mentions AI (`react`, `vscode`, `home-assistant`, `kubernetes`), homework and tutorial repos, crypto "AI" bots, insurance "agent" portals and transformer-winding hardware. Trusted AI orgs and curated seeds take precedence. Unit tests and catalog gates check this.
2. **Numbers belong to the project they are shown on.** A package shows a repository's stars only when it is that project: `hf-argparser` no longer inherits the stars of `transformers`. An install command is shown only when the package belongs to the repository, which keeps similarly named packages such as `tensorflows` out, and {{installs_n}} flagship commands are checked against PyPI and npm metadata. [`star_farms.py`](scripts/star_farms.py) leaves out near-identical repositories that were uploaded from hundreds of accounts and carry implausibly uniform star counts: {{farm_repos_n}} so far.
3. **Each project appears once.** When a PyPI, conda-forge, Hugging Face, Zenodo or paper record shares a GitHub slug, DOI or specific homepage with another record, `merge_all_platforms.py` folds it into the canonical card. Provenance bits, normalized licenses, install commands and paper links carry over. The result has **zero duplicate `full_name` keys** across all {{total}} entries.
4. **Counts add up and outputs are deterministic.** Platform, language and license partitions each sum to exactly $`{{total_tex}}`$. `scripts/gen_visuals.py` writes byte-identical SVG figures on every run.

---

## Ecosystem Panorama (10 Platforms)

<div align="center">
<img src="docs/assets/ecosystem-panorama.svg" width="920" alt="Platform counts on a logarithmic scale, with the ten most common language and license labels. {{non_gh_pct}}% of entries come from outside GitHub.">
</div>

<!-- oci:sort-rows col=4 -->

| # | Platform ID | Integrated sources & coverage | Entries | Share |
|---:|---|---|---:|---:|
| 0 | `github` | {{topics_n}} AI topics with star floors, {{readme_n}} README queries, {{orgs_n}} AI orgs and labs, {{awesome_n}} awesome lists, JOSS, arXiv and Hugging Face Papers code links, crates.io, npm, {{seeds_gh_n}} curated seeds | **{{plat_github}}** | {{plat_github_pct}}% |
| 1 | `huggingface` | Hugging Face models above a likes and downloads floor, capped per author, without quantized re-uploads and merge spam (`Llama 3.1`, `Qwen`, `Whisper`) | **{{plat_huggingface}}** | {{plat_huggingface_pct}}% |
| 2 | `hf-datasets` | Hugging Face datasets above a likes floor (`FineWeb`, `The Stack`, `OpenAssistant`) | **{{plat_hf_datasets}}** | {{plat_hf_datasets_pct}}% |
| 3 | `hf-spaces` | Hugging Face Spaces: leaderboards, demos and tools above a likes floor | **{{plat_hf_spaces}}** | {{plat_hf_spaces_pct}}% |
| 4 | `model-hubs` | Ollama library (pulls) and Kaggle Models (votes) | **{{plat_model_hubs}}** | {{plat_model_hubs_pct}}% |
| 5 | `pypi` | PyPI and conda-forge packages with a description and real usage, via ecosyste.ms and conda-forge's channel index | **{{plat_pypi}}** | {{plat_pypi_pct}}% |
| 6 | `packages` | npm, crates.io, CRAN, Julia and other registries via the ecosyste.ms keyword index | **{{plat_packages}}** | {{plat_packages_pct}}% |
| 7 | `gitlab` | GitLab.com, Codeberg and SourceForge AI projects | **{{plat_gitlab}}** | {{plat_gitlab_pct}}% |
| 8 | `zenodo` | DOI-minted AI software and model archives on Zenodo | **{{plat_zenodo}}** | {{plat_zenodo_pct}}% |
| 9 | `academic-web` | Classic releases distributed from project or lab pages (`word2vec`) | **{{plat_academic_web}}** | {{plat_academic_web_pct}}% |

<!-- /oci:sort-rows -->

---

## 15 AI Domains

Every entry carries a {{domains_n}}-bit domain bitmask (`domMask`) and a list of indices into the {{subs_n}} subfields (`subIdxs`). Across the {{total}} entries there are **{{dom_assign}}** domain assignments in total, or **{{avg_doms}} domains per entry**. The Shannon entropy is $`H = {{entropy}}\text{ bits}`$, which is **{{entropy_pct}}%** of $`\log_2 {{domains_n}}`$:

<!-- oci:sort-rows col=5 -->

| # | Domain ID | Name · 名称 | Subfields | Entries | Landmark projects |
|---:|---|---|---:|---:|---|
| 1 | `llm-foundation` | LLMs & Foundation Models · 大模型与基础模型 | {{dom_llm_foundation_subs}} | **{{dom_llm_foundation}}** | `Llama`, `Qwen`, `DeepSeek-V3`, `Gemma`, `PEFT`, `TRL` |
| 2 | `inference-serving` | Inference, Serving & Acceleration · 推理、部署与加速 | {{dom_inference_serving_subs}} | **{{dom_inference_serving}}** | `vLLM`, `SGLang`, `llama.cpp`, `Ollama`, `TensorRT-LLM`, `Triton` |
| 3 | `agents-apps` | Agents & LLM Applications · 智能体与大模型应用 | {{dom_agents_apps_subs}} | **{{dom_agents_apps}}** | `LangChain`, `LangGraph`, `AutoGen`, `CrewAI`, `LlamaIndex`, `Open WebUI` |
| 4 | `dl-frameworks` | Deep Learning Frameworks & Training · 深度学习框架与训练 | {{dom_dl_frameworks_subs}} | **{{dom_dl_frameworks}}** | `PyTorch`, `TensorFlow`, `JAX`, `Keras`, `MLX`, `DeepSpeed` |
| 5 | `classical-ml` | Classical ML & Data Science · 经典机器学习与数据科学 | {{dom_classical_ml_subs}} | **{{dom_classical_ml}}** | `scikit-learn`, `XGBoost`, `LightGBM`, `CatBoost`, `Prophet`, `Optuna` |
| 6 | `computer-vision` | Computer Vision · 计算机视觉 | {{dom_computer_vision_subs}} | **{{dom_computer_vision}}** | `Ultralytics YOLO`, `Detectron2`, `Segment Anything`, `timm`, `OpenCV`, `PaddleOCR` |
| 7 | `generative-media` | Generative Image & Video · 图像与视频生成 | {{dom_generative_media_subs}} | **{{dom_generative_media}}** | `Diffusers`, `ComfyUI`, `Stable Diffusion WebUI`, `FLUX`, `ControlNet` |
| 8 | `speech-audio` | Speech & Audio · 语音与音频 | {{dom_speech_audio_subs}} | **{{dom_speech_audio}}** | `Whisper`, `faster-whisper`, `whisper.cpp`, `ESPnet`, `Coqui TTS`, `ChatTTS` |
| 9 | `nlp` | Natural Language Processing · 自然语言处理 | {{dom_nlp_subs}} | **{{dom_nlp}}** | `spaCy`, `tokenizers`, `SentencePiece`, `NLTK`, `HanLP`, `fairseq` |
| 10 | `rl-robotics` | Reinforcement Learning & Robotics · 强化学习与机器人 | {{dom_rl_robotics_subs}} | **{{dom_rl_robotics}}** | `Gymnasium`, `Stable-Baselines3`, `CleanRL`, `MuJoCo`, `LeRobot`, `OpenVLA` |
| 11 | `mlops-data` | MLOps & AI Infrastructure · MLOps 与 AI 基础设施 | {{dom_mlops_data_subs}} | **{{dom_mlops_data}}** | `MLflow`, `Ray`, `Weights & Biases`, `Faiss`, `BentoML`, `Gradio` |
| 12 | `evaluation-safety` | Evaluation, Interpretability & Safety · 评测、可解释性与安全 | {{dom_evaluation_safety_subs}} | **{{dom_evaluation_safety}}** | `lm-evaluation-harness`, `OpenCompass`, `HELM`, `SHAP`, `Captum`, `promptfoo` |
| 13 | `datasets-data` | Datasets & Data Engineering · 数据集与数据工程 | {{dom_datasets_data_subs}} | **{{dom_datasets_data}}** | `datasets`, `datatrove`, `Dolma`, `RedPajama`, `distilabel`, `Crawl4AI` |
| 14 | `graph-science-ml` | Graph ML & AI for Science · 图机器学习与科学智能 | {{dom_graph_science_ml_subs}} | **{{dom_graph_science_ml}}** | `PyG`, `DGL`, `OGB`, `AlphaFold`, `GraphCast`, `DeepXDE` |
| 15 | `general-education` | General, Learning & Paper Code · 通用工具、学习资源与论文代码 | {{dom_general_education_subs}} | **{{dom_general_education}}** | `nanoGPT`, `d2l`, `LLMs-from-scratch`, `micrograd`, courses, awesome lists |

<!-- /oci:sort-rows -->

---

## Mathematical & Algorithmic Foundations

> **Full methodology**: [**`docs/METHODOLOGY_AND_ARCHITECTURE.md`**](docs/METHODOLOGY_AND_ARCHITECTURE.md) ([简体中文版](docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md)) derives every ranking equation, trap guard, deduplication rule and client retrieval bound. [`scripts/verify_methodology.py`](scripts/verify_methodology.py) backs it with **20 automated checks**.

<div align="center">
<img src="docs/assets/analytics-math-panels.svg" width="920" alt="GitHub star concentration (Gini {{gini}}), source counts, impact and recency scores. The top 1% of GitHub repositories account for {{top1_pct}}% of stars.">
</div>

### 1. Normalized quality score (`compute_quality_and_flags`)

Popularity signals differ across the {{platforms_n}} platforms: stars, likes, votes, pulls and downloads. They are mapped onto one bounded score $`Q(r) \in [1.0, 100.0]`$ that combines:

- platform-calibrated impact $`I_p`$
- exponentially decaying maintenance recency $`R(\Delta t)`$
- engineering hygiene $`H_{\mathrm{hyg}} \in [0, 20]`$
- provenance $`P_{\mathrm{prov}} \in [0, 13]`$
- a fixed `-18` penalty for archived repositories

```math
Q(r) = \operatorname{clip}_{[1,100]}\!\Bigl(I_p(s, d) + 22\,e^{-\Delta t/270} + H_{\mathrm{hyg}}(r) + \min\!\bigl(13, \tfrac{1}{10}S_{\mathrm{rel}}\bigr) - 18\,\mathbf{1}_{\mathrm{arch}}\Bigr).
```

GitHub impact saturates at $`s^{\star} = 10^{45/11.5} - 1 \approx 8{,}184.47`$ stars, with $`I_{\mathrm{GH}}(s) = \min(45,\, 11.5\log_{10}(s+1))`$. Recency halves every $`t_{1/2} = 270\ln 2 \approx 187.15`$ days.

### 2. Star concentration (Gini $`G`$) and niche-gem detection

Across all $`N = {{gh_tex}}`$ GitHub AI repositories, ordered by stars, the Gini coefficient shows extreme skew:

```math
G = \frac{\sum_{i=1}^{N}(2i - N - 1)\,s_{(i)}}{N\sum_{i=1}^{N} s_{(i)}} = {{gini}} \qquad (\text{top }1\% = {{top1_pct}}\%\text{ of stars},\;\; s < 150\text{ accounts for }{{lt150_pct}}\%).
```

Sorting by stars alone hides specialised research code. OpenAIIndex surfaces **{{niche}} active niche gems** (`{{niche_pct}}%` of the catalog) with this rule:

```math
\mathrm{IsNicheGem}(r) \iff \neg\mathrm{archived} \;\land\; 10 \le s < 150 \;\land\; (\Delta t \le 270 \lor \mathrm{has\_release}) \;\land\; S_{\mathrm{rel}} \ge 45.
```

### 3. Channel overlap (capture–recapture)

Every record packs a {{sources_n}}-bit source mask $`\sigma_i`$:

- **{{ch1}} entries (`{{ch1_pct}}%`)** are found by one channel alone ($`\operatorname{popcount}(\sigma_i)=1`$).
- **{{ch_multi}} entries (`{{ch_multi_pct}}%`)** are confirmed by 2 to {{ch_max}} independent channels: `{{ch2}}` by 2 channels, `{{ch3}}` by 3 and `{{ch4p}}` by 4 or more.

---

## Architecture & Weekly Automation

<div align="center">
<img src="docs/assets/architecture-pipeline.svg" width="920" alt="Weekly data flow from {{platforms_n}} platforms through deduplication, classification and validation to the catalog, metadata, Chinese descriptions and changelog.">
</div>

| Path | Role & contents |
|---|---|
| [`scripts/taxonomy.py`](scripts/taxonomy.py) | {{domains_n}} domains, {{subs_n}} subfields, 10 platforms, {{sources_n}} sources, spam traps, trusted AI orgs and quality scoring |
| [`scripts/crawl_github_ai.py`](scripts/crawl_github_ai.py) | GitHub crawler: topics with star floors and date sharding, README queries, orgs, awesome lists, JOSS, arXiv and Hugging Face Papers code links, crates/npm, plus links found by the external crawlers |
| [`scripts/crawl_science_ai.py`](scripts/crawl_science_ai.py) · [`crawl_forges_pkgs.py`](scripts/crawl_forges_pkgs.py) · [`crawl_ecosystems_ext.py`](scripts/crawl_ecosystems_ext.py) | Hugging Face models, datasets and Spaces, Ollama, Kaggle, Zenodo, RSD; GitLab, Codeberg, SourceForge, PyPI; conda-forge and the ecosyste.ms keyword index (PyPI, npm, crates.io, CRAN, Julia) |
| [`scripts/merge_all_platforms.py`](scripts/merge_all_platforms.py) · [`normalizers.py`](scripts/normalizers.py) | Cross-platform slug/DOI/homepage deduplication, owner flood caps, SPDX/language/URL normalization and the {{fields_n}}-column JSON builder |
| [`scripts/star_farms.py`](scripts/star_farms.py) · [`package_metrics.py`](scripts/package_metrics.py) · [`verify_installs.py`](scripts/verify_installs.py) | Star-farm detection, ownership of package stars and install commands, and the check of [`official_installs.json`](data/official_installs.json) against PyPI and npm |
| [`mcp/`](mcp/) · [`scripts/build_static.mjs`](scripts/build_static.mjs) | MCP server and command line; catalog shards, JSON API, Atom feed and `llms.txt` written into `dist/` after each build |
| [`scripts/verify_catalog.py`](scripts/verify_catalog.py) · [`verify_methodology.py`](scripts/verify_methodology.py) | Schema, hygiene and benchmark gate, plus 20 mathematical, conservation and empirical checks |
| [`scripts/gen_visuals.py`](scripts/gen_visuals.py) · [`render_docs.py`](scripts/render_docs.py) · [`check_math.mjs`](scripts/check_math.mjs) | Deterministic EN/ZH SVG figures (`docs/assets/`), README rendering from templates, MathJax and link linter |
| [`data/`](data/) · [`public/data/`](public/data/) | {{seeds_gh_n}} GitHub seeds, {{seeds_ngh_n}} non-GitHub seeds, {{topics_n}} AI topics, `repos.json` (`{{repos_mb}} MB`), `meta.json`, `desc_zh.json` (`{{desc_zh_n}}` curated ZH) |
| [`src/`](src/) | React 19 + TypeScript + Tailwind v4 web atlas (insights view, Lorenz and license analytics, structured and ZH↔EN synonym search); WebGL2 glass controls from [Liquid Glass UI](https://github.com/bilalgursen/liquid-glass) (MIT, see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)) |
| [`.github/workflows/`](.github/workflows/) | [`ci.yml`](.github/workflows/ci.yml) (Python, MathJax, SVG and Vite checks) and [`weekly-sync.yml`](.github/workflows/weekly-sync.yml) (Monday `03:00 UTC` sync and Pages deploy, each crawler under a time budget) |

---

## Quick Start & Programmatic Usage

### Run the web atlas locally

```bash
git clone https://github.com/FelixJiashengFu/open-ai-index.git
cd open-ai-index
npm ci
npm run dev      # local Vite dev server
npm run build    # production bundle -> dist/
```

### Full multi-platform crawl (needs `gh auth login` or `GITHUB_TOKEN`)

```bash
python3 -u scripts/crawl_science_ai.py --mode full        # Hugging Face, Ollama, Kaggle, Zenodo ...
python3 -u scripts/crawl_forges_pkgs.py --mode full       # GitLab, Codeberg, SourceForge, PyPI
python3 -u scripts/crawl_ecosystems_ext.py --mode full    # conda-forge, ecosyste.ms (PyPI, npm, crates, CRAN, Julia)
python3 -u scripts/crawl_github_ai.py --mode full         # GitHub channels + external links
python3 -u scripts/merge_all_platforms.py --mode full --reclassify
python3 scripts/verify_catalog.py && python3 scripts/verify_methodology.py
python3 scripts/gen_visuals.py && python3 scripts/render_docs.py
```

Optional environment variables: `HF_TOKEN` raises Hugging Face rate limits; `ZENODO_TOKEN` raises the Zenodo page size; `CRAWLER_USER_AGENT` overrides the generic crawler user agent.

### Ask from Claude Code, Codex or a terminal

```bash
claude mcp add open-ai-index -- node "$PWD/mcp/server.mjs"      # or: codex mcp add ...

node mcp/cli.mjs search "rag lang:python stars:>5000" --limit 5
node mcp/cli.mjs fits 8                                         # models that run in 8 GB at Q4
node mcp/cli.mjs alternatives qdrant/qdrant
curl -s https://felixjiashengfu.github.io/open-ai-index/api/v1/subfields/vector-databases.json
```

### Relabel the committed catalog after a taxonomy change

```bash
python3 scripts/merge_all_platforms.py --mode refresh           # no network, keeps the sync date
```

### Query `public/data/repos.json` in Python

```python
import json

meta = json.load(open("public/data/meta.json", encoding="utf-8"))
raw = json.load(open("public/data/repos.json", encoding="utf-8"))
fields = raw["fields"]  # {{fields_n}} compact columns

agent_bit = 1 << next(i for i, d in enumerate(meta["domains"]) if d["id"] == "agents-apps")
agents = sorted(
    (dict(zip(fields, row)) for row in raw["rows"] if row[10] & agent_bit),
    key=lambda r: -r["quality"],
)
print(f"{len(agents)} agent and LLM-app projects; top-1: {agents[0]['fullName']} (Q={agents[0]['quality']})")
```

---

## Verification, CI & License

```bash
# 1. Python taxonomy, spam-trap, connector, deduplication and seed tests
python3 -m unittest discover -s scripts/tests -v

# 2. Catalog integrity and cross-platform benchmark gate
python3 scripts/verify_catalog.py

# 3. 20 mathematical, conservation, Gini and seed-recall checks
python3 scripts/verify_methodology.py

# 3b. Every number in this README is rendered from docs/templates/*.tpl + public/data
python3 scripts/render_docs.py --check

# 4. Deterministic SVG generation and MathJax/link validation
python3 scripts/gen_visuals.py
(cd scripts && npm ci) && node scripts/check_math.mjs README.md README.zh-CN.md docs/METHODOLOGY_AND_ARCHITECTURE.md docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md

# 5. TypeScript build and client latency benchmark (< 60 ms per query)
npm run build && node scripts/verify_frontend.mjs

# 6. MCP server and command line, end to end
node scripts/verify_mcp.mjs
```

* **License**: [MIT License](LICENSE). Catalog entries link to upstream projects, models and datasets, which keep their own licenses.
* **Author**: **Fe** ([@FelixJiashengFu](https://github.com/FelixJiashengFu)) · sister projects [OpenChemIndex](https://github.com/FelixJiashengFu/open-chem-index) · [OpenPhysIndex](https://github.com/FelixJiashengFu/open-phys-index).
