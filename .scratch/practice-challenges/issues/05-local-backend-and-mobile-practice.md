# 05: Local practice for backend and mobile

**What to build:** Generate and retain relevant local exercises for the 26 listed backend and mobile skills through the existing practice flow.

**Blocked by:** 01 — Generate and save local practice for the demo path.

**Status:** ready-for-agent

**User stories:** 26–33, 39, 44

**Catalog coverage (26 skills):** .NET, .NET Core, Android, C#, C++, Dart, Django, Express.js, Firebase, Flask, Flutter, Golang, GraphQL, iOS, Java, JSON, JWT, Kotlin, Laravel, Microservices, Mobile, Nest.js, Node.js, PHP, React Native, Spring Boot.

- [ ] Author and review one skill-specific exercise per listed skill using existing skill IDs and ticket 01's agent-owned local catalog structure.
- [ ] Include title/introduction, three to five ordered instructions, concrete expected outcome and positive duration. Make language, framework, protocol/data-format and mobile exercises appropriate to their respective skills, without proficiency variants or grading.
- [ ] Exercise generation through the existing Active-step action without credentials/network access, showing Local challenge and saving ordered tasks through the same atomic transaction. Retain results after reload/restart.
- [ ] Verify catalog IDs, structure and correct skill selection through public HTTP/HTMX tests, setting up goal/profile context so prerequisites do not redirect generation to another Active step. Include representative language, backend, data-format/security and mobile examples.
- [ ] Review all 26 exercises for substantive skill relevance and achievable outcomes; record content review separately from automated coverage results. Avoid generic exercises relabeled for different skills.
- [ ] Preserve existing entries and saved history. Do not add new provider logic, target-selection modes, task progress, difficulty variants or dependencies. Ticket 02 consumes the entries automatically when present.
- [ ] Follow TDD at the agreed public seam, use isolated SQLite and fake provider failures and run relevant verification. This batch depends only on ticket 01; do not gate it on AI integration, history or other catalog batches. Manual UI verification remains with the owner.

