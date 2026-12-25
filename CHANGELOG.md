# Changelog

All notable releases and catalog milestones of **OpenAIIndex** are documented here.

## [Unreleased]

### Fixed
- A curated seed whose repository was renamed on GitHub lost its seed status and could be dropped as "no AI evidence". The first sync after v1.1.0 missed four projects this way: Petri, ACE-Step 1.5, ESM and OpenEnv. Seeds now keep their status across renames, and the sync log lists them so the names can be updated.
- Seven of the seeds added in v1.1.0 use the current repository names. GraphCast is part of `google-deepmind/weathernext`, which was already a seed.

## [v1.1.0] — 2026-12-23

A cleaner catalog, a site that opens in seconds on a phone, and access for AI agents.

### Fixed
- **Install commands could name someone else's package.** `tensorflow/tensorflow` showed `pip install tensorflows` and `vllm-project/vllm` showed `pip install vllm-emissary`, because those packages merely link to the repository. 461 such commands are gone. 187 flagship commands are now checked against PyPI and npm metadata (`data/official_installs.json`, `scripts/verify_installs.py`).
- **Borrowed stars.** 2,216 packages displayed the stars of a repository they only link to: an empty placeholder package ranked with 191,947 stars. A package now shows repository stars only when it is that project.
- **Star farms.** 1,748 near-identical repositories are left out. The largest of five groups spans 776 accounts whose copies carry almost the same number of stars. A statistical detector finds such groups (`scripts/star_farms.py`), and an `allow` list overrides it.
- **Labels.** `safetensors` no longer turns a chat model into a compiler (6,564 → 1,360 entries in Compilers & Runtimes), datasets are no longer all "pre-training corpora" (6,443 → 1,134), and mentioning PyTorch no longer makes a project a framework (8,349 → 1,575).
- The "agent" search example searched for nuclear magnetic resonance, a leftover from the chemistry sibling. So did the element symbols behind the search field.
- The version number on the site links to this changelog instead of a release page that does not exist.

### Catalog
- 95 subfields (was 82): agent skills and plugins, agent memory, workflow automation, LLM toolkits, finance, chemistry and materials, biology and health, weather and earth, and five kinds of datasets.
- 88 more curated GitHub seeds, among them opencode, sd-scripts, Boltz, GraphCast, F5-TTS and RFdiffusion, which carry no topics and were missed. They enter the catalog with the next sync. 778 curated Chinese summaries (was 473).
- `merge_all_platforms.py --mode refresh` relabels and cleans the committed catalog without a crawl. Classification runs about three times faster.

### Web atlas
- Opens after the first 0.6 MB instead of 10 MB. On a simulated mid-range phone at 10 Mbit/s the list appears after about 4 s (was 19 s), and the longest freeze is 0.6 s (was 8.7 s).
- **Guides**: 14 tasks with 98 hand-picked tools and when to choose each.
- **Compare** up to four entries side by side, **save** entries in the browser, and link to any entry or comparison.
- **Model size**: parameters and memory at Q4, Q8 and FP16, a "runs on my device" filter, and the operators `params:<=8b` and `mem:<=16gb`.
- Alternatives are ranked by shared rare topics instead of the domain alone.

### For programs and agents
- **MCP server and command line** in `mcp/`: eight read-only tools, no dependencies.
- Static JSON API (`api/v1/`), Atom feed, `llms.txt` and sitemap, rebuilt with every deploy.

### Tooling
- Figure labels no longer collide with axes and connectors.
- 18 new unit tests, an end-to-end MCP check in CI, and frontend checks for shards, API files, guides, size filters and install commands.

## [v1.0.0] — 2026-12-18

First release of OpenAIIndex, the AI counterpart of [OpenChemIndex](https://github.com/FelixJiashengFu/open-chem-index) and [OpenPhysIndex](https://github.com/FelixJiashengFu/open-phys-index).

- The version number on the site links to this changelog instead of a release page that does not exist.

### Catalog
- AI taxonomy: 15 domains and 82 subfields, from LLMs, inference and agents to deep learning frameworks, classical ML, vision, generative media, speech, NLP, RL and robotics, MLOps, evaluation and safety, datasets, graph ML and AI for science.
- 10 platforms and 25 discovery channels. AI-specific connectors: Hugging Face models, datasets and Spaces, Hugging Face daily papers, Ollama library, Kaggle models, conda-forge, and the ecosyste.ms keyword index across PyPI, npm, crates.io, CRAN and Julia.
- Noise control sized for AI: per-topic GitHub star floors, usage floors for every registry (likes, downloads, pulls, dependents), Hugging Face per-author caps and re-upload/quantization-mirror filters, per-owner flood caps, and traps for tutorials, homework, coursework, crypto bots and generic web apps that only mention "AI".
- GitHub topic search is sharded by creation date to get past the 1,000-result cap of the search API.
- 416 curated GitHub seeds and 30 non-GitHub seeds (Llama 3.1, FineWeb, the Open LLM Leaderboard, Ollama and Kaggle models, the original word2vec release …), all with curated Chinese summaries.
- Hugging Face likes and Kaggle votes are stored and shown as likes, not stars; Ollama pulls are downloads. Flag 8 marks paper-linked code (arXiv, Hugging Face Papers, JOSS).

### Web atlas
- Σ σ ∇ θ favicon and AI domain icons.
- ZH↔EN AI synonym groups (大模型 ↔ LLM, 智能体 ↔ agent, 微调 ↔ fine-tuning, 向量数据库 ↔ vector database …) and an AI glossary for automatic bilingual descriptions.

### Tooling
- Figure labels no longer collide with axes and connectors.
- README and methodology documents are rendered from `docs/templates/*.tpl` with live catalog numbers; CI fails on drift.
- AI benchmarks and trap lists in `verify_catalog.py`, `verify_methodology.py` and `verify_frontend.mjs`.
- Each crawler in the weekly workflow runs under a time budget, so one slow registry cannot stall the run.
