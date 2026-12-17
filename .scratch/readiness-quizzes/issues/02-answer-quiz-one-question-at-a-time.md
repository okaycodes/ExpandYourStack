# 02: Answer a Readiness quiz one question at a time

**What to build:** The learner can work through a saved Readiness quiz one question at a time, navigate and revise answers, and submit from the final question. In-progress answers stay temporary in the browser until submission.

**Blocked by:** 01 — Generate and save a validated Readiness quiz.

**Status:** closed

- [x] Render one question per page, selected by a question query parameter; missing question selection opens question one and invalid/out-of-range values return a clear not-found response.
- [x] Display the question level at the top, question number and total progress.
- [x] Provide Previous and Next controls and support revisiting questions and browser back/forward navigation.
- [x] Keep answers in browser session storage so they survive page navigation and refresh, without placing answer values in URLs or persistent server-side drafts.
- [x] Show Submit on the final question.
- [x] If answers are missing, show a confirmation dialog listing unanswered question numbers, with a way to cancel and review.
- [x] On confirmation, submit the selected answers; unanswered questions are accepted and later scored incorrect.
- [x] Abandoning the quiz creates no Quiz result, and successful submission clears its temporary answer state.
- [x] Use the approved TestClient seam to verify rendered navigation and submission behavior. Verify browser storage, back/forward navigation and the confirmation dialog manually; no headless browser check is required.

