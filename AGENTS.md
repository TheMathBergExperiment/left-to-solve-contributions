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
and `python -B -m unittest discover -s tests -v`. Inspect the complete diff
for privacy and exact-target accuracy. Update directly related workflow
documentation when maintenance behavior changes.

The public site is manually updated. Publishing future changes needs
explicit owner approval for the exact sanitized update. Never claim accepted
proofs without separate fidelity, reasoning, checker/axiom and merge evidence.
Do not modify the upstream mathematics worktree or use force pushes.
