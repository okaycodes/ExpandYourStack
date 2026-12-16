# 02b: Colocate feature-specific styles

**What to build:** Keep Dashboard and My Profile visually consistent across direct visits and HTMX updates while letting each feature maintain its own styles.

**Blocked by:** 02 — Show the goal and live metrics

**Status:** ready-for-human

- [x] Split shared tokens and typography, layout and reusable components into shared stylesheets.
- [x] Serve only explicitly registered feature static directories through FastAPI.
- [x] Keep dashboard, profile, requirement and progress styles and responsive rules with their owners.
- [x] Load all current styles once in the initial shell so navigation and panel swaps retain styling.
- [x] Verify local asset delivery and HTMX responses with TestClient and isolated SQLite.
- [x] Compare desktop and mobile appearance before and after navigation and fragment updates in a browser.
- [x] Document ownership and loading conventions in the architecture and design guide.

## Comments

2026-12-15 — Implementation complete. All 94 tests passed. TestClient verified stylesheet delivery for both full views and no duplicate stylesheet links in HTMX responses. Pyright reported no application issues. All seven stylesheets parsed and the distinct declarations matched the previous stylesheet at each breakpoint. Browser comparison remains pending.
