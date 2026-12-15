# 06: Explore the interactive graph

**What to build:** Explore prerequisite relationships on Dashboard and Skill Gap Analysis, inspect any requirement and record completion without changing the recommendation merely by selecting a skill.

**Blocked by:** 05 — Manage goal requirements in Skill Gap Analysis

**Status:** ready-for-agent

**User stories:** 17, 18, 19, 20, 22, 23, 24, 25, 27, 28, 29, 30

- [ ] Render each effective requirement once, including standalone skills. Draw only catalog parent-to-child edges. For the demo show Python → FastAPI, API → REST API, SQL → SQLite and QA → Automation Testing. Docker stands alone.
- [ ] Show held status and direct or derived role independently. Default selection to the active step when present. Selecting a node reveals its name, status, role and prerequisite relationships. Omit descriptions.
- [ ] Keep selection temporary. Inspecting Docker while REST API is active leaves the profile, requirements, path and recommendation unchanged. No active step is invented for empty or complete paths.
- [ ] Allow completion of any missing node from either graph via the existing progress action. Preserve Basic and zero-year defaults, repeated completion safety and out-of-order completion. Refresh all affected visible panels and keep the expanded view’s search and edits available.
- [ ] Use gap analysis and catalog interfaces for relationships and progress for the active step. Keep presentation with the owning feature. No new dependency, stored selection or inferred relationships. Show feedback for loading, success, empty and error states.
- [ ] Use TestClient and isolated SQLite to verify rendered relationships, shared ancestors, selection effects, completion and subsequent reads without asserting graph coordinates.
- [ ] Check selection, completion, expansion and editing in a browser. Keep labels readable on desktop and narrow screens, including a branching graph. Show the dashboard graph to the right of the path on desktop and below it on mobile.
