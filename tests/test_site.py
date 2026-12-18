import copy
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import build
import diagrams


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []
        self.ids = set()
        self.headings = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "h1":
            self.headings += 1
        for attr in ("href", "src"):
            if attr in attrs:
                self.targets.append(attrs[attr])


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        cls.data = json.loads((build.ROOT / "contributions.json").read_text(encoding="utf-8"))

    def test_navigation_and_assets_exist_in_project_pages_subpath(self):
        docs = build.ROOT / "docs"
        pages = {}
        for path in docs.rglob("*.html"):
            page = Page()
            page.feed(path.read_text(encoding="utf-8"))
            self.assertEqual(page.headings, 1, path)
            pages[path.resolve()] = page
        self.assertEqual(len(pages), 13)
        for path, page in pages.items():
            for target in page.targets:
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                self.assertFalse(parsed.path.startswith("/"), target)
                resolved = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
                self.assertTrue(resolved.is_relative_to(docs.resolve()), target)
                self.assertTrue(resolved.exists(), (path, target))
                if parsed.fragment:
                    self.assertIn(parsed.fragment, pages[resolved].ids, (path, target))

    def test_progress_counts_and_exact_targets(self):
        home = (build.ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("<strong>4</strong><span>Documented investigations", home)
        self.assertIn("<strong>1</strong><span>Preparing / working on", home)
        self.assertIn("<strong>3</strong><span>Paused investigations", home)
        self.assertIn("<strong>0</strong><span>Accepted proofs documented", home)
        for problem in self.data["problems"]:
            text = (build.ROOT / "docs" / "problems" / f'{problem["slug"]}.html').read_text(encoding="utf-8")
            self.assertIn(problem["id"], text)
            self.assertIn("Checker and publication status", text)
            self.assertIn("Author-reported research work", text)

    def test_perfect_group_pause_preserves_target_and_evidence_limits(self):
        problem = next(p for p in self.data["problems"] if p["id"] == "arxiv-2309.16252")
        self.assertEqual(problem["status"], "paused")
        self.assertIn("not required to be at most d", problem["target"])
        self.assertIn("neither a proof nor a refutation", problem["contributions"][2]["text"])
        self.assertIn("Nine other specialists did not run", problem["reviews"])
        self.assertIn("No solution, Lean run", problem["checker"])

    def test_rejects_false_acceptance_and_missing_sources(self):
        data = copy.deepcopy(self.data)
        data["problems"][0]["status"] = "accepted"
        with self.assertRaisesRegex(ValueError, "verification evidence"):
            build.validate(data)
        data = copy.deepcopy(self.data)
        data["problems"][0]["contributions"][0]["refs"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "Missing contribution evidence"):
            build.validate(data)
        for category in (None, "invented"):
            data = copy.deepcopy(self.data)
            data["problems"][0]["contributions"][0]["category"] = category
            with self.assertRaisesRegex(ValueError, "Invalid contribution category"):
                build.validate(data)

    def test_untrusted_text_is_escaped_and_unsafe_links_fail(self):
        self.assertIn("&lt;script&gt;", build.shell("<script>", "", "2026-12-18", "home"))
        with self.assertRaisesRegex(ValueError, "Invalid public source"):
            build.link("javascript:alert(1)", "Source")
        data = copy.deepcopy(self.data)
        data["problems"][0]["slug"] = "../escape"
        with self.assertRaisesRegex(ValueError, "Invalid or duplicate slug"):
            build.validate(data)

    def test_public_output_has_no_private_paths_or_logs(self):
        prohibited = ("C:\\", "c:/Users/", "Authorization:", "Bearer ", "session-state", ".oma/leases")
        for path in (build.ROOT / "docs").rglob("*"):
            if path.is_file():
                text = path.read_text(encoding="utf-8")
                for value in prohibited:
                    self.assertNotIn(value, text, path)

    def test_board_uses_ledger_and_separates_milestones_from_proofs(self):
        drawing = diagrams.kanban(self.data)
        self.assertIn("No documented results", drawing)
        self.assertEqual(drawing.count('data-problem-slug="'), len(self.data["problems"]))
        changed = copy.deepcopy(self.data)
        changed["problems"][0]["status"] = "paused"
        changed["updated"] = "2026-12-19"
        drawing = diagrams.kanban(changed)
        self.assertIn(">0/1</text>", drawing)
        self.assertIn("2026-12-19", drawing)
        self.assertIn("Done milestones are not accepted proofs", drawing)

    def test_progressive_enhancement_keeps_static_evidence_available(self):
        home = (build.ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-view="board"', home)
        self.assertIn('data-view="list"', home)
        self.assertIn('data-filter-controls hidden', home)
        self.assertNotIn("iframe", home)
        self.assertEqual(home.count('data-search="'), 4)
        problem = (build.ROOT / "docs" / "problems" / "iterated-clique-graphs.html").read_text(encoding="utf-8")
        expected = len(next(p for p in self.data["problems"] if p["slug"] == "iterated-clique-graphs")["contributions"])
        self.assertEqual(problem.count("<details data-source-details>"), expected)
        self.assertIn('href="../diagrams/clique-procedure.html"', problem)
        self.assertIn('id="checker"', problem)
        self.assertIn("Local helper check is not H1 acceptance", problem)

    def test_category_tags_and_filters_come_from_the_contribution_ledger(self):
        for problem in self.data["problems"]:
            categories = build.problem_categories(problem)
            self.assertEqual(set(categories), {item["category"] for item in problem["contributions"]})
            cards = build.cards([problem])
            self.assertIn(f'data-categories="{" ".join(categories)}"', cards)
            text = (build.ROOT / "docs" / "problems" / f'{problem["slug"]}.html').read_text(encoding="utf-8")
            self.assertIn('data-item-label="contributions"', text)
            self.assertIn('name="category"', text)
            self.assertNotIn('name="state"', text)
            for item in problem["contributions"]:
                self.assertIn(f'data-categories="{item["category"]}"', text)
            for category, label in build.CATEGORIES.items():
                option = f'<option value="{category}">'
                if category in categories:
                    self.assertIn(option, text)
                    self.assertIn(build.escape(label), cards)
                else:
                    self.assertNotIn(option, text)


if __name__ == "__main__":
    unittest.main()
