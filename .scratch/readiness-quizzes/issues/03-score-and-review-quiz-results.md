# 03: Score and review Readiness quiz results

**What to build:** After submitting a Readiness quiz, the learner sees a deterministic overall and per-level score, readiness outcome and question-by-question feedback. Submitted results appear in Coach history while the generated quiz and previous records remain preserved.

**Blocked by:** 02 — Answer a Readiness quiz one question at a time.

**Status:** ready-for-agent

- [ ] Accept at most one submitted result per generated quiz; reject duplicate or malformed submissions without changing saved results.
- [ ] Score answers in application code, counting unanswered questions as incorrect.
- [ ] Calculate readiness only when the total score is at least 70% and every level score is at least 60%.
- [ ] Persist selected answers, unanswered state, total score, per-level scores, readiness outcome and submission time as an immutable Quiz result.
- [ ] Show total and per-level results plus the learner's answer, correct answer and explanation for every question.
- [ ] Coach history lists submitted results; unsubmitted quizzes do not appear as results.
- [ ] Generating a new quiz makes it current while retaining earlier quiz definitions and result records.
- [ ] No retake flow is provided; the data model remains suitable for a possible future extension.
- [ ] Use the approved HTTP test seam to verify threshold boundaries, scoring, feedback and result history.

