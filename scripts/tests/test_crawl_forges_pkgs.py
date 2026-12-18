import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import crawl_forges_pkgs as cfp  # noqa: E402


class CrawlForgesTests(unittest.TestCase):
    def test_gitlab_record_prefixes_host_and_skips_forks(self):
        proj = {"path_with_namespace": "atlas-ml/trigger-nn", "description": "Neural network trigger for detector events",
                "web_url": "https://gitlab.cern.ch/atlas-ml/trigger-nn", "star_count": 12, "forks_count": 40,
                "topics": ["machine-learning"], "created_at": "2015-01-01T00:00:00Z", "last_activity_at": "2026-12-01T00:00:00Z",
                "http_url_to_repo": "https://gitlab.cern.ch/atlas-ml/trigger-nn.git"}
        rec = cfp._gitlab_record(proj, "gitlab.cern.ch", label="CERN")
        self.assertEqual(rec["id"], "gitlab.cern.ch:atlas-ml/trigger-nn")
        self.assertEqual(rec["full_name"], "gitlab.cern.ch:atlas-ml/trigger-nn")
        self.assertEqual(rec["platform"], "gitlab")
        self.assertIn("cern", rec["topics"])
        self.assertEqual(rec["install_cmd"], "git clone https://gitlab.cern.ch/atlas-ml/trigger-nn.git")
        self.assertIsNone(cfp._gitlab_record({**proj, "forked_from_project": {"id": 1}}, "gitlab.cern.ch"))
        com = cfp._gitlab_record({**proj, "path_with_namespace": "gitlab-org/modelops/ai-gateway", "web_url": "https://gitlab.com/gitlab-org/modelops/ai-gateway"}, "gitlab.com")
        self.assertEqual(com["full_name"], "gitlab:gitlab-org/modelops/ai-gateway")

    def test_gitlab_com_filters_unstarred_and_traps(self):
        page = [
            {"path_with_namespace": "gitlab-org/modelops/ai-gateway", "description": "AI gateway for LLM code suggestions", "star_count": 300, "forks_count": 200},
            {"path_with_namespace": "me/empty", "description": "scratch", "star_count": 0, "forks_count": 0},
            {"path_with_namespace": "x/the-ai-ad-list", "description": "AI Ad-List ad blocking", "star_count": 5, "forks_count": 1},
        ]
        with mock.patch.object(cfp, "GITLAB_COM_TOPICS", ["machine-learning"]), \
             mock.patch.object(cfp, "http_get_json", return_value=page):
            recs = cfp.crawl_gitlab_com("weekly")
        self.assertEqual([r["full_name"] for r in recs], ["gitlab:gitlab-org/modelops/ai-gateway"])

    def test_sourceforge_directory_parsing(self):
        block = (
            '<li itemprop="itemListElement" class="project-oss  ">'
            '<a href="/projects/weka/" class="result-heading-title"><h3>Weka</h3></a>'
            '<p class="subtitle">Machine learning workbench in Java</p>'
            '<div class="description">Weka is a collection of machine learning algorithms for data mining tasks.</div>'
            '<span class="count">1,234 weekly downloads</span>'
            '</li>'
        )
        with mock.patch.object(cfp, "SOURCEFORGE_DIRS", {"machine-learning": 1}), \
             mock.patch.object(cfp, "http_get_text", return_value=f"<ul>{block}</ul>"):
            recs = cfp.crawl_sourceforge("full")
        self.assertEqual(recs[0]["id"], "sf:weka")
        self.assertEqual(recs[0]["platform"], "gitlab")
        self.assertEqual(recs[0]["full_name"], "sf:Weka")
        self.assertEqual(recs[0]["downloads"], 1234)
        self.assertIn("data mining", recs[0]["description"])
        self.assertEqual(recs[0]["source"], "sourceforge")


if __name__ == "__main__":
    unittest.main()
