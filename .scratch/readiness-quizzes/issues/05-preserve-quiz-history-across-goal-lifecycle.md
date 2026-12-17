# 05: Preserve Quiz history across goal lifecycle changes

**What to build:** Quiz definitions and submitted results remain associated with their durable Learning path steps as requirements and goals change. History remains readable for completed, excluded and inactive-goal steps, survives restart, and is removed with a permanently deleted goal.

**Blocked by:** 01 — Generate and save a validated Readiness quiz; 03 — Score and review Readiness quiz results.

**Status:** ready-for-agent

- [ ] Preserve quiz and result history for completed, excluded and inactive-goal steps.
- [ ] Reintroduced steps retain their existing quiz history through durable step identity.
- [ ] Switching goals displays the history belonging to that goal and does not change active progress merely by reading history.
- [ ] Permanently deleting an inactive goal cascades through its paths, steps, quizzes, questions and results without affecting other goals or learner skills.
- [ ] Add a forward Alembic migration without seeding quizzes, calling the provider or altering profile/requirement data.
- [ ] Verify upgrade and restart behavior with populated quiz and result records using isolated SQLite and public application behavior.
- [ ] Keep cross-feature reads behind learning_paths and other owning features' public interfaces; agent does not access private repositories or ORM records from other features.

