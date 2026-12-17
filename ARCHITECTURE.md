# Architecture

## 1. Overview

The application follows a **feature-first modular monolith** architecture using Python and FastAPI.

Each business capability owns its application logic, persistence operations, and feature-specific templates. Shared infrastructure provides database connectivity, configuration, and reusable presentation resources.

The architecture prioritises clear feature boundaries, maintainability, and simplicity appropriate to the hackathon scope.

## 2. Technology stack

| Concern               | Technology     |
| --------------------- | -------------- |
| Language              | Python 3.12    |
| Web framework         | FastAPI        |
| Templates             | Jinja2         |
| Browser interactions  | HTMX           |
| Styling               | CSS            |
| Database              | SQLite         |
| ORM                   | SQLAlchemy 2.x |
| Migrations            | Alembic        |
| AI integration        | OpenAI API     |
| Testing               | pytest         |
| Dependency management | uv             |

## 3. Project structure

```text
app/
├── main.py
│
├── core/
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   └── exceptions.py
│
├── features/
│   ├── health/
│   ├── dashboard/
│   ├── skill_catalog/
│   │   └── graph.py
│   ├── skill_profile/
│   ├── gap_analysis/
│   ├── learning_paths/
│   ├── progress/
│   └── agent/
│
└── shared/
    ├── templates/
    │   ├── base.html
    │   ├── layouts/
    │   └── components/
    │
    └── static/
        ├── css/
        ├── js/
        └── images/

alembic/
├── versions/
└── env.py

instance/
└── (local application data; ignored by Git)

tests/
├── conftest.py
└── features/
    ├── health/
    │   └── test_health.py
    ├── skill_catalog/
    │   └── test_graph.py
    └── skill_profile/
        └── test_skill_profile.py

docs/
├── domain/
├── specifications/
└── adr/

skills.json
alembic.ini
AGENTS.md
ARCHITECTURE.md
BUILD_PLAN.md
README.md
HACKATHON_INSTRUCTIONS.md
pyproject.toml
.worklog/
└── README.md
```

Create modules and supporting files as needed rather than introducing empty scaffolding prematurely.

## 4. Feature boundaries

Each feature owns its business logic and implementation details.

| Feature          | Responsibility                                                              |
| ---------------- | --------------------------------------------------------------------------- |
| `health`         | Expose application and database readiness over HTTP.                        |
| `dashboard`      | Own the home route, overview template and composition of feature views.     |
| `skill_catalog`  | Load and validate the skill taxonomy and expose graph prerequisite rules.   |
| `skill_profile`  | User skills, proficiency levels, experience and the active-goal reference.  |
| `goals`          | Own learner-owned goal records and lifecycle through public services.       |
| `gap_analysis`   | Identify missing skills by comparing profiles against target requirements.  |
| `learning_paths` | Generate ordered learning steps based on identified gaps and prerequisites. |
| `progress`       | Track completed steps, next actions and learning path changes.              |
| `agent`          | Provide LLM-powered assistance and contextual recommendations.              |

Features communicate through explicit service interfaces. Avoid direct dependencies on another feature's internal repositories or implementation details.

### Step 6 evolution (D19; migration and list slice implemented)

Step 6 introduces `goals` to own goal records, creation, activation and deletion. Skill profile retains learner skills and stores the active-goal foreign key. Gap analysis keeps requirement calculation and persistence, now scoped to a goal. Learning paths owns one persisted path per goal and durable step identities; ordering remains deterministic and progress continues to derive completion from current held skills.

The first slice migrates goal descriptions and direct requirement sets to goal ownership and adds the Goals list. The profile selects an owned goal through a composite foreign key. Initialized empty requirement sets remain persisted. Goal creation from Goals or Dashboard now preserves earlier goals and initializes the new requirements and active selection in one transaction. Unchanged saves preserve identity and manual requirements. Unmatched goals persist initialized empty requirements. Saved-goal activation changes the profile reference through an injected public profile setter, validates ownership through the public Goals service, and reuses saved requirements without provider dependencies. Durable path/step identities are persisted by learning_paths; deletion actions remain pending.

Paths reference goal records rather than goal-text snapshots. Removed requirements retain their step identities for history but are excluded from the current path; reintroduced requirements reuse those identities. Only inactive goals may be deleted, cascading through their requirements, paths and steps, and future agent-owned challenges/tasks. Learner skills and unrelated goals remain intact.

Goals owns HTTP dependency providers in its dependencies module, presentation types in schemas and rendering/error responses in responses. The Goals router only declares routes, receives inputs and delegates. Application composition in `main.py` binds the public profile reader, goal saver and requirement initializer on application state; Goals dependencies consume those bindings without importing skill profile or gap analysis. Dependency implementations do not live in `main.py`, and production wiring does not use dependency overrides. Skill profile coordinates its active selection and optional profile edits with the public goal-creation service and an injected requirement initializer, committing them together. Gap analysis supports staging initialization in that transaction; requirement initialization and individual edits stage effective path/step identities through the public learning_paths service before committing the requirements and identities together. Migration backfills all saved goals using the configured catalog; current views remain derived from requirements and Held skills. Cross-feature orchestration uses public services. Activating a saved goal reuses requirements without invoking the agent. Migration preserves the current goal, direct requirements, derived steps and held skills. Step 7 adds persisted practice challenges against the step identities; Step 6 does not add challenge generation.

## 5. Feature module conventions

A feature may contain:

```text
feature_name/
├── router.py
├── service.py
├── repository.py
├── models.py
├── schemas.py
├── providers/       # when a feature owns multiple external providers
├── services/        # when a feature has multiple application services
└── templates/
    └── feature_name/
```

Responsibilities:

- `router.py`: HTTP endpoints and HTMX responses.
- `service.py`: Business logic and orchestration.
- `repository.py`: Feature-specific database operations.
- `models.py`: SQLAlchemy models.
- `schemas.py`: Data validation and contracts.
- `providers/`: Feature-owned external provider interfaces and implementations when there is more than one provider. Keep a single provider module at feature root only while the feature has one provider.
- `services/`: Feature-owned application services when responsibilities are split across multiple service modules. Keep HTTP handling in `router.py`/`responses.py` and persistence operations in the feature repository.
- `templates/`: Feature-specific pages and partials.

Only introduce modules that the feature actually needs.

## 6. Shared infrastructure

### Core

`app/core/` contains application-wide technical infrastructure:

- Configuration and environment settings.
- Database engine and session management.
- Shared FastAPI dependencies.
- Application-level exceptions.

### Skill catalog

`app/features/skill_catalog/` owns the supplied `skills.json` taxonomy, its loading and validation, and the graph prerequisite rules. Other features consume its public interface instead of depending on implementation modules. Keep taxonomy data separate from user-specific skill records owned by `skill_profile`.

### Shared presentation

`app/shared/templates/` contains reusable layouts and components.

`app/shared/static/` contains global CSS, JavaScript and images. Shared CSS covers base styles, reusable components and the application layout.

Under D16, feature-specific styles and their media queries live in the owning feature's `static/css/` directory alongside its templates directory. Register each public static directory explicitly in FastAPI before the general shared static mount. The shared Jinja layout loads shared styles followed by all active feature styles on full page requests. HTMX navigation and fragments reuse those styles.

Feature-specific templates remain within their owning feature. Configure Jinja to discover both shared and feature template directories.

## 7. Database architecture

Use SQLite as the initial database, stored at `instance/app.db`. The database file is local runtime data and must be ignored by Git.

Use SQLAlchemy's 2.x ORM API for models, queries, relationships and sessions.

Shared database infrastructure owns:

- Engine creation.
- Declarative model base.
- Session factory and lifecycle.

Feature modules own their respective models and persistence operations.

Use Alembic for schema migrations. All feature models must be discoverable through Alembic's shared metadata configuration.

Use synchronous database sessions initially. Keep the database path independent of the process's working directory.

## 8. Application and presentation flow

`app/main.py` creates the FastAPI application, configures its lifespan and shared static files, and includes feature routers.

The `health` feature owns the `/health` HTTP route and response. It uses the shared database readiness dependency from `app/core/`.

FastAPI routers handle HTTP requests, validation and responses.

Business logic belongs in feature services, not routers.

Jinja renders full pages and reusable partials. HTMX handles browser interactions and partial page updates.

Step 5 design (D14) gives Dashboard, My Profile, Learning Path, Skill Gap Analysis and AI Learning Coach separate URLs in a shared Jinja layout. Each destination supports direct browser navigation and HTMX navigation. Feature-specific content stays with its owning feature.

Dashboard (D15) composes the overview from public skill profile, gap analysis and progress services. It reuses feature-owned panels and has no persistence of its own. Profile actions that return to the overview redirect to the home route.

Business services should remain independent of HTTP and presentation concerns. Feature-specific error response handlers live in their owning feature’s responses module. The application exception-handler module registers those handlers and owns only the generic application-error response.

## 9. Agent architecture

The agent integrates with the OpenAI API but does not own core business rules.

- Skill gap calculations remain deterministic.
- Learning path generation follows application-defined rules.
- Progress is maintained by application services.
- The agent can provide explanations, recommendations and contextual assistance.

Handle API failures, unavailable credentials, network errors and invalid responses gracefully.

Core functionality must remain usable when the LLM is unavailable.

Practice (D20) is owned by agent, including its separate skill-ID local catalog, challenge/task models, atomic repository saves and Coach presentation, with a Dashboard next-step preview. Practice orchestration lives separately from goal-suggestion services so progress and gap analysis can continue importing goal suggestions without cycles. Learning paths exposes retained step identity/context through public services; agent never looks up another feature's ORM records. Dashboard composes only the agent-owned next-step preview/link and does not query saved challenges. Coach owns exercise details, history and generation controls; normal and HTMX generation responses remain in Coach. Challenges reference the saved step ID and its durable incarnation, preventing attachment after integer ID reuse. Learning paths exposes the captured goal/path/step relationship for a fresh check before persistence; the capture transaction ends before external generation. Challenges cascade from saved steps; ordered tasks cascade from challenges. An injectable practice provider uses the existing OpenAI SDK and Responses API, configured through OPENAI_API_KEY and OPENAI_MODEL. It receives only held skill names, proficiency and experience, the current goal and Active skill. Orchestration validates structured content and bounds the provider attempt to 60 seconds with SDK retries disabled; missing credentials, timeout, provider failures and unusable output select the original skill’s local exercise with a persisted fallback reason. AI and local results share atomic persistence; storage failures remain recoverable errors. Context changes hide the returned result from the changed recommendation while retaining it against the original step; deleted parent identities cause discard. Coach practice forms provide pending and ten-second delayed feedback, with regeneration below the exercise. The local catalog covers all 100 supplied skills. Agent-owned history includes completed and excluded steps; Coach defaults to the Active step's latest exercise. Automated verification uses fake providers; actual timing and controls require owner manual verification.

Task tracking and Coach completion (D21) are implemented. Agent owns per-task done state, ordered task views, historical check editing and challenge eligibility. Task actions validate ownership and retained step incarnation before committing; failures roll back. A forward migration initializes existing tasks unchecked. Coach skill completion rechecks the current Active goal/step, original challenge identity and saved task checks within a short SQLite write transaction, then delegates to Progress's public completion service. No provider call occurs in that transaction. Success refreshes the full Coach workspace and canonical Coach URL; stale or failed actions do not complete another skill. Skill profile remains authoritative for held skills, and Path/graph completion remains independent of task checks. Dashboard composes only the next-step preview/link. This adds no feature boundary, dependency or architectural layer.

## 10. Testing

Use pytest and organise tests by feature.

Prioritise testing:

- Feature business logic.
- Skill graph operations.
- Gap analysis and learning path generation.
- Progress tracking and reconciliation.
- Database persistence.
- HTTP and HTMX behavior.
- Agent success and failure scenarios.

Use an isolated test database. Avoid requiring live OpenAI API calls in the default test suite.

## 11. Architectural principles

1. Prefer feature ownership over global technical-layer organisation.
2. Keep business logic independent of HTTP and presentation.
3. Share infrastructure, not feature-specific business logic.
4. Use explicit interfaces between features.
5. Keep deterministic functionality independent of LLM availability.
6. Avoid premature abstractions and unnecessary dependencies.
7. Preserve existing data and Git history.
8. Introduce architectural changes only when justified by actual requirements.

## 12. Future considerations

Potential future changes include PostgreSQL support, dynamic skill taxonomy management, additional agent capabilities and additional client interfaces.

These are not current implementation requirements.
