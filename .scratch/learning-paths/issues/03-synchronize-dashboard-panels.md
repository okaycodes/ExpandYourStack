# 03: Synchronize dashboard panels after learner actions

**What to build:** Keep the learner profile, requirement graph, and learning path panels in sync after edits and completion without reloading the whole dashboard.

**Blocked by:** 02 — Show the ordered learning path and progress states.

**Status:** ready-for-agent

- [ ] After profile edits, refresh every affected panel using fragments rendered by the feature that owns each panel.
- [ ] After goal-requirement edits, refresh the requirement graph and learning path panels from their owning features.
- [ ] After requirement completion, refresh the profile, requirement graph, and learning path panels as needed.
- [ ] The action-owning feature returns its own fragment and emits an HTMX event that lets affected sibling panels refetch from their own routes.
- [ ] HTMX actions update the dashboard without a full-page reload.
- [ ] Regular non-HTMX form submissions retain normal redirect behavior.
- [ ] Verify rendered fragments, update events, sibling-panel refresh behavior, and redirects through FastAPI `TestClient` with isolated SQLite.
