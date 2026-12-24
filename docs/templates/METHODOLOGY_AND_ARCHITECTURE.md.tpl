# Methodology, Mathematical Foundations, and System Architecture

**English** · [简体中文](METHODOLOGY_AND_ARCHITECTURE.zh-CN.md) · [← Back to README](../README.md)

OpenAIIndex is a deterministic system for discovering, deduplicating and searching open-source AI software, models and datasets. It spans **10 hosting platforms**, **{{sources_n}} discovery channels**, **{{domains_n}} AI domains** and **{{subs_n}} subfields**. AI is a very large and noisy space, so the catalog is deliberately capped and ranked: star and download floors, spam traps, per-owner flood caps and per-platform caps decide what gets in. Rankings do not rely on raw GitHub star counts or on single-tag queries. Every record in [`public/data/repos.json`](../public/data/repos.json) has passed the statistical, bitmask and deduplication invariants implemented in [`scripts/`](../scripts/) and [`src/`](../src/).

Every formula, threshold and measurement below is checked by the **20 automated checks** in [`scripts/verify_methodology.py`](../scripts/verify_methodology.py). [`scripts/check_math.mjs`](../scripts/check_math.mjs) parses every math expression with MathJax.

---

## Contents

1. [Discovery topology and {{sources_n}}-channel capture–recapture](#1-discovery-topology-and-{{sources_n}}-channel-capturerecapture)
2. [Spam- and homonym-resistant relevance scoring (`score_ai_relevance`)](#2-spam--and-homonym-resistant-relevance-scoring-score_ai_relevance)
3. [Multi-label bitmask taxonomy, Shannon entropy and co-occurrence (`classify_repo`)](#3-multi-label-bitmask-taxonomy-shannon-entropy-and-co-occurrence-classify_repo)
4. [Normalized quality score, logarithmic saturation and exponential decay (`compute_quality_and_flags`)](#4-normalized-quality-score-logarithmic-saturation-and-exponential-decay-compute_quality_and_flags)
5. [Long-tail star concentration (Lorenz curve, Gini coefficient) and niche gems](#5-long-tail-star-concentration-lorenz-curve-gini-coefficient-and-niche-gems)
6. [Canonical identity, cross-platform deduplication and flood caps (`merge_all_platforms`)](#6-canonical-identity-cross-platform-deduplication-and-flood-caps-merge_all_platforms)
7. [Columnar bitmask encoding and client-side retrieval (`loadCatalog.ts`, `searchEngine.ts`)](#7-columnar-bitmask-encoding-and-client-side-retrieval-loadcatalogts-searchenginets)
8. [Fault-tolerant weekly automation and the theory ↔ code ↔ check map](#8-fault-tolerant-weekly-automation-and-the-theory--code--check-map)

---

## 1. Discovery topology and {{sources_n}}-channel capture–recapture

Open AI work is published in many kinds of place:

- GitHub, reached through strict AI topics, README mining, trusted AI organizations, curated awesome lists, JOSS, and code links from arXiv papers and Hugging Face Papers (`github`)
- the Hugging Face Hub: models (`huggingface`), datasets (`hf-datasets`) and Spaces demos (`hf-spaces`)
- other model hubs: the Ollama library and Kaggle Models (`model-hubs`)
- Python registries: PyPI and conda-forge (`pypi`)
- other language registries: npm, crates.io, CRAN and Julia (`packages`)
- other code forges: GitLab, Codeberg and SourceForge (`gitlab`)
- archives and research-software catalogs: Zenodo and the Research Software Directories (`zenodo`)
- official sites and standalone releases of classic tools (`academic-web`)

Each verified record $`r_i \in \mathcal{C}`$ carries a {{sources_n}}-bit provenance mask $`\sigma_i \in [1, 2^{ {{sources_n}} }-1]`$. Its bits record which discovery channels $`s \in \mathcal{S}`$ (`len(SOURCES) == {{sources_n}}`) found the record:

```math
\sigma_i = \sum_{k=0}^{|\mathcal{S}|-1} \mathbf{1}_{\{s_k \text{ recalled } r_i\}}\,2^k,
\qquad
c_i = \operatorname{popcount}(\sigma_i) \ge 1.
```

The live catalog has **{{total}}** verified records: **{{gh}}** on GitHub and **{{non_gh}}** elsewhere. The capture–recapture multiplicity $`c_i`$ measures how well the channels complement each other:

- **{{ch1}} records (`{{ch1_pct}}%`)** are found by a single channel ($`c_i = 1`$). Without that channel they would be missed. Examples are Hugging Face checkpoints, Ollama model tags, CRAN packages and repositories that are only linked from a paper.
- **{{ch_multi}} records (`{{ch_multi_pct}}%`)** are confirmed by two or more channels: {{ch2}} with $`c_i=2`$, {{ch3}} with $`c_i=3`$ and {{ch4p}} with $`c_i \ge 4`$.

The external crawlers also feed GitHub links back into the GitHub crawler. A GitHub repository that is linked from a PyPI page, a Hugging Face model card or a Zenodo record therefore keeps those provenance bits on its canonical card.

Each crawler runs under a wall-clock budget, so one slow registry cannot stall the weekly sync.

---

## 2. Spam- and homonym-resistant relevance scoring (`score_ai_relevance`)

AI vocabulary is everywhere, and most of it is noise for an index:

- homonyms: `LoRa` radio firmware, `GPT` partition tables, shell `prompt` themes, `transformer` power electronics, `agent` monitoring daemons
- general developer tools that mention AI in passing (`facebook/react`, `microsoft/vscode`, `kubernetes/kubernetes`)
- spam and abuse: crypto signal bots, SEO farms, NSFW generators, "free GPT key" lists
- empty course homework, zero-star forks and tutorial dumps
- on the Hugging Face Hub: re-quantized copies, test fixtures and auto-generated checkpoints

[`score_ai_relevance`](../scripts/taxonomy.py) works in this order:

1. **Hard blocks and spam traps.** A hard-blocked repository scores `-100`. A strong spam trap rejects the record with `-60` points, whatever the channel; only a curated seed is exempt.
2. **Seeds and forks.** A curated seed is accepted with `120` points. A fork is rejected with `-50`.
3. **Homonym guard.** A trap word outside an AI-native platform is rejected with `-40` points unless it is counterbalanced by at least two distinct strong AI terms or two strict AI topics.
4. **Evidence sum.** The remaining evidence is added up:

```math
\begin{aligned}
S_{\mathrm{rel}}(r) ={}& 35\,\mathbf{1}_{\mathrm{AI\ org}} + 15\,\mathbf{1}_{\mathrm{org}} + 15\,\mathbf{1}_{\mathrm{JOSS}} + 15\,\mathbf{1}_{\mathrm{awesome}} + 10\,\mathbf{1}_{\mathrm{readme}} + 20\,\mathbf{1}_{\mathrm{paper}} \\
& + 40\,\mathbf{1}_{\mathrm{AI\ platform}} + 10\,\mathbf{1}_{\mathrm{registry}} + 10\,\mathbf{1}_{\mathrm{forge/archive}} \\
& + \min\bigl(60,\, 20\,\lvert T \cap T_{\mathrm{strict}}\rvert\bigr) + \min\bigl(45,\, 13\,\lvert U_{\mathrm{AI}}\rvert\bigr).
\end{aligned}
```

Here "paper" means a code link from arXiv or Hugging Face Papers, $`T_{\mathrm{strict}}`$ is the set of strict AI topics and $`U_{\mathrm{AI}}`$ the set of distinct strong AI terms in the name, description, topics and README. An ambiguous topic alone adds `5` points.

5. **Gates.** A record is accepted only if $`S_{\mathrm{rel}} \ge 25`$ and it shows explicit AI evidence (a term, a strict topic, an AI-native platform or a clean trusted AI organization). On GitHub, uncurated repositories also need at least `50` stars (`5` when paper-linked, `10` when found through an AI organization, `20` when on an awesome list). Seeds, JOSS papers and clean repositories of trusted AI organizations are exempt. These floors were calibrated on the first full crawl, where a floor of `10` let in about 115,000 GitHub repositories. Homework-style repositories under `50` stars are rejected, and a repository with `2,000` or more stars is rejected as `weak_ai_evidence` when it is a general developer tool with fewer than two strong AI terms and no strict AI topic.

Every repository in `FORBIDDEN_TRAPS` must be absent from the catalog. These include `torvalds/linux`, `facebook/react`, `microsoft/vscode`, `electron/electron`, `sindresorhus/awesome`, `home-assistant/core`, `spf13/cobra` and `kubernetes/kubernetes`. Unit tests ([`test_taxonomy.py`](../scripts/tests/test_taxonomy.py)) and catalog gates ([`verify_catalog.py`](../scripts/verify_catalog.py), and check #14 in [`verify_methodology.py`](../scripts/verify_methodology.py)) enforce this.

### 2.1 Star farms ([`star_farms.py`](../scripts/star_farms.py))

A star floor stops empty repositories, but not one product page uploaded to hundreds of accounts that all end up with nearly the same number of stars. Keyword lists only catch the last campaign, so the detector looks for the shape a campaign leaves:

1. Repositories that share a description template (the first 48 letters, digits and prices ignored) or an identical set of at least six common topics form a cluster $`C`$.
2. A cluster is a farm when it is large, spread over many accounts, and has implausibly uniform stars:

```math
\lvert C \rvert \ge 12, \qquad \lvert \mathrm{owners}(C) \rvert \ge 8, \qquad \frac{q_{0.75}(s_C)}{\max\bigl(1,\, q_{0.25}(s_C)\bigr)} \le 1.6 .
```

3. A topic that farm repositories account for at least 75% of marks the campaign. Repositories of the same period with two such topics join it, and so does an account with ten or more marked repositories. The step repeats until nothing new joins.

Organic look-alikes pass. Plugins for one host application also share topics and appear within weeks of each other, but their stars spread over orders of magnitude. Curated seeds, trusted AI organizations and repositories created more than 60 days before the campaign are exempt, so a vendor's genuine older SDK survives its own marketing. The names of removed repositories are kept in [`star_farms.json`](../data/state/star_farms.json) ({{farm_repos_n}} so far). The finding describes a group and proves nothing about a single account, so adding a name to `allow` in the same file lets that repository back in for good.


---

## 3. Multi-label bitmask taxonomy, Shannon entropy and co-occurrence (`classify_repo`)

AI projects often cross field boundaries. For example, `huggingface/transformers` spans `llm-foundation` and `nlp`, and `facebookresearch/segment-anything` spans `computer-vision` and `generative-media`. OpenAIIndex stores domain membership as a {{domains_n}}-bit mask $`m_i^{\mathrm{dom}}`$ together with a primary domain index $`d_i^{\star}`$. They satisfy the membership invariant:

```math
m_i^{\mathrm{dom}} = \sum_{d \in D_i} 2^d \neq 0,
\qquad
\bigl(m_i^{\mathrm{dom}} \mathbin{\&} 2^{d_i^\star}\bigr) \neq 0.
```

Across all **{{total}}** entries and **{{subs_n}} subfields**, the domain assignments sum to $`\sum_{d} N_d = {{dom_assign_tex}}`$, or **{{avg_doms}} domains per tool**. With the domain proportions $`p_d = N_d / \sum_{k} N_k`$, the Shannon entropy is:

```math
H(D) = -\sum_{d} p_d \log_2 p_d = {{entropy}}\text{ bits}
\qquad
\left(\frac{H(D)}{\log_2 {{domains_n}}} = {{entropy_pct}}\%\text{ of maximum uniformity}\right).
```

A normalized entropy of $`{{entropy_pct}}\%`$ means coverage is balanced across the fields, from foundation models, inference and agents through deep-learning frameworks, classical machine learning, vision, generative media, speech, language, reinforcement learning and robotics, MLOps, evaluation and safety, datasets and graph or scientific ML to learning resources and paper code.

### 3.1 Evidence, mentions and file formats

[`classify_repo`](../scripts/taxonomy.py) adds points per subfield: `5` for a keyword that is an exact topic, `4` in the name and `3` in the description. Three rules keep passing mentions from becoming labels:

- **Using is not being.** Frameworks, model families and vendors (`pytorch`, `llama`, `openai` …) score fully only in the name. As topics or in text they add at most `1.9` points, below the minimum of `2.0` that a label needs.
- **A label must hold its own.** A subfield is kept when it reaches `2.0` points and 30% of the best subfield. "General AI Tools" is used only when nothing more specific applies.
- **A file format is not a task.** For a Hugging Face model the pipeline tag decides. Tags such as `safetensors`, `transformers` or `text-generation-inference` are ignored, and quantization or ONNX counts only when the model's own name says so. Datasets are sorted by task tags and content words into corpora, instruction data, multimodal data, benchmarks, NLP tasks, robot and agent trajectories, and domain data.

`python3 scripts/merge_all_platforms.py --mode refresh` applies a rule change to the committed catalog without crawling. Rows store subfield positions, and the loader maps them by ID, so adding a subfield never shifts existing labels.


---

## 4. Normalized quality score, logarithmic saturation and exponential decay (`compute_quality_and_flags`)

A Hugging Face checkpoint, an Ollama model tag, a PyPI package, a Zenodo archive and a flagship GitHub library collect very different popularity signals. [`compute_quality_and_flags`](../scripts/taxonomy.py) maps them all onto one bounded score $`Q(r) \in [1.0, 100.0]`$:

```math
Q(r) = \operatorname{clip}_{[1,100]}\!\Bigl(I_p(s, d) + R(\Delta t) + H_{\mathrm{hyg}}(r) + P_{\mathrm{prov}}(r) - 18\,\mathbf{1}_{\mathrm{archived}}\Bigr).
```

### 4.1 Platform-specific impact compression $`I_p(s, d) \in [0, 45]`$

For a GitHub repository with $`s \ge 0`$ stars, impact grows logarithmically and saturates at $`45.0`$ points:

```math
I_{\mathrm{GH}}(s) = \min\!\bigl(45.0,\; 11.5\log_{10}(s + 1)\bigr),
\qquad
s^{\star} = 10^{45/11.5} - 1 \approx 8{,}184.47\text{ stars}.
```

Past the saturation point $`s^{\star} \approx 8{,}184`$ stars, extra stars add no impact. AI repositories collect stars much faster than other fields, so the knee sits higher than in the sister indexes, yet a library with $`500\text{–}8{,}000`$ stars still competes with a viral demo that has $`80{,}000`$. Other platforms combine likes or stars with log-scaled downloads or pulls:

- Hugging Face models, datasets and Spaces: $`\max\bigl(13\log_{10}(\ell+1),\; 6.5\log_{10}(d+1)\bigr)`$, plus `3` points when a record has both likes and downloads, capped at `45`
- Ollama and Kaggle: the same form with slopes `13` and `6`, and an `18`-point floor for seeds
- PyPI, conda-forge and the other language registries: slopes `11.5` and `6`, with floors of `26` for seeds and `12` otherwise
- GitLab, Codeberg and SourceForge: slopes `14` and `7`, with a `26`-point floor for seeds
- Zenodo and official sites: slopes `13` and `7`, with floors of `28` for seeds, `20` for official sites and `14` otherwise

### 4.2 Exponential recency decay $`R(\Delta t) \in [0, 22]`$

Maintenance credit decays smoothly with $`\Delta t \ge 0`$, the number of days since the last commit, release or model update. AI moves fast, so the decay constant is 270 days:

```math
R(\Delta t) = 22.0 \exp\!\left(-\frac{\Delta t}{270}\right),
\qquad
t_{1/2} = 270\ln 2 \approx 187.15\text{ days},
\qquad
R(270) = \frac{22}{e} \approx 8.093.
```

A record outside GitHub with no known date gets a fixed `10` points if it is a seed or an official site, and `6` points otherwise.

### 4.3 Hygiene, provenance and the archive penalty

- **Hygiene $`H_{\mathrm{hyg}} \in [0, 20]`$**: `8` points for a tagged release (`release_tag`), `6` for an explicit SPDX license and `6` for a description of at least 15 characters.
- **Provenance $`P_{\mathrm{prov}} \in [0, 13]`$**: $`\min(13.0, S_{\mathrm{rel}} / 10.0)`$.
- **Archive penalty**: `-18.0` points when `is_archived` is true. Check #4 verifies the exact value.

Across all {{total}} records, the quality scores span $`[{{q_min}}, {{q_max}}]`$ with median **{{q_median}}** and mean **{{q_mean}}**.

---

## 5. Long-tail star concentration (Lorenz curve, Gini coefficient) and niche gems

Order the GitHub repositories by non-decreasing stars, $`s_{(1)} \le s_{(2)} \le \dots \le s_{(N)}`$ with $`N = {{gh_tex}}`$. The Gini coefficient is then:

```math
G = \frac{\sum_{i=1}^{N} (2i - N - 1)\,s_{(i)}}{N \sum_{i=1}^{N} s_{(i)}} = {{gini}}.
```

The distribution is extremely skewed ($`G = {{gini}}`$). The **top 1% of repositories hold {{top1_pct}}% of all stars**, while **{{lt150_pct}}% of GitHub AI repositories have fewer than 150 stars**. This is why OpenAIIndex has a **niche gem** detector (`flags & 4`):

```math
\begin{aligned}
\mathrm{IsNicheGem}(r) \iff\; & \neg \mathrm{archived} \;\land\; 10 \le s < 150 \;\land\; \bigl(\Delta t \le 270 \lor \mathrm{has\_release}\bigr) \\
& \land\; \mathrm{has\_description} \;\land\; \bigl(S_{\mathrm{rel}} \ge 45 \lor \mathrm{curated\ signal}\bigr).
\end{aligned}
```

A curated signal is a seed, a JOSS paper, membership of a trusted AI organization, or a code link from arXiv or Hugging Face Papers. The lower bound of 10 stars keeps empty experiments out; most repositories found only by broad search already need 50 stars to enter the catalog, so their niche window is $`50 \le s < 150`$. For records outside GitHub the rule is $`5 \le s < 150`$ likes or stars with downloads $`d < 50{,}000`$, an activity window of $`\Delta t \le 365`$ days (a release, a seed or a Zenodo archive also counts as active), and $`S_{\mathrm{rel}} \ge 45`$ or a seed. Across the live catalog, **{{niche}} records (`{{niche_pct}}%`)** qualify as active niche gems.

---

## 6. Canonical identity, cross-platform deduplication and flood caps (`merge_all_platforms`)

[`merge_all_platforms.py`](../scripts/merge_all_platforms.py) merges the crawls and seeds without creating duplicate cards. It uses two tiers of identity:

1. **GitHub slug.** [`extract_github_slug`](../scripts/normalizers.py) maps any GitHub URL (`https://www.github.com/huggingface/peft.git`, `/releases/...`) to a lowercase `owner/repo` key and ignores routes that are not repositories (`topics`, `orgs`, `marketplace`). When a PyPI, conda-forge, npm, crates.io, CRAN, Hugging Face or Zenodo record points to an existing slug, it is folded into the GitHub record. Its channel bits (`src_mask`), install command (`prefer_install_cmd`, for example `pip install peft`), homepage and paper bit (`flags & 8`) carry over.
2. **DOI, URL and homepage.** Other records are also deduplicated by:
   - normalized DOI ([`extract_doi`](../scripts/normalizers.py))
   - canonical URL (`https://host/path`)
   - specific project homepages
   - `(platform, id)` pairs

   [`normalizers.py`](../scripts/normalizers.py) also normalizes SPDX licenses (case-insensitive), language aliases and URLs. The catalog therefore has **zero duplicate `full_name` keys** across all $`{{total_tex}}`$ records (check #15).

Three caps keep any single source, and the catalog as a whole, from growing without bound:

- **Owner flood cap.** An owner that is not a trusted AI organization keeps at most `20` repositories under `5` stars; seeds are exempt. This stops one account from filling the index with hundreds of near-empty experiments.
- **Hub caps.** The Hugging Face crawler ranks every candidate by $`2\log_{10}(\ell+1) + \log_{10}(d+1)`$ (likes $`\ell`$, downloads $`d`$) and keeps at most `14,000` models, `5,000` datasets and `2,000` Spaces. Models below `10` likes and `5,000` downloads, datasets below `5` likes and `2,000` downloads, and Spaces below `30` likes are dropped first, together with re-quantization mirrors, test fixtures and NSFW tags.
- **Catalog size budget.** The browser downloads `repos.json` in one request, so the merged catalog is held near `29 MB` (the hard checks fail above `32 MB` raw or `12 MB` gzip). When the estimated size $`\sum_j b_j`$ of all rows exceeds that budget, GitHub repositories are dropped in increasing order of quality $`Q`$ (ties toward fewer stars) until it fits. Non-GitHub records, which are already capped per hub, curated repositories (seed list or JOSS) and repositories with at least `1,000` stars are never dropped; the star guard keeps stale landmarks such as `openai/gpt-2` whose recency score has decayed. On the 2026-12-18 full crawl this trimmed the lowest-quality GitHub long tail from 112,736 to 81,878 records. Trimmed repositories stay in the star history, so one that climbs back over the cut is not reported as new.

**Whose numbers are these?** A package index reports the stars of whatever repository a package links to, and anyone can link to `huggingface/transformers`. [`package_metrics.py`](../scripts/package_metrics.py) therefore applies four rules:

- A package keeps repository stars only when its name matches the repository's. Otherwise its stars are `0` and downloads decide its impact.
- A package with the same name and nearly the same star count (within 20%) as a GitHub entry is that project after a rename, and is folded into it.
- An install command appears on a GitHub entry only when the package belongs to that repository by name, by npm scope or through a short list of known exceptions. {{installs_n}} flagship commands come from [`official_installs.json`](../data/official_installs.json), where [`verify_installs.py`](../scripts/verify_installs.py) checked that the package's own PyPI or npm page links back to the repository.
- Name-reservation stubs, retired packages and bulk re-uploads of other people's MCP servers are dropped.


---

## 7. Columnar bitmask encoding and client-side retrieval (`loadCatalog.ts`, `searchEngine.ts`)

The browser filters all {{total}} entries instantly with no backend server. `public/data/repos.json` packs each record into a **{{fields_n}}-element tuple**. Language (`langIdx`), license (`licIdx`) and platform (`platformIdx`) are dictionary-encoded, and `flags`, `domMask` and `srcMask` are integer bitmasks. Measured on the live catalog:

- Columnar `repos.json` is **`{{repos_mb}} MB`**, compared with **`{{keyed_mb}} MB`** as keyed-object JSON. That is a **{{compression}}× compression ratio** (**{{savings_pct}}% smaller**, about `{{repos_gz_mb}} MB` over gzip).
- Client hydration ([`hydrateCatalog`](../src/data/loadCatalog.ts)) does the following:
  - lower-cases strings once
  - packs each record's own text (name, description, topics, curated Chinese) into ~1,024-record chunks. Records with CJK or other wide characters get chunks of their own, so the rest stays one-byte in V8
  - sanitizes URLs (`safeHttpUrl`)
  - caches mask expansions
  - merges `public/data/desc_zh.json` (`{{desc_zh_n}}` curated entries)
- Query execution ([`filterAndSortRepos`](../src/data/searchEngine.ts)) parses the structured operators `lang:`, `license:`, `platform:`, `domain:`, `stars:>`, `params:`, `mem:`, `-negation` and `"exact"`. It expands ZH↔EN AI synonym groups (大模型 ↔ LLM, 智能体 ↔ agent, 微调 ↔ fine-tuning, 检索增强 ↔ RAG, …) and applies bitwise `AND` predicates (`domMask & domBit`, `srcMask & srcBit`). Each term is compiled once per query. Its matches against domain, subfield, platform, registry and language labels become bitmasks. Its matches in record text come from a word index that [`searchIndex.ts`](../src/data/searchIndex.ts) builds once at load. A variant is found in the vocabulary of distinct tokens through its rarest character bigram, and those tokens' posting lists give the records. A phrase takes the records holding its longest word as candidates and confirms the exact phrase in their text. The results equal a full substring scan, without one `includes` call per record. A variant that contains a shorter variant is skipped, because its hits are a subset. [`verify_frontend.mjs`](../scripts/verify_frontend.mjs) times every benchmark query and domain filter. It fails the build if any single query takes 60 ms or more.

### 7.1 Progressive loading

After each build, [`build_static.mjs`](../scripts/build_static.mjs) cuts the catalog into shards in catalog order: the 4,000 best-ranked entries first, then 10,000 per file. The page is usable after the first shard. The rest is fetched two files at a time, and the records and the word index are built in slices of about 14 ms, so scrolling and typing stay responsive. Record IDs are positions in the same order, so they do not change when the full catalog replaces the first shard. If the manifest does not match `meta.json`, the page loads `repos.json` in one request.

### 7.2 Model size and memory

[`modelSize.ts`](../src/data/modelSize.ts) reads the number of parameters $`P`$ (in billions) from a model's name, for example `Qwen3-30B-A3B` or `Mixtral-8x7B`, or from the size list of an Ollama entry. The memory estimate behind `mem:<=16gb` is

```math
M_{\mathrm{Q4}} = 0.61 \times 1.15 \times P \;\text{GB},
```

where $`0.61`$ GB per billion parameters is typical of Q4_K_M files and $`1.15`$ leaves room for a moderate context. It is an estimate from a name, not a measurement, and the site says so. Models without a size in the name do not match size filters.


---

## 8. Fault-tolerant weekly automation and the theory ↔ code ↔ check map

Every Monday at `03:00 UTC`, [`.github/workflows/weekly-sync.yml`](../.github/workflows/weekly-sync.yml) runs these steps:

1. Snapshot `public/data/{meta,repos}.json`.
2. Run the external crawlers, each under its own time budget:
   - [`crawl_science_ai.py`](../scripts/crawl_science_ai.py) for Hugging Face models, datasets and Spaces, Ollama, Kaggle Models, CRAN, the Research Software Directories and Zenodo
   - [`crawl_forges_pkgs.py`](../scripts/crawl_forges_pkgs.py) for GitLab, Codeberg and SourceForge
   - [`crawl_ecosystems_ext.py`](../scripts/crawl_ecosystems_ext.py) for PyPI, npm, crates.io, Julia and the other registries indexed by ecosyste.ms, plus conda-forge

   Each connector fails on its own and keeps its last verified snapshot during an outage.
3. Run [`crawl_github_ai.py`](../scripts/crawl_github_ai.py). This includes the arXiv and Hugging Face Papers code-link channels and the external-links channel.
4. Merge with `merge_all_platforms.py` (`--reclassify` in full mode). A circuit breaker aborts the sync if the catalog would drop below 85% of its previous size.
5. Enforce `verify_catalog.py` and `verify_methodology.py`.
6. Regenerate the deterministic SVGs and the README numbers, rebuild the Vite app and deploy to GitHub Pages.

| Concept / invariant | Expression / definition | Implementation | Automated check |
|---|---|---|---|
| Provenance bitmask | $`\sigma_i = \sum_{k} \mathbf{1}_k 2^k`$, $`\operatorname{popcount}(\sigma_i)\ge 1`$ | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #10, #18 |
| Spam and homonym guards | Hard blocks + spam traps + homonym guard + star floors + weak-evidence gate | [`taxonomy.py`](../scripts/taxonomy.py) | [`test_taxonomy.py`](../scripts/tests/test_taxonomy.py), #14 |
| Star farms | $`\lvert C\rvert\ge 12`$, $`\ge 8`$ owners, $`q_{0.75}/q_{0.25}\le 1.6`$ | [`star_farms.py`](../scripts/star_farms.py) | [`test_star_farms.py`](../scripts/tests/test_star_farms.py) |
| Ownership of stars and installs | Package name matches repository name | [`package_metrics.py`](../scripts/package_metrics.py) | [`test_package_metrics.py`](../scripts/tests/test_package_metrics.py) |
| Multi-label bitmask | $`m_i^{\mathrm{dom}} \neq 0`$, $`(m_i^{\mathrm{dom}} \mathbin{\&} 2^{d_i^\star}) \neq 0`$ | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #9, #17 |
| Impact saturation | $`I_{\mathrm{GH}} = \min(45, 11.5\log_{10}(s+1))`$ ($`s^\star = 8{,}184`$) | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #1, #3 |
| Recency half-life | $`R(\Delta t) = 22 e^{-\Delta t/270}`$ ($`t_{1/2} = 187\text{ d}`$) | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #2, #4 |
| Star Lorenz & Gini | $`G = \frac{\sum (2i-N-1)s_{(i)}}{N\sum s_{(i)}} = {{gini}}`$ | [`InsightsView.tsx`](../src/components/InsightsView.tsx) | [`verify_methodology.py`](../scripts/verify_methodology.py) #11, #12 |
| Partition conservation | Platforms = languages = licenses = $`{{total_tex}}`$ | [`merge_all_platforms.py`](../scripts/merge_all_platforms.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #5–#7, #15 |
| Canonical dedup and caps | `extract_github_slug` + DOI + normalized URL/homepage; owner flood cap 20; hub caps; 29 MB catalog budget | [`normalizers.py`](../scripts/normalizers.py), [`merge_all_platforms.py`](../scripts/merge_all_platforms.py) | [`test_merge_dedup.py`](../scripts/tests/test_merge_dedup.py), #13 |
| Columnar retrieval | {{fields_n}}-column tuple (`{{compression}}×`), operators + bitmask filter (< 60 ms per query) | [`loadCatalog.ts`](../src/data/loadCatalog.ts), [`searchEngine.ts`](../src/data/searchEngine.ts) | [`verify_frontend.mjs`](../scripts/verify_frontend.mjs), #19 |
