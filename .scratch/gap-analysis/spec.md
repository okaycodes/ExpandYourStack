# LLM-assisted goal requirements, gap graph, and completion

**Status:** ready-for-agent

## Problem Statement

The learner can record a profile and a free-text goal, but cannot see which catalog skills the goal requires, how those skills relate through prerequisites, or which requirements are already held. The learner also has no way to adjust AI-suggested requirements or mark a missing skill as learned from the graph.

## Solution

Show the current goal's requirements as a graph of direct goal skills and their prerequisite ancestors. When the goal text changes, use the agent to suggest direct skills from the supplied catalog; validate and save the result, with deterministic fallback behavior when the response fails. Let the learner manually edit the saved direct skills, see held versus missing state from the learner profile, and mark any missing graph skill complete by adding that exact skill to the profile.

## User Stories

1. As the learner, I want the initial task-tracker goal to have Python, API, REST API, FastAPI, SQL, SQLite, and Docker as direct goal skills, so that the demo starts with its agreed requirements.
2. As the learner, I want the initial goal requirements created without an LLM call, so that first setup works without provider credentials or network access.
3. As the learner, I want to see all requirements for my current goal in a graph, so that I can understand how the skills relate.
4. As the learner, I want direct goal skills distinguished from prerequisite ancestors, so that I can tell which skills were selected for the goal and which are required by the graph.
5. As the learner, I want every direct goal skill's full ancestor chain included in the requirements, so that no prerequisite is hidden.
6. As the learner, I want a prerequisite to remain required while any selected goal skill depends on it, so that removing a parent does not leave a child without its prerequisite.
7. As the learner, I want held requirements indicated using exact skill membership in my profile, so that I can see which skills I already recorded.
8. As the learner, I want a held skill to satisfy only its own catalog entry regardless of proficiency, so that a child skill does not imply that I hold its parent.
9. As the learner, I want to search the full supplied skill catalog, so that I can find any skill to add as a direct goal skill.
10. As the learner, I want to add a catalog skill as a direct goal skill, so that I can correct or extend the goal requirements.
11. As the learner, I want to remove an unnecessary direct goal skill suggested by the agent, so that the requirement set reflects what I actually need.
12. As the learner, I want removing a direct goal skill to leave it in my profile if it is already held, so that editing a goal does not erase my skill history.
13. As the learner, I want manual requirement edits saved across reloads, so that I do not have to repeat them.
14. As the learner, I want a changed goal text to trigger new skill suggestions, so that requirements follow my updated goal.
15. As the learner, I want a valid suggestion for a changed goal to replace its prior direct-skill set, so that obsolete recommendations do not remain silently attached.
16. As the learner, I want manual edits to remain until I change the goal text again, so that saving other profile details does not discard my choices.
17. As the learner, I want unchanged goal text and dashboard reloads not to trigger new suggestions, so that saved manual edits remain stable.
18. As the learner, I want LLM suggestions constrained to IDs from the supplied skill catalog, so that requirements always refer to known skills.
19. As the learner, I want the entire LLM suggestion rejected if it is malformed or contains any unknown ID, so that a partial or invalid result is not applied.
20. As the learner, I want deterministic fallback requirements when the provider is unavailable or returns invalid output, so that gap analysis remains usable.
21. As the learner, I want the exact demo goal to fall back to its seven agreed skills, so that the demo remains predictable during provider failures.
22. As the learner, I want other fallback suggestions derived from catalog-name matches and their ancestors, so that recognizable skills in a free-text goal can still produce useful requirements.
23. As the learner, I want existing requirements preserved with a visible notice when fallback matching finds no skills, so that an unrecognized goal does not erase a useful requirement set.
24. As the learner, I want gaps recalculated after profile changes, so that adding or removing a profile skill updates held and missing indicators.
25. As the learner, I want gaps recalculated after manual requirement changes, so that the graph immediately reflects my edits.
26. As the learner, I want to mark any missing graph skill complete in any order, so that I can record learning based on my actual progress.
27. As the learner, I want completing a missing skill to add only that exact skill to my profile at Basic proficiency and zero years of experience, so that its held state is explicit and editable.
28. As the learner, I want a completed child to leave unheld ancestors missing, so that the graph does not assume prerequisite knowledge I have not recorded.
29. As the learner, I want removing a skill from my profile to make that requirement missing again, so that held state always agrees with my profile.
30. As the learner, I want requirement edits, profile changes, and completion state to persist after reload and application restart, so that my progress is durable.
31. As the learner, I want one current goal in this phase, so that the dashboard stays focused; multiple goals can be added later.

## Implementation Decisions

- Keep the current single learner and single free-text goal. Multiple goals are out of scope for this phase.
- Seed the initial direct goal skills as Python, API, REST API, FastAPI, SQL, SQLite, and Docker. Do not call the LLM during initial setup.
- Persist the current goal's direct goal skills in the gap-analysis feature. Keep the profile's goal text and profile skills in the skill-profile feature.
- Trigger requirement suggestion only when the saved goal text actually changes. Supply the catalog's skill IDs and names to the agent and require a set of IDs in return. A same-text profile save and a dashboard reload do not call the agent.
- A valid LLM suggestion replaces the saved direct-skill set. Manual edits persist until the next actual goal-text change.
- Reject an entire malformed or unknown-ID response. Use deterministic fallback: the exact demo goal maps to the seven agreed skills; otherwise match skill names present in the goal text and derive their ancestors. If no skills match, keep the current direct-skill set and show a notice.
- Treat an empty suggestion as invalid and use the same deterministic fallback.
- Let the learner search the full catalog and add or remove direct goal skills. The effective requirement graph is each direct skill plus its full ancestor chain. An ancestor remains required while any direct goal skill depends on it.
- Calculate missing skills deterministically from effective requirement IDs minus the exact skill IDs in the learner profile. Proficiency and experience do not affect held status.
- Removing a direct goal skill does not remove it from the profile. Removing a skill from the profile makes that skill missing wherever it is required.
- Deliver completion in this phase through the progress feature, using the skill-profile public service to add the exact skill at Basic / 0 years. Completion can occur out of order and does not implicitly add ancestors.
- Keep the boundaries in `ARCHITECTURE.md`: skill-catalog owns graph traversal, gap-analysis owns goal requirements and gap calculation, agent owns LLM suggestions, progress owns completion interaction, and skill-profile owns learner skills and goal text. Cross-feature calls use public service interfaces.
- Render the graph and updates through the existing Jinja/HTMX dashboard. Show provider fallback feedback in the requirement section.
- Use the existing Python/FastAPI/SQLAlchemy stack; add no dependencies or architectural layers.

## Testing Decisions

- Use FastAPI `TestClient` with an isolated SQLite database as the primary public seam. Replace only the LLM provider with a fake so tests exercise real HTTP behavior without live model calls.
- Test observable dashboard content, response status, persistence, and provider invocation counts rather than template names, ORM details, or internal helper calls.
- Follow the existing `TestClient` pattern in the skill-profile HTTP tests for seeded dashboard content, profile edits, catalog operations, reload, and restart behavior.
- Cover initial requirement seeding without provider invocation; valid suggestions on changed goal text; no call on same-text saves or reload; persistence of manual edits; and replacement after a later goal-text change.
- Cover provider failures, malformed/empty responses, unknown IDs, deterministic fallback for the demo goal, catalog-name fallback, and preservation plus notice when no skills match.
- Cover ancestor closure, direct-versus-derived display, parent-child held-state behavior, catalog search, adding/removing direct skills, profile changes, out-of-order completion, Basic / 0 defaults, and profile removal returning a skill to missing.
- Keep tests independent of developer databases, credentials, and live OpenAI calls.

## Out of Scope

- Multiple goals, multiple learners, authentication, and remote hosting.
- LLM-controlled gap calculations, prerequisite inference, or completion state.
- Completion-order enforcement; learners may complete graph skills out of order.
- Removing a prerequisite from the effective graph while a selected goal skill still depends on it.
- Changes to the supplied skill taxonomy or manual prerequisite overrides.
- OpenAI practice challenges, which remain in the agent phase of the build plan.
- The deferred Kotlin Android client.

## Further Notes

- This phase moves the completion action earlier than originally planned. Step 4 still owns the ordered learning path, next-step behavior, and reconciliation when requirements change.
- A skill excluded from requirements remains in the learner profile. If it is added to the goal requirements again later, it is held unless the learner removed it from the profile.
- The local Markdown tracker uses the `ready-for-agent` status. Ticket breakdown and implementation remain separate workflow steps.
