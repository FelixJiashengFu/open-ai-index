# Changelog

All notable releases and catalog milestones of **OpenAIIndex** are documented here.

## [v1.0.0] — 2026-12-18

First release of OpenAIIndex, the AI counterpart of [OpenChemIndex](https://github.com/FelixJiashengFu/open-chem-index) and [OpenPhysIndex](https://github.com/FelixJiashengFu/open-phys-index).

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
- README and methodology documents are rendered from `docs/templates/*.tpl` with live catalog numbers; CI fails on drift.
- AI benchmarks and trap lists in `verify_catalog.py`, `verify_methodology.py` and `verify_frontend.mjs`.
- Each crawler in the weekly workflow runs under a time budget, so one slow registry cannot stall the run.
