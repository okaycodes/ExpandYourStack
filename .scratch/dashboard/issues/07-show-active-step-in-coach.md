# 07: Show the active step in AI Learning Coach

**What to build:** See the recommended skill in a full-width dashboard preview and a dedicated AI Learning Coach destination, even without provider credentials.

**Blocked by:** 01 — Navigate between Dashboard and My Profile

**Status:** closed

**User stories:** 2, 3, 4, 25, 26, 27, 28, 29, 30

- [x] Provide the AI Learning Coach sidebar destination with normal links, direct loading and HTMX navigation. Show a matching full-width preview above the dashboard path and graph.
- [x] Have the agent feature present the current active step through the existing progress interface. Avoid model calls for the preview and dedicated view. Keep challenge generation, difficulty, duration and offline challenges in Step 6.
- [x] After profile, goal, requirement or completion changes, refresh affected visible content using feature-owned fragments and events. A later visit shows the saved recommendation. Completing a later step leaves an earlier active step in place.
- [x] Show distinct empty and all-complete states with no invented recommendation. Direct the learner to skill search when empty. Show appropriate loading and recoverable error feedback.
- [x] Verify both views with TestClient and isolated SQLite. Check Python initially, REST API after completing Python and API, out-of-order completion and terminal states. Run without a live provider.
- [x] Check matching recommendations, history and responsive layout in a browser. Keep the coach below the overview and above the path and graph on small screens.

## Comments

2026-12-16 — The dashboard preview and `/ai-learning-coach` use the active learning path step without calling a model. All 133 tests passed. Pyright and djLint passed. Chrome at 1536 × 1024 and 390 × 844 verified the responsive layout, sidebar and preview navigation, Back and Forward, and matching recommendations. Completing Python and API advanced the coach to REST API. Inspecting and completing Docker left REST API active. The walkthrough used isolated SQLite and recorded zero suggestion provider calls.
