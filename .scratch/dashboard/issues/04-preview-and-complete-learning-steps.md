# 04: Preview and complete learning steps

**What to build:** Follow the next recommendation from the dashboard, open the complete Learning Path and record any missing step from either view.

**Blocked by:** 01 — Navigate between Dashboard and My Profile

**Status:** ready-for-agent

**User stories:** 2, 3, 4, 14, 15, 16, 23, 24, 25, 27, 28, 29, 30

- [ ] Add Learning Path to the shared navigation and link View full learning path from the preview. Support direct entry, ordinary links and HTMX navigation. Show every requirement once in a flat ordered list on the full view.
- [ ] Keep prerequisite-first ordering and accepted phase priorities in learning paths. Progress marks held steps completed, the first unheld step active and later unheld steps pending. Omit skill descriptions.
- [ ] Show at most five consecutive steps in the preview, including the active step and up to two preceding completed steps where possible. Keep the active step visible near the end. Show consistent completion totals.
- [ ] Reuse the progress action for any missing step on either surface. Add the exact skill at Basic proficiency and zero years, allow out-of-order completion and preserve edited held entries on repeated requests.
- [ ] Show loading, success and recoverable errors. Refresh affected visible panels using owner-rendered fragments and events. Retain regular redirects. Offer skill search when empty and an all-complete message when fully held. Neither state shows an active step.
- [ ] Use TestClient and isolated SQLite to verify both views, out-of-order and repeated completion, profile removal, moving preview boundaries, terminal states and persistence after restart.
- [ ] Check both completion surfaces, the full-path link, history and legibility in a browser. Place the preview on the left on desktop and above the graph on narrow screens.
