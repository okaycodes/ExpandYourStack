# App Shell and Dashboard

**Status:** ready-for-agent

## Problem Statement

The project has its runtime environment and technology choices, but no running web application yet. The owner needs an initial browser experience that demonstrates the FastAPI, Jinja, HTMX, and CSS stack and can grow into the five required capabilities. The app also needs a readiness endpoint that reports whether its SQLite database is reachable.

## Solution

Create the initial FastAPI application with a branded dashboard at `/` and a database-aware health endpoint at `/health`. The dashboard is a calm, light learning workspace with restrained green or blue accents, readable cards, and clear visual hierarchy. Its first version contains a simple header and a centered empty state, without navigation or feature placeholders.

The health endpoint checks SQLite connectivity through SQLAlchemy. It reports HTTP 200 when the database is reachable and HTTP 503 when it is not. The minimal SQLAlchemy engine and the `instance/app.db` location are part of this first feature; ORM models and Alembic migrations remain in the persistence feature.

## User Stories

1. As the project owner, I want to start the app locally and open it in a browser, so that I can see the project running as a web application.
2. As a visitor, I want the page to identify itself as “Expand Your Stack,” so that I understand which application I am using.
3. As a visitor, I want a calm, readable learning-workspace layout, so that the interface feels intentional and can support future learning features.
4. As a visitor, I want to see the message “Your workspace is being set up. Profile and learning-path tools will appear here as they’re added,” so that I understand this is an initial shell and what capabilities are planned.
5. As a visitor, I want the initial page to avoid navigation to features that do not exist yet, so that I am not presented with nonfunctional controls.
6. As an operator, I want `GET /health` to report HTTP 200 when SQLite is reachable, so that I can tell the app and its database are ready.
7. As an operator, I want `GET /health` to report HTTP 503 when SQLite cannot be reached, so that an unavailable database is not reported as ready.
8. As a developer, I want the SQLite database to use the agreed `instance/app.db` location independently of the process working directory, so that local startup is predictable.
9. As a developer, I want the instance directory to be available when the database engine connects, so that a fresh checkout can start without manual directory setup.
10. As a developer, I want the database file to remain ignored by Git, so that local runtime data is not committed.

## Implementation Decisions

- Use the existing Python 3.12, FastAPI, Jinja2, HTMX, CSS, SQLAlchemy 2.x, and SQLite stack.
- Serve the dashboard as a Jinja-rendered page from the root route. Keep the layout simple: branded header, centered empty state, no navigation, and no feature placeholders.
- Use the locally vendored HTMX asset already present in the repository; do not rely on a CDN.
- Add a minimal SQLAlchemy engine and database connectivity check. A successful check runs a trivial query; database connection failures produce a not-ready response.
- Resolve the database location independently of the current working directory and ensure its parent directory exists before connecting.
- Keep ORM models, schema creation, and Alembic migrations out of this feature. They belong to the later persistence work.
- Keep business feature logic out of the app shell. Profile, gap analysis, learning path, progress, and agent behavior are not implemented here.

## Testing Decisions

- Test through FastAPI's HTTP interface using `TestClient`, the highest useful public seam for this feature.
- Verify the dashboard response status and rendered HTML, including the product name and agreed empty-state copy.
- Verify `/health` returns HTTP 200 for a reachable test database and HTTP 503 when its database check fails. Override the database check in the test app to simulate failure without relying on filesystem permission behavior.
- Use an isolated test database; do not connect tests to the developer's `instance/app.db`.
- Tests should assert externally visible response behavior, not template filenames, internal function calls, or SQLAlchemy implementation details.
- No existing app or test patterns are present in the repository; these will establish the initial HTTP-test pattern.

## Out of Scope

- User accounts, authentication, and multiple learner profiles.
- Skill graph loading, profile editing, gap analysis, learning paths, and progress tracking.
- OpenAI integration or practice challenge generation.
- ORM models and Alembic migrations.
- Sidebar navigation, feature placeholder cards, mobile application, or deployment configuration.

## Further Notes

- The database-aware health check pulls only the minimal SQLAlchemy engine setup forward from the persistence step. The build plan should reflect this sequence change before implementation is considered complete.
- The test client requires an HTTP test dependency if it is not already provided by the installed FastAPI dependencies; add it as a development dependency if needed.
