## Problem Statement

Learners can use AI Learning Coach to practice a skill with suggested tasks, then explicitly mark the skill complete. They have no structured way to check whether they are ready for a Learning path step or to review assessment results over time.

## Solution

Add AI-generated readiness quizzes to AI Learning Coach. A quiz assesses the Skill in the current Active step using the learner's profile and goal as context. It contains 20 multiple-choice questions, five at each of the Basic, Intermediate, Advanced and Expert levels. The learner answers one question per page and submits once at the end.

The application calculates and displays results deterministically. A passing result may enable the existing explicit skill-completion action, but never changes the Learner profile by itself. Quiz generation failures are clear and recoverable; no local fallback or partial quiz is saved.

## User Stories

1. As a learner, I want to generate a readiness quiz for my Active step, so that I can assess my readiness for its Skill.
2. As a learner, I want quiz generation to be an explicit Coach action, so that simply opening a page does not make an AI request.
3. As a learner, I want the quiz to use my held Skills, proficiency, experience, Active goal and target Skill, so that its questions fit my learning context.
4. As a learner, I want a quiz to contain exactly 20 questions, so that each assessment has a predictable scope.
5. As a learner, I want five questions for each proficiency level, so that Basic, Intermediate, Advanced and Expert knowledge are all assessed.
6. As a learner, I want each question to have four distinct answer options and one correct answer, so that I can answer consistently.
7. As a learner, I want each question to include an explanation, so that I can learn from the results.
8. As a learner, I want to see the question's level at the top of its page, so that I know what level is being assessed.
9. As a learner, I want one question displayed per page, so that the assessment is easy to focus on.
10. As a learner, I want the question number and total progress displayed, so that I know how far I am through the quiz.
11. As a learner, I want Previous and Next navigation, so that I can move through questions at my own pace.
12. As a learner, I want to revisit questions and change answers before submission, so that I can review my choices.
13. As a learner, I want the question query parameter to select the displayed page, so that direct navigation and browser back/forward work predictably.
14. As a learner, I want my in-progress answers kept temporarily in this browser session, so that navigation and refresh do not lose them.
15. As a learner, I want temporary answers excluded from URLs and persistent quiz-result history, so that only a final submission becomes an assessment record.
16. As a learner, I want Submit on the final question, so that I can finish the assessment from its last page.
17. As a learner, I want to be warned when questions are unanswered, so that I can choose whether to review or submit.
18. As a learner, I want the confirmation to identify unanswered question numbers, so that I can return to them if I choose.
19. As a learner, I want confirmation to submit with unanswered questions, so that I can finish without answering every question.
20. As a learner, I want unanswered questions counted as incorrect, so that the score is calculated consistently.
21. As a learner, I want incomplete or abandoned quizzes excluded from result history, so that history contains submitted results only.
22. As a learner, I want each generated quiz to accept one submission, so that its result and answer key remain immutable.
23. As a learner, I want retaking a submitted quiz excluded from this version, so that the initial flow stays simple.
24. As a learner, I want a future retake extension to remain possible, so that this decision does not prevent later assessment improvements.
25. As a learner, I want the application to calculate my score, so that assessment results do not depend on an AI scoring judgment.
26. As a learner, I want to see my overall score and scores for each level, so that I can understand both broad and specific strengths.
27. As a learner, I want readiness to require at least 70% overall and 60% at every level, so that a strong score in one level cannot hide a gap in another.
28. As a learner, I want to see my answer, the correct answer and an explanation for each question after submission, so that I can learn from missed questions.
29. As a learner, I want a passing result to offer the existing explicit Mark skill complete action, so that I can use assessment evidence to update my progress deliberately.
30. As a learner, I want passing a quiz never to update my profile automatically, so that I remain in control of skill completion.
31. As a learner, I want a passing result for the current step to remain qualifying if a later quiz fails, so that later results do not erase earlier evidence.
32. As a learner, I want quiz history to remain available for completed, excluded and inactive-goal steps, so that I can review past assessments.
33. As a learner, I want generated quiz content to remain unchanged, so that saved results can always be understood against the original questions.
34. As a learner, I want new quizzes to use my latest profile and goal context, so that future assessments reflect what I know now.
35. As a learner, I want an unsubmitted current quiz to remain resumable in Coach, so that I can return to it before submitting.
36. As a learner, I want a newly generated quiz to become current while older quizzes and results remain available, so that requesting new content does not erase history.
37. As a learner, I want a clear error when quiz generation is unavailable or fails, so that I understand that no quiz was created.
38. As a learner, I want invalid AI output rejected as a whole, so that incomplete or malformed questions are never presented as a valid quiz.
39. As a learner, I want no fallback quiz when AI generation fails, so that the quiz flow always reflects AI-generated assessment content.
40. As a learner, I want previous quizzes and results preserved after a failed generation, so that an error does not erase saved assessment history.
41. As a learner, I want empty and all-complete goals to show guidance without offering quiz generation, so that the app does not invent a target Skill.
42. As a learner, I want submission rejected if my Active goal or step changes while I answer, so that results stay attached to their original Learning path step.
43. As a learner, I want quiz records removed when their owning goal is permanently deleted, so that deleted goals leave no orphaned assessment data.

## Implementation Decisions

- Keep the feature within the existing feature-first modular monolith and agent feature. Reuse AI Learning Coach; do not add dependencies, frameworks or architectural layers.
- Attach each Readiness quiz to the durable Learning path step identity, including its incarnation, using the existing public learning-path interfaces. Agent must not access another feature's private repository or ORM records.
- Provide explicit quiz generation only for the server-resolved Active step. Do not generate on page visits, path changes, history inspection or when a goal has no Active step.
- Use the existing OpenAI configuration and provider conventions, including bounded requests, disabled SDK retries and structured output validation.
- Generate all 20 questions in one provider request with five questions in each level block ordered Basic, Intermediate, Advanced, Expert. Every question includes its level, text, four distinct options, one correct option and a non-empty explanation.
- Validate all quiz content before saving. Provider errors, unavailable credentials, timeout and invalid output return a concise “cannot generate quiz” error and retry action. Do not create a fallback, partial quiz, or quiz record on these failures. Preserve existing quizzes and results.
- Persist immutable quiz definitions and their ordered questions/options/answer keys. Persist a submitted Quiz result with selected answers, unanswered question state, total score, per-level scores, readiness outcome and submission time. Saving quiz content and questions is atomic.
- Keep answer drafts in browser session storage while navigating one question per page. A query parameter identifies the rendered question; answer values do not appear in URLs. Handle browser navigation and answer restoration.
- On final submission, confirm when answers are missing and show their question numbers. On confirmation, count unanswered questions as incorrect. Save only one result per generated quiz; successful submission clears temporary answers. Unsubmitted quizzes do not appear in result history.
- Define readiness in application code: at least 70% overall and at least 60% within every level. The AI does not score answers or decide readiness.
- Coach shows the latest generated quiz as current and quiz history for that quiz's skill across saved goals. If no quiz is displayed, scope history to the Active step's skill. Selecting an older quiz scopes the history table to that quiz's skill. A new quiz becomes current without deleting prior quizzes or results. Retake is not part of this scope.
- A passing result may reveal the existing explicit skill-completion action. Recheck goal ownership, active step identity and completion eligibility server-side. Completion updates the Learner profile through the established public interface; quiz submission alone never does.
- Any passing result attached to the current Active step continues to qualify if a later result fails. Stale submissions after goal/step changes are rejected and do not create a result.
- Preserve quiz history on completed, excluded and inactive-goal steps. Permanently deleting a goal cascades through its Learning path steps, quizzes, questions and results.
- No migration may seed quizzes, call the provider, or alter learner profile/requirement data.

## Testing Decisions

- Use a single public seam: FastAPI TestClient with an isolated SQLite database and an injected fake quiz provider. This seam was proposed and approved by the owner.
- Tests should assert externally visible HTTP behavior, rendered content, persisted outcomes observable through public flows, and provider context/call counts. Avoid assertions about private helper structure, template names or ORM implementation.
- Follow existing agent Coach and practice tests that use TestClient, isolated databases and injected fake providers.
- Cover explicit generation and contextual input; no provider calls on page visits; valid and invalid output; provider failure, timeout and unavailable credentials; preservation of old history on errors; question routing and navigation; temporary answer restoration; missing-answer confirmation and scoring; duplicate submission rejection; total/per-level scoring and readiness thresholds; result feedback; active-step completion; stale context rejection; retained history for completed/excluded/inactive steps; goal-deletion cascade; and persistence across restart.
- Verify schema migration with populated quiz and result data using the existing isolated database/migration conventions. Do not add a test-only user-facing API.

## Out of Scope

- Local quiz catalogs or any deterministic quiz fallback.
- Retaking the same quiz or creating multiple results for one quiz.
- Free-text, code-answer, adaptive or dynamically branching questions.
- Editing questions, answer keys or submitted results.
- Automatic skill completion or AI-controlled scoring/readiness thresholds.
- Draft answer persistence on the server.
- Quiz generation for Pending steps, completed steps, excluded steps or inactive goals.
- Changing existing challenge task behavior or replacing practice challenges.
- Additional dependencies, frameworks, architectural layers, authentication, multiple learners or the deferred Android client.

## Further Notes

- The owner agreed to the design and the single public test seam on 2026-12-17.
- This specification is published through the configured local Markdown tracker with status `ready-for-agent`. It is not an implementation ticket; ticket sizing and blocking edges belong to the later `to-tickets` workflow.

