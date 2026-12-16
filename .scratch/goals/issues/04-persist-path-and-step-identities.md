# 04: Persist path and step identities

**What to build:** Keep a durable learning path and step identity for each goal so requirement edits can change the visible path without losing the parents needed for future practice history.

**Blocked by:** 01 — Migrate the existing goal and show Goals.

**Status:** closed

**User stories:** 17–18, 24, 26–31, 39

- [x] Let learning_paths own persisted paths and steps. Give each path a unique goal foreign key and each step a path foreign key plus catalog skill ID, unique within its path. Reference goal identity instead of storing goal text as a substitute.
- [x] Migrate saved goals to one path each and create step identities for every effective requirement, including derived prerequisites. Preserve intentional empty sets and current learner progress. Support fresh setup and repeated startup without duplicates.
- [x] Reconcile requirement changes through public services: add identities for newly required skills, retain excluded steps and reuse their identities if the same skill returns to the same path.
- [x] Exclude retained, unrequired steps from the visible current path, graph, counts, completion percentage and next-step guidance. Preserve shared prerequisites while another direct skill requires them.
- [x] Continue deriving current order using existing prerequisite, phase and alphabetical rules. Progress continues deriving completion from current Held skills; do not persist separate authoritative progress or per-goal copies of profile skills.
- [x] Preserve current path/graph completion controls, including out-of-order completion, repeated completion and empty/all-complete behavior. Reconciliation must not invoke the suggestion provider.
- [x] Integrate goal initialization through public interfaces so all goals get their path and effective steps. If ticket 02 is already present, integrate its creation flow in this slice; otherwise ensure ticket 02 can consume the same public contract. Neither ticket may claim new goal creation complete with missing path identities once both are implemented.
- [x] Verify visible requirement-edit behavior through HTTP/HTMX tests. Within the agreed migration/schema checks, verify uniqueness, foreign keys, retained/reused identities and preserved state after restart; avoid assertions coupled to private helper structure.
- [x] Follow red → green, test upgrade from the preceding schema and run path/progress regressions. This ticket may proceed independently of tickets 02 and 03; it adds no challenge/task tables or challenge-history UI.


## Comments

2026-12-16 — Implemented durable goal-owned paths and retained/reused step identities through public services, including startup migration and goal creation. Visible paths continue using current effective requirements and profile-held skills; reconciliation does not call the suggestion provider. No challenge/task tables or ticket 05 changes.

The implementer verified red → green (initial missing-table failure), six new identity HTTP/schema tests, the full suite (174 passed in 7.27s), app Pyright with zero errors, and a clean whitespace check. Independent standards review reported zero hard violations and zero code smells; independent specification review reported zero findings. Each reviewer reran the six identity tests successfully. No manual browser walkthrough or live provider check was performed.

Closeout leaves ticket 04 implementation uncommitted on the existing branch; its future commit needs a `Decision: D19` trailer. Ticket 05 remains pending. No ticket 03/04 worktrees were created; existing user worktrees are preserved.
