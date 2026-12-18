<div align="center">

<img src="docs/assets/logo.svg" width="96" alt="OpenAIIndex logo">

<h1>OpenAIIndex</h1>

<p><b>A weekly-updated, multi-platform atlas of open-source AI software, models and datasets</b><br>
10 platforms · 25 discovery channels · 15 domains · 82 subfields · bilingual ZH + EN search</p>

<p><b>English</b> · <a href="README.zh-CN.md">简体中文</a></p>

</div>

> **The first full crawl has not finished yet.** This page is a placeholder. The weekly sync workflow replaces it with the full generated README (catalog numbers, domain tables, figures and methodology) as soon as the first crawl passes verification.

## What this is

OpenAIIndex collects open-source AI projects from GitHub and from where much of AI actually lives: Hugging Face models, datasets and Spaces, Ollama and Kaggle model hubs, PyPI and conda-forge, npm, crates.io, CRAN and Julia packages, GitLab and Codeberg, SourceForge, Zenodo, and code linked from arXiv, Hugging Face Papers and JOSS.

AI is large and noisy, so every channel has a usage floor (stars, likes, downloads or pulls), per-owner caps and spam filters for tutorials, homework repos and re-uploads. Records are deduplicated across platforms, classified into 15 domains and 82 subfields, given a bilingual description, and ranked with a documented formula. Hugging Face likes and Kaggle votes are shown as likes, not stars.

## Layout

- `scripts/`: crawlers, cross-platform merge, verification gates, figure and doc rendering
- `data/`: discovery configuration, curated seeds and Chinese description shards
- `src/`: the React + Vite web atlas
- `docs/templates/`: README and methodology templates rendered from the live catalog

Sister projects: [OpenChemIndex](https://github.com/FelixJiashengFu/open-chem-index) · [OpenPhysIndex](https://github.com/FelixJiashengFu/open-phys-index).

License: [MIT](LICENSE).
