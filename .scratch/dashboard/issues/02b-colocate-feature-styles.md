# 02b: Colocate feature-specific styles

**What to build:** Keep Dashboard and My Profile visually consistent across direct visits and HTMX updates while letting each feature maintain its own styles.

**Blocked by:** 02 — Show the goal and live metrics

**Status:** ready-for-agent

- [ ] Split shared tokens and typography, layout and reusable components into shared stylesheets.
- [ ] Serve only explicitly registered feature static directories through FastAPI.
- [ ] Keep dashboard, profile, requirement and progress styles and responsive rules with their owners.
- [ ] Load all current styles once in the initial shell so navigation and panel swaps retain styling.
- [ ] Verify local asset delivery and HTMX responses with TestClient and isolated SQLite.
- [ ] Compare desktop and mobile appearance before and after navigation and fragment updates in a browser.
- [ ] Document ownership and loading conventions in the architecture and design guide.
