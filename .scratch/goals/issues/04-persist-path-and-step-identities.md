# 04: Persist path and step identities

**What to build:** Keep a durable learning path and step identity for each goal so requirement edits can change the visible path without losing the parents needed for future practice history.

**Blocked by:** 01 — Migrate the existing goal and show Goals.

**Status:** ready-for-agent

**User stories:** 17–18, 24, 26–31, 39

- [ ] Let learning_paths own persisted paths and steps. Give each path a unique goal foreign key and each step a path foreign key plus catalog skill ID, unique within its path. Reference goal identity instead of storing goal text as a substitute.
- [ ] Migrate saved goals to one path each and create step identities for every effective requirement, including derived prerequisites. Preserve intentional empty sets and current learner progress. Support fresh setup and repeated startup without duplicates.
- [ ] Reconcile requirement changes through public services: add identities for newly required skills, retain excluded steps and reuse their identities if the same skill returns to the same path.
- [ ] Exclude retained, unrequired steps from the visible current path, graph, counts, completion percentage and next-step guidance. Preserve shared prerequisites while another direct skill requires them.
- [ ] Continue deriving current order using existing prerequisite, phase and alphabetical rules. Progress continues deriving completion from current Held skills; do not persist separate authoritative progress or per-goal copies of profile skills.
- [ ] Preserve current path/graph completion controls, including out-of-order completion, repeated completion and empty/all-complete behavior. Reconciliation must not invoke the suggestion provider.
- [ ] Integrate goal initialization through public interfaces so all goals get their path and effective steps. If ticket 02 is already present, integrate its creation flow in this slice; otherwise ensure ticket 02 can consume the same public contract. Neither ticket may claim new goal creation complete with missing path identities once both are implemented.
- [ ] Verify visible requirement-edit behavior through HTTP/HTMX tests. Within the agreed migration/schema checks, verify uniqueness, foreign keys, retained/reused identities and preserved state after restart; avoid assertions coupled to private helper structure.
- [ ] Follow red → green, test upgrade from the preceding schema and run path/progress regressions. This ticket may proceed independently of tickets 02 and 03; it adds no challenge/task tables or challenge-history UI.

