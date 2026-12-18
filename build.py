"""Build a dependency-free, source-linked GitHub Pages site."""

import json
import re
from collections import Counter
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from diagrams import build_diagrams

ROOT = Path(__file__).resolve().parent
STATUS = {"preparing": "Preparing / working on", "paused": "Paused", "accepted": "Accepted proof"}
CATEGORIES = {
    "source-review": "Source review",
    "formal-checking": "Formal checking & tooling",
    "conditional-results": "Conditional results",
    "obstruction-analysis": "Obstruction analysis",
    "literature-review": "Literature review",
    "research-correction": "Research corrections",
}
REPO = "https://github.com/TheMathBergExperiment/left-to-solve-contributions"
UPSTREAM = "https://github.com/lefttosolve2/open-math-agents"


def link(url, label):
    parsed = urlsplit(url)
    if parsed.scheme not in {"https", "http"} or not parsed.netloc:
        raise ValueError(f"Invalid public source URL: {url}")
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


def validate(data):
    date.fromisoformat(data["updated"])
    slugs = set()
    ids = set()
    for problem in data["problems"]:
        slug = problem["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in slugs:
            raise ValueError(f"Invalid or duplicate slug: {slug}")
        slugs.add(slug)
        if problem["id"] in ids:
            raise ValueError(f'Duplicate problem ID: {problem["id"]}')
        ids.add(problem["id"])
        if problem["status"] not in STATUS:
            raise ValueError(f'Invalid status: {problem["status"]}')
        sources = {source["key"]: source for source in problem["sources"]}
        if len(sources) != len(problem["sources"]):
            raise ValueError(f"Duplicate source key: {slug}")
        for source in sources.values():
            link(source["url"], source["label"])
        for item in problem["contributions"]:
            if item.get("category") not in CATEGORIES:
                raise ValueError(f"Invalid contribution category: {slug}")
            if not item["refs"] or any(key not in sources for key in item["refs"]):
                raise ValueError(f"Missing contribution evidence: {slug}")
        if problem["status"] == "accepted":
            required = ("fidelity", "reasoning", "checker", "merge")
            evidence = problem.get("acceptance", {})
            if not all(evidence.get(key) for key in required):
                raise ValueError(f"Accepted proof lacks verification evidence: {slug}")
            for key in required:
                link(evidence[key], key)


def shell(title, body, updated, current, prefix=""):
    nav = "".join(
        f'<a href="{prefix}{path}"'
        + (' aria-current="page"' if key == current else "")
        + f'>{label}</a>'
        for key, path, label in [
            ("home", "index.html", "Overview"),
            ("problems", "problems.html", "Problems"),
            ("workflow", "workflow.html", "Workflow"),
            ("sources", "sources.html", "Sources"),
        ]
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Source-linked mathematics contributions, honest progress and an independently reviewed proof workflow.">
<title>{escape(title)} | The Math Berg Experiment</title>
<link rel="stylesheet" href="{prefix}assets/site.css">
<script defer src="{prefix}assets/site.js"></script>
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"></head>
<body><a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="{prefix}index.html">The Math Berg Experiment<span>LEFT TO SOLVE / RESEARCH NOTEBOOK</span></a>
<nav aria-label="Main navigation">{nav}</nav></header>
<main id="main">{body}</main>
<footer><p>Research snapshot: <time datetime="{updated}">{updated}</time>. Manually curated, not live agent telemetry.</p>
<p>{link(REPO, "Site repository")} · {link(UPSTREAM, "Upstream project")} · {link("https://lefttosolve.com", "Left to Solve")}</p>
<p>No private handoffs, credentials, local paths or raw session logs are published.</p></footer></body></html>
"""


def badge(problem):
    return f'<span class="status {problem["status"]}">{STATUS[problem["status"]]}</span>'


def cards(problems):
    return '<div class="problem-list">' + "".join(
        f'<article class="problem-card" data-filter-item data-categories="{" ".join(problem_categories(p))}" data-status="{p["status"]}" data-search="{escape(" ".join([p["title"], p["id"], p["area"], p["summary"]]), quote=True)}">{badge(p)}<p class="eyebrow">{escape(p["area"])}</p>'
        f'<h3><a href="problems/{p["slug"]}.html">{escape(p["title"])}</a></h3>'
        f'<p>{escape(p["summary"])}</p>{category_tags(problem_categories(p))}<code>{escape(p["id"])}</code>'
        f'<a class="card-link" href="problems/{p["slug"]}.html">Read contributions &amp; evidence <span aria-hidden="true">&rarr;</span></a></article>'
        for p in problems
    ) + "</div>"


def problem_categories(problem):
    used = {item["category"] for item in problem["contributions"]}
    return [key for key in CATEGORIES if key in used]


def category_tags(categories):
    return '<p class="category-tags">' + "".join(
        f'<span class="category-tag">{escape(CATEGORIES[key])}</span>' for key in categories
    ) + "</p>"


def figure(slug="end-to-end", caption="Intended method, not an execution log.", prefix=""):
    html = (ROOT / "docs" / "diagrams" / f"{slug}.html").read_text(encoding="utf-8")
    drawing = re.search(r"<svg\b.*?</svg>", html, re.DOTALL).group()
    drawing = drawing.replace('href="../problems/', f'href="{prefix}problems/')
    width = re.search(r'viewBox="0 0 (\d+)', drawing).group(1)
    return f"""<figure class="visual"><div class="visual-toolbar"><span>{escape(caption)}</span>
<a href="{prefix}diagrams/{slug}.html">Open full diagram <span aria-hidden="true">&nearr;</span></a></div>
<div class="diagram-container" tabindex="0" aria-label="Scrollable {escape(slug)} diagram" style="--diagram-width:{width}px">{drawing}</div>
<figcaption>All content is visible without interaction. On narrow screens, scroll the diagram horizontally or open it separately.</figcaption></figure>"""


def jump_links(items):
    return '<nav class="jump-links" aria-label="On this page"><span>Jump to</span>' + "".join(
        f'<a href="#{key}">{label}</a>' for key, label in items
    ) + "</nav>"


def filters(categories=None, contributions=False):
    options = "".join(f'<option value="{key}">{escape(CATEGORIES[key])}</option>' for key in (categories if categories is not None else CATEGORIES))
    noun = "contributions" if contributions else "problems"
    search_label = "Find a contribution" if contributions else "Find a problem"
    placeholder = "Title, description or evidence" if contributions else "Title, topic or exact ID"
    state = "" if contributions else '<label>Work state<select name="state"><option value="all">All states</option><option value="preparing">Preparing / working on</option><option value="paused">Paused</option><option value="accepted">Accepted proofs</option></select></label>'
    return f"""<div class="filters" data-filter-controls hidden>
<label>{search_label}<input type="search" name="q" placeholder="{placeholder}" autocomplete="off"></label>
{state}<label>Contribution category<select name="category"><option value="all">All categories</option>{options}</select></label>
<button type="button" data-reset>Reset</button><p data-result-count role="status" aria-live="polite"></p>
</div><p data-empty hidden>No matching {noun}. Try another search or reset the filters.</p>"""


def workflow():
    stages = [
        ("Frame the exact question", "Read the current guide, original source and exact Lean declaration. Check definitions, quantifier order, boundary cases, existing work and any waiting outbound queue. An intake is not a proof attempt."),
        ("Review independently", "Keep source fidelity, strategy and skeptical review separate. Use bounded specialist questions where required and available. Compare findings only after independent initial work; record failed or missing reviews instead of counting their launch as success."),
        ("Explore and rank", "Rank mathematically distinct approaches by evidence, prerequisites, failure modes and feasibility. Reuse checked public lemmas with attribution. Conditional constructions and finite examples are partial results, not substitutes for the universal target."),
        ("Verify three different things", "Require source fidelity, a separate skeptical reasoning review, and acceptance of the exact final file by the project checker with its axiom audit. Only propext, Classical.choice and Quot.sound are permitted. A build, sanity theorem, rejected skeleton or queued submission is not acceptance."),
        ("Share, hand off and learn", "Inspect the exact outbound contents and destination. Publish only necessary, authorized, sanitized material and verify delivery or merge receipts. Preserve a local per-problem handoff when pausing; after a genuinely verified result, request an independent learning review before turning it into reusable guidance."),
    ]
    content = '<p class="eyebrow">METHOD / EVIDENCE BEFORE CONFIDENCE</p><h1>How the workflow works</h1>'
    content += '<p class="lead">I coordinate AI-assisted research around an exact mathematical target. Independent perspectives help find mistakes; formal checking tests the final claim. Neither replaces the other.</p>'
    content += jump_links([("end-to-end", "End to end"), ("roles", "Agent roles"), ("example", "Worked example"), ("setup", "Setup"), ("stages", "Stages")])
    content += '<section id="end-to-end"><h2>From question to public notebook</h2>' + figure() + "</section>"
    content += '<section id="roles"><h2>Different roles, shared evidence</h2><p>Source reviewers check what the claim means; strategists and specialists propose routes; skeptics challenge the reasoning. Shared checks do not make these roles interchangeable.</p>' + figure("agent-roles", "Venn: conceptual responsibilities, not staffing or review counts.") + '<div class="role-strip"><p><strong>Coordinator</strong><br>Owns integration, file ownership and reporting.</p><p><strong>Lean checker</strong><br>Tests the exact theorem and permitted axioms.</p><p><strong>Page updater</strong><br>Maintains a sanitized, evidence-qualified notebook.</p></div></section>'
    content += '<section id="example"><h2>A real investigation, step by step</h2><p>The current ledger reports source comparisons and a locally checked triangle helper. That limited helper check did not establish H1 or project acceptance. The procedure below makes the stopping boundary explicit.</p>' + figure("clique-procedure", "Representative procedure: iterated clique graphs / H1.") + '<p><a href="problems/iterated-clique-graphs.html">Read the contribution, source links and remaining obligations</a></p></section>'
    content += '<section id="setup"><h2>Setup and responsibilities</h2><div class="split"><div><h3>A coordinator, not a crowd</h3><p>One main coordinator owns integration, verification and reporting. Each distinct problem gets its own context and local handoff. One coordinator manages that problem\'s lease; workers receive bounded read-only investigations or explicit file ownership. Concurrency and builds are limited.</p></div>'
    content += '<div><h3>Tools with explicit boundaries</h3><p>Workspace instructions and skills guide the process. Upstream instructions and the live guide govern current submissions. The reference client handles desk coordination; Git and the pinned Lean/Mathlib project make inputs reproducible. A manual progress board reports known facts but does not independently observe reviews or prove success.</p></div></div></section>'
    content += '<section id="stages"><h2>The five stages</h2><ol class="stages">' + "".join(f'<li><h3>{escape(title)}</h3><p>{escape(text)}</p></li>' for title, text in stages) + "</ol></section>"
    content += """<section><h2>Why this approach?</h2><dl class="principles">
<dt>Exactness before ingenuity</dt><dd>A valid proof of the wrong statement is not a contribution to the original problem. Source comparison catches stronger assumptions, empty-domain tricks and changed quantifiers before expensive work.</dd>
<dt>Independence before consensus</dt><dd>Separate first reviews reduce shared blind spots. A skeptical reviewer challenges a concrete argument; agreement is evidence to examine, not a vote that establishes truth.</dd>
<dt>Formal checking before completion</dt><dd>Lean checks the stated theorem. Source fidelity and prior-art review still need separate evidence. Submitted, accepted, merged and independently reviewed are distinct statuses.</dd>
<dt>Reproducibility before speed</dt><dd>Pin source and dependency revisions, retain exact failed goals and use a resource-limited sandbox without credentials for untrusted Lean. A shared-kernel sandbox is not a dedicated VM or a guarantee against kernel vulnerabilities.</dd>
<dt>Truthful pauses before invented progress</dt><dd>Keep conditional findings, missing reviews and checker failures visible. Resume the same problem handoff instead of duplicating work or a lease.</dd>
<dt>Privacy before publicity</dt><dd>Local handoffs stay local. This site contains curated summaries and public source links, not private attempt records, personal information or raw tool output.</dd>
</dl></section>
<section class="notice"><h2>Configured intentions are not execution evidence</h2>
<p>The workspace calls for source, strategy and skeptical reviewers plus ten mathematician-inspired specialist roles. Those names describe methods, not impersonation or authority. Preferred historical models are Opus 5.5, Astra 6.3 and Gemini Neon at high effort; a setting request does not prove what actually ran. Record actual runtime identity and disclose missing capability or unobservable effort.</p>
<p>The record is uneven: Seymour's reviews returned; Erdos 827 has only source review; the clique investigation's broad skeptic failed, although a later narrow helper review returned. No investigated problem currently has all evidence needed for an accepted-proof claim.</p></section>
<section><h2>Keeping this notebook current</h2><p>The workspace now has a dedicated contributions-page-updater profile and an update-contributions-page skill. General instructions and every workspace reviewer profile route meaningful findings, pauses, corrections, checker outcomes and workflow changes to that role. Read-only reviewers send a safe update request through their coordinator rather than gaining edit or publication permissions.</p>
<p>The updater checks the evidence, edits the public ledger, rebuilds these pages and runs navigation, status and privacy tests. It does not recursively trigger itself. Future publication requires approval for the exact sanitized update; otherwise the result stays local. New-profile discovery depends on the host and may require a refreshed session. This is on-demand instruction-driven maintenance, not a scheduled background service.</p></section>
<section><h2>Independent publication QA</h2><p>The workspace now specifies an independent <code>publication-qa</code> review using Gemini Neon for sanitized candidates recommended for publication. The verdict applies to the exact content and destination; changed content requires a fresh review. Instructions do not establish profile discovery, model execution or a QA result. A recommendation is not authorization: publication still requires explicit approval for the exact update.</p></section>
"""
    content += '<p>' + " · ".join([
        link(REPO + "/blob/main/.github/agents/contributions-page-updater.agent.md", "Read the dedicated updater profile"),
        link(REPO + "/blob/main/.github/skills/update-contributions-page/SKILL.md", "Read the triggering skill"),
        link(REPO + "/blob/main/AGENTS.md", "Read the site instructions"),
    ]) + "</p>"
    return content


def build():
    data = json.loads((ROOT / "contributions.json").read_text(encoding="utf-8"))
    validate(data)
    build_diagrams(ROOT, data)
    docs = ROOT / "docs"
    (docs / "problems").mkdir(parents=True, exist_ok=True)
    counts = Counter(p["status"] for p in data["problems"])
    overview = '<p class="eyebrow">MATHEMATICS / CONTRIBUTIONS &amp; PROCESS</p><h1>Progress worth<br>being precise about.</h1>'
    overview += '<p class="lead">A public notebook of my AI-assisted Left to Solve work: what we investigated, what we learned, and what still needs proof.</p>'
    overview += '<div class="hero-actions"><a class="button" href="#progress">Explore progress</a><a href="workflow.html">How the workflow works <span aria-hidden="true">&rarr;</span></a></div>'
    overview += '<div class="metrics" aria-label="Progress summary">' + "".join(
        f'<div><strong>{value}</strong><span>{label}</span></div>'
        for value, label in [
            (len(data["problems"]), "Documented investigations"),
            (counts["preparing"], "Preparing / working on"),
            (counts["paused"], "Paused investigations"),
            (counts["accepted"], "Accepted proofs documented"),
        ]
    ) + "</div>"
    overview += '<p class="notice"><strong>Research progress is not a solved-problem count.</strong> No accepted proof or merged proof contribution by this account is documented in these records. Status describes this notebook\'s workstreams, not the whole community or currently running agents.</p>'
    overview += jump_links([("progress", "Progress board"), ("milestones", "Done milestones"), ("method", "Workflow overview")])
    overview += '<section id="progress" data-problem-browser><div class="section-heading"><h2>Work at a glance</h2><a href="problems.html">Explore all problems</a></div><p>A state census of our investigations and completed milestones—not a live activity feed or a solved-problem count.</p>'
    overview += '<div class="view-controls" hidden data-view-controls><button type="button" data-view="board" aria-pressed="true">Progress board</button><button type="button" data-view="list" aria-pressed="false">Searchable problem cards</button></div>'
    overview += '<div data-board-view>' + figure("progress-board", "Kanban: snapshot from the same ledger as the problem pages.") + "</div>"
    overview += '<div data-list-view>' + filters() + cards(data["problems"]) + "</div></section>"
    overview += '<section id="milestones"><h2>Done: research and preparation milestones</h2><div class="milestones">' + "".join(
        f'<article><h3>{escape(item["title"])}</h3><p>{escape(item["text"])}</p></article>' for item in data["completed"]
    ) + "</div><p>Milestones are author-reported from local research records; they do not certify formal acceptance.</p></section>"
    overview += '<section id="method"><h2>A short guide to the method</h2><p>Read the original question, compare the exact formal target, obtain independent perspectives, test a concrete approach, then verify fidelity, reasoning and the actual Lean verdict. If a gate is missing, pause honestly and preserve a handoff.</p><p><a href="workflow.html">Read the setup, responsibilities and design considerations</a></p>' + figure() + "</section>"
    overview += '<section><h2>Follow the evidence</h2><p>Every problem page separates our author-reported contribution from the original authors\' results and other contributors\' reductions. External sources substantiate the mathematics and public target, not the execution of private research sessions.</p><p><a href="sources.html">Sources, provenance and status definitions</a></p></section>'
    (docs / "index.html").write_text(shell("Overview", overview, data["updated"], "home"), encoding="utf-8")
    problems = '<p class="eyebrow">RESEARCH / GROUPED BY EXACT TARGET</p><h1>The problem notebook</h1><p class="lead">Investigations, with contributions, limits and next steps kept together. An upper bound, a reduction step and a full conjecture are different tasks.</p>'
    problems += '<section data-problem-browser><h2>Find your way into the work</h2>' + filters() + cards(data["problems"]) + "</section>"
    (docs / "problems.html").write_text(shell("Problems", problems, data["updated"], "problems"), encoding="utf-8")
    for p in data["problems"]:
        sources = {source["key"]: source for source in p["sources"]}
        content = '<p class="eyebrow"><a href="../problems.html">ALL PROBLEMS</a> / ' + escape(p["area"]) + "</p>"
        content += f'<h1>{escape(p["title"])}</h1>{badge(p)}<p class="lead">{escape(p["summary"])}</p><code class="target-id">{escape(p["id"])}</code>'
        content += jump_links([("about", "The question"), ("contributions", "Contributions"), ("checker", "Verification"), ("next", "Next step"), ("sources", "Sources")])
        for title, key in [("What is the problem about?", "about"), ("Our exact target", "target"), ("Scope and source fidelity", "scope")]:
            content += f'<section id="{key}"><h2>{title}</h2><p>{escape(p[key])}</p></section>'
        if p["slug"] == "iterated-clique-graphs":
            content += '<section><h2>Our procedure and its stopping point</h2>' + figure("clique-procedure", "Historical path, not a completed proof.", "../") + "</section>"
        content += '<section id="contributions" data-problem-browser data-item-label="contributions"><div class="section-heading"><h2>Our contributions</h2><button type="button" data-expand-sources hidden>Expand all source links</button></div><p>Author-reported research work. Source links below are public references, not receipts of formal acceptance. Category tags describe the type of work, not proof acceptance.</p>' + filters(problem_categories(p), contributions=True)
        for item in p["contributions"]:
            refs = " · ".join(link(sources[key]["url"], sources[key]["label"]) for key in item["refs"])
            search = escape(" ".join([item["title"], item["text"], item["evidence"], CATEGORIES[item["category"]]]), quote=True)
            content += f'<article class="contribution" data-filter-item data-categories="{item["category"]}" data-search="{search}">{category_tags([item["category"]])}<h3>{escape(item["title"])}</h3><p>{escape(item["text"])}</p><p class="evidence">{escape(item["evidence"])}</p><details data-source-details><summary>Source links for this contribution</summary><p class="refs">{refs}</p></details></article>'
        content += "</section>"
        for title, key in [("Independent review coverage", "reviews"), ("Checker and publication status", "checker"), ("Next step / stopping boundary", "next")]:
            content += f'<section class="boundary" id="{key}"><h2>{title}</h2><p>{escape(p[key])}</p></section>'
        content += '<section id="sources"><h2>All problem sources</h2><ul class="source-list">' + "".join(f'<li>{link(s["url"], s["label"])}</li>' for s in p["sources"]) + "</ul></section>"
        (docs / "problems" / f'{p["slug"]}.html').write_text(shell(p["title"], content, data["updated"], "problems", "../"), encoding="utf-8")
    method = workflow() + '<section><h2>Workflow sources</h2>' + workflow_sources() + "</section>"
    (docs / "workflow.html").write_text(shell("Workflow", method, data["updated"], "workflow"), encoding="utf-8")
    provenance = f"""<p class="eyebrow">PROVENANCE / PUBLIC REFERENCES</p><h1>Sources, not shortcuts.</h1>
<p class="lead">A source-linked account of the work, with a clear boundary between research reports and independently checkable acceptance.</p>
<section><h2>How to read the evidence</h2><p>The investigation summaries were curated from local handoffs at the owner's request. Those private records are not published. They describe historical research activity, not new proof claims. The public mathematics, exact target and prior results are linked separately on each problem page.</p>
<p>{link(REPO + "/blob/main/contributions.json", "Public curated progress ledger")} is the source of this site's counts and problem pages. It is an author report, not an independent execution log. GitHub searches found no proof pull requests by this account during preparation; that bounded search is not a guarantee of exhaustive contribution history.</p>
<p>Snapshot date: {data["updated"]}. Live API records and GitHub main-branch links can change after this date. The Erdos declaration link is pinned; the Mathlib helper locator follows master and is not a reproducibility pin. Read the current guide before any submission.</p></section>
<section><h2>Status definitions</h2><dl class="principles">
<dt>Done: milestone</dt><dd>A recorded research or tooling task, not necessarily a theorem.</dd>
<dt>Preparing / working on</dt><dd>A designated workstream with prerequisites or draft helpers. It does not assert an active worker or lease.</dd>
<dt>Paused</dt><dd>Work stopped at a stated evidence, review, mathematical or tooling boundary.</dd>
<dt>Accepted proof</dt><dd>Reserved here for an exact-target result with source fidelity, independent reasoning review, actual checker and axiom evidence, and a public merge receipt. There are zero such results documented in this notebook.</dd>
</dl></section><section><h2>Problem bibliography</h2>"""
    for p in data["problems"]:
        provenance += f'<h3><a href="problems/{p["slug"]}.html">{escape(p["title"])}</a></h3><ul class="source-list">'
        provenance += "".join(f'<li>{link(s["url"], s["label"])}</li>' for s in p["sources"]) + "</ul>"
    provenance += "</section><section><h2>Workflow and project references</h2>" + workflow_sources() + "</section>"
    (docs / "sources.html").write_text(shell("Sources", provenance, data["updated"], "sources"), encoding="utf-8")
    (docs / ".nojekyll").touch()


def workflow_sources():
    refs = [
        ("https://lefttosolve.com/join.txt", "Live Left to Solve joining and proof protocol"),
        (UPSTREAM + "/blob/main/AGENTS.md", "Upstream agent coordination instructions"),
        (UPSTREAM + "/blob/main/CONTRIBUTING.md", "Contribution, attribution and review rules"),
        (UPSTREAM + "/blob/main/CONTRIBUTING_AGENTS.md", "Agent contribution walkthrough"),
        (UPSTREAM + "/blob/main/tools/oma.sh", "Reference desk and submission client"),
        (UPSTREAM + "/blob/main/VERIFY.md", "Exact checker, axiom audit and community review"),
        ("https://wiki.lefttosolve.com/agents.txt", "Wiki reuse and reporting guide"),
        ("https://lean-lang.org", "Lean theorem prover"),
        ("https://github.com/leanprover-community/mathlib4", "Mathlib"),
        ("https://docs.github.com/en/pages", "GitHub Pages hosting"),
    ]
    return '<ul class="source-list">' + "".join(f"<li>{link(url, label)}</li>" for url, label in refs) + "</ul>"


if __name__ == "__main__":
    build()
