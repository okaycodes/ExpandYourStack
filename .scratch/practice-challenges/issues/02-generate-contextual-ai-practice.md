# 02: Generate contextual practice with OpenAI

**What to build:** Request personalized practice from either coach surface, save valid AI output, and receive useful local guidance when the provider fails, while retaining the correct originating goal and step during slow requests.

**Blocked by:** 01 — Generate and save local practice for the demo path.

**Status:** ready-for-agent

**User stories:** 1–14, 25–28, 31–42, 44–45

- [ ] Add an injectable practice provider using the existing official SDK, Responses API and configured model settings. Keep practice orchestration independent of the existing goal-suggestion interface and its public exports.
- [ ] Send only held skill names, proficiency, years of experience, current goal and active skill. Do not send unrelated goals, saved history, full taxonomy, learner IDs or credentials.
- [ ] Validate structured title, contextual introduction, three to five nonempty ordered task instructions, expected outcome and positive duration in minutes. Omit difficulty grading. Render content safely and leave requirements, profile skills, path ordering and completion unchanged.
- [ ] On missing credentials, timeout, provider/API/network failure, refusal or malformed/empty output, select the originating skill's local exercise through ticket 01's catalog and save it through the same transaction. Show Local challenge and a concise reason without exposing raw provider internals.
- [ ] Support Regenerate and retry of AI generation. Each explicit request uses the then-current Active step and latest profile and creates a new challenge; previously saved AI/local content remains unchanged. Reading pages or exercises makes no provider calls.
- [ ] Bound the overall provider attempt to 60 seconds, including retry behavior. Display immediate loading feedback and a taking-longer-than-expected message after ten seconds. Clear timers and pending/disabled states after success, fallback or failure, retaining usable retry controls.
- [ ] Bind each request to its original goal and saved step before the external call. If profile edits, completion, requirement exclusion or goal switching occurs during the call, save against the original retained step and do not replace the changed recommendation with an unrelated result.
- [ ] If the original goal was deleted, discard the result without recreating parents or history. Reject accidental attachment to a replacement goal/step even if integer IDs are reused. Avoid holding database write locks while waiting for OpenAI.
- [ ] Preserve atomic saving and recoverable database-error behavior from ticket 01. A generated exercise that cannot be saved is an error; generating a fallback does not repair a storage failure.
- [ ] Verify through public HTTP/HTMX actions with fake provider success and failure responses, including invalid content, credentials absence, timeout and recoverable save errors. Simulate in-flight mutations/deletion through the fake boundary and inspect subsequent visible state and agreed schema contracts.
- [ ] Cover both surfaces, normal redirects and HTMX updates, empty/all-complete paths, updated personalization context and absence of state mutation. Reuse local exercises already available from ticket 01; additional catalog batches are not blockers and must require no provider-specific code changes.
- [ ] Follow TDD and existing module/response/dependency conventions, run app type checks and relevant tests regularly, and finish with the full suite. The owner verifies actual timing and controls manually; default tests need no live OpenAI call. Do not claim a live demonstration from fake-provider results.

