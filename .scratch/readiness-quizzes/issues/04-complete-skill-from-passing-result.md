# 04: Complete a Skill from a passing Quiz result

**What to build:** A passing Quiz result for the current Active step enables the learner to use the existing explicit skill-completion action from the dedicated Readiness quiz page. Completion remains a deliberate action and is validated against current progress.

**Blocked by:** 03 — Score and review Readiness quiz results.

**Status:** closed

- [x] A passing result for the current Active step reveals the established Mark skill complete action on the Readiness quiz page.
- [x] A passing result remains qualifying when a later quiz result for the same step fails.
- [x] Quiz submission never changes the Learner profile or completes a Learning path step automatically.
- [x] On completion, recheck the active goal, durable step identity and eligibility on the server.
- [x] Reject stale or ineligible completion requests without changing profile or progress.
- [x] Successful completion uses the existing public progress/profile behavior and returns to the quiz page with the next current step.
- [x] Verify behavior through the approved HTTP seam, including stale context and unchanged state on rejection.

