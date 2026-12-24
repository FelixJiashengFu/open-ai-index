"""
OpenAIIndex 15-Domain AI Taxonomy, Noise Filter & Quality Scorer.

Classifies open-source artificial-intelligence software, models and datasets across 15 AI
domains and 95 subfields. AI is the largest and noisiest corner of open source, so the scorer
does three jobs besides classification:

* keeps homonyms out (LoRa radios, GPT partition tables, type inference, shell prompts,
  Robot Framework tests, the Gemini protocol, Flux CD, CI "agents", electrical transformers);
* drops spam and abuse (AI crypto tokens and airdrops, NSFW "undress" apps, reverse-engineered
  "free GPT-4" proxies, leaked system-prompt dumps, jailbreak prompt packs, interview-cheating
  overlays, money-making bots);
* applies star floors so that the long tail of empty tutorial and homework repositories does
  not drown the tools people actually use.
"""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Any

# ---------------------------------------------------------------------------
# 15 Primary AI Domains + 95 Subfields
# ---------------------------------------------------------------------------

DOMAINS: list[dict[str, Any]] = [
    {
        "id": "llm-foundation",
        "name_zh": "大语言模型与基础模型",
        "name_en": "LLMs & Foundation Models",
        "desc_zh": "开放权重大模型、多模态与视觉语言模型、微调与对齐训练、预训练与模型架构、向量嵌入与重排序模型。",
        "desc_en": "Open-weight LLMs, multimodal and vision-language models, fine-tuning & alignment, pre-training & architectures, embeddings & rerankers.",
        "icon": "Brain",
        "subcategories": [
            {"id": "open-weight-llms", "name_zh": "开放权重大模型", "name_en": "Open-Weight LLMs"},
            {"id": "multimodal-vlms", "name_zh": "多模态与视觉语言模型", "name_en": "Multimodal & Vision-Language Models"},
            {"id": "llm-finetuning-alignment", "name_zh": "微调与对齐 (SFT/RLHF/DPO/LoRA)", "name_en": "Fine-Tuning & Alignment (SFT/RLHF/DPO/LoRA)"},
            {"id": "pretraining-architectures", "name_zh": "预训练与模型架构 (MoE/SSM/长上下文)", "name_en": "Pre-training & Architectures (MoE/SSM/Long Context)"},
            {"id": "embeddings-rerankers", "name_zh": "向量嵌入、分词与重排序", "name_en": "Embeddings, Tokenizers & Rerankers"},
            {"id": "llm-toolkits", "name_zh": "大模型工具库与研究代码", "name_en": "LLM Libraries, Tools & Research Code"},
        ],
    },
    {
        "id": "inference-serving",
        "name_zh": "推理、部署与加速",
        "name_en": "Inference, Serving & Acceleration",
        "desc_zh": "大模型推理服务引擎、本地运行时、量化与压缩、编译器与模型格式、GPU 算子、API 网关与端侧推理。",
        "desc_en": "LLM serving engines, local runtimes, quantization & compression, compilers & model formats, GPU kernels, API gateways, and edge inference.",
        "icon": "Cpu",
        "subcategories": [
            {"id": "llm-serving-engines", "name_zh": "大模型推理服务引擎", "name_en": "LLM Serving Engines"},
            {"id": "local-llm-runtimes", "name_zh": "本地大模型运行与桌面客户端", "name_en": "Local LLM Runtimes & Desktop Apps"},
            {"id": "quantization-compression", "name_zh": "量化、剪枝与蒸馏", "name_en": "Quantization, Pruning & Distillation"},
            {"id": "compilers-runtimes", "name_zh": "编译器、运行时与模型格式 (ONNX/TVM/TensorRT)", "name_en": "Compilers, Runtimes & Formats (ONNX/TVM/TensorRT)"},
            {"id": "gpu-kernels", "name_zh": "GPU 算子与注意力加速", "name_en": "GPU Kernels & Attention Acceleration"},
            {"id": "llm-gateways", "name_zh": "API 网关、路由与兼容层", "name_en": "API Gateways, Routing & Proxies"},
            {"id": "edge-mobile-ai", "name_zh": "端侧、移动与浏览器推理", "name_en": "Edge, Mobile & In-Browser Inference"},
        ],
    },
    {
        "id": "agents-apps",
        "name_zh": "智能体与大模型应用",
        "name_en": "Agents & LLM Applications",
        "desc_zh": "智能体框架与多智能体、编程智能体、RAG 与知识库、MCP 与工具调用、提示与结构化输出、浏览器与电脑操作、聊天界面与助手、技能与插件、记忆与上下文、工作流自动化。",
        "desc_en": "Agent & multi-agent frameworks, coding agents, RAG & knowledge bases, MCP & tool use, prompting & structured output, browser/computer use, chat UIs, skills & plugins, agent memory, workflow automation.",
        "icon": "Bot",
        "subcategories": [
            {"id": "agent-frameworks", "name_zh": "智能体与多智能体框架", "name_en": "Agent & Multi-Agent Frameworks"},
            {"id": "coding-agents", "name_zh": "编程智能体与代码助手", "name_en": "Coding Agents & Code Assistants"},
            {"id": "rag-knowledge", "name_zh": "RAG、检索与知识库问答", "name_en": "RAG, Retrieval & Knowledge Bases"},
            {"id": "mcp-tool-use", "name_zh": "MCP 服务器与工具调用", "name_en": "MCP Servers & Tool Use"},
            {"id": "prompting-structured-output", "name_zh": "提示工程、结构化输出与 LLM 编程", "name_en": "Prompting, Structured Output & LLM Programming"},
            {"id": "browser-computer-use", "name_zh": "浏览器与电脑操作智能体", "name_en": "Browser & Computer-Use Agents"},
            {"id": "chat-uis-assistants", "name_zh": "聊天界面与个人助手", "name_en": "Chat UIs & Personal Assistants"},
            {"id": "agent-skills-plugins", "name_zh": "智能体技能、插件与子智能体", "name_en": "Agent Skills, Plugins & Subagents"},
            {"id": "agent-memory-context", "name_zh": "智能体记忆与上下文管理", "name_en": "Agent Memory & Context Management"},
            {"id": "workflow-automation", "name_zh": "工作流自动化与低代码", "name_en": "Workflow Automation & Low-Code"},
        ],
    },
    {
        "id": "dl-frameworks",
        "name_zh": "深度学习框架与训练",
        "name_en": "Deep Learning Frameworks & Training",
        "desc_zh": "深度学习框架、分布式与大规模训练、训练工具库、自动微分与数值计算、自动机器学习与超参优化。",
        "desc_en": "Deep learning frameworks, distributed & large-scale training, training libraries, autodiff & numerics, AutoML & hyperparameter search.",
        "icon": "Layers",
        "subcategories": [
            {"id": "dl-frameworks-core", "name_zh": "深度学习框架", "name_en": "Deep Learning Frameworks"},
            {"id": "distributed-training", "name_zh": "分布式与大规模训练", "name_en": "Distributed & Large-Scale Training"},
            {"id": "training-utilities", "name_zh": "训练工具库与模型库", "name_en": "Training Utilities & Model Zoos"},
            {"id": "autodiff-numerics", "name_zh": "自动微分与张量计算", "name_en": "Autodiff & Tensor Computing"},
            {"id": "automl-hpo", "name_zh": "AutoML、超参搜索与 NAS", "name_en": "AutoML, Hyperparameter Search & NAS"},
        ],
    },
    {
        "id": "classical-ml",
        "name_zh": "经典机器学习与数据科学",
        "name_en": "Classical ML & Data Science",
        "desc_zh": "通用机器学习库、梯度提升与表格数据、时间序列预测、推荐系统、概率编程与因果推断、异常检测、特征工程与数据准备、金融量化。",
        "desc_en": "ML libraries, gradient boosting & tabular data, time-series forecasting, recommenders, probabilistic & causal ML, anomaly detection, feature engineering, finance & quant.",
        "icon": "BarChart3",
        "subcategories": [
            {"id": "ml-libraries", "name_zh": "通用机器学习库", "name_en": "General ML Libraries"},
            {"id": "gradient-boosting-tabular", "name_zh": "梯度提升与表格学习", "name_en": "Gradient Boosting & Tabular Learning"},
            {"id": "time-series-forecasting", "name_zh": "时间序列预测与分析", "name_en": "Time-Series Forecasting"},
            {"id": "recommender-systems", "name_zh": "推荐系统与排序", "name_en": "Recommender Systems & Ranking"},
            {"id": "probabilistic-causal", "name_zh": "概率编程、贝叶斯与因果推断", "name_en": "Probabilistic, Bayesian & Causal ML"},
            {"id": "anomaly-detection", "name_zh": "异常检测与离群点", "name_en": "Anomaly & Outlier Detection"},
            {"id": "feature-engineering-dataprep", "name_zh": "特征工程与数据准备", "name_en": "Feature Engineering & Data Prep"},
            {"id": "finance-quant", "name_zh": "金融、量化与商业分析", "name_en": "Finance, Quant & Business Analytics"},
        ],
    },
    {
        "id": "computer-vision",
        "name_zh": "计算机视觉",
        "name_en": "Computer Vision",
        "desc_zh": "目标检测与分割、视觉主干与图像分类、视频理解与跟踪、三维视觉与 NeRF/高斯泼溅、OCR 与文档 AI、人脸与姿态、视觉工具库。",
        "desc_en": "Detection & segmentation, backbones & classification, video understanding & tracking, 3D vision & NeRF/Gaussian splatting, OCR & document AI, face & pose.",
        "icon": "Eye",
        "subcategories": [
            {"id": "detection-segmentation", "name_zh": "目标检测与图像分割", "name_en": "Object Detection & Segmentation"},
            {"id": "vision-backbones", "name_zh": "视觉主干、图像分类与自监督", "name_en": "Vision Backbones, Classification & SSL"},
            {"id": "video-understanding", "name_zh": "视频理解与多目标跟踪", "name_en": "Video Understanding & Tracking"},
            {"id": "3d-vision", "name_zh": "三维视觉、NeRF 与高斯泼溅", "name_en": "3D Vision, NeRF & Gaussian Splatting"},
            {"id": "ocr-document-ai", "name_zh": "OCR 与文档解析", "name_en": "OCR & Document AI"},
            {"id": "face-pose-human", "name_zh": "人脸、人体姿态与动作", "name_en": "Face, Human Pose & Motion"},
            {"id": "cv-libraries", "name_zh": "视觉工具库与图像处理", "name_en": "CV Libraries & Image Processing"},
        ],
    },
    {
        "id": "generative-media",
        "name_zh": "生成式图像与视频",
        "name_en": "Generative Image & Video",
        "desc_zh": "扩散与图像生成模型、生图界面与工作流 (ComfyUI 等)、视频生成、图像编辑与可控生成、三维与数字人生成。",
        "desc_en": "Diffusion & image generation models, generation UIs & node workflows (ComfyUI and co.), video generation, editing & controllable generation, 3D & avatars.",
        "icon": "Palette",
        "subcategories": [
            {"id": "image-diffusion-models", "name_zh": "扩散与图像生成模型", "name_en": "Diffusion & Image Generation Models"},
            {"id": "image-gen-uis-workflows", "name_zh": "生图界面、节点工作流与插件", "name_en": "Generation UIs, Node Workflows & Extensions"},
            {"id": "video-generation", "name_zh": "视频生成与动画", "name_en": "Video Generation & Animation"},
            {"id": "image-editing-control", "name_zh": "图像编辑、可控生成与超分", "name_en": "Image Editing, Control & Upscaling"},
            {"id": "3d-avatar-generation", "name_zh": "三维生成与数字人", "name_en": "3D Generation & Avatars"},
        ],
    },
    {
        "id": "speech-audio",
        "name_zh": "语音与音频",
        "name_en": "Speech & Audio",
        "desc_zh": "语音识别与说话人分离、语音合成与声音克隆、音乐与音效生成、实时语音智能体、音频处理与音源分离。",
        "desc_en": "Speech recognition & diarization, text-to-speech & voice cloning, music & sound generation, realtime voice agents, audio processing & source separation.",
        "icon": "AudioLines",
        "subcategories": [
            {"id": "speech-recognition", "name_zh": "语音识别与说话人分离", "name_en": "Speech Recognition & Diarization"},
            {"id": "tts-voice-cloning", "name_zh": "语音合成与声音克隆", "name_en": "Text-to-Speech & Voice Cloning"},
            {"id": "music-audio-generation", "name_zh": "音乐与音效生成", "name_en": "Music & Audio Generation"},
            {"id": "voice-agents-realtime", "name_zh": "实时语音对话与语音智能体", "name_en": "Realtime Voice Agents"},
            {"id": "audio-processing", "name_zh": "音频处理、增强与音源分离", "name_en": "Audio Processing & Source Separation"},
        ],
    },
    {
        "id": "nlp",
        "name_zh": "自然语言处理",
        "name_en": "Natural Language Processing",
        "desc_zh": "NLP 工具包与分词、文本分类与命名实体识别、机器翻译、信息抽取与知识图谱。",
        "desc_en": "NLP toolkits & tokenisation, text classification & NER, machine translation, information extraction & knowledge graphs.",
        "icon": "Languages",
        "subcategories": [
            {"id": "nlp-toolkits", "name_zh": "NLP 工具包与文本处理", "name_en": "NLP Toolkits & Text Processing"},
            {"id": "text-classification-ner", "name_zh": "文本分类、情感与命名实体识别", "name_en": "Text Classification, Sentiment & NER"},
            {"id": "machine-translation", "name_zh": "机器翻译", "name_en": "Machine Translation"},
            {"id": "information-extraction-kg", "name_zh": "信息抽取与知识图谱", "name_en": "Information Extraction & Knowledge Graphs"},
        ],
    },
    {
        "id": "rl-robotics",
        "name_zh": "强化学习与机器人",
        "name_en": "Reinforcement Learning & Robotics",
        "desc_zh": "强化学习算法库、环境与仿真器、机器人学习与视觉-语言-动作模型、自动驾驶、游戏 AI 与多智能体博弈。",
        "desc_en": "RL algorithm libraries, environments & simulators, robot learning & VLA models, autonomous driving, game AI & multi-agent RL.",
        "icon": "Joystick",
        "subcategories": [
            {"id": "rl-algorithms", "name_zh": "强化学习算法库", "name_en": "RL Algorithm Libraries"},
            {"id": "rl-environments-sims", "name_zh": "强化学习环境与仿真器", "name_en": "RL Environments & Simulators"},
            {"id": "robot-learning-vla", "name_zh": "机器人学习与 VLA 模型", "name_en": "Robot Learning & VLA Models"},
            {"id": "autonomous-driving", "name_zh": "自动驾驶", "name_en": "Autonomous Driving"},
            {"id": "game-ai-multiagent", "name_zh": "游戏 AI 与多智能体强化学习", "name_en": "Game AI & Multi-Agent RL"},
        ],
    },
    {
        "id": "mlops-data",
        "name_zh": "MLOps 与 AI 基础设施",
        "name_en": "MLOps & AI Infrastructure",
        "desc_zh": "实验追踪、模型部署平台、机器学习流水线、向量数据库、数据标注、特征库与数据版本、LLM 可观测性。",
        "desc_en": "Experiment tracking, model deployment platforms, ML pipelines, vector databases, data labelling, feature stores & data versioning, LLM observability.",
        "icon": "Workflow",
        "subcategories": [
            {"id": "experiment-tracking", "name_zh": "实验追踪与模型注册", "name_en": "Experiment Tracking & Model Registry"},
            {"id": "model-serving-deployment", "name_zh": "模型部署与服务平台", "name_en": "Model Serving & Deployment Platforms"},
            {"id": "ml-pipelines-orchestration", "name_zh": "机器学习流水线与编排", "name_en": "ML Pipelines & Orchestration"},
            {"id": "vector-databases", "name_zh": "向量数据库与相似度检索", "name_en": "Vector Databases & Similarity Search"},
            {"id": "data-labeling", "name_zh": "数据标注与人工反馈", "name_en": "Data Labelling & Human Feedback"},
            {"id": "feature-stores-versioning", "name_zh": "特征库与数据版本管理", "name_en": "Feature Stores & Data Versioning"},
            {"id": "llm-observability", "name_zh": "LLM 可观测性与 LLMOps", "name_en": "LLM Observability & LLMOps"},
        ],
    },
    {
        "id": "evaluation-safety",
        "name_zh": "评测、可解释与安全",
        "name_en": "Evaluation, Interpretability & Safety",
        "desc_zh": "基准与评测框架、可解释性与机制可解释、对齐与 AI 安全、LLM 安全与红队、公平性与隐私 (联邦学习)、对抗鲁棒性。",
        "desc_en": "Benchmarks & eval harnesses, interpretability, alignment & AI safety, LLM security & red-teaming, fairness & privacy (federated learning), adversarial robustness.",
        "icon": "ShieldCheck",
        "subcategories": [
            {"id": "benchmarks-evals", "name_zh": "基准与评测框架", "name_en": "Benchmarks & Eval Harnesses"},
            {"id": "interpretability-xai", "name_zh": "可解释性与机制可解释", "name_en": "Interpretability & Explainable AI"},
            {"id": "alignment-safety", "name_zh": "对齐与 AI 安全研究", "name_en": "Alignment & AI Safety Research"},
            {"id": "llm-security-redteam", "name_zh": "LLM 安全、护栏与红队测试", "name_en": "LLM Security, Guardrails & Red-Teaming"},
            {"id": "fairness-privacy", "name_zh": "公平性、隐私与联邦学习", "name_en": "Fairness, Privacy & Federated Learning"},
            {"id": "adversarial-robustness", "name_zh": "对抗样本与鲁棒性", "name_en": "Adversarial Examples & Robustness"},
        ],
    },
    {
        "id": "datasets-data",
        "name_zh": "数据集与数据工程",
        "name_en": "Datasets & Data Engineering",
        "desc_zh": "预训练语料、指令与偏好数据、视觉与多模态数据集、评测基准、机器人与智能体轨迹、领域数据集、合成数据生成、数据采集与清洗工具。",
        "desc_en": "Pre-training corpora, instruction & preference data, vision & multimodal datasets, benchmarks, robotics & agent trajectories, domain datasets, synthetic data generation, data collection & cleaning tools.",
        "icon": "Database",
        "subcategories": [
            {"id": "pretraining-corpora", "name_zh": "预训练文本与代码语料", "name_en": "Pre-training Text & Code Corpora"},
            {"id": "instruction-preference-data", "name_zh": "指令、对话与偏好数据", "name_en": "Instruction, Chat & Preference Data"},
            {"id": "vision-multimodal-datasets", "name_zh": "视觉、语音与多模态数据集", "name_en": "Vision, Speech & Multimodal Datasets"},
            {"id": "synthetic-data-generation", "name_zh": "合成数据生成", "name_en": "Synthetic Data Generation"},
            {"id": "data-collection-tools", "name_zh": "数据采集、清洗与去重工具", "name_en": "Data Collection, Cleaning & Dedup Tools"},
            {"id": "benchmark-datasets", "name_zh": "评测与基准数据集", "name_en": "Benchmark & Evaluation Datasets"},
            {"id": "nlp-task-datasets", "name_zh": "文本任务标注数据集", "name_en": "Labelled Text & NLP Task Datasets"},
            {"id": "robotics-agent-data", "name_zh": "机器人与智能体轨迹数据", "name_en": "Robotics & Agent Trajectory Data"},
            {"id": "domain-datasets", "name_zh": "科学、医疗、金融与法律数据集", "name_en": "Science, Medical, Finance & Legal Datasets"},
            {"id": "other-datasets", "name_zh": "其他数据集", "name_en": "Other Datasets"},
        ],
    },
    {
        "id": "graph-science-ml",
        "name_zh": "图学习与科学智能",
        "name_en": "Graph ML & AI for Science",
        "desc_zh": "图神经网络与图学习、科学机器学习 (PINN/神经算子)、AI for Science (化学、生物、医疗、气象、材料)。",
        "desc_en": "Graph neural networks, scientific ML (PINNs/neural operators), and AI for science (chemistry, biology, health, weather, materials).",
        "icon": "Atom",
        "subcategories": [
            {"id": "graph-neural-networks", "name_zh": "图神经网络与图学习", "name_en": "Graph Neural Networks & Graph Learning"},
            {"id": "scientific-ml", "name_zh": "科学机器学习 (PINN/神经算子)", "name_en": "Scientific ML (PINNs/Neural Operators)"},
            {"id": "chemistry-materials-ml", "name_zh": "化学与材料 (分子、原子间势、晶体)", "name_en": "Chemistry & Materials (Molecules, Potentials, Crystals)"},
            {"id": "biology-health-ml", "name_zh": "生物与医疗 (蛋白、基因组、医学影像)", "name_en": "Biology & Health (Proteins, Genomics, Medical Imaging)"},
            {"id": "weather-earth-ml", "name_zh": "气象、气候与地球观测", "name_en": "Weather, Climate & Earth Observation"},
            {"id": "ai-for-science-domains", "name_zh": "物理、数学与通用科学智能", "name_en": "Physics, Math & General AI for Science"},
        ],
    },
    {
        "id": "general-education",
        "name_zh": "综合、学习资源与论文复现",
        "name_en": "General, Learning & Paper Code",
        "desc_zh": "课程、教程与书籍、Awesome 资源列表、论文官方实现与复现，以及通用 AI 工具。",
        "desc_en": "Courses, tutorials & books, awesome lists, official paper implementations & reproductions, and general AI tools.",
        "icon": "BookOpen",
        "subcategories": [
            {"id": "courses-tutorials", "name_zh": "课程、教程与书籍", "name_en": "Courses, Tutorials & Books"},
            {"id": "awesome-lists", "name_zh": "Awesome 列表与资源目录", "name_en": "Awesome Lists & Directories"},
            {"id": "paper-implementations", "name_zh": "论文实现与复现", "name_en": "Paper Implementations & Reproductions"},
            {"id": "general-ai-tools", "name_zh": "通用 AI 工具", "name_en": "General AI Tools"},
        ],
    },
]

DOMAIN_INDEX = {d["id"]: i for i, d in enumerate(DOMAINS)}
SUBCATEGORY_LIST: list[dict[str, str]] = []
SUBCATEGORY_INDEX: dict[str, int] = {}
for _dom in DOMAINS:
    for _sub in _dom["subcategories"]:
        SUBCATEGORY_INDEX[_sub["id"]] = len(SUBCATEGORY_LIST)
        SUBCATEGORY_LIST.append({**_sub, "domain_id": _dom["id"]})

GENERIC_SUBCATEGORIES = {"general-ai-tools", "paper-implementations"}
FALLBACK_DOMAIN = "general-education"
FALLBACK_SUBCATEGORY = "general-ai-tools"

# ---------------------------------------------------------------------------
# 10 Platforms & 25 Discovery Sources (29-bit safe for JS bitwise ops)
# ---------------------------------------------------------------------------

PLATFORMS: list[dict[str, str]] = [
    {"id": "github", "name_zh": "GitHub", "name_en": "GitHub"},
    {"id": "huggingface", "name_zh": "Hugging Face 模型", "name_en": "Hugging Face Models"},
    {"id": "hf-datasets", "name_zh": "Hugging Face 数据集", "name_en": "Hugging Face Datasets"},
    {"id": "hf-spaces", "name_zh": "Hugging Face Spaces 应用", "name_en": "Hugging Face Spaces"},
    {"id": "model-hubs", "name_zh": "Ollama / Kaggle 模型库", "name_en": "Ollama & Kaggle Model Hubs"},
    {"id": "pypi", "name_zh": "PyPI / conda-forge", "name_en": "PyPI & conda-forge"},
    {"id": "packages", "name_zh": "npm / crates.io / CRAN / Julia", "name_en": "npm, crates.io, CRAN & Julia"},
    {"id": "gitlab", "name_zh": "GitLab / Codeberg / SourceForge", "name_en": "GitLab, Codeberg & SourceForge"},
    {"id": "zenodo", "name_zh": "Zenodo 归档与研究软件目录", "name_en": "Zenodo & Research Software Directories"},
    {"id": "academic-web", "name_zh": "官网与独立软件", "name_en": "Official Sites & Standalone"},
]

PLATFORM_INDEX: dict[str, int] = {p["id"]: i for i, p in enumerate(PLATFORMS)}

PLATFORM_ALIASES: dict[str, str] = {
    "hf": "huggingface",
    "hf-models": "huggingface",
    "hf-model": "huggingface",
    "hf-dataset": "hf-datasets",
    "datasets": "hf-datasets",
    "hf-space": "hf-spaces",
    "spaces": "hf-spaces",
    "ollama": "model-hubs",
    "kaggle": "model-hubs",
    "conda": "pypi",
    "conda-forge": "pypi",
    "conda-pypi": "pypi",
    "npm": "packages",
    "crates": "packages",
    "cran": "packages",
    "julia": "packages",
    "julia-matlab": "packages",
    "codeberg": "gitlab",
    "bitbucket": "gitlab",
    "sourceforge": "gitlab",
    "gitlab-inst": "gitlab",
    "figshare": "zenodo",
    "rsd": "zenodo",
    "academic": "academic-web",
    "standalone": "academic-web",
}

SOURCES: list[str] = [
    "topic", "readme", "org", "awesome", "joss", "crates", "npm", "seed", "arxiv", "hfpapers",
    "gitlab", "sourceforge", "pypi", "condaforge", "cran", "julia",
    "huggingface", "hfdatasets", "hfspaces", "ollama", "kaggle",
    "zenodo", "rsd", "ecosystems", "academic",
]

SOURCE_BIT: dict[str, int] = {s: (1 << i) for i, s in enumerate(SOURCES)}

SOURCE_ALIASES: dict[str, str] = {
    "codeberg": "gitlab",
    "bitbucket": "gitlab",
    "conda": "condaforge",
    "conda-forge": "condaforge",
    "hf": "huggingface",
    "hf-models": "huggingface",
    "hf-datasets": "hfdatasets",
    "hf-spaces": "hfspaces",
    "hf-papers": "hfpapers",
    "papers": "hfpapers",
    "juliahub": "julia",
    "figshare": "zenodo",
    "helmholtz": "rsd",
    "non_github_seed": "seed",
    "curated": "seed",
}


def normalize_platform(platform: str | None) -> str:
    p = (platform or "github").strip().lower()
    if p in PLATFORM_INDEX:
        return p
    return PLATFORM_ALIASES.get(p, "academic-web")


def normalize_source(source: str | None) -> str | None:
    if not source:
        return None
    base = source.strip().lower().split(":")[0]
    if base in SOURCE_BIT:
        return base
    return SOURCE_ALIASES.get(base)


# ---------------------------------------------------------------------------
# Strict Topics vs Ambiguous Topics, Traps & Spam
# ---------------------------------------------------------------------------

STRICT_AI_TOPICS = {
    # General
    "artificial-intelligence", "machine-learning", "deep-learning", "neural-network", "neural-networks",
    "deep-neural-networks", "machinelearning", "deeplearning", "ml", "dl", "ai-tools", "generative-ai",
    "genai", "gen-ai", "ai-research", "machine-learning-algorithms", "deep-learning-algorithms",
    "representation-learning", "self-supervised-learning", "contrastive-learning", "transfer-learning",
    "few-shot-learning", "zero-shot", "meta-learning", "continual-learning", "active-learning",
    "semi-supervised-learning", "unsupervised-learning", "supervised-learning", "multi-task-learning",
    "multimodal", "multimodal-learning", "multi-modal", "foundation-models", "foundation-model",
    # LLMs
    "llm", "llms", "large-language-models", "large-language-model", "language-model", "language-models",
    "gpt", "gpt-2", "gpt-3", "gpt-4", "gpt-4o", "gpt4", "gpt-5", "chatgpt", "chatgpt-api", "openai",
    "openai-api", "claude", "claude-ai", "anthropic", "anthropic-claude", "gemini-api", "google-gemini",
    "llama", "llama2", "llama-2", "llama3", "llama-3", "llama4", "mistral-ai", "mixtral", "qwen", "qwen2",
    "qwen3", "deepseek", "deepseek-r1", "deepseek-v3", "gemma", "phi-3", "phi-4", "falcon-llm", "bloom-llm",
    "chatglm", "baichuan", "yi-model", "internlm", "minicpm", "olmo", "kimi", "glm", "open-llm", "open-source-llm",
    "instruction-tuning", "instruction-following", "fine-tuning", "finetuning", "fine-tune", "llm-finetuning",
    "llm-training", "peft", "lora-finetuning", "qlora", "rlhf", "dpo", "grpo", "sft", "reward-model",
    "reasoning-models", "llm-reasoning", "chain-of-thought", "in-context-learning", "mixture-of-experts",
    "moe", "state-space-models", "mamba", "rwkv", "long-context", "tokenizer", "tokenizers", "bpe",
    "sentencepiece", "embeddings", "text-embeddings", "embedding-models", "sentence-transformers",
    "sentence-embeddings", "reranker", "reranking", "vision-language-model", "vision-language-models",
    "vlm", "vlms", "llava", "multimodal-llm", "mllm", "clip", "vision-transformer", "vit",
    "transformers", "huggingface", "hugging-face", "huggingface-transformers", "bert", "roberta", "t5",
    # Inference
    "llm-inference", "llm-serving", "inference-engine", "model-serving", "vllm", "sglang", "tgi",
    "tensorrt", "tensorrt-llm", "llama-cpp", "llamacpp", "ggml", "gguf", "ollama", "lm-studio", "mlx",
    "onnx", "onnxruntime", "openvino", "tvm", "mlir", "triton-inference-server", "model-compression",
    "quantization", "model-quantization", "llm-quantization", "awq", "gptq", "int4", "int8", "pruning",
    "knowledge-distillation", "distillation", "flash-attention", "attention-mechanism", "cuda-kernels",
    "triton-lang", "speculative-decoding", "kv-cache", "local-llm", "local-ai", "self-hosted-ai",
    "openai-compatible", "llm-gateway", "llm-proxy", "llm-router", "edge-ai", "tinyml", "on-device-ai",
    "webgpu-ml", "tflite", "tensorflow-lite", "coreml", "ncnn", "mnn",
    # Agents & apps
    "ai-agent", "ai-agents", "llm-agent", "llm-agents", "agentic-ai", "agentic", "autonomous-agents",
    "multi-agent", "multi-agent-systems", "multiagent", "agent-framework", "ai-agents-framework",
    "langchain", "langgraph", "llamaindex", "llama-index", "autogen", "crewai", "semantic-kernel", "dspy",
    "haystack", "rag", "retrieval-augmented-generation", "graphrag", "agentic-rag", "knowledge-base-qa",
    "mcp", "mcp-server", "mcp-servers", "model-context-protocol", "mcp-client", "function-calling",
    "tool-calling", "tool-use", "prompt-engineering", "prompts", "prompt", "prompt-tuning",
    "structured-output", "json-mode", "coding-agent", "ai-coding", "ai-coding-assistant", "code-generation",
    "code-llm", "copilot", "github-copilot", "ai-assistant", "ai-chatbot", "chatbot", "chatbots",
    "conversational-ai", "chat-ui", "llm-ui", "llm-apps", "llm-app", "ai-app", "browser-agent",
    "browser-use", "computer-use", "web-agent", "gui-agent", "claude-code", "cursor-ai", "ai-workflow",
    "ai-search", "perplexity", "llmops",
    # Frameworks & training
    "pytorch", "pytorch-lightning", "tensorflow", "tensorflow2", "keras", "jax", "flax", "mxnet",
    "paddlepaddle", "mindspore", "oneflow", "deepspeed", "megatron", "megatron-lm", "fsdp",
    "distributed-training", "model-parallelism", "data-parallelism", "colossal-ai", "horovod",
    "autodiff", "automatic-differentiation", "autograd", "automl", "hyperparameter-optimization",
    "hyperparameter-tuning", "neural-architecture-search", "optuna",
    # Classical ML / data science
    "scikit-learn", "sklearn", "xgboost", "lightgbm", "catboost", "gradient-boosting", "random-forest",
    "decision-trees", "svm", "logistic-regression", "linear-regression", "clustering-algorithm",
    "tabular-data", "tabular-learning", "time-series-forecasting", "forecasting", "time-series-analysis",
    "recommender-system", "recommender-systems", "recommendation-system", "collaborative-filtering",
    "learning-to-rank", "ctr-prediction", "bayesian-inference", "probabilistic-programming", "gaussian-processes",
    "causal-inference", "causal-ml", "causal-discovery", "anomaly-detection", "outlier-detection",
    "feature-engineering", "feature-selection", "data-science", "kaggle", "kaggle-competition",
    # Vision
    "computer-vision", "object-detection", "image-segmentation", "semantic-segmentation", "instance-segmentation",
    "panoptic-segmentation", "segment-anything", "yolo", "yolov5", "yolov8", "yolov11", "detr",
    "image-classification", "image-recognition", "convolutional-neural-networks", "cnn", "resnet",
    "self-supervised", "video-understanding", "action-recognition", "multi-object-tracking", "object-tracking",
    "nerf", "neural-radiance-fields", "gaussian-splatting", "3d-gaussian-splatting", "3d-reconstruction",
    "depth-estimation", "point-cloud", "ocr", "optical-character-recognition", "document-ai",
    "document-parsing", "layout-analysis", "table-recognition", "face-recognition", "face-detection",
    "pose-estimation", "human-pose-estimation", "keypoint-detection", "opencv",
    "super-resolution", "image-restoration", "visual-question-answering", "image-captioning",
    # Generative
    "stable-diffusion", "diffusion-models", "diffusion-model", "diffusers", "sdxl", "text-to-image",
    "image-generation", "ai-art", "comfyui", "comfyui-nodes", "comfyui-workflow", "stable-diffusion-webui",
    "automatic1111", "controlnet", "dreambooth", "textual-inversion", "img2img", "inpainting",
    "text-to-video", "video-generation", "image-to-video", "ai-video", "animatediff", "gan", "gans",
    "generative-adversarial-network", "vae", "variational-autoencoder", "autoencoder", "normalizing-flows",
    "flow-matching", "text-to-3d", "image-to-3d", "3d-generation", "talking-head", "digital-human",
    "virtual-try-on", "face-swap", "deepfake-detection", "upscaling",
    # Speech & audio
    "speech-recognition", "asr", "automatic-speech-recognition", "speech-to-text", "openai-whisper",
    "faster-whisper", "text-to-speech", "tts", "speech-synthesis", "voice-cloning", "voice-conversion",
    "speaker-diarization", "speaker-recognition", "speaker-verification", "music-generation", "audio-generation",
    "text-to-music", "text-to-audio", "source-separation", "music-source-separation", "speech-enhancement",
    "audio-classification", "keyword-spotting", "voice-assistant", "voice-ai", "speech-to-speech", "realtime-voice",
    # NLP
    "nlp", "natural-language-processing", "natural-language-understanding", "nlu", "natural-language-generation",
    "text-classification", "sentiment-analysis", "named-entity-recognition", "machine-translation",
    "neural-machine-translation", "nmt", "question-answering", "text-summarization",
    "information-extraction", "relation-extraction", "knowledge-graph-embedding", "spacy", "nltk", "word2vec",
    "word-embeddings", "topic-modeling", "text-mining", "semantic-search",
    # RL & robotics
    "reinforcement-learning", "deep-reinforcement-learning", "drl", "multi-agent-reinforcement-learning",
    "marl", "offline-reinforcement-learning", "imitation-learning", "inverse-reinforcement-learning",
    "gymnasium", "openai-gym", "gym-environment", "mujoco", "isaac-gym", "isaac-sim", "isaac-lab",
    "robot-learning", "embodied-ai", "vision-language-action", "robotics-ai", "autonomous-driving",
    "self-driving-car", "self-driving", "end-to-end-autonomous-driving",
    "game-ai", "alphazero", "muzero", "monte-carlo-tree-search",
    # MLOps & data
    "mlops", "experiment-tracking", "model-registry", "model-deployment", "model-monitoring", "ml-pipelines",
    "machine-learning-pipelines", "kubeflow", "mlflow", "vector-database", "vector-db", "vector-search",
    "vectorstore", "vector-store", "similarity-search", "approximate-nearest-neighbor", "ann-search", "faiss",
    "milvus", "qdrant", "weaviate", "chromadb", "pgvector", "data-labeling", "data-annotation", "annotation-tool",
    "labeling-tool", "feature-store", "data-versioning", "llm-observability", "llm-evaluation", "llm-monitoring",
    "ai-observability", "llm-tracing",
    # Evaluation & safety
    "benchmark-llm", "llm-benchmark", "llm-eval", "evals", "evaluation-framework",
    "interpretability", "explainable-ai", "xai", "mechanistic-interpretability", "explainability", "shap",
    "ai-safety", "ai-alignment", "llm-security", "prompt-injection", "jailbreak-detection",
    "guardrails", "llm-guardrails", "red-teaming", "ai-red-teaming", "adversarial-attacks",
    "adversarial-machine-learning", "adversarial-examples", "fairness-ml",
    "responsible-ai", "differential-privacy", "federated-learning", "privacy-preserving-machine-learning",
    "machine-unlearning", "hallucination-detection", "ai-governance",
    # Datasets
    "llm-dataset", "instruction-dataset", "pretraining-data", "training-data",
    "preference-data", "synthetic-data", "synthetic-data-generation", "data-curation",
    "web-crawler-llm", "llm-data",
    # Graph & science
    "graph-neural-networks", "graph-neural-network", "gnn", "gnns", "graph-learning", "graph-representation-learning",
    "geometric-deep-learning", "pytorch-geometric", "dgl", "node-embeddings", "link-prediction",
    "physics-informed-neural-networks", "pinn", "pinns", "neural-operators", "neural-operator",
    "scientific-machine-learning", "sciml", "ai-for-science", "ai4science", "neural-ode", "weather-forecasting-ai",
    "medical-ai", "ai-in-healthcare", "drug-discovery-ai", "protein-language-model", "materials-informatics",
    # Education
    "machine-learning-course", "deep-learning-tutorial", "machine-learning-tutorial", "llm-course",
    "ai-course", "paper-implementation", "paper-implementations", "papers-with-code", "awesome-llm",
    "awesome-machine-learning", "awesome-deep-learning", "awesome-ai",
}

AMBIGUOUS_TOPICS = {
    "ai", "agent", "agents", "bot", "bots", "automation", "assistant", "python", "data-analysis", "statistics",
    "robotics", "robot", "ros", "ros2", "simulation", "transformer", "inference", "embedding", "vector",
    "kernel", "gpu", "cuda", "vision", "speech", "audio", "image-processing", "video", "3d", "diffusion",
    "mistral", "gemini", "openrouter", "search", "recommendation", "recommendation-engine", "analytics",
    "data-mining", "big-data", "spark", "ray", "pipeline", "workflow", "classification", "regression", "clustering",
    "optimization", "model", "models", "tutorial", "course", "education", "notebook", "jupyter",
    "jupyter-notebook", "papers", "research", "benchmark", "evaluation", "leaderboard", "security", "privacy",
    "fairness", "alignment", "robustness", "dataset", "datasets", "deduplication", "graph", "knowledge-graph",
    "chat", "translation", "game", "games", "trading", "finance", "healthcare", "medical", "chemistry",
    "biology", "physics", "weather", "climate", "neural", "lora", "flux", "whisper", "sam", "slam", "rl",
    "ner", "summarization", "nas", "vla", "mcts", "motion-planning", "recommender",
}

# Owners whose repos are overwhelmingly not AI tools even when one of them says "AI"
MEGA_NON_AI_ORGS = {
    "sindresorhus", "vinta", "practical-tutorials", "awesomedata", "fffaraz", "vsouza", "kde", "gnome",
    "electron", "mozilla", "unity-technologies", "godotengine", "epicgames", "valvesoftware", "dotnet",
    "kubernetes", "hashicorp", "vercel", "jetbrains", "github", "spotify", "netflix", "twitter",
    "torvalds", "freecodecamp", "trekhleb", "jwasham", "kamranahmedse", "donnemartin", "ebookfoundation",
    "public-apis", "codecrafters-io", "ohmyzsh", "starship", "jandedobbeleer", "romkatv", "robotframework",
    "fluxcd", "thethingsnetwork", "lora-net", "chirpstack", "brocaar",
}

HARD_BLOCKED_REPOS = {
    "xtekky/gpt4free", "xtekky/gpt4free.js", "ading2210/poe-api", "acheong08/chatgpt",
    "x1xhlol/system-prompts-and-models-of-ai-tools", "jujumilk3/leaked-system-prompts",
    "linexjlin/gpts", "0xeb/thebigpromptlibrary", "elder-plinius/l1b3rt4s",
    "0xk1h0/chatgpt_dan", "friuns2/blackfriday-gpts-prompts",
    "starship/starship", "romkatv/powerlevel10k", "jandedobbeleer/oh-my-posh", "ohmyzsh/ohmyzsh",
    "robotframework/robotframework", "fluxcd/flux2", "fluxcd/flux", "chirpstack/chirpstack",
    "lora-net/loramac-node", "lora-net/lorabasicsmodem", "sandeepmistry/arduino-lora",
}

TRAP_KEYWORDS = [
    # LoRa radio
    "lorawan", "lora radio", "lora module", "lora gateway", "lora node", "lora transceiver", "sx1276",
    "sx1278", "sx1262", "semtech", "meshtastic", "the things network", "chirpstack", "lora mesh",
    # GPT partition tables / disks
    "guid partition table", "gpt partition", "gpt disk", "mbr to gpt", "partition table", "gdisk",
    # Type inference & compilers
    "type inference", "type checker", "type-checker", "hindley-milner",
    # Shell prompts
    "shell prompt", "zsh prompt", "bash prompt", "fish prompt", "powershell prompt", "prompt theme",
    "powerline", "oh my zsh", "oh-my-zsh", "oh my posh", "starship prompt", "powerlevel10k",
    # Test frameworks named after robots
    "robot framework", "robotframework", "robot-framework", "selenium library", "acceptance testing",
    # Gemini protocol, Flux CD, Mistral workflow
    "gemini protocol", "gemini capsule", "gemini server", "gemini browser", "gemtext",
    "flux cd", "fluxcd", "gitops toolkit", "helm controller", "openstack mistral", "mistral workflow",
    # Software "agents" unrelated to AI
    "user-agent", "user agent string", "ssh-agent", "ssh agent", "gpg-agent", "jenkins agent",
    "build agent", "monitoring agent", "zabbix agent", "datadog agent", "telegraf", "puppet agent",
    "teamcity agent", "azure pipelines agent", "real estate agent", "travel agent",
    # Electrical & data "transformers"
    "power transformer", "electrical transformer", "transformer winding", "babel transformer",
    "ts-transformer", "typescript transformer", "json transformer", "xslt",
    # Other homonyms
    "vector graphics", "vector drawing", "vector editor", "svg editor", "vector.dev", "graphite whisper",
    "whisper database", "carbon whisper", "adobe illustrator", "illustrator file",
    "kernel module", "linux kernel", "kernel driver", "operating system kernel", "rag rug", "rag doll",
    "ragdoll physics", "token bucket", "jwt token", "auth token", "oauth token",
    # Spam & abuse
    "airdrop", "memecoin", "meme coin", "pump.fun", "pumpfun", "token presale", "presale", "rug pull",
    "crypto signals", "trading signals", "forex signals", "sniper bot", "mev bot", "arbitrage bot",
    "make money", "passive income", "get rich", "earn money", "money making", "side hustle",
    "nsfw", "porn", "hentai", "nudify", "nudifier", "undress", "deepnude", "deep nude", "erotic",
    "onlyfans", "adult content", "sex chat", "sexting", "girlfriend simulator",
    "free gpt-4", "free gpt4", "free chatgpt api", "free api key", "free openai api", "reverse engineered api",
    "reverse-engineered api", "cookie-based api", "bypass rate limit",
    "leaked system prompts", "leaked prompts", "system prompt leak", "jailbreak prompts", "jailbreak prompt",
    "dan prompt", "dan mode", "uncensor chatgpt", "bypass chatgpt filter", "gpt jailbreak",
    "interview cheat", "cheat on interviews", "interview cheating", "exam cheat", "cheating tool",
    "undetectable ai", "invisible ai", "ai humanizer", "bypass ai detection", "bypass gptzero",
    "aimbot", "game cheat", "wallhack", "captcha solver", "captcha bypass", "solve captcha",
    "account generator", "spam bot", "mass dm", "follower bot", "like bot", "view bot",
]

STRONG_TRAPS = {
    "airdrop", "memecoin", "meme coin", "pump.fun", "pumpfun", "token presale", "presale", "rug pull",
    "sniper bot", "mev bot", "make money", "passive income", "get rich", "earn money", "money making",
    "nsfw", "porn", "hentai", "nudify", "nudifier", "undress", "deepnude", "deep nude", "erotic", "onlyfans",
    "adult content", "sex chat", "sexting", "free gpt-4", "free gpt4", "free chatgpt api",
    "free api key", "free openai api", "reverse engineered api", "reverse-engineered api", "bypass rate limit",
    "leaked system prompts", "leaked prompts", "system prompt leak", "jailbreak prompts", "jailbreak prompt",
    "dan prompt", "dan mode", "uncensor chatgpt", "bypass chatgpt filter", "gpt jailbreak", "interview cheat",
    "cheat on interviews", "interview cheating", "exam cheat", "cheating tool", "undetectable ai", "invisible ai",
    "ai humanizer", "bypass ai detection", "bypass gptzero", "aimbot", "game cheat", "wallhack",
    "captcha solver", "captcha bypass", "solve captcha", "account generator", "spam bot", "mass dm",
    "follower bot", "like bot", "view bot", "crypto signals", "forex signals",
}

# Strong AI vocabulary: phrases that mean AI/ML wherever they appear
STRONG_AI_TERMS_RE = re.compile(
    r"\b("
    r"machine[- ]learning|deep[- ]learning|neural[- ]net(?:work)?s?|artificial[- ]intelligence|"
    r"large[- ]language[- ]models?|llms?|language[- ]models?|foundation[- ]models?|generative[- ]ai|genai|"
    r"gpt-?(?:2|3|3\.5|4|4o|5|oss)|chatgpt|openai|anthropic|claude(?:[- ]code)?|gemini (?:api|models?|pro|flash)|"
    r"llama[- ]?(?:2|3|4)?(?:\.cpp)?|mistral (?:7b|ai|models?)|mixtral|qwen\w*|deepseek\w*|gemma\w*|phi-[234]|"
    r"transformers? (?:models?|architecture)|vision[- ]transformers?|bert|roberta|t5 model|"
    r"diffusion[- ]models?|stable[- ]diffusion|sdxl|comfyui|controlnet|text[- ]to[- ](?:image|video|speech|3d|music|audio)|"
    r"pytorch|tensorflow|keras|jax|hugging ?face|onnx(?:runtime)?|tensorrt|gguf|ggml|vllm|sglang|ollama|"
    r"fine[- ]?tun(?:e|ed|ing)|lora fine[- ]?tuning|qlora|peft|rlhf|dpo|reinforcement[- ]learning|"
    r"retrieval[- ]augmented|rag (?:pipeline|system|application|framework)|vector (?:database|db|store|search)|"
    r"embeddings? models?|text embeddings?|semantic search|ai agents?|llm agents?|agentic|multi[- ]agent|"
    r"model context protocol|mcp servers?|function[- ]calling|tool[- ]calling|prompt engineering|"
    r"computer[- ]vision|object[- ]detection|image[- ]segmentation|semantic segmentation|instance segmentation|"
    r"natural[- ]language[- ]processing|nlp|speech[- ]recognition|speech[- ]to[- ]text|text[- ]to[- ]speech|"
    r"voice[- ]cloning|asr model|tts model|whisper (?:model|asr|transcription)|faster-whisper|ocr|"
    r"yolo(?:v\d+|x)?|detectron2?|segment anything|nerf|gaussian splatting|gans?|generative adversarial|"
    r"variational autoencoders?|autoencoders?|convolutional|cnns?|rnns?|lstms?|attention mechanism|"
    r"self[- ]attention|mixture[- ]of[- ]experts|quantiz(?:ation|ed) models?|model (?:inference|serving|training)|"
    r"inference (?:engine|server|acceleration)|mlops|scikit-learn|sklearn|xgboost|lightgbm|catboost|"
    r"gradient boosting|random forests?|recommender systems?|recommendation (?:system|model)s?|"
    r"graph neural networks?|gnns?|physics[- ]informed neural|neural operators?|embodied ai|"
    r"robot learning|imitation learning|ai assistants?|ai[- ]powered|chatbots?|copilot|"
    r"data science|kaggle|explainable ai|interpretability|ai safety|alignment research|"
    r"federated learning|differential privacy|adversarial (?:attacks?|examples?|robustness)"
    r")\b",
    re.IGNORECASE,
)

TRAP_RE = re.compile(
    r"(?<![a-z0-9])(?:" + "|".join(re.escape(k) for k in TRAP_KEYWORDS) + r")(?![a-z0-9])",
    re.IGNORECASE,
)

# Coursework and throwaway repos, only judged on low-star GitHub repos
HOMEWORK_RE = re.compile(
    r"\b(homework|assignments?|coursework|course ?project|lab ?\d+|hw ?\d+|cs ?\d{3}[a-z]?|ece ?\d{3}|"
    r"my first|practice (?:repo|project)|learning (?:repo|journey)|for practice|bootcamp project|"
    r"final year project|semester project|mini ?project|capstone)\b",
    re.IGNORECASE,
)

# Big developer tools that only mention AI in passing ("now with AI autocomplete")
GENERIC_DEV_RE = re.compile(
    r"\b(web framework|css framework|ui kit|component library|static site generator|note[- ]taking|"
    r"text editor|code editor|terminal emulator|file manager|password manager|"
    r"database client|orm|http client|package manager|build tool|linter|formatter|operating system|"
    r"window manager|desktop environment|game engine)\b",
    re.IGNORECASE,
)


def _url_host(url: str) -> str:
    m = re.match(r"https?://([^/]+)(/[^/]+)?", (url or "").strip().lower())
    if not m:
        return ""
    host = m.group(1)
    return f"{host}{m.group(2)}" if host in ("bitbucket.org", "gitlab.com") and m.group(2) else host


def _norm_text(repo: dict[str, Any]) -> str:
    parts = [
        repo.get("full_name") or "",
        repo.get("description") or "",
        " ".join(repo.get("topics") or []),
        repo.get("readme_snippet") or "",
    ]
    return " ".join(parts).lower()


# Registries whose every entry is an AI model, dataset or app by construction
AI_VERTICALS = {"huggingface", "hfdatasets", "hfspaces", "ollama", "kaggle"}
AI_PLATFORMS = {"huggingface", "hf-datasets", "hf-spaces", "model-hubs"}

# Star floors for GitHub repos found only by broad search (topic / README queries)
# Calibrated on the first full crawl (2026-12-18): a floor of 10 kept 115k GitHub repos and a 46 MB catalog
GITHUB_STAR_FLOOR = 50
GITHUB_STAR_FLOOR_ORG = 10
GITHUB_STAR_FLOOR_PAPER = 5
GITHUB_STAR_FLOOR_AWESOME = 20


def score_ai_relevance(
    repo: dict[str, Any],
    signals: set[str],
    seed_entry: dict[str, Any] | None = None,
    ai_orgs: set[str] | None = None,
) -> tuple[bool, int, str]:
    """
    Decide whether a repo/model/tool from any platform is genuinely open AI software worth listing.
    Returns (accepted, score, reason).
    """
    full_name = (repo.get("full_name") or "").strip()
    lower_name = full_name.lower()
    unprefixed_name = lower_name.split(":", 1)[1] if ":" in lower_name else lower_name
    owner = unprefixed_name.split("/")[0] if "/" in unprefixed_name else ""
    platform = normalize_platform(repo.get("platform") or "github")
    norm_signals = {ns for s in signals if (ns := normalize_source(s))}

    if lower_name in HARD_BLOCKED_REPOS or unprefixed_name in HARD_BLOCKED_REPOS:
        return False, -100, "hard_blocked"

    desc = (repo.get("description") or "").strip()
    topics = {t.lower() for t in (repo.get("topics") or [])}
    text = _norm_text(repo)
    name_words = re.sub(r"[/_\-.]", " ", unprefixed_name)
    head_text = f"{name_words} {desc.lower()} {' '.join(sorted(t.replace('-', ' ') for t in topics))}"

    # Spam and abuse are dropped whatever the source, curated seeds included
    trap_hits = [t.lower() for t in TRAP_RE.findall(head_text)]
    strong_trap = sorted(set(trap_hits) & STRONG_TRAPS)
    if strong_trap and seed_entry is None:
        return False, -60, f"spam:{strong_trap[0]}"

    if seed_entry is not None:
        return True, 120, "seed"

    if repo.get("is_fork"):
        return False, -50, "fork"

    stars = int(repo.get("stars") or 0)
    downloads = int(repo.get("downloads") or 0)
    has_release = bool(repo.get("release_tag"))

    ai_hits = {m.lower() for m in STRONG_AI_TERMS_RE.findall(text)}
    head_ai_hits = {m.lower() for m in STRONG_AI_TERMS_RE.findall(head_text)}
    strict_topic_hits = topics & STRICT_AI_TOPICS
    ambig_topic_hits = topics & AMBIGUOUS_TOPICS
    in_ai_vertical = bool(norm_signals & AI_VERTICALS) or platform in AI_PLATFORMS

    # Homonyms (LoRa radio, GPT partitions, shell prompts...) unless strongly counterbalanced
    if trap_hits and not in_ai_vertical:
        if len(head_ai_hits) < 2 and len(strict_topic_hits - {"gpt", "prompt", "prompts"}) < 2:
            return False, -40, f"trap:{trap_hits[0]}"

    score = 0
    pure_ai_orgs = ({o.lower() for o in ai_orgs} - MEGA_NON_AI_ORGS) if ai_orgs else set()
    is_trusted_ai_org = bool(owner and owner in pure_ai_orgs)
    if is_trusted_ai_org:
        score += 35
    if "org" in norm_signals and owner not in MEGA_NON_AI_ORGS:
        score += 15
    if "joss" in norm_signals:
        score += 15
    if "awesome" in norm_signals:
        score += 15
    if "readme" in norm_signals:
        score += 10
    if norm_signals & {"arxiv", "hfpapers"}:
        score += 20
    if in_ai_vertical:
        score += 40
    if norm_signals & {"pypi", "condaforge", "cran", "julia", "ecosystems", "crates", "npm"}:
        score += 10
    if norm_signals & {"gitlab", "sourceforge", "zenodo", "rsd", "academic"}:
        score += 10

    score += min(60, len(strict_topic_hits) * 20)
    if ambig_topic_hits and not strict_topic_hits:
        score += 5
    score += min(45, len(ai_hits) * 13)

    has_clean_ai_org = is_trusted_ai_org and bool(desc) and not trap_hits
    paper_backed = bool(norm_signals & {"arxiv", "hfpapers", "joss"})

    # Generic awesome lists with no AI evidence
    if ("awesome" in norm_signals or "awesome" in lower_name) and not ai_hits and not strict_topic_hits and not has_clean_ai_org:
        return False, score, "awesome_non_ai"

    # Explicit AI evidence is required outside AI-native registries and trusted AI orgs
    if not ai_hits and not strict_topic_hits and not in_ai_vertical and not has_clean_ai_org:
        reason = "non_github_no_ai_evidence" if platform != "github" else "no_ai_evidence"
        return False, score, reason

    if platform == "github":
        curated = bool(norm_signals & {"seed", "joss"}) or has_clean_ai_org
        # Star floors keep the long tail of empty tutorial repos out
        if not curated:
            if paper_backed:
                floor = GITHUB_STAR_FLOOR_PAPER
            elif "org" in norm_signals:
                floor = GITHUB_STAR_FLOOR_ORG
            elif "awesome" in norm_signals:
                floor = GITHUB_STAR_FLOOR_AWESOME
            else:
                floor = GITHUB_STAR_FLOOR
            if stars < floor:
                return False, score, "below_star_floor"
            if stars < 50 and HOMEWORK_RE.search(head_text):
                return False, score, "homework"
        # A big general developer tool that only mentions AI in passing
        if (
            stars >= 2000
            and not strict_topic_hits
            and len(head_ai_hits) < 2
            and not curated
            and not paper_backed
            and (GENERIC_DEV_RE.search(head_text) or owner in MEGA_NON_AI_ORGS)
        ):
            return False, score, "weak_ai_evidence"
        if stars == 0 and not desc and not has_release and not curated:
            return False, 0, "empty_zero_star"
    else:
        if stars == 0 and downloads == 0 and not desc and not in_ai_vertical:
            return False, 0, "empty_record"

    if score >= 25:
        return True, score, "accepted"
    return False, score, "insufficient_evidence"


# Shared name used by the crawler and merge code ported from OpenBioIndex / OpenChemIndex
score_relevance = score_ai_relevance


# ---------------------------------------------------------------------------
# Multi-Domain & Subfield Classification Rules
# ---------------------------------------------------------------------------

SUBCATEGORY_RULES: dict[str, list[str]] = {
    # 1. LLMs & foundation models
    "open-weight-llms": ["llama", "llama 2", "llama 3", "llama-3", "llama4", "mistral 7b", "mixtral", "qwen", "qwen2", "qwen2.5", "qwen3", "deepseek", "deepseek-v3", "deepseek-r1", "gemma", "phi-3", "phi-4", "falcon", "olmo", "chatglm", "glm-4", "baichuan", "internlm", "yi-34b", "minicpm", "kimi", "gpt-oss", "open-weight", "open weights", "open-source llm", "open llm", "base model", "chat model", "instruct model", "pretrained language model", "foundation model", "reasoning model", "model weights", "model card", "checkpoint"],
    "multimodal-vlms": ["vision-language", "vision language model", "vlm", "vlms", "multimodal llm", "multimodal large language model", "mllm", "llava", "qwen-vl", "qwen2-vl", "internvl", "cogvlm", "minigpt-4", "blip", "blip-2", "clip", "open_clip", "siglip", "flamingo", "idefics", "paligemma", "molmo", "pixtral", "image-text", "visual instruction tuning", "visual question answering", "vqa", "image captioning", "video-llm", "video llm", "omni model", "any-to-any", "multimodal"],
    "llm-finetuning-alignment": ["fine-tuning", "fine tuning", "finetuning", "finetune", "fine-tune", "sft", "supervised fine-tuning", "instruction tuning", "instruction-tuning", "qlora", "peft", "adapter", "adapters", "rlhf", "dpo", "orpo", "kto", "grpo", "ppo for llm", "reward model", "reward modeling", "preference optimization", "trl", "axolotl", "unsloth", "llama-factory", "llamafactory", "torchtune", "openrlhf", "verl", "alignment-handbook", "model merging", "mergekit", "distill", "rl for llm", "reasoning rl", "r1-zero", "lora fine-tuning", "low-rank adaptation"],
    "pretraining-architectures": ["pretraining", "pre-training", "pretrain", "nanogpt", "mingpt", "transformer architecture", "attention is all you need", "mixture of experts", "mixture-of-experts", "moe", "state space model", "state-space model", "mamba", "rwkv", "retnet", "hyena", "linear attention", "long context", "long-context", "context extension", "rope", "rotary embedding", "positional encoding", "scaling laws", "megatron", "gpt-neox", "litgpt", "tinyllama", "small language model", "slm", "knowledge editing", "transformer"],
    "llm-toolkits": ["llm toolkit", "llm library", "llm tools", "llm utilities", "llm application", "llm applications", "llm app", "llm apps", "llm-powered", "llms", "llm", "large language model", "large language models", "language model", "language models", "gpt-4", "openai api", "in-context learning", "hallucination", "llm research", "prompt compression"],
    "embeddings-rerankers": ["embedding", "embeddings", "embedding model", "text embedding", "text embeddings", "sentence embedding", "sentence embeddings", "sentence-transformers", "sentence transformers", "bge", "e5", "gte", "nomic-embed", "jina-embeddings", "instructor embedding", "colbert", "splade", "reranker", "rerank", "reranking", "cross-encoder", "tokenizer", "tokenizers", "tokenization", "bpe", "byte pair encoding", "sentencepiece", "tiktoken", "wordpiece", "mteb", "matryoshka"],
    # 2. Inference, serving & acceleration
    "llm-serving-engines": ["vllm", "sglang", "tgi", "text-generation-inference", "tensorrt-llm", "lmdeploy", "lightllm", "mlc-llm", "exllama", "exllamav2", "aphrodite", "inference server", "inference engine", "serving engine", "llm serving", "llm inference", "high-throughput inference", "continuous batching", "paged attention", "pagedattention", "kv cache", "kv-cache", "prefix caching", "speculative decoding", "disaggregated", "openai-compatible server", "triton inference server", "inference optimization"],
    "local-llm-runtimes": ["llama.cpp", "llamacpp", "llama-cpp", "ollama", "lm studio", "lmstudio", "gpt4all", "koboldcpp", "kobold", "text-generation-webui", "oobabooga", "llamafile", "jan.ai", "localai", "local llm", "local llms", "run llms locally", "locally", "offline llm", "private llm", "self-hosted llm", "desktop app", "on your machine", "cpu inference", "apple silicon", "mlx", "mlx-lm", "msty", "anythingllm", "llama-server"],
    "quantization-compression": ["quantization", "quantize", "quantized", "int4", "int8", "fp8", "fp4", "4-bit", "8-bit", "2-bit", "1-bit", "bitnet", "gptq", "awq", "exl2", "gguf", "bitsandbytes", "hqq", "smoothquant", "autoround", "llm-compressor", "pruning", "sparsity", "sparsegpt", "wanda", "knowledge distillation", "distillation", "model compression", "low-rank", "compression"],
    "compilers-runtimes": ["onnx", "onnxruntime", "onnx runtime", "tensorrt", "openvino", "tvm", "apache tvm", "mlir", "xla", "iree", "torch.compile", "torchinductor", "torchscript", "model format", "safetensors", "ggml", "deep learning compiler", "ml compiler", "graph compiler", "runtime", "inference runtime", "model conversion", "model converter", "executorch", "coreml", "core ml", "tflite", "tensorflow lite", "litert"],
    "gpu-kernels": ["cuda", "cuda kernel", "cuda kernels", "triton", "triton kernels", "flash attention", "flashattention", "flash-attention", "xformers", "cutlass", "cublas", "cudnn", "rocm", "hip", "gpu kernel", "gpu kernels", "fused kernel", "attention kernel", "gemm", "matmul", "liger kernel", "thunderkittens", "tilelang", "deepgemm", "flashinfer", "gpu programming", "tensor cores", "metal kernels", "sycl", "npu", "tpu"],
    "llm-gateways": ["llm gateway", "ai gateway", "api gateway", "llm proxy", "openai proxy", "api proxy", "llm router", "model router", "routing", "litellm", "openrouter", "one-api", "new-api", "unified api", "openai-compatible", "openai compatible", "multiple providers", "100+ llms", "load balancing", "fallbacks", "rate limiting", "api key management", "token usage", "cost tracking", "ai sdk", "llm client", "llm sdk", "provider-agnostic"],
    "edge-mobile-ai": ["edge ai", "edge inference", "on-device", "on device", "mobile", "android", "ios", "iphone", "raspberry pi", "jetson", "microcontroller", "tinyml", "esp32", "arduino", "embedded", "ncnn", "mnn", "paddle-lite", "mediapipe", "webgpu", "webgl", "wasm", "webassembly", "in the browser", "in-browser", "browser-based", "transformers.js", "web-llm", "webllm", "onnxruntime-web", "tensorflow.js", "tfjs"],
    # 3. Agents & applications
    "agent-frameworks": ["agent framework", "agents framework", "ai agent", "ai agents", "llm agent", "llm agents", "autonomous agent", "autonomous agents", "agentic", "agentic ai", "agentic workflow", "multi-agent", "multi agent", "multi-agent system", "langchain", "langgraph", "autogen", "ag2", "crewai", "camel", "metagpt", "autogpt", "babyagi", "smolagents", "pydantic-ai", "openai agents sdk", "agents sdk", "swarm", "agent orchestration", "agent platform", "agent runtime", "agent harness", "react agent", "agent", "agents"],
    "coding-agents": ["coding agent", "coding agents", "code agent", "ai coding", "ai coding assistant", "code assistant", "coding assistant", "copilot", "code completion", "autocomplete", "code generation", "codegen", "code llm", "code model", "swe-agent", "swe-bench", "openhands", "opendevin", "aider", "cline", "roo code", "continue.dev", "tabby", "claude code", "codex cli", "gemini cli", "cursor", "windsurf", "devin", "pull request review", "code review", "ai pair programmer", "vibe coding", "terminal agent", "cli agent", "starcoder", "codellama", "deepseek-coder", "qwen-coder"],
    "rag-knowledge": ["rag", "retrieval-augmented generation", "retrieval augmented generation", "retrieval-augmented", "graphrag", "lightrag", "agentic rag", "llamaindex", "llama index", "haystack", "ragflow", "knowledge base", "knowledge-base", "chat with your documents", "chat with pdf", "chat with your data", "document qa", "question answering over documents", "semantic search", "hybrid search", "retriever", "retrieval", "chunking", "document loader", "ingestion", "enterprise search", "ai search", "search engine", "perplexity", "deep research", "research agent"],
    "mcp-tool-use": ["mcp", "mcp server", "mcp servers", "mcp client", "model context protocol", "fastmcp", "mcp tools", "tool use", "tool calling", "tool-calling", "function calling", "function-calling", "tools for llms", "agent tools", "plugins", "openapi tools", "api integration", "a2a", "agent2agent", "agent-to-agent"],
    "prompting-structured-output": ["prompt engineering", "prompt", "prompts", "prompt template", "prompt templates", "prompt management", "prompt optimization", "prompt library", "system prompt", "dspy", "guidance", "outlines", "instructor", "structured output", "structured outputs", "structured generation", "json schema", "json mode", "constrained decoding", "grammar-constrained", "lmql", "promptflow", "llm programming", "chain of thought", "chain-of-thought", "few-shot prompting", "context engineering"],
    "browser-computer-use": ["browser use", "browser-use", "browser agent", "browser automation", "web agent", "web agents", "computer use", "computer-use", "gui agent", "os agent", "desktop agent", "screen agent", "ui automation", "playwright", "web scraping agent", "operator", "stagehand", "skyvern", "web navigation", "mobile agent", "android agent", "phone agent", "ui-tars", "omniparser"],
    "chat-uis-assistants": ["chat ui", "chatui", "chat interface", "chatbot ui", "web ui", "webui", "open webui", "open-webui", "lobechat", "lobe chat", "librechat", "nextchat", "chatgpt-next-web", "chatbox", "big-agi", "chatgpt clone", "chatgpt alternative", "desktop client", "ai assistant", "personal assistant", "ai chatbot", "chatbot", "chat bot", "discord bot", "telegram bot", "slack bot", "wechat bot", "qq bot", "translation assistant", "writing assistant", "browser extension", "chrome extension", "vscode extension", "obsidian plugin", "raycast"],
    "agent-skills-plugins": ["agent skill", "agent skills", "agent-skills", "claude skill", "claude skills", "claude code skill", "claude code skills", "claude code plugin", "claude code plugins", "claude-code-plugin", "claude code hooks", "codex skill", "codex skills", "codex plugin", "skill.md", "skills.sh", "skillset", "skill pack", "skills marketplace", "plugin marketplace", "subagent", "subagents", "slash command", "slash commands", "dsh-plugin", "dsh plugin", "agent plugin", "agent plugins", "agents.md", "claude.md", "cursor rules", "skills", "skill"],
    "agent-memory-context": ["agent memory", "agent-memory", "ai memory", "memory layer", "memory system", "memory engine", "memory store", "memory for ai agents", "memory for llm", "long-term memory", "long term memory", "persistent memory", "persistent context", "mem0", "memgpt", "letta", "zep", "context engineering", "context management", "context compression", "context window", "session memory", "episodic memory", "memory"],
    "workflow-automation": ["workflow automation", "n8n", "n8n workflows", "dify", "flowise", "langflow", "coze", "low-code", "low code", "no-code", "no code", "no-code ai", "visual workflow", "workflow builder", "workflow engine", "drag-and-drop", "drag and drop", "rpa", "zapier", "make.com", "automation platform", "ai workflow", "ai workflows"],
    # 4. Frameworks & training
    "dl-frameworks-core": ["pytorch", "tensorflow", "keras", "jax", "flax", "mxnet", "paddlepaddle", "paddle", "mindspore", "oneflow", "tinygrad", "candle", "burn", "dfdx", "tch-rs", "libtorch", "deeplearning4j", "dl4j", "flux.jl", "lux.jl", "caffe", "theano", "chainer", "cntk", "deep learning framework", "neural network library", "tensor library", "ml framework"],
    "distributed-training": ["distributed training", "distributed", "data parallel", "data parallelism", "model parallel", "model parallelism", "tensor parallel", "tensor parallelism", "pipeline parallel", "pipeline parallelism", "fsdp", "zero", "deepspeed", "megatron-lm", "colossalai", "colossal-ai", "horovod", "nccl", "multi-gpu", "multi-node", "large-scale training", "torchtitan", "nanotron", "picotron", "ray train", "elastic training", "gradient checkpointing", "mixed precision"],
    "training-utilities": ["pytorch lightning", "lightning", "accelerate", "huggingface transformers", "transformers library", "timm", "fastai", "ignite", "composer", "trainer", "training loop", "callbacks", "model zoo", "pretrained models", "model hub", "torchvision", "torchaudio", "torchtext", "keras-cv", "keras-nlp", "kornia", "optimizer", "optimizers", "learning rate", "lr scheduler", "dataloader", "augmentation", "data augmentation", "albumentations", "weight initialization"],
    "autodiff-numerics": ["autodiff", "automatic differentiation", "autograd", "differentiable programming", "micrograd", "backpropagation", "gradient", "gradients", "tensor", "tensors", "einsum", "einops", "numpy", "cupy", "array library", "linear algebra", "numerical computing", "jit", "functorch", "vmap", "enzyme", "zygote"],
    "automl-hpo": ["automl", "auto-ml", "autokeras", "auto-sklearn", "autogluon", "h2o", "flaml", "tpot", "hyperparameter", "hyperparameters", "hyperparameter tuning", "hyperparameter optimization", "hyperparameter search", "optuna", "hyperopt", "ray tune", "nevergrad", "ax platform", "bayesian optimization", "neural architecture search", "nas"],
    # 5. Classical ML & data science
    "ml-libraries": ["scikit-learn", "sklearn", "machine learning library", "ml library", "mlpack", "shogun", "weka", "smile", "mlr3", "tidymodels", "caret", "mllib", "spark ml", "cuml", "rapids", "linfa", "machine learning algorithms", "algorithms from scratch", "classification", "regression", "clustering", "k-means", "kmeans", "svm", "support vector", "logistic regression", "linear regression", "decision tree", "dimensionality reduction", "pca", "umap", "t-sne", "tsne", "naive bayes", "knn"],
    "gradient-boosting-tabular": ["xgboost", "lightgbm", "catboost", "gradient boosting", "gbdt", "gbm", "boosting", "random forest", "random forests", "decision trees", "tree ensembles", "tabular", "tabular data", "tabular learning", "tabpfn", "tabnet", "structured data", "kaggle"],
    "time-series-forecasting": ["time series", "time-series", "timeseries", "forecasting", "forecast", "prophet", "darts", "sktime", "statsforecast", "neuralforecast", "gluonts", "tsfresh", "chronos", "timesfm", "moirai", "temporal fusion", "arima", "temporal", "demand forecasting", "sensor data"],
    "recommender-systems": ["recommender", "recommender system", "recommender systems", "recommendation", "recommendations", "recommendation system", "recsys", "collaborative filtering", "matrix factorization", "ctr prediction", "click-through", "learning to rank", "ranking", "two-tower", "implicit feedback", "personalization", "torchrec", "recbole", "lightfm", "implicit"],
    "probabilistic-causal": ["probabilistic", "probabilistic programming", "bayesian", "bayesian inference", "pymc", "stan", "pyro", "numpyro", "tensorflow probability", "turing.jl", "gaussian process", "gaussian processes", "gpytorch", "variational inference", "mcmc", "uncertainty", "uncertainty quantification", "conformal prediction", "causal", "causal inference", "causal discovery", "dowhy", "econml", "causalml", "treatment effect", "uplift", "counterfactual"],
    "finance-quant": ["finance", "financial", "fintech", "quantitative finance", "quantitative trading", "algorithmic trading", "trading", "trading bot", "stock", "stocks", "stock market", "stock price prediction", "portfolio optimization", "backtesting", "hedge fund", "credit risk", "credit scoring", "customer churn", "marketing analytics", "business intelligence"],
    "anomaly-detection": ["anomaly detection", "anomaly", "anomalies", "outlier detection", "outlier", "outliers", "novelty detection", "fraud detection", "intrusion detection", "pyod", "isolation forest", "change point", "changepoint", "drift detection", "log anomaly"],
    "feature-engineering-dataprep": ["feature engineering", "feature selection", "feature extraction", "featuretools", "data preprocessing", "preprocessing", "data cleaning", "data wrangling", "imbalanced", "imbalanced-learn", "smote", "encoding", "categorical", "missing values", "imputation", "data validation", "great expectations", "pandas", "polars", "dataframe", "eda", "exploratory data analysis", "profiling", "ydata-profiling", "data visualization"],
    # 6. Computer vision
    "detection-segmentation": ["object detection", "detection", "detector", "yolo", "yolov5", "yolov7", "yolov8", "yolo11", "yolov10", "yolox", "rt-detr", "detr", "dino", "grounding dino", "grounded-sam", "faster r-cnn", "mask r-cnn", "retinanet", "ssd", "mmdetection", "detectron2", "ultralytics", "segmentation", "image segmentation", "semantic segmentation", "instance segmentation", "panoptic", "segment anything", "sam", "sam2", "sam 2", "u-net", "unet", "deeplab", "mmsegmentation", "open-vocabulary", "open vocabulary detection", "oriented bounding box", "small object"],
    "vision-backbones": ["image classification", "classification model", "backbone", "backbones", "resnet", "vit", "vision transformer", "convnext", "efficientnet", "mobilenet", "swin", "swin transformer", "deit", "dinov2", "self-supervised", "self-supervised learning", "contrastive learning", "simclr", "moco", "byol", "masked autoencoder", "mae", "imagenet", "cifar", "mnist", "image recognition", "visual representation", "feature extractor", "mmpretrain"],
    "video-understanding": ["video understanding", "video classification", "action recognition", "action detection", "temporal action", "video analysis", "video analytics", "multi-object tracking", "object tracking", "tracking", "tracker", "mot", "bytetrack", "deepsort", "sort tracker", "video segmentation", "video object segmentation", "optical flow", "raft", "mmaction", "video transformer", "egocentric", "surveillance", "cctv", "people counting", "crowd counting"],
    "3d-vision": ["3d vision", "3d", "nerf", "neural radiance", "neural radiance field", "neural radiance fields", "gaussian splatting", "3d gaussian", "3dgs", "point cloud", "point clouds", "pointnet", "lidar", "depth estimation", "monocular depth", "depth anything", "stereo matching", "multi-view stereo", "mvs", "structure from motion", "sfm", "colmap", "slam", "visual odometry", "3d reconstruction", "mesh", "surface reconstruction", "6d pose", "occupancy", "bev", "open3d", "pytorch3d", "kaolin", "nerfstudio", "dust3r", "mast3r"],
    "ocr-document-ai": ["ocr", "optical character recognition", "text recognition", "text detection", "scene text", "paddleocr", "easyocr", "tesseract", "doctr", "mmocr", "surya", "marker", "nougat", "document ai", "document understanding", "document parsing", "pdf parsing", "pdf extraction", "pdf to markdown", "layout analysis", "layout detection", "table extraction", "table recognition", "handwriting", "handwriting recognition", "license plate", "invoice", "receipt", "docling", "mineru", "unstructured", "olmocr", "formula recognition", "latex ocr"],
    "face-pose-human": ["face recognition", "face detection", "facial recognition", "face", "faces", "facial", "face alignment", "facial landmarks", "insightface", "arcface", "deepface", "face anti-spoofing", "liveness", "pose estimation", "human pose", "body pose", "hand pose", "keypoints", "keypoint detection", "openpose", "mediapipe pose", "mmpose", "rtmpose", "smpl", "human mesh", "motion capture", "mocap", "gesture recognition", "sign language", "gait", "person re-identification", "reid", "re-identification", "emotion recognition", "facial expression", "age estimation", "eye tracking", "gaze"],
    "cv-libraries": ["opencv", "computer vision library", "computer vision", "image processing", "image-processing", "image augmentation", "kornia", "scikit-image", "pillow", "supervision", "roboflow", "fiftyone", "imgaug", "vision toolkit", "camera", "image enhancement", "low-light", "denoising", "dehazing", "deblurring", "image restoration", "image quality", "image retrieval", "image similarity", "visual search"],
    # 7. Generative image & video
    "image-diffusion-models": ["diffusion", "diffusion model", "diffusion models", "stable diffusion", "stable-diffusion", "sdxl", "sd3", "sd 3.5", "flux", "flux.1", "flux.2", "dall-e", "dalle", "imagen", "midjourney", "pixart", "hunyuan-dit", "kolors", "lumina", "sana", "auraflow", "latent diffusion", "ddpm", "ddim", "score-based", "flow matching", "rectified flow", "consistency model", "lcm", "dit", "diffusion transformer", "text-to-image", "text to image", "image generation", "image synthesis", "generative model", "gan", "gans", "stylegan", "biggan", "generative adversarial", "vae", "vq-vae", "vqgan", "autoregressive image", "diffusers"],
    "image-gen-uis-workflows": ["comfyui", "comfy ui", "comfyui custom nodes", "custom nodes", "comfyui-manager", "comfyui node", "comfyui workflow", "stable-diffusion-webui", "stable diffusion webui", "automatic1111", "a1111", "sd webui", "forge", "webui forge", "invokeai", "fooocus", "sd.next", "swarmui", "easy diffusion", "draw things", "krita ai", "krita plugin", "photoshop plugin", "blender plugin", "webui extension", "node-based", "lora training", "kohya", "sd-scripts", "onetrainer", "ai-toolkit", "civitai", "lora", "loras", "checkpoint merger", "prompt generator", "wildcards", "textual inversion", "dreambooth"],
    "video-generation": ["video generation", "text-to-video", "text to video", "image-to-video", "image to video", "video diffusion", "sora", "open-sora", "opensora", "cogvideo", "cogvideox", "hunyuanvideo", "hunyuan video", "wan2.1", "wan 2.1", "wan2.2", "ltx-video", "ltxv", "mochi", "animatediff", "svd", "stable video diffusion", "pyramid flow", "video synthesis", "animation", "animate", "talking face", "lip sync", "lipsync", "wav2lip", "sadtalker", "liveportrait", "motion transfer", "frame interpolation", "rife", "video editing", "video-to-video", "deforum"],
    "image-editing-control": ["controlnet", "control net", "t2i-adapter", "ip-adapter", "ipadapter", "instantid", "pulid", "photomaker", "inpainting", "outpainting", "image editing", "instruction-based editing", "instructpix2pix", "img2img", "image-to-image", "style transfer", "neural style", "super resolution", "super-resolution", "upscaling", "upscaler", "upscale", "esrgan", "real-esrgan", "swinir", "face restoration", "gfpgan", "codeformer", "background removal", "remove background", "rembg", "matting", "colorization", "relighting", "iclight", "virtual try-on", "try-on", "face swap", "faceswap", "roop", "subject-driven", "watermark removal", "object removal", "lama"],
    "3d-avatar-generation": ["text-to-3d", "text to 3d", "image-to-3d", "image to 3d", "3d generation", "3d generative", "3d asset", "3d assets", "mesh generation", "triposr", "trellis", "hunyuan3d", "instantmesh", "zero123", "dreamfusion", "shap-e", "point-e", "score distillation", "sds", "avatar", "avatars", "digital human", "digital humans", "talking head", "talking avatar", "virtual human", "metahuman", "vtuber", "3d human", "gaussian avatar", "texture generation", "scene generation", "world model", "world models"],
    # 8. Speech & audio
    "speech-recognition": ["speech recognition", "speech-to-text", "speech to text", "asr", "automatic speech recognition", "transcription", "transcribe", "transcriber", "subtitles", "subtitle", "captions", "whisper", "faster-whisper", "whisper.cpp", "whisperx", "insanely-fast-whisper", "wav2vec", "wav2vec2", "hubert", "conformer", "kaldi", "espnet", "nemo asr", "funasr", "sensevoice", "paraformer", "vosk", "deepspeech", "speaker diarization", "diarization", "pyannote", "speaker recognition", "speaker verification", "speaker identification", "voice activity detection", "vad", "silero", "keyword spotting", "wake word", "hotword", "dictation"],
    "tts-voice-cloning": ["text-to-speech", "text to speech", "tts", "speech synthesis", "voice synthesis", "vocoder", "hifigan", "hifi-gan", "vits", "bark", "tortoise", "coqui", "xtts", "piper", "kokoro", "f5-tts", "fish speech", "fish-speech", "cosyvoice", "chattts", "gpt-sovits", "sovits", "so-vits-svc", "rvc", "retrieval-based voice conversion", "voice cloning", "voice clone", "voice conversion", "singing voice", "svc", "voice changer", "zero-shot tts", "styletts", "parler-tts", "melotts", "openvoice", "index-tts", "spark-tts", "dia", "orpheus", "sesame", "audiobook"],
    "music-audio-generation": ["music generation", "music", "text-to-music", "text to music", "audio generation", "text-to-audio", "text to audio", "sound generation", "sound effects", "musicgen", "audiocraft", "audioldm", "stable audio", "riffusion", "jukebox", "suno", "yue", "diffrhythm", "song generation", "singing", "midi", "symbolic music", "music transcription", "melody", "beat", "drum", "neural audio codec", "encodec", "audio tokenizer"],
    "voice-agents-realtime": ["voice agent", "voice agents", "voice assistant", "voice ai", "voice chat", "voice chatbot", "speech-to-speech", "speech to speech", "realtime api", "real-time voice", "realtime voice", "spoken dialogue", "full-duplex", "duplex", "moshi", "mini-omni", "glm-4-voice", "pipecat", "livekit agents", "vocode", "conversational voice", "phone agent", "call center", "telephony", "voice interface", "talk to", "speak with"],
    "audio-processing": ["audio processing", "audio", "sound", "speech enhancement", "noise suppression", "noise reduction", "denoise", "dereverberation", "source separation", "music source separation", "stem separation", "demucs", "spleeter", "uvr", "ultimate vocal remover", "vocal remover", "audio classification", "sound classification", "sound event detection", "audio tagging", "audio embeddings", "clap", "librosa", "audio features", "spectrogram", "mel", "audio fingerprinting", "audio super-resolution", "bandwidth extension"],
    # 9. NLP
    "nlp-toolkits": ["nlp", "natural language processing", "nlp library", "nlp toolkit", "spacy", "nltk", "stanza", "flair", "gensim", "allennlp", "fairseq", "hanlp", "jieba", "textblob", "corenlp", "text processing", "lemmatization", "stemming", "pos tagging", "part-of-speech", "dependency parsing", "parsing", "word embeddings", "word2vec", "glove", "fasttext", "topic modeling", "topic modelling", "lda", "bertopic", "text mining", "language detection", "spell checking", "grammar checking", "text normalization", "chinese word segmentation"],
    "text-classification-ner": ["text classification", "text classifier", "document classification", "sentiment analysis", "sentiment", "emotion classification", "intent classification", "intent detection", "spam detection", "toxicity", "hate speech", "fake news", "stance detection", "named entity recognition", "ner", "entity recognition", "sequence labeling", "sequence labelling", "slot filling", "token classification", "zero-shot classification", "setfit", "gliner", "bert classifier", "fine-tuned bert"],
    "machine-translation": ["machine translation", "neural machine translation", "nmt", "translation", "translator", "translate", "multilingual", "cross-lingual", "opus-mt", "marian", "marianmt", "nllb", "m2m100", "seamless", "seamlessm4t", "argos translate", "libretranslate", "opennmt", "sockeye", "subtitle translation", "document translation", "pdf translation", "transliteration", "low-resource languages"],
    "information-extraction-kg": ["information extraction", "relation extraction", "entity linking", "event extraction", "knowledge extraction", "knowledge graph", "knowledge graphs", "kg", "knowledge graph embedding", "kge", "graph rag", "ontology", "triples", "open information extraction", "coreference", "summarization", "text summarization", "summarizer", "question answering", "reading comprehension", "keyphrase extraction", "keyword extraction", "text-to-sql", "nl2sql", "text2sql", "semantic parsing", "table question answering"],
    # 10. RL & robotics
    "rl-algorithms": ["reinforcement learning", "deep reinforcement learning", "rl", "drl", "q-learning", "dqn", "ppo", "sac", "td3", "ddpg", "a2c", "a3c", "trpo", "policy gradient", "actor-critic", "model-based rl", "offline rl", "offline reinforcement learning", "stable-baselines", "stable-baselines3", "sb3", "rllib", "cleanrl", "tianshou", "dopamine", "acme", "rl algorithms", "reward shaping", "exploration", "bandits", "multi-armed bandit", "inverse reinforcement learning", "imitation learning", "behavior cloning", "decision transformer", "dreamer"],
    "rl-environments-sims": ["gymnasium", "openai gym", "gym", "environment", "environments", "rl environment", "simulator", "simulation", "mujoco", "pybullet", "isaac gym", "isaac sim", "isaac lab", "genesis", "brax", "dm_control", "deepmind control", "procgen", "minigrid", "atari", "pettingzoo", "unity ml-agents", "ml-agents", "habitat", "ai2-thor", "carla", "airsim", "webots", "gazebo", "sapien", "maniskill", "meta-world", "sim-to-real", "sim2real", "domain randomization", "physics engine", "benchmark environments"],
    "robot-learning-vla": ["robot learning", "robotics", "robot", "robots", "robotic manipulation", "manipulation", "grasping", "dexterous", "locomotion", "legged robot", "humanoid", "humanoids", "quadruped", "embodied ai", "embodied", "vision-language-action", "vla", "openvla", "pi0", "octo", "rt-1", "rt-2", "diffusion policy", "act policy", "aloha", "lerobot", "teleoperation", "robot foundation model", "ros", "ros2", "moveit", "navigation", "motion planning", "mobile robot", "drone", "uav", "robot arm"],
    "autonomous-driving": ["autonomous driving", "self-driving", "self driving", "autonomous vehicle", "autonomous vehicles", "apollo", "autoware", "openpilot", "end-to-end driving", "end-to-end autonomous driving", "bev perception", "bird's-eye-view", "3d object detection", "lidar detection", "trajectory prediction", "motion forecasting", "occupancy prediction", "lane detection", "traffic sign", "driving simulator", "nuscenes", "waymo", "kitti", "adas"],
    "game-ai-multiagent": ["game ai", "game playing", "games", "game", "chess", "chess engine", "go engine", "alphazero", "alphago", "muzero", "leela", "katago", "nnue", "poker", "self-play", "mcts", "monte carlo tree search", "multi-agent reinforcement learning", "marl", "starcraft", "dota", "minecraft", "mineflayer", "football", "board games", "card games", "npc", "game agents", "arcade", "emergent behavior"],
    # 11. MLOps & infrastructure
    "experiment-tracking": ["experiment tracking", "experiment management", "experiments", "mlflow", "wandb", "weights & biases", "weights and biases", "tensorboard", "aim", "neptune", "comet", "clearml", "sacred", "dvclive", "model registry", "metadata store", "run tracking", "metrics logging", "visualize training"],
    "model-serving-deployment": ["model serving", "model deployment", "deploy models", "deployment", "serving", "bentoml", "seldon", "kserve", "torchserve", "tensorflow serving", "ray serve", "cog", "truss", "modal", "replicate", "inference api", "rest api", "grpc", "fastapi", "gradio", "streamlit", "demo app", "kubernetes", "k8s", "serverless", "gpu cloud", "autoscaling", "skypilot", "dstack", "gpu cluster", "mlops platform"],
    "ml-pipelines-orchestration": ["ml pipeline", "ml pipelines", "machine learning pipeline", "pipeline", "pipelines", "orchestration", "orchestrator", "kubeflow", "metaflow", "zenml", "kedro", "flyte", "airflow", "prefect", "dagster", "argo workflows", "mlops", "ml platform", "feature pipeline", "training pipeline", "ci/cd for ml", "continuous training", "model lifecycle", "ray", "dask", "spark"],
    "vector-databases": ["vector database", "vector databases", "vector db", "vector store", "vectorstore", "vector search", "vector similarity", "similarity search", "nearest neighbor", "nearest neighbors", "approximate nearest neighbor", "ann", "ann search", "faiss", "hnsw", "hnswlib", "annoy", "scann", "milvus", "qdrant", "weaviate", "chroma", "chromadb", "pinecone", "pgvector", "lancedb", "vespa", "marqo", "usearch", "diskann", "embedding database", "embedding store"],
    "data-labeling": ["data labeling", "data labelling", "labeling", "labelling", "annotation", "annotation tool", "data annotation", "image annotation", "text annotation", "label studio", "label-studio", "labelme", "cvat", "doccano", "prodigy", "argilla", "labelimg", "x-anylabeling", "anylabeling", "bounding box annotation", "human feedback", "human-in-the-loop", "crowdsourcing", "weak supervision", "snorkel", "active learning"],
    "feature-stores-versioning": ["feature store", "feature stores", "feast", "hopsworks", "featureform", "data versioning", "dvc", "data version control", "lakefs", "pachyderm", "delta lake", "model versioning", "dataset versioning", "data catalog", "lineage", "data lineage", "reproducibility", "artifact store"],
    "llm-observability": ["llm observability", "observability", "tracing", "llm tracing", "langfuse", "langsmith", "phoenix", "arize", "helicone", "openllmetry", "opentelemetry", "llm monitoring", "monitoring", "model monitoring", "drift", "evidently", "whylogs", "llmops", "prompt tracking", "cost monitoring", "token tracking", "llm analytics", "agent observability", "agentops"],
    # 12. Evaluation & safety
    "benchmarks-evals": ["benchmark", "benchmarks", "benchmarking", "evaluation", "evaluations", "eval", "evals", "evaluate", "evaluation framework", "evaluation harness", "lm-evaluation-harness", "lm eval", "opencompass", "helm", "mmlu", "gsm8k", "humaneval", "arena", "chatbot arena", "leaderboard", "llm-as-a-judge", "llm as a judge", "judge", "ragas", "deepeval", "promptfoo", "trulens", "inspect", "metrics", "test suite", "agent benchmark", "arc-agi"],
    "interpretability-xai": ["interpretability", "interpretable", "explainability", "explainable", "explainable ai", "xai", "explanations", "shap", "lime", "captum", "integrated gradients", "saliency", "grad-cam", "gradcam", "attention visualization", "feature attribution", "attribution", "mechanistic interpretability", "sparse autoencoder", "sparse autoencoders", "sae", "transformerlens", "transformer lens", "nnsight", "circuits", "probing", "activation patching", "steering vectors", "representation engineering", "neuron analysis"],
    "alignment-safety": ["ai safety", "alignment", "ai alignment", "safety", "constitutional ai", "harmlessness", "scalable oversight", "reward hacking", "deception", "sycophancy", "value alignment", "safe rl", "ai governance", "ai policy", "ai ethics", "ethics", "responsible ai", "model cards", "ai risk", "control", "unlearning", "machine unlearning", "watermarking", "watermark", "ai detection", "deepfake detection", "ai-generated text detection", "content provenance", "c2pa"],
    "llm-security-redteam": ["llm security", "ai security", "prompt injection", "jailbreak", "jailbreaks", "jailbreaking", "red teaming", "red-teaming", "red team", "guardrails", "guardrail", "nemo guardrails", "llama guard", "llamaguard", "content moderation", "moderation", "safety classifier", "pii", "pii detection", "data leakage", "secure ai", "llm firewall", "garak", "pyrit", "vulnerability scanner", "adversarial prompts", "model security", "backdoor", "backdoor attack", "data poisoning", "model stealing", "membership inference", "agent security", "mcp security"],
    "fairness-privacy": ["fairness", "fair", "bias", "debiasing", "bias detection", "fairlearn", "aif360", "privacy", "privacy-preserving", "differential privacy", "opacus", "federated learning", "federated", "flower", "fedml", "fate", "pysyft", "secure aggregation", "homomorphic encryption", "secure multi-party", "mpc", "confidential computing", "anonymization", "de-identification"],
    "adversarial-robustness": ["adversarial", "adversarial attack", "adversarial attacks", "adversarial examples", "adversarial training", "adversarial robustness", "robustness", "robust", "certified robustness", "foolbox", "cleverhans", "advertorch", "torchattacks", "art", "adversarial robustness toolbox", "textattack", "evasion attack", "out-of-distribution", "ood detection", "distribution shift", "corruption robustness", "calibration"],
    # 13. Datasets & data engineering
    "pretraining-corpora": ["pretraining data", "pre-training data", "pretraining corpus", "corpus", "corpora", "common crawl", "commoncrawl", "the pile", "redpajama", "fineweb", "dolma", "c4", "refinedweb", "slimpajama", "the stack", "starcoderdata", "web text", "web data", "wikipedia dump", "books corpus", "code dataset", "math dataset", "multilingual corpus", "tokens", "trillion tokens", "data mixture", "dataset", "datasets"],
    "instruction-preference-data": ["instruction dataset", "instruction data", "instruction tuning data", "sft data", "chat dataset", "conversation dataset", "dialogue dataset", "alpaca", "sharegpt", "dolly", "openhermes", "ultrachat", "ultrafeedback", "preference dataset", "preference data", "rlhf dataset", "dpo dataset", "human preference", "reward data", "reasoning traces", "chain-of-thought data", "cot data", "math reasoning data", "function calling dataset", "agent trajectories", "trajectories"],
    "vision-multimodal-datasets": ["image dataset", "image datasets", "vision dataset", "video dataset", "speech dataset", "audio dataset", "multimodal dataset", "image-text pairs", "laion", "coco", "open images", "objects365", "kinetics", "librispeech", "common voice", "voxceleb", "audioset", "captions dataset", "annotated images", "medical images dataset", "satellite imagery", "remote sensing dataset", "driving dataset", "3d dataset", "robotics dataset", "open x-embodiment"],
    "synthetic-data-generation": ["synthetic data", "synthetic dataset", "data generation", "data synthesis", "synthetic data generation", "self-instruct", "evol-instruct", "distilabel", "llm-generated data", "generate training data", "persona", "personas", "simulated data", "sdv", "synthetic data vault", "gretel", "tabular synthesis", "ctgan"],
    "data-collection-tools": ["web scraping", "web scraper", "scraper", "crawler", "web crawler", "crawl4ai", "firecrawl", "jina reader", "trafilatura", "html to markdown", "llm-ready", "deduplication", "dedup", "near-duplicate", "minhash", "data filtering", "quality filtering", "datatrove", "data-juicer", "nemo curator", "data processing", "dataset tools", "datasets library", "webdataset", "streaming datasets", "pdf to text", "document ingestion"],
    # 14. Graph ML & AI for science
    "graph-neural-networks": ["graph neural network", "graph neural networks", "gnn", "gnns", "graph learning", "graph representation learning", "graph embedding", "graph embeddings", "node classification", "link prediction", "graph classification", "pytorch geometric", "pyg", "dgl", "deep graph library", "spektral", "graph transformer", "graph convolutional", "gcn", "gat", "graphsage", "message passing", "geometric deep learning", "equivariant", "e3nn", "knowledge graph completion", "temporal graph", "heterogeneous graph", "graph mining", "node2vec", "deepwalk"],
    "scientific-ml": ["physics-informed", "physics informed", "pinn", "pinns", "neural operator", "neural operators", "fourier neural operator", "fno", "deeponet", "neural ode", "neural odes", "neural differential equations", "scientific machine learning", "sciml", "surrogate model", "surrogate modeling", "pde", "partial differential equations", "differentiable physics", "deepxde", "physicsnemo", "symbolic regression", "pysr", "equation discovery", "sindy", "operator learning", "neural fields", "implicit neural representation", "hamiltonian neural network", "koopman"],
    "chemistry-materials-ml": ["chemistry", "computational chemistry", "quantum chemistry", "cheminformatics", "molecular", "molecule", "molecules", "molecular dynamics", "molecular generation", "molecular property prediction", "drug discovery", "drug design", "retrosynthesis", "materials", "materials science", "materials informatics", "crystal", "crystal structure", "crystals", "catalysis", "interatomic potential", "interatomic potentials", "machine learning potential", "neural network potential", "force field", "force fields", "mlip", "dft", "density functional theory", "rdkit", "smiles", "docking", "battery", "polymer", "spectroscopy", "nmr"],
    "biology-health-ml": ["protein", "proteins", "protein structure", "protein folding", "protein design", "protein language model", "alphafold", "genomics", "genome", "dna", "rna", "single-cell", "scrna-seq", "biology", "computational biology", "bioinformatics", "biomedical", "neuroscience", "medical", "medicine", "medical imaging", "medical image", "healthcare", "health", "clinical", "radiology", "pathology", "histopathology", "mri", "ct scan", "x-ray", "ultrasound", "ecg", "eeg", "cancer", "tumor", "diagnosis", "patient", "ehr", "electronic health records"],
    "weather-earth-ml": ["weather", "weather forecasting", "weather prediction", "climate", "climate change", "atmospheric", "ocean", "earth observation", "earth science", "remote sensing", "satellite", "satellite imagery", "geospatial", "hydrology", "flood", "wildfire", "air quality", "seismic", "seismology", "geoscience", "agriculture", "crop", "land cover"],
    "ai-for-science-domains": ["ai for science", "ai4science", "ai4s", "ai scientist", "scientific discovery", "scientific research", "astronomy", "astrophysics", "physics", "particle physics", "high energy physics", "quantum", "quantum machine learning", "quantum computing", "math", "mathematics", "theorem proving", "theorem prover", "lean", "lean4", "formal verification", "mathematical reasoning"],
    # 15. General, learning & paper code
    "courses-tutorials": ["course", "courses", "tutorial", "tutorials", "lecture", "lectures", "lecture notes", "book", "books", "textbook", "handbook", "guide", "guides", "cookbook", "recipes", "notebooks", "jupyter notebooks", "examples", "learn", "learning path", "roadmap", "from scratch", "zero to hero", "step by step", "beginner", "beginners", "interview questions", "cheatsheet", "cheat sheet", "cs229", "cs231n", "cs224n", "d2l", "dive into deep learning", "workshop", "bootcamp", "study notes", "exercises", "hands-on"],
    "awesome-lists": ["awesome", "awesome list", "awesome-list", "curated list", "curated", "list of", "collection of", "resources", "resource list", "directory", "catalog", "catalogue", "papers list", "paper list", "reading list", "survey", "a survey", "compilation"],
    "paper-implementations": ["official implementation", "official pytorch implementation", "official code", "official repository", "code for the paper", "code for paper", "implementation of", "pytorch implementation", "tensorflow implementation", "jax implementation", "reproduction", "reproduce", "re-implementation", "reimplementation", "unofficial implementation", "paper", "arxiv", "neurips", "icml", "iclr", "cvpr", "iccv", "eccv", "acl", "emnlp", "naacl", "aaai", "ijcai", "kdd", "sigir", "icra", "corl", "interspeech", "icassp", "miccai"],
    "general-ai-tools": ["ai", "artificial intelligence", "ai tool", "ai tools", "ai-powered", "ai powered", "machine learning", "deep learning", "neural network", "neural networks", "model", "models", "ai app", "ai application", "generative ai", "genai", "openai", "chatgpt", "gpt", "llm-powered", "intelligent", "smart"],
}

SUBCATEGORY_PATTERNS: dict[str, list[tuple[str, re.Pattern[str]]]] = {
    sub_id: [
        (kw, re.compile(rf"(?<![a-z0-9]){re.escape(kw.lower())}(?![a-z0-9])"))
        for kw in keywords
    ]
    for sub_id, keywords in SUBCATEGORY_RULES.items()
}

# Keywords that are only trusted as exact topics or in the name (too generic or homonymous for free text)
TOPIC_ONLY_KEYWORDS = {
    "ai", "model", "models", "gpt", "intelligent", "smart", "rl", "gym", "game", "games", "environment",
    "environments", "simulation", "simulator", "robot", "robots", "robotics", "ros", "ros2", "navigation",
    "drone", "uav", "control", "safety", "fair", "bias", "robust", "robustness", "art", "ann",
    "kg", "sam", "dino", "mot", "raft", "mae", "ssd", "gat", "gcn", "sae", "lime", "aim",
    "comet", "cog", "modal", "replicate", "triton", "forge", "marker", "surya", "unstructured", "inspect",
    "helm", "judge", "arena", "metrics", "pipeline", "pipelines", "orchestration",
    "ray", "dask", "spark", "kubernetes", "k8s", "serverless", "fastapi", "gradio", "streamlit", "rest api",
    "grpc", "deployment", "serving", "monitoring", "tracing", "observability", "drift", "phoenix", "operator",
    "playwright", "skills", "plugins", "api integration", "prompt", "prompts", "guidance", "outlines",
    "instructor", "routing", "load balancing", "fallbacks", "rate limiting", "token usage", "mobile",
    "android", "ios", "iphone", "embedded", "arduino", "esp32", "raspberry pi", "wasm", "webassembly",
    "webgl", "cuda", "rocm", "hip", "npu", "tpu", "sycl", "gemm", "matmul", "runtime", "jit", "enzyme",
    "zygote", "numpy", "tensor", "tensors", "gradient", "gradients", "zero", "lightning", "accelerate",
    "trainer", "callbacks", "optimizer", "optimizers", "learning rate", "augmentation", "candle", "burn",
    "paddle", "caffe", "flux", "diffusion", "dit", "svd", "sds", "lcm", "lama", "roop", "dia", "orpheus",
    "sesame", "bark", "tortoise", "piper", "kokoro", "clap", "mel", "uvr", "beat", "drum", "melody",
    "music", "midi", "singing", "audio", "sound", "duplex", "moshi", "vad", "silero", "parsing", "lda",
    "glove", "marian", "seamless", "translate", "translation", "translator", "multilingual", "ontology",
    "triples", "summarization", "lean", "math", "finance", "trading", "legal", "quantum", "physics",
    "fluid", "cfd", "satellite", "weather", "climate", "biology", "chemistry", "molecular", "molecule",
    "molecules", "materials", "crystal", "alphafold", "protein", "proteins", "medical", "healthcare", "clinical",
    "radiology", "pathology", "ecg", "eeg", "genomics", "astronomy", "agriculture", "seismic",
    "course", "courses", "tutorial", "tutorials", "lecture", "lectures", "book", "books", "guide", "guides",
    "examples", "learn", "notebooks", "roadmap", "beginner", "beginners", "workshop", "bootcamp",
    "exercises", "hands-on", "resources", "directory", "catalog", "catalogue", "curated", "survey",
    "compilation", "paper", "arxiv", "acl", "kdd", "aaai", "reproduce",
    "tokens", "corpus", "health", "genome", "dna", "rna", "patient", "cancer", "ocean", "crop", "flood", "geospatial", "crystals", "polymer", "battery", "docking", "smiles", "dft", "nmr", "mathematics", "stock", "stocks", "financial", "tumor", "diagnosis", "medicine", "x-ray", "ultrasound", "mri", "coco", "imagenet", "cifar", "mnist", "persona", "personas", "scraper", "crawler",
    "face", "faces", "facial", "gait", "gaze", "liveness", "reid", "invoice", "receipt",
    "mesh", "3d", "bev", "occupancy", "lidar", "tracking", "tracker", "detection", "detector", "backbone",
    "backbones", "camera", "denoising", "animation", "animate", "avatar", "avatars", "lora", "loras",
    "checkpoint", "base model", "chat model", "locally", "desktop app", "on your machine", "kobold",
    "mlx", "compression", "low-rank", "sparsity", "pruning", "distill", "adapter", "adapters", "rope",
    "slm", "moe", "sentiment", "toxicity", "watermark", "pii",
    "moderation", "backdoor", "federated", "flower", "fate", "mpc", "calibration",
    "dalle", "imagen", "sana", "lumina", "kolors", "mochi", "sora", "ethics", "deception",
    "unlearning", "eval", "evals", "evaluate", "evaluation", "evaluations", "benchmark",
    "benchmarks", "benchmarking", "telephony", "call center", "talk to", "speak with",
    "temporal", "forecast", "ranking", "personalization", "implicit", "uncertainty", "causal", "outlier",
    "outliers", "anomaly", "anomalies", "encoding", "categorical", "pandas", "polars", "dataframe",
    "eda", "profiling", "data visualization", "classification", "regression", "clustering", "pca",
    "knn", "tabular", "boosting", "kaggle", "structured data", "sensor data", "nas", "h2o", "stan",
    "pyro", "bayesian", "probabilistic", "ner", "camel", "swarm", "letta", "dify", "n8n",
    "low-code", "react agent", "cursor", "windsurf", "devin", "tabby", "chatbot", "chat bot",
    "discord bot", "telegram bot", "slack bot", "wechat bot", "qq bot", "browser extension",
    "chrome extension", "vscode extension", "obsidian plugin", "raycast", "web ui", "webui", "retrieval",
    "retriever", "chunking", "ingestion", "search engine", "rag", "mcp", "a2a", "openrouter",
    "multiple providers", "provider-agnostic", "ai sdk", "llm client", "llm sdk", "hnsw", "chroma",
    "vespa", "annoy", "labeling", "labelling", "annotation", "prodigy", "feast", "dvc", "lineage", "memory", "skill", "coze", "zep", "subagent", "subagents", "context window", "llm", "llms",
    "artifact store", "delta lake", "multimodal", "clip", "blip", "embedding", "embeddings", "bge", "e5",
    "gte", "colbert", "bpe", "falcon", "kimi", "olmo", "qwen", "gemma", "deepseek", "llama", "agent",
    "agents", "transformer", "distributed", "experiments", "dataset", "datasets", "apollo", "genesis",
    "habitat", "octo", "acme", "dopamine", "exploration", "manipulation", "locomotion", "embodied",
    "chess", "poker", "football", "npc", "arcade", "minecraft", "dota", "starcraft", "leela",
    "playwright", "web data", "web text", "data processing", "trajectories", "alpaca", "dolly",
    "c4", "the pile", "the stack", "kinetics", "smile", "weka", "caret", "shogun", "rapids", "darts",
    "prophet", "chronos", "implicit feedback", "subtitles", "subtitle", "captions", "transcribe",
    "kaldi", "vosk", "pi0", "rt-1", "rt-2", "aloha", "trellis", "mvs", "sfm", "slam", "colmap", "art",
    "zero", "composer", "ignite", "supervision", "weak supervision", "neptune", "sacred", "truss", "seldon", "skypilot", "dstack",
}

# Naming the framework, model family or vendor a project uses does not make the project one: a topic
# such as "pytorch" on an image classifier is a mention. These keywords score fully only in the name.
MENTION_KEYWORDS = {
    "pytorch", "tensorflow", "keras", "jax", "flax", "mxnet", "paddlepaddle", "mindspore", "caffe", "theano",
    "llama", "llama 2", "llama 3", "llama-3", "qwen", "qwen2", "qwen2.5", "qwen3", "deepseek", "deepseek-v3", "deepseek-r1",
    "gemma", "kimi", "mixtral", "mistral 7b", "chatglm", "gpt-oss", "minicpm", "foundation model",
    "openai", "chatgpt", "gpt", "langchain", "langgraph", "ollama", "numpy", "pandas", "opencv", "scikit-learn", "sklearn",
    "transformer", "llm", "llms", "large language model", "large language models", "language model", "language models",
    "agent", "agents", "ai agent", "ai agents", "agentic", "agentic ai", "cuda", "docker", "fastapi", "gradio", "streamlit",
    "openai-compatible", "openai compatible", "multimodal", "tool calling", "function calling", "ios", "android", "mobile",
}
MENTION_TOPIC_POINTS = 1.5
MENTION_TEXT_POINTS = 1.0
# However many frameworks are mentioned, mentions alone stay below SUBFIELD_MIN_POINTS
MENTION_CAP = 1.9
# A subfield must hold its own against the best one, or every passing mention becomes a label
SUBFIELD_MIN_POINTS = 2.0
SUBFIELD_MIN_SHARE = 0.3

_FALLBACK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("generative-media", re.compile(r"(?<![a-z0-9])(stable diffusion|diffusion\w*|comfyui|text-to-image|image generat\w*|text-to-video|video generat\w*)(?![a-z0-9])")),
    ("speech-audio", re.compile(r"(?<![a-z0-9])(speech\w*|voice\w*|tts|asr|whisper|audio|music)(?![a-z0-9])")),
    ("agents-apps", re.compile(r"(?<![a-z0-9])(agents?|agentic|chatbots?|assistants?|rag|mcp|copilot|prompts?)(?![a-z0-9])")),
    ("computer-vision", re.compile(r"(?<![a-z0-9])(vision|image\w*|video\w*|detection|segmentation|ocr|camera|yolo\w*|3d)(?![a-z0-9])")),
    ("llm-foundation", re.compile(r"(?<![a-z0-9])(llms?|language models?|gpt\w*|chatgpt|transformers?|fine-?tun\w*|llama\w*|qwen\w*)(?![a-z0-9])")),
    ("inference-serving", re.compile(r"(?<![a-z0-9])(inference|serving|quantiz\w*|onnx|cuda|gpu\w*|deploy\w*)(?![a-z0-9])")),
    ("rl-robotics", re.compile(r"(?<![a-z0-9])(reinforcement learning|robot\w*|embodied|driving|game\w*)(?![a-z0-9])")),
    ("nlp", re.compile(r"(?<![a-z0-9])(nlp|text\w*|language|translat\w*|sentiment|ner)(?![a-z0-9])")),
    ("classical-ml", re.compile(r"(?<![a-z0-9])(regression|classification|cluster\w*|forecast\w*|time series|tabular|recommend\w*|data science)(?![a-z0-9])")),
    ("mlops-data", re.compile(r"(?<![a-z0-9])(mlops|pipelines?|tracking|monitoring|vector\w*|annotation|labell?ing)(?![a-z0-9])")),
    ("datasets-data", re.compile(r"(?<![a-z0-9])(datasets?|corpus|corpora|benchmark data)(?![a-z0-9])")),
    ("graph-science-ml", re.compile(r"(?<![a-z0-9])(graph\w*|molecul\w*|protein\w*|physics|scientific|medical|weather)(?![a-z0-9])")),
    ("dl-frameworks", re.compile(r"(?<![a-z0-9])(pytorch|tensorflow|keras|jax|framework|training)(?![a-z0-9])")),
]


# arXiv categories (kept as "arxiv-<cat>" pseudo-topics on records found via paper abstracts)
ARXIV_SUBCATEGORY: dict[str, str] = {
    "cs.cl": "nlp-toolkits",
    "cs.cv": "vision-backbones",
    "cs.lg": "paper-implementations",
    "cs.ai": "paper-implementations",
    "cs.ne": "paper-implementations",
    "stat.ml": "probabilistic-causal",
    "cs.ro": "robot-learning-vla",
    "cs.sd": "audio-processing",
    "eess.as": "speech-recognition",
    "eess.iv": "cv-libraries",
    "cs.ir": "recommender-systems",
    "cs.ma": "agent-frameworks",
    "cs.gr": "3d-avatar-generation",
    "cs.cr": "llm-security-redteam",
    "cs.hc": "chat-uis-assistants",
    "cs.se": "coding-agents",
    "hf.papers": "paper-implementations",
}


def arxiv_topic(category: str) -> str:
    cat = category.strip().lower()
    return "arxiv-" + cat.replace(".", "-")


_ARXIV_TOPIC_TO_SUB = {arxiv_topic(k): v for k, v in ARXIV_SUBCATEGORY.items()}


# When no keyword fires, the hosting registry or a well-known owner says more than the generic fallback
_PLATFORM_PRIORS: list[tuple[str, tuple[str, str]]] = [
    ("ollama:", ("llm-foundation", "open-weight-llms")),
    ("hf-datasets:", ("datasets-data", "other-datasets")),
    ("hf-spaces:", (FALLBACK_DOMAIN, FALLBACK_SUBCATEGORY)),
    ("comfyanonymous/", ("generative-media", "image-gen-uis-workflows")),
    ("comfy-org/", ("generative-media", "image-gen-uis-workflows")),
    ("ltdrdata/", ("generative-media", "image-gen-uis-workflows")),
    ("kijai/", ("generative-media", "image-gen-uis-workflows")),
    ("modelcontextprotocol/", ("agents-apps", "mcp-tool-use")),
    ("langchain-ai/", ("agents-apps", "agent-frameworks")),
    ("run-llama/", ("agents-apps", "rag-knowledge")),
    ("vllm-project/", ("inference-serving", "llm-serving-engines")),
    ("ggml-org/", ("inference-serving", "local-llm-runtimes")),
    ("open-mmlab/", ("computer-vision", "cv-libraries")),
    ("ultralytics/", ("computer-vision", "detection-segmentation")),
    ("farama-foundation/", ("rl-robotics", "rl-environments-sims")),
    ("huggingface/", ("dl-frameworks", "training-utilities")),
]


def _platform_prior(full_name: str, url: str) -> tuple[str, str] | None:
    for prefix, prior in _PLATFORM_PRIORS:
        if full_name.startswith(prefix):
            return prior
    if full_name.startswith(("hf:", "huggingface:")):
        return (FALLBACK_DOMAIN, FALLBACK_SUBCATEGORY)
    if full_name.startswith("kaggle:"):
        return ("llm-foundation", "open-weight-llms")
    return None


HF_PIPELINE_SUBCATEGORY: dict[str, tuple[str, str]] = {
    "text-generation": ("llm-foundation", "open-weight-llms"),
    "text2text-generation": ("llm-foundation", "open-weight-llms"),
    "conversational": ("llm-foundation", "open-weight-llms"),
    "image-text-to-text": ("llm-foundation", "multimodal-vlms"),
    "visual-question-answering": ("llm-foundation", "multimodal-vlms"),
    "video-text-to-text": ("llm-foundation", "multimodal-vlms"),
    "any-to-any": ("llm-foundation", "multimodal-vlms"),
    "image-to-text": ("llm-foundation", "multimodal-vlms"),
    "feature-extraction": ("llm-foundation", "embeddings-rerankers"),
    "sentence-similarity": ("llm-foundation", "embeddings-rerankers"),
    "text-ranking": ("llm-foundation", "embeddings-rerankers"),
    "fill-mask": ("nlp", "nlp-toolkits"),
    "text-classification": ("nlp", "text-classification-ner"),
    "token-classification": ("nlp", "text-classification-ner"),
    "zero-shot-classification": ("nlp", "text-classification-ner"),
    "translation": ("nlp", "machine-translation"),
    "summarization": ("nlp", "information-extraction-kg"),
    "question-answering": ("nlp", "information-extraction-kg"),
    "table-question-answering": ("nlp", "information-extraction-kg"),
    "text-to-image": ("generative-media", "image-diffusion-models"),
    "unconditional-image-generation": ("generative-media", "image-diffusion-models"),
    "image-to-image": ("generative-media", "image-editing-control"),
    "text-to-video": ("generative-media", "video-generation"),
    "image-to-video": ("generative-media", "video-generation"),
    "text-to-3d": ("generative-media", "3d-avatar-generation"),
    "image-to-3d": ("generative-media", "3d-avatar-generation"),
    "automatic-speech-recognition": ("speech-audio", "speech-recognition"),
    "voice-activity-detection": ("speech-audio", "speech-recognition"),
    "text-to-speech": ("speech-audio", "tts-voice-cloning"),
    "text-to-audio": ("speech-audio", "music-audio-generation"),
    "audio-to-audio": ("speech-audio", "audio-processing"),
    "audio-classification": ("speech-audio", "audio-processing"),
    "audio-text-to-text": ("speech-audio", "voice-agents-realtime"),
    "object-detection": ("computer-vision", "detection-segmentation"),
    "image-segmentation": ("computer-vision", "detection-segmentation"),
    "mask-generation": ("computer-vision", "detection-segmentation"),
    "zero-shot-object-detection": ("computer-vision", "detection-segmentation"),
    "image-classification": ("computer-vision", "vision-backbones"),
    "zero-shot-image-classification": ("computer-vision", "vision-backbones"),
    "image-feature-extraction": ("computer-vision", "vision-backbones"),
    "depth-estimation": ("computer-vision", "3d-vision"),
    "keypoint-detection": ("computer-vision", "face-pose-human"),
    "video-classification": ("computer-vision", "video-understanding"),
    "document-question-answering": ("computer-vision", "ocr-document-ai"),
    "reinforcement-learning": ("rl-robotics", "rl-algorithms"),
    "robotics": ("rl-robotics", "robot-learning-vla"),
    "tabular-classification": ("classical-ml", "gradient-boosting-tabular"),
    "tabular-regression": ("classical-ml", "gradient-boosting-tabular"),
    "time-series-forecasting": ("classical-ml", "time-series-forecasting"),
    "graph-ml": ("graph-science-ml", "graph-neural-networks"),
}


def _hf_pipeline_prior(repo: dict[str, Any]) -> tuple[str, str] | None:
    """Hugging Face pipeline tags are a reliable primary signal for model records."""
    pipeline = str(repo.get("pipeline_tag") or "").lower()
    if not pipeline:
        for t in repo.get("topics") or []:
            t = str(t).lower()
            if t.startswith("pipeline-"):
                pipeline = t[len("pipeline-"):]
                break
    if not pipeline:
        return None
    return HF_PIPELINE_SUBCATEGORY.get(pipeline)


# ---------------------------------------------------------------------------
# Hugging Face records: tags describe file formats and libraries as often as they describe the task
# ---------------------------------------------------------------------------

# Present on nearly every upload, or implied by the library: no evidence about what a model is for
HF_FORMAT_TAGS = {
    "safetensors", "transformers", "pytorch", "tf", "jax", "tensorboard", "diffusers", "onnx", "gguf", "openvino", "coreml",
    "text-generation-inference", "text-embeddings-inference", "endpoints-compatible", "custom-code", "conversational",
    "model-index", "eval-results", "feature-extraction", "generated-from-trainer", "autotrain-compatible", "rust", "tflite",
    "peft", "lora", "loras", "adapter", "diffusion-single-file", "checkpoint", "region-us", "arxiv", "quantized", "4-bit", "8-bit",
    "fp8", "bitsandbytes", "compressed-tensors", "imatrix", "mlx", "merge", "mergekit", "unsloth", "trl", "sft", "dataset",
    "space", "demo", "mcp-server", "mcp-server-track", "sdk-gradio", "sdk-static", "sdk-docker", "sdk-streamlit", "moe", "ai",
    "library", "template-sd-lora", "text2text-generation", "uncensored", "abliterated", "tokenizers", "text-generation",
}
_HF_QUANT_RE = re.compile(r"(?:^|[-_. /])(gguf|awq|gptq|exl2|exl3|fp8|int4|int8|4bit|8bit|nf4|bnb|mlx|w4a16|mxfp4|q4|q8)(?:$|[-_. ])", re.I)
_HF_FORMAT_NAME_RE = re.compile(r"(?:^|[-_. /])(onnx|openvino|coreml|tflite|tensorrt|litert|executorch)(?:$|[-_. ])", re.I)
_HF_CODER_RE = re.compile(r"(?:coder?|codellama|starcoder|swe)(?:$|[-_. 0-9v])", re.I)
_HF_LORA_RE = re.compile(r"(?:^|[-_. /])(?:q?lora|adapter|dpo|rlhf|orpo|grpo)s?(?:$|[-_. ])", re.I)
_HF_LLM_FAMILY_RE = re.compile(
    r"(?<![a-z])(llama|mistral|mixtral|qwen|deepseek|gemma|phi|falcon|glm|chatglm|internlm|yi|gpt|opt|bloom|mpt|olmo|"
    r"granite|command-r|nemotron|minimax|kimi|hermes|vicuna|zephyr|rwkv|mamba|jamba|exaone|ernie|hunyuan|seed-oss|smollm|lfm)", re.I)


def _hf_model_prior(repo: dict[str, Any]) -> tuple[str, str] | None:
    """Task of a Hugging Face model without a usable pipeline tag, from its libraries and name."""
    tags = {str(t).lower() for t in (repo.get("topics") or [])}
    name = str(repo.get("full_name") or "").split("/", 1)[-1]
    if tags & {"diffusers", "stable-diffusion", "stable-diffusion-xl", "flux", "diffusion-single-file", "comfyui", "text-to-image"}:
        return ("generative-media", "image-diffusion-models")
    if tags & {"sentence-transformers", "sentence-similarity"}:
        return ("llm-foundation", "embeddings-rerankers")
    if "kernels" in tags:
        return ("inference-serving", "gpu-kernels")
    if tags & {"timm"}:
        return ("computer-vision", "vision-backbones")
    if tags & {"nemo", "espnet", "whisper", "wav2vec2"}:
        return ("speech-audio", "speech-recognition")
    if tags & {"llama", "mistral", "mixtral", "qwen2", "qwen3", "gemma2", "gemma3", "phi3", "gpt2", "gpt-neox", "text-generation", "conversational"} or _HF_LLM_FAMILY_RE.search(name):
        return ("llm-foundation", "open-weight-llms")
    return None


# Spaces rarely carry task tags: the title usually names the model behind the demo
HF_SPACE_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("benchmarks-evals", re.compile(r"leaderboard|arena|benchmark|\bevals?\b", re.I)),
    ("video-generation", re.compile(r"video|\bwan ?-?2|\bltx|animate|lip-?sync|talking|motion|\bfilm\b", re.I)),
    ("3d-avatar-generation", re.compile(r"\b3d|\bmesh|trellis|hunyuan3d|avatar|gaussian|splat", re.I)),
    ("tts-voice-cloning", re.compile(r"\btts\b|voice|text[- ]to[- ]speech|kokoro|xtts|\brvc\b", re.I)),
    ("music-audio-generation", re.compile(r"music|song|\baudio|sound|melod|jukebox", re.I)),
    ("speech-recognition", re.compile(r"whisper|transcri|\basr\b|speech|subtitle", re.I)),
    ("ocr-document-ai", re.compile(r"\bocr\b|document|\bpdf|docling", re.I)),
    ("image-editing-control", re.compile(r"upscal|inpaint|outpaint|background|\bedit|restor|try-?on|face ?swap|controlnet|relight|coloriz|style transfer|enhanc", re.I)),
    ("detection-segmentation", re.compile(r"segment|detect|\bsam ?[23]?\b|yolo|\bdepth", re.I)),
    ("multimodal-vlms", re.compile(r"\bvl\b|-vl|vision|caption|llava|\bvqa|image[- ]to[- ](?:text|prompt|story)|joycaption", re.I)),
    ("image-diffusion-models", re.compile(r"diffusion|\bsdxl|\bsd ?[1-5x]|flux|\bimage|\bimg|cascade|picture|photo|\blora|text[- ]to[- ]image|dalle|midjourney|kolors|anime|\bart\b|logo|portrait|poster|generate images", re.I)),
    ("coding-agents", re.compile(r"cod(?:e|er|ing)\b|website|web ?dev|\bhtml", re.I)),
    ("rag-knowledge", re.compile(r"\brag\b|search|research|papers?\b", re.I)),
]


def _hf_space_prior(repo: dict[str, Any]) -> tuple[str, str] | None:
    title = str(repo.get("full_name") or "").split("/", 1)[-1].replace("_", " ").replace("-", " ")
    text = f"{title} {re.sub(r'[(]uses [^)]*[)]?', ' ', str(repo.get('description') or ''))}"
    for sub, pat in HF_SPACE_RULES:
        if pat.search(text):
            return (SUBCATEGORY_LIST[SUBCATEGORY_INDEX[sub]]["domain_id"], sub)
    if _HF_LLM_FAMILY_RE.search(text) or re.search(r"\bchat|\bllm|assistant|playground", text, re.I):
        return ("agents-apps", "chat-uis-assistants")
    return None


# Labels that describe repositories or corpora, not a model or a demo
_HF_NOT_FOR_MODELS = {"awesome-lists", "courses-tutorials", "paper-implementations", "general-ai-tools"}


def _classify_hf_model(repo: dict[str, Any], sub_scores: dict[str, float]) -> None:
    """Pipeline tag decides; the name adds format, coding and adapter facets."""
    name = str(repo.get("full_name") or "").split(":", 1)[-1]
    prior = _hf_pipeline_prior(repo) or _hf_model_prior(repo)
    if prior:
        sub_scores[prior[1]] = sub_scores.get(prior[1], 0) + 9.0
    if _HF_QUANT_RE.search(name):
        sub_scores["quantization-compression"] = sub_scores.get("quantization-compression", 0) + 5.0
    if _HF_FORMAT_NAME_RE.search(name):
        sub_scores["compilers-runtimes"] = sub_scores.get("compilers-runtimes", 0) + 5.0
    if prior and prior[1] == "open-weight-llms" and _HF_CODER_RE.search(name):
        sub_scores["coding-agents"] = sub_scores.get("coding-agents", 0) + 4.0
    if prior and prior[0] == "llm-foundation" and _HF_LORA_RE.search(name):
        sub_scores["llm-finetuning-alignment"] = sub_scores.get("llm-finetuning-alignment", 0) + 4.0


def _w(pattern: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![a-z0-9])(?:{pattern})(?![a-z0-9])", re.I)


# (subfield, task_categories / task_ids, words in name, description or topics). Order is priority.
HF_DATASET_RULES: list[tuple[str, set[str], re.Pattern[str]]] = [
    ("robotics-agent-data", {"robotics", "reinforcement-learning"},
     _w(r"\w*robot\w*|agibot\w*|embodied(?:-ai)?|teleop\w*|manipulation|dexterous|humanoid|bimanual|egocentric|trajector(?:y|ies)|agentic|agents?|tool[- ](?:use|call\w*)|function[- ]calling|gui|web navigation|autonomous driving|self-driving")),
    ("benchmark-datasets", set(),
     _w(r"benchmarks?|\w*bench|leaderboard|evaluation|evals?|mmlu\w*|gsm8k|humaneval|mbpp|arc-agi|hellaswag|truthfulqa|swe-bench\w*|test set|arena|aptitude test|exams?|olympiad|competition problems")),
    ("vision-multimodal-datasets",
     {"image-classification", "image-to-text", "image-text-to-text", "visual-question-answering", "text-to-image", "object-detection",
      "image-segmentation", "image-to-image", "video-classification", "text-to-video", "image-to-video", "video-text-to-text", "image-to-3d",
      "text-to-3d", "automatic-speech-recognition", "text-to-speech", "audio-classification", "audio-to-audio", "text-to-audio",
      "image-feature-extraction", "zero-shot-image-classification", "depth-estimation", "mask-generation", "unconditional-image-generation",
      "document-question-answering", "any-to-any", "keypoint-detection", "audio-text-to-text", "voice-activity-detection"},
     _w(r"images?|photos?|pictures?|videos?|vision|visual|multi-?modal|speech|audio|voices?|spoken|asr|tts|captions?|ocr|3d|point clouds?|segmentation|vqa|music|songs?|recitations?|hours of")),
    ("instruction-preference-data", set(),
     _w(r"instruct\w*|instruction\w*|sft|dpo|rlhf|preferences?|reward|chat\w*|conversations?|dialogu?es?|sharegpt|alpaca|chain[- ]of[- ]thought|cot|reasoning(?: traces?| data\w*)?|thoughts?|thinking|distill\w*|assistant|prompts?|roleplay|personas?|question-answer pairs")),
    ("domain-datasets", {"time-series-forecasting", "tabular-classification", "tabular-regression", "graph-ml"},
     _w(r"medical|medicine|clinical|biolog\w*|biomedical|health\w*|chemistry|chemical|molecul\w*|proteins?|genom\w*|dna|rna|materials?|physics|climate|weather|satellite|earth|geospatial|legal|law|laws|court|patents?|financ\w*|stocks?|trading|crypto|economic\w*|science|scientific|astronomy|agricultur\w*|patients?|drugs?")),
    ("pretraining-corpora", {"language-modeling", "masked-language-modeling"},
     _w(r"pre-?training|pretrain\w*|corpus|corpora|crawl\w*|common ?crawl|web ?text|fineweb\w*|c4|the pile|the stack|redpajama|dolma|wikipedia|wiki\w*|books?|billion|trillion|tokens|tb of|source code|github code|language modeling|raw text|articles")),
    ("nlp-task-datasets",
     {"text-classification", "token-classification", "question-answering", "summarization", "translation", "fill-mask", "sentence-similarity",
      "text-retrieval", "multiple-choice", "zero-shot-classification", "table-question-answering", "text-ranking", "natural-language-inference",
      "extractive-qa", "named-entity-recognition", "sentiment-classification", "feature-extraction", "text2text-generation"},
     _w(r"sentiment|classification|named entity|ner|question answering|qa|summari[sz]ation|translat\w*|parallel corpus|bilingual|entailment|nli|paraphras\w*|retrieval|passages?|toxicity|hate speech|spam|reviews?|tweets?|questions?|grammar|annotated")),
]
_HF_SYNTHETIC_RE = _w(r"synthetic\w*|generated (?:by|with|using)|machine[- ]generated|distill\w*|evol-?instruct|magpie|self-instruct")
_HF_DATASET_SECONDARY = {
    "robotics-agent-data": None,  # resolved below: robots and software agents belong to different domains
    "benchmark-datasets": ("evaluation-safety", "benchmarks-evals"),
}
_HF_ROBOT_RE = _w(r"robot\w*|lerobot|embodied(?:-ai)?|teleop\w*|manipulation|egocentric|bimanual")
_HF_SPEECH_RE = _w(r"speech|asr|tts|voices?|spoken|automatic-speech-recognition|text-to-speech|hours of")
_HF_CHEM_RE = _w(r"chemistry|chemical|chem\w*|molecul\w*|materials science|crystals?|smiles|reactions?")
_HF_EARTH_RE = _w(r"climate|weather|satellite|geospatial|earth observation|remote sensing")
_HF_BIO_RE = _w(r"medical|medicine|clinical|biolog\w*|biomedical|health\w*|proteins?|genom\w*|dna|rna|patients?|drugs?|pubmed\w*")
_HF_SCIENCE_RE = _w(r"medical|medicine|clinical|biolog\w*|biomedical|chemistry|chemical|molecul\w*|proteins?|genom\w*|dna|rna|materials science|physics|climate|weather|scientific|astronomy|patients?|drugs?")


def classify_hf_dataset(repo: dict[str, Any]) -> tuple[list[str], list[str]]:
    """(domains, subfields) of a Hugging Face dataset. The dataset domain always leads."""
    topics = [str(t).lower() for t in (repo.get("topics") or [])]
    tasks = {t[5:] for t in topics if t.startswith("task-")}
    name = str(repo.get("full_name") or "").split("/", 1)[-1].replace("_", " ").replace("-", " ").lower()
    desc = re.sub(r"^dataset on hugging face$", "", str(repo.get("description") or "").strip(), flags=re.I).lower()
    plain_topics = " ".join(t for t in topics if not t.startswith("task-") and t != "dataset")
    head = f"{name} {plain_topics}"
    scored: list[tuple[float, int, str]] = []
    for order, (sub, task_set, words) in enumerate(HF_DATASET_RULES):
        pts = 4.0 * bool(tasks & task_set) + 3.0 * bool(words.search(head)) + min(3.0, 1.5 * len(set(words.findall(desc))))
        if pts >= 1.5:
            scored.append((-pts, order, sub))
    scored.sort()
    subs = [sub for _, _, sub in scored[:1]]
    if scored:
        subs += [sub for neg, _, sub in scored[1:3] if -neg >= max(3.0, -scored[0][0] * 0.5)]
    if _HF_SYNTHETIC_RE.search(f"{head} {desc}"):
        subs = (subs + ["synthetic-data-generation"])[:3]
    if not subs:
        subs = ["pretraining-corpora" if tasks & {"text-generation"} else "other-datasets"]
    doms = ["datasets-data"]
    text = f"{head} {desc} {' '.join(tasks)}"
    if "robotics-agent-data" in subs and _HF_ROBOT_RE.search(text):
        doms.append("rl-robotics")
        subs.append("robot-learning-vla")
    elif "benchmark-datasets" in subs:
        doms.append("evaluation-safety")
        subs.append("benchmarks-evals")
    elif "domain-datasets" in subs and _HF_SCIENCE_RE.search(text):
        doms.append("graph-science-ml")
        subs.append(
            "chemistry-materials-ml" if _HF_CHEM_RE.search(text) else
            "weather-earth-ml" if _HF_EARTH_RE.search(text) else
            "biology-health-ml" if _HF_BIO_RE.search(text) else "ai-for-science-domains"
        )
    elif "vision-multimodal-datasets" in subs and _HF_SPEECH_RE.search(f"{head} {' '.join(tasks)}"):
        doms.append("speech-audio")
        subs.append("tts-voice-cloning" if "text-to-speech" in tasks or " tts" in f" {head}" else "speech-recognition")
    return doms, subs[:4]


def classify_repo(
    repo: dict[str, Any],
    signals: set[str],
    seed_entry: dict[str, Any] | None = None,
) -> tuple[str, list[str], list[str], bool]:
    """
    Assign (primary_domain, domains_list, subcategories_list, is_awesome_list).
    """
    full_name = (repo.get("full_name") or "").lower()
    desc = (repo.get("description") or "").lower()
    topics = [t.lower() for t in (repo.get("topics") or [])]
    topic_set = set(topics)
    readme = (repo.get("readme_snippet") or "").lower()
    query_hints = " ".join(s for s in signals if ":" in s).lower()

    if seed_entry:
        doms = [d for d in (seed_entry.get("domains") or []) if d in DOMAIN_INDEX]
        subs = [s for s in (seed_entry.get("subcategories") or []) if s in SUBCATEGORY_INDEX]
        if doms:
            is_awesome = "awesome" in full_name or "awesome-lists" in subs
            return doms[0], doms[:3], subs[:4], is_awesome

    platform = normalize_platform(repo.get("platform") or "github")
    if platform == "hf-datasets" or full_name.startswith("hf-datasets:"):
        doms, subs = classify_hf_dataset(repo)
        return doms[0], doms, subs, False
    is_hf_model = platform == "huggingface" or full_name.startswith("hf:")
    is_hf_space = platform == "hf-spaces" or full_name.startswith("hf-spaces:")
    if is_hf_model:
        # The description is generated from the tags: reading it again would count every tag twice
        desc = ""
    if is_hf_model or is_hf_space:
        full_name = full_name.split(":", 1)[-1].split("/", 1)[-1]
        desc = re.sub(r"\(uses [^)]*\)?", " ", desc)
        topics = [t for t in topics if t not in HF_FORMAT_TAGS and not t.startswith(("pipeline-", "sdk-"))]
        topic_set = set(topics)

    # Names split on separators so "awesome-llm" and "llama_cpp" match word-wise
    name_text = re.sub(r"[/_.:\-]", " ", full_name)
    full_name_spaced = full_name.replace("/", " ").replace(":", " ")

    # A plain substring test rules out almost every keyword before its regular expression runs
    haystack = " \n".join(
        [name_text, full_name_spaced, desc, query_hints, readme, " ".join(topics)]
    )
    sub_scores: dict[str, float] = {}
    for sub_id, pat_list in SUBCATEGORY_PATTERNS.items():
        pts = 0.0
        mentions = 0.0
        for kw, pat in pat_list:
            if kw not in haystack and kw.replace(" ", "-") not in topic_set:
                continue
            in_topics = kw in topic_set or kw.replace(" ", "-") in topic_set
            in_name = bool(pat.search(name_text) or pat.search(full_name_spaced))
            if kw in MENTION_KEYWORDS:
                if in_name:
                    pts += 3
                elif in_topics:
                    mentions += MENTION_TOPIC_POINTS
                elif pat.search(desc) or pat.search(query_hints):
                    mentions += MENTION_TEXT_POINTS
                continue
            if in_topics:
                pts += 5
                continue
            if kw in TOPIC_ONLY_KEYWORDS:
                if in_name:
                    pts += 2
                continue
            if in_name:
                pts += 4
            elif pat.search(desc) or pat.search(query_hints):
                pts += 3
            elif pat.search(readme):
                pts += 1.0
        pts += min(MENTION_CAP, mentions)
        if pts > 0:
            if sub_id in GENERIC_SUBCATEGORIES:
                pts *= 0.4
            sub_scores[sub_id] = pts

    if is_hf_model:
        # Keyword hits from names and leftover tags only refine what the pipeline tag says
        sub_scores = {
            k: v * 0.5 for k, v in sub_scores.items()
            if k not in _HF_NOT_FOR_MODELS and SUBCATEGORY_LIST[SUBCATEGORY_INDEX[k]]["domain_id"] != "datasets-data"
        }
        _classify_hf_model(repo, sub_scores)
    elif is_hf_space:
        sub_scores = {k: v for k, v in sub_scores.items() if k not in _HF_NOT_FOR_MODELS}
        space_prior = _hf_space_prior(repo)
        if space_prior and max(sub_scores.values(), default=0.0) < 4.0:
            sub_scores[space_prior[1]] = sub_scores.get(space_prior[1], 0) + 4.0

    for t in topic_set:
        hint_sub = _ARXIV_TOPIC_TO_SUB.get(t)
        if hint_sub:
            sub_scores[hint_sub] = sub_scores.get(hint_sub, 0) + (1.2 if hint_sub in GENERIC_SUBCATEGORIES else 2.0)

    dom_scores: dict[str, float] = {}
    for sub_id, pts in sub_scores.items():
        dom_id = SUBCATEGORY_LIST[SUBCATEGORY_INDEX[sub_id]]["domain_id"]
        dom_scores[dom_id] = dom_scores.get(dom_id, 0) + pts

    # The catch-all label is for projects nothing more specific describes
    if any(k != FALLBACK_SUBCATEGORY and v >= SUBFIELD_MIN_POINTS for k, v in sub_scores.items()):
        removed = sub_scores.pop(FALLBACK_SUBCATEGORY, 0.0)
        if removed:
            dom_scores[FALLBACK_DOMAIN] -= removed
            if dom_scores[FALLBACK_DOMAIN] <= 1e-9:
                del dom_scores[FALLBACK_DOMAIN]

    only_generic = bool(sub_scores) and set(sub_scores) <= GENERIC_SUBCATEGORIES
    if not dom_scores or only_generic:
        for dom_id, pat in _FALLBACK_PATTERNS:
            if pat.search(f"{name_text} {desc} {' '.join(topics)}"):
                dom_scores[dom_id] = dom_scores.get(dom_id, 0) + 2.5
                break
        prior = _platform_prior((repo.get("full_name") or "").lower(), str(repo.get("url") or ""))
        if prior:
            dom_scores[prior[0]] = dom_scores.get(prior[0], 0) + 3
            sub_scores[prior[1]] = sub_scores.get(prior[1], 0) + 3
        if not dom_scores:
            dom_scores[FALLBACK_DOMAIN] = 1
            sub_scores[FALLBACK_SUBCATEGORY] = 1

    sorted_doms = sorted(dom_scores.items(), key=lambda kv: (-kv[1], kv[0]))
    sorted_subs = sorted(sub_scores.items(), key=lambda kv: (-kv[1], kv[0]))

    top_score = sorted_doms[0][1]
    domains_out = [d for d, s in sorted_doms[:3] if s >= max(2.0, top_score * 0.34)] or [sorted_doms[0][0]]
    primary_dom = domains_out[0]
    sub_floor = max(SUBFIELD_MIN_POINTS, sorted_subs[0][1] * SUBFIELD_MIN_SHARE) if sorted_subs else 0.0
    in_domains = [(s, p) for s, p in sorted_subs if SUBCATEGORY_LIST[SUBCATEGORY_INDEX[s]]["domain_id"] in domains_out]
    subs_out = [s for s, p in in_domains if p >= sub_floor][:4]
    # Every listed domain keeps at least its best subfield, so a domain filter never shows an unlabelled entry
    for d in domains_out:
        if not any(SUBCATEGORY_LIST[SUBCATEGORY_INDEX[s]]["domain_id"] == d for s in subs_out):
            best = next((s for s, _ in in_domains if SUBCATEGORY_LIST[SUBCATEGORY_INDEX[s]]["domain_id"] == d), None)
            if best:
                subs_out = subs_out[:3] + [best]
    subs_out.sort(key=lambda s: (SUBCATEGORY_LIST[SUBCATEGORY_INDEX[s]]["domain_id"] != primary_dom, -sub_scores[s], s))
    if not subs_out or SUBCATEGORY_LIST[SUBCATEGORY_INDEX[subs_out[0]]]["domain_id"] != primary_dom:
        # Fallback-pattern domains carry no subfield of their own: use the domain's broadest subfield
        dom = DOMAINS[DOMAIN_INDEX[primary_dom]]
        default_sub = FALLBACK_SUBCATEGORY if primary_dom == FALLBACK_DOMAIN else dom["subcategories"][0]["id"]
        subs_out = [default_sub] + [s for s in subs_out if s != default_sub][:3]

    is_awesome = "awesome" in full_name or (
        "awesome" in desc and ("curated" in desc or "list" in desc or "resources" in desc)
    )
    if is_awesome and "general-education" not in domains_out:
        domains_out = (domains_out + ["general-education"])[:3]
    if is_awesome and "awesome-lists" not in subs_out:
        subs_out = (subs_out + ["awesome-lists"])[:4]

    return primary_dom, domains_out, subs_out, is_awesome


# Platforms whose `stars` field holds citation counts rather than stars or likes (none in OpenAIIndex)
CITATION_PLATFORMS: set[str] = set()


def compute_quality_and_flags(
    repo: dict[str, Any],
    relevance_score: int,
    pushed_days_ago: int,
    created_days_ago: int,
    signals: set[str],
    is_awesome: bool,
) -> tuple[float, int]:
    """
    Return (quality_score, flags_bitmask).
    flags_bitmask:
      bit 0 (1): archived
      bit 1 (2): is_new (created <= 14d OR newly discovered in weekly sync)
      bit 2 (4): is_niche_gem (small but active, well-documented and clearly AI)
      bit 3 (8): peer-reviewed (JOSS paper or curated flag)
      bit 4 (16): is_awesome_list
      bit 5 (32): is_non_github (platform != "github")
    """
    platform = normalize_platform(repo.get("platform") or "github")
    norm_signals = {ns for s in signals if (ns := normalize_source(s))}
    stars = int(repo.get("stars") or 0)
    downloads = int(repo.get("downloads") or 0)
    archived = bool(repo.get("is_archived"))
    has_release = bool(repo.get("release_tag"))
    has_license = bool(repo.get("license"))
    has_desc = len((repo.get("description") or "").strip()) >= 15
    is_seed = "seed" in norm_signals

    # Normalized multi-platform impact score (0..45)
    if platform == "github":
        impact_pts = min(45.0, math.log10(stars + 1) * 11.5)
    elif platform in ("huggingface", "hf-datasets", "hf-spaces"):
        # stars = likes, downloads = last-30-day downloads (models, datasets); spaces have likes only
        like_sig = math.log10(stars + 1) * 13.0
        dl_sig = math.log10(downloads + 1) * 6.5 if downloads > 0 else 0.0
        bonus = 3.0 if (stars > 0 and downloads > 0) else 0.0
        impact_pts = min(45.0, max(like_sig, dl_sig) + bonus)
    elif platform == "model-hubs":
        # Ollama pulls / Kaggle votes and downloads
        like_sig = math.log10(stars + 1) * 13.0
        dl_sig = math.log10(downloads + 1) * 6.0 if downloads > 0 else 0.0
        impact_pts = min(45.0, max(like_sig, dl_sig, 18.0 if is_seed else 0.0))
    elif platform in ("pypi", "packages"):
        star_sig = math.log10(stars + 1) * 11.5
        dl_sig = math.log10(downloads + 1) * 6.0 if downloads > 0 else 0.0
        curated_floor = 26.0 if is_seed else 12.0
        impact_pts = min(45.0, max(star_sig, dl_sig, curated_floor))
    elif platform == "gitlab":
        star_sig = math.log10(stars + 1) * 14.0
        dl_sig = math.log10(downloads + 1) * 7.0 if downloads > 0 else 0.0
        impact_pts = min(45.0, max(star_sig, dl_sig, 26.0 if is_seed else 0.0))
    else:
        # zenodo, academic-web
        curated_floor = 28.0 if is_seed else (20.0 if platform == "academic-web" else 14.0)
        star_dl = max(
            math.log10(stars + 1) * 13.0,
            math.log10(downloads + 1) * 7.0 if downloads > 0 else 0.0,
        )
        impact_pts = min(45.0, max(curated_floor, star_dl))

    if pushed_days_ago >= 9999 and platform != "github":
        recency_pts = 10.0 if (is_seed or platform == "academic-web") else 6.0
    else:
        # AI moves fast: activity decays with a 9-month time constant
        recency_pts = max(0.0, 22.0 * math.exp(-pushed_days_ago / 270.0))

    hygiene_pts = (8.0 if has_release else 0.0) + (6.0 if has_license else 0.0) + (6.0 if has_desc else 0.0)
    provenance_pts = min(13.0, relevance_score / 10.0)
    archive_penalty = 18.0 if archived else 0.0

    quality = round(min(100.0, max(1.0, impact_pts + recency_pts + hygiene_pts + provenance_pts - archive_penalty)), 1)

    is_new = created_days_ago <= 14 or bool(repo.get("newly_discovered"))
    is_non_github = platform != "github"
    if not is_non_github:
        is_niche_gem = (
            not archived
            and 10 <= stars < 150
            and (pushed_days_ago <= 270 or has_release)
            and has_desc
            and (relevance_score >= 45 or is_seed or bool(norm_signals & {"joss", "org", "arxiv", "hfpapers"}))
        )
    else:
        is_niche_gem = (
            not archived
            and 5 <= stars < 150
            and downloads < 50_000
            and (pushed_days_ago <= 365 or has_release or is_seed or platform == "zenodo")
            and (relevance_score >= 45 or is_seed)
        )

    is_peer = bool(norm_signals & {"joss", "arxiv", "hfpapers"}) or bool(repo.get("is_peer_reviewed"))

    flags = 0
    if archived:
        flags |= 1
    if is_new:
        flags |= 2
    if is_niche_gem:
        flags |= 4
    if is_peer:
        flags |= 8
    if is_awesome:
        flags |= 16
    if is_non_github:
        flags |= 32

    return quality, flags


def days_since(iso_ts: str | None, now: datetime | None = None) -> int:
    if not iso_ts:
        return 9999
    now = now or datetime.now(timezone.utc)
    try:
        raw = iso_ts.strip()
        if len(raw) == 10 and raw[4] == "-" and raw[7] == "-":
            dt = datetime.fromisoformat(raw).replace(tzinfo=timezone.utc)
        else:
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        return max(0, (now - dt).days)
    except Exception:
        return 9999
