from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "review"))

import render_board  # noqa: E402
import render_readme  # noqa: E402
import schema  # noqa: E402
import server as review_server  # noqa: E402


class TestAmbientAIRules(unittest.TestCase):
    def test_exclusion_blocks_static_workflows_and_generic_chat_uis(self) -> None:
        for repo in [
            "n8n-io/n8n",
            "langgenius/dify",
            "open-webui/open-webui",
            "firecrawl/firecrawl",
            "lobehub/lobe-chat",
        ]:
            excluded, _ = schema.is_excluded_candidate(repo, repo, "")
            self.assertTrue(excluded, f"Expected {repo} to be excluded")

        for repo, desc in [
            ("nafisfaysal/OpenSkydive", "Open-source macOS voice-controlled computer-use agent"),
            ("citrolabs/ego-lite", "The fastest browser for AI agents to share logged-in state"),
            ("screenpipe/screenpipe", "Continuously record computer work locally"),
            ("kyutai-labs/moshi", "Full-duplex spoken dialogue foundation model"),
        ]:
            excluded, _ = schema.is_excluded_candidate(repo, repo, desc)
            self.assertFalse(excluded, f"Expected ambient repo {repo} to be allowed")

    def test_url_normalization(self) -> None:
        self.assertEqual(
            schema.normalize_url("http://arxiv.org/abs/2611.13457v2"),
            schema.normalize_url("https://arxiv.org/abs/2611.13457"),
        )
        self.assertEqual(
            schema.normalize_url("https://www.github.com/citrolabs/ego-lite/"),
            schema.normalize_url("https://github.com/citrolabs/ego-lite"),
        )

    def test_readme_renderer_omits_private_fields(self) -> None:
        catalog = {
            "schema_version": 1,
            "updated_at": "2026-12-15",
            "items": [
                schema.sanitize_item(
                    {
                        "id": "citrolabs-ego-lite",
                        "title": "ego (lite)",
                        "repo": "citrolabs/ego-lite",
                        "url": "https://github.com/citrolabs/ego-lite",
                        "category": "realtime-desktop",
                        "stages": ["sense", "act"],
                        "kind": "github",
                        "summary": "Fastest browser built for seamless human + AI agent co-presence.",
                        "why_it_matters": "Eliminates context handoff friction between human and agent.",
                        "local_first": "yes",
                        "stars": 28002,
                        "reviewer_note": "PRIVATE_SECRET_NOTE_DO_NOT_LEAK",
                    },
                    keep_review_fields=False,
                )
            ],
        }
        md = render_readme.render_readme_text(catalog, lang="en")
        self.assertIn("ego (lite)", md)
        self.assertIn("28,002★", md)
        self.assertNotIn("PRIVATE_SECRET_NOTE_DO_NOT_LEAK", md)

        md_zh = render_readme.render_readme_text(catalog, lang="zh")
        self.assertIn("Awesome Ambient AI", md_zh)
        self.assertIn("ego (lite)", md_zh)

        svg = render_board.render_board_svg(catalog)
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("SENSE ENVIRONMENT", svg)
        self.assertIn("ACT &amp; CO-EXIST", svg)
        self.assertIn("ego (lite)", svg)


class TestReviewWorkbenchAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.orig = {
            "schema_catalog": schema.CATALOG_PATH,
            "schema_readme": schema.README_PATH,
            "schema_dir": schema.REVIEW_STATE_DIR,
            "schema_inbox": schema.INBOX_PATH,
            "schema_rejected": schema.REJECTED_PATH,
            "schema_runs": schema.RUNS_LOG_PATH,
            "srv_catalog": review_server.CATALOG_PATH,
            "srv_readme": review_server.README_PATH,
            "srv_inbox": review_server.INBOX_PATH,
            "srv_rejected": review_server.REJECTED_PATH,
            "srv_runs": review_server.RUNS_LOG_PATH,
            "ren_catalog": render_readme.CATALOG_PATH,
            "ren_readme": render_readme.README_PATH,
        }

        cat_path = root / "data" / "catalog.json"
        readme_path = root / "README.md"
        state_dir = root / ".review-state"
        inbox_path = state_dir / "inbox.json"
        rej_path = state_dir / "rejected.json"
        runs_path = state_dir / "runs.jsonl"

        schema.CATALOG_PATH = review_server.CATALOG_PATH = render_readme.CATALOG_PATH = cat_path
        schema.README_PATH = review_server.README_PATH = render_readme.README_PATH = readme_path
        schema.REVIEW_STATE_DIR = state_dir
        schema.INBOX_PATH = review_server.INBOX_PATH = inbox_path
        schema.REJECTED_PATH = review_server.REJECTED_PATH = rej_path
        schema.RUNS_LOG_PATH = review_server.RUNS_LOG_PATH = runs_path

        self.orig_render_to_disk = review_server.render_to_disk
        review_server.render_to_disk = lambda: render_readme.render_to_disk(cat_path, readme_path)

        schema.save_json_atomic(cat_path, {"schema_version": 1, "updated_at": "2026-12-15", "items": []})
        schema.save_json_atomic(
            inbox_path,
            {
                "schema_version": 1,
                "updated_at": "2026-12-15T00:00:00Z",
                "items": [
                    schema.sanitize_item(
                        {
                            "id": "citrolabs-ego-lite",
                            "title": "ego (lite)",
                            "repo": "citrolabs/ego-lite",
                            "url": "https://github.com/citrolabs/ego-lite",
                            "category": "realtime-desktop",
                            "stages": ["sense", "act"],
                            "kind": "github",
                            "summary": "Agent-native browser for seamless human + agent handoff.",
                            "why_it_matters": "Shares logged-in browser context safely.",
                            "local_first": "yes",
                            "stars": 28002,
                            "review_status": "pending",
                            "reviewer_note": "INTERNAL_ONLY",
                        },
                        keep_review_fields=True,
                    ),
                    schema.sanitize_item(
                        {
                            "id": "spam-item",
                            "title": "Noisy Tool",
                            "url": "https://example.com/noisy",
                            "category": "event-agents",
                            "kind": "article",
                            "summary": "Noise",
                            "review_status": "pending",
                        },
                        keep_review_fields=True,
                    ),
                ],
            },
        )
        schema.save_json_atomic(rej_path, {"schema_version": 1, "updated_at": "2026-12-15T00:00:00Z", "items": []})

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), review_server.ReviewHandler)
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
        review_server.render_to_disk = self.orig_render_to_disk
        schema.CATALOG_PATH = self.orig["schema_catalog"]
        schema.README_PATH = self.orig["schema_readme"]
        schema.REVIEW_STATE_DIR = self.orig["schema_dir"]
        schema.INBOX_PATH = self.orig["schema_inbox"]
        schema.REJECTED_PATH = self.orig["schema_rejected"]
        schema.RUNS_LOG_PATH = self.orig["schema_runs"]
        review_server.CATALOG_PATH = self.orig["srv_catalog"]
        review_server.README_PATH = self.orig["srv_readme"]
        review_server.INBOX_PATH = self.orig["srv_inbox"]
        review_server.REJECTED_PATH = self.orig["srv_rejected"]
        review_server.RUNS_LOG_PATH = self.orig["srv_runs"]
        render_readme.CATALOG_PATH = self.orig["ren_catalog"]
        render_readme.README_PATH = self.orig["ren_readme"]
        self.tmp.cleanup()

    def _req(self, path: str, body: dict | None = None) -> dict:
        url = f"http://127.0.0.1:{self.port}{path}"
        if body is None:
            with urllib.request.urlopen(url, timeout=5) as resp:
                return json.loads(resp.read().decode("utf-8"))
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def test_full_human_review_and_batch_publish_cycle(self) -> None:
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            self.assertIn("Awesome Ambient AI", resp.read().decode("utf-8"))

        st = self._req("/api/state")
        self.assertEqual(st["stats"]["pending"], 2)
        self.assertEqual(st["stats"]["published"], 0)

        res_a = self._req("/api/inbox/decision", {"id": "citrolabs-ego-lite", "action": "approve"})
        self.assertEqual(res_a["state"]["stats"]["approved"], 1)
        res_r = self._req("/api/inbox/decision", {"id": "spam-item", "action": "reject", "reason": "Not relevant"})
        self.assertEqual(res_r["state"]["stats"]["rejected"], 1)
        self.assertEqual(res_r["state"]["stats"]["pending"], 0)

        prev = self._req("/api/preview-readme")
        self.assertEqual(prev["approved_count"], 1)
        self.assertIn("ego (lite)", prev["readme_markdown"])
        self.assertNotIn("INTERNAL_ONLY", prev["readme_markdown"])
        self.assertEqual(self._req("/api/state")["stats"]["published"], 0)

        pub = self._req("/api/publish", {})
        self.assertEqual(pub["published_count"], 1)
        self.assertEqual(pub["total_catalog"], 1)
        self.assertEqual(pub["state"]["stats"]["approved"], 0)
        self.assertEqual(pub["state"]["stats"]["published"], 1)
        readme_disk = review_server.README_PATH.read_text(encoding="utf-8")
        self.assertIn("ego (lite)", readme_disk)
        self.assertNotIn("INTERNAL_ONLY", readme_disk)

        upd = self._req("/api/catalog/update", {"id": "citrolabs-ego-lite", "stages": ["sense", "remember", "anticipate", "act"]})
        self.assertEqual(upd["state"]["catalog"][0]["stages"], ["sense", "remember", "anticipate", "act"])

        restored = self._req("/api/rejected/restore", {"id": "spam-item"})
        self.assertEqual(restored["state"]["stats"]["rejected"], 0)
        self.assertEqual(restored["state"]["stats"]["pending"], 1)

        unpub = self._req("/api/catalog/remove", {"id": "citrolabs-ego-lite", "return_to_inbox": True})
        self.assertEqual(unpub["state"]["stats"]["published"], 0)
        self.assertEqual(unpub["state"]["stats"]["pending"], 2)


if __name__ == "__main__":
    unittest.main()
