# 03: Score and review Readiness quiz results

**What to build:** After submitting a Readiness quiz, the learner sees a deterministic overall and per-level score, readiness outcome and question-by-question feedback on the dedicated quiz page. Submitted results appear in a collapsed Coach history accordion while the generated quiz and previous records remain preserved.

**Blocked by:** 02 — Answer a Readiness quiz one question at a time.

**Status:** closed

- [x] Accept at most one submitted result per generated quiz; reject duplicate or malformed submissions without changing saved results.
- [x] Score answers in application code, counting unanswered questions as incorrect.
- [x] Calculate readiness only when the total score is at least 70% and every level score is at least 60%.
- [x] Persist selected answers, unanswered state, total score, per-level scores, readiness outcome and submission time as an immutable Quiz result.
- [x] Show total and per-level results plus the learner's answer, correct answer and explanation for every question.
- [x] A collapsed Readiness quiz history accordion, following the Practice history pattern, lists saved quizzes and their status; unsubmitted quizzes are labeled “Not submitted” and submitted quizzes show their result.
- [x] Generating a new quiz makes it current while retaining earlier quiz definitions and result records.
- [x] No retake flow is provided; the data model remains suitable for a possible future extension.
- [x] Use the approved HTTP test seam to verify threshold boundaries, scoring, feedback and result history.

