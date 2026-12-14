# Separate learner profile actions

**Status:** ready-for-human

## Problem Statement

The learner profile editor currently uses one endpoint for saving the goal and skills, adding a skill, and removing a skill. The handler branches on button flags, while IDs, proficiency levels, and years of experience travel as parallel lists.

## Solution

Give each learner action its own route and service use case. Represent proficiency with a string enum and each submitted profile skill as one validated entry. Keep form-shape validation in dependencies, catalog checks in the profile service, and profile errors in one application-level 422 handler. Continue rendering the dashboard after each successful action through HTMX.

## User Stories

1. As a learner, I want to save my goal and complete skill list in one action, so that the profile reflects the entries I reviewed.
2. As a learner, I want to add one catalog skill at the agreed default level and experience, so that adding a skill does not submit unrelated profile changes.
3. As a learner, I want to remove one catalog skill directly, so that removing it does not depend on parallel form fields.
4. As a learner, I want invalid entries and unknown catalog skills rejected with 422, so that invalid profile data is not saved.
5. As a learner, I want successful actions to return the updated dashboard content, so that the profile stays visible after an HTMX request.
6. As a learner with an existing Expert profile entry, I want Expert to remain a supported proficiency, so that this refactor preserves my saved profile.

## Implementation Decisions

- Save with `PUT /profile`, add with `POST /profile/skills`, and remove with `DELETE /profile/skills/{skill_id}`.
- Keep Basic, Intermediate, Advanced, and Expert as the proficiency values.
- Represent a profile skill with its catalog ID, proficiency, and nonnegative whole years of experience in one schema.
- Inject the skill graph into handlers and service functions. Validate catalog membership in the profile service, including for removal.
- Handle profile service errors once at application composition and return 422 JSON.
- Return the rendered dashboard for all three actions and use HTMX to update the profile section.

## Testing Decisions

- Call profile service use cases directly with a SQLAlchemy session and skill graph to cover save, add defaults, remove, and unknown catalog skills.
- Use FastAPI `TestClient` as the HTTP seam to cover the three routes, rendered profile content, malformed list lengths, invalid proficiency, negative experience, and unknown skills.
- Assert status codes and key rendered fragments rather than full markup.
- Keep persistence, seed, and reload coverage from the existing profile tests.

## Out of Scope

- Authentication, multiple learners, JSON API responses, new persistence tables, and changes to the profile's four-level proficiency scale.
- Changes to gap analysis, learning paths, progress, or agent behavior.

## Further Notes

This refactor follows the existing feature-first architecture and adds no dependencies or shared architecture layers.

The save route uses PUT, so the editor's ordinary non-HTMX POST fallback is not supported; the requested HTMX PUT interaction is covered by the route tests.
