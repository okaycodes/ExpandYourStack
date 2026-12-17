# 05: Preserve Quiz history across goal lifecycle changes

**What to build:** Quiz definitions and submitted results remain associated with their durable Learning path steps as requirements and goals change. History remains readable for completed, excluded and inactive-goal steps, survives restart, and is removed with a permanently deleted goal.

**Blocked by:** 01 — Generate and save a validated Readiness quiz; 03 — Score and review Readiness quiz results.

**Status:** closed

- [x] Preserve quiz and result history for completed, excluded and inactive-goal steps.
- [x] Reintroduced steps retain their existing quiz history through durable step identity.
- [x] The history table includes saved quizzes across goals and identifies each record’s goal, skill and step status; reading history does not change active progress.
- [x] Permanently deleting an inactive goal cascades through its paths, steps, quizzes, questions and results without affecting other goals or learner skills.
- [x] Quiz and result schema migrations are added with the tickets that introduce those records; this ticket adds no migration, seed data or provider calls.
- [x] Show quiz records and their submission/result status in the collapsed readiness quiz history accordion.
- [x] Verify upgrade and restart behavior with populated quiz and result records using isolated SQLite and public application behavior.
- [x] Keep cross-feature reads behind learning_paths and other owning features' public interfaces; agent does not access private repositories or ORM records from other features.

