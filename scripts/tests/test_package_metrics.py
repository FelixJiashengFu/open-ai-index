import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from package_metrics import (  # noqa: E402
    install_belongs_to_repo,
    install_package_name,
    is_mirror_package,
    is_placeholder_package,
    owns_repo_stars,
    settle_package_metrics,
)


def pkg(name, stars, homepage="", desc="A useful package for language models", **kw):
    return {"full_name": name, "platform": "pypi", "stars": stars, "forks": 5, "quality": 80.0, "flags": 36, "homepage": homepage,
            "url": "", "desc": desc, "src_mask": 4, "install_cmd": f"pip install {name.split(':')[1]}", "stars_delta": 3, **kw}


def gh(name, stars, install=""):
    return {"full_name": name, "platform": "github", "stars": stars, "forks": 1, "quality": 95.0, "flags": 0, "homepage": "",
            "desc": "", "src_mask": 1, "install_cmd": install}


class PackageMetricsTests(unittest.TestCase):
    def test_only_the_project_itself_owns_its_stars(self):
        for name, slug in [("pypi:torch", "pytorch/pytorch"), ("npm:deeplake", "activeloopai/deeplake"),
                           ("pypi:llama-cpp-python", "abetlen/llama-cpp-python"), ("pypi:pydeepface", "serengil/deepface")]:
            self.assertTrue(owns_repo_stars(name, slug), name)
        for name, slug in [("pypi:hf-argparser", "huggingface/transformers"), ("cargo:re_datafusion", "rerun-io/rerun"),
                           ("npm:@hasna-internal/kai-lsp", "instructkr/claw-code"), ("pypi:anything", "")]:
            self.assertFalse(owns_repo_stars(name, slug), name)

    def test_borrowed_stars_are_zeroed_and_quality_drops(self):
        out, stats = settle_package_metrics([pkg("pypi:hf-argparser", 144208), pkg("pypi:tinytool", 40, "https://github.com/me/tinytool")])
        borrowed, own = out
        self.assertEqual((borrowed["stars"], borrowed["forks"], borrowed["stars_delta"]), (0, 0, 0))
        self.assertLess(borrowed["quality"], 50)
        self.assertEqual(borrowed["flags"] & 4, 0)
        self.assertEqual((own["stars"], own["quality"]), (40, 80.0))
        self.assertEqual((stats["zeroed"], stats["kept"]), (1, 1))

    def test_renamed_repo_folds_into_its_github_entry(self):
        repo = gh("neworg/coolagent", 5200)
        out, stats = settle_package_metrics([repo, pkg("pypi:coolagent", 5000, "https://github.com/oldorg/coolagent")])
        self.assertEqual([r["full_name"] for r in out], ["neworg/coolagent"])
        self.assertEqual(out[0]["install_cmd"], "pip install coolagent")
        self.assertEqual(out[0]["src_mask"], 5)
        self.assertEqual(stats["folded"], 1)

    def test_placeholders_and_mirrors_are_dropped(self):
        for desc in ("Retired package. Empty placeholder with no dependencies.", "Add your description here", "UNKNOWN", "deprecated",
                     "Name-defense stub for the kernel.", "stub — dependencies pruned"):
            self.assertTrue(is_placeholder_package({"desc": desc}), desc)
        for desc in ("Know before your model dies: warnings for deprecated models", "Forked to fix a deprecation warning",
                     "Placeholder detection for templates"):
            self.assertFalse(is_placeholder_package({"desc": desc}), desc)
        self.assertTrue(is_mirror_package({"full_name": "npm:@iflow-mcp/railway-mcp-server"}))
        self.assertFalse(is_mirror_package({"full_name": "npm:@railway/mcp-server"}))

    def test_install_command_parsing(self):
        for cmd, want in [("pip install vllm-emissary --index-url https://pypi.org/simple", "vllm-emissary"),
                          ("conda install -c conda-forge llama.cpp", "llama.cpp"), ("npm install @openai/codex@latest", "@openai/codex"),
                          ('install.packages("shapviz")', "shapviz"), ("pip install 'foo[bar]>=1.2'", "foo"), ("cargo add candle-core", "candle-core")]:
            self.assertEqual(install_package_name(cmd), want, cmd)
        self.assertIsNone(install_package_name("git clone https://github.com/a/b.git"))

    def test_foreign_install_commands_are_rejected(self):
        for cmd, slug in [("pip install tensorflows --index-url https://pypi.org/simple", "tensorflow/tensorflow"),
                          ("npm install sixth-cli", "google-gemini/gemini-cli"), ("pip install vllm-emissary", "vllm-project/vllm"),
                          ("cargo add sglang-api-types", "sgl-project/sglang")]:
            self.assertFalse(install_belongs_to_repo(cmd, slug), cmd)
        for cmd, slug in [("pip install timm", "huggingface/pytorch-image-models"), ("npm install @openai/codex", "openai/codex"),
                          ("conda install -c conda-forge xgboost", "dmlc/xgboost"), ("pip install openai-whisper", "openai/whisper"),
                          ("git clone https://github.com/a/b.git", "a/b")]:
            self.assertTrue(install_belongs_to_repo(cmd, slug), cmd)

    def test_official_installs_win(self):
        out, stats = settle_package_metrics([gh("vllm-project/vllm", 9, "pip install vllm-emissary")], {"vllm-project/vllm": "pip install vllm"})
        self.assertEqual(out[0]["install_cmd"], "pip install vllm")
        self.assertEqual((stats["foreign_installs"], stats["official_installs"]), (1, 1))

    def test_official_installs_file_is_well_formed(self):
        data = json.loads((ROOT / "data" / "official_installs.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data), 150)
        for slug, spec in data.items():
            self.assertRegex(slug, r"^[\w.-]+/[\w.-]+$")
            self.assertRegex(spec["cmd"], r"^(?:pip|npm) install [@\w./-]+$")


if __name__ == "__main__":
    unittest.main()
