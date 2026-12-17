# Learning path and progress

**Status:** accepted (2026-12-15)

## Problem Statement

The learner can see goal requirements and mark skills complete, but there is no ordered learning path that shows which requirement to focus on next. Changes to the goal requirements or learner profile also need to stay in sync across the dashboard without a full-page reload.

## Solution

Show a flat, ordered path containing every effective goal requirement once. Put prerequisites before dependent skills, then use the agreed curriculum phase priorities and alphabetical ties to make otherwise independent skills useful to learn in sequence. Derive each step's status from exact skill membership in the learner profile: held skills are completed, the first unheld step is active, and later unheld steps are pending. Show the Learning Path completion action only for the Active skill. Keep the requirement graph's completion action available and allow it in any order. Refresh affected dashboard panels through owner-rendered HTMX fragments and events.

## User Stories

1. As a learner, I want to see every effective goal requirement in one ordered list, so that I can understand the learning work for my current goal.
2. As a learner, I want every requirement to appear once even when multiple skills share prerequisites, so that the path has no duplicate steps.
3. As a learner, I want prerequisites to appear before the skills that depend on them, so that the path respects the skill graph.
4. As a learner, I want independent requirements ordered by the agreed curriculum phases, so that foundations come before API design, frameworks, persistence, testing, and packaging or deployment.
5. As a learner, I want Python before API within Foundations, and alphabetical order for other ties within a phase, so that ordering is deterministic.
6. As a learner, I want skills without a configured phase after mapped skills and alphabetically ordered, so that newly encountered catalog skills still appear consistently.
7. As a learner, I want the path displayed as a flat list without phase headings, so that the dashboard remains focused on the steps.
8. As a learner, I want skills already recorded in my profile marked Completed, so that the path reflects skills I hold.
9. As a learner, I want the first unheld step marked Active and later unheld steps marked Pending, so that I can see the recommended next step.
10. As a learner, I want the Learning Path to offer completion only for the Active skill while the requirement graph still allows out-of-order completion, so that the path keeps my next step clear without removing the graph's flexibility.
11. As a learner, I want the path to show an all-complete state and no Active step when every requirement is held, so that completion is clear.
12. As a learner, I want an empty-path message with a way to reach skill search when no direct goal skills are selected, so that I can add requirements.
13. As a learner, I want excluded requirements removed from the path while their profile skills remain intact, so that editing requirements does not erase my skill history.
14. As a learner, I want newly added requirements to enter the path as unheld steps, so that the path follows the current goal requirements.
15. As a learner, I want a previously held skill marked Completed if it is added back to requirements, so that status remains based on my profile.
16. As a learner, I want profile edits and graph completion to update the profile, requirement graph, and learning path panels as needed, so that dashboard state stays consistent.
17. As a learner, I want goal-requirement edits to update the requirement graph and path, so that the displayed path matches the selected goal skills.
18. As a learner, I want these panel updates to happen without a full-page refresh, so that dashboard actions feel immediate.
19. As a learner submitting a regular non-HTMX form, I want a normal redirect response, so that standard browser navigation continues to work.
20. As a learner, I want the initial task-tracker goal to retain its seven existing direct skills and add Automation Testing as an eighth direct skill, so that the demo path includes the Testing phase.
21. As a learner, I want QA included as a graph-derived prerequisite of Automation Testing, so that testing prerequisites appear without adding QA as a direct goal skill.
22. As a learner, I want fresh setup to seed these direct requirements without calling the LLM, so that initial use works without provider credentials.
23. As a learner, I want the exact-demo LLM failure fallback aligned with the eight seeded direct skills, so that provider failure produces the same demo path.
24. As a learner with an existing profile, I want my saved requirement set preserved when this phase is introduced, so that my existing manual choices are not overwritten.

## Implementation Decisions

- Keep one current goal. Continue to derive effective goal requirements from selected direct goal skills and the full prerequisite ancestor chain.
- Keep the existing seven task-tracker direct skills and add Automation Testing as the eighth for fresh seeds. QA is derived through the skill graph. Do not call the LLM during initial seeding. Align the exact-demo deterministic failure fallback with these eight direct skills.
- Preserve existing persisted requirement sets; do not backfill Automation Testing into saved profiles.
- Make `learning_paths` own path ordering and its phase-priority mapping, separate from the prerequisite relationships in `skills.json`. Apply the mapping whenever those skills occur in a path.
- Order each effective requirement exactly once. Always enforce prerequisite edges first; among eligible skills order by phase: Foundations (Python before API), API design (REST API), Framework (FastAPI), Persistence (SQL and SQLite), Testing (QA and Automation Testing), Packaging/deployment (Docker). Alphabetize other ties within phases. Place unclassified skills after mapped skills, alphabetically. The phases affect ordering only and are not displayed as headings.
- Derive step statuses and terminal states from the current requirements and exact profile skill IDs. Do not persist a separate path or progress record.
- Treat held skills as Completed; the first unheld path skill as Active; later unheld skills as Pending. Show the Learning Path completion action only for the Active step. Keep the existing graph completion action and permit out-of-order completion from the graph.
- Derive the all-complete state when no unheld requirements remain. When there are no effective requirements, show an empty-path message that directs the learner to skill search.
- On profile changes, requirement changes, and completion, update all affected dashboard panels with fragments rendered by the feature that owns each panel. The action-owning feature returns its fragment and emits an HTMX event for affected sibling panels to refetch from their own routes. Preserve redirects for regular non-HTMX forms.
- Respect feature boundaries: `learning_paths` orders steps; `progress` derives next-step status and completion interactions; `gap_analysis` owns selected requirements; `skill_profile` owns held skill state. Use public feature interfaces for cross-feature data.
- Add no dependencies, new persistence, or architectural layers.

## Testing Decisions

- Use one FastAPI `TestClient` with an isolated SQLite database as the public test seam. This seam is approved. Exercise actual HTTP responses and rendered fragments; do not assert template names, ORM internals, or private helpers.
- Follow the existing TestClient and isolated-database patterns used by skill profile and gap analysis.
- Verify fresh seeding includes the eight direct demo skills, derives QA, does not call the LLM, and preserves existing saved requirement sets. Verify the exact-demo failure fallback includes the same eight direct skills.
- Verify prerequisite-first ordering, phase priority for eligible independent skills, Python-before-API ordering, alphabetical ties, unclassified skills, and one occurrence per effective requirement.
- Verify Completed, Active and Pending display, that only the Active row offers Learning Path completion, graph out-of-order completion, and recalculation after profile and requirement changes, including retained held skills, newly added unheld skills, all-complete, and empty-path states.
- Verify persistence across reload and application restart through the existing goal and profile data, with no separate path state.
- Verify owner-rendered HTMX fragments, update events, sibling-panel refresh behavior, and the regular form redirect behavior.

## Out of Scope

- Multiple goals or learners, authentication, and remote hosting.
- Persisting path order, step status, or separate completion state.
- Blocking completion based on the Active step or prerequisite order.
- Displaying curriculum phase headings in the path.
- Adding a new Testing taxonomy skill; Automation Testing and its existing QA prerequisite are used.
- Changing previously saved requirement sets to add Automation Testing.
- LLM-generated path ordering or LLM-controlled held status.
- The OpenAI practice challenge feature and the deferred Kotlin Android client.

## Further Notes

- This is Step 4 of the build plan. The completion action was delivered with gap analysis in Step 3; this spec covers its relationship to the derived path and panel updates.
- The local Markdown tracker uses `ready-for-agent` as its canonical ready status.
