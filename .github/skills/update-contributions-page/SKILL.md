---
name: update-contributions-page
description: Dispatch the dedicated page updater after meaningful research progress, corrections, pauses or workflow changes.
---

# Update the contributions page

1. Read `AGENTS.md`, `README.md` and `contributions.json`. Prepare the exact
   problem ID, actual outcome, public sources, review/checker evidence,
   missing gates and publication mode. Local-only is the default.
2. Read [contributions-page-updater](../../agents/contributions-page-updater.agent.md)
   and dispatch that profile using supported host task tools. Assign one
   editor and a stop after the bounded update. If native discovery is
   unavailable, disclose it; an explicitly labeled general-purpose task
   following the profile is a coordinator relay, not native invocation.
3. Read-only specialists return `PAGE_UPDATE_REQUEST` with a safe summary,
   exact ID and public references to their coordinator. Do not expand their
   permissions. Batch related findings; unchanged status needs no update.
4. The updater checks evidence, edits the sanitized ledger, runs
   `python -B build.py` and `python -B -m unittest discover -s tests -v`,
   and inspects the complete diff for privacy and accuracy. Changed visuals
   require `diagram-design` checks and browser review.
5. Publish only with explicit approval for this exact sanitized update.
   Otherwise return verified local changes. Verify the new GitHub Pages
   content before claiming publication. Do not force-push.

Do not publish private handoffs, raw logs, personal information, credentials
or local paths. Author-reported research is not formal acceptance. Accepted
status requires separate fidelity, independent reasoning, exact
checker/axiom and public merge evidence.

Example: a helper draft without a successful verdict stays preparing;
a sanity theorem does not make H1 accepted. A pause changes the workstream
status and explains the gap without erasing usable partial findings.

The updater follows this procedure directly and never dispatches itself.
This skill does not install a scheduler or guarantee host discovery.
