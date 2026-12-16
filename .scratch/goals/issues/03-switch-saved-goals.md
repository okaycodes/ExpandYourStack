# 03: Switch between saved goals

**What to build:** Make a previous goal active from Goals and resume its saved requirements with progress recalculated from the learner's current skills.

**Blocked by:** 02 — Create a goal without losing previous goals.

**Status:** ready-for-agent

**User stories:** 19–27, 31, 36, 40–41

- [ ] Offer Make active for saved inactive goals. Resolve and validate the selected goal through goals's public service and enforce ownership of the active reference through skill_profile's interface.
- [ ] Reuse saved requirements, including manual selections and intentionally empty sets. Activation and repeated activation must make no suggestion-provider calls or regenerate requirements.
- [ ] Recalculate Completed, Active and Pending from current exact held-skill membership. Skills learned under another goal count; profile skill removal makes the skill missing again when any affected goal is viewed.
- [ ] Keep Dashboard goal/metrics, graph, full and preview paths, coach preview and dedicated coach consistent after activation. Preserve existing empty and all-complete states and out-of-order completion rules.
- [ ] Support HTMX updates and normal form redirects, with clear pending, success and recoverable error feedback. Reject unknown/invalid goal references without changing the current selection.
- [ ] Persist active selection across reload and app restart. Preserve other goals, requirement sets and held profile details. Do not add archive/restore or automatic goal replacement.
- [ ] Test through public HTTP/HTMX routes with isolated SQLite and fake providers. Create goals with distinct manual requirements, switch repeatedly, complete and remove shared skills, and verify subsequent reads and restart. Assert zero provider calls for activation.
- [ ] Follow red → green and run affected regressions. This ticket does not require saved path identities to calculate correct progress; consume the public path interface so ticket 04 can add persistence independently.

