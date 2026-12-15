# 02: Search and edit goal skills

**What to build:** Let the learner search the full skill catalog and add or remove direct goal skills. The requirement graph and missing-skill state update immediately, while prerequisite ancestors remain required as long as a selected goal skill depends on them.

**Blocked by:** 01 — Show the seeded goal requirement graph and gaps.

**Status:** ready-for-human

- [x] Search and display matching skills from the full supplied catalog.
- [x] Add a selected catalog skill as a direct goal skill and refresh the requirement graph and held/missing state.
- [x] Remove a direct goal skill and refresh the graph; keep any ancestor that is still required by another selected goal skill.
- [x] Persist direct-skill additions and removals across reloads and application restarts.
- [x] Editing goal requirements does not add or remove skills in the learner profile.
- [x] Keep goal-requirement and gap behavior in gap analysis; use the skill catalog's public search/graph interface and the profile's public interface.
- [x] Verify catalog search, add/remove behavior, persistence, and recalculation through FastAPI `TestClient` with isolated SQLite.
