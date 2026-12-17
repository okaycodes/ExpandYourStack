# 01: Generate and save local practice for the demo path

**What to build:** Create a useful local exercise for the Active step from Dashboard or AI Learning Coach, save its ordered tasks and return to the saved exercise after reload or restart.

**Blocked by:** None (can start immediately; Step 6 parent identities are implemented).

**Status:** closed

**User stories:** 1–4, 7–15, 26, 31, 33–34, 39–45

**Catalog coverage (9 skills):** Python, API, REST API, FastAPI, SQL, SQLite, Docker, QA, Automation Testing.

- [x] Add explicit practice generation from both existing coach surfaces. Resolve the Active goal and Active step on the server, regardless of graph/history selection. Empty and all-complete goals must not create an exercise or invoke a provider.
- [x] Add agent-owned challenge/task models and an Alembic migration. Challenges reference saved step identities with cascading foreign keys. Tasks reference their challenge and have unique ordered positions. Preserve existing goals, requirements, paths, steps and profile data on upgrade.
- [x] Expose the required saved-step lookup/context through learning_paths's public interface, including retained step identity. Keep existing goal-suggestion imports independent of practice orchestration; do not introduce circular imports through progress or gap analysis.
- [x] Author and review a local exercise for each of the nine listed skills, using a separate agent-owned catalog keyed by catalog skill ID. Each exercise includes a title, contextual introduction, three to five ordered instructions, expected outcome and positive estimated duration in minutes. Omit difficulty and separate task completion.
- [x] Save each requested challenge and all its tasks atomically and label the displayed result Local challenge. Copy local content into saved records so catalog edits cannot rewrite saved exercises. Repeated generation adds records rather than replacing them.
- [x] Display the latest saved result from Dashboard and Coach and preserve it across reload/restart. Full history browsing belongs to ticket 03; retain all records from day one.
- [x] Capture the originating goal and step when generation starts. Save against that identity, never an unrelated current or replacement record. Do not hold write locks during future provider calls; ticket 02 exercises the slow-provider cases.
- [x] On task insertion or commit failure, roll back the whole new exercise, preserve existing history and show recoverable normal/HTMX feedback. Do not report an unsaved exercise as successful.
- [x] Verify actual cascading deletion with populated challenges/tasks, including exercises on retained excluded steps. Preserve unrelated goals and held skills; no new goal-deletion action or challenge-progress model is needed.
- [x] Support ordinary forms/redirects and feature-owned HTMX responses, immediate pending feedback, duplicate-click prevention and usable retries. Pending labels are hidden when idle. Preserve existing path/graph skill-completion behavior.
- [x] Follow established feature ownership: agent owns practice content, provider contracts, persistence and presentation; learning_paths owns identities; progress owns recommendation/completion rules. Keep providers in dependencies, types in schemas and error responses in owning features. Main only binds public functions.
- [x] Follow red → green at the confirmed HTTP/HTMX seam with isolated SQLite; use the agreed migration/schema seam for relationships, ordering, atomic rollback and cascades. Run app type checks regularly, affected tests and a final full suite. No new dependencies, live provider requirement or agent-run browser walkthrough.
- [x] Document this as initial demo-skill coverage. For skills outside the implemented batches, fail recoverably without inventing generic content or claiming complete coverage. Each later batch becomes independently usable through this same flow; complete Step 7 requires all four batches.


## Completion notes

Implemented and reviewed for the nine demo skills only. Final Specification and Standards review: zero remaining findings after removing the unused saved-step ID lookup. Parent specification and the rest of Step 7 remain open; AI generation and slow-provider scenarios belong to ticket 02.

Verification: 39 affected tests pass after the final cleanup. Full suite: 186 passed, 3 existing Goals failures (duplicate goal text in creation/list assertions and the inactive-delete control assertion). App Pyright reports zero errors with the project virtualenv; djlint and diff whitespace checks pass. Migration/schema tests cover preservation, atomic saves, ordered tasks, cascades and rejection of replacement records after ID reuse. Local content coverage is nine skills, not the complete catalog.

TDD limitation: the ID-reuse regression was observed failing before its fix and passing afterward; this does not establish that every earlier ticket test was individually observed red before implementation. Manual UI verification remains pending with the owner; no agent browser walkthrough or live practice-provider verification was performed.
