# 08: Verify the complete dashboard journey

**What to build:** Use all five views as one workspace and resolve cross-view inconsistencies found during the complete Step 5 acceptance walkthrough.

**Blocked by:** 03 — Edit the goal safely, 04 — Preview and complete learning steps, 06 — Explore the interactive graph, 07 — Show the active step in AI Learning Coach, 07b — Redesign My Profile around individual skills

**Status:** ready-for-agent

**User stories:** 1–35

- [ ] Run the full automated suite and retain regression coverage for earlier capabilities. Use TestClient with isolated SQLite and fake provider responses for new cross-view regressions. Test observable behaviour through public interfaces.
- [ ] Compare the desktop dashboard at 1536 × 1024 with the approved reference and exceptions. Check hierarchy, spacing, typography, legibility, light theme, sidebar, goal and metrics, full-width coach and side-by-side path and graph. Omit the avatar, bell and skill descriptions.
- [ ] Visit all five views via HTMX and normal links. Check direct URLs, refresh, Back and Forward. Resolve duplicate shells, stale panels or mismatched addresses. Verify profile edits persist and regular redirects retain notices.
- [ ] Compare My Profile with the approved reference on desktop and mobile. Verify the summary cards, table, Add Skill catalog picker, independent edits and both removal confirmations. Check that cancelling leaves saved data intact and that removing a held prerequisite updates the path, graph, coach and goal progress. Verify that only Dashboard offers Edit goal.
- [ ] Cancel and save a goal change. Verify profile details, validation, fallback and all affected views. Check the fresh demo and the two-completed-step metrics. With REST API active, inspect Docker, complete a pending node, then complete the active path step. Verify the new recommendation across views.
- [ ] Expand the graph, edit a shared prerequisite, remove and re-add a held requirement, and exercise empty and complete paths. Verify preview movement and the absence of stale coach recommendations.
- [ ] Repeat core actions at a narrow viewport. Verify collapsed navigation, readable graph labels, usable modal controls and the order goal, metrics, coach, path, graph. Check loading, success, error and retry behaviour.
- [ ] Fix integration regressions within feature boundaries. Report automated results separately from the browser walkthrough, including any remaining limitations. Keep Step 6 generation outside this acceptance check.
