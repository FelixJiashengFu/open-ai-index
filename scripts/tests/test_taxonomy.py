import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from taxonomy import (  # noqa: E402
    ARXIV_SUBCATEGORY,
    DOMAIN_INDEX,
    DOMAINS,
    PLATFORMS,
    SOURCE_BIT,
    SOURCES,
    SUBCATEGORY_LIST,
    arxiv_topic,
    classify_repo,
    compute_quality_and_flags,
    days_since,
    normalize_platform,
    normalize_source,
    score_ai_relevance,
)


def accepted(repo, signals=("topic",), **kw):
    return score_ai_relevance(repo, set(signals), **kw)[0]


class TaxonomyContractTests(unittest.TestCase):
    def test_fifteen_domains_ninety_five_subfields(self):
        self.assertEqual(len(DOMAINS), 15)
        self.assertEqual(len(SUBCATEGORY_LIST), 95)
        ids = [s["id"] for s in SUBCATEGORY_LIST]
        self.assertEqual(len(ids), len(set(ids)), "subcategory ids must be unique")
        for d in DOMAINS:
            self.assertTrue(d["name_zh"] and d["name_en"] and d["icon"])

    def test_platforms_and_sources_contract(self):
        self.assertEqual(len(PLATFORMS), 10)
        self.assertEqual(PLATFORMS[0]["id"], "github")
        self.assertEqual(len(SOURCES), 25)
        self.assertEqual(SOURCES[:8], ["topic", "readme", "org", "awesome", "joss", "crates", "npm", "seed"])
        for i, s in enumerate(SOURCES):
            self.assertEqual(SOURCE_BIT[s], 1 << i)
        self.assertLess(max(SOURCE_BIT.values()), 1 << 29, "source bits must stay JS-bitwise safe")
        self.assertEqual(normalize_source("conda-forge"), "condaforge")
        self.assertEqual(normalize_source("hf-spaces"), "hfspaces")
        self.assertEqual(normalize_source("codeberg"), "gitlab")
        self.assertEqual(normalize_platform("github"), "github")

    def test_arxiv_categories_map_to_known_subfields(self):
        subs = {s["id"] for s in SUBCATEGORY_LIST}
        for cat, sub in ARXIV_SUBCATEGORY.items():
            self.assertIn(sub, subs, f"{cat} -> {sub}")
        self.assertEqual(arxiv_topic("cs.CL"), "arxiv-cs-cl")


class RelevanceTests(unittest.TestCase):
    def test_flagship_ai_repos_accepted(self):
        cases = [
            {"full_name": "vllm-project/vllm", "description": "A high-throughput and memory-efficient inference and serving engine for LLMs",
             "topics": ["llm", "inference", "pytorch", "transformer"], "stars": 50000},
            {"full_name": "langchain-ai/langchain", "description": "Build context-aware reasoning applications",
             "topics": ["llm", "agents", "rag"], "stars": 100000},
            {"full_name": "ultralytics/ultralytics", "description": "Ultralytics YOLO for object detection, segmentation and pose estimation",
             "topics": ["yolo", "object-detection", "computer-vision", "deep-learning"], "stars": 40000},
            {"full_name": "openai/whisper", "description": "Robust Speech Recognition via Large-Scale Weak Supervision",
             "topics": ["speech-recognition"], "stars": 80000},
            {"full_name": "small/rag-eval", "description": "Evaluate retrieval-augmented generation pipelines with LLM-as-a-judge metrics",
             "topics": ["rag", "llm-evaluation"], "stars": 120},
        ]
        for repo in cases:
            self.assertTrue(accepted(repo), repo["full_name"])

    def test_zero_topic_repo_with_strong_description_accepted(self):
        repo = {"full_name": "someone/lora-tuner", "description": "Fine-tune large language models with LoRA and QLoRA adapters using PyTorch and Hugging Face transformers",
                "topics": [], "stars": 60}
        self.assertTrue(accepted(repo, ("readme",)))

    def test_star_floors_keep_broad_search_long_tail_out(self):
        repo = {"full_name": "someone/llm-notes", "description": "Experiments with large language models, LoRA fine-tuning and RAG in PyTorch",
                "topics": ["llm", "rag"], "stars": 40}
        self.assertFalse(accepted(repo, ("topic",)))
        self.assertTrue(accepted(repo, ("arxiv",)))
        self.assertTrue(accepted(dict(repo, stars=15), ("org",)))
        self.assertFalse(accepted(dict(repo, stars=5), ("org",)))

    def test_homonym_traps_rejected(self):
        traps = [
            {"full_name": "spf13/cobra", "description": "A Commander for modern Go CLI interactions", "topics": ["cobra", "cli"], "stars": 39000},
            {"full_name": "electron/electron", "description": "Build cross-platform desktop apps with JavaScript, HTML, and CSS",
             "topics": ["electron"], "stars": 115000},
            {"full_name": "acme/second-brain", "description": "Obsidian vault template for your second brain", "topics": ["brain", "obsidian"], "stars": 300},
            {"full_name": "acme/insurance-agent", "description": "Portal for insurance agents to manage policies and customer quotes",
             "topics": ["insurance", "agent"], "stars": 70},
            {"full_name": "acme/transformer-calc", "description": "Power transformer winding and core loss calculator for electrical engineers",
             "topics": ["transformer", "electrical-engineering"], "stars": 40},
            {"full_name": "acme/hospital-system", "description": "Hospital management system in PHP and MySQL", "topics": ["hospital", "php"], "stars": 40},
            {"full_name": "acme/asm-tutorial", "description": "x86 assembly language tutorial", "topics": ["assembly", "x86"], "stars": 30},
        ]
        for repo in traps:
            self.assertFalse(accepted(repo), repo["full_name"])

    def test_hub_record_counts_as_ai_evidence(self):
        rec = {"full_name": "hf:acme/tiny-classifier", "platform": "huggingface", "url": "https://huggingface.co/acme/tiny-classifier",
               "description": "Text classification model fine-tuned from DistilBERT", "topics": ["pipeline-text-classification"]}
        self.assertTrue(accepted(rec, ("huggingface",)))


class ClassificationTests(unittest.TestCase):
    def test_classification_routes_to_expected_domains(self):
        cases = [
            ({"full_name": "x/serve", "description": "Fast LLM inference server with paged attention and continuous batching", "topics": ["llm-inference", "llm-serving"]}, "inference-serving"),
            ({"full_name": "x/agentkit", "description": "Framework for building multi-agent AI applications with tool calling", "topics": ["ai-agents", "multi-agent"]}, "agents-apps"),
            ({"full_name": "x/det", "description": "Real-time object detection with YOLO", "topics": ["object-detection", "yolo"]}, "computer-vision"),
            ({"full_name": "x/tts", "description": "Neural text-to-speech with voice cloning", "topics": ["text-to-speech", "voice-cloning"]}, "speech-audio"),
            ({"full_name": "x/rl", "description": "Deep reinforcement learning algorithms (PPO, SAC) in PyTorch", "topics": ["reinforcement-learning"]}, "rl-robotics"),
        ]
        for repo, want in cases:
            primary, doms, subs, _ = classify_repo(repo, {"topic"})
            self.assertIn(want, doms, f"{repo['full_name']}: {primary} {doms} {subs}")
            for s in subs:
                self.assertIn(s, {x["id"] for x in SUBCATEGORY_LIST})

    def _subs(self, name, desc="", topics=(), platform="github"):
        return classify_repo({"full_name": name, "description": desc, "topics": list(topics), "platform": platform}, {"topic"})

    def test_hf_file_formats_say_nothing_about_the_task(self):
        # "safetensors" once put 5,000 chat models under compilers, and "pytorch" put BERT under frameworks
        _, doms, subs, _ = self._subs(
            "hf:ibm-granite/granite-3.0-8b-instruct", "Text generation model for transformers on Hugging Face (tags: transformers, safetensors)",
            ["pipeline-text-generation", "transformers", "safetensors", "pytorch", "text-generation-inference", "feature-extraction"], "huggingface")
        self.assertEqual((doms, subs), (["llm-foundation"], ["open-weight-llms"]))
        _, _, subs, _ = self._subs("hf:unsloth/Qwen3-Coder-30B-A3B-Instruct-GGUF", "", ["pipeline-text-generation", "gguf"], "huggingface")
        self.assertEqual(set(subs), {"open-weight-llms", "quantization-compression", "coding-agents"})
        primary, _, _, _ = self._subs("hf:stepfun-ai/Step-Image", "", ["diffusers", "safetensors"], "huggingface")
        self.assertEqual(primary, "generative-media")

    def test_datasets_are_not_all_pretraining_corpora(self):
        cases = [
            ("hf-datasets:cais/mmlu", "A benchmark of 57 subjects", ["task-question-answering", "dataset"], "benchmark-datasets", "evaluation-safety"),
            ("hf-datasets:lerobot/pusht", "Robot manipulation episodes", ["task-robotics", "lerobot", "dataset"], "robotics-agent-data", "rl-robotics"),
            ("hf-datasets:org/speech", "1,000 hours of speech", ["task-automatic-speech-recognition", "dataset"], "vision-multimodal-datasets", "speech-audio"),
            ("hf-datasets:org/ultrachat", "Multi-turn conversations for instruction tuning", ["dataset"], "instruction-preference-data", None),
            ("hf-datasets:HuggingFaceFW/fineweb", "15 trillion tokens of web text for pretraining", ["task-text-generation", "dataset"], "pretraining-corpora", None),
            ("hf-datasets:org/x1", "Dataset on Hugging Face", ["dataset"], "other-datasets", None),
        ]
        for name, desc, topics, sub, extra in cases:
            primary, doms, subs, _ = self._subs(name, desc, topics, "hf-datasets")
            self.assertEqual(primary, "datasets-data", name)
            self.assertEqual(subs[0], sub, name)
            if extra:
                self.assertIn(extra, doms, name)

    def test_using_a_framework_is_not_being_one(self):
        _, doms, subs, _ = self._subs("x/skin-lesion-classifier", "Image classification of skin lesions", ["pytorch", "tensorflow", "image-classification"])
        self.assertNotIn("dl-frameworks-core", subs)
        self.assertIn("vision-backbones", subs)
        primary, _, subs, _ = self._subs("pytorch/pytorch", "Tensors and dynamic neural networks in Python", ["deep-learning", "autograd", "tensor"])
        self.assertEqual(primary, "dl-frameworks")

    def test_catch_all_label_only_without_a_better_one(self):
        _, _, subs, _ = self._subs("x/memory", "Long-term memory layer for AI agents", ["agent-memory", "ai", "machine-learning"])
        self.assertIn("agent-memory-context", subs)
        self.assertNotIn("general-ai-tools", subs)

    def test_seed_entry_overrides_domains(self):
        sub = SUBCATEGORY_LIST[0]
        dom = next(d["id"] for d in DOMAINS if any(x["id"] == sub["id"] for x in d["subcategories"]))
        seed = {"repo": "x/y", "domains": [dom], "subcategories": [sub["id"]], "note": ""}
        primary, doms, subs, _ = classify_repo({"full_name": "x/y", "description": "tool"}, {"seed"}, seed_entry=seed)
        self.assertEqual(primary, dom)
        self.assertIn(sub["id"], subs)

    def test_awesome_list_flag(self):
        _, doms, _, is_awesome = classify_repo(
            {"full_name": "x/awesome-llm", "description": "A curated list of awesome large language model resources", "topics": ["awesome-list", "llm"]},
            {"awesome"},
        )
        self.assertTrue(is_awesome)
        self.assertIn(DOMAINS[DOMAIN_INDEX["general-education"]]["id"], doms)


class QualityTests(unittest.TestCase):
    def test_quality_bounds_archive_penalty_and_release_bonus(self):
        base = {"full_name": "x/y", "platform": "github", "description": "Deep learning toolkit", "stars": 100,
                "license": "MIT", "release_tag": "v1.0.0", "is_archived": False}
        q0, f0 = compute_quality_and_flags(base, 60, 10, 200, {"topic"}, False)
        q_arch, f_arch = compute_quality_and_flags({**base, "is_archived": True}, 60, 10, 200, {"topic"}, False)
        q_norel, _ = compute_quality_and_flags({**base, "release_tag": ""}, 60, 10, 200, {"topic"}, False)
        self.assertTrue(1.0 <= q0 <= 100.0)
        self.assertAlmostEqual(q0 - q_arch, 18.0)
        self.assertAlmostEqual(q0 - q_norel, 8.0)
        self.assertTrue(f_arch & 1)
        self.assertFalse(f0 & 1)

    def test_days_since_accepts_date_only(self):
        self.assertGreater(days_since("2020-01-01"), 365)
        self.assertGreaterEqual(days_since(""), 0)


if __name__ == "__main__":
    unittest.main()
