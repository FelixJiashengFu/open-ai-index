import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import merge_all_platforms as map_mod  # noqa: E402
import taxonomy  # noqa: E402


class MergeDedupTests(unittest.TestCase):
    def test_reclassify_purges_leaks_and_deduplicates_across_doi_homepage_slug(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            data_dir = root / "data"
            state_dir = data_dir / "state"
            public_dir = root / "public" / "data"
            cache_dir = root / ".cache"
            for d in (data_dir, state_dir, public_dir, cache_dir):
                d.mkdir(parents=True, exist_ok=True)

            # Minimal sources_config, seeds, non_github_seeds
            (data_dir / "sources_config.json").write_text(
                json.dumps({"ai_orgs": ["huggingface", "karpathy"]}),
                encoding="utf-8",
            )
            (data_dir / "seeds.json").write_text(
                json.dumps([
                    {
                        "repo": "huggingface/peft",
                        "domains": ["llm-foundation"],
                        "subcategories": ["llm-finetuning-alignment"],
                        "note": "Parameter-efficient fine-tuning (LoRA and friends)",
                    }
                ]),
                encoding="utf-8",
            )
            (data_dir / "non_github_seeds.json").write_text(
                json.dumps([
                    {
                        "id": "academic:word2vec",
                        "full_name": "academic:word2vec (original C release)",
                        "platform": "academic-web",
                        "source": "academic",
                        "url": "https://code.google.com/archive/p/word2vec/",
                        "github_url": "",
                        "description": "Original C tool for computing continuous word embeddings with neural network models.",
                        "language": "C",
                        "license": "Apache-2.0",
                        "topics": ["word-embeddings", "nlp"],
                        "domains": ["nlp"],
                        "subcategories": ["nlp-toolkits"],
                    }
                ]),
                encoding="utf-8",
            )

            # Seed an initial catalog containing 2 valid AI repos + 4 injected non-AI leaks
            langs = [{"name": "Python", "count": 4}, {"name": "Go", "count": 1}, {"name": "C++", "count": 1}]
            lics = [
                {"name": "Unspecified", "count": 1},
                {"name": "Apache-2.0", "count": 3},
                {"name": "MIT", "count": 1},
                {"name": "mit", "count": 1},
            ]
            qc_idx = taxonomy.DOMAIN_INDEX["llm-foundation"]
            sub_idx = taxonomy.SUBCATEGORY_INDEX["llm-finetuning-alignment"]
            topic_mask = taxonomy.SOURCE_BIT["topic"]
            awesome_mask = taxonomy.SOURCE_BIT["awesome"]

            def mk_row(slug: str, desc: str, stars: int, lang_idx: int, lic_idx: int, mask: int, topics: list[str], hp: str = ""):
                return [
                    slug, desc, stars, 10, lang_idx, lic_idx, 5, "2024-01-01", 0,
                    qc_idx, 1 << qc_idx, [sub_idx], mask, topics, hp, "v1.0", 0, 75.0, 0, "", "",
                ]

            rows = [
                mk_row("huggingface/peft", "PEFT: State-of-the-art Parameter-Efficient Fine-Tuning for large language models.", 18000, 0, 1, topic_mask, ["lora", "llm", "fine-tuning"]),
                mk_row("karpathy/minbpe", "Minimal, clean code for the Byte Pair Encoding (BPE) algorithm used in LLM tokenization", 20, 0, 3, taxonomy.SOURCE_BIT["org"], []),
                mk_row("sindresorhus/awesome", "Awesome lists about all kinds of interesting topics", 350000, 0, 0, awesome_mask, ["lists"]),
                mk_row("facebook/react", "The library for web and native user interfaces.", 240000, 1, 2, awesome_mask, ["javascript", "ui"]),
                mk_row("electron/electron", "Build cross-platform desktop apps with JavaScript, HTML, and CSS", 115000, 2, 1, topic_mask, ["electron", "desktop"]),
                mk_row("home-assistant/core", "Open source home automation that puts local control and privacy first.", 80000, 0, 1, topic_mask, ["home-automation", "iot"]),
            ]
            (public_dir / "meta.json").write_text(
                json.dumps(
                    {
                        "v": 2,
                        "platforms": taxonomy.PLATFORMS,
                        "domains": taxonomy.DOMAINS,
                        "languages": langs,
                        "licenses": lics,
                        "sources": taxonomy.SOURCES,
                    }
                ),
                encoding="utf-8",
            )
            (public_dir / "repos.json").write_text(json.dumps({"v": 2, "fields": map_mod.V2_FIELDS, "rows": rows}), encoding="utf-8")

            # Add external connectors + install_cmd enrichment + cross-platform DOI & homepage duplicates
            (cache_dir / "ext_pkg_installs.json").write_text(
                json.dumps({"huggingface/peft": "pip install peft"}),
                encoding="utf-8",
            )
            (cache_dir / "ext_ecosystems.json").write_text(
                json.dumps([
                    {
                        "id": "pypi:sentencepiece",
                        "full_name": "PyPI:sentencepiece",
                        "platform": "pypi",
                        "source": "pypi",
                        "url": "https://pypi.org/project/sentencepiece/",
                        "github_url": "",
                        "description": "Unsupervised text tokenizer and detokenizer for neural network-based text generation.",
                        "language": "python",
                        "license": "apache 2.0",
                        "topics": ["nlp", "tokenizer"],
                        "homepage": "https://github.com/google/sentencepiece",
                        "install_cmd": "pip install sentencepiece",
                        "is_peer_reviewed": True,
                    },
                    {
                        "id": "pypi:peft",
                        "full_name": "PyPI:peft",
                        "platform": "pypi",
                        "source": "pypi",
                        "url": "https://pypi.org/project/peft/",
                        "github_url": "https://github.com/huggingface/peft",
                        "description": "Parameter-efficient fine-tuning of large language models",
                        "install_cmd": "pip install peft",
                        "topics": ["llm"],
                    },
                ]),
                encoding="utf-8",
            )
            # Duplicate tool across Zenodo DOI + Academic Homepage
            (cache_dir / "ext_forges_pkgs.json").write_text(
                json.dumps([
                    {
                        "id": "gitlab:custom/tinynet",
                        "full_name": "gitlab:custom/tinynet",
                        "platform": "gitlab",
                        "source": "gitlab",
                        "url": "https://gitlab.com/custom/tinynet",
                        "description": "Tiny neural network pruning library for deep learning models, DOI 10.5281/zenodo.1234567",
                        "language": "FORTRAN",
                        "license": "BSD-3-Clause",
                        "homepage": "https://tinynet-ml.org/docs",
                        "topics": ["deep-learning", "model-compression"],
                    }
                ]),
                encoding="utf-8",
            )
            (cache_dir / "ext_science_ai.json").write_text(
                json.dumps([
                    {
                        "id": "zenodo:999999",
                        "full_name": "zenodo:tinynet-archive",
                        "platform": "zenodo",
                        "source": "zenodo",
                        "url": "https://doi.org/10.5281/zenodo.1234567",
                        "description": "Archived release of TinyNet neural network pruning for deep learning",
                        "topics": ["deep-learning"],
                        "homepage": "http://invalid space url",
                        "license": "CC-BY",
                    }
                ]),
                encoding="utf-8",
            )

            with (
                mock.patch.object(map_mod, "DATA_DIR", data_dir),
                mock.patch.object(map_mod, "STATE_DIR", state_dir),
                mock.patch.object(map_mod, "PUBLIC_DATA_DIR", public_dir),
                mock.patch.object(map_mod, "CACHE_DIR", cache_dir),
            ):
                map_mod.merge_all_platforms(mode="weekly", reclassify=True)

            out_meta = json.loads((public_dir / "meta.json").read_text(encoding="utf-8"))
            out_repos = json.loads((public_dir / "repos.json").read_text(encoding="utf-8"))
            qreport = json.loads((state_dir / "quality_report.json").read_text(encoding="utf-8"))

            names = {r[0] for r in out_repos["rows"]}
            self.assertIn("huggingface/peft", names)
            self.assertIn("karpathy/minbpe", names)
            self.assertIn("academic:word2vec (original C release)", names)
            self.assertIn("PyPI:sentencepiece", names)

            # All 4 injected leaks purged!
            for leak in ("sindresorhus/awesome", "facebook/react", "electron/electron", "home-assistant/core"):
                self.assertNotIn(leak, names)

            # DOI dedup merged gitlab:custom/tinynet and zenodo:tinynet-archive into 1 row with both sources
            mole_rows = [r for r in out_repos["rows"] if "tinynet" in r[0].lower()]
            self.assertEqual(len(mole_rows), 1)
            src_mask = int(mole_rows[0][12])
            self.assertTrue(bool(src_mask & taxonomy.SOURCE_BIT["gitlab"]))
            self.assertTrue(bool(src_mask & taxonomy.SOURCE_BIT["zenodo"]))

            # Canonical license & language checks + peft enriched with pypi install_cmd
            lic_names = [x["name"] for x in out_meta["licenses"]]
            self.assertEqual(len(lic_names), len({x.lower() for x in lic_names}), f"Duplicate license case: {lic_names}")
            lang_names = [x["name"] for x in out_meta["languages"]]
            self.assertNotIn("FORTRAN", lang_names)
            self.assertIn("Fortran", lang_names)

            peft_row = next(r for r in out_repos["rows"] if r[0] == "huggingface/peft")
            self.assertEqual(peft_row[20], "pip install peft")

            self.assertEqual(qreport["github_purged_count"], 4)
            self.assertEqual(qreport["hygiene"]["malformed_homepage_count"], 0)


if __name__ == "__main__":
    unittest.main()


class OwnerFloodCapTests(unittest.TestCase):
    def test_caps_prolific_low_star_owner_but_spares_orgs_seeds_and_starred_repos(self) -> None:
        recs: dict = {}
        for i in range(40):
            recs[f"farm/repo{i:02d}"] = {"stars": 0, "pushed_days": i}
        recs["farm/popular"] = {"stars": 50, "pushed_days": 900}
        recs["farm/seeded"] = {"stars": 0, "pushed_days": 900}
        for i in range(40):
            recs[f"openmmlab/pkg{i:02d}"] = {"stars": 0, "pushed_days": i}

        kept, dropped = map_mod.cap_owner_floods(recs, {"openmmlab"}, {"farm/seeded"})

        farm_low = [k for k in kept if k.startswith("farm/repo")]
        self.assertEqual(len(farm_low), map_mod.OWNER_FLOOD_CAP)
        self.assertIn("farm/repo00", kept)  # most recently pushed survive
        self.assertNotIn("farm/repo39", kept)
        self.assertIn("farm/popular", kept)
        self.assertIn("farm/seeded", kept)
        self.assertEqual(sum(k.startswith("openmmlab/") for k in kept), 40)
        self.assertEqual(len(dropped), 40 - map_mod.OWNER_FLOOD_CAP)


class CatalogBudgetTests(unittest.TestCase):
    @staticmethod
    def _rec(name: str, quality: float, platform_idx: int = 0, src_mask: int = 1, stars: int = 100) -> dict:
        return {
            "full_name": name, "desc": "x" * 200, "created_date": "2024-01-01", "sub_idxs": [1],
            "topics": ["llm"], "homepage": "", "release_tag": "", "platform_idx": platform_idx,
            "url": "" if platform_idx == 0 else f"https://example.org/{name}", "install_cmd": "",
            "quality": quality, "stars": stars, "src_mask": src_mask,
        }

    def test_under_budget_keeps_everything(self) -> None:
        recs = [self._rec(f"o/r{i}", 50.0) for i in range(5)]
        kept, n = map_mod.trim_to_catalog_budget(recs, budget_bytes=10**9)
        self.assertEqual(n, 0)
        self.assertEqual(len(kept), 5)

    def test_drops_lowest_quality_github_first_and_spares_curated_and_hubs(self) -> None:
        seed_bit = taxonomy.SOURCE_BIT["seed"]
        joss_bit = taxonomy.SOURCE_BIT["joss"]
        recs = [
            self._rec("o/low", 10.0),
            self._rec("o/mid", 40.0),
            self._rec("o/high", 90.0),
            self._rec("o/seed-low", 5.0, src_mask=seed_bit),
            self._rec("o/joss-low", 6.0, src_mask=joss_bit),
            self._rec("hf:model-low", 1.0, platform_idx=1),
            self._rec("o/landmark-stale", 2.0, stars=25000),
        ]
        per_row = map_mod.estimate_row_bytes(recs[0])
        # Room for five rows: the two lowest-quality uncurated, little-known GitHub repos must go
        kept, n = map_mod.trim_to_catalog_budget(recs, budget_bytes=per_row * 5 + per_row // 2)
        names = {r["full_name"] for r in kept}
        self.assertEqual(n, 2)
        self.assertNotIn("o/low", names)
        self.assertNotIn("o/mid", names)
        self.assertTrue({"o/high", "o/seed-low", "o/joss-low", "hf:model-low", "o/landmark-stale"} <= names)
        # Order of the survivors is preserved
        self.assertEqual(
            [r["full_name"] for r in kept], ["o/high", "o/seed-low", "o/joss-low", "hf:model-low", "o/landmark-stale"]
        )


class SpuriousGoModuleTests(unittest.TestCase):
    def test_go_proxy_entries_kept_only_for_go_repos(self) -> None:
        from merge_all_platforms import is_spurious_go_module

        self.assertTrue(is_spurious_go_module({"id": "go:github.com/huggingface/peft", "language": "Python"}))
        self.assertFalse(is_spurious_go_module({"id": "go:github.com/foo/bar", "language": "Go"}))
        self.assertFalse(is_spurious_go_module({"id": "go:github.com/foo/bar", "language": ""}))
        self.assertFalse(is_spurious_go_module({"id": "pypi:peft", "language": "Python"}))
