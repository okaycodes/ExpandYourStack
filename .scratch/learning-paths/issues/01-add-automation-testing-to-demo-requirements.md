# 01: Add Automation Testing to demo requirements

**What to build:** Make the task-tracker demo requirements include Automation Testing, so the demo learning path covers the Testing phase while preserving the existing graph-derived requirements.

**Blocked by:** None (can start immediately).

**Status:** closed

- [x] Fresh setup seeds the original seven direct task-tracker skills plus Automation Testing without calling the LLM.
- [x] QA is included as a derived prerequisite through the skill graph, not as a direct goal skill.
- [x] The exact task-tracker goal's deterministic LLM-failure fallback returns the same eight direct skills.
- [x] Existing saved requirement sets are preserved; the new skill is not backfilled into them.
- [x] Verify seed behavior, fallback behavior, derived QA, and preservation through FastAPI `TestClient` with isolated SQLite and a fake LLM provider.

## Comments

2026-12-15 — Owner accepted Step 4 after the automated suite and Chrome walkthrough passed.
