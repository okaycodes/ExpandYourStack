# Expand Your Stack — Build Plan

**Target:** Complete the core hackathon solution within 24 hours.  
**Status:** Steps 1 through 4 implemented. The owner accepted Step 4 on 2026-12-15.
**Last updated:** 2026-12-16

Use this as the working plan. Check off items as they are completed. If the scope or a decision changes, update the relevant step and add a dated note under [Plan changes](#plan-changes).

## Locked decisions

- **Backend and primary stack:** Python 3.12 with FastAPI.
- **Browser UI:** Jinja templates, HTMX, and CSS. No TypeScript, React Native, or Flutter in the core build.
- **Persistence:** SQLite for one local demo learner, accessed through SQLAlchemy 2.x with Alembic-managed migrations. Store the database at `instance/app.db` and keep it out of Git.
- **Skill source:** the supplied [`skills.json`](skills.json), loaded as the catalog for skills and graph-backed search.
- **Agent provider:** OpenAI through the official Python SDK and Responses API. Read `OPENAI_API_KEY` and optional `OPENAI_MODEL` from the environment; default the model to `gpt-6-luna`.
- **Demo goal:** “Build a task-tracker REST API with Python/FastAPI,” starting from an editable JavaScript/TypeScript/React.js learner profile.
- **Skill prerequisites:** parent-child relationships in `skills.json` define prerequisites. Include the full ancestor chain when deriving the skills needed for a goal. A learner must have each prerequisite explicitly recorded in their profile; having a child skill does not implicitly satisfy its parent.
- **Core path order:** Always place prerequisites before dependent skills. Among eligible skills, order by learning-path phase: Foundations (Python before API), API design (REST API), Framework (FastAPI), Persistence (SQL and SQLite), Testing (QA and Automation Testing), then Packaging/deployment (Docker). Alphabetize other ties within a phase and place unclassified skills after mapped skills, alphabetically. Phases order the path; they are separate from graph prerequisites.
- **Goal requirements:** each saved goal has its own editable set of direct goal skills. Saving different goal text creates and activates a new goal, initializes its skills through agent suggestions and preserves the previous goal. Unchanged saves preserve manual selections without an agent call. Goal requirements include the full graph ancestor chains, and held status comes from exact skill membership in the learner profile.
- **Requirement suggestion fallback:** seed the initial demo goal with Python, API, REST API, FastAPI, SQL, SQLite, Docker, and Automation Testing without an LLM call; QA is a graph-derived prerequisite. On later goal-text changes, reject malformed suggestions or any unknown skill ID as a whole. Fall back to those same eight direct skills for the exact demo goal, otherwise match catalog skill names and derive ancestors; if there are no matches, save the new goal with initialized empty requirements and show a notice, preserving requirements on previous goals.
- **Goal scope:** Step 6 introduces persisted goals for the single learner, with one active goal selected by the profile. Creating a different goal preserves the previous goal and its path. Goal management precedes persisted practice challenges in Step 7. Goals owns goal lifecycle, and learning paths owns durable path and step identities (D19).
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

- [x] Seed the initial goal's direct skills with Python, API, REST API, FastAPI, SQL, SQLite, Docker, and Automation Testing from the supplied graph. Step 4 added Automation Testing for fresh setups only. Derive QA from the graph and skip the LLM during initial setup.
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

- [x] Render each effective goal requirement once in a prerequisite-first path. Order eligible skills by the agreed learning-path phases, with Python before API in Foundations, alphabetically break other ties within a phase, and place unclassified skills after mapped skills. Show a flat list without phase headings.
- [x] Derive completed state from exact skill membership in the learner profile; the completion action is delivered in Step 3.
- [x] Mark held skills completed, the first unheld step active, and later unheld steps pending. This is guidance only; learners can complete skills out of order using the graph action.
- [x] Show the next incomplete step after a completion and an all-complete state when none remain.
- [x] When requirements change, keep profile-backed held state for retained skills, remove excluded steps, add new unheld steps as pending, and recalculate the next step. A skill removed from requirements but retained in the profile remains completed if added back later.
- [x] Show an empty-path message with a link to skill search when no goal requirements are selected.
- [x] Update affected profile, requirement, and path panels with feature-owned HTMX fragments and events; keep regular form submissions on redirects.

**Done when:** the learner can see the ordered path, status of every requirement, and next recommended step; graph completion and requirement/profile edits update all affected panels, and path changes persist through the existing goal and profile data.

### 5. Build the BeyondStack dashboard and detail views — original estimate 3 hours

- [x] Give dashboard ownership of the home route, overview template and cross-feature composition before adding live metrics.

- [ ] Match the supplied desktop reference closely and adapt it for smaller screens. Use BeyondStack and “Expand your capabilities”. Omit the header avatar and notification bell.
- [ ] Provide Dashboard, My Profile, Learning Path, Skill Gap Analysis and AI Learning Coach in one shared layout. Give each view a URL, normal links and HTMX navigation.
- [ ] Show the current goal, live progress metrics, coach preview, learning path and interactive requirement graph on the dashboard. Draw prerequisite edges from the catalog and retain Step 4 completion rules.
- [x] Count all profile skills as current skills and all unheld requirements as skills to learn. Show held requirements divided by all requirements, including prerequisites, rounded to the nearest whole percent. Show 0% for an empty set.
- [ ] Open Edit goal in a modal with Save and Cancel. Explain that changing the goal regenerates requirements. Preserve the suggestion and fallback rules and refresh affected panels on save.
- [ ] Preview up to five ordered steps, keeping the active step visible with up to two preceding completed steps where possible. Link to the full path. Omit skill descriptions throughout.
- [ ] Default graph selection to the active step. Selecting a node opens its name, held status, direct or derived role and prerequisite relationships. Keep the recommendation unchanged. Link the expand control to Skill Gap Analysis for requirement edits.
- [ ] Allow completion of any missing requirement from the graph or learning path using the existing Basic / 0 years action, including out-of-order completion.
- [ ] On small screens collapse the sidebar and stack the goal, metrics, coach, path and graph in that order. Keep graph labels legible.
- [ ] Show the coach interface for the active step. Step 7 delivers challenge generation, difficulty, duration and offline fallback.
- [ ] Use HTMX forms and partial responses for profile edits, graph search, requirement changes, and progress actions.
- [ ] Add clear empty, loading, success, and error states; keep the UI legible at demo screen-recording size.

**Done when:** the learner can navigate all five views, edit their profile and requirements, see progress update, and identify the active step in the coach interface. Verify challenge generation in Step 7.

### 6. Persist goals and learning paths, and manage the active goal — estimate pending specification

**Status:** design in progress; not implemented. This extends the earlier single-goal scope and derived-only path storage decisions.

- [ ] Introduce persisted goals owned by the learner, and an active-goal foreign key on the learner profile. Preserve the existing goal and requirements through migration.
- [ ] Give learning paths and steps durable identities. Link each path to its goal rather than storing goal text as a substitute for that relationship. Keep ordering and profile-backed completion deterministic.
- [ ] Scope direct goal skills to their owning goal.
- [ ] Add a Goals sidebar destination listing saved goals, with actions to create a goal or activate a previous goal.
- [ ] Saving different goal text creates a new goal and path, makes the new goal active, and preserves the previous goal.
- [ ] Initialize new goals through existing requirement suggestions and deterministic fallbacks. If no suggestion or fallback matches, save an empty set with a notice; do not copy another goal’s requirements.
- [ ] Activate saved goals without an LLM call, reuse their saved requirements and recalculate completion from current held skills across all views.
- [ ] Retain removed steps for history, exclude them from the current path and reuse their identities when required again.
- [ ] Allow confirmed deletion of inactive goals only, cascading through direct requirements, paths and steps, and future challenges/tasks. Preserve learner skills and other goals. Defer archive/restore.
- [ ] Verify through public HTTP/HTMX routes with isolated SQLite and fake providers, plus a migration test against the existing schema. The owner performs manual UI verification.
- [ ] Use goals for goal records and lifecycle, learning_paths for paths and steps, and skill_profile for learner skills and the active-goal reference. Specify public interfaces and tickets before implementation.

**Done when:** the learner can create and switch between saved goals without losing their requirements or path identities, existing learner data survives migration, and persisted steps can serve as parents for Step 7 challenge history. Detailed acceptance criteria await the feature specification.

### 7. Add the OpenAI learning coach and failure fallback — original estimate 3 hours; re-estimate after specification

**Blocked by:** Step 6 goal, path and step persistence.

- [ ] Add a “Create a practice challenge” action for the next incomplete skill from Dashboard and AI Learning Coach.
- [ ] Persist every generated challenge against its learning-path step and retain its related tasks for later viewing. History navigation and fallback coverage remain to be specified.
- [ ] Send only the current skills, goal, and next skill to OpenAI; return a short, contextual practice task in the dashboard.
- [ ] Handle missing credentials, timeout, provider/API errors, and empty output with a clearly labeled local fallback challenge.
- [ ] Keep the deterministic gap and progress logic in Python; the model provides coaching, not authoritative path state.

**Done when:** the live response changes the learner experience, and a simulated provider failure returns useful fallback guidance without breaking the dashboard.

### 8. Verify, document, and prepare the demo — 3 hours plus 4-hour buffer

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

Path order is prerequisite-first, then by the agreed learning-path phase priorities; the phase mapping is separate from `skills.json` prerequisites. The fresh demo goal has eight direct requirements, including Automation Testing, with QA derived as its prerequisite. New unheld requirements enter the path as pending; any requirement already held in the profile is completed. Retained skills keep their completion state, and excluded requirements disappear from the path while remaining in the profile. Marking a step complete adds it to the learner profile at Basic / 0 years until edited. Profile, requirement, and path panels refresh through owner-rendered HTMX fragments and events.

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

<!-- prettier-ignore -->
| Date | Change | Reason |
|---|---|---|
| 2026-12-12 | Initial plan recorded. | Lock the 24-hour core scope and provide a checklist for implementation and demo readiness. |
| 2026-12-13 | Move minimal SQLAlchemy engine setup and database-aware health check into step 1; keep models and Alembic migrations in step 2. | The owner chose for `/health` to report database readiness, so the engine must exist in the initial app shell. |
| 2026-12-14 | Use parent-child relationships in `skills.json` as prerequisite relationships when deriving goal skills and learning paths. | Graph relationships provide a deterministic prerequisite source instead of inferring prerequisites from an LLM or treating the graph as labels only. |
| 2026-12-14 | Keep Step 2 focused on the graph catalog and learner profile; seed editable defaults once and preserve explicit skill records. | Align persistence ownership with feature boundaries and make the demo usable without resetting learner edits. |
| 2026-12-14 | Record Step 1 as complete after the owner confirmed the manual browser walkthrough, and align progress-step defaults with the agreed Basic proficiency level. | Keep plan status and profile terminology accurate. |
| 2026-12-14 | Generate direct goal skills with the agent when the current goal text changes, preserve editable requirements, and move the completion action into Step 3; defer multiple goals. | Let the learner adapt requirements to free-text goals while keeping gap calculation and held status deterministic. |
| 2026-12-15 | Derive Step 4 path order and statuses from current goal requirements and exact profile membership; update affected dashboard panels with HTMX fragments. | Keep prerequisite order deterministic, avoid duplicate progress state, and follow the existing feature boundaries. |
| 2026-12-15 | Complete Step 4 with prerequisite-first phase ordering, Automation Testing in fresh demo requirements, profile-backed path states, and owner-rendered HTMX panel updates. | Reflect the approved learning sequence and keep the profile, requirement graph, and path synchronized. |
| 2026-12-15 | Expand Step 5 into the BeyondStack overview and four detail views (D14). | Keep the overview legible while giving the interactive graph and editing tools dedicated space. |
| 2026-12-15 | Extract the overview into the dashboard feature before live metrics (D15). | Keep profile editing independent of dashboard composition. |
| 2026-12-16 | Insert goal management and durable path/step identities as Step 6; move coaching to Step 7 and delivery verification to Step 8. | The owner chose retained per-step practice history and normalized goal relationships. Goal management is a separate prerequisite feature; deletion and lifecycle details remain open. |
