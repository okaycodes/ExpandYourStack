# 04: Complete a Skill from a passing Quiz result

**What to build:** A passing Quiz result for the current Active step enables the learner to use the existing explicit skill-completion action from Coach. Completion remains a deliberate action and is validated against current progress.

**Blocked by:** 03 — Score and review Readiness quiz results.

**Status:** ready-for-agent

- [ ] A passing result for the current Active step reveals the established Mark skill complete action.
- [ ] A passing result remains qualifying when a later quiz result for the same step fails.
- [ ] Quiz submission never changes the Learner profile or completes a Learning path step automatically.
- [ ] On completion, recheck the active goal, durable step identity and eligibility on the server.
- [ ] Reject stale or ineligible completion requests without changing profile or progress.
- [ ] Successful completion uses the existing public progress/profile behavior and refreshes Coach with the next current step.
- [ ] Verify behavior through the approved HTTP seam, including stale context and unchanged state on rejection.

