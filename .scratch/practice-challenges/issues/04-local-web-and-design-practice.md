# 04: Local practice for web interfaces and design

**What to build:** Generate and retain relevant local exercises for the 15 listed web-interface and design skills through the same practice flow used by the demo path.

**Blocked by:** 01 — Generate and save local practice for the demo path.

**Status:** ready-for-agent

**User stories:** 26–33, 39, 44

**Catalog coverage (15 skills):** HTML, CSS, JavaScript, TypeScript, React.js, Angular, Vue.js, Next.js, Vite, Bootstrap, Tailwind, jQuery, WordPress, Design, Figma.

- [ ] Author one reviewed exercise for every listed skill, keyed by its existing catalog ID in the separate agent-owned local catalog. Extend the catalog using the structure established by ticket 01.
- [ ] Include a skill-specific title/introduction, three to five coherent ordered tasks, concrete expected outcome and positive estimated duration. Avoid interchangeable generic content. Design and Figma exercises must practice design work rather than assume a coding task.
- [ ] Make every listed skill's exercise usable through the explicit Active-step generation action without credentials or network access. Save it and its tasks atomically, display Local challenge and preserve the result across reload/restart.
- [ ] Validate all listed IDs and content structure and verify selection of the correct exercise through HTTP/HTMX behavior. Prepare the target as the Active step through normal goal/profile interfaces so ancestors do not accidentally select a different exercise.
- [ ] Review each exercise for relevance and achievable expected outcome separately from automated shape/coverage checks. Record that review honestly; do not equate a successful validator with meaningful content.
- [ ] Preserve prior catalog entries and saved exercise content. Add no difficulty variants, task completion state, new generation target modes, dependencies or provider-specific code. When ticket 02 is present, its fallback automatically uses these entries.
- [ ] Use red → green for newly covered behavior at the confirmed public seam with isolated SQLite/fake provider failures. Run relevant tests and type checks as applicable. Do not require tickets 02, 03 or other content batches; no agent-run browser walkthrough.

