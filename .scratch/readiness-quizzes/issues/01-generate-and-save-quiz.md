# 01: Generate and save a validated Readiness quiz

**What to build:** The learner can explicitly generate a Readiness quiz for the current Active step from its own AI Learning Coach page, without the practice challenge details. A complete valid quiz is saved and shown. Provider failures, unavailable credentials, timeouts or invalid output show a recoverable error and save no quiz.

**Blocked by:** None (can start immediately).

**Status:** closed

- [x] The dedicated Readiness quiz page offers generation only when the current goal has an Active step; viewing pages does not call the provider.
- [x] Generation uses the current goal, target Skill and held Skills with proficiency and experience.
- [x] One provider request returns exactly 20 ordered questions: five Basic, five Intermediate, five Advanced and five Expert.
- [x] Every question has a prompt, four distinct options, one correct option and a non-empty explanation.
- [x] The complete response is validated before any quiz is persisted; invalid or failed generation saves no partial record.
- [x] A concise “cannot generate quiz” error and retry action are shown without exposing provider details or using fallback content.
- [x] Quiz and ordered question/option/answer-key data are saved atomically and remain available after reload.
- [x] Existing quizzes and results remain intact when a generation attempt fails.
- [x] Use the approved FastAPI TestClient, isolated SQLite database and injected fake provider seam for externally visible behavior.

