# Work log

Record the decisions that shaped your solution, and why you made them. Pick real choices you had to weigh, not every small step. Judges and reviewers read this alongside your code, demo and agent files.

Keep it short: a few lines per field is enough. Don't put your name or other personal details in this file.

## Linking decisions to your git history

Every decision must be traceable in your commits. Follow these three rules:

1. **Give each decision an ID**: `D1`, `D2`, `D3`, and so on, in the order you make them.
2. **Log it when you make it.** Add the entry to this file in the same commit as the first code that carries the decision out, or in an earlier commit. Don't write the log at the end.
3. **Tag every implementation commit** with one trailer per decision at the end of the message, e.g. `Decision: D4`.

Don't squash, rebase or force-push your history, because that removes the link between this log and your code.

Before submission, check trailers with `git log --grep="Decision: D4" --oneline` and decision history with `git log --oneline -- .worklog/README.md`.

## About your build

|                                 |                                        |
| ------------------------------- | -------------------------------------- |
| Stack you built in              | Python 3.12 with FastAPI (in progress) |
| Interface (API, CLI, UI, other) | Web UI: Jinja, HTMX, CSS               |
| Coding agent(s) and model(s)    | Codex (GPT-6)                          |
| LLM used in the agent feature   | OpenAI API (planned)                   |
| Extensions built, if any        | None yet; Kotlin Android deferred      |

## Decisions

### D1. Format the Markdown with VS Code Prettier

- **When:** 2026-12-12 (day 1)
- **Area:** documentation and tooling
- **Context:** I wanted the supplied Markdown files to use consistent table and list formatting.
- **Options considered:** keep the supplied formatting; run my VS Code Prettier formatter on the Markdown files.
- **Choice:** format the Markdown files with VS Code Prettier.
- **Why:** consistent formatting is easier to scan and maintain. The trade-off was a formatting-only diff across challenge files.
- **Agent's role:** I chose and ran the formatter in VS Code. The agent read the files but did not make this formatting change.
- **Commits:** `88dc679` (existing formatting commit; no decision trailer)
- **Looking back:** I would use Prettier again. I should have recorded the decision in the original commit.

### D2. Use a Python-first web stack with OpenAI for the agent feature

- **When:** 2026-12-13 (day 2)
- **Area:** architecture, interface, and agent setup
- **Context:** Python was the assigned build stack, and I wanted a visual UI for the five required capabilities plus an LLM feature, without making TypeScript the main implementation language.
- **Options considered:** use FastAPI with a separate React Native or Flutter client; use FastAPI with server-rendered Jinja templates, HTMX interactions, and CSS; use a Python UI framework. For the agent, use a local-only helper or call OpenAI.
- **Choice:** use Python 3.12 and FastAPI for application logic, Jinja for HTML, HTMX for browser interactions, CSS for styling, and OpenAI's API for the agent feature.
- **Why:** this keeps the application and UI centered on the assigned Python stack while still providing a visual experience; OpenAI enables a contextual LLM feature. The trade-offs are server-rendered UI constraints and requiring an API key/network for live agent responses, so the app also needs a failure fallback.
- **Agent's role:** the agent compared UI approaches and explained the options. I kept FastAPI, chose Jinja/HTMX/CSS over a TypeScript frontend, and selected OpenAI as the LLM provider.
- **Commits:** `107576d` (stack plan), `71c39b2` (local HTMX), `7cefe3d` (FastAPI/Jinja shell), `26043ce` (OpenAI Responses API for goal-skill suggestions). None has a `Decision: D2` trailer; `26043ce` has D8 and D10 trailers. Practice challenge generation remains unimplemented.
- **Looking back:** this is the right scope for the deadline. Keep the deterministic product logic in Python and add the OpenAI call with a tested fallback before considering a Kotlin extension.

### D3. Plan the build and establish a project-managed Python environment

- **When:** 2026-12-13 (day 2)
- **Area:** planning and tooling
- **Context:** I had a target to complete the project during the weekend and I wanted to turn the requirements into an ordered build and isolate the app's dependencies. The available Python was 3.9.6, below the current OpenAI SDK's supported version.
- **Options considered:** start coding with the available interpreter and plan as I go; define a timeboxed build plan and use uv-managed Python 3.12 with a project `.venv`.
- **Choice:** write `BUILD_PLAN.md`, pin Python 3.12 with uv, create `.venv`, and add the initial Python dependencies before starting application code.
- **Why:** the plan keeps the five required capabilities in scope, uv manages the project runtime, and `.venv` isolates packages. The trade-off was spending time on setup before building product features.
- **Agent's role:** the agent drafted the build plan and initially recommended Homebrew Python. I questioned the need for a shared interpreter and chose uv. I ran the environment commands one at a time and checked their output; the agent explained each step.
- **Commits:** `107576d`, `0d99ffd` (existing plan/setup commits; no decision trailers)
- **Looking back:** I would keep the uv setup and timeboxed plan. These entries are retrospective; future decisions will be logged with their implementation and tagged in the commit message.

### D4. Use a documented feature workflow with Matt Pocock's skills and TDD

- **When:** 2026-12-13 (day 2)
- **Area:** development process and agent guidance
- **Context:** I wanted to build the application while learning Python and make the AI engineering process visible and repeatable.
- **Options considered:** implement features directly from the build plan; use a consistent workflow that clarifies each feature, defines test seams, breaks work into vertical slices, and implements behavior test-first.
- **Choice:** use `grill-with-docs`, `to-spec`, `to-tickets`, TDD implementation, and `code-review` for each feature, with the workflow documented in `AGENTS.md`.
- **Why:** the sequence makes design and acceptance explicit before implementation, keeps slices verifiable, and gives each feature a red-green test loop and a final review.
- **Agent's role:** I installed Matt Pocock's skills and chose this sequence. The agent translated the agreed workflow and project-specific constraints into `AGENTS.md`.
- **Commits:** `e6ff127` (skills, skill lock, initial `AGENTS.md`, and this entry), `35b2fd3` (expanded `AGENTS.md`). These commits do not have `Decision: D4` trailers.
- **Looking back:** use the installed skill instructions as the detailed process reference and keep this project guidance focused on how they apply here.

### D5. Use SQLAlchemy and Alembic for SQLite persistence

- **When:** 2026-12-13 (day 2)
- **Area:** database architecture
- **Context:** the build plan called for direct `sqlite3` access, while the architecture specified SQLAlchemy and Alembic. The project needs one consistent persistence approach and a defined local database location.
- **Options considered:** use Python's built-in `sqlite3` directly with hand-managed schema changes; use SQLAlchemy for database access and Alembic for versioned schema migrations.
- **Choice:** use SQLAlchemy 2.x and Alembic with SQLite, storing the local database at `instance/app.db` and ignoring the database file in Git.
- **Why:** SQLAlchemy provides the agreed database access layer, while Alembic provides explicit, repeatable schema migrations. The trade-off is learning and maintaining those tools rather than issuing SQL directly through `sqlite3`.
- **Agent's role:** the agent explained the distinction and updated the architecture and build plan to match my choice.
- **Commits:** `35b2fd3` (architecture and persistence decision), `1233b15` (SQLAlchemy dependency), `7cefe3d` (SQLite engine), `8d4ce1c` (ORM models and Alembic migration). None has a `Decision: D5` trailer.

### D6. Make application health depend on SQLite readiness

- **When:** 2026-12-13 (day 2)
- **Area:** application behavior and operations
- **Context:** the initial app shell needs a health endpoint, and a successful response should indicate that the app can use its configured database.
- **Options considered:** report only that the web process is running; include a SQLite connectivity check in readiness.
- **Choice:** have `GET /health` return HTTP 200 when SQLite is reachable and HTTP 503 when it is unavailable. Set up the minimal SQLAlchemy engine in the app-shell step; keep models and migrations in the persistence step.
- **Why:** a readiness response that checks the database communicates whether the initial application dependencies are available. The trade-off is bringing minimal database setup into the first build step.
- **Agent's role:** the agent identified the sequencing dependency and asked me to choose; I chose database-aware readiness and HTTP 503 on failure.
- **Commits:** `7cefe3d` (implements the app shell, SQLite engine, and readiness endpoint; the commit does not include a `Decision: D6` trailer).

### D7. Use skill graph relationships as prerequisites

- **When:** 2026-12-14 (day 3)
- **Area:** domain model and learning-path behavior
- **Context:** the project needs a deterministic way to derive prerequisite skills for a goal. The supplied graph connects skills through parent-child relationships, while the build plan previously said not to assume every parent was a prerequisite.
- **Options considered:** treat graph links as taxonomy only and maintain prerequisite rules separately; use graph parent-child relationships as the prerequisite source.
- **Choice:** use parent-child relationships in `skills.json` as prerequisites, including each required skill's full ancestor chain. A child skill recorded in the learner profile does not implicitly satisfy its parent.
- **Why:** this makes the supplied graph a deterministic source for prerequisite structure and avoids relying on LLM inference. The trade-off is that graph relationships affect which skills appear as gaps and in what order, and each prerequisite must be explicitly represented in the profile.
- **Agent's role:** the agent surfaced the conflicting documentation and proposed the deterministic graph rule; the owner chose to use graph relationships as prerequisites for now.
- **Commits:** `8d4ce1c` (skill graph prerequisite implementation; no `Decision: D7` trailer).

### D8. Keep feature-owned behavior in feature modules

- **When:** 2026-12-14 (day 3)
- **Area:** feature boundaries and application composition
- **Context:** the `/health` route was declared in `app/main.py`, and the skill graph was placed in a proposed `app/domain/` layer. Both health behavior and skill taxonomy/prerequisite rules have clear feature owners under the feature-first architecture.
- **Options considered:** keep health routing in `main.py` and graph logic in a generic domain/shared module; move health routing to `health` and graph logic to a named `skill_catalog` feature, while retaining app composition in `main.py`.
- **Choice:** put the readiness route in `health`, and graph loading, validation, and prerequisite rules behind the public interface of `skill_catalog`. Keep database readiness in `core`, learner-specific records in `skill_profile`, and app construction/router registration in `main.py`.
- **Why:** these choices keep each capability's behavior with its owning feature, avoid establishing an ambiguous shared-domain layer, and preserve existing technical and presentation roles for `core` and `shared`.
- **Agent's role:** the owner requested the health route move and selected `features/skill_catalog` for the graph; the agent applied both under the same feature-ownership pattern.
- **Commits:** `8d4ce1c` (health and skill-catalog feature ownership; no `Decision: D8` trailer), `26043ce` (agent-owned suggestion provider and service; includes `Decision: D8`).

### D9. Give learner profile actions separate routes and typed skill entries

- **When:** 2026-12-14 (day 3)
- **Area:** profile API and service boundaries
- **Context:** one profile update handler handled saving, adding, and removing skills. It also kept each skill's ID, proficiency, and experience in parallel lists and converted service validation errors into HTTP responses.
- **Options considered:** keep the combined form handler and move its branches into helpers; give save, add, and remove separate routes, parse skill entries into a typed schema, and keep catalog checks in the profile service.
- **Choice:** use separate `PUT /profile`, `POST /profile/skills`, and `DELETE /profile/skills/{skill_id}` routes. Use a `Proficiency` enum and `SkillEntry` schema, inject the graph through a dependency, and handle profile errors once in app construction. Preserve the four existing proficiency levels, including Expert.
- **Why:** each route represents one learner action, skill attributes travel together as one validated entry, and the router no longer owns catalog or persistence rules. The trade-off is changing the save method from POST to PUT and requiring the HTMX interactions for the new action routes.
- **Agent's role:** the owner proposed the target boundaries and confirmed preserving Expert and graph validation for removal. The agent implemented the routes, schemas, dependencies, service functions, and tests.
- **Commits:** `65097ac` (separate profile routes, typed skill entries, and this decision entry; no `Decision: D9` trailer).

### D10. Use the agent to suggest editable goal skills

- **When:** 2026-12-14 (day 3)
- **Area:** gap analysis and agent behavior
- **Context:** the learner's free-text goal can change, while the supplied skill graph contains taxonomy and prerequisites but no goal-to-skill mappings.
- **Options considered:** maintain only curated goal mappings; infer skills from free text with an LLM and allow edits; let an LLM author both requirements and gap state.
- **Choice:** seed the initial demo goal's seven direct skills without an LLM call. When the current goal text actually changes, ask the agent to suggest direct goal skills from `skills.json`. Validate every returned ID, reject the entire result if malformed or unknown, and apply a valid result or deterministic fallback. Keep manual edits until the next goal-text change; if fallback matching finds nothing, preserve the current set and show a notice. Calculate prerequisite closure and held/missing state in application code.
- **Why:** the agent can adapt requirements to free-text goals while learners can correct unnecessary suggestions. Keeping graph closure and gap calculation deterministic avoids making product state depend on model output. The trade-off is an external call on goal changes and the need for fallback behavior.
- **Agent's role:** the owner chose LLM-generated goal skills with manual edits, strict catalog validation, and a deterministic fallback.
- **Commits:** `8f4e2be` (seeded and persisted initial goal skills; no `Decision: D10` trailer), `95cc1c7` (manual goal-skill search and editing; no `Decision: D10` trailer), `26043ce` (LLM suggestions, validation, and deterministic fallbacks; includes `Decision: D10`).

### D11. Deliver the completion action with gap analysis

- **When:** 2026-12-14 (day 3)
- **Area:** feature scope and learner progress
- **Context:** the initial plan placed marking a learning step complete in Step 4, after graph-backed gaps in Step 3.
- **Options considered:** keep completion in Step 4; move the completion action into Step 3 alongside the requirement graph and held-skill state.
- **Choice:** deliver the completion action in Step 3. A held skill is an exact skill entry in the learner profile; completing a missing requirement adds that skill at Basic / 0 years, and removing it from the profile makes it incomplete. Completion may happen out of prerequisite order. Multiple goals remain deferred.
- **Why:** this lets the learner interact with the requirement graph directly and keeps held state aligned with the profile's explicit skill records. The ordered learning path and next-step behavior remain in Step 4.
- **Agent's role:** the owner chose completion in Step 3, out-of-order completion, and profile membership as the held-state source.
- **Commits:** `b778dd1` (completion interaction and profile-backed held state; includes `Decision: D11`).

### D12. Keep learner-profile identity in skill profile

- **When:** 2026-12-15 (day 4)
- **Area:** feature boundaries and service interfaces
- **Context:** gap analysis used a hardcoded demo learner profile ID even though skill profile owns the learner record. This duplicated identity and coupled gap analysis to one database value.
- **Options considered:** keep the ID in gap analysis; move it to a shared constant; expose the persisted profile ID through skill profile's public service and view.
- **Choice:** skill profile returns the persisted learner profile ID from its public service and includes it in the profile view. Application startup and gap-analysis rendering pass that ID into gap analysis; gap analysis no longer owns a profile ID.
- **Why:** the feature that owns learner profiles also owns their identity, and other features can use that identity through its public interface. The single-learner scope remains unchanged.
- **Agent's role:** the owner requested this criterion while reviewing ticket 01; the agent implemented it through the established FastAPI and SQLite test seam.
- **Commits:** `96cc710` (profile-owned identity exposed through the profile service and used by gap analysis; includes `Decision: D12`).

### D13. Derive the learning path and next step from current requirements

- **When:** 2026-12-15 (day 4)
- **Area:** learning paths and progress
- **Context:** Step 4 needs a stable order and visible step states while goal requirements and profile skills can change.
- **Options considered:** persist a separate progress state for path steps; derive the current path and completion from the existing requirements and learner profile.
- **Choice:** include each effective goal requirement once, order prerequisites before dependent skills, then pick eligible skills by curriculum phase (Python before API, unclassified last) and alphabetize other ties. A profile-held skill is Completed, the first unheld step is Active, and later unheld steps are Pending. The next step is guidance, not a completion restriction. Keep the completion action in the requirement graph and update all affected dashboard panels with feature-owned HTMX fragments.
- **Why:** the skill profile remains the source of held state, while deterministic path generation recalculates naturally when requirements or profile skills change. This avoids a second progress record that could drift from the profile.
- **Agent's role:** the owner confirmed path ordering, statuses, interaction placement, and partial-update behavior; the agent checked them against `ARCHITECTURE.md` and the current implementation.
- **Change to D10:** the Step 4 spec added Automation Testing as the eighth direct skill for fresh seeds and exact-demo fallback so the path covers testing. QA comes from the graph. Preserve existing saved requirements. This clarification was added to the log during closeout.
- **Commits:** `ae99355` (spec and D13), `3d7c0a1` (demo seed and fallback), `690cc33` (ordering and progress), `323ce13` (dashboard updates), `04aab66` (Step 4 integration, regression coverage and closeout). None has a `Decision: D13` trailer.

### D14. Split ExpandStack into five linked views

- **When:** 2026-12-15 (day 4)
- **Area:** dashboard navigation and scope.
- **Choice:** the owner chose a shared shell with five addressable views over a single editing page. Keep the overview readable and give profile, path, graph and coach room for detail.
- **Trade-off:** detailed edits take an extra navigation step. Extend D13 by offering completion from both the path and graph through the same profile update. Graph selection is temporary and leaves the active step unchanged. Practice generation stays in Step 6.
- **Agent's role:** compared the reference with the app and proposed the split.
- **Commits:** `471874a` (Dashboard/My Profile navigation; includes `Decision: D14`), `0b4af66` (Learning Path view and completion), `e0dd01d` (Skill Gap Analysis view), `0e3217d` (graph selection), `a30ee70` (AI Learning Coach view). The latter four lack `Decision: D14` trailers.

### D15. Give the dashboard ownership of the overview

- **When:** 2026-12-15 (day 4).
- **Area:** feature boundaries.
- **Choice:** move the home route, overview template and composition into dashboard. Use public profile, gap analysis and progress services. Keep the shell shared.
- **Why:** keeping the overview in skill profile couples profile editing to every dashboard panel. A dedicated feature adds a small module and keeps each domain rule with its owner.
- **Agent's role:** proposed the extraction after the owner identified the missing ticket. The owner approved it before live metrics.
- **Commits:** `64041bc` (dashboard extraction), `8701ce8` (live metrics through dashboard composition). Neither has a `Decision: D15` trailer.

### D16. Keep feature styles with their templates

- **When:** 2026-12-15 (day 4)
- **Area:** presentation and static assets.
- **Choice:** split the global stylesheet into shared foundations, components and layout plus feature-owned CSS. Load them together on each full page.
- **Why:** the extra initial requests keep HTMX swaps styled without a bundler or client-side stylesheet loading. Feature changes can stay local.
- **Agent's role:** the owner proposed colocation and approved the split suggested by the agent.
- **Commits:** `7388452` (specification, architecture and D16), `259e9eb` (shared/feature CSS split and asset loading). Neither has a `Decision: D16` trailer.
- **Looking back:** Following the feature folder structure, colocating CSS is the better approach even if we expected very little styling

### D17. Format Jinja templates with djLint

- **When:** 2026-12-15 (day 4)
- **Area:** development tooling.
- **Choice:** use djLint’s Jinja profile with two-space indentation for HTML on save in VS Code. Keep Prettier for standalone CSS and JavaScript.
- **Why:** Prettier’s HTML formatter rewrote a Jinja comparison and broke the dashboard. A template-aware formatter adds a development dependency but avoids maintaining individual formatting exceptions.
- **Agent's role:** the owner added and configured djLint. The agent verified the settings and recorded the decision.
- **Commits:** `0e74a67` (djLint dependency, Jinja configuration, editor settings and D17). No `Decision: D17` trailer.
- **Looking back:** Jinja Formatting should have been configured alongside prettier from the start

### D18. Manage profile skills individually

- **When:** 2026-12-16 (day 5)
- **Area:** My Profile.
- **Choice:** use a responsive skills table, live profile summaries and individual add, edit and removal dialogs. Keep goal editing on Dashboard. Limit search to the Add Skill catalog picker and omit sorting controls.
- **Why:** individual saves protect unrelated entries. The mockup’s per-skill percentages have no basis in the held-skill model. Goal progress remains based on exact skill membership.
- **Agent's role:** compared the mockup with the domain rules. The owner approved the design with table search and sorting excluded.
- **Commits:** `b6f06cc` (profile specification and design), `b7f52ce` (individual skill editing, summaries, table and dialogs), `c5c6c8c` (D18 worklog entry). None has a `Decision: D18` trailer.
- **Looking back:** The approach to manage Skill individually in it's own page offers the better user experience.

### D19. Establish persisted goals and learning paths before practice history

- **When:** 2026-12-16 (day 5)
- **Area:** goal management, persistence and delivery order.
- **Context:** Retaining generated challenges per step requires durable path context beyond the current mutable profile goal.
- **Options considered:** Save goal text on each path; introduce owned goals and an active-goal reference on the profile; keep a single mutable goal.
- **Choice:** Add goal management as Step 6 before coaching in Step 7. Goals own paths; the learner profile selects an active goal. A changed goal creates a new goal and path and preserves the previous goal. Provide a Goals sidebar view to list, add and activate goals. Only inactive goals can be deleted, cascading through requirements, paths, steps and future challenges/tasks. Goals owns lifecycle; learning_paths owns path/step persistence. Saved-goal activation reuses requirements without an LLM call and recalculates completion from current held skills. New goals use existing suggestions/fallbacks, saving an empty set with a notice if no skills match. Retain and reuse removed step identities. Migrate existing data; verify public HTTP/HTMX behavior and migration with isolated SQLite/fake providers; UI checks are manual.
- **Why:** Stable goal and step identities support retained challenge history and revisiting earlier goals. This expands scope and requires a migration and architecture update; estimate after specification.
- **Agent's role:** Explained current tables and proposed relationships. The owner requested goal normalization and a separate prerequisite feature. The owner confirmed ownership, inactive-only cascading deletion, saved-goal activation, requirement initialization, step retention, migration and public test seams. This extends D10/D11’s single-goal scope and D13’s derived-only path storage; ordering and profile-backed completion remain unchanged.
- **Commits:** `210dd89` (ticket 01 migration and list), `0cd0c39` (ticket 02 creation). `4a8f449` (ticket 03 activation). `95f61d5` (ticket 04 path/step identities). All five implementation tickets are complete; ticket 05 deletion is implemented and reviewed, with 178 tests passing before its final CSS-only correction and four deletion tests passing afterward. Ticket 05 remains uncommitted and needs a `Decision: D19` trailer when committed. Manual UI verification remains pending.
- **Looking back:** Goal Should have been persisted from the get-go

### D20. Retain contextual practice with skill-specific local fallbacks

- **When:** 2026-12-16 (day 5)
- **Area:** Step 7 coaching and practice history.
- **Context:** Learners need a concrete starting exercise for the active skill and useful coaching when the provider is unavailable.
- **Options considered:** Extend goal suggestions; generate contextual practice; add conversational coaching. For fallback, use general templates or author a skill-specific exercise for every catalog skill.
- **Choice:** Generate explicitly from Dashboard or AI Learning Coach using held skills, proficiency, experience, goal and active skill. Save every challenge and ordered task against its originating step. Include title, contextual introduction, 3–5 tasks, expected outcome and estimated duration; omit difficulty grading. Author and review one local exercise per catalog skill in a separate agent-owned catalog, keyed by skill ID; persist local results through the same challenge/task structure. Allow 60 seconds with delayed feedback after 10 seconds.
- **Why:** Skill-specific content provides meaningful offline practice across the catalog. The trade-off is authoring and reviewing 100 exercises; no proficiency-based variants are required. Historical content remains unchanged as the profile evolves.
- **Agent's role:** Compared agent experiences and explained the fallback lookup. The owner chose retained history and full fallback coverage, removed difficulty, and confirmed history links from steps plus a coach history list including completed/excluded steps. Generation remains for the active step; goal switching selects that goal’s history. In-flight results stay with the original step and do not replace a changed recommendation; discard results if the original goal was deleted.
- **Verification:** Tickets 01–02 implement saved local practice for nine demo skills and contextual AI generation with deterministic fallback. Ticket 03 implements retained goal/step history, selected older detail, completed/excluded/reintroduced steps and current Active-step default selection. Focused agent/progress tests: 59 passed; final full suite: 223 passed with 3 known Goals baseline failures (unchanged-save/fresh-list text counts and active-goal delete markup). Public HTTP/HTMX and schema checks cover atomic saves, restart, cascades, ID reuse, failures and in-flight changes. Final Specification and Standards rereviews report zero remaining findings; app Pyright, relevant djlint and diff checks pass. The ID-reuse, normal Dashboard in-flight completion and history-read storage-failure regressions demonstrated red → green; this does not establish that evidence for every earlier test. Ticket 04 completes all 100 skill-specific local exercises. Post-implementation verification: 124 focused tests passed, including all catalog skills without credentials and restart plus 13 representative provider failures; full suite: 336 passed with the same 3 Goals baseline failures. Independent qualitative review of all 91 new exercises and Standards/Specification reviews found no issues; app type and whitespace checks pass. The owner explicitly requested implementation before verification, without TDD or Git-tree inspection before implementation. Owner manual UI checks and live API demonstration remain pending; D21 task/Coach/Dashboard follow-ups remain open.
- **Commits:** `35914a1` records the agreed specification and tickets; `30043d8` implements ticket 01; `99f0a17` implements ticket 02. Ticket 04 implementation remains uncommitted; its implementation commit needs a `Decision: D20` trailer when authorized.
- **Looking back:** While Having a pre-generated solution might not be the most practical solution for a large number of skills, in this case it can serve as a useful fallback for the 100 skills we have currently

### D21. Keep Dashboard concise and track practice tasks in Coach

- **When:** 2026-12-16 (day 5)
- **Area:** coaching interaction and task completion.
- **Context:** The owner wants Dashboard to link to Coach and learners to track exercise tasks and complete a skill without leaving Coach.
- **Options considered:** Keep generation and exercise details on both surfaces with instruction-only tasks; use a Dashboard preview and dedicated Coach workspace with persisted task completion.
- **Choice:** Dashboard shows the compact next-step card linking to Coach, without generation controls or challenge details. Coach offers explicit initial generation and a bottom regeneration icon with an accessible label. Confirm regeneration in a modal that explains a new challenge and tasks will be generated while the current challenge and task checks remain in history. Scope the Practice history table to the displayed challenge's skill in the selected goal, defaulting to the Active step; path-step history links let learners inspect other skills. Save each task's checkbox state across refresh, restart and historical review. Regeneration retains the previous challenge and its checks, creating a new challenge with unchecked tasks. Checking every task reveals an explicit Mark skill complete action in Coach; existing Path and graph completion remain available without this task requirement. This revises D20's two-surface generation and instruction-only scope.
- **Why:** A concise Dashboard leads into a focused practice workspace, while saved checkboxes let learners resume an exercise. Task completion and skill completion remain distinct.
- **Agent's role:** Inspected current coaching, persistence and progress behavior and identified the earlier scope conflict. The owner confirmed persistence, Coach-only completion gating, explicit initial generation and retained regeneration history. The owner also confirmed editable historical checks without reversing held skills; server-enforced completion only for the current Active step using any of its fully checked challenges; default Coach display scoped to that Active step; next-step guidance without automatic generation after completion; and unchecked defaults for existing tasks, preserving held skills. Reject stale completion actions after a goal or step change. The specification and tickets 05–07 now implement this design; owner manual verification remains pending.
- **Verification:** Tickets 05–07 implement the compact Dashboard, dedicated Coach controls, historical task checks and explicit skill completion. Ticket 07 revalidates current goal/step, parent identity and saved checks in the same short write transaction as Progress completion; it stays in Coach with refreshed progress and no provider call. Post-implementation checks: 20 completion cases pass; final full suite 372 passed with the same 3 known Goals baseline failures. Cases cover stale/concurrent edits, older challenges, rollback and unchanged Path/graph behavior. App Pyright, template lint and whitespace checks pass; independent Standards and Specification reviews found no issues. Followed the owner's explicit exception: no TDD or Git-tree inspection before implementation. Actual browser interaction verification remains pending.
- **Commits:** Ticket 07 implementation remains uncommitted; its implementation commit needs a `Decision: D21` trailer when authorized.
- **Looking back:** This should Make it easier to see and complete practice in one place

### D22. Add AI-generated readiness quizzes to AI Learning Coach

- **When:** 2026-12-17
- **Area:** agent coaching and learning-path readiness.
- **Context:** Learners can practice a Learning path step and explicitly mark it complete, but have no structured assessment to help judge readiness for its Skill.
- **Options considered:** Keep practice challenges as the only Coach activity; add an AI-generated readiness quiz with a local fallback; add an AI-only quiz with a clear recoverable error when generation fails.
- **Choice:** Add an optional AI-generated quiz for the current Active step. Generate 20 multiple-choice questions in one request, five each at Basic, Intermediate, Advanced and Expert. Present one question per page and keep draft answers in browser session storage. Score and define readiness deterministically in the application (70% overall and 60% at every level). A passing result can offer the existing explicit completion action but never updates the Learner profile automatically. Preserve quizzes and submitted results with the durable Learning path step; show the history table for the displayed quiz's skill across goals, defaulting to the Active step and following a selected historical quiz. Confirm regeneration in a modal explaining that a new quiz becomes current while the existing quiz and submitted result remain in history. On provider failure or invalid output, show a clear error and save no quiz; do not use fallback quiz content.
- **Why:** The quiz gives learners a structured readiness signal while retaining application-owned scoring and learner-controlled completion. Keeping results with durable steps preserves useful assessment history as goals and progress change. The trade-off is an external provider dependency for quiz creation and additional persistence/UI behavior; a failed request cannot provide an offline quiz.
- **Agent's role:** Interviewed the owner through `grill-with-docs`, recorded the domain terms, synthesized the feature spec and proposed vertical slices. The owner approved the design, test seam, ticket breakdown and direct-current-branch implementation. The approved public seam is FastAPI TestClient with isolated SQLite and an injected fake quiz provider; no headless browser check is required, and the owner will verify the UI manually.
- **Verification:** Ticket 01 adds AI generation, validation and atomic quiz/question persistence. Ticket 02 adds one-question navigation and browser-temporary answers with confirmed incomplete submission. Focused tests and the agent test suite passed; manual browser verification remains pending. Further ticket implementation is in progress.
- **Commits:** No implementation commit yet. Add `Decision: D22` to commits implementing this decision.
- **Looking back:** Quizzez allows us offer more than just suggested tasks.

### D23. Prepare goal suggestions outside the SQLite write transaction

- **When:** 2026-12-17
- **Area:** goal creation and requirement persistence.
- **Context:** A slow suggestion call ran after the new goal row had been flushed, holding a SQLite write lock. A concurrent goal save then failed with the recoverable 503.
- **Options considered:** Keep the provider call inside the transaction and rely on retries; prepare catalog suggestions before writes; serialize goal submissions.
- **Choice:** Release the request's read transaction, prepare suggestions first, then persist the goal, requirements, learning path and active selection together in one short database transaction.
- **Why:** This preserves atomic persistence while keeping provider latency outside SQLite's lock window. Concurrent valid goal submissions can both complete.
- **Agent's role:** Built a concurrent TestClient reproducer. It failed before the fix with a 503 on the second save, then passed for both Dashboard and Goals after separating suggestion preparation from persistence.
- **Verification:** Nine focused tests pass, including both concurrent submission paths, successful suggestions, and unchanged-goal behavior. A single isolated broad-goal request using the configured provider also returned successfully (303) in 9 seconds.
- **Commits:** Implementation is uncommitted. Add `Decision: D23` to its commit.
- **Looking back:** External provider latency should not hold a database write lock.
