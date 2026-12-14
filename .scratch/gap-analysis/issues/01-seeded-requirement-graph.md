# 01: Show the seeded goal requirement graph and gaps

**What to build:** On first setup, give the demo goal its seven agreed direct goal skills and show the resulting requirement graph against the learner profile. The learner can see which exact skills are held and which are missing.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] Seed Python, API, REST API, FastAPI, SQL, SQLite, and Docker as the initial direct goal skills without calling the LLM.
- [ ] Persist the direct goal skills so they survive reloads and application restarts.
- [ ] Include each selected skill's full ancestor chain in the displayed requirement graph; distinguish direct goal skills from derived prerequisites.
- [ ] Calculate missing skills by exact profile skill ID. A held child does not imply that its parent is held, and proficiency does not affect held status.
- [ ] Render all effective requirements with visible held/missing status in the dashboard.
- [ ] Keep graph traversal in the skill catalog and goal-requirement/gap behavior in gap analysis; consume the catalog and profile through their public interfaces.
- [ ] Verify the behavior through FastAPI `TestClient` with an isolated SQLite database.
