# 06: Local practice for data, databases and AI

**What to build:** Generate and retain relevant local exercises for the 22 listed data, database and AI skills through the existing practice flow.

**Blocked by:** 01 — Generate and save local practice for the demo path.

**Status:** ready-for-agent

**User stories:** 26–33, 39, 44

**Catalog coverage (22 skills):** AI, AI Engineering, Claude Code, Data Analytics, Data Engineering, GitHub Copilot, LangChain, Machine Learning, Microsoft Power BI, MSSQL, MongoDB, MySQL, NoSQL, NumPy, OpenAI API, Oracle, Pandas, PostgreSQL, Prompt Engineering, RAG, Redis, Tableau.

- [ ] Author and review one exercise per listed skill in ticket 01's separate agent-owned catalog, keyed by the existing catalog ID.
- [ ] Include a specific title/introduction, three to five ordered tasks, concrete expected outcome and positive duration. Distinguish database, data-processing, analytics, model/workflow and AI-tool skills meaningfully. Omit difficulty and proficiency-based variants.
- [ ] Local challenge generation itself must require no credentials or network. Where practicing a skill normally uses an external tool/API, provide a feasible local design, inspection or sample-data exercise rather than assuming live credentials in the fallback instructions.
- [ ] Make every entry available through the existing Active-step action and persist it with ordered tasks atomically. Verify labeling, selected skill and survival across reload/restart through public HTTP/HTMX behavior.
- [ ] Validate IDs, required structure and coverage; set prerequisite/profile context through established interfaces to target each skill correctly. Use representative database, analytics and AI examples and review all entries for relevance separately from structural checks.
- [ ] Preserve previous catalog entries and saved history. Do not add providers, install tools, introduce new dependencies, create task progress or invoke live external services as part of tests. Ticket 02 automatically uses these fallback entries when present.
- [ ] Follow red → green using isolated SQLite and fake provider failures at confirmed seams. Run relevant checks; this batch depends only on ticket 01, with owner manual UI verification and no agent-run browser walkthrough.

