<div align="center">

<img src="docs/assets/logo.svg" width="96" alt="OpenAIIndex logo">

<h1>OpenAIIndex · 全球多平台开源人工智能图谱</h1>

<p><b>每周自动更新的开源人工智能全景图谱：大模型与基础模型、推理与部署、智能体与 RAG、深度学习框架、经典机器学习、计算机视觉、图像与视频生成、语音、自然语言处理、强化学习与机器人、MLOps、评测与安全、数据集，以及科学智能</b><br>
{{total}} 个已核验条目 · {{platforms_n}} 大平台 · {{sources_n}} 条发现通道 · {{domains_n}} 大领域 · {{subs_n}} 个子方向 · 中英双语检索（单次查询 &lt; 60 ms）</p>

<p>
  <a href="https://felixjiashengfu.github.io/open-ai-index/"><img alt="在线图谱 {{total}} 条目" src="https://img.shields.io/badge/%E5%9C%A8%E7%BA%BF%E5%9B%BE%E8%B0%B1-{{total_url}}%20%E6%9D%A1%E7%9B%AE-7c3aed?style=flat-square"></a>
  <a href="#生态全景10-大平台"><img alt="平台与通道" src="https://img.shields.io/badge/%E8%A6%86%E7%9B%96%E5%B9%B3%E5%8F%B0-{{platforms_n}}%20%C2%B7%20{{sources_n}}%20%E9%80%9A%E9%81%93-0f766e?style=flat-square"></a>
  <a href="#15-大人工智能领域"><img alt="领域与子方向" src="https://img.shields.io/badge/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD%E9%A2%86%E5%9F%9F-{{domains_n}}%20%C2%B7%20{{subs_n}}%20%E5%AD%90%E6%96%B9%E5%90%91-ea580c?style=flat-square"></a>
  <a href="docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md"><img alt="20 项数理核验" src="https://img.shields.io/badge/%E6%95%B0%E7%90%86%E6%A0%B8%E9%AA%8C-20%20%E9%A1%B9-15803d?style=flat-square"></a>
  <a href=".github/workflows/ci.yml"><img alt="CI 自动化验证" src="https://img.shields.io/badge/CI-Python%20%2B%20MathJax%20%2B%20Vite-2563eb?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT 开源协议" src="https://img.shields.io/badge/%E5%8D%8F%E8%AE%AE-MIT-4f46e5?style=flat-square"></a>
</p>

<p><a href="README.md">English</a> · <b>简体中文</b></p>

<p align="center"><a href="https://github.com/FelixJiashengFu/open-ai-index#start-of-content" title="打开仓库后，点击右上角的 Star"><img src=".github/star-zh.svg" width="182" height="36" alt="在 GitHub 点星 · open-ai-index"></a></p>

<p>
  <a href="https://felixjiashengfu.github.io/open-ai-index/"><strong>▶ 在线网页图谱</strong></a> ·
  <a href="#项目简介">项目简介</a> ·
  <a href="#生态全景10-大平台">生态全景</a> ·
  <a href="#15-大人工智能领域">领域分类</a> ·
  <a href="#数理模型与核心算法">数理与方法论</a> ·
  <a href="#系统架构与每周自动同步">架构与流水线</a> ·
  <a href="#快速开始与编程调用">快速开始</a> ·
  <a href="#自动化校验ci-与开源协议">校验与协议</a>
</p>

<img src="docs/assets/hero-preview.zh.svg" width="920" alt="各领域的收录量和领域交集。条形图列出 {{domains_n}} 个领域的数量与占比，热图显示每对领域共有的条目数。">

<sub>图 A 的占比以全库 {{total}} 条记录为分母，同一条记录可归入多个领域。图 B 的行列沿用图 A 的领域编号，斜线表示同一领域。</sub>

</div>

---

## 项目简介

开源人工智能的规模极大，按 GitHub 星标排序的清单只能看到其中很薄的一层：

- **Hugging Face**：大多数开放权重、数据集与演示以模型、数据集和 Spaces 的形式放在 Hub 上，按点赞与下载量排序，而不是星标。
- **模型库**：Ollama 模型库与 Kaggle Models 提供开箱即用的模型，各有自己的拉取次数与投票数。
- **软件包仓库**：PyPI 与 conda-forge 承载了大部分 Python 生态，其余分布在 npm、crates.io、CRAN 与 Julia。
- **论文代码**：arXiv、Hugging Face Papers 与 JOSS 关联了成千上万个研究实现，它们往往攒不到多少星标。
- **其他代码平台与存档**：GitLab、Codeberg、SourceForge 与 Zenodo，以及少数从项目页面发布的经典程序（如最初的 `word2vec`）。

人工智能也是 GitHub 上噪声最多的领域：教程、课程作业、只包一层 API 的封装、提示词合集、重复上传的权重，以及只是在名字里带了 “AI” 的网页应用。

**`OpenAIIndex`** 把其中真正有用的部分汇成一个去重、每周同步的图谱。每个渠道都有使用量门槛，每个账号和 Hugging Face 作者都有收录上限，每个候选都要通过带垃圾陷阱的人工智能相关度评分。图谱提供中英双语简介、结构化检索运算符、中英人工智能同义词，以及有公开文档的排序公式。Hugging Face 点赞与 Kaggle 投票按“点赞”显示，不当作星标。

<table>
  <tr>
    <td align="center" width="25%"><h3>{{total}}</h3><sub>已核验人工智能条目<br>{{gh}} 个 GitHub · {{non_gh}} 个 GitHub 之外</sub></td>
    <td align="center" width="25%"><h3>{{platforms_n}} × {{sources_n}}</h3><sub>有收录的平台<br>× 发现通道</sub></td>
    <td align="center" width="25%"><h3>{{niche}}</h3><sub>活跃小众宝藏（&lt;150★）<br>来自 G = {{gini}} 的长尾</sub></td>
    <td align="center" width="25%"><h3>&lt; 60 ms</h3><sub>CI 检索延迟门槛<br>{{repos_mb}} MB 列式索引（{{compression}}×）</sub></td>
  </tr>
</table>

| 你想做什么 | 入口 | 能得到什么 |
|---|---|---|
| **按任务挑工具** | [**选型指南**](https://felixjiashengfu.github.io/open-ai-index/?tab=guides) · [`guides.json`](src/data/guides.json) | {{guides_n}} 类任务（本地跑模型、部署、微调、RAG、智能体、语音、视觉、化学……），每个推荐都写明什么情况下选它 |
| **交互式浏览并筛选全部 {{total}} 个条目** | [**在线网页图谱**](https://felixjiashengfu.github.io/open-ai-index/)（`src/`） | 支持 `lang:`、`license:`、`platform:`、`stars:>`、`params:<=8b`、`mem:<=16gb`、`-排除词`；可并排对比、收藏，每个条目都有独立链接；中英同义词（如 大模型 ↔ LLM）；{{domains_n}} 大领域、{{platforms_n}} 个平台；洛伦兹曲线与可靠性分析；CSV/JSON 导出 |
| **阅读 8 章数理与架构说明** | [`docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md`](docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md) | 从 {{sources_n}} 位来源掩码、基尼系数 $`G={{gini}}`$ 到 $`s^\star=8{,}184\star`$ 饱和点的推导，附 20 项核验 |
| **在 AI 智能体或终端里提问** | [**MCP 服务器与命令行**](mcp/README.md)（`mcp/`） | 面向 Claude Code、Codex 等 MCP 客户端的 {{mcp_tools_n}} 个只读工具：搜索、对比、找替代品、按内存选模型；无依赖 |
| **获取小体积 JSON** | [静态 JSON API](https://felixjiashengfu.github.io/open-ai-index/api/v1/index.json) · [Atom 订阅](https://felixjiashengfu.github.io/open-ai-index/feed.xml) · [llms.txt](https://felixjiashengfu.github.io/open-ai-index/llms.txt) | 每个领域与子方向一个文件，另有指南与每周摘要，随同步重建 |
| **在代码中查询紧凑索引** | [`public/data/repos.json`](public/data/repos.json) · [`meta.json`](public/data/meta.json) | {{fields_n}} 列字典/位掩码结构（比键值 JSON 小 `{{compression}}×`），外加 {{desc_zh_n}} 条 [`desc_zh.json`](public/data/desc_zh.json) 中文简介 |
| **推荐遗漏的项目或本地同步** | [提交 Issue](https://github.com/FelixJiashengFu/open-ai-index/issues/new?template=submit-repo.yml) · [`scripts/sync_refresh.py`](scripts/sync_refresh.py) | 接受来自 {{platforms_n}} 个平台的推荐，并支持批量刷新 |

四项工程保证：

1. **噪声在入库前就被过滤**：GitHub 话题按话题设星标门槛；Hugging Face、Ollama、Kaggle、PyPI 等注册表设点赞、拉取或下载门槛；大量低星仓库的账号与 Hugging Face 作者设收录上限。[`score_ai_relevance`](scripts/taxonomy.py) 拒收只是提到 AI 的通用软件（`react`、`vscode`、`home-assistant`、`kubernetes`）、作业与教程仓库、加密货币 “AI” 机器人、保险 “agent” 门户和变压器绕线硬件；可信 AI 组织与人工种子优先。单元测试与目录门禁会检查这一点。
2. **数字只属于它所描述的项目**：软件包只有在“自己就是那个项目”时才显示仓库星数，`hf-argparser` 不再顶着 `transformers` 的星数。安装命令只有在包确实属于该仓库时才显示，`tensorflows` 这类名称相近的包因此不会混入；{{installs_n}} 条旗舰项目命令已与 PyPI、npm 元数据核对。[`star_farms.py`](scripts/star_farms.py) 会排除由数百个账号上传、内容几乎相同且星数整齐得反常的仓库，目前共 {{farm_repos_n}} 个。
3. **每个项目只出现一次**：当 PyPI、conda-forge、Hugging Face、Zenodo 或论文记录与其他记录共享 GitHub 仓库名、DOI 或专属主页时，`merge_all_platforms.py` 把它并入同一张卡片。来源位、规范化许可证、安装命令与论文链接一并保留。全部 {{total}} 条记录中 **`full_name` 重复数为零**。
4. **数量守恒、输出确定**：平台、语言、许可证三种划分各自精确加总为 $`{{total_tex}}`$；`scripts/gen_visuals.py` 每次运行都生成逐字节相同的 SVG 图。

---

## 生态全景（10 大平台）

<div align="center">
<img src="docs/assets/ecosystem-panorama.zh.svg" width="920" alt="各平台收录量（对数刻度），以及最常见的十种语言和许可证标注。{{non_gh_pct}}% 的条目来自 GitHub 之外。">
</div>

<!-- oci:sort-rows col=4 -->

| # | 平台 ID | 集成来源与覆盖范围 | 条目数 | 占比 |
|---:|---|---|---:|---:|
| 0 | `github` | {{topics_n}} 个带星标门槛的 AI 话题、{{readme_n}} 条 README 查询、{{orgs_n}} 个 AI 组织与实验室、{{awesome_n}} 个 awesome 清单、JOSS、arXiv 与 Hugging Face Papers 代码链接、crates.io、npm、{{seeds_gh_n}} 个人工种子 | **{{plat_github}}** | {{plat_github_pct}}% |
| 1 | `huggingface` | 点赞与下载量过线的 Hugging Face 模型，按作者设上限，去掉量化转存与合并刷量（`Llama 3.1`、`Qwen`、`Whisper`） | **{{plat_huggingface}}** | {{plat_huggingface_pct}}% |
| 2 | `hf-datasets` | 点赞过线的 Hugging Face 数据集（`FineWeb`、`The Stack`、`OpenAssistant`） | **{{plat_hf_datasets}}** | {{plat_hf_datasets_pct}}% |
| 3 | `hf-spaces` | 点赞过线的 Hugging Face Spaces：排行榜、演示与工具 | **{{plat_hf_spaces}}** | {{plat_hf_spaces_pct}}% |
| 4 | `model-hubs` | Ollama 模型库（按拉取次数）与 Kaggle Models（按投票） | **{{plat_model_hubs}}** | {{plat_model_hubs_pct}}% |
| 5 | `pypi` | 经 ecosyste.ms 与 conda-forge 频道索引汇总、有简介且确有人用的 PyPI 与 conda-forge 包 | **{{plat_pypi}}** | {{plat_pypi_pct}}% |
| 6 | `packages` | 经 ecosyste.ms 关键词索引汇总的 npm、crates.io、CRAN、Julia 等注册表 | **{{plat_packages}}** | {{plat_packages_pct}}% |
| 7 | `gitlab` | GitLab.com、Codeberg 与 SourceForge 上的 AI 项目 | **{{plat_gitlab}}** | {{plat_gitlab_pct}}% |
| 8 | `zenodo` | Zenodo 上带 DOI 的 AI 软件与模型存档 | **{{plat_zenodo}}** | {{plat_zenodo_pct}}% |
| 9 | `academic-web` | 从项目或实验室页面发布的经典程序（`word2vec`） | **{{plat_academic_web}}** | {{plat_academic_web_pct}}% |

<!-- /oci:sort-rows -->

---

## 15 大人工智能领域

每条记录带有 {{domains_n}} 位领域位掩码（`domMask`）以及指向 {{subs_n}} 个子方向的索引列表（`subIdxs`）。全库 {{total}} 条记录共有 **{{dom_assign}}** 次领域归属，平均每个条目 **{{avg_doms}}** 个领域；香农熵 $`H = {{entropy}}\text{ bits}`$，达到 $`\log_2 {{domains_n}}`$ 的 **{{entropy_pct}}%**：

<!-- oci:sort-rows col=5 -->

| # | 领域 ID | 中英文范围 | 子方向 | 收录条目 | 代表性旗舰项目 |
|---:|---|---|---:|---:|---|
| 1 | `llm-foundation` | 大模型与基础模型 · LLMs & Foundation Models | {{dom_llm_foundation_subs}} | **{{dom_llm_foundation}}** | `Llama`、`Qwen`、`DeepSeek-V3`、`Gemma`、`PEFT`、`TRL` |
| 2 | `inference-serving` | 推理、部署与加速 · Inference, Serving & Acceleration | {{dom_inference_serving_subs}} | **{{dom_inference_serving}}** | `vLLM`、`SGLang`、`llama.cpp`、`Ollama`、`TensorRT-LLM`、`Triton` |
| 3 | `agents-apps` | 智能体与大模型应用 · Agents & LLM Applications | {{dom_agents_apps_subs}} | **{{dom_agents_apps}}** | `LangChain`、`LangGraph`、`AutoGen`、`CrewAI`、`LlamaIndex`、`Open WebUI` |
| 4 | `dl-frameworks` | 深度学习框架与训练 · Deep Learning Frameworks & Training | {{dom_dl_frameworks_subs}} | **{{dom_dl_frameworks}}** | `PyTorch`、`TensorFlow`、`JAX`、`Keras`、`MLX`、`DeepSpeed` |
| 5 | `classical-ml` | 经典机器学习与数据科学 · Classical ML & Data Science | {{dom_classical_ml_subs}} | **{{dom_classical_ml}}** | `scikit-learn`、`XGBoost`、`LightGBM`、`CatBoost`、`Prophet`、`Optuna` |
| 6 | `computer-vision` | 计算机视觉 · Computer Vision | {{dom_computer_vision_subs}} | **{{dom_computer_vision}}** | `Ultralytics YOLO`、`Detectron2`、`Segment Anything`、`timm`、`OpenCV`、`PaddleOCR` |
| 7 | `generative-media` | 图像与视频生成 · Generative Image & Video | {{dom_generative_media_subs}} | **{{dom_generative_media}}** | `Diffusers`、`ComfyUI`、`Stable Diffusion WebUI`、`FLUX`、`ControlNet` |
| 8 | `speech-audio` | 语音与音频 · Speech & Audio | {{dom_speech_audio_subs}} | **{{dom_speech_audio}}** | `Whisper`、`faster-whisper`、`whisper.cpp`、`ESPnet`、`Coqui TTS`、`ChatTTS` |
| 9 | `nlp` | 自然语言处理 · Natural Language Processing | {{dom_nlp_subs}} | **{{dom_nlp}}** | `spaCy`、`tokenizers`、`SentencePiece`、`NLTK`、`HanLP`、`fairseq` |
| 10 | `rl-robotics` | 强化学习与机器人 · Reinforcement Learning & Robotics | {{dom_rl_robotics_subs}} | **{{dom_rl_robotics}}** | `Gymnasium`、`Stable-Baselines3`、`CleanRL`、`MuJoCo`、`LeRobot`、`OpenVLA` |
| 11 | `mlops-data` | MLOps 与 AI 基础设施 · MLOps & AI Infrastructure | {{dom_mlops_data_subs}} | **{{dom_mlops_data}}** | `MLflow`、`Ray`、`Weights & Biases`、`Faiss`、`BentoML`、`Gradio` |
| 12 | `evaluation-safety` | 评测、可解释性与安全 · Evaluation, Interpretability & Safety | {{dom_evaluation_safety_subs}} | **{{dom_evaluation_safety}}** | `lm-evaluation-harness`、`OpenCompass`、`HELM`、`SHAP`、`Captum`、`promptfoo` |
| 13 | `datasets-data` | 数据集与数据工程 · Datasets & Data Engineering | {{dom_datasets_data_subs}} | **{{dom_datasets_data}}** | `datasets`、`datatrove`、`Dolma`、`RedPajama`、`distilabel`、`Crawl4AI` |
| 14 | `graph-science-ml` | 图机器学习与科学智能 · Graph ML & AI for Science | {{dom_graph_science_ml_subs}} | **{{dom_graph_science_ml}}** | `PyG`、`DGL`、`OGB`、`AlphaFold`、`GraphCast`、`DeepXDE` |
| 15 | `general-education` | 通用工具、学习资源与论文代码 · General, Learning & Paper Code | {{dom_general_education_subs}} | **{{dom_general_education}}** | `nanoGPT`、`d2l`、`LLMs-from-scratch`、`micrograd`、课程、awesome 清单 |

<!-- /oci:sort-rows -->

---

## 数理模型与核心算法

> **完整方法论**：[**`docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md`**](docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md)（[English](docs/METHODOLOGY_AND_ARCHITECTURE.md)）推导了全部排序公式、垃圾陷阱守卫、去重规则与前端检索复杂度上界，并由 [`scripts/verify_methodology.py`](scripts/verify_methodology.py) 的 **20 项自动核验**支撑。

<div align="center">
<img src="docs/assets/analytics-math-panels.zh.svg" width="920" alt="GitHub 星标集中度（基尼系数 {{gini}}）、来源数量、影响力与活跃度得分。前 1% 的 GitHub 仓库占全部星标的 {{top1_pct}}%。">
</div>

### 1. 归一化综合质量评分（`compute_quality_and_flags`）

{{platforms_n}} 个平台的热度信号各不相同（星标、点赞、投票、拉取与下载），统一映射到有界评分 $`Q(r) \in [1.0, 100.0]`$，由以下几项组成：

- 按平台校准的影响力 $`I_p`$
- 随时间指数衰减的维护活跃度 $`R(\Delta t)`$
- 工程规范度 $`H_{\mathrm{hyg}} \in [0, 20]`$
- 来源可信度 $`P_{\mathrm{prov}} \in [0, 13]`$
- 已归档仓库固定扣 `18` 分

```math
Q(r) = \operatorname{clip}_{[1,100]}\!\Bigl(I_p(s, d) + 22\,e^{-\Delta t/270} + H_{\mathrm{hyg}}(r) + \min\!\bigl(13, \tfrac{1}{10}S_{\mathrm{rel}}\bigr) - 18\,\mathbf{1}_{\mathrm{arch}}\Bigr).
```

GitHub 影响力在 $`s^{\star} = 10^{45/11.5} - 1 \approx 8{,}184.47`$ 星处饱和，$`I_{\mathrm{GH}}(s) = \min(45,\, 11.5\log_{10}(s+1))`$；活跃度每 $`t_{1/2} = 270\ln 2 \approx 187.15`$ 天减半。

### 2. 星标集中度（基尼系数 $`G`$）与小众宝藏识别

把全部 $`N = {{gh_tex}}`$ 个 GitHub 人工智能仓库按星标排序，基尼系数显示出极强的偏斜：

```math
G = \frac{\sum_{i=1}^{N}(2i - N - 1)\,s_{(i)}}{N\sum_{i=1}^{N} s_{(i)}} = {{gini}} \qquad (\text{top }1\% = {{top1_pct}}\%\text{ of stars},\;\; s < 150\text{ accounts for }{{lt150_pct}}\%).
```

只按星标排序会埋没专业研究代码。OpenAIIndex 用下面的规则找出 **{{niche}} 个活跃小众宝藏**（占全库 `{{niche_pct}}%`）：

```math
\mathrm{IsNicheGem}(r) \iff \neg\mathrm{archived} \;\land\; 10 \le s < 150 \;\land\; (\Delta t \le 270 \lor \mathrm{has\_release}) \;\land\; S_{\mathrm{rel}} \ge 45.
```

### 3. 通道重叠（捕获-再捕获）

每条记录带有 {{sources_n}} 位来源掩码 $`\sigma_i`$：

- **{{ch1}} 条（`{{ch1_pct}}%`）** 只被一个通道发现（$`\operatorname{popcount}(\sigma_i)=1`$）。
- **{{ch_multi}} 条（`{{ch_multi_pct}}%`）** 被 2 至 {{ch_max}} 个独立通道交叉确认：2 个通道 `{{ch2}}` 条、3 个通道 `{{ch3}}` 条、4 个及以上 `{{ch4p}}` 条。

---

## 系统架构与每周自动同步

<div align="center">
<img src="docs/assets/architecture-pipeline.zh.svg" width="920" alt="每周数据流：{{platforms_n}} 个平台的数据经去重、分类与校验，生成目录、元数据、中文简介与更新日志。">
</div>

| 路径 | 作用与内容 |
|---|---|
| [`scripts/taxonomy.py`](scripts/taxonomy.py) | {{domains_n}} 大领域、{{subs_n}} 个子方向、10 个平台、{{sources_n}} 条来源、垃圾陷阱守卫、可信 AI 组织与质量评分 |
| [`scripts/crawl_github_ai.py`](scripts/crawl_github_ai.py) | GitHub 爬虫：带星标门槛、按创建日期分片的话题检索、README 查询、组织、awesome 清单、JOSS、arXiv 与 Hugging Face Papers 代码链接、crates/npm，以及外部爬虫发现的链接 |
| [`scripts/crawl_science_ai.py`](scripts/crawl_science_ai.py) · [`crawl_forges_pkgs.py`](scripts/crawl_forges_pkgs.py) · [`crawl_ecosystems_ext.py`](scripts/crawl_ecosystems_ext.py) | Hugging Face 模型、数据集与 Spaces、Ollama、Kaggle、Zenodo、RSD；GitLab、Codeberg、SourceForge、PyPI；conda-forge 与 ecosyste.ms 关键词索引（PyPI、npm、crates.io、CRAN、Julia） |
| [`scripts/merge_all_platforms.py`](scripts/merge_all_platforms.py) · [`normalizers.py`](scripts/normalizers.py) | 跨平台仓库名/DOI/主页去重、单账号收录上限、SPDX/语言/URL 规范化，生成 {{fields_n}} 列 JSON |
| [`scripts/star_farms.py`](scripts/star_farms.py) · [`package_metrics.py`](scripts/package_metrics.py) · [`verify_installs.py`](scripts/verify_installs.py) | 刷星农场检测、软件包星数与安装命令的归属判断，以及 [`official_installs.json`](data/official_installs.json) 与 PyPI、npm 的核对 |
| [`mcp/`](mcp/) · [`scripts/build_static.mjs`](scripts/build_static.mjs) | MCP 服务器与命令行；每次构建后向 `dist/` 写入目录分片、JSON API、Atom 订阅与 `llms.txt` |
| [`scripts/verify_catalog.py`](scripts/verify_catalog.py) · [`verify_methodology.py`](scripts/verify_methodology.py) | 结构、规范度与基准门禁，以及 20 项数学、守恒与实证核验 |
| [`scripts/gen_visuals.py`](scripts/gen_visuals.py) · [`render_docs.py`](scripts/render_docs.py) · [`check_math.mjs`](scripts/check_math.mjs) | 确定性中英文 SVG 图（`docs/assets/`）、从模板渲染 README、MathJax 与链接检查 |
| [`data/`](data/) · [`public/data/`](public/data/) | {{seeds_gh_n}} 个 GitHub 种子、{{seeds_ngh_n}} 个非 GitHub 种子、{{topics_n}} 个 AI 话题、`repos.json`（`{{repos_mb}} MB`）、`meta.json`、`desc_zh.json`（`{{desc_zh_n}}` 条人工中文简介） |
| [`src/`](src/) | React 19 + TypeScript + Tailwind v4 网页图谱（洞察视图、洛伦兹曲线与许可证分析、结构化与中英同义词检索）；WebGL2 玻璃控件来自 [Liquid Glass UI](https://github.com/bilalgursen/liquid-glass)（MIT，见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)） |
| [`.github/workflows/`](.github/workflows/) | [`ci.yml`](.github/workflows/ci.yml)（Python、MathJax、SVG 与 Vite 校验）和 [`weekly-sync.yml`](.github/workflows/weekly-sync.yml)（每周一 `03:00 UTC` 同步并部署 Pages，每个爬虫有时间上限） |

---

## 快速开始与编程调用

### 本地运行网页图谱

```bash
git clone https://github.com/FelixJiashengFu/open-ai-index.git
cd open-ai-index
npm ci
npm run dev      # 本地 Vite 开发服务器
npm run build    # 生产构建 -> dist/
```

### 完整多平台爬取（需 `gh auth login` 或 `GITHUB_TOKEN`）

```bash
python3 -u scripts/crawl_science_ai.py --mode full        # Hugging Face、Ollama、Kaggle、Zenodo ...
python3 -u scripts/crawl_forges_pkgs.py --mode full       # GitLab、Codeberg、SourceForge、PyPI
python3 -u scripts/crawl_ecosystems_ext.py --mode full    # conda-forge、ecosyste.ms（PyPI、npm、crates、CRAN、Julia）
python3 -u scripts/crawl_github_ai.py --mode full         # GitHub 各通道 + 外部链接
python3 -u scripts/merge_all_platforms.py --mode full --reclassify
python3 scripts/verify_catalog.py && python3 scripts/verify_methodology.py
python3 scripts/gen_visuals.py && python3 scripts/render_docs.py
```

可选环境变量：`HF_TOKEN` 提高 Hugging Face 速率上限；`ZENODO_TOKEN` 提高 Zenodo 每页条数；`CRAWLER_USER_AGENT` 覆盖默认的通用爬虫 UA。

### 在 Claude Code、Codex 或终端里查询

```bash
claude mcp add open-ai-index -- node "$PWD/mcp/server.mjs"      # 或：codex mcp add ...

node mcp/cli.mjs search "向量数据库 stars:>5000" --limit 5 --zh
node mcp/cli.mjs fits 8                                         # 8 GB 内存在 Q4 下能跑的模型
node mcp/cli.mjs alternatives qdrant/qdrant
curl -s https://felixjiashengfu.github.io/open-ai-index/api/v1/subfields/vector-databases.json
```

### 修改分类规则后重新标注现有目录

```bash
python3 scripts/merge_all_platforms.py --mode refresh           # 不联网，保留同步日期
```

### 用 Python 直接读取 `public/data/repos.json`

```python
import json

meta = json.load(open("public/data/meta.json", encoding="utf-8"))
raw = json.load(open("public/data/repos.json", encoding="utf-8"))
fields = raw["fields"]  # {{fields_n}} 个紧凑列

agent_bit = 1 << next(i for i, d in enumerate(meta["domains"]) if d["id"] == "agents-apps")
agents = sorted(
    (dict(zip(fields, row)) for row in raw["rows"] if row[10] & agent_bit),
    key=lambda r: -r["quality"],
)
print(f"智能体与大模型应用 {len(agents)} 个；第一名：{agents[0]['fullName']}（Q={agents[0]['quality']}）")
```

---

## 自动化校验、CI 与开源协议

```bash
# 1. Python 分类、垃圾陷阱、连接器、去重与种子单元测试
python3 -m unittest discover -s scripts/tests -v

# 2. 目录完整性与跨平台基准门禁
python3 scripts/verify_catalog.py

# 3. 20 项数学、守恒、基尼系数与种子召回核验
python3 scripts/verify_methodology.py

# 3b. 本 README 中的所有数字都由 docs/templates/*.tpl + public/data 渲染
python3 scripts/render_docs.py --check

# 4. 确定性 SVG 生成与 MathJax/链接检查
python3 scripts/gen_visuals.py
(cd scripts && npm ci) && node scripts/check_math.mjs README.md README.zh-CN.md docs/METHODOLOGY_AND_ARCHITECTURE.md docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md

# 5. TypeScript 构建与前端检索延迟基准（单次查询 < 60 ms）
npm run build && node scripts/verify_frontend.mjs

# 6. MCP 服务器与命令行端到端检查
node scripts/verify_mcp.mjs
```

* **开源协议**：[MIT License](LICENSE)。目录条目链接到各上游项目，上游项目、模型与数据集保留各自的许可证。
* **作者**：**Fe**（[@FelixJiashengFu](https://github.com/FelixJiashengFu)）· 姊妹项目 [OpenChemIndex](https://github.com/FelixJiashengFu/open-chem-index) · [OpenPhysIndex](https://github.com/FelixJiashengFu/open-phys-index)。
