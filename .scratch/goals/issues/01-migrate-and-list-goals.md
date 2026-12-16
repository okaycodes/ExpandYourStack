# 01: Migrate the existing goal and show Goals

**What to build:** Preserve the learner's existing objective as a saved goal, select it as the Active goal and show it in a new Goals destination while the existing workspace continues to work.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

**User stories:** 1–4, 24–25, 39–41

- [ ] Introduce learner-owned goal records and the profile's Active goal foreign key. Enforce ownership of the active selection. Move direct requirement ownership from learner identity to goal identity through gap analysis's public interface.
- [ ] Migrate the existing goal description, direct requirements and active selection without changing learner identity, held skills, proficiency or experience. Preserve intentionally empty requirements and manual edits.
- [ ] Keep fresh-demo initialization deterministic and avoid duplicate goals or requirement resets on restart. Persist an initialized empty set distinctly from an uninitialized goal.
- [ ] Add an addressable Goals sidebar destination using the shared shell, with a saved-goal list and clear Active goal indicator. Support full-page and HTMX navigation, ordinary links and existing responsive and accessibility conventions.
- [ ] Adapt current goal reads and requirement actions across Dashboard, profile, graph, path and coach through public services. Retain working existing goal/profile actions during this slice; ticket 02 changes different-text saves to create new goals. Do not strand existing callers during migration.
- [ ] Keep goals responsible for goal records and lifecycle, skill_profile for learner skills and active selection, and gap_analysis for goal-scoped requirements. Avoid circular feature dependencies and private repository access.
- [ ] Use the confirmed TestClient/isolated SQLite seam for visible behavior and restart checks. Upgrade a previous-schema database with edited skills and requirements, and verify preserved behavior through the app. Cover intentional emptiness and fresh setup.
- [ ] Follow red → green for each behavior. Run relevant regression tests; do not add dependencies or claim manual browser checks. Path and step identity migration belongs to ticket 04.

