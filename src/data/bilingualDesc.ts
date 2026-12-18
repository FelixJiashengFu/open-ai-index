import type { LoadedCatalog } from './loadCatalog';
import type { RepoRecord } from '../types/catalog';

export interface BilingualDesc {
  zh: string;
  en: string;
  hasCuratedZh: boolean;
  originalIsZh: boolean;
}

const CJK_RE = /[\u4e00-\u9fff]/;

// AI technical glossary ordered roughly by specificity for clean Chinese phrase enrichment
const AI_GLOSSARY: [RegExp, string][] = [
  [/\bmcp\b|\bmodel context protocol/i, 'MCP 工具协议'],
  [/\bmulti-?agent|\bagentic|\bai agents?\b|\bautonomous agent|\bagent framework/i, '智能体与多智能体编排'],
  [/\bcoding agent|\bcode generation|\bcode assistant|\bcopilot|\bcode completion/i, 'AI 编程助手与代码生成'],
  [/\brag\b|\bretrieval[- ]augmented|\bknowledge base|\bsemantic search/i, '检索增强生成与知识库问答'],
  [/\bvector (database|store|search)|\bembedding(s)?\b|\bann\b|\bnearest neighbo/i, '向量检索与嵌入'],
  [/\bllm inference|\bserving|\bkv cache|\bspeculative decoding|\bthroughput|\bvllm\b|\btensorrt/i, '大模型推理与部署加速'],
  [/\bquantiz|\bgguf\b|\bgptq\b|\bawq\b|\bint4\b|\bint8\b|\bbitsandbytes/i, '模型量化与压缩'],
  [/\blocal llm|\bon-?device|\boffline|\bedge ai|\bllama\.cpp|\bollama\b/i, '本地与端侧大模型运行'],
  [/\bfine-?tun|\blora\b|\bqlora\b|\bpeft\b|\binstruction tuning|\bsft\b/i, '大模型微调'],
  [/\brlhf\b|\bdpo\b|\bgrpo\b|\bpreference optimi|\breward model|\balignment\b/i, '对齐与偏好优化'],
  [/\bpre-?train|\bdistributed training|\bfsdp\b|\bdeepspeed|\bmegatron|\bmixture of experts|\bmoe\b/i, '大模型预训练与分布式训练'],
  [/\bmultimodal|\bvision-?language|\bvlm\b|\bllava\b/i, '多模态与视觉语言模型'],
  [/\bprompt engineering|\bprompt\b|\bchain-of-thought|\bstructured output/i, '提示工程与结构化输出'],
  [/\bchatbot|\bchat ui|\bchat interface|\bwebui\b|\bassistant\b/i, '对话应用与聊天界面'],
  [/\bobject detection|\byolo\b|\bdetr\b|\bbounding box/i, '目标检测'],
  [/\bsegmentation|\bsegment anything|\bsam\b|\bmask/i, '图像分割'],
  [/\bocr\b|\bdocument (ai|parsing|understanding)|\blayout analysis|\bpdf parsing/i, '文字识别与文档解析'],
  [/\bpose estimation|\btracking\b|\bface recognition|\bre-?identification/i, '姿态估计、跟踪与人脸识别'],
  [/\b3d\b|\bnerf\b|\bgaussian splatting|\bpoint cloud|\bdepth estimation/i, '三维视觉与重建'],
  [/\bdiffusion|\bstable diffusion|\btext-to-image|\bimage generation|\bcomfyui|\bflux\b/i, '扩散模型与图像生成'],
  [/\btext-to-video|\bvideo generation|\bimage-to-video|\bvideo diffusion/i, '视频生成'],
  [/\bspeech recognition|\basr\b|\bwhisper\b|\bspeech-to-text|\btranscri/i, '语音识别'],
  [/\btext-to-speech|\btts\b|\bvoice clon|\bspeech synthesis/i, '语音合成与声音克隆'],
  [/\bmusic generation|\baudio generation|\bsource separation|\bsinging voice/i, '音乐与音频生成'],
  [/\bnamed entity|\bner\b|\btext classification|\bsentiment|\btokeni[sz]/i, '文本分析与分词'],
  [/\bmachine translation|\btranslation\b/i, '机器翻译'],
  [/\breinforcement learning|\bdeep rl\b|\bpolicy gradient|\bppo\b|\bgym(nasium)?\b/i, '强化学习'],
  [/\brobot|\bembodied|\bmanipulation|\bimitation learning|\bros\b|\bvla\b/i, '机器人与具身智能'],
  [/\bautonomous driving|\bself-?driving|\bslam\b/i, '自动驾驶与 SLAM'],
  [/\bgraph neural|\bgnn\b|\bknowledge graph|\bgraph learning/i, '图神经网络与知识图谱'],
  [/\btime series|\bforecast|\banomaly detection/i, '时间序列预测与异常检测'],
  [/\brecommend/i, '推荐系统'],
  [/\bgradient boosting|\bxgboost|\blightgbm|\bcatboost|\brandom forest|\bscikit-learn/i, '梯度提升与经典机器学习'],
  [/\bautoml\b|\bhyperparameter|\bneural architecture search/i, '自动机器学习与超参数优化'],
  [/\bexplainab|\binterpretab|\bshap\b|\bmechanistic interpretab/i, '可解释性'],
  [/\bevaluation|\bbenchmark|\bleaderboard|\beval\b/i, '模型评测与基准'],
  [/\bguardrail|\bjailbreak|\bred[- ]team|\bprompt injection|\bai safety|\bprivacy/i, 'AI 安全与防护'],
  [/\bmlops\b|\bexperiment tracking|\bmodel registry|\bmonitoring|\bobservability|\btracing/i, 'MLOps 与可观测性'],
  [/\bfeature store|\bdata labeling|\bannotation tool|\bdata pipeline|\bsynthetic data/i, '数据标注与数据工程'],
  [/\bdataset|\bcorpus\b/i, '数据集'],
  [/\bscientific machine learning|\bpinn|\bneural operator|\bai for science|\bmolecul|\bprotein|\bweather/i, 'AI for Science'],
  [/\bcuda\b|\bgpu kernel|\btriton\b|\bcompiler|\bonnx\b|\bnpu\b/i, 'GPU 算子与模型编译'],
  [/\btutorial|\bcourse|\bfrom scratch|\bnotebooks?\b|\bbook\b|\blecture/i, '教程与课程'],
  [/\bawesome\b|\bcurated list|\bcollection of/i, '精选开源资源导航'],
  [/\bdeep learning|\bneural network|\bmachine learning|\btransformer/i, '深度学习与机器学习'],
];

function detectToolKindZh(text: string, isAwesome: boolean): string {
  if (isAwesome) return '精选人工智能开源资源导航清单';
  if (/\b(dataset|corpus)\b/i.test(text)) return '开源数据集';
  if (/\b(benchmark|leaderboard|eval)\b/i.test(text)) return '评测基准与排行榜';
  if (/\b(model|weights|checkpoint|pretrained|gguf)\b/i.test(text)) return '预训练模型与权重';
  if (/\b(agent|agents|assistant|copilot)\b/i.test(text)) return '智能体与 AI 助手';
  if (/\b(desktop|gui|app|workbench|interface|studio|editor|viewer|webui)\b/i.test(text)) return '交互式桌面/网页应用';
  if (/\b(web|browser|react|vue|space|demo)\b/i.test(text)) return '网页交互工具与在线演示';
  if (/\b(tutorial|course|book|notebook|lecture|from scratch)\b/i.test(text)) return '教程与学习资源';
  if (/\b(sdk|api|client|library|framework|toolkit)\b/i.test(text)) return '开发框架与工具库';
  if (/\b(plugin|extension|add-on|addon|node|nodes)\b/i.test(text)) return '扩展插件与生态组件';
  if (/\b(cli|command[- ]line|terminal)\b/i.test(text)) return '命令行工具';
  return '开源人工智能项目';
}

function getPlatformContextZh(repo: RepoRecord): string {
  const fn = repo.fullNameLower;
  switch (repo.platformId) {
    case 'gitlab':
      return '托管于 GitLab 的';
    case 'huggingface':
      return '发布在 Hugging Face 模型库的';
    case 'hf-datasets':
      return '发布在 Hugging Face 数据集库的';
    case 'hf-spaces':
      return '运行在 Hugging Face Spaces 上的';
    case 'model-hubs':
      if (fn.startsWith('ollama:')) return 'Ollama 模型库收录的';
      if (fn.startsWith('kaggle:')) return 'Kaggle 模型库收录的';
      return '模型平台收录的';
    case 'pypi':
      return fn.startsWith('conda-forge:') ? 'conda-forge 软件包生态的' : 'PyPI 软件包生态的';
    case 'packages':
      return `${repo.language && repo.language !== 'Other' ? repo.language + ' ' : ''}软件包生态的`;
    case 'zenodo':
      return '归档于 Zenodo 等科研软件目录的';
    case 'academic-web':
      return '课题组/官方主页发布的';
    default:
      return repo.language && repo.language !== 'Other' ? `基于 ${repo.language} 的` : '';
  }
}

const cacheByCatalog = new WeakMap<LoadedCatalog, Map<number, BilingualDesc>>();

export function getBilingualDescription(
  repo: RepoRecord,
  catalog: LoadedCatalog,
  curatedZh?: Record<string, string>
): BilingualDesc {
  let map = cacheByCatalog.get(catalog);
  if (!map) {
    map = new Map<number, BilingualDesc>();
    cacheByCatalog.set(catalog, map);
  }
  const hit = map.get(repo.id);
  if (hit) return hit;

  const curated = curatedZh?.[repo.fullNameLower];
  const rawDesc = repo.desc.trim();

  if (curated) {
    const res: BilingualDesc = {
      zh: curated,
      en: rawDesc,
      hasCuratedZh: true,
      originalIsZh: false,
    };
    map.set(repo.id, res);
    return res;
  }

  if (rawDesc && CJK_RE.test(rawDesc)) {
    const res: BilingualDesc = {
      zh: rawDesc,
      en: '',
      hasCuratedZh: false,
      originalIsZh: true,
    };
    map.set(repo.id, res);
    return res;
  }

  // Synthesize crisp scholarly Chinese summary from domain, subcategory, platform & glossary hits
  const combined = `${repo.fullName} ${rawDesc} ${repo.topicsLower}`;
  const dom = catalog.meta.domains[repo.primaryDomIdx];
  const domZh = dom ? dom.name_zh : '人工智能';
  const sub = repo.subIdxs.length > 0 ? catalog.subcategories[repo.subIdxs[0]] : undefined;
  const subZh = sub ? sub.name_zh : '';

  const matchedTerms: string[] = [];
  for (let i = 0; i < AI_GLOSSARY.length; i++) {
    const [re, label] = AI_GLOSSARY[i];
    if (re.test(combined) && !matchedTerms.includes(label)) {
      matchedTerms.push(label);
      if (matchedTerms.length >= 3) break;
    }
  }

  const ctxZh = getPlatformContextZh(repo);
  const kindZh = detectToolKindZh(combined, repo.isAwesome);
  const scopeZh = subZh ? `${domZh}（${subZh}）` : domZh;
  const focusZh =
    matchedTerms.length > 0
      ? `，涵盖${matchedTerms.join('、')}`
      : rawDesc
      ? ''
      : '，用于人工智能研究与应用开发';

  const zh = `${ctxZh}${scopeZh}领域${kindZh}${focusZh}。`;
  const en = rawDesc || `${dom?.name_en || 'AI'}${sub ? ` · ${sub.name_en}` : ''} open-source tool.`;

  const res: BilingualDesc = {
    zh,
    en,
    hasCuratedZh: false,
    originalIsZh: false,
  };
  map.set(repo.id, res);
  return res;
}
