# 03: Edit the goal safely

**What to build:** Edit the goal from the dashboard summary, understand the effect on requirements and keep all profile entries intact.

**Blocked by:** 02 — Show the goal and live metrics

**Status:** ready-for-human

**User stories:** 9, 10, 11, 12, 25, 29, 30

- [x] Edit goal opens a prefilled modal with Save, Cancel and a warning that a changed goal regenerates requirements. Cancel leaves all saved data untouched. Saving unchanged text preserves manual requirements without requesting suggestions.
- [x] Keep goal ownership in skill profile. A goal-only save preserves every skill, proficiency and years of experience, including unrelated skills. Reuse the existing gap analysis and agent interfaces only when goal text changes.
- [x] Retain suggestion validation and deterministic fallback. Reject malformed or unknown IDs as a whole. Restore the eight demo skills for the exact demo fallback, otherwise match catalog names. If none match, preserve the existing requirements and show the notice.
- [x] Show loading, successful save and retryable validation or error states. Refresh the summary and all affected visible panels without a full reload. Regular form submission redirects and retains any fallback notice.
- [x] Exercise both submission modes with TestClient, isolated SQLite and a fake provider. Cover valid and invalid output, exceptions, unavailable credentials, unchanged goals and preserved skill details without live OpenAI calls.
- [ ] Check opening, cancelling, saving, validation, fallback and updated dashboard values in a browser at desktop and narrow widths.

## Comments

2026-12-15 — All 111 pytest tests passed. djLint lint and formatting checks and Pyright passed. Review fixes included preserving manual requirements when an unchanged multiline goal is submitted with different line endings in either Dashboard or My Profile. Desktop and narrow browser acceptance checks remain pending because Chrome execution was declined.
