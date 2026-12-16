# 07: Complete the Active skill from Coach

**What to build:** Explicitly mark the current Active skill complete from a fully checked challenge, stay in Coach and continue with the next step without automatic generation.

**Blocked by:** 06 — Save challenge task checkboxes.

**Status:** ready-for-agent

**User stories:** 42, 45, 56–64

**Decisions:** D21, D22

**Delivery instructions:** Implement without TDD or red → green testing. Do not inspect the Git tree before implementation. Verify the completed change afterward using the confirmed public HTTP/HTMX seam with isolated SQLite and fake providers, plus schema checks where required. Manual browser verification remains with the owner.

- [ ] Reveal Mark skill complete in Coach only when every task in the displayed challenge is saved as checked and its originating goal/step is the learner's current Active goal/step. The skill must not already be held.
- [ ] Allow any fully checked saved challenge for that same Active step to qualify, including an older exercise selected through ticket 03's history. Inspecting another skill's history must not authorize completion of the current recommendation.
- [ ] Revalidate all eligibility rules on the server at submission. Reject unchecked/unsaved tasks, goal switches, changed Active steps, excluded/deleted origins and invalid/unowned references. Repeated or stale submissions must never complete the next step or recreate deleted parents/history.
- [ ] Checking the final task only reveals the action; it does not automatically complete a skill. Require a separate explicit submission.
- [ ] Agent owns challenge eligibility and Coach presentation, then delegates skill completion through Progress's public service. Keep authoritative held-skill state with skill profile, existing learner-wide completion, Basic/zero-year defaults and existing held details intact.
- [ ] After success, remain in Coach and refresh goal progress and the recommendation. Show the next Active step's latest saved challenge or Create action; if all requirements are complete, show all-complete guidance. Do not invoke the provider automatically.
- [ ] Preserve task checks and challenge history after skill completion. Unchecking a historical task must not reverse the held skill; removing a held skill elsewhere leaves checks saved and requires a new explicit completion action to re-complete it.
- [ ] Keep Learning Path and graph completion available without challenge/task gating, including existing out-of-order completion behavior. Do not move those rules into Agent persistence or add private cross-feature model access.
- [ ] Support normal submissions/redirects and HTMX updates with committed success, pending feedback, duplicate-click protection and recoverable stale/save-error handling. A failed action must not report completion or complete an unrelated skill.
- [ ] Verify incomplete/fully checked challenges, older eligible exercises, repeated requests, concurrent goal/step/task changes, excluded/deleted origins, save failures, next-step/all-complete responses and unchanged Path/graph behavior after implementation. Confirm no provider calls from checkbox or completion actions.
- [ ] Preserve existing history links and support the bottom control layout when ticket 05 is present. Add no dependency on catalog authoring or Dashboard presentation, no automatic grading and no separate challenge-completion model.

## Comments

Publishes the previously proposed ticket 10 as ticket 07. Task persistence is the genuine blocker; history is already implemented. Tickets 04 and 05 are independent.
