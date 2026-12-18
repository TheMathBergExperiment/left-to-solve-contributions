# Left to Solve contributions

A static, source-linked notebook for TheMathBergExperiment's mathematics
investigations. GitHub Pages serves `docs/` from `main`.

## Update

Edit the sanitized `contributions.json` ledger, then run:

```powershell
python build.py
python -m unittest discover -s tests -v
```

Commit the ledger and regenerated HTML together. Navigation, counts and
per-problem pages are generated from one record. The CSS and standalone
Diagram Design workflow visual are maintained in `docs/assets/` and
`docs/diagrams/`.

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

The visual uses Diagram Design's static Steps grammar, `doc-inline` size,
light editorial palette and one focal verification stage. This new unbranded
site uses the default palette by assumption; it does not change shared
installed skill settings. System fonts are intentional privacy-preserving
fallbacks, with no third-party font requests. There is no analytics, runtime
JavaScript, package installation or frontend build dependency.

## On-demand page maintenance

The enclosing workspace has a `contributions-page-updater` agent and an
`update-contributions-page` skill. General instructions and all workspace
reviewer profiles route meaningful changes to that role. Read-only reviewers
relay requests through their coordinator; they keep their original permissions.
Portable site-scoped versions are included under `.github/agents/` and
`.github/skills/`, with routing in `.github/copilot-instructions.md` and `AGENTS.md`.
The updater tests a sanitized local update and publishes only with explicit
approval for that exact update. This is instruction-driven, not a scheduled
background service. A new host session may be needed to discover new profiles.
