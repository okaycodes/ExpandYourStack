# 02: Answer a Readiness quiz one question at a time

**What to build:** The learner can work through a saved Readiness quiz one question at a time, navigate and revise answers, and submit from the final question. In-progress answers stay temporary in the browser until submission.

**Blocked by:** 01 — Generate and save a validated Readiness quiz.

**Status:** ready-for-agent

- [ ] Render one question per page, selected by a question query parameter; missing question selection opens question one and invalid/out-of-range values return a clear not-found response.
- [ ] Display the question level at the top, question number and total progress.
- [ ] Provide Previous and Next controls and support revisiting questions and browser back/forward navigation.
- [ ] Keep answers in browser session storage so they survive page navigation and refresh, without placing answer values in URLs or persistent server-side drafts.
- [ ] Show Submit on the final question.
- [ ] If answers are missing, show a confirmation dialog listing unanswered question numbers, with a way to cancel and review.
- [ ] On confirmation, submit the selected answers; unanswered questions are accepted and later scored incorrect.
- [ ] Abandoning the quiz creates no Quiz result, and successful submission clears its temporary answer state.
- [ ] Use the approved HTTP test seam to verify rendered navigation and submission behavior; cover browser storage behavior at the public page interaction seam where practical.

