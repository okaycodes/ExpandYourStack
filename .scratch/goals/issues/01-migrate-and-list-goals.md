# 01: Migrate the existing goal and show Goals

**What to build:** Preserve the learner's existing objective as a saved goal, select it as the Active goal and show it in a new Goals destination while the existing workspace continues to work.

**Blocked by:** None (can start immediately).

**Status:** closed

**User stories:** 1–4, 24–25, 39–41

- [x] Introduce learner-owned goal records and the profile's Active goal foreign key. Enforce ownership of the active selection. Move direct requirement ownership from learner identity to goal identity through gap analysis's public interface.
- [x] Migrate the existing goal description, direct requirements and active selection without changing learner identity, held skills, proficiency or experience. Preserve intentionally empty requirements and manual edits.
- [x] Keep fresh-demo initialization deterministic and avoid duplicate goals or requirement resets on restart. Persist an initialized empty set distinctly from an uninitialized goal.
- [x] Add an addressable Goals sidebar destination using the shared shell, with a saved-goal list and clear Active goal indicator. Support full-page and HTMX navigation, ordinary links and existing responsive and accessibility conventions.
- [x] Adapt current goal reads and requirement actions across Dashboard, profile, graph, path and coach through public services. Retain working existing goal/profile actions during this slice; ticket 02 changes different-text saves to create new goals. Do not strand existing callers during migration.
- [x] Keep goals responsible for goal records and lifecycle, skill_profile for learner skills and active selection, and gap_analysis for goal-scoped requirements. Avoid circular feature dependencies and private repository access.
- [x] Use the confirmed TestClient/isolated SQLite seam for visible behavior and restart checks. Upgrade a previous-schema database with edited skills and requirements, and verify preserved behavior through the app. Cover intentional emptiness and fresh setup.
- [x] Follow red → green for each behavior. Run relevant regression tests; do not add dependencies or claim manual browser checks. Path and step identity migration belongs to ticket 04.

## Closeout — 2026-12-16

- Implementer verified red → green for the missing full-page/HTMX Goals route, legacy migration lacking `active_goal_id`, and active-goal ownership through a composite foreign key.
- Integration verification on `goals/ticket-01`: `uv run pytest` passed all 147 tests. Changed-template djLint formatting and lint checks passed (zero updates, zero errors); `git diff --check` passed.
- Both independent standards and specification reviews cleared after fixes. Legacy migration coverage now checks preserved proficiency/experience, manual Python requirements for “Learn Docker”, and graph/path/dashboard/coach behavior after upgrade and restart; a temporary Python-to-Docker mutation failed as expected and was restored. The reverse goals/profile service dependency was removed through a `GoalSelection` FastAPI dependency wired in application composition.
