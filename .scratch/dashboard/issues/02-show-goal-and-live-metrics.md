# 02: Show the goal and live metrics

**What to build:** See the current goal, overall progress bar and three live metrics together on the dashboard, including before the new navigation lands.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

**User stories:** 5, 6, 7, 8, 25, 27, 28, 29, 30

- [ ] Show Current skills as the distinct profile skill count and Skills to learn as the unheld goal requirement count. Include derived prerequisites once. Skills outside the goal only affect Current skills.
- [ ] Show held requirements over all requirements as a count, bar and percentage rounded to the nearest whole percent. Use the same totals as the path. Show 0% and a skill search prompt for no requirements, and 100% for a nonempty fully held path.
- [ ] Derive values through existing profile, gap analysis and progress interfaces. Keep calculations in Python services and store no additional progress state.
- [ ] Refresh affected values after profile, goal, requirement and completion actions through HTMX events and feature-owned responses. Show loading and failure feedback without reporting unsaved changes as successful. Normal reloads show saved values.
- [ ] Use TestClient and isolated SQLite to verify the fresh demo shows 3 current skills, 9 to learn and 0 of 9 complete. After completing Python and API expect 5 current skills, 7 to learn and 2 of 9 complete (22%). Check empty, complete and requirement-edit cases.
- [ ] Check live updates in a browser. Group the goal and metrics across the top on desktop and stack the goal before the metrics on small screens.
