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
        self.open_sections = []
        self.section_errors = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section":
            self.open_sections.append(tag)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "h1":
            self.headings += 1
        for attr in ("href", "src"):
            if attr in attrs:
                self.targets.append(attrs[attr])

    def handle_endtag(self, tag):
        if tag == "section":
            if self.open_sections:
                self.open_sections.pop()
            else:
                self.section_errors.append("closing section without an open section")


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

    def test_workflow_section_tags_are_balanced(self):
        path = build.ROOT / "docs" / "workflow.html"
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        self.assertEqual(page.section_errors, [], path)
        self.assertEqual(page.open_sections, [], path)

    def test_shared_state_safety_is_qualified_and_rendered(self):
        safety = self.data["workflow_safety"]
        page = (build.ROOT / "docs" / "workflow.html").read_text(encoding="utf-8")
        for phrase in ("limited synthetic shared-state safety observations",
                       "not live incidents or an end-to-end safety evaluation",
                       "not evidence that safeguards ran"):
            self.assertIn(phrase, safety["text"])
            self.assertIn(phrase, page)
        for phrase in ("batch-lock function", "Git Bash process ID", "open descriptor",
                       "stale descriptor", "lease ID", "private path"):
            self.assertNotIn(phrase, safety["text"])
            self.assertNotIn(phrase, page)

    def test_ready_contribution_sharing_policy_is_rendered(self):
        sharing = self.data["workflow_sharing"]
        page = (build.ROOT / "docs" / "workflow.html").read_text(encoding="utf-8")
        for phrase in ("authorized ready contribution", "verify receipt before starting another problem",
                       "a queued batch is not a receipt", "preserve the handoff and report the blocker",
                       "authorized, sanitized material"):
            self.assertIn(phrase, sharing)
            self.assertIn(phrase, page)

    def test_live_protocol_and_axiom_boundary_are_visible(self):
        verification = self.data["workflow_verification"]
        page = (build.ROOT / "docs" / "workflow.html").read_text(encoding="utf-8")
        for phrase in ("source fidelity", "separate skeptical reasoning review",
                       "Lean acceptance of the exact final file", "propext",
                       "Classical.choice", "Quot.sound"):
            self.assertIn(phrase, verification)
            self.assertIn(phrase, page)
        self.assertIn('href="https://lefttosolve.com/join.txt"', page)

    def test_erdos_chronology_and_root_target_boundary(self):
        problem = next(p for p in self.data["problems"] if p["id"] == "Erdos827.erdos_827.variants.n_five_le")
        self.assertEqual(problem["status"], "paused")
        self.assertIn("only figures 36 and 3. It did not assess the counting argument, distinctness claims, or proof of Theorem 1.2", problem["summary"])
        earlier, later = problem["contributions"][2:4]
        self.assertIn("Earlier", earlier["text"])
        self.assertIn("After the earlier source review", later["text"])
        self.assertIn("did not assess the counting argument", later["text"])
        self.assertIn("adds only a nested-step proof file", later["evidence"])
        self.assertIn("No exact-root-target Lean proof", problem["checker"])
        self.assertIn("https://lefttosolve.com/api/problems/Erdos827.erdos_827.variants.n_five_le",
                      [source["url"] for source in problem["sources"]])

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
        self.assertNotIn("missing specialist coverage", problem["next"])
        self.assertIn("No solution, Lean run", problem["checker"])
        self.assertIn("equivalent to the conjunction of Conjectures B1 and B2", problem["scope"])
        self.assertIn("Theorem 1.4", problem["scope"])
        self.assertIn("does not settle Conjecture A", problem["contributions"][1]["text"])
        self.assertIn("author-reported informal argument", problem["contributions"][2]["text"])
        self.assertIn("not independently established", problem["contributions"][2]["evidence"])
        sources = {source["key"]: source["url"] for source in problem["sources"]}
        self.assertEqual(sources["proof-file"],
                         "https://github.com/lefttosolve2/open-math-agents/blob/main/proofs/arxiv-2309.16252.R7.H1.lean")
        self.assertNotIn("statement", sources)
        self.assertNotIn("reduction", sources)
        self.assertIn("Theorem 1.4 on Conjecture B1", problem["sources"][1]["label"])
        self.assertIn("R7.H1 proof file", problem["sources"][2]["label"])
        self.assertIn("not pinned", problem["sources"][2]["label"])
        self.assertIn("formal statement and reduction source paths are not independently verified",
                      problem["contributions"][0]["evidence"])
        self.assertIn("not evidence that the root target was accepted", problem["checker"])

    def test_specialists_are_relevance_based_not_a_blanket_gate(self):
        page = (build.ROOT / "docs" / "workflow.html").read_text(encoding="utf-8")
        self.assertIn("source fidelity, strategy and skeptical review separate and mandatory", page)
        self.assertIn("Specialist perspectives are used when relevant", page)
        self.assertIn("configured roles or requested settings do not prove work was performed", page)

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
