# 04: Complete the skill-specific local practice catalog

**What to build:** Generate and retain useful local practice for the remaining 91 catalog skills, completing one reviewed exercise for each of the 100 supplied skills alongside ticket 01's nine demo exercises.

**Blocked by:** 01 — Generate and save local practice for the demo path (complete).

**Status:** ready-for-agent

**User stories:** 26–33, 39, 44

**Decisions:** D20, D22

**Delivery instructions:** Implement without TDD or red → green testing. Do not inspect the Git tree before implementation. Verify the completed change afterward at the already agreed public HTTP/HTMX and migration/schema seams as relevant; no live provider requirement or agent-run browser walkthrough.

**Catalog coverage (91 skills):**

- **Web interfaces and design (15):** HTML, CSS, JavaScript, TypeScript, React.js, Angular, Vue.js, Next.js, Vite, Bootstrap, Tailwind, jQuery, WordPress, Design, Figma.
- **Backend and mobile (26):** .NET, .NET Core, Android, C#, C++, Dart, Django, Express.js, Firebase, Flask, Flutter, Golang, GraphQL, iOS, Java, JSON, JWT, Kotlin, Laravel, Microservices, Mobile, Nest.js, Node.js, PHP, React Native, Spring Boot.
- **Data, databases and AI (22):** AI, AI Engineering, Claude Code, Data Analytics, Data Engineering, GitHub Copilot, LangChain, Machine Learning, Microsoft Power BI, MSSQL, MongoDB, MySQL, NoSQL, NumPy, OpenAI API, Oracle, Pandas, PostgreSQL, Prompt Engineering, RAG, Redis, Tableau.
- **Cloud, tooling, testing and delivery (28):** AWS, AWS Lambda, AWS S3, Agile, Azure, Azure DevOps, Bash, Cypress, DevOps, Git, GitHub Actions, GitLab, Google Cloud, Grafana, Jenkins, Jest, Jira, Kubernetes, Linux, MS 365, Microsoft Power Platform, Playwright, Postman, Project Management, RabbitMQ, Scrum, Selenium, Terraform.

- [ ] Author and review one exercise for each listed skill in the existing agent-owned local catalog, keyed by the existing catalog skill ID. Preserve the nine demo exercises; do not change taxonomy identities or prerequisites.
- [ ] Include a skill-specific title, contextual introduction, three to five ordered instructions, concrete expected outcome and positive estimated duration. Omit proficiency variants and difficulty grading.
- [ ] Make every exercise substantively relevant to its named skill. Include appropriate design, productivity and project-management exercises rather than relabeled generic coding templates. Record content review separately from automated structural checks.
- [ ] Keep fallback generation independent of credentials and network access. Where skill practice normally needs a live service or paid account, use feasible local design, inspection or sample-data work.
- [ ] Expose all entries through the existing server-derived Active-step generation flow. Existing provider failure and unavailable-credential handling must select the correct skill's exercise without provider-specific changes.
- [ ] Save local challenges and their ordered tasks atomically, show Local challenge and preserve results across reload/restart. Preserve earlier saved content and any task completion states introduced by ticket 06; newly generated tasks follow the shared unchecked default when tracking exists.
- [ ] Validate all 100 catalog IDs, full coverage, absence of duplicate/missing entries and the agreed content structure. Verify correct selection through public HTTP/HTMX actions, preparing prerequisites and held skills through existing goal/profile interfaces.
- [ ] Verify representative language, framework, database, analytics, AI-tool, cloud, testing and non-programming exercises after implementation using isolated SQLite and fake provider failures. Do not treat validator success as proof of content quality.
- [ ] Add no dependencies, provider logic, new generation targets, task-progress models or infrastructure deployments. Keep authoring within Agent's existing catalog structure.
- [ ] Keep this ticket independent of tickets 05–07. Complete 100-skill coverage is achieved when tickets 01 and 04 are done; task tracking and Coach completion are separate deliveries.

## Comments

Consolidates the former tickets 04–07 with the owner's approval. Coverage and content-review requirements are retained; D22 replaces their earlier TDD instructions for this delivery.
