import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from star_farms import description_template, detect_star_farms  # noqa: E402

PITCH = "AI API gateway / relay: {n} models behind one OpenAI-compatible key. image $0.00{n}/image and more"


def repo(name, desc, stars, topics, created="2026-10-02"):
    return {"full_name": name, "desc": desc, "stars": stars, "topics": topics, "created_date": created}


def reseller_farm(n=40):
    topics = ["ai-api-gateway", "api-aggregator", "api-pricing", "shopx", "pay-as-you-go", "openai-compatible"]
    return [repo(f"shopx{i:03d}/llm-gateway-{i}", PITCH.format(n=300 + i), 55 + i % 25, topics + [f"slug-{i}"]) for i in range(n)]


def plugin_ecosystem(n=60):
    """Many owners, one host application: similar topics, but stars spread over orders of magnitude."""
    topics = ["host-plugin", "hostapp", "ai-agent", "coding-agent", "cli", "typescript"]
    return [repo(f"dev{i}/host-plugin-{i}", f"Plugin number {i} that adds feature {chr(97 + i % 26)} to the host application for daily work", 10 + i * i * 3, topics) for i in range(n)]


class StarFarmTests(unittest.TestCase):
    def test_template_ignores_numbers_and_needs_length(self):
        self.assertEqual(description_template(PITCH.format(n=307)), description_template(PITCH.format(n=941)))
        self.assertEqual(description_template("Short text"), "")

    def test_reseller_farm_is_removed_and_plugins_are_kept(self):
        farm, plugins = reseller_farm(), plugin_ecosystem()
        names, report = detect_star_farms(farm + plugins)
        self.assertEqual(names, {r["full_name"].lower() for r in farm})
        self.assertEqual(sum(c["repos"] for c in report), len(farm))
        self.assertGreaterEqual(report[0]["owners"], 8)

    def test_one_owner_or_a_small_group_is_not_a_farm(self):
        same_owner = [dict(r, full_name=f"onevendor/tool-{i}") for i, r in enumerate(reseller_farm(30))]
        self.assertEqual(detect_star_farms(same_owner)[0], set())
        self.assertEqual(detect_star_farms(reseller_farm(8))[0], set())

    def test_seeds_trusted_owners_and_older_products_survive(self):
        farm = reseller_farm()
        old = repo("shopx/official-sdk", "The original SDK, maintained since long before the campaign", 829,
                   ["ai-api-gateway", "api-pricing", "shopx"], created="2024-03-01")
        seed, trusted = farm[0]["full_name"], farm[1]["full_name"]
        names, _ = detect_star_farms(farm + [old], protected={seed}, trusted_owners={trusted.split("/")[0]})
        self.assertNotIn("shopx/official-sdk", names)
        self.assertNotIn(seed.lower(), names)
        self.assertNotIn(trusted.lower(), names)
        self.assertEqual(len(names), len(farm) - 2)

    def test_an_allowed_repo_stays_when_its_group_is_removed(self):
        farm = reseller_farm()
        allowed = farm[0]["full_name"]
        names, _ = detect_star_farms(farm, protected={allowed.lower()})
        self.assertNotIn(allowed.lower(), names)
        self.assertEqual(len(names), len(farm) - 1)

    def test_stragglers_join_through_marker_topics(self):
        late = repo("randomacct/video-price-list", "Every video model ranked by price per second", 120,
                    ["ai-api-gateway", "shopx", "text-to-video"], created="2026-11-16")
        bystander = repo("honest/gateway", "A small self-hosted gateway", 60, ["openai-compatible", "golang"], created="2026-10-10")
        names, _ = detect_star_farms(reseller_farm() + [late, bystander])
        self.assertIn("randomacct/video-price-list", names)
        self.assertNotIn("honest/gateway", names)


if __name__ == "__main__":
    unittest.main()
