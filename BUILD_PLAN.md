# Expand Your Stack — Build Plan

**Target:** Complete the core hackathon solution within 24 hours.  
**Status:** Steps 1 and 2 implemented; Step 2 is ready for owner evaluation.
**Last updated:** 2026-12-14

Use this as the working plan. Check off items as they are completed. If the scope or a decision changes, update the relevant step and add a dated note under [Plan changes](#plan-changes).

## Locked decisions

- **Backend and primary stack:** Python 3.12 with FastAPI.
- **Browser UI:** Jinja templates, HTMX, and CSS. No TypeScript, React Native, or Flutter in the core build.
- **Persistence:** SQLite for one local demo learner, accessed through SQLAlchemy 2.x with Alembic-managed migrations. Store the database at `instance/app.db` and keep it out of Git.
- **Skill source:** the supplied [`skills.json`](skills.json), loaded as the catalog for skills and graph-backed search.
- **Agent provider:** OpenAI through the official Python SDK and Responses API. Read `OPENAI_API_KEY` and optional `OPENAI_MODEL` from the environment; default the model to `gpt-6-luna`.
- **Demo goal:** “Build a task-tracker REST API with Python/FastAPI,” starting from an editable JavaScript/TypeScript/React.js learner profile.
- **Skill prerequisites:** parent-child relationships in `skills.json` define prerequisites. Include the full ancestor chain when deriving the skills needed for a goal. A learner must have each prerequisite explicitly recorded in their profile; having a child skill does not implicitly satisfy its parent.
- **Core path order:** Python → API → REST API → FastAPI → SQL → SQLite → Docker. This is the initial ordered demo sequence, alongside prerequisites derived from the graph.
- **Goal requirements:** one current goal has an editable set of direct goal skills. On an actual goal-text change, the agent suggests replacement skills from `skills.json`; the learner can manually edit the saved set until the next text change. Goal requirements include the full graph ancestor chains, and held status comes from exact skill membership in the learner profile.
- **Requirement suggestion fallback:** seed the initial demo goal with the seven agreed skills without an LLM call. On later goal-text changes, reject malformed suggestions or any unknown skill ID as a whole. Fall back to the seven demo skills for the exact demo goal, otherwise match catalog skill names and derive ancestors; if there are no matches, keep the current requirement set and show a notice.
- **Goal scope:** support one learner goal in the current build. Defer multiple goals.
- **Deferred extension:** A Kotlin Android client is out of the 24-hour core. If pursued later, place it in `android/`, keep the existing repo, and first confirm it fits the assigned-stack rules. A mobile client will need a JSON API in addition to the v1 server-rendered interface.

## Build steps

### 1. Start the app and dashboard shell — 2 hours

- [x] Set up the Python dependency list for FastAPI, Uvicorn, Jinja2, form handling, SQLAlchemy, and the OpenAI SDK.
- [x] Create the FastAPI entry point and minimal SQLAlchemy engine for `instance/app.db`.
- [x] Create a `/health` route that reports database readiness with HTTP 200 or 503.
- [x] Create the base Jinja layout, branded empty dashboard, and CSS.
- [x] Serve a local HTMX asset so dashboard interactions do not depend on a CDN.
- [x] Add the local run instructions to the project README as the commands become known.

**Done when:** the app starts locally and the browser displays the dashboard shell.

### 2. Load the graph and persist the learner profile — 3 hours

- [x] Load skill IDs, names, and parent links from `skills.json`, preserving prerequisite relationships and full ancestor chains.
- [x] Create SQLAlchemy models and Alembic migrations for the single learner's free-text goal and profile skills, including proficiency level (Basic, Intermediate, Advanced, Expert) and nonnegative whole years of experience.
- [x] Seed an editable demo profile only when no learner profile exists: the task-tracker API goal, JavaScript at Intermediate / 2 years, TypeScript at Basic / 0 years, and React.js at Basic / 0 years. Do not overwrite edits on app restart.
- [x] Add profile editing for skills, levels, experience, and goal.

**Done when:** the profile displays graph-backed skills, can be edited, and survives a browser reload and app restart.

### 3. Implement graph-backed gap analysis — 3 hours

- [x] Seed the initial goal's direct skills with Python, API, REST API, FastAPI, SQL, SQLite, and Docker from the supplied graph; do not call the LLM during initial setup.
- [x] On an actual goal-text change, use the agent feature to suggest direct goal skills from the supplied catalog and replace the saved direct-skill set when the response is valid.
- [x] Reject malformed agent output and unknown catalog IDs as a whole, then use the deterministic fallback; preserve the current requirements with a visible notice if no fallback skills match.
- [x] Persist direct goal skills and manual additions/removals for the current goal; same-text saves and dashboard reloads must not invoke the agent.
- [x] Calculate gaps from selected goal skills and their full graph ancestor chains against exact skill IDs in the learner profile; a child skill does not implicitly satisfy its parent.
- [x] Show the full requirement subgraph, distinguish selected goal skills from derived prerequisites, and indicate held skills from exact learner-profile membership.
- [x] Add a skill search backed by the full `skills.json` catalog and controls to add or remove direct goal skills; keep an ancestor required while any selected skill depends on it.
- [x] Let the learner mark any missing requirement complete, in any order, by adding that exact skill to the learner profile at Basic / 0 years of experience.
- [x] Recalculate and display gaps immediately after profile or goal-requirement changes.

**Done when:** the learner can see the goal-requirement graph and held/missing state, edit selected goal skills, complete any missing skill, and see gaps update after changes.

### 4. Build the learning path and progress flow — 3 hours

- [ ] Render each effective goal requirement once in a prerequisite-first path. Preserve the seven-skill demo order where it applies; use alphabetical order to break ties for other eligible skills.
- [x] Derive completed state from exact skill membership in the learner profile; the completion action is delivered in Step 3.
- [ ] Mark held skills completed, the first unheld step active, and later unheld steps pending. This is guidance only; learners can complete skills out of order using the graph action.
- [ ] Show the next incomplete step after a completion and an all-complete state when none remain.
- [ ] When requirements change, keep profile-backed held state for retained skills, remove excluded steps, add new unheld steps as pending, and recalculate the next step. A skill removed from requirements but retained in the profile remains completed if added back later.
- [ ] Show an empty-path message with a link to skill search when no goal requirements are selected.
- [ ] Update affected profile, requirement, and path panels with feature-owned HTMX fragments; do not refresh the full page.

**Done when:** the learner can see the ordered path, status of every requirement, and next recommended step; graph completion and requirement/profile edits update all affected panels, and path changes persist through the existing goal and profile data.

### 5. Complete the visual dashboard — 3 hours

- [ ] Keep profile, goal/gaps, learning path/progress, and the agent action visible in one responsive dashboard.
- [ ] Use HTMX forms and partial responses for profile edits, graph search, requirement changes, and progress actions.
- [ ] Add clear empty, loading, success, and error states; keep the UI legible at demo screen-recording size.

**Done when:** the five capabilities can be followed on screen without using API documentation or a separate client.

### 6. Add the OpenAI learning coach and failure fallback — 3 hours

- [ ] Add a “Create a practice challenge” action for the next incomplete skill.
- [ ] Send only the current skills, goal, and next skill to OpenAI; return a short, contextual practice task in the dashboard.
- [ ] Handle missing credentials, timeout, provider/API errors, and empty output with a clearly labeled local fallback challenge.
- [ ] Keep the deterministic gap and progress logic in Python; the model provides coaching, not authoritative path state.

**Done when:** the live response changes the learner experience, and a simulated provider failure returns useful fallback guidance without breaking the dashboard.

### 7. Verify, document, and prepare the demo — 3 hours plus 4-hour buffer

- [ ] Verify profile edits persist after reload and app restart.
- [ ] Verify goal-change requirement suggestions, invalid/provider-failure fallbacks, manual add/remove, graph search, held/missing recalculation, and out-of-order completion.
- [ ] Verify path ordering, next-step behavior, and path-change behavior.
- [ ] Verify OpenAI success plus missing-key, timeout, error, and empty-response fallbacks.
- [ ] Finish the README with the stack and exact local setup/run instructions.
- [ ] Record decisions in [`.worklog/README.md`](.worklog/README.md) as they are implemented; tag relevant commits with `Decision: Dn` trailers and preserve Git history.
- [ ] Check that no API key, token, `.env` value, personal path, email, or account ID is committed or included in submitted logs.
- [ ] Rehearse a screen-only demo under three minutes covering profile → gaps → path → progress/path update → agent.
- [ ] Use the remaining four hours for integration fixes and demo rehearsal; do not start optional Kotlin work until all core acceptance items pass.

**Done when:** the local run guide works, the full five-capability walkthrough is reliable, and the submission materials are ready.

## Interfaces and behavior

The v1 product is a server-rendered browser app. Jinja returns complete pages; HTMX requests return page fragments. Keep business logic in Python services so a future JSON API can reuse it.

- `GET /` — dashboard.
- `GET /skills/search?q=...` — graph-backed skill suggestions.
- `PUT /profile` — save goal and profile skills; a changed goal text triggers requirement suggestions.
- `POST /goal/skills` — add or remove a graph skill from goal requirements.
- `POST /progress/{skill_id}` — complete a learning step and return the updated progress fragment.
- `POST /agent/practice` — request a practice challenge and return the result or fallback fragment.

The initial path order is fixed for the demo goal. Parent-child links in the skill graph define prerequisites, and the full ancestor chain is included. New unheld requirements enter the path as pending; any requirement already held in the profile is completed. Retained skills keep their completion state, and excluded requirements disappear from the path while remaining in the profile. Marking a step complete adds it to the learner profile at Basic / 0 years until edited.

## Acceptance walkthrough

1. Show the learner's current skills, levels, experience, and goal.
2. Show the missing skills derived from the graph and add or remove one requirement.
3. Show the learning path change to reflect that edit.
4. Complete a step and show the updated profile and next step.
5. Generate an OpenAI practice challenge; verify failure fallback separately with a simulated provider error.

## References

- Challenge requirements and submission rules: [`README.md`](README.md).
- Supplied graph: [`skills.json`](skills.json).
- Decision-log and commit-trailer rules: [`.worklog/README.md`](.worklog/README.md).
- [FastAPI templates guide](https://fastapi.tiangolo.com/advanced/templates/), [HTMX documentation](https://htmx.org/docs/), and the [OpenAI Python SDK](https://github.com/openai/openai-python).

## Plan changes

| Date | Change | Reason |
|---|---|---|
| 2026-12-12 | Initial plan recorded. | Lock the 24-hour core scope and provide a checklist for implementation and demo readiness. |
| 2026-12-13 | Move minimal SQLAlchemy engine setup and database-aware health check into step 1; keep models and Alembic migrations in step 2. | The owner chose for `/health` to report database readiness, so the engine must exist in the initial app shell. |
| 2026-12-14 | Use parent-child relationships in `skills.json` as prerequisite relationships when deriving goal skills and learning paths. | Graph relationships provide a deterministic prerequisite source instead of inferring prerequisites from an LLM or treating the graph as labels only. |
| 2026-12-14 | Keep Step 2 focused on the graph catalog and learner profile; seed editable defaults once and preserve explicit skill records. | Align persistence ownership with feature boundaries and make the demo usable without resetting learner edits. |
| 2026-12-14 | Record Step 1 as complete after the owner confirmed the manual browser walkthrough, and align progress-step defaults with the agreed Basic proficiency level. | Keep plan status and profile terminology accurate. |
| 2026-12-14 | Generate direct goal skills with the agent when the current goal text changes, preserve editable requirements, and move the completion action into Step 3; defer multiple goals. | Let the learner adapt requirements to free-text goals while keeping gap calculation and held status deterministic. |
| 2026-12-15 | Derive Step 4 path order and statuses from current goal requirements and exact profile membership; update affected dashboard panels with HTMX fragments. | Keep prerequisite order deterministic, avoid duplicate progress state, and follow the existing feature boundaries. |
