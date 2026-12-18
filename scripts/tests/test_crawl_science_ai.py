import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import crawl_science_ai as csa  # noqa: E402


def _model(rid, likes, downloads, pipeline="text-generation", tags=("transformers", "safetensors"), card=None):
    return {
        "id": rid, "likes": likes, "downloads": downloads, "pipeline_tag": pipeline,
        "library_name": "transformers", "tags": list(tags) + ["license:apache-2.0", "region:us"],
        "createdAt": "2024-04-18T00:00:00.000Z", "lastModified": "2024-09-01T00:00:00.000Z",
        "cardData": card or {},
    }


OLLAMA_HTML = """
<ul>
<li class="flex items-baseline border-b py-6">
  <a href="/library/llama3.1" class="group w-full">
    <p class="max-w-lg break-words text-neutral-800 text-md">Llama 3.1 is a new state-of-the-art model from Meta.</p>
    <span class="inline-flex items-center rounded-md bg-indigo-50 px-2 text-indigo-600">tools</span>
    <span class="inline-flex items-center rounded-md bg-[#ddf4ff] px-2 text-blue-600">8b</span>
    <span class="inline-flex items-center rounded-md bg-[#ddf4ff] px-2 text-blue-600">70b</span>
    <span >108.5M</span>
    <span class="hidden sm:flex">&nbsp;Pulls</span>
    <span title="Dec 3, 2024 10:00 PM UTC">1 year ago</span>
  </a>
</li>
<li class="flex items-baseline border-b py-6">
  <a href="/library/obscure-test" class="group w-full">
    <p class="max-w-lg break-words text-neutral-800 text-md">A barely used upload.</p>
    <span >312</span>
    <span class="hidden sm:flex">&nbsp;Pulls</span>
  </a>
</li>
</ul>
"""


class CrawlScienceTests(unittest.TestCase):
    def test_huggingface_drops_quantized_reuploads_and_low_usage(self):
        items = [
            _model("meta-llama/Llama-3.1-8B-Instruct", 4500, 5_000_000, card={"base_model": "meta-llama/Llama-3.1-8B"}),
            _model("bartowski/Llama-3.1-8B-Instruct-GGUF", 300, 900_000),
            _model("someone/Llama-3.1-8B-Instruct-AWQ", 50, 20_000),
            _model("hf-internal-testing/tiny-random-gpt2", 5, 9_000_000),
            _model("nobody/my-first-model", 1, 12),
            _model("acme/nsfw-gen", 400, 100_000, tags=("not-for-all-audiences",)),
        ]
        with mock.patch.object(csa, "_hf_pages", return_value=items):
            recs = {r["full_name"]: r for r in csa.crawl_huggingface("weekly")}
        self.assertEqual(set(recs), {"hf:meta-llama/Llama-3.1-8B-Instruct"})
        rec = recs["hf:meta-llama/Llama-3.1-8B-Instruct"]
        self.assertEqual(rec["platform"], "huggingface")
        self.assertEqual(rec["stars"], 4500)  # likes stored in the stars column
        self.assertEqual(rec["downloads"], 5_000_000)
        self.assertIn("pipeline-text-generation", rec["topics"])
        self.assertIn("based on meta-llama/Llama-3.1-8B", rec["description"])
        self.assertEqual(rec["install_cmd"], "hf download meta-llama/Llama-3.1-8B-Instruct")

    def test_huggingface_cap_keeps_highest_ranked(self):
        items = [_model(f"org/m{i}", 10 + i, 10_000 * (i + 1)) for i in range(30)]
        with mock.patch.dict("os.environ", {"CRAWLER_HF_MODEL_CAP": "5"}), \
             mock.patch.object(csa, "_hf_pages", return_value=items):
            recs = csa.crawl_huggingface("weekly")
        self.assertEqual(len(recs), 5)
        self.assertEqual(recs[0]["full_name"], "hf:org/m29")

    def test_hf_datasets_build_description_and_task_topics(self):
        items = [{
            "id": "HuggingFaceFW/fineweb", "likes": 2000, "downloads": 300_000,
            "tags": ["task_categories:text-generation", "language:en", "size_categories:n>1T"],
            "cardData": {"pretty_name": "FineWeb", "license": "odc-by"},
            "description": "FineWeb: 15T tokens of cleaned and deduplicated English web data. See the full description on the dataset page: https://x",
        }, {"id": "x/tiny", "likes": 0, "downloads": 10, "tags": []}]
        with mock.patch.object(csa, "_hf_pages", return_value=items):
            (rec,) = csa.crawl_hf_datasets("weekly")
        self.assertEqual(rec["full_name"], "hf-datasets:HuggingFaceFW/fineweb")
        self.assertEqual(rec["platform"], "hf-datasets")
        self.assertTrue(rec["description"].startswith("FineWeb: 15T tokens"))
        self.assertNotIn("See the full description", rec["description"])
        self.assertIn("task-text-generation", rec["topics"])
        self.assertIn("--repo-type dataset", rec["install_cmd"])

    def test_hf_spaces_like_floor(self):
        items = [
            {"id": "open-llm-leaderboard/open_llm_leaderboard", "likes": 13000, "sdk": "docker", "tags": ["leaderboard"],
             "cardData": {"title": "Open LLM Leaderboard", "short_description": "Track, rank and evaluate open LLMs"}},
            {"id": "someone/hello", "likes": 3, "sdk": "gradio", "tags": []},
        ]
        with mock.patch.object(csa, "_hf_pages", return_value=items):
            recs = csa.crawl_hf_spaces("weekly")
        names = {r["full_name"] for r in recs}
        self.assertEqual(names, {"hf-spaces:open-llm-leaderboard/open_llm_leaderboard"})

    def test_ollama_library_parsing_and_pull_floor(self):
        recs = csa.parse_ollama_library(OLLAMA_HTML)
        self.assertEqual([r["full_name"] for r in recs], ["ollama:llama3.1"])
        rec = recs[0]
        self.assertEqual(rec["platform"], "model-hubs")
        self.assertEqual(rec["downloads"], 108_500_000)
        self.assertEqual(rec["install_cmd"], "ollama run llama3.1")
        self.assertIn("tools", rec["topics"])
        self.assertIn("Sizes: 8b, 70b", rec["description"])
        self.assertEqual(rec["pushed_at"][:10], "2024-12-03")

    def test_ollama_connector_fails_loudly_on_layout_change(self):
        with mock.patch.object(csa, "http_get_text", return_value="<html>new layout</html>"):
            with self.assertRaises(RuntimeError):
                csa.crawl_ollama("weekly")

    def test_kaggle_models_paginate_and_skip_private(self):
        pages = [
            {"models": [
                {"ref": "google/gemma", "title": "Gemma", "subtitle": "Lightweight open models from Google",
                 "voteCount": 900, "downloadCount": 500_000, "instances": [{"framework": "PyTorch"}], "licenseName": "Gemma"},
                {"ref": "acme/secret", "title": "Secret", "isPrivate": True},
            ], "nextPageToken": "abc"},
            {"models": [], "nextPageToken": ""},
        ]
        with mock.patch.object(csa, "http_get_json", side_effect=pages):
            recs = csa.crawl_kaggle("weekly")
        self.assertEqual([r["full_name"] for r in recs], ["kaggle:google/gemma"])
        self.assertEqual(recs[0]["stars"], 900)
        self.assertIn("pytorch", recs[0]["topics"])

    def test_ai_term_filter(self):
        self.assertTrue(csa.is_ai("A transformer language model for text generation"))
        self.assertTrue(csa.is_ai("Deep reinforcement learning for robot manipulation"))
        self.assertFalse(csa.is_ai("A REST API for managing hotel bookings"))
        self.assertFalse(csa.is_ai("Power transformer winding calculator"))


if __name__ == "__main__":
    unittest.main()
