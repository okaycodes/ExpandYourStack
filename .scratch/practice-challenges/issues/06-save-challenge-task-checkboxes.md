# 06: Save challenge task checkboxes

**What to build:** Check and uncheck tasks in current and historical Coach exercises, retain each challenge's state across navigation and restart, and preserve earlier work when generating another exercise.

**Blocked by:** 01 — Generate and save local practice for the demo path; 03 — Browse challenge history by goal and step (both complete).

**Status:** ready-for-agent

**User stories:** 8, 12–15, 18–24, 33, 45, 50–56, 64–65

**Decisions:** D21, D22

**Delivery instructions:** Implement without TDD or red → green testing. Do not inspect the Git tree before implementation. Verify the completed change afterward at the confirmed public HTTP/HTMX and migration/schema seams, using isolated SQLite and fake providers. Manual browser verification remains with the owner.

- [ ] Render ordered, labelled task checkboxes in Coach for AI and local challenges. Track done/not-done independently for each saved task and preserve task order, instructions and challenge content.
- [ ] Persist checks through explicit state-changing actions and preserve them across normal/HTMX navigation, refresh, direct selected-history loads and restart. Page/history reads do not save checks or invoke the provider.
- [ ] Add a forward Alembic migration that initializes all existing tasks as unchecked. Preserve populated challenges, task IDs/order/content, fallback metadata, parent identities, cascades, held skills and requirements. Do not rewrite applied migrations.
- [ ] Make newly generated AI/local challenges start unchecked, including repeated local exercises. Regeneration retains all previous challenges and their saved checks without copying completion into the new exercise.
- [ ] Support check/uncheck through ticket 03's existing history UI, including older challenges and completed/excluded steps. Requirement reintroduction reuses the retained task state.
- [ ] Checkbox changes must not add/remove held skills, alter goal requirements, change path completion or activate goals. Completing a skill elsewhere does not reset checks; later held-skill removal does not reset checks or automatically re-complete the skill.
- [ ] Validate learner ownership and the task/challenge/step relationship on the server. Reject invalid, unknown, unrelated and deleted references without changing another task or recreating history; preserve existing identity-reuse safeguards.
- [ ] Tie successful feedback to committed state. On failed saves, preserve previous persisted checks, show a recoverable error and permit retry. An unsaved checkbox change must never qualify a skill for completion.
- [ ] Keep task state and interaction Agent-owned with contracts in schemas, feature dependencies, thin routes and feature-owned responses. Read parent context through owning public services, without private cross-feature ORM/repository access or new dependencies.
- [ ] Verify independent challenge states, ordinary/HTMX check/uncheck, migration preservation, restart, historical edits, goal switches, deleted references and rollback after implementation. Confirm no provider request or held-skill change from task actions.
- [ ] Keep Dashboard free of checkboxes when ticket 05 is present. Do not implement skill completion or a separate challenge-progress model here; ticket 07 owns the explicit Coach completion action.

## Comments

Publishes the previously proposed ticket 09 as ticket 06. Ticket 03 has already delivered history without checkboxes and remains closed; this ticket adds editable task state to that existing history. Ticket 05 is not a blocker.
