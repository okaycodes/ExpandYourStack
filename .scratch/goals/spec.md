# Persisted goals and learning paths

**Status:** ready-for-agent

**Build step:** 6 — Persist goals and learning paths, and manage the active goal

**Decision:** D19

## Problem Statement

The learner currently has one mutable goal. Changing it replaces its context and requirements, so the learner cannot return to an earlier objective with its selected skills intact. Learning paths and steps also have no durable identities to which future practice challenges can belong.

The learner needs to keep several goals, select which one guides the workspace, and permanently remove an unwanted inactive goal without losing their own skills or unrelated goals.

## Solution

Provide a Goals destination in the shared sidebar. List saved goals, distinguish the Active goal, and offer creation, activation and confirmed deletion of inactive goals. Creating a different goal makes it active and preserves the previous goal and its path. Activating an existing goal restores its saved requirements without invoking OpenAI.

Give each goal one saved Learning path with durable Learning path step identities. Continue deriving the current path order, membership and completion from the goal requirements and the learner's current Held skills. Retain steps removed from requirements for future challenge history and reuse them when those requirements return.

Migrate the existing goal, requirements and effective steps without resetting learner data. Establish the persistence foundation for Step 7; do not implement practice generation here.

## User Stories

1. As a learner, I want a Goals destination in the sidebar, so that I can manage my saved objectives.
2. As a learner, I want to open Goals directly or through workspace navigation, so that the destination behaves like the other views.
3. As a learner, I want to see all my saved goals, so that I can find a previous objective.
4. As a learner, I want the Active goal clearly identified, so that I know which objective guides the workspace.
5. As a learner, I want to create a goal with a free-text description, so that I can pursue another role, project or stack.
6. As a learner, I want invalid goal input explained without losing my draft, so that I can correct it.
7. As a learner, I want to cancel goal creation without changing saved data, so that I can reconsider.
8. As a learner, I want a newly created goal to become active, so that I can immediately work toward it.
9. As a learner, I want my previous goal preserved when I create another, so that I can return to it later.
10. As a learner, I want changing the goal through the existing dashboard editor to create a new goal, so that earlier goals retain their meaning.
11. As a learner, I want an unchanged goal save to preserve requirements and path identity, so that an incidental save does not reset my work.
12. As a learner, I want relevant catalog skills suggested for a new goal, so that I have a starting set of requirements.
13. As a learner, I want malformed or unknown suggested skills rejected, so that my requirements remain valid.
14. As a learner, I want deterministic requirement suggestions when the provider is unavailable, so that I can still create a goal.
15. As a learner, I want an unmatched new goal saved with empty requirements and a notice, so that I can choose the requirements myself.
16. As a learner, I want new-goal creation to leave another goal's requirements intact, so that their learning plans remain independent.
17. As a learner, I want to add or remove direct Goal skills for the Active goal, so that I can tailor its requirements.
18. As a learner, I want shared prerequisites retained while another selected skill requires them, so that the requirement graph stays correct.
19. As a learner, I want to make a previous saved goal active again, so that I can resume it.
20. As a learner, I want goal activation to reuse saved requirements without an LLM call, so that my manual choices remain intact.
21. As a learner, I want my current Held skills counted when returning to a goal, so that learning under another goal still counts.
22. As a learner, I want activating the already Active goal to leave data unchanged, so that repeated actions do not reset it.
23. As a learner, I want the dashboard, graph, path and coach to agree on the Active goal, so that I receive consistent guidance.
24. As a learner, I want saved goals and the active selection to survive reload and restart, so that I can continue later.
25. As a learner, I want my profile skills, proficiency and experience preserved across goal changes, so that my learning record stays intact.
26. As a learner, I want to complete a requirement in any order through existing controls, so that goal management preserves current progress behavior.
27. As a learner, I want removing a Held skill to affect every relevant goal when viewed, so that completion reflects my current profile.
28. As a learner, I want each effective requirement to appear once in prerequisite-first order, so that saved identities do not introduce duplicate steps.
29. As a learner, I want removed requirements excluded from my current path, so that only current learning work is shown.
30. As a learner, I want an excluded step's identity retained and reused if it returns, so that its future practice history can remain connected.
31. As a learner, I want empty and all-complete goals distinguished, so that the workspace gives appropriate next actions.
32. As a learner, I want to delete an unwanted inactive goal, so that I can manage my goal list.
33. As a learner, I want deletion confirmed by goal name with its permanent consequences explained, so that I can avoid accidental loss.
34. As a learner, I want cancelling deletion to preserve everything, so that inspecting the confirmation is safe.
35. As a learner, I want the Active goal protected from deletion, so that the workspace always retains its selected objective.
36. As a learner, I want to activate another goal before deleting the old one, so that I can deliberately choose what remains active.
37. As a learner, I want deletion to remove the goal's requirements, path and retained steps, so that it leaves no orphaned learning records.
38. As a learner, I want deletion to preserve my Held skills and other goals, so that unrelated learning is unaffected.
39. As a learner, I want existing application data migrated without reseeding or resetting it, so that the upgrade preserves my work.
40. As a learner, I want clear pending, success and error feedback with retry, so that I know whether an action took effect.
41. As a learner, I want goal controls to remain usable on narrow screens and with keyboard navigation, so that the new destination fits the existing workspace.

## Implementation Decisions

### Ownership and architecture

- Follow the existing feature-first FastAPI, SQLAlchemy, Alembic, Jinja, HTMX and CSS architecture. Add no dependency or architectural layer.
- Introduce goals as the owner of goal records, listing, creation, activation, deletion and feature-specific presentation. Skill profile retains learner identity, Held skills, proficiency, experience and the Active goal reference.
- Keep direct requirement persistence and graph-backed gap calculation in gap analysis, scoped by goal identity instead of learner identity. Keep catalog validation and prerequisite rules in skill catalog.
- Learning paths owns persisted paths and steps as well as ordering. Progress continues deriving step status and performing profile-backed completion. Agent remains responsible for provider integration; goal initialization consumes its public interface.
- Use public service interfaces for cross-feature operations. Coordinate goal creation and deletion without reaching into another feature's private repositories. Dashboard remains a composition feature without persistence of its own.
- D19 extends the earlier single-goal scope and derived-only path storage decisions. Persist identities for relationships and history; do not introduce independently authoritative completion records.

### Records and relationships

- A goal has a durable primary key, learner-owner foreign key and description. Move the current goal text out of the learner profile into its owned goal record. The learner profile selects its Active goal through a foreign key; enforce that the selected goal belongs to that learner.
- A goal has one saved path. Enforce one path per goal through a unique goal foreign key. Do not use a goal-text snapshot in place of this relationship.
- A saved step has a path foreign key and catalog skill ID. Enforce one saved step per skill per path, including steps currently excluded from requirements. Skill IDs remain catalog-validated integers because the catalog is not a database table.
- Direct Goal skills belong to their goal and are unique by goal and skill. Preserve the distinction between a saved empty requirement set and an uninitialized goal so restart never overwrites intentional emptiness.
- Persist each effective requirement's step identity, including derived prerequisites. Current requirements determine which retained steps appear in the current path. Retention alone must not make a skill required.
- Keep goal records stable when switching or changing goals. Creating different goal text creates a new goal and path rather than rewriting the previous goal's description.

### Creation and initialization

- Support creation from Goals and preserve the existing Dashboard goal-editing entry point. Explain that saving different text creates and activates a new goal while retaining the previous one. Cancel and unchanged saves have no side effects or provider calls.
- Reuse current goal validation and current semantics for determining whether text actually changed. Preserve current profile skill details and manual requirements on unchanged saves.
- For new goals, use existing catalog-constrained suggestions and deterministic fallback rules. Reject malformed output or unknown IDs as a whole. Preserve exact-demo fallback and catalog-name matching.
- If neither suggestions nor fallback yields skills, persist the new goal with an empty initialized requirement set and a visible notice. Do not inherit another goal's requirements. Offer existing manual skill search/editing.
- Keep the existing fresh-demo seeding behavior: create its predefined requirements without an LLM call. Migration and restart must not overwrite saved requirements or profile data.
- Publish the new goal, initialized requirements, path, effective steps and active selection consistently. A persistence failure must not leave the learner switched to a partially created goal or damage the previously active goal.

### Activation and current workspace

- The Goals destination lists saved goals and exposes Add, Make active and Delete actions. Mark the Active goal and omit or disable its Delete control. Do not offer archive or restore.
- Activation changes the Active goal reference, reuses the goal's saved requirements and invokes no suggestion provider. Repeated activation of the current goal is harmless.
- Resolve the Active goal through public services across Dashboard, goal-requirement editing, graph, Learning Path, coach preview and dedicated coach. Preserve existing full-page navigation, HTMX behavior and regular form redirects.
- Derive ordering using established prerequisite, phase and alphabetical rules. Derive Completed, Active and Pending from exact current profile membership. Completion remains learner-wide rather than stored separately per goal.
- Requirement edits affect only the owning goal. Reconcile effective requirements with saved step identities: create new identities when needed, retain excluded identities and reuse them on reintroduction. Excluded steps are absent from current counts, graphs and next-step guidance.
- Preserve empty-path and all-complete states, including the absence of a coach recommendation when there is no Active step.

### Permanent deletion

- Require confirmation identifying the goal and warning that its path and related history will be permanently removed. Cancelling performs no mutation.
- Reject deletion of the currently Active goal on the server, including stale or manually submitted requests. The learner must make another saved goal active first. Do not automatically select a replacement.
- Delete an inactive goal with its direct requirements, path and all steps, including excluded steps. Use appropriate foreign keys and cascading deletion, preserving the learner profile, Held skills, Active goal and unrelated goals.
- Future agent-owned challenges and tasks must cascade with their owning steps. This step establishes the parent identities; it does not introduce empty challenge/task tables or claim to verify records that do not yet exist.
- Ensure a failed deletion does not leave partial removal. Reject unknown or invalid goal references without modifying another goal.

### Migration and presentation

- Use an Alembic migration to preserve the existing learner identity, goal description, direct requirement selection and every profile skill's proficiency and experience. Create the corresponding goal, active reference, path and effective step identities, including prerequisites.
- Preserve existing intentional empty requirements and learner edits. Continue supporting fresh databases and application restart without duplicate goals, paths or steps.
- Follow the shared shell, typography, light theme, controls, responsive behavior, dialogs and feedback conventions. Goals is an additional addressable sidebar destination. Preserve the existing destinations and profile editing behavior.
- Provide recoverable validation and persistence errors, retain invalid drafts for correction, and refresh affected visible content after successful actions. A failed action must not look successful.

## Testing Decisions

- The owner confirmed the existing public FastAPI HTTP/HTMX seam with TestClient, isolated SQLite and injected fake suggestion providers. Use it for goals, profile, gap analysis, learning paths, progress and coach integration. No live provider is required in automated tests.
- Follow prior profile, goal-editing, gap-analysis, learning-path, progress, dashboard and coach behavior tests. Assert visible responses, submitted actions, redirects, HTMX events/fragments, later reads and restart behavior rather than helper calls, template names or private repository layout.
- Check creation, invalid input, cancel, same-text saves, valid suggestions, malformed and unknown suggestions, provider exceptions, unavailable credentials, exact-demo fallback, name matching and no-match empty initialization. Verify old goals and held profile details remain unchanged.
- Check activation between goals with distinct manual requirements, repeated activation, zero provider calls during activation, persisted active selection and matching goal/progress/coach views. Verify skills learned under one goal count under another and removal from the profile reverses held state there.
- Check requirement edits, prerequisite closure, stable prerequisite-first ordering, shared ancestors, out-of-order completion and empty/all-complete states across goals.
- Check inactive-goal deletion and cancellation, active-goal rejection even through direct requests, unknown IDs, preserved current goal/profile/other-goal data and persistence after restart.
- Add the separately agreed migration seam: create a database at the previous schema revision with edited profile data and requirements, upgrade through Alembic, and verify equivalent behavior through the public application. Cover intentional empty requirements and restart without reseeding.
- Within the agreed migration/schema integration checks, verify stable foreign keys, retained step identity reuse and cascade integrity, which are not fully visible in current HTML. Use the same isolated database setup and public actions; avoid testing private helper structure. Do not add a user-facing ID API solely for tests.
- The owner performs manual UI verification. Do not add an agent-run browser walkthrough as a completion requirement or report one as performed.

## Out of Scope

- Step 7 practice generation, challenge/task tables, challenge history UI, task completion, solutions, generated difficulty/duration and local challenge content.
- Archive, restore, undelete, deleting the Active goal, deleting the learner profile, bulk deletion and automatic selection of a replacement goal.
- Additional learners, authentication, goal sharing, multiple simultaneous Active goals, multiple path versions per goal and goal-description editing that rewrites historical meaning.
- Separate persisted completion state, inferred Held skills, changes to catalog prerequisite semantics or curriculum ordering, and model-authored authoritative progress.
- New dependencies, frameworks, mobile clients or unrelated dashboard redesign.

## Further Notes

This is the new Step 6. Earlier references that assigned practice generation to Step 6 refer to the former build sequence; coaching now belongs to Step 7. This specification supersedes earlier single-goal and mutable-goal assumptions for the affected behavior, while retaining existing skill, gap, ordering and completion semantics.

The architecture checkpoint has established goal lifecycle ownership, goal-scoped requirement persistence, durable path/step ownership and the active reference. Implementation tickets must preserve these boundaries and the existing data during migration. No implementation or migration has been performed by publishing this specification.

Future challenge history must reference saved step identities and cascade on goal deletion. Its own generation, context and fallback decisions remain for Step 7.
