# 02: Create a goal without losing previous goals

**What to build:** Create a new goal from Goals or the Dashboard editor, initialize its requirements and make it active while retaining earlier goals and the learner's skills.

**Blocked by:** 01 — Migrate the existing goal and show Goals.

**Status:** ready-for-agent

**User stories:** 5–18, 23–25, 31, 40–41

- [ ] Provide Add goal from Goals and preserve the Dashboard goal-editing entry point. Explain that saving different goal text creates and activates a new goal while retaining the previous one.
- [ ] Reuse existing goal validation and changed-text semantics. Preserve the current goal, requirement choices and identity on unchanged saves, without provider calls. Cancel and Escape discard unsaved input.
- [ ] Initialize new requirements through the public agent suggestion interface and existing strict catalog validation. Reject malformed output and unknown IDs as a whole; use exact-demo fallback or catalog-name matching as applicable.
- [ ] When no suggestion or fallback matches, save an initialized empty requirement set, show a notice and offer existing skill search/editing. Never copy the previous goal's requirements into the new goal.
- [ ] Activate the newly created goal and update affected workspace views. Preserve previous goals and requirements, as well as all held skills, proficiency and years of experience.
- [ ] Make persistence consistent across goal creation, requirement initialization and active selection. Failure must leave the old active selection and saved goals intact, with recoverable feedback and drafts available for retry.
- [ ] Expose stable public goal interfaces for learning_paths to attach its identities in ticket 04. When that ticket is present, every newly created goal also gets its path and effective steps before creation is reported successful; ticket 02 need not implement path tables itself.
- [ ] Support HTMX feedback and regular form redirects. Individual skill edits must remain independent of goal creation and suggestion calls.
- [ ] Test public HTTP/HTMX behavior with isolated SQLite and fake providers: success, malformed/unknown output, provider failure, unavailable credentials, demo fallback, name matching, no matches, invalid drafts, cancel and unchanged saves. Verify persistence after restart and preservation of earlier goals and profile details.
- [ ] Follow red → green and run relevant regressions. Keep orchestration in services, provider behavior in agent and requirement persistence in gap_analysis. No live provider or agent-run browser walkthrough is required.

