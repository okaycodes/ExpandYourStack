# 01: Build the app shell with database readiness

**What to build:** A locally runnable application with the agreed “Expand Your Stack” dashboard and a health endpoint that reports whether the app can reach SQLite.

**Blocked by:** None (can start immediately).

**Status:** ready-for-human

- [x] `GET /` returns the branded Jinja dashboard with the agreed empty-state copy and no navigation or nonfunctional feature controls.
- [x] The dashboard uses the locally vendored HTMX asset and the agreed calm, readable visual direction.
- [x] `GET /health` returns HTTP 200 when SQLite is reachable and HTTP 503 when it is not.
- [x] The SQLite database is located at `instance/app.db` independently of the process working directory, and its parent directory is available on a fresh checkout.
- [x] HTTP-level tests use FastAPI `TestClient` and an isolated test database; the unavailable-database response is simulated through the agreed dependency override.
- [x] The app can be started locally using the documented project environment.

## Comments

- Five acceptance criteria are implemented and covered by the earlier passing five-test run. The remaining Uvicorn/browser startup check is unverified: local port binding was blocked by the sandbox, and the approval review rejected the request to bind the development server.
