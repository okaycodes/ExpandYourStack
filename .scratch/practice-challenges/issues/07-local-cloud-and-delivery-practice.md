# 07: Local practice for cloud, tooling, testing and delivery

**What to build:** Generate and retain relevant local exercises for the remaining 28 skills, completing skill-specific fallback coverage across the supplied catalog.

**Blocked by:** 01 — Generate and save local practice for the demo path.

**Status:** ready-for-agent

**User stories:** 26–33, 39, 44

**Catalog coverage (28 skills):** AWS, AWS Lambda, AWS S3, Agile, Azure, Azure DevOps, Bash, Cypress, DevOps, Git, GitHub Actions, GitLab, Google Cloud, Grafana, Jenkins, Jest, Jira, Kubernetes, Linux, MS 365, Microsoft Power Platform, Playwright, Postman, Project Management, RabbitMQ, Scrum, Selenium, Terraform.

- [ ] Author and review one exercise for every listed skill using ticket 01's existing agent-owned local catalog format and catalog IDs.
- [ ] Include title/introduction, three to five ordered instructions, concrete expected outcome and positive duration. Cloud, testing, infrastructure, workflow, productivity and project-management exercises must practice their own skills. Avoid a generic coding exercise for non-programming skills.
- [ ] Fallback generation must work without network access or credentials. Use feasible local/sample-data/design exercises where practical execution otherwise requires an external account or paid service; do not make app availability depend on such accounts.
- [ ] Generate through the same Active-step action, label Local challenge and persist ordered tasks atomically. Verify correct exercise selection through public HTTP/HTMX behavior and preserved results after reload/restart.
- [ ] Validate listed IDs, coverage and shape; prepare prerequisite/profile state through public interfaces as needed. Review all content separately from validators, including explicit non-programming examples.
- [ ] Preserve other catalog entries and existing saved text. Do not add generation target modes, difficulty variants, task-progress models, provider-specific code, new dependencies or infrastructure deployments.
- [ ] Follow TDD at the confirmed HTTP/schema seams with isolated SQLite and fake provider failures. Run relevant checks and report only coverage actually present. This batch has no dependency on other content tickets; complete 100-skill coverage is achieved only when tickets 01 and 04–07 are all done.
- [ ] Keep the catalog extensible through the existing lookup and require no AI/history integration changes when ticket 02 or 03 is implemented. Manual UI verification remains with the owner; no agent-run browser walkthrough is required.
