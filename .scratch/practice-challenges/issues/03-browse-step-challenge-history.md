# 03: Browse challenge history by goal and step

**What to build:** Follow a learning-path step to its saved exercises in AI Learning Coach and revisit earlier practice, including completed and excluded steps, without changing the current learning recommendation.

**Blocked by:** 01 — Generate and save local practice for the demo path.

**Status:** closed

**User stories:** 12–24, 33, 43–45

- [x] Link learning-path steps to their challenge history in AI Learning Coach. Provide direct loading, refresh, ordinary navigation and HTMX navigation without generating exercises or making provider calls.
- [x] Show the Active goal's saved exercise history newest first with a stable tie-breaker, allowing selection and reading of older challenges and all ordered tasks. Distinguish empty history from empty and all-complete learning paths.
- [x] Include completed and excluded steps with saved exercises. Identify excluded steps clearly while keeping them out of current path/graph membership, metrics and recommendation. Reintroduced requirements reuse their step identities and history.
- [x] Switching goals selects that goal's history. Preserve the originating goal/skill context of historical detail, enforce learner ownership through public interfaces and never silently activate a different goal or step during inspection.
- [x] Preserve original saved text, task order, source and duration through profile/experience edits, requirement edits, completion, reload and restart. Future generation continues to target only the current Active step, regardless of selected history.
- [x] Preserve all records on Regenerate. Use the same history behavior for local and AI sources without depending on ticket 02; local exercises are sufficient to implement and verify this slice.
- [x] Keep history lookup and presentation with agent, and obtain retained path/step and goal context through owning public services. Do not import another feature's private repository or models for lookup behavior.
- [x] Reject unknown/invalid/unowned historical references with clear recoverable responses and no mutations. Deleting a goal must leave no reachable orphan history, while unrelated goals' exercises remain available.
- [x] Test public links, submitted generation actions, selected results, normal/HTMX responses and later reads with isolated SQLite. Cover multiple challenges per step, stable ordering, completed/excluded/reintroduced steps, goal switching and restart. Use the agreed schema seam only for identity/cascade relationships not visible through the interface.
- [x] Keep tasks as ordered instructions; omit difficulty, checkboxes, separate progress, solutions and bookmarks. Follow existing responsive/keyboard and pending/error conventions. Run app type checks, focused tests and the final suite; manual browser verification remains with the owner.


## Completion notes

Implemented retained goal/step history and selected challenge detail through agent-owned reads and owning public services. Coach defaults to the current Active step's saved practice; historical inspection preserves the active recommendation and generation target. Tasks remain ordered instructions. D21 checkbox persistence, Coach skill completion and Dashboard redesign remain pending follow-up work.

Verification: agent/progress focused tests passed (59); the final full suite passed 223 tests with three known Goals baseline failures (unchanged-save/fresh-list text counts and active-goal delete markup). App Pyright reported zero errors and warnings; relevant template djlint and `git diff --check` passed. Final Specification and Standards rereviews reported zero remaining findings. Owner manual UI verification remains pending; no agent-run browser walkthrough or live provider demonstration was performed.
