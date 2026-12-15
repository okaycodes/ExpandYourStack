# 02: Show the ordered learning path and progress states

**What to build:** Show each effective goal requirement once in a flat learning path, with a deterministic order and profile-backed status, so the learner can see what to focus on next.

**Blocked by:** 01 — Add Automation Testing to demo requirements.

**Status:** ready-for-agent

- [ ] Order every effective requirement exactly once, with prerequisite edges always before dependent skills.
- [ ] Among eligible skills, use phase priority: Foundations (Python before API), API design (REST API), Framework (FastAPI), Persistence (SQL and SQLite), Testing (QA and Automation Testing), Packaging/deployment (Docker).
- [ ] Alphabetize other ties within a phase. Put unclassified skills after mapped skills, alphabetically. Use phases for ordering only; display a flat list without phase headings.
- [ ] Derive status from exact learner-profile membership: held skills are Completed, the first unheld skill is Active, and later unheld skills are Pending. Active does not block out-of-order completion from the requirement graph.
- [ ] Show an all-complete state with no Active step when every requirement is held.
- [ ] Show an empty-path message that directs the learner to skill search when there are no effective requirements.
- [ ] Recalculate the path when requirements or profile skills change: excluded requirements disappear, new unheld requirements enter as Pending, and re-added held skills are Completed.
- [ ] Verify ordering, statuses, state transitions, persistence, and terminal states through FastAPI `TestClient` with isolated SQLite.
