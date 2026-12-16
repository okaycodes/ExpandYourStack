# 06: Explore the interactive graph

**What to build:** Explore prerequisite relationships on Dashboard and Skill Gap Analysis, inspect any requirement and record completion without changing the recommendation merely by selecting a skill.

**Blocked by:** 05 — Manage goal requirements in Skill Gap Analysis

**Status:** closed

**User stories:** 17, 18, 19, 20, 22, 23, 24, 25, 27, 28, 29, 30

- [x] Render each effective requirement once, including standalone skills. Draw only catalog parent-to-child edges. For the demo show Python → FastAPI, API → REST API, SQL → SQLite and QA → Automation Testing. Docker stands alone.
- [x] Show held status and direct or derived role independently. Default selection to the active step when present. Selecting a node reveals its name, status, role and prerequisite relationships. Omit descriptions.
- [x] Keep selection temporary. Inspecting Docker while REST API is active leaves the profile, requirements, path and recommendation unchanged. No active step is invented for empty or complete paths.
- [x] Allow completion of any missing node from either graph via the existing progress action. Preserve Basic and zero-year defaults, repeated completion safety and out-of-order completion. Refresh all affected visible panels and keep the expanded view’s search and edits available.
- [x] Use gap analysis and catalog interfaces for relationships and progress for the active step. Keep presentation with the owning feature. No new dependency, stored selection or inferred relationships. Show feedback for loading, success, empty and error states.
- [x] Use TestClient and isolated SQLite to verify rendered relationships, shared ancestors, selection effects, completion and subsequent reads without asserting graph coordinates.
- [x] Check selection, completion, expansion and editing in a browser. Keep labels readable on desktop and narrow screens, including a branching graph. Show the dashboard graph to the right of the path on desktop and below it on mobile.

## Comments

2026-12-16 — Implemented the interactive graph on Dashboard and Skill Gap Analysis. All 130 tests passed, including eight graph cases. Pyright and djLint passed. Chrome at 1536 × 1024 and 390 × 844 verified layout, selection without changing the active step, completion from both graphs, expansion, retained search, and editing a shared SQL prerequisite with SQLite and PostgreSQL. The walkthrough used isolated SQLite and a fake provider.
