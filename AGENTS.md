# Contributions site maintenance

This repository contains only a sanitized public research notebook.
Read `README.md`, `contributions.json`, `build.py` and the relevant generated
page before editing. Do not copy private handoffs or raw session output.

Use the [.github update skill](.github/skills/update-contributions-page/SKILL.md)
and its [dedicated updater](.github/agents/contributions-page-updater.agent.md)
after meaningful
progress or corrections. Read-only agents relay `PAGE_UPDATE_REQUEST` to
their coordinator. New profile discovery requires host support; instructions
are not a scheduler or evidence that the role ran.

Keep counts and per-problem content in the ledger; run `python -B build.py`
and `python -B -m unittest discover -s tests -v`, plus
`node --test tests\site.test.cjs`. For changed visuals, run the Diagram Design
self-check and geometry checker and review desktop and mobile rendering in a
browser. Inspect the complete diff for privacy and exact-target accuracy.
Update directly related workflow documentation when maintenance behavior
changes.

`diagrams.py` generates four static visuals; `build.py` embeds their SVG
inline. Retain the existing standalone `docs/diagrams/workflow.html`. The
High-Level diagram adapts the research workflow, not an actual cluster; the
ledger-derived kanban's WIP cap is proposed, not observed. The clique
procedure reports a local helper check, not an H1 proof. The agent-roles Venn
is conceptual, not a measure of workload or review counts.

Local browser JavaScript is intentional progressive enhancement: search words
and state match together, URL filters can be restored and shared, board and
list views can be selected, and native source details have a bulk toggle.
Keep main content accessible without JavaScript, and do not hide source or
verification qualifiers behind these controls.

Every contribution requires a category from `build.py`'s `CATEGORIES`
(`source-review`, `formal-checking`, `conditional-results`,
`obstruction-analysis`, `literature-review`, or `research-correction`).
Categories describe contribution type, never acceptance. Problem cards
aggregate categories; their dropdown filters cards with search and state.
Individual problem pages tag and filter contributions with search while
leaving the separate checker and bibliography sections visible. Category
filter state is shareable by URL, and without JavaScript all tags and content
remain visible.

The public site is manually updated. Publishing future changes needs
explicit owner approval for the exact sanitized update. Never claim accepted
proofs without separate fidelity, reasoning, checker/axiom and merge evidence.
The updater does not dispatch itself. Do not modify the upstream mathematics
worktree or use force pushes.
