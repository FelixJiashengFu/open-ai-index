# 方法论、数理基础与系统架构

[English](METHODOLOGY_AND_ARCHITECTURE.md) · **简体中文** · [← 返回 README](../README.zh-CN.md)

OpenAIIndex 是一个确定性的开源人工智能软件、模型与数据集发现、去重与检索系统，覆盖 **10 个托管平台**、**{{sources_n}} 条发现通道**、**{{domains_n}} 大人工智能领域**与 **{{subs_n}} 个子方向**。人工智能领域体量极大、噪声极多，所以目录是有意设上限、按质量排序的：星标与下载量门槛、垃圾信息陷阱、单个账号刷屏上限和各平台数量上限共同决定哪些记录能进来。排序不依赖 GitHub 原始星标数，也不依赖单一话题检索。[`public/data/repos.json`](../public/data/repos.json) 中的每条记录都通过了 [`scripts/`](../scripts/) 与 [`src/`](../src/) 实现的统计、位掩码与去重不变量。

下文所有公式、阈值与实测数据都由 [`scripts/verify_methodology.py`](../scripts/verify_methodology.py) 的 **20 项自动核验**检查；[`scripts/check_math.mjs`](../scripts/check_math.mjs) 用 MathJax 解析每一个数学表达式。

---

## 目录

1. [发现拓扑与 {{sources_n}} 通道捕获-再捕获](#1-发现拓扑与-{{sources_n}}-通道捕获-再捕获)
2. [抗垃圾信息与同名词的相关度评分（`score_ai_relevance`）](#2-抗垃圾信息与同名词的相关度评分score_ai_relevance)
3. [多标签位掩码分类、香农熵与领域交叉（`classify_repo`）](#3-多标签位掩码分类香农熵与领域交叉classify_repo)
4. [归一化质量评分、对数饱和与指数衰减（`compute_quality_and_flags`）](#4-归一化质量评分对数饱和与指数衰减compute_quality_and_flags)
5. [星标长尾集中度（洛伦兹曲线、基尼系数）与小众宝藏](#5-星标长尾集中度洛伦兹曲线基尼系数与小众宝藏)
6. [规范身份、跨平台去重与刷屏上限（`merge_all_platforms`）](#6-规范身份跨平台去重与刷屏上限merge_all_platforms)
7. [列式位掩码编码与前端检索（`loadCatalog.ts`、`searchEngine.ts`）](#7-列式位掩码编码与前端检索loadcatalogtssearchenginets)
8. [容错的每周自动化与「理论 ↔ 代码 ↔ 核验」对照表](#8-容错的每周自动化与理论--代码--核验对照表)

---

## 1. 发现拓扑与 {{sources_n}} 通道捕获-再捕获

开源人工智能成果发布在多类地方：

- GitHub：通过严格的人工智能话题标签、README 挖掘、可信人工智能组织、精选 awesome 列表、JOSS，以及 arXiv 论文和 Hugging Face Papers 里的代码链接找到（`github`）
- Hugging Face Hub：模型（`huggingface`）、数据集（`hf-datasets`）与 Spaces 演示应用（`hf-spaces`）
- 其他模型库：Ollama 模型库与 Kaggle Models（`model-hubs`）
- Python 软件包仓库：PyPI 与 conda-forge（`pypi`）
- 其他语言的软件包仓库：npm、crates.io、CRAN 与 Julia（`packages`）
- 其他代码平台：GitLab、Codeberg 与 SourceForge（`gitlab`）
- 存档与研究软件目录：Zenodo 与 Research Software Directory（`zenodo`）
- 经典工具的官网与独立发布（`academic-web`）

每条已核验记录 $`r_i \in \mathcal{C}`$ 都带有 {{sources_n}} 位来源掩码 $`\sigma_i \in [1, 2^{ {{sources_n}} }-1]`$，各位记录哪些发现通道 $`s \in \mathcal{S}`$（`len(SOURCES) == {{sources_n}}`）找到了它：

```math
\sigma_i = \sum_{k=0}^{|\mathcal{S}|-1} \mathbf{1}_{\{s_k \text{ recalled } r_i\}}\,2^k,
\qquad
c_i = \operatorname{popcount}(\sigma_i) \ge 1.
```

当前目录共有 **{{total}}** 条已核验记录：GitHub 上 **{{gh}}** 条，GitHub 之外 **{{non_gh}}** 条。捕获-再捕获重数 $`c_i`$ 衡量各通道的互补程度：

- **{{ch1}} 条记录（`{{ch1_pct}}%`）** 只被单一通道发现（$`c_i = 1`$），少了这个通道就会漏掉。例如 Hugging Face 上的模型权重、Ollama 的模型标签、CRAN 包，以及只在论文里被链接的仓库。
- **{{ch_multi}} 条记录（`{{ch_multi_pct}}%`）** 被两个或更多通道确认：$`c_i=2`$ 的 {{ch2}} 条，$`c_i=3`$ 的 {{ch3}} 条，$`c_i \ge 4`$ 的 {{ch4p}} 条。

外部爬虫找到的 GitHub 链接还会回流给 GitHub 爬虫。因此被 PyPI 页面、Hugging Face 模型卡或 Zenodo 记录链接的 GitHub 仓库，会在其规范卡片上保留这些来源位。

每个爬虫都在各自的时间预算内运行，一个慢的软件包仓库拖不垮每周同步。

---

## 2. 抗垃圾信息与同名词的相关度评分（`score_ai_relevance`）

人工智能词汇随处可见，对索引来说大多是噪声：

- 同名词：`LoRa` 无线电固件、`GPT` 分区表、命令行 `prompt` 主题、电力电子里的 `transformer`、监控用的 `agent` 守护进程
- 只是顺带提到人工智能的通用开发工具（`facebook/react`、`microsoft/vscode`、`kubernetes/kubernetes`）
- 垃圾信息与滥用：加密货币信号机器人、SEO 农场、NSFW 生成器、“免费 GPT 密钥”列表
- 空的课程作业、零星标的复刻和教程堆砌
- Hugging Face Hub 上的重复量化副本、测试夹具与自动生成的检查点

[`score_ai_relevance`](../scripts/taxonomy.py) 按以下顺序判断：

1. **硬屏蔽与垃圾信息陷阱。** 被硬屏蔽的仓库记 `-100` 分。命中强垃圾信息陷阱的记录无论来自哪个通道都以 `-60` 分拒收，只有人工精选的种子例外。
2. **种子与复刻。** 精选种子直接以 `120` 分收录；复刻以 `-50` 分拒收。
3. **同名词守卫。** 不在人工智能原生平台上的记录若命中陷阱词，以 `-40` 分拒收，除非至少有两个不同的强人工智能术语或两个严格人工智能话题与之抵消。
4. **证据求和。** 其余证据相加：

```math
\begin{aligned}
S_{\mathrm{rel}}(r) ={}& 35\,\mathbf{1}_{\mathrm{AI\ org}} + 15\,\mathbf{1}_{\mathrm{org}} + 15\,\mathbf{1}_{\mathrm{JOSS}} + 15\,\mathbf{1}_{\mathrm{awesome}} + 10\,\mathbf{1}_{\mathrm{readme}} + 20\,\mathbf{1}_{\mathrm{paper}} \\
& + 40\,\mathbf{1}_{\mathrm{AI\ platform}} + 10\,\mathbf{1}_{\mathrm{registry}} + 10\,\mathbf{1}_{\mathrm{forge/archive}} \\
& + \min\bigl(60,\, 20\,\lvert T \cap T_{\mathrm{strict}}\rvert\bigr) + \min\bigl(45,\, 13\,\lvert U_{\mathrm{AI}}\rvert\bigr).
\end{aligned}
```

其中 paper 指 arXiv 或 Hugging Face Papers 中的代码链接，$`T_{\mathrm{strict}}`$ 是严格人工智能话题集合，$`U_{\mathrm{AI}}`$ 是名称、描述、话题与 README 中出现的不同强人工智能术语集合。只有一个含义模糊的话题时加 `5` 分。

5. **门槛。** 只有 $`S_{\mathrm{rel}} \ge 25`$ 且带有明确人工智能证据（术语、严格话题、人工智能原生平台或干净的可信人工智能组织）的记录才会收录。在 GitHub 上，未经精选的仓库还需至少 `50` 颗星（有论文链接时 `5` 颗，经人工智能组织找到时 `10` 颗，在 awesome 列表中时 `20` 颗）；种子、JOSS 论文和可信人工智能组织的干净仓库不受限。这些门槛按第一次完整抓取校准：门槛为 `10` 时会收进约 115,000 个 GitHub 仓库。不足 `50` 星的作业型仓库会被拒收；`2,000` 星及以上、却只是通用开发工具、强人工智能术语少于两个且没有严格人工智能话题的仓库，按 `weak_ai_evidence` 拒收。

`FORBIDDEN_TRAPS` 中的每个仓库都必须不在目录中，包括 `torvalds/linux`、`facebook/react`、`microsoft/vscode`、`electron/electron`、`sindresorhus/awesome`、`home-assistant/core`、`spf13/cobra` 与 `kubernetes/kubernetes`。单元测试（[`test_taxonomy.py`](../scripts/tests/test_taxonomy.py)）与目录门禁（[`verify_catalog.py`](../scripts/verify_catalog.py)，以及 [`verify_methodology.py`](../scripts/verify_methodology.py) 第 14 项）共同保证这一点。

### 2.1 刷星农场（[`star_farms.py`](../scripts/star_farms.py)）

星标门槛挡得住空仓库，却挡不住这种做法：同一份产品页面上传到几百个账号，每一份的星数都几乎相同。关键词名单只能防住上一次活动，因此检测器寻找这类活动必然留下的形状：

1. 共享同一描述模板（忽略数字与价格后的前 48 个字母），或共享至少六个常见话题且话题集合完全相同的仓库，归为一簇 $`C`$。
2. 一个簇若规模大、账号分散，星数又整齐得不合常理，就判为农场：

```math
\lvert C \rvert \ge 12, \qquad \lvert \mathrm{owners}(C) \rvert \ge 8, \qquad \frac{q_{0.75}(s_C)}{\max\bigl(1,\, q_{0.25}(s_C)\bigr)} \le 1.6 .
```

3. 某个话题若有至少 75% 的使用来自农场仓库，就成为该活动的标记。同一时期带有两个标记的仓库并入该农场，拥有十个以上带标记仓库的账号也一并并入，反复执行直到不再增加。

自然形成的相似仓库不会误伤：同一宿主应用的插件也共享话题、集中出现，但星数跨越几个数量级。人工种子、可信 AI 组织，以及比活动早 60 天以上创建的仓库都豁免，所以厂商早年的正牌 SDK 不会被自家营销拖下水。被移除的仓库名保存在 [`star_farms.json`](../data/state/star_farms.json)（目前 {{farm_repos_n}} 个）。这一判断针对的是整个群组，不能证明任何单个账号有问题；把仓库名加入同一文件的 `allow` 即可永久放行。


---

## 3. 多标签位掩码分类、香农熵与领域交叉（`classify_repo`）

人工智能项目经常跨领域。例如 `huggingface/transformers` 同时属于 `llm-foundation` 与 `nlp`，`facebookresearch/segment-anything` 同时属于 `computer-vision` 与 `generative-media`。OpenAIIndex 用 {{domains_n}} 位掩码 $`m_i^{\mathrm{dom}}`$ 加一个主领域索引 $`d_i^{\star}`$ 记录领域归属，二者满足成员不变量：

```math
m_i^{\mathrm{dom}} = \sum_{d \in D_i} 2^d \neq 0,
\qquad
\bigl(m_i^{\mathrm{dom}} \mathbin{\&} 2^{d_i^\star}\bigr) \neq 0.
```

在全部 **{{total}}** 条记录与 **{{subs_n}} 个子方向**上，领域归属总数为 $`\sum_{d} N_d = {{dom_assign_tex}}`$，即**平均每条记录 {{avg_doms}} 个领域**。记领域占比 $`p_d = N_d / \sum_{k} N_k`$，香农熵为：

```math
H(D) = -\sum_{d} p_d \log_2 p_d = {{entropy}}\text{ bits}
\qquad
\left(\frac{H(D)}{\log_2 {{domains_n}}} = {{entropy_pct}}\%\text{ of maximum uniformity}\right).
```

归一化熵达到 $`{{entropy_pct}}\%`$，说明覆盖在各领域间是均衡的：从大模型、推理与智能体，到深度学习框架、经典机器学习、视觉、生成式媒体、语音、自然语言处理、强化学习与机器人、MLOps、评测与安全、数据集、图学习与科学智能，再到学习资源与论文代码。

### 3.1 证据、提及与文件格式

[`classify_repo`](../scripts/taxonomy.py) 按子方向累加分数：关键词恰为话题得 `5` 分，出现在名称中得 `4` 分，出现在描述中得 `3` 分。三条规则避免把顺带一提变成标签：

- **用了它，不等于是它。** 框架、模型家族与厂商（`pytorch`、`llama`、`openai` 等）只有出现在名称中才得满分。作为话题或出现在描述里合计最多 `1.9` 分，低于标签所需的 `2.0` 分。
- **标签要站得住。** 子方向须达到 `2.0` 分，且不低于最高子方向的 30%。只有找不到更具体的归属时才使用“通用 AI 工具”。
- **文件格式不是任务。** Hugging Face 模型以 pipeline 标签为准，忽略 `safetensors`、`transformers`、`text-generation-inference` 等标签；只有模型名自己写明时才计入量化或 ONNX。数据集按任务标签与内容词分为语料、指令数据、多模态数据、评测基准、NLP 任务、机器人与智能体轨迹和领域数据。

`python3 scripts/merge_all_platforms.py --mode refresh` 可在不联网的情况下把新规则应用到现有目录。数据行保存的是子方向位置，加载时按 ID 重新映射，因此新增子方向不会让已有标签错位。


---

## 4. 归一化质量评分、对数饱和与指数衰减（`compute_quality_and_flags`）

Hugging Face 上的模型权重、Ollama 的模型标签、PyPI 包、Zenodo 存档与 GitHub 上的旗舰库，收集到的热度信号差别很大。[`compute_quality_and_flags`](../scripts/taxonomy.py) 把它们统一映射到有界分数 $`Q(r) \in [1.0, 100.0]`$：

```math
Q(r) = \operatorname{clip}_{[1,100]}\!\Bigl(I_p(s, d) + R(\Delta t) + H_{\mathrm{hyg}}(r) + P_{\mathrm{prov}}(r) - 18\,\mathbf{1}_{\mathrm{archived}}\Bigr).
```

### 4.1 按平台压缩的影响力 $`I_p(s, d) \in [0, 45]`$

对星标数为 $`s \ge 0`$ 的 GitHub 仓库，影响力按对数增长，并在 $`45.0`$ 分处饱和：

```math
I_{\mathrm{GH}}(s) = \min\!\bigl(45.0,\; 11.5\log_{10}(s + 1)\bigr),
\qquad
s^{\star} = 10^{45/11.5} - 1 \approx 8{,}184.47\text{ stars}.
```

超过饱和点 $`s^{\star} \approx 8{,}184`$ 星后，更多星标不再增加影响力。人工智能仓库涨星远快于其他领域，所以拐点比兄弟索引高；但即便如此，$`500\text{–}8{,}000`$ 星的库仍能与 $`80{,}000`$ 星的爆款演示同台竞争。其他平台把点赞或星标与对数下载量或拉取量结合：

- Hugging Face 模型、数据集与 Spaces：$`\max\bigl(13\log_{10}(\ell+1),\; 6.5\log_{10}(d+1)\bigr)`$，同时有点赞和下载量时再加 `3` 分，上限 `45`
- Ollama 与 Kaggle：形式相同，斜率为 `13` 与 `6`，种子保底 `18` 分
- PyPI、conda-forge 与其他语言软件包仓库：斜率 `11.5` 与 `6`，种子保底 `26` 分，其余保底 `12` 分
- GitLab、Codeberg 与 SourceForge：斜率 `14` 与 `7`，种子保底 `26` 分
- Zenodo 与官网：斜率 `13` 与 `7`，种子保底 `28` 分，官网 `20` 分，其余 `14` 分

### 4.2 指数时效衰减 $`R(\Delta t) \in [0, 22]`$

维护得分随 $`\Delta t \ge 0`$（距上次提交、发布或模型更新的天数）平滑衰减。人工智能迭代很快，衰减常数取 270 天：

```math
R(\Delta t) = 22.0 \exp\!\left(-\frac{\Delta t}{270}\right),
\qquad
t_{1/2} = 270\ln 2 \approx 187.15\text{ days},
\qquad
R(270) = \frac{22}{e} \approx 8.093.
```

GitHub 之外日期未知的记录，若是种子或官网则固定得 `10` 分，否则得 `6` 分。

### 4.3 规范度、来源与归档惩罚

- **规范度 $`H_{\mathrm{hyg}} \in [0, 20]`$**：有版本标签（`release_tag`）得 `8` 分，有明确的 SPDX 许可证得 `6` 分，描述不少于 15 个字符得 `6` 分。
- **来源 $`P_{\mathrm{prov}} \in [0, 13]`$**：$`\min(13.0, S_{\mathrm{rel}} / 10.0)`$。
- **归档惩罚**：`is_archived` 为真时扣 `18.0` 分。第 4 项核验检查这个精确值。

全部 {{total}} 条记录的质量分落在 $`[{{q_min}}, {{q_max}}]`$ 之间，中位数 **{{q_median}}**，均值 **{{q_mean}}**。

---

## 5. 星标长尾集中度（洛伦兹曲线、基尼系数）与小众宝藏

把 GitHub 仓库按星标非降序排列，$`s_{(1)} \le s_{(2)} \le \dots \le s_{(N)}`$，$`N = {{gh_tex}}`$。基尼系数为：

```math
G = \frac{\sum_{i=1}^{N} (2i - N - 1)\,s_{(i)}}{N \sum_{i=1}^{N} s_{(i)}} = {{gini}}.
```

分布极度偏斜（$`G = {{gini}}`$）：**前 1% 的仓库占有 {{top1_pct}}% 的星标**，而 **{{lt150_pct}}% 的 GitHub 人工智能仓库不足 150 星**。所以 OpenAIIndex 设有**小众宝藏**检测（`flags & 4`）：

```math
\begin{aligned}
\mathrm{IsNicheGem}(r) \iff\; & \neg \mathrm{archived} \;\land\; 10 \le s < 150 \;\land\; \bigl(\Delta t \le 270 \lor \mathrm{has\_release}\bigr) \\
& \land\; \mathrm{has\_description} \;\land\; \bigl(S_{\mathrm{rel}} \ge 45 \lor \mathrm{curated\ signal}\bigr).
\end{aligned}
```

精选信号指种子、JOSS 论文、可信人工智能组织成员身份，或来自 arXiv、Hugging Face Papers 的代码链接。10 星的下限把空的实验仓库挡在外面；只靠宽泛检索找到的仓库大多要 50 星才能入库，所以它们的小众窗口是 $`50 \le s < 150`$。对 GitHub 之外的记录，规则是点赞或星标 $`5 \le s < 150`$、下载量 $`d < 50{,}000`$、活跃窗口 $`\Delta t \le 365`$ 天（有发布、是种子或是 Zenodo 存档也算活跃），并且 $`S_{\mathrm{rel}} \ge 45`$ 或是种子。当前目录中有 **{{niche}} 条记录（`{{niche_pct}}%`）**属于活跃的小众宝藏。

---

## 6. 规范身份、跨平台去重与刷屏上限（`merge_all_platforms`）

[`merge_all_platforms.py`](../scripts/merge_all_platforms.py) 合并各爬虫结果与种子，不产生重复卡片。它使用两层身份：

1. **GitHub slug。** [`extract_github_slug`](../scripts/normalizers.py) 把任意 GitHub 链接（`https://www.github.com/huggingface/peft.git`、`/releases/...`）映射为小写的 `owner/repo` 键，并忽略不是仓库的路径（`topics`、`orgs`、`marketplace`）。PyPI、conda-forge、npm、crates.io、CRAN、Hugging Face 或 Zenodo 记录指向已有 slug 时，会并入该 GitHub 记录，其通道位（`src_mask`）、安装命令（`prefer_install_cmd`，例如 `pip install peft`）、主页与论文位（`flags & 8`）一并保留。
2. **DOI、URL 与主页。** 其他记录还按以下键去重：
   - 规范化 DOI（[`extract_doi`](../scripts/normalizers.py)）
   - 规范 URL（`https://host/path`）
   - 具体的项目主页
   - `(platform, id)` 对

   [`normalizers.py`](../scripts/normalizers.py) 还规范化 SPDX 许可证（不区分大小写）、语言别名与 URL。因此全部 $`{{total_tex}}`$ 条记录中**没有重复的 `full_name` 键**（第 15 项核验）。

三道上限防止任何单一来源刷屏，也防止整个目录无限增长：

- **账号刷屏上限。** 不是可信人工智能组织的账号，最多保留 `20` 个不足 `5` 星的仓库；种子不受限。这样一个账号就无法用几百个近乎空的实验仓库塞满索引。
- **模型库上限。** Hugging Face 爬虫按 $`2\log_{10}(\ell+1) + \log_{10}(d+1)`$（点赞 $`\ell`$、下载量 $`d`$）给候选排序，最多保留 `14,000` 个模型、`5,000` 个数据集与 `2,000` 个 Spaces。点赞不足 `10` 且下载量不足 `5,000` 的模型、点赞不足 `5` 且下载量不足 `2,000` 的数据集、点赞不足 `30` 的 Spaces，以及重复量化镜像、测试夹具和 NSFW 标签，会先被剔除。
- **目录体积预算。** 浏览器一次请求下载整个 `repos.json`，所以合并后的目录保持在约 `29 MB`（硬性校验在原始大小超过 `32 MB` 或 gzip 后超过 `12 MB` 时失败）。当全部行的估计大小 $`\sum_j b_j`$ 超出预算时，按质量分 $`Q`$ 从低到高（同分时星标少的先去）依次去掉 GitHub 仓库，直到符合预算。非 GitHub 记录已按平台设了上限，精选仓库（种子列表或 JOSS）和星标不少于 `1,000` 的仓库也从不被去掉；星标保护是为了留住 `openai/gpt-2` 这类时效分已经衰减的里程碑项目。在 2026-12-18 的完整抓取中，这一步把质量分最低的 GitHub 长尾去掉后，目录从 112,736 条降到 81,878 条。被去掉的仓库仍保留在星标历史里，所以之后重新越过门槛时不会被标成新发现。

**这些数字是谁的？** 软件包索引会把包所链接仓库的星数当作包的星数，而任何人都可以链接到 `huggingface/transformers`。[`package_metrics.py`](../scripts/package_metrics.py) 因此执行四条规则：

- 只有包名与仓库名对应时，包才保留仓库星数；否则星数记 `0`，影响力由下载量决定。
- 若包与某个 GitHub 条目同名且星数相差不超过 20%，说明它就是改名后的同一项目，并入该条目。
- 只有当包按名称、npm scope 或少量已知例外确属该仓库时，GitHub 条目才显示安装命令。{{installs_n}} 条旗舰命令来自 [`official_installs.json`](../data/official_installs.json)，[`verify_installs.py`](../scripts/verify_installs.py) 已核对包自身的 PyPI 或 npm 页面确实指回该仓库。
- 占名空包、已退役的包，以及批量转传他人 MCP 服务器的包不予收录。


---

## 7. 列式位掩码编码与前端检索（`loadCatalog.ts`、`searchEngine.ts`）

浏览器无需后端即可瞬时筛选全部 {{total}} 条记录。`public/data/repos.json` 把每条记录压成一个 **{{fields_n}} 元组**：语言（`langIdx`）、许可证（`licIdx`）与平台（`platformIdx`）用字典编码，`flags`、`domMask` 与 `srcMask` 是整数位掩码。在当前目录上实测：

- 列式 `repos.json` 为 **`{{repos_mb}} MB`**，键值对象 JSON 为 **`{{keyed_mb}} MB`**，压缩比 **{{compression}}×**（**小 {{savings_pct}}%**，gzip 传输约 `{{repos_gz_mb}} MB`）。
- 前端加载（[`hydrateCatalog`](../src/data/loadCatalog.ts)）会：
  - 一次性把字符串转成小写
  - 把每条记录自身的文本（名称、描述、话题、精选中文）打包成约 1,024 条一块；含中日韩或其他宽字符的记录单独成块，其余块在 V8 中保持单字节
  - 清洗 URL（`safeHttpUrl`）
  - 缓存掩码展开结果
  - 合并 `public/data/desc_zh.json`（`{{desc_zh_n}}` 条精选中文）
- 查询执行（[`filterAndSortRepos`](../src/data/searchEngine.ts)）解析结构化运算符 `lang:`、`license:`、`platform:`、`domain:`、`stars:>`、`params:`、`mem:`、`-否定` 与 `"精确短语"`，展开中英人工智能同义词组（大模型 ↔ LLM、智能体 ↔ agent、微调 ↔ fine-tuning、检索增强 ↔ RAG……），并做按位 `AND` 判断（`domMask & domBit`、`srcMask & srcBit`）。每个词在一次查询中只编译一次：它与领域、子方向、平台、注册表和语言标签的匹配结果变成位掩码，与记录文本的匹配来自 [`searchIndex.ts`](../src/data/searchIndex.ts) 在加载时一次建好的词索引：变体先按其最稀有的字符二元组在去重词表中找到所含的词，再由这些词的倒排表得到记录；短语先取含其最长单词的记录为候选，再在文本中确认整句。结果与全文子串扫描完全一致，但不必对每条记录调用 `includes`。包含更短变体的变体会被跳过，因为它的命中是子集。[`verify_frontend.mjs`](../scripts/verify_frontend.mjs) 为每个基准查询与领域筛选计时，任一查询达到 60 ms 即构建失败。

### 7.1 渐进加载

每次构建后，[`build_static.mjs`](../scripts/build_static.mjs) 按目录顺序把数据切成分片：先是排名最高的 4,000 条，之后每个文件 10,000 条。第一片到达即可使用。其余分片每次并行下载两个，记录与词索引以约 14 毫秒为一段分批构建，滚动和输入始终流畅。记录编号就是同一顺序中的位置，完整目录替换第一片时编号不变。若清单与 `meta.json` 不一致，页面改为一次加载 `repos.json`。

### 7.2 模型规模与内存

[`modelSize.ts`](../src/data/modelSize.ts) 从模型名（如 `Qwen3-30B-A3B`、`Mixtral-8x7B`）或 Ollama 条目的规格列表读取参数量 $`P`$（单位：十亿）。`mem:<=16gb` 背后的内存估算为

```math
M_{\mathrm{Q4}} = 0.61 \times 1.15 \times P \;\text{GB},
```

其中每十亿参数 $`0.61`$ GB 是 Q4_K_M 文件的典型值，$`1.15`$ 为中等长度的上下文留出余量。这是根据名称作出的估算，不是实测，网站上也如此注明。名称中没有规模的模型不参与规模筛选。


---

## 8. 容错的每周自动化与「理论 ↔ 代码 ↔ 核验」对照表

每周一 `03:00 UTC`，[`.github/workflows/weekly-sync.yml`](../.github/workflows/weekly-sync.yml) 依次执行：

1. 快照 `public/data/{meta,repos}.json`。
2. 运行外部爬虫，每个都有自己的时间预算：
   - [`crawl_science_ai.py`](../scripts/crawl_science_ai.py)：Hugging Face 模型、数据集与 Spaces，Ollama，Kaggle Models，CRAN，Research Software Directory 与 Zenodo
   - [`crawl_forges_pkgs.py`](../scripts/crawl_forges_pkgs.py)：GitLab、Codeberg 与 SourceForge
   - [`crawl_ecosystems_ext.py`](../scripts/crawl_ecosystems_ext.py)：ecosyste.ms 收录的 PyPI、npm、crates.io、Julia 等仓库，以及 conda-forge

   每个连接器独立失败，中断期间保留上一次核验过的快照。
3. 运行 [`crawl_github_ai.py`](../scripts/crawl_github_ai.py)，包括 arXiv 与 Hugging Face Papers 代码链接通道以及外部链接通道。
4. 用 `merge_all_platforms.py` 合并（完整模式下加 `--reclassify`）。若目录将跌破上次规模的 85%，断路器中止本次同步。
5. 强制执行 `verify_catalog.py` 与 `verify_methodology.py`。
6. 重新生成确定性的 SVG 与 README 数字，重建 Vite 应用并部署到 GitHub Pages。

| 概念 / 不变量 | 表达式 / 定义 | 实现 | 自动核验 |
|---|---|---|---|
| 来源位掩码 | $`\sigma_i = \sum_{k} \mathbf{1}_k 2^k`$，$`\operatorname{popcount}(\sigma_i)\ge 1`$ | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) 第 10、18 项 |
| 垃圾信息与同名词守卫 | 硬屏蔽 + 垃圾信息陷阱 + 同名词守卫 + 星标门槛 + 弱证据门槛 | [`taxonomy.py`](../scripts/taxonomy.py) | [`test_taxonomy.py`](../scripts/tests/test_taxonomy.py)、第 14 项 |
| 刷星农场 | $`\lvert C\rvert\ge 12`$、账号数 $`\ge 8`$、$`q_{0.75}/q_{0.25}\le 1.6`$ | [`star_farms.py`](../scripts/star_farms.py) | [`test_star_farms.py`](../scripts/tests/test_star_farms.py) |
| 星数与安装命令的归属 | 包名与仓库名对应 | [`package_metrics.py`](../scripts/package_metrics.py) | [`test_package_metrics.py`](../scripts/tests/test_package_metrics.py) |
| 多标签位掩码 | $`m_i^{\mathrm{dom}} \neq 0`$，$`(m_i^{\mathrm{dom}} \mathbin{\&} 2^{d_i^\star}) \neq 0`$ | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) 第 9、17 项 |
| 影响力饱和 | $`I_{\mathrm{GH}} = \min(45, 11.5\log_{10}(s+1))`$（$`s^\star = 8{,}184`$） | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) 第 1、3 项 |
| 时效半衰期 | $`R(\Delta t) = 22 e^{-\Delta t/270}`$（$`t_{1/2} = 187\text{ d}`$） | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) 第 2、4 项 |
| 星标洛伦兹曲线与基尼系数 | $`G = \frac{\sum (2i-N-1)s_{(i)}}{N\sum s_{(i)}} = {{gini}}`$ | [`InsightsView.tsx`](../src/components/InsightsView.tsx) | [`verify_methodology.py`](../scripts/verify_methodology.py) 第 11、12 项 |
| 分区守恒 | 平台 = 语言 = 许可证 = $`{{total_tex}}`$ | [`merge_all_platforms.py`](../scripts/merge_all_platforms.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) 第 5–7、15 项 |
| 规范去重与上限 | `extract_github_slug` + DOI + 规范 URL/主页；账号刷屏上限 20；模型库上限；29 MB 目录预算 | [`normalizers.py`](../scripts/normalizers.py)、[`merge_all_platforms.py`](../scripts/merge_all_platforms.py) | [`test_merge_dedup.py`](../scripts/tests/test_merge_dedup.py)、第 13 项 |
| 列式检索 | {{fields_n}} 列元组（`{{compression}}×`），运算符 + 位掩码筛选（单次查询 < 60 ms） | [`loadCatalog.ts`](../src/data/loadCatalog.ts)、[`searchEngine.ts`](../src/data/searchEngine.ts) | [`verify_frontend.mjs`](../scripts/verify_frontend.mjs)、第 19 项 |
