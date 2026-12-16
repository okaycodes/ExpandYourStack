# 03: Switch between saved goals

**What to build:** Make a previous goal active from Goals and resume its saved requirements with progress recalculated from the learner's current skills.

**Blocked by:** 02 — Create a goal without losing previous goals.

**Status:** closed

**User stories:** 19–27, 31, 36, 40–41

- [x] Offer Make active for saved inactive goals. Resolve and validate the selected goal through goals's public service and enforce ownership of the active reference through skill_profile's interface.
- [x] Reuse saved requirements, including manual selections and intentionally empty sets. Activation and repeated activation must make no suggestion-provider calls or regenerate requirements.
- [x] Recalculate Completed, Active and Pending from current exact held-skill membership. Skills learned under another goal count; profile skill removal makes the skill missing again when any affected goal is viewed.
- [x] Keep Dashboard goal/metrics, graph, full and preview paths, coach preview and dedicated coach consistent after activation. Preserve existing empty and all-complete states and out-of-order completion rules.
- [x] Support HTMX updates and normal form redirects, with clear pending, success and recoverable error feedback. Reject unknown/invalid goal references without changing the current selection.
- [x] Persist active selection across reload and app restart. Preserve other goals, requirement sets and held profile details. Do not add archive/restore or automatic goal replacement.
- [x] Test through public HTTP/HTMX routes with isolated SQLite and fake providers. Create goals with distinct manual requirements, switch repeatedly, complete and remove shared skills, and verify subsequent reads and restart. Assert zero provider calls for activation.
- [x] Follow red → green and run affected regressions. This ticket does not require saved path identities to calculate correct progress; consume the public path interface so ticket 04 can add persistence independently.


## Comments

2026-12-16 — Implemented through red → green HTTP/HTMX tests for saved-goal activation, manual and empty requirement reuse, restart, global held-skill recalculation, idempotence, ownership validation and write-failure rollback. Standards review found no blocking violations. Spec review found oversized goal references returning 500; bounded references to SQLite’s signed 64-bit range and verified recoverable regular/HTMX responses for overflow and very long input. Expanded checks cover dashboard metrics, graph, preview/full path and coach, and all-complete goals.

Owner review also requested feature-owned error responses. Moved the invalid-reference adapter into Goals responses and profile-error response dispatch into skill profile responses; the application module now registers feature handlers and retains only the generic application-error response. Final verification after that correction: 168 tests passed, app Pyright zero errors, and whitespace checks passed. No live provider calls or manual browser walkthrough. Branch/worktree setup was canceled; source changes remain uncommitted on the existing branch. Tickets 04 and 05 remain untouched.
