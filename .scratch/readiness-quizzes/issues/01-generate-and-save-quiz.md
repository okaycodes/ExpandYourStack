# 01: Generate and save a validated Readiness quiz

**What to build:** The learner can explicitly generate a Readiness quiz for the current Active step in AI Learning Coach. A complete valid quiz is saved and shown. Provider failures, unavailable credentials, timeouts or invalid output show a recoverable error and save no quiz.

**Blocked by:** None (can start immediately).

**Status:** ready-for-agent

- [ ] Coach offers quiz generation only when the current goal has an Active step; viewing pages does not call the provider.
- [ ] Generation uses the current goal, target Skill and held Skills with proficiency and experience.
- [ ] One provider request returns exactly 20 ordered questions: five Basic, five Intermediate, five Advanced and five Expert.
- [ ] Every question has a prompt, four distinct options, one correct option and a non-empty explanation.
- [ ] The complete response is validated before any quiz is persisted; invalid or failed generation saves no partial record.
- [ ] A concise “cannot generate quiz” error and retry action are shown without exposing provider details or using fallback content.
- [ ] Quiz and ordered question/option/answer-key data are saved atomically and remain available after reload.
- [ ] Existing quizzes and results remain intact when a generation attempt fails.
- [ ] Use the approved FastAPI TestClient, isolated SQLite database and injected fake provider seam for externally visible behavior.

