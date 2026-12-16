# 01b: Extract Dashboard into a dedicated feature

**What to build:** Keep Dashboard and My Profile working independently while moving overview composition into dashboard before adding live metrics.

**Blocked by:** 01 — Navigate between Dashboard and My Profile

**Status:** closed

- [x] Dashboard owns the home route, overview template and composition through public feature services.
- [x] Skill profile retains editor actions without rendering the dashboard or introducing circular dependencies.
- [x] Preserve direct and HTMX navigation, fragment updates, ordinary form redirects and fallback notices.
- [x] Verify the behaviour with isolated HTTP tests and the browser walkthrough.
- [x] Record the approved ownership change in the architecture and decision log.

## Comments

2026-12-15 — All 88 tests passed. Pyright found no issues in the application. Chrome verified desktop and narrow navigation with HTMX enabled and disabled using isolated SQLite and a fake provider. HTMX search, requirement edits and completion also passed.
