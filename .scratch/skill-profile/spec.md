# Skill graph catalog and learner profile

**Status:** ready-for-agent

## Problem Statement

The application currently shows only an empty dashboard. A learner cannot record the skills they have, their proficiency and experience, or the goal they want to reach. The supplied skill graph is also not loaded, so profile skills cannot be tied to the project’s catalog or its prerequisite relationships.

## Solution

Load and validate the supplied skill graph as the catalog of available skills. Persist one editable learner profile containing a free-text goal and graph-backed skills. Each profile skill records a proficiency level and a nonnegative whole number of years of experience.

On first initialization, create the agreed task-tracker API demo profile. Seed only when no learner profile exists, and preserve all learner edits on later application starts. Keep graph prerequisites explicit: each parent is a prerequisite of its child, the full ancestor chain is available from the graph, and recording a child skill does not implicitly record or satisfy its parent.

## User Stories

1. As the demo learner, I want to see my goal and current skills when I open the dashboard, so that the application starts with a useful profile rather than an empty shell.
2. As the demo learner, I want the initial goal to describe building a task-tracker REST API with Python and FastAPI, so that the profile matches the agreed walkthrough.
3. As the demo learner, I want to see JavaScript at Intermediate / 2 years, TypeScript at Basic / 0 years, and React.js at Basic / 0 years in the initial profile, so that the starting point is clear and editable.
4. As the learner, I want to see each profile skill’s name, proficiency level, and years of experience, so that I can review my current capabilities.
5. As the learner, I want to add a skill from the supplied skill catalog, so that my profile uses recognized graph skills.
6. As the learner, I want to remove a skill from my profile, so that it no longer describes my current capabilities.
7. As the learner, I want to change a profile skill’s proficiency level, so that the profile reflects my current ability.
8. As the learner, I want proficiency levels to be Basic, Intermediate, Advanced, or Expert, so that my self-assessment uses the agreed scale.
9. As the learner, I want to record a nonnegative whole number of years for each skill, so that my experience is represented consistently.
10. As the learner, I want to edit my goal as free text, so that I can describe a role, project, or stack I want to reach.
11. As the learner, I want my profile changes to remain after I reload the dashboard, so that I do not have to re-enter them during a session.
12. As the learner, I want my profile changes to remain after the application restarts, so that my saved profile is durable.
13. As the learner, I want the initial profile to be created only when no learner profile exists, so that application restarts do not overwrite my edits.
14. As the learner, I want profile skills to reference entries in the supplied skill catalog, so that profile data stays consistent with graph-backed features.
15. As a feature developer, I want the loaded graph to expose skill IDs, names, and parent relationships, so that other features can use the same catalog.
16. As a feature developer, I want the graph to expose the full ancestor chain for a skill, so that gap analysis and learning paths can derive prerequisites deterministically.
17. As the learner, I want a child skill such as TypeScript or Tailwind to remain distinct from its parent skill, so that the profile does not claim parent proficiency that I have not explicitly recorded.
18. As a developer, I want malformed graph data to be rejected during graph loading, so that duplicate IDs, missing parent references, or cycles are not silently treated as valid prerequisites.
19. As the project owner, I want the app to keep one local demo learner without authentication or multiple accounts, so that the implementation stays within the hackathon scope.

## Implementation Decisions

- Keep the application in the existing Python, FastAPI, Jinja, HTMX, SQLite, and SQLAlchemy stack.
- Put graph loading and graph traversal in the shared domain graph component. Keep the supplied JSON catalog as the taxonomy source; do not copy catalog entries into learner-owned records.
- Treat each parent-child graph edge as a prerequisite relationship. Expose the transitive ancestor chain for a skill. Profile records are explicit: a child skill does not imply that any parent skill is present or mastered.
- Keep the learner profile in the `skill_profile` feature. It owns the learner’s free-text goal and profile skills, with level and whole years of experience. Goal requirements and completed learning steps belong to their respective features and are not part of this spec.
- Use the agreed levels Basic, Intermediate, Advanced, and Expert. Experience is a nonnegative integer number of years.
- Seed the one demo learner only if no profile exists: the task-tracker REST API goal, JavaScript at Intermediate / 2 years, TypeScript at Basic / 0 years, and React.js at Basic / 0 years. Never reseed over an existing profile.
- Persist learner data in SQLite using SQLAlchemy 2.x and Alembic migrations. Shared database infrastructure owns the declarative base, session factory, and session lifecycle; the profile feature owns its persistence operations and models.
- Render the profile in the existing server-rendered dashboard. `GET /` displays the profile and `POST /profile` saves goal and skill edits; return rendered content suitable for the current browser interaction pattern.
- Reject profile skills that are not in the graph and values outside the agreed proficiency and experience formats; invalid updates must not replace the saved profile.
- Validate the graph’s IDs and parent references and reject cyclic relationships rather than silently dropping or rewriting edges.

## Testing Decisions

- Use FastAPI’s HTTP interface through `TestClient` with an isolated SQLite database as the primary public seam for the learner experience. Assert rendered profile data and externally visible update responses, not template names or ORM details.
- Through that seam, cover initial seeding, adding/removing skills, editing the goal, level, and years, input validation, reload behavior, and persistence when a new app instance opens the same test database.
- Test graph behavior through the graph component’s public interface because prerequisite relationships are not yet displayed in the Step 2 profile UI. Cover catalog lookup, parent links, full ancestor chains, and rejection of invalid graph structures.
- Use representative graph relationships such as TypeScript with parent JavaScript and Next.js with parent Node.js and ancestor JavaScript. A child profile skill must not satisfy a parent prerequisite.
- Keep tests independent of the developer’s local database and any live OpenAI call. Use the existing FastAPI `TestClient` test pattern as prior art.
- Verify the schema can be created from an empty database through the migration path and that the initial seed is idempotent.

## Out of Scope

- Account creation, authentication, multiple learners, or remote hosting.
- Goal requirement editing, gap calculation and display, skill search, learning-path ordering, or progress completion.
- OpenAI coaching or other LLM behavior.
- Inferring parent proficiency from a child skill, or calculating proficiency from years of experience.
- Changes to the supplied taxonomy or manual prerequisite overrides.
- The deferred Kotlin Android client.

## Further Notes

- The next features consume the graph’s prerequisite relationships. Gap analysis must include the full ancestor chain and compare each prerequisite with skills explicitly present in the learner profile.
- The local Markdown tracker assigns the `ready-for-agent` status to this spec. Ticket breakdown and implementation remain separate workflow steps.
