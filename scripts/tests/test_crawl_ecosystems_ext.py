import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import crawl_ecosystems_ext as eco  # noqa: E402


def _pkg(name, ecosystem, **kw):
    base = {
        "name": name, "ecosystem": ecosystem, "description": "", "homepage": "", "repository_url": "",
        "keywords_array": [], "registry_url": f"https://{ecosystem}.example/{name}", "downloads": 0,
        "dependent_repos_count": 0, "latest_release_number": "1.0", "repo_metadata": {},
    }
    base.update(kw)
    return base


class CrawlEcosystemsTests(unittest.TestCase):
    def test_ecosystems_keyword_index_maps_registries_and_filters_noise(self):
        page = {"name": "machine-learning", "packages": [
            _pkg("xgboost", "pypi", description="Scalable gradient boosting library", repository_url="https://github.com/dmlc/xgboost",
                 downloads=900000, keywords_array=["machine-learning", "gbdt"],
                 repo_metadata={"stargazers_count": 26000, "forks_count": 8700, "language": "C++"}),
            _pkg("Flux", "julia", description="Elegant machine learning stack", repository_url="https://github.com/FluxML/Flux.jl",
                 repo_metadata={"stargazers_count": 4500}),
            _pkg("placeholder", "pypi"),
            _pkg("my-first-gpt-tutorial", "pypi", description="learning gpt", downloads=12),
            _pkg("some-hf-model", "huggingface", description="model", downloads=999),
        ]}

        def fake_json(url, **kw):
            return page if "keywords/machine-learning?" in url and "page=1" in url else {"packages": []}

        with mock.patch.object(eco, "ECOSYSTEM_KEYWORDS", ["machine-learning"]), \
             mock.patch.object(eco, "http_get_json", side_effect=fake_json):
            recs = eco.crawl_ecosystems("weekly")
        by_id = {r["id"]: r for r in recs}
        self.assertIn("pypi:xgboost", by_id)
        self.assertIn("julia:flux", by_id)
        self.assertNotIn("pypi:placeholder", by_id)
        self.assertNotIn("pypi:my-first-gpt-tutorial", by_id)
        self.assertFalse(any(r["id"].startswith("huggingface:") for r in recs))
        xg = by_id["pypi:xgboost"]
        self.assertEqual(xg["platform"], "pypi")
        self.assertEqual(xg["source"], "pypi")
        self.assertEqual(xg["github_url"], "https://github.com/dmlc/xgboost")
        self.assertEqual(xg["install_cmd"], "pip install xgboost")
        self.assertEqual(by_id["julia:flux"]["platform"], "packages")
        self.assertEqual(by_id["julia:flux"]["source"], "julia")

    def test_condaforge_keeps_ai_recipes_and_skips_variants(self):
        data = {"packages": {
            "pytorch": {"summary": "PyTorch deep learning framework with tensors and autograd", "home": "https://pytorch.org",
                        "dev_url": "https://github.com/pytorch/pytorch", "license": "BSD-3-Clause", "version": "2.5.1",
                        "timestamp": 1730000000000},
            "pytorch-gpu": {"summary": "PyTorch deep learning framework (GPU metapackage)"},
            "r-keras": {"summary": "R interface to Keras deep learning"},
            "libtorch": {"summary": "C++ deep learning library"},
            "zlib": {"summary": "Massively spiffy yet delicately unobtrusive compression library"},
        }}
        with mock.patch.object(eco, "http_get_json", return_value=data):
            recs = eco.crawl_condaforge("full")
        names = {r["full_name"] for r in recs}
        self.assertEqual(names, {"conda-forge:pytorch"})
        r = recs[0]
        self.assertEqual(r["platform"], "pypi")
        self.assertEqual(r["source"], "condaforge")
        self.assertEqual(r["github_url"], "https://github.com/pytorch/pytorch")
        self.assertEqual(r["install_cmd"], "conda install -c conda-forge pytorch")
        self.assertEqual(r["release_tag"], "2.5.1")
        self.assertTrue(r["pushed_at"].startswith("2024-"))

    def test_condaforge_fails_loudly_when_channel_is_down(self):
        with mock.patch.object(eco, "http_get_json", side_effect=RuntimeError("HTTP 500")):
            with self.assertRaises(RuntimeError):
                eco.crawl_condaforge("full")


if __name__ == "__main__":
    unittest.main()
