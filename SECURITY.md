# Security Policy

## Reporting a Vulnerability

If you find a security vulnerability in the OpenAIIndex web atlas, build toolchain or catalog pipeline (for example XSS in description or search rendering, unsafe URL handling, or workflow privilege issues), please report it privately through [GitHub Security Advisories](https://github.com/FelixJiashengFu/open-ai-index/security/advisories/new) instead of posting exploit details publicly.

## Token & Crawler Hygiene

- GitHub Actions uses `CRAWLER_TOKEN` (or the scoped `GITHUB_TOKEN`) only in memory, in HTTPS API headers. Credentials are never logged or written to `data/`, `public/` or workflow artifacts.
- Optional secrets `HF_TOKEN`, `OPENALEX_API_KEY` and `ZENODO_TOKEN` are read from the environment in the same way and are never persisted.
- External registries (Hugging Face, Ollama, Kaggle, conda-forge, ecosyste.ms, PyPI, npm, crates.io, CRAN, Julia, arXiv, Zenodo, GitLab, Codeberg, SourceForge) are queried through public read-only endpoints with polite pacing and a generic crawler user agent (`CRAWLER_USER_AGENT` overrides it).
- The catalog stores only metadata and links. It never downloads model weights or dataset files.
- The site is a fully static client-side build with no backend state and no user telemetry.
