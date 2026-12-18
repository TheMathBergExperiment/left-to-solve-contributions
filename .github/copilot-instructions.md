For this contributions site, follow `AGENTS.md` and the
[update-contributions-page skill](skills/update-contributions-page/SKILL.md).
Route meaningful progress, corrections, pauses and workflow changes to the
[dedicated updater](agents/contributions-page-updater.agent.md).
Read-only reviewers relay `PAGE_UPDATE_REQUEST` through their coordinator.
Do not publish private records, upgrade status without evidence or expand
reviewer permissions. Future publication needs approval for its exact
sanitized content. The updater does not dispatch itself.
