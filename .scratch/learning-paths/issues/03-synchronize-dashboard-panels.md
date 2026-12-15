# 03: Synchronize dashboard panels after learner actions

**What to build:** Keep the learner profile, requirement graph, and learning path panels in sync after edits and completion without reloading the whole dashboard.

**Blocked by:** 02 — Show the ordered learning path and progress states.

**Status:** closed

- [x] After profile edits, refresh every affected panel using fragments rendered by the feature that owns each panel.
- [x] After goal-requirement edits, refresh the requirement graph and learning path panels from their owning features.
- [x] After requirement completion, refresh the profile, requirement graph, and learning path panels as needed.
- [x] The action-owning feature returns its own fragment and emits an HTMX event that lets affected sibling panels refetch from their own routes.
- [x] HTMX actions update the dashboard without a full-page reload.
- [x] Regular non-HTMX form submissions retain normal redirect behavior.
- [x] Verify rendered fragments, update events, sibling-panel refresh behavior, and redirects through FastAPI `TestClient` with isolated SQLite.

## Comments

2026-12-15 — Owner accepted Step 4 after the automated suite and Chrome walkthrough passed.
