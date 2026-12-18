<div align="center">

<img src="docs/assets/logo.svg" width="96" alt="OpenAIIndex logo">

<h1>OpenAIIndex</h1>

<p><b>每周更新的多平台开源人工智能软件、模型与数据集图谱</b><br>
10 个平台 · 25 个发现渠道 · 15 个领域 · 82 个子领域 · 中英双语检索</p>

<p><a href="README.md">English</a> · <b>简体中文</b></p>

</div>

> **第一次完整抓取还没有完成。** 本页是占位页。第一次抓取通过校验后，每周同步工作流会用完整生成的 README（收录数字、领域表格、图表和方法论）替换它。

## 这是什么

OpenAIIndex 收录开源人工智能项目，来源不只 GitHub，也包括 AI 项目实际所在的地方：Hugging Face 的模型、数据集和 Spaces，Ollama 与 Kaggle 模型库，PyPI 与 conda-forge，npm、crates.io、CRAN 和 Julia 软件包，GitLab 与 Codeberg，SourceForge，Zenodo，以及 arXiv、Hugging Face Papers 和 JOSS 论文关联的代码。

人工智能领域规模大、噪声多，因此每个渠道都有使用量门槛（星标、点赞、下载量或拉取次数），并对单个账号设上限，过滤教程、作业仓库和重复上传。所有条目跨平台去重，归入 15 个领域和 82 个子领域，配双语简介，并按公开的公式排序。Hugging Face 点赞和 Kaggle 投票显示为点赞，不算作星标。

## 目录结构

- `scripts/`：爬虫、跨平台合并、校验关卡、图表与文档渲染
- `data/`：发现配置、人工整理的种子和中文简介分片
- `src/`：React + Vite 网页图谱
- `docs/templates/`：根据实时数据渲染的 README 与方法论模板

姊妹项目：[OpenChemIndex](https://github.com/FelixJiashengFu/open-chem-index) · [OpenPhysIndex](https://github.com/FelixJiashengFu/open-phys-index)。

许可证：[MIT](LICENSE)。
