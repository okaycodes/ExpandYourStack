# 02: Show the ordered learning path and progress states

**What to build:** Show each effective goal requirement once in a flat learning path, with a deterministic order and profile-backed status, so the learner can see what to focus on next.

**Blocked by:** 01 — Add Automation Testing to demo requirements.

**Status:** closed

- [x] Order every effective requirement exactly once, with prerequisite edges always before dependent skills.
- [x] Among eligible skills, use phase priority: Foundations (Python before API), API design (REST API), Framework (FastAPI), Persistence (SQL and SQLite), Testing (QA and Automation Testing), Packaging/deployment (Docker).
- [x] Alphabetize other ties within a phase. Put unclassified skills after mapped skills, alphabetically. Use phases for ordering only; display a flat list without phase headings.
- [x] Derive status from exact learner-profile membership: held skills are Completed, the first unheld skill is Active, and later unheld skills are Pending. Active does not block out-of-order completion from the requirement graph.
- [x] Show an all-complete state with no Active step when every requirement is held.
- [x] Show an empty-path message that directs the learner to skill search when there are no effective requirements.
- [x] Recalculate the path when requirements or profile skills change: excluded requirements disappear, new unheld requirements enter as Pending, and re-added held skills are Completed.
- [x] Verify ordering, statuses, state transitions, persistence, and terminal states through FastAPI `TestClient` with isolated SQLite.

## Comments

2026-12-15 — Owner accepted Step 4 after the automated suite and Chrome walkthrough passed.
