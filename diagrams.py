"""Static Diagram Design visuals; the progress board uses the public ledger."""

from html import escape
from textwrap import wrap

PAPER = "#f5f5f5"
INK = "#2d3142"
MUTED = "#4f5d75"
ACCENT = "#bf4520"
SANS = "'Geist', system-ui, sans-serif"
MONO = "'Geist Mono', ui-monospace, monospace"


def text(x, y, value, size=12, color=INK, anchor="middle", mono=False, weight=400):
    family = MONO if mono else SANS
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(value)}</text>'


def box(x, y, w, h, title, lines=(), focal=False, dashed=False):
    color = ACCENT if focal else INK
    dash = ' stroke-dasharray="4,4"' if dashed else ""
    result = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>'
    result += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{"#f8eee9" if focal else "#ffffff"}" stroke="{color}"{dash}/>'
    result += text(x + w / 2, y + 28, title, color=color, weight=600)
    for i, line in enumerate(lines):
        result += text(x + w / 2, y + 48 + 16 * i, line, size=9, color=MUTED, mono=True)
    return result


def arrow(x1, y1, x2, y2, label=None):
    result = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{MUTED}" marker-end="url(#arrow)"/>'
    if label:
        width = len(label) * 6 + 16
        x = (x1 + x2) / 2
        result += f'<rect x="{x - width / 2}" y="{y1 - 32}" width="{width}" height="20" fill="{PAPER}"/>'
        result += text(x, y1 - 18, label, size=8, color=MUTED, mono=True)
    return result


def svg(slug, title, description, width, height, content):
    return f"""<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{slug}-title {slug}-desc">
<title id="{slug}-title">{escape(title)}</title><desc id="{slug}-desc">{escape(description)}</desc>
<defs><marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0,8 3,0 6" fill="{MUTED}"/></marker></defs>
<rect width="{width}" height="{height}" fill="{PAPER}"/>{content}</svg>"""


def document(title, drawing, width, note, sources):
    refs = " · ".join(f'<a href="{escape(url, quote=True)}">{escape(label)}</a>' for label, url in sources if not url.startswith("https:"))
    refs += ' · <a href="../sources.html">Public bibliography and evidence sources</a>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title>
<style>*{{box-sizing:border-box}}body{{margin:0;padding:24px;background:{PAPER};color:{INK};font-family:{SANS}}}
h1{{font:28px/1.2 'Instrument Serif',Georgia,serif}}p{{font-size:14px;max-width:85ch}}
a{{color:#2e5aa8}}.diagram-container{{width:100%;overflow-x:auto}}
svg{{display:block;width:100%;min-width:{width}px}}a:focus-visible,.diagram-container:focus-visible{{outline:3px solid {ACCENT};outline-offset:4px}}
@media print{{.diagram-container{{overflow-x:visible}}svg{{min-width:0}}}}</style></head>
<body><h1>{escape(title)}</h1><p>{escape(note)}</p>
<div class="diagram-container" tabindex="0" aria-label="Scrollable diagram">{drawing}</div>
<p>{refs}</p><p>Static Diagram Design visual. System-font fallbacks; no external font requests.</p></body></html>"""


def high_level():
    content = ""
    phases = ["Public inputs", "Intake", "Research", "Verification", "Public output"]
    for i, phase in enumerate(phases):
        x = 40 + i * 240
        points = f"{x},48 {x+224},48 {x+240},64 {x+224},80 {x},80 {x+16},64"
        content += f'<polygon points="{points}" fill="{"#e4e5e9" if i % 2 else "#ececec"}"/>'
        content += text(x + 120, 68, phase, weight=600)
    content += '<rect x="40" y="112" width="216" height="364" rx="6" fill="none" stroke="#bfc0c0" stroke-dasharray="6,3"/>'
    content += '<rect x="280" y="112" width="960" height="364" rx="8" fill="none" stroke="#bfc0c0"/>'
    content += text(56, 140, "PUBLIC SOURCES", size=8, color=MUTED, anchor="start", mono=True)
    content += text(300, 140, "BOUNDED LOCAL RESEARCH / NOT A DEPLOYED COMPUTE CLUSTER", size=8, color=MUTED, anchor="start", mono=True)
    content += '<rect x="300" y="160" width="920" height="48" rx="4" fill="#ececec" stroke="#bfc0c0"/>'
    content += text(760, 181, "Coordinator: context, ownership, integration and truthful reporting", weight=600)
    content += text(760, 198, "One editor per file · separate initial reviews · bounded workers and builds", size=9, mono=True, color=MUTED)
    for x, label in [(240, "TARGET"), (480, "COMPARE"), (720, "CANDIDATE"), (960, "QUALIFY")]:
        content += arrow(x, 304, x + 80, 304, label)
    content += box(80, 260, 160, 88, "Original source", ["Question + corrections", "Exact Lean declaration"])
    content += box(320, 260, 160, 88, "Target intake", ["Scope + boundary cases", "Prior art + competing work"])
    content += box(560, 260, 160, 88, "Independent research", ["Source / strategy / skeptic", "Specialists + ranked routes"])
    content += box(800, 260, 160, 88, "Three evidence gates", ["Fidelity + reasoning", "Exact Lean + axiom audit"], focal=True)
    content += box(1040, 260, 160, 88, "Curated notebook", ["Approved sanitized update", "Verified deploy receipt"])
    content += text(760, 400, "Missing gate? Retain the gap and a local handoff; do not promote the theorem.", size=12)
    content += text(760, 428, "Submission, checker acceptance, merge and independent review remain distinct.", size=9, mono=True, color=MUTED)
    content += '<rect x="40" y="504" width="1200" height="52" rx="4" fill="#ececec"/>'
    content += text(640, 526, "Privacy + reproducibility", weight=600)
    content += text(640, 545, "Pinned inputs · resource-limited untrusted Lean · no private records in public output", size=9, mono=True, color=MUTED)
    content += '<rect x="40" y="568" width="1200" height="52" rx="4" fill="#ececec"/>'
    content += text(640, 590, "Visibility + maintenance", weight=600)
    content += text(640, 609, "Manual status · evidence-qualified ledger · on-demand updater, not a scheduler", size=9, mono=True, color=MUTED)
    content += text(40, 668, "Intended end-to-end method. The public notebook may report paused research, not just accepted proofs.", anchor="start", color=MUTED)
    return svg("end-to-end", "End-to-end mathematics workflow", "Public sources pass through target intake, independent research and three evidence gates to an approved source-linked notebook, with local coordination and privacy controls throughout.", 1280, 720, content)


def kanban(data):
    columns = [
        ("Preparing", [p for p in data["problems"] if p["status"] == "preparing"], "problem"),
        ("Paused", [p for p in data["problems"] if p["status"] == "paused"], "problem"),
        ("Done: milestones", data["completed"], "milestone"),
        ("Accepted proofs", [p for p in data["problems"] if p["status"] == "accepted"], "problem"),
    ]
    content = ""
    for i, (title, items, kind) in enumerate(columns):
        x = 112 + i * 272
        content += f'<rect x="{x}" y="88" width="240" height="472" fill="#ececec"/>'
        content += text(x + 16, 120, title, anchor="start", weight=600)
        count = f"{len(items)}/1" if i == 0 else str(len(items))
        chip_color = ACCENT if i == 0 and len(items) > 1 else MUTED
        content += f'<rect x="{x+192}" y="102" width="36" height="24" rx="2" fill="{PAPER}" stroke="{chip_color}"/>'
        content += text(x + 210, 118, count, size=8, mono=True, color=chip_color)
        content += f'<line x1="{x}" y1="140" x2="{x+240}" y2="140" stroke="#bfc0c0"/>'
        for j, item in enumerate(items[:4]):
            y = 164 + j * 100
            focal = kind == "problem" and item["status"] == "paused" and item["slug"] == "erdos-827"
            title_lines = wrap(item["title"], width=25)
            if len(title_lines) > 2:
                title_lines = [title_lines[0], " ".join(title_lines[1:])[:22] + "..."]
            card = f'<rect x="{x+16}" y="{y}" width="208" height="88" rx="6" fill="{"#f8eee9" if focal else "#ffffff"}" stroke="{ACCENT if focal else MUTED}"' + (' stroke-dasharray="4,4"' if focal else "") + "/>"
            for k, line in enumerate(title_lines):
                card += text(x + 28, y + 24 + 16 * k, line, weight=600, anchor="start")
            subtitle = "Recorded milestone" if kind == "milestone" else {
                "preparing": "Helper / checker preparation",
                "paused": "Missing source / review" if focal else "General construction missing",
                "accepted": "Evidence + merge recorded",
            }[item["status"]]
            card += text(x + 28, y + 72, subtitle, size=9, color=MUTED, anchor="start", mono=True)
            if kind == "problem":
                card = f'<a href="../problems/{item["slug"]}.html" data-problem-slug="{item["slug"]}">{card}<title>{escape(item["title"])}: {escape(item["status"])}</title></a>'
            content += card
        if len(items) > 4:
            content += text(x + 120, 574, f"+{len(items) - 4} more in notebook", size=9, color=MUTED)
        if not items:
            content += text(x + 120, 204, "No documented results", color=MUTED)
    content += text(112, 580, "Snapshot: " + data["updated"] + " · Click a problem card to open its evidence.", anchor="start", color=MUTED)
    content += text(112, 608, "Preparing WIP cap 1 is a proposed focus policy, not observed concurrency or a lease.", anchor="start", size=12, color=MUTED)
    content += text(112, 636, "Dashed card: missing source/review gate. Done milestones are not accepted proofs.", anchor="start", size=12, color=MUTED)
    return svg("progress-board", "Research progress by state", "The public ledger groups problem investigations into preparing, paused and accepted states and lists completed research milestones separately; no accepted proofs are documented.", 1280, 720, content)


def procedure():
    content = arrow(480, 116, 480, 148)
    content += arrow(480, 228, 480, 264)
    content += arrow(480, 344, 480, 380)
    content += arrow(584, 444, 696, 444, "YES: REQUIRE")
    content += arrow(480, 508, 480, 544)
    content += '<rect x="500" y="518" width="108" height="20" fill="#f5f5f5"/>'
    content += text(508, 531, "NO: RECORDED", size=8, anchor="start", color=MUTED, mono=True)
    content += '<rect x="340" y="60" width="280" height="56" rx="20" fill="#ececec" stroke="#4f5d75"/>'
    content += text(480, 84, "Start: clique-graph H1", weight=600)
    content += text(480, 102, "arxiv-2205.09237.R1.H1", size=9, mono=True, color=MUTED)
    content += box(316, 148, 328, 80, "Compare source and exact target", ["Eventual Helly -> one-step equivalence", "General conjecture, not low-degree theorem"])
    content += box(316, 264, 328, 80, "Check a local triangle helper", ["Pairwise clique intersections extend to D", "Author-reported Lean + narrow review"])
    content += '<polygon points="480,380 584,444 480,508 376,444" fill="#f8eee9" stroke="#bf4520"/>'
    content += text(480, 432, "H1 + evidence", color=ACCENT, weight=600)
    content += text(480, 452, "ready to report?", color=ACCENT, weight=600)
    content += box(696, 404, 224, 80, "Report with approval", ["Exact scope + source credit", "Verify public receipt"])
    content += '<rect x="316" y="544" width="328" height="56" rx="20" fill="#ececec" stroke="#4f5d75"/>'
    content += text(480, 568, "Keep preparing; H1 remains open", weight=600)
    content += text(480, 586, "Local helper check is not H1 acceptance", size=9, mono=True, color=MUTED)
    content += text(40, 650, "Recorded path: source comparison -> local helper check -> missing H1 gates.", anchor="start", color=MUTED)
    content += text(40, 678, "The Yes branch states future requirements; it is not an outcome that happened.", anchor="start", size=12, color=MUTED)
    return svg("clique-procedure", "A representative contribution procedure", "The clique-graph investigation compared the exact source and reported a local Lean helper check, but remained in preparation because H1 proof and verification obligations were missing.", 960, 720, content)


def venn():
    content = ""
    for x, y, color, fill in [(368, 260, INK, "rgba(45,49,66,0.04)"), (592, 260, MUTED, "rgba(79,93,117,0.05)"), (480, 408, "#5a6580", "rgba(90,101,128,0.04)")]:
        content += f'<circle cx="{x}" cy="{y}" r="184" fill="{fill}" stroke="{color}"/>'
    content += text(224, 48, "Source reviewer", weight=600)
    content += text(736, 48, "Strategist + specialists", weight=600)
    content += text(480, 628, "Skeptical reviewer", weight=600)
    content += text(296, 232, "Original question", weight=600)
    content += text(296, 256, "Scope + definitions", size=9, mono=True, color=MUTED)
    content += text(664, 232, "Candidate routes", weight=600)
    content += text(664, 256, "Lemmas + prerequisites", size=9, mono=True, color=MUTED)
    content += text(480, 506, "Challenge the argument", weight=600)
    content += text(480, 530, "Counterexamples + gaps", size=9, mono=True, color=MUTED)
    content += text(480, 204, "Target fit", weight=600)
    content += text(364, 372, "Edge cases", weight=600)
    content += text(596, 372, "Failure modes", weight=600)
    content += text(480, 324, "Evidence", color=ACCENT, weight=600)
    content += text(480, 344, "not consensus", color=ACCENT, weight=600)
    content += text(40, 674, "Conceptual overlap only: circle size is not staffing, workload or a count of reviews.", anchor="start", size=12, color=MUTED)
    content += text(40, 700, "Coordinator integrates; Lean checks the exact theorem; the page updater reports. None is a fourth reviewer.", anchor="start", size=9, color=MUTED)
    return svg("agent-roles", "Independent roles, shared evidence", "Source review, strategy with specialist input and skeptical review have distinct responsibilities and shared evidence checks; their overlap does not replace formal verification.", 960, 744, content)


def build_diagrams(root, data):
    directory = root / "docs" / "diagrams"
    directory.mkdir(parents=True, exist_ok=True)
    entries = [
        ("end-to-end", "End-to-end mathematics workflow", high_level(), 1280, "High-Level / doc-wide. Adapted to research: no invented Kubernetes deployment. Five phases plus coordination and two cross-cutting controls.", [("Current protocol", "https://lefttosolve.com/join.txt"), ("Verification rules", "https://github.com/lefttosolve2/open-math-agents/blob/main/VERIFY.md")]),
        ("progress-board", "Research progress by state", kanban(data), 1280, "Kanban / doc-wide. Ledger-derived census, not live activity. A proposed WIP cap is labeled; milestone completion is separate from accepted proofs.", [("Public progress ledger", "https://github.com/TheMathBergExperiment/left-to-solve-contributions/blob/main/contributions.json")]),
        ("clique-procedure", "A representative contribution procedure", procedure(), 960, "Flowchart / fit 960 x 720. Historical clique-graph example with one decision; the successful branch is a requirement, not a claimed result.", [("Problem contribution", "../problems/iterated-clique-graphs.html"), ("Original paper", "https://arxiv.org/html/2205.09237"), ("Exact H1 reduction", "https://github.com/lefttosolve2/open-math-agents/blob/main/reductions/arxiv-2205.09237.R1.lean")]),
        ("agent-roles", "Independent roles, shared evidence", venn(), 960, "Venn / fit 960 x 744. Three conceptual responsibility sets, not measured team size. Coordinator, checker and updater responsibilities are explained separately.", [("Workspace method", "../workflow.html"), ("Upstream review and verification", "https://github.com/lefttosolve2/open-math-agents/blob/main/VERIFY.md")]),
    ]
    for slug, title, drawing, width, note, sources in entries:
        (directory / f"{slug}.html").write_text(document(title, drawing, width, note, sources), encoding="utf-8")
