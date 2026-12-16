# 05: Manage goal requirements in Skill Gap Analysis

**What to build:** Open Skill Gap Analysis from the dashboard or sidebar to search the catalog, edit direct goal skills and complete missing requirements.

**Blocked by:** 01 — Navigate between Dashboard and My Profile

**Status:** ready-for-human

**User stories:** 2, 3, 4, 20, 21, 22, 23, 25, 27, 29, 30

- [x] Provide a dedicated Skill Gap Analysis destination with direct and HTMX navigation, plus an expand link from the dashboard requirement overview. Keep existing controls usable before the interactive graph arrives.
- [x] Search the full catalog, distinguish already selected goal skills, and allow direct goal skill additions and removals. Show held or missing status and distinguish direct requirements from derived prerequisites.
- [x] Keep requirement edits in gap analysis and prerequisite closure in the skill catalog. Removing SQL as a direct skill while SQLite and PostgreSQL remain keeps SQL as a single derived prerequisite. Excluding a requirement preserves any held profile entry. Re-adding it restores completed status.
- [x] Retain out-of-order completion through the existing progress action. Use owner-rendered fragments and events to update affected panels and regular redirects for ordinary forms. Later visits show the saved path and profile state.
- [x] Show clear loading, no results, empty requirements, success and recoverable error states. Keep search available when the final direct skill is removed.
- [x] Test search, shared prerequisites, editing, completion, redirects and persistence across restart with TestClient and isolated SQLite. Check expand, search, edits and feedback in a desktop and narrow browser.

## Comments

2026-12-16 — Implemented the expanded view at `/skill-gap-analysis`. All 122 tests passed, including TestClient coverage of search, shared prerequisites, requirement edits, completion, redirects and persistence across restart. Pyright and djLint passed. Chrome execution was tested manually
