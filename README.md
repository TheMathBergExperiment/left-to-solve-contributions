# Left to Solve contributions

A static, source-linked notebook for TheMathBergExperiment's mathematics
investigations. GitHub Pages serves `docs/` from `main`.

## Update

Edit the sanitized `contributions.json` ledger, then run:

```powershell
python build.py
python -m unittest discover -s tests -v
node --test tests\site.test.cjs
```

Commit the ledger and regenerated HTML together. Navigation, counts and
per-problem pages are generated from one record. `diagrams.py` generates
four static Diagram Design visuals and `build.py` embeds their SVG inline
in the pages. The existing standalone `docs/diagrams/workflow.html` is
retained. When visuals change, run the Diagram Design self-check and geometry
checker and review desktop and mobile rendering in a browser.

## Evidence policy

This is a manually curated author report, not live agent telemetry or an
independent record of formal acceptance. Problem links identify public
sources and existing work; they do not imply our authorship of those results.
There are no documented accepted proofs in the initial snapshot.

Never copy private handoffs, raw session logs, personal information,
credentials or local machine paths into this repository. An accepted status
requires explicit fidelity, reasoning, checker/axiom and merge evidence URLs.
Check the live upstream protocol before proof work or submission.

## Design

The four generated visuals are:

- An end-to-end High-Level diagram adapted to research, not an actual cluster.
- A ledger-derived kanban snapshot; its WIP cap is proposed, not observed.
- A clique procedure showing an author-reported local helper check, while H1
  remains unproved.
- An agent-roles Venn showing conceptual responsibilities, not workload or
  review counts.

The site uses a light editorial palette and system-font fallbacks, with no
third-party font requests or analytics. Local browser JavaScript provides
progressive enhancement: search words and state are matched together,
filters can be restored and shared by URL, board and list views can be
selected, and native source details can be expanded or collapsed in bulk.
Main content remains static and accessible without JavaScript; source and
verification qualifiers are not hidden by these controls. No package
installation or frontend build dependency is required.

Every contribution has a required `category`, selected from `build.py`'s
`CATEGORIES`: `source-review`, `formal-checking`, `conditional-results`,
`obstruction-analysis`, `literature-review`, or `research-correction`.
These labels describe the contribution type, not its acceptance status.
Problem cards aggregate contribution categories, and the category dropdown
filters cards together with search and state. On an individual problem page,
categories tag and filter individual contributions together with search;
they do not hide the separate checker or bibliography sections. Category
filter state is shareable by URL. Without JavaScript, all tags and content
remain visible.

## On-demand page maintenance

The enclosing workspace has a `contributions-page-updater` agent and an
`update-contributions-page` skill. General instructions and all workspace
reviewer profiles route meaningful changes to that role. Read-only reviewers
relay requests through their coordinator; they keep their original permissions.
Portable site-scoped versions are included under `.github/agents/` and
`.github/skills/`, with routing in `.github/copilot-instructions.md` and `AGENTS.md`.
The updater tests a sanitized local update and publishes only with explicit
approval for that exact update. This is instruction-driven, not a scheduled
background service. The updater does not dispatch itself. Native invocation
is supported by the task tool; this does not establish that it was used in
any earlier session.

Workspace instructions describe on-demand routing for bounded work and
independent publication review. Instructions, profile availability and hook
configuration are not evidence that a task, review or check ran. Public
sources identify references, not execution receipts; problem statuses and
verification limits remain as stated in the ledger. Publication requires
explicit approval for the exact sanitized update.
