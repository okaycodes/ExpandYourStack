# 01: Navigate between Dashboard and My Profile

**What to build:** Move between the BeyondStack overview and a dedicated, fully editable My Profile view while keeping the learner’s existing data and navigation history.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

**User stories:** 1, 2, 3, 4, 13, 25, 29, 30

- [ ] Keep Dashboard at the home destination. Give My Profile a distinct, directly loadable URL. Both views share the BeyondStack branding, “Expand your capabilities” tagline and sidebar. Highlight the current view and omit the header avatar and notification bell.
- [ ] Follow the approved light design, primary colour `#176b57`, typography, icons, spacing and card styles. Collapse the sidebar on small screens. Keep existing dashboard capabilities reachable as detail views are added.
- [ ] Support normal links, HTMX navigation, direct entry, refresh, Back and Forward. Return full pages for direct navigation and only the intended content for navigation and panel refreshes. Never nest the shell.
- [ ] Move the profile editor to My Profile. Retain goal editing, full-catalog skill additions, removal, proficiency changes and nonnegative whole years of experience. Preserve existing data across reload and restart.
- [ ] Keep the shell in shared presentation and profile editing with skill profile. Reuse feature-owned fragments, events and regular form redirects. A profile change must be reflected when returning to Dashboard.
- [ ] Show pending, success, empty-profile and recoverable validation states. Verify the two destinations and form behaviour with TestClient and isolated SQLite. Move existing editor assertions to My Profile without losing behaviour coverage.
- [ ] Check both navigation modes, history, editing and collapsed navigation in a browser at desktop and narrow widths.
