# 07b: Redesign My Profile around individual skills

**What to build:** Review all held skills and summary metrics in My Profile, then add, edit or remove one skill without changing the learning goal or unrelated entries.

**Blocked by:** 01 — Navigate between Dashboard and My Profile, 03 — Edit the goal safely

**Status:** ready-for-human

**User stories:** 13, 25, 29–35

- [x] Follow the approved My Skill Profile design. Show four summary cards and a Your Skills table in ascending catalog ID order. Include Skill, Proficiency Level, Years of Experience and Actions. Use coloured badges and accessible edit and remove buttons. Omit individual skill icons, per-skill progress, table search, sorting controls and bulk Save profile.
- [x] Calculate Total skills, Intermediate+, Basic level and Avg. experience across every held skill. Include Advanced and Expert in Intermediate+ and zero years in the one-decimal average. For an empty profile, show three zeros, an em dash and a prompt to add a skill.
- [x] Keep goal editing exclusively on Dashboard, superseding ticket 01’s inline editor. Keep ownership in skill profile. Preserve the existing bulk profile API for compatibility. Individual changes leave the goal, manual requirements and other entries untouched and never request suggestions.
- [x] Add Skill opens a searchable catalog picker excluding held skills. Save a catalog entry with its chosen proficiency and years in one action using `POST /profile/skills`. Keep Basic and zero years as defaults.
- [x] Edit opens a prefilled dialog with a read-only skill name. Use `PUT /profile/skills/{skill_id}` to update only that entry. Support all four levels and nonnegative whole years. Reject duplicates, invalid data and edits to missing skills without partial writes.
- [x] Confirm removal by name through `DELETE /profile/skills/{skill_id}`. Use the public gap analysis interface to warn about progress and path changes for both direct and derived requirements. Give unrelated skills a simple confirmation. Removing a held skill leaves its goal requirements intact.
- [x] Use native dialogs with Cancel, Escape, loading, success and retryable errors. Keep invalid drafts for correction. Refresh the summary and table together on HTMX success and emit `profileChanged`. Preserve regular POST fallbacks, redirects and notices.
- [x] Use TestClient with isolated SQLite and a fake provider to verify the spec’s summary examples, individual saves, both removal cases, validation, compatibility, restart persistence and subsequent reads across views.
- [x] Compare the profile reference at desktop and narrow widths. Verify the table, two-column mobile summary, stacked rows without horizontal scrolling, keyboard dismissal, search inside Add Skill, validation retry and both submission modes.

**2026-12-16 verification** — 143 tests passed, including ordinary POST validation followed by HTMX retry for add and edit. Pyright, profile template formatting and lint, JavaScript syntax and working tree diff checks passed. Owner browser walkthrough pending.
