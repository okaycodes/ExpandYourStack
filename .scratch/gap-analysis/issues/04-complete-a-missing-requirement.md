# 04: Complete any missing graph skill

**What to build:** Let the learner mark any missing skill in the requirement graph complete, in any order. The app adds that exact skill to the learner profile at Basic / 0 years and updates its held status; unheld ancestors remain missing.

**Blocked by:** 01 — Show the seeded goal requirement graph and gaps.

**Status:** ready-for-agent

- [ ] Offer completion for a missing effective requirement, regardless of prerequisite order.
- [ ] Completing a skill adds only that exact catalog skill to the learner profile at Basic proficiency and zero years of experience.
- [ ] Recalculate held/missing state after completion. Completing a child does not implicitly add or hold its ancestors.
- [ ] Removing the completed skill from the learner profile makes it missing again wherever it remains required.
- [ ] Removing a goal skill does not remove that skill from the learner profile; if later re-added, it is held unless removed from the profile.
- [ ] Keep completion interaction in the progress feature and update the profile through its public service interface.
- [ ] Verify out-of-order completion, profile defaults, persistence, and status changes through FastAPI `TestClient` with isolated SQLite.
