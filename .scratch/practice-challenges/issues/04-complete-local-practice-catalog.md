# 04: Complete the skill-specific local practice catalog

**What to build:** Generate and retain useful local practice for the remaining 91 catalog skills, completing one reviewed exercise for each of the 100 supplied skills alongside ticket 01's nine demo exercises.

**Blocked by:** 01 — Generate and save local practice for the demo path (complete).

**Status:** closed

**User stories:** 26–33, 39, 44

**Decision:** D20

**Delivery instructions:** Implement without TDD or red → green testing. Do not inspect the Git tree before implementation. Verify the completed change afterward at the already agreed public HTTP/HTMX and migration/schema seams as relevant; no live provider requirement or agent-run browser walkthrough.

**Catalog coverage (91 skills):**

- **Web interfaces and design (15):** HTML, CSS, JavaScript, TypeScript, React.js, Angular, Vue.js, Next.js, Vite, Bootstrap, Tailwind, jQuery, WordPress, Design, Figma.
- **Backend and mobile (26):** .NET, .NET Core, Android, C#, C++, Dart, Django, Express.js, Firebase, Flask, Flutter, Golang, GraphQL, iOS, Java, JSON, JWT, Kotlin, Laravel, Microservices, Mobile, Nest.js, Node.js, PHP, React Native, Spring Boot.
- **Data, databases and AI (22):** AI, AI Engineering, Claude Code, Data Analytics, Data Engineering, GitHub Copilot, LangChain, Machine Learning, Microsoft Power BI, MSSQL, MongoDB, MySQL, NoSQL, NumPy, OpenAI API, Oracle, Pandas, PostgreSQL, Prompt Engineering, RAG, Redis, Tableau.
- **Cloud, tooling, testing and delivery (28):** AWS, AWS Lambda, AWS S3, Agile, Azure, Azure DevOps, Bash, Cypress, DevOps, Git, GitHub Actions, GitLab, Google Cloud, Grafana, Jenkins, Jest, Jira, Kubernetes, Linux, MS 365, Microsoft Power Platform, Playwright, Postman, Project Management, RabbitMQ, Scrum, Selenium, Terraform.

- [x] Author and review one exercise for each listed skill in the existing agent-owned local catalog, keyed by the existing catalog skill ID. Preserve the nine demo exercises; do not change taxonomy identities or prerequisites.
- [x] Include a skill-specific title, contextual introduction, three to five ordered instructions, concrete expected outcome and positive estimated duration. Omit proficiency variants and difficulty grading.
- [x] Make every exercise substantively relevant to its named skill. Include appropriate design, productivity and project-management exercises rather than relabeled generic coding templates. Record content review separately from automated structural checks.
- [x] Keep fallback generation independent of credentials and network access. Where skill practice normally needs a live service or paid account, use feasible local design, inspection or sample-data work.
- [x] Expose all entries through the existing server-derived Active-step generation flow. Existing provider failure and unavailable-credential handling must select the correct skill's exercise without provider-specific changes.
- [x] Save local challenges and their ordered tasks atomically, show Local challenge and preserve results across reload/restart. Preserve earlier saved content and any task completion states introduced by ticket 06; newly generated tasks follow the shared unchecked default when tracking exists.
- [x] Validate all 100 catalog IDs, full coverage, absence of duplicate/missing entries and the agreed content structure. Verify correct selection through public HTTP/HTMX actions, preparing prerequisites and held skills through existing goal/profile interfaces.
- [x] Verify representative language, framework, database, analytics, AI-tool, cloud, testing and non-programming exercises after implementation using isolated SQLite and fake provider failures. Do not treat validator success as proof of content quality.
- [x] Add no dependencies, provider logic, new generation targets, task-progress models or infrastructure deployments. Keep authoring within Agent's existing catalog structure.
- [x] Keep this ticket independent of tickets 05–07. Complete 100-skill coverage is achieved when tickets 01 and 04 are done; task tracking and Coach completion are separate deliveries.

## Comments

Consolidates the former tickets 04–07 with the owner's approval. Coverage and content-review requirements are retained; the owner's explicit delivery instructions replace their earlier TDD requirements.

## Completion notes

Added 91 authored exercises to the existing Agent-owned catalog, preserving the nine demo exercises and covering all 100 supplied skill IDs. Kept the existing catalog shape, generation, persistence and provider flow; added no dependency, migration or UI behavior. Updated the defensive missing-content notice and README coverage information.

Post-implementation verification: 124 focused tests passed, including public HTTP/HTMX generation and restart for every catalog skill without credentials, plus 13 representative provider-failure cases. The final full suite reports 336 passed and the same three known Goals baseline failures (duplicate-text assertions and active-goal delete markup). App Pyright reports zero errors/warnings; whitespace checks pass. Implementation preceded verification, with no TDD or red → green process and no Git-tree inspection before implementation.

Independent qualitative review read all 91 new exercises individually and found them relevant to their named skills, with coherent expected artifacts and feasible local/source/design/sample-data work. This content review is separate from automated coverage and shape checks. Standards and Specification reviews both report zero findings. No live-provider call or browser walkthrough was performed; owner manual UI verification remains pending. Changes remain uncommitted.
