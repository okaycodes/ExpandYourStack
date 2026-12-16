# 02: Generate contextual practice with OpenAI

**What to build:** Request personalized practice from either coach surface, save valid AI output, and receive useful local guidance when the provider fails, while retaining the correct originating goal and step during slow requests.

**Blocked by:** 01 — Generate and save local practice for the demo path.

**Status:** closed

**User stories:** 1–14, 25–28, 31–42, 44–45

- [x] Add an injectable practice provider using the existing official SDK, Responses API and configured model settings. Keep practice orchestration independent of the existing goal-suggestion interface and its public exports.
- [x] Send only held skill names, proficiency, years of experience, current goal and active skill. Do not send unrelated goals, saved history, full taxonomy, learner IDs or credentials.
- [x] Validate structured title, contextual introduction, three to five nonempty ordered task instructions, expected outcome and positive duration in minutes. Omit difficulty grading. Render content safely and leave requirements, profile skills, path ordering and completion unchanged.
- [x] On missing credentials, timeout, provider/API/network failure, refusal or malformed/empty output, select the originating skill's local exercise through ticket 01's catalog and save it through the same transaction. Show Local challenge and a concise reason without exposing raw provider internals.
- [x] Support Regenerate and retry of AI generation. Each explicit request uses the then-current Active step and latest profile and creates a new challenge; previously saved AI/local content remains unchanged. Reading pages or exercises makes no provider calls.
- [x] Bound the overall provider attempt to 60 seconds, including retry behavior. Display immediate loading feedback and a taking-longer-than-expected message after ten seconds. Clear timers and pending/disabled states after success, fallback or failure, retaining usable retry controls.
- [x] Bind each request to its original goal and saved step before the external call. If profile edits, completion, requirement exclusion or goal switching occurs during the call, save against the original retained step and do not replace the changed recommendation with an unrelated result.
- [x] If the original goal was deleted, discard the result without recreating parents or history. Reject accidental attachment to a replacement goal/step even if integer IDs are reused. Avoid holding database write locks while waiting for OpenAI.
- [x] Preserve atomic saving and recoverable database-error behavior from ticket 01. A generated exercise that cannot be saved is an error; generating a fallback does not repair a storage failure.
- [x] Verify through public HTTP/HTMX actions with fake provider success and failure responses, including invalid content, credentials absence, timeout and recoverable save errors. Simulate in-flight mutations/deletion through the fake boundary and inspect subsequent visible state and agreed schema contracts.
- [x] Cover both surfaces, normal redirects and HTMX updates, empty/all-complete paths, updated personalization context and absence of state mutation. Reuse local exercises already available from ticket 01; additional catalog batches are not blockers and must require no provider-specific code changes.
- [x] Follow TDD and existing module/response/dependency conventions, run app type checks and relevant tests regularly, and finish with the full suite. The owner verifies actual timing and controls manually; default tests need no live OpenAI call. Do not claim a live demonstration from fake-provider results.


## Completion notes

Implemented with an injectable Responses API practice provider and the existing nine-skill local catalog. Final Specification and Standards rereviews report zero remaining findings. Only ticket 02 is closed; the parent specification, full history browsing and remaining catalog coverage stay open.

Verification: 29 AI-practice cases and 43 agent-feature tests pass. Full suite: 215 passed, with the same 3 known Goals baseline failures (unchanged-save and fresh-list duplicate-text assertions, and the active-goal delete-control assertion). App Pyright reports zero errors; djlint checks the practice recommendation and Dashboard templates with zero updates; `git diff --check` passes. The normal Dashboard in-flight completion regression was reproduced red before its response fix, then passed green. The expanded regression covers completion, profile edits, exclusion and goal switching on both surfaces through normal and HTMX requests. This does not claim red-before-implementation evidence for every pre-existing ticket test.

Set `OPENAI_API_KEY` in the server process environment; optional `OPENAI_MODEL` defaults to `gpt-6-luna`. The application does not automatically load `.env`. Missing credentials immediately select local fallback; the overall provider deadline is 60 seconds with SDK retries disabled. Tests use fake providers and isolated SQLite, with no live API calls or agent-run browser walkthrough. Owner manual verification of actual ten-second feedback, disabled/retry controls, responsive presentation and navigation, plus a live contextual AI demonstration, remains pending. Implementation remains uncommitted.
