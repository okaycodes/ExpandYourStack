# Contextual practice challenges and retained history

**Status:** ready-for-agent

**Build step:** 7 — Add the OpenAI learning coach and failure fallback

**Decision:** D20

**Prerequisite:** Persisted goals, paths and step identities from Step 6

## Problem Statement

The learner can see which skill comes next, but the coach currently offers no concrete exercise to help them begin. A learner should be able to connect existing knowledge to practice toward their goal, revisit exercises from earlier steps and continue practicing when the AI provider is unavailable.

Generated exercises must survive navigation, progress changes and application restart. Provider failure must produce relevant guidance rather than break the workspace, while storage failure must not appear to have saved an exercise.

## Solution

Offer Create a practice challenge for the Active step from Dashboard and AI Learning Coach. Use the current learner skills, proficiency, years of experience, goal and active skill to request a short contextual exercise. Show its title, introduction, estimated duration, three to five ordered tasks and expected outcome. Omit difficulty grading and separate challenge/task progress tracking.

Save every generated challenge and its tasks against the originating saved step. Regenerate adds another challenge. Let learners follow a path step to its newest-first history in AI Learning Coach, including history for completed and excluded steps. Switching the Active goal selects that goal's history; reading an exercise leaves goal and step selection unchanged.

When AI generation fails, select a reviewed skill-specific exercise from a separate local catalog. Prepare one exercise for each of the 100 supplied catalog skills. Save and display local exercises through the same challenge/task structure, clearly labeled Local challenge, with a retry option for AI generation.

## User Stories

1. As a learner, I want to create a practice challenge from Dashboard, so that I can begin my next learning step immediately.
2. As a learner, I want to create a challenge from AI Learning Coach, so that I can practice in the dedicated coaching view.
3. As a learner, I want generation to target the Active step, so that the exercise follows my current learning recommendation.
4. As a learner, I want ordinary page visits to avoid generation calls, so that browsing does not create exercises or consume provider requests.
5. As a learner, I want the exercise to connect my existing skills to my goal, so that I can build on familiar knowledge.
6. As a learner, I want proficiency and experience considered, so that the AI can choose a useful starting point.
7. As a learner, I want a clear title and contextual introduction, so that I understand what I will practice and why.
8. As a learner, I want three to five ordered tasks, so that I have manageable instructions to follow.
9. As a learner, I want an expected outcome, so that I know what the exercise should produce.
10. As a learner, I want an estimated duration, so that I can plan time for practice.
11. As a learner, I want practice without difficulty grading, so that I do not need to choose an exercise level.
12. As a learner, I want every generated challenge retained, so that I can revisit previous practice.
13. As a learner, I want Regenerate to add another challenge, so that a new exercise does not overwrite earlier work.
14. As a learner, I want each challenge and its tasks linked to the correct saved step, so that its learning context stays clear.
15. As a learner, I want exercises to survive reload and restart, so that I can return to them later.
16. As a learner, I want path steps to link to their challenge history, so that I can find the exercises for a skill.
17. As a learner, I want the newest challenges listed first, so that recent practice is easy to find.
18. As a learner, I want to read older challenges and their ordered tasks, so that I can repeat or review an exercise.
19. As a learner, I want history available for completed steps, so that marking a skill held does not remove its exercises.
20. As a learner, I want history available for excluded steps, so that editing requirements does not erase practice.
21. As a learner, I want reintroduced steps to retain their history, so that returning a requirement restores its exercises.
22. As a learner, I want switching goals to select that goal's challenge history, so that exercises from different objectives stay distinct.
23. As a learner, I want reading history to leave my Active goal and Active step unchanged, so that inspection does not alter learning state.
24. As a learner, I want historical challenge content preserved when my profile changes, so that past exercises remain understandable.
25. As a learner, I want future generation to use my latest profile, so that new exercises reflect my current knowledge.
26. As a learner, I want a relevant local exercise when credentials are unavailable, so that I can still practice.
27. As a learner, I want a local exercise when a provider times out or fails, so that coaching remains useful.
28. As a learner, I want unusable AI output replaced by a valid local exercise, so that I always receive coherent instructions when fallback is available.
29. As a learner, I want a local exercise for every supplied catalog skill, so that fallback also works outside the demo path.
30. As a learner, I want non-programming skills to have appropriate exercises, so that fallback does not assume every skill involves software development.
31. As a learner, I want local exercises clearly labeled and their fallback reason explained, so that I understand their source.
32. As a learner, I want to retry AI generation after fallback, so that I can obtain a new contextual exercise when the provider recovers.
33. As a learner, I want local exercises retained like AI exercises, so that offline practice remains in my history.
34. As a learner, I want immediate loading feedback and duplicate-click prevention, so that I know generation is running.
35. As a learner, I want a taking-longer message after ten seconds, so that I know a slow request is still pending.
36. As a learner, I want provider generation bounded to one minute, so that an unavailable provider does not leave the action waiting indefinitely.
37. As a learner, I want an in-flight result saved against its original step after a goal switch or completion, so that it cannot become practice for the wrong recommendation.
38. As a learner, I want a result discarded if its original goal was deleted, so that deleted learning history is not recreated.
39. As a learner, I want a challenge and all its tasks saved together, so that a successful result never contains partial instructions.
40. As a learner, I want storage failures explained with a retry option, so that I do not mistake an unsaved exercise for saved history.
41. As a learner, I want existing history preserved after a failed save, so that generating another exercise cannot damage earlier ones.
42. As a learner, I want empty and all-complete goals to offer appropriate guidance without a generation call, so that coaching does not invent a missing skill.
43. As a learner, I want deleting an inactive goal to remove its challenges and tasks with its path, so that permanent deletion leaves no orphaned exercises.
44. As a learner, I want practice generation and history to leave my skills, requirements and completion unchanged, so that coaching does not silently mark learning complete.
45. As a learner, I want clear errors and usable controls on narrow screens, so that practice fits the existing workspace.

## Implementation Decisions

### Ownership and public interfaces

- Keep the existing Python, FastAPI, SQLAlchemy, Alembic, Jinja, HTMX, CSS and official OpenAI SDK stack. No new dependency, framework or architectural layer is approved.
- Agent owns practice generation, output validation, the local exercise catalog, challenge/task persistence and coaching/history presentation. Dashboard composes agent-owned content; it does not gain practice persistence or generation rules.
- Learning paths owns saved path and step identity and exposes public lookup/context interfaces needed by coaching, including retained excluded steps. Agent must not access learning_paths repositories or ORM models directly for lookup behavior.
- Obtain learner skills, goal ownership, active selection, requirements and progress through their owning features' public interfaces. Progress remains authoritative for the Active step; Python remains authoritative for requirement closure, ordering and completion.
- Keep the existing goal-suggestion interface independent of practice orchestration so introducing coaching cannot create circular imports through gap analysis or progress. Use established composition and dependency conventions where cross-feature context must be bound.
- Keep routes thin, providers and request dependencies within the feature, contracts in schemas, persistence operations in repositories and feature-specific rendering/error handlers in responses. Application composition only configures and binds public functions; application exception handling registers feature handlers and retains generic application-error handling.

### Challenge records and transactions

- Add agent-owned practice challenge and challenge task records through Alembic. Each challenge has a primary key, a cascading foreign key to its saved learning-path step, title, contextual introduction, expected outcome, estimated duration in minutes, source label and creation time.
- Each task has a primary key, cascading challenge foreign key, position and instruction. Enforce unique task positions within a challenge and preserve their order on every read.
- Both AI and local results use these records. Copy the selected local exercise into saved records when used, so later local catalog edits cannot rewrite historical challenges.
- Store the relationship to the saved step and its existing path/goal rather than duplicating goal text as an identity snapshot. Do not add per-proficiency challenge variants or persist the full learner profile as a new historical model.
- Save a challenge and all tasks atomically. Report success only after commit. On storage failure, roll back the whole new exercise, preserve existing history and expose a recoverable error; provider fallback is not a substitute for a failed database save.
- Regenerate creates another record. It does not replace a saved exercise, delete earlier tasks or mark any skill complete. Local repetitions may contain identical exercise text and still represent separate requested generations.
- Preserve existing goals, requirements, path/step identities and held-skill details through migration and restart. Do not seed generated history or invoke the provider during migration/startup.
- Goal deletion cascades through saved paths, steps, challenges and tasks, including exercises on excluded steps. Enforce actual database relationships and verify them with populated challenge/task records.

### Generation and validation

- Generation is an explicit POST action available from Dashboard and AI Learning Coach for the current Active step. Resolve the target and origin on the server; graph selection or history inspection does not select a generation target.
- If the current goal has no Active step, render its existing empty/all-complete guidance and do not invoke the provider or create an invented challenge. Completed, Pending, excluded and inactive-goal steps are available for history reading, not new generation.
- Send only held skill names with proficiency and years of experience, current goal and active skill to OpenAI. Do not send unrelated goals, history, full taxonomy, learner identifiers, credentials or application data.
- Reuse the established structured-response pattern for title, introduction, three to five ordered task instructions, expected outcome and estimated duration in minutes. Require nonempty meaningful strings and a positive duration; malformed, absent, empty or otherwise unusable results follow the fallback path as a whole.
- Omit difficulty labels and grading entirely. Existing proficiency levels remain input context for AI personalization, not a new exercise selection system.
- Keep generated content as coaching data rendered safely through Jinja. It must not change catalog relationships, direct requirements, profile skills, completion or path ordering.
- Reuse the configured OpenAI provider/model settings through the existing SDK and Responses API. Bound the overall provider attempt to 60 seconds, including retry behavior. Missing credentials should enter fallback without unnecessary waiting.

### Local challenge catalog

- Author and review one skill-specific exercise for each of the 100 supplied skills, stored separately from the taxonomy in an agent-owned local catalog keyed by existing skill ID. The taxonomy remains the source of skill identity and prerequisites.
- Use the same required content structure as AI output. Local exercises need no difficulty variants and must work without credentials or network access.
- Exercises must actually practice their named skill and have coherent tasks and an expected outcome. Include appropriate exercises for non-programming catalog skills; a generic coding template does not satisfy full coverage.
- Validate coverage, skill IDs and content structure. Do not claim useful catalog coverage from shape checks alone: authoring/content review remains part of delivery.
- On missing credentials, timeout, provider/API/network failure, refusal or invalid/empty output, choose the original target skill's local exercise, save it and show Local challenge with a concise user-facing reason. Do not expose credentials or raw provider internals in notices.
- Offer an explicit retry of AI generation. A retry uses the then-current Active step and latest profile and creates a new challenge; previously saved local history remains unchanged.

### History and presentation

- Keep the current Dashboard preview and dedicated AI Learning Coach recommendation consistent. Generate from either surface and display the saved exercise with its source, target skill, estimated duration, introduction, tasks and expected outcome.
- Link path steps to their exercise history in AI Learning Coach. Show a newest-first list for the Active goal, using a stable tie-breaker when creation times coincide, and allow the learner to select and read earlier challenges.
- Include completed and excluded steps with saved exercises in the coach history list. Make excluded status clear without returning those steps to the current path, graph or progress counts. Reintroduced steps use their retained identity and existing history.
- Switching goals selects that goal's history. Historical detail retains its originating skill and goal context; reading history never silently activates another goal or changes the Active step.
- Keep saved exercise content unchanged after profile or requirement edits. Use the latest context only for subsequent requests. Empty history is distinct from an empty or all-complete learning path.
- Give immediate pending feedback, prevent duplicate button clicks while the request is active and display a taking-longer-than-expected message after ten seconds. Clear pending timers/states on success, fallback and failure, and leave retry/cancel controls usable as appropriate.
- Support direct loading, refresh, normal form submission/redirects and HTMX navigation/updates using existing feature-owned fragments and events. No GET or history visit may trigger generation or create history.
- Follow the shared shell and coach visual reference with approved exceptions. Show tasks as ordered instructions, with no interactive task completion, separate challenge progress, solution submission or bookmark controls. Retain existing skill completion controls on path/graph.
- Keep small-screen layout, keyboard controls and success/error states consistent. Pending text must be hidden when idle, including after failed requests. Provider failure with a successfully saved local challenge is a fallback success; an unsaved result is an error.

### In-flight changes

- Capture the originating goal, saved step and generation input when the action starts. A later profile edit, requirement edit, goal switch or completion must not redirect the result to whichever step is active when the provider returns.
- If the original goal/step remains, save the result against that original step, including when it is now Completed or excluded. Do not replace the current goal's recommendation or present that historical result as new practice for another step.
- If the original goal was deleted, discard the response and leave its deleted history absent. Do not recreate paths, steps or challenges as a side effect of receiving the response.
- Recheck the original parent relationship before persistence. Never attach a response to a replacement record merely because an integer identifier was reused after deletion. Avoid holding database write locks for the duration of the external generation call.

## Testing Decisions

- The owner confirmed the existing public HTTP/HTMX seam with FastAPI TestClient, isolated SQLite and an injected fake practice provider, plus migration/schema checks for persisted relationships and cascade integrity. Reuse these seams rather than introducing a separate internal-helper test surface.
- Follow existing coach, goal creation/activation/deletion, learning-path identity, progress and migration tests. Exercise submitted forms, visible content/source labels, redirect destinations, HTMX fragments/events, subsequent reads and restart. Avoid template-name assertions, internal call-order assertions, private repository tests and style-only selectors.
- Cover explicit generation from both views, correct Active step, contextual provider input, saved ordered content, regenerate retention, unchanged historical text and no provider calls during page/history reads. Verify empty/all-complete guidance and generation rejection for an ineligible target.
- Cover missing credentials, timeout, provider/API/network errors, malformed/refused/empty output and valid output using fakes at the provider boundary. Confirm that a saved local result has the expected source label, skill-specific content and retry action, with no state changes to skills, requirements or progress.
- Exercise local fallback across the supplied catalog through the public action and validate that every skill has content in the agreed shape. Keep content relevance review distinct from automated structural validation. Verify non-programming examples explicitly.
- Cover newest-first step history, selected older challenges, completed/excluded steps, reintroduction, goal switching and reload/restart. Assert that reading history changes neither active selection nor held skills.
- Simulate profile changes, completion, requirement removal, goal switching and original-goal deletion while the fake provider is pending. Verify correct original-step association or discard, no mixed recommendation, and no attachment to a replacement goal/step.
- Simulate persistence failure during task insertion or commit and verify atomic rollback, preserved existing history and recoverable feedback in regular and HTMX requests. Repeated local generation must preserve separate saved records without replacing previous exercises.
- Use the agreed migration/schema seam to verify challenge/step and task/challenge foreign keys, unique task ordering, actual cascades with populated history, data preservation on upgrade and restart, and parent identity integrity during in-flight deletion.
- Verify observable pending/delayed-feedback configuration and request failure handling at the HTTP seam where possible. The owner performs manual UI verification of actual timing messages, disabled/retry controls, responsive presentation and navigation. Do not add an agent-run browser walkthrough or claim it was performed.
- Default automated tests require no live OpenAI calls. Demonstrating a real contextual response and reviewing all local exercise content are delivery activities, not results implied by fake-provider test success.

## Out of Scope

- Difficulty labels, challenge grading, proficiency-based fallback variants and AI assessment of learner ability.
- Task checkboxes/completion state, separate challenge progress, automatic skill completion, solution submission/evaluation, bookmarks and conversational coaching.
- Generation for arbitrary historical, Pending, Completed or excluded steps; generation on page visits; automatic regeneration after profile or goal changes.
- Replacing or editing historical exercises, full learner-profile snapshots, new goal/path versioning, additional learners and sharing.
- Background jobs, scheduled generation, new queues, frameworks, dependencies or mobile clients.
- Changes to deterministic prerequisite closure, path ordering, Held skill semantics or the existing protection against deleting the Active goal.

## Further Notes

This is the former Step 6, now Step 7 after the goal/path persistence prerequisite. D20 captures the agreed coaching direction; D19 supplies the parent identities and goal lifecycle. The catalog has 100 skills at specification time, and fallback content authoring/review makes the original three-hour estimate subject to re-estimation during ticket planning.

The coach mockup communicates layout. Its difficulty badge, task checkboxes, challenge-progress controls, solution submission and bookmark do not authorize those behaviors and are omitted under the agreed scope.

No challenge tables, fallback exercises, provider calls or tests have been implemented or run by publishing this specification. Implementation tickets must preserve the confirmed feature ownership, public test seams and owner-led manual UI verification.
