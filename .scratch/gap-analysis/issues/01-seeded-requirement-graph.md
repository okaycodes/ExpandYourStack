# 01: Show the seeded goal requirement graph and gaps

**What to build:** On first setup, give the demo goal its seven agreed direct goal skills and show the resulting requirement graph against the learner profile. The learner can see which exact skills are held and which are missing.

**Blocked by:** None (can start immediately).

**Status:** ready-for-human

- [x] Seed Python, API, REST API, FastAPI, SQL, SQLite, and Docker as the initial direct goal skills without calling the LLM.
- [x] Persist the direct goal skills so they survive reloads and application restarts.
- [x] Include each selected skill's full ancestor chain in the displayed requirement graph; distinguish direct goal skills from derived prerequisites.
- [x] Calculate missing skills by exact profile skill ID. A held child does not imply that its parent is held, and proficiency does not affect held status.
- [x] Render all effective requirements with visible held/missing status in the dashboard.
- [x] Keep graph traversal in the skill catalog and goal-requirement/gap behavior in gap analysis; consume the catalog and profile through their public interfaces.
- [x] Keep learner-profile identity owned by skill profile and expose it through its public interface; gap analysis must not define its own demo learner profile ID.
- [x] Verify the behavior through FastAPI `TestClient` with an isolated SQLite database.
