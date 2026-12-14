# 01: Show the seeded learner profile from the skill graph

**What to build:** When the learner opens the dashboard for the first time, they see the agreed task-tracker API goal and demo profile populated from the supplied skill graph. The application can look up skills and their prerequisite ancestry, and it preserves the profile after the initial seed.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] Load skill IDs, names, and parent relationships from the supplied catalog and expose lookup and full ancestor-chain behavior through the graph component.
- [ ] Reject invalid graph data, including duplicate skill IDs, missing parent references, and cyclic parent relationships.
- [ ] Persist one learner goal and graph-backed profile skills using the agreed SQLite, SQLAlchemy, and Alembic architecture.
- [ ] On an empty database, seed the task-tracker REST API goal and JavaScript at Intermediate / 2 years, TypeScript at Basic / 0 years, and React.js at Basic / 0 years.
- [ ] Seed only when no learner profile exists; reopening the application does not replace an existing profile.
- [ ] Render the goal and each profile skill’s name, proficiency, and experience on the dashboard.
- [ ] Verify graph behavior through its public interface and profile rendering through FastAPI `TestClient` with an isolated database.
- [ ] Verify database initialization and seeding from an empty database through the migration path.
