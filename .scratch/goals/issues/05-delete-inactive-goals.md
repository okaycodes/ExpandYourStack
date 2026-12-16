# 05: Delete inactive goals with cascading removal

**What to build:** Permanently remove an unwanted inactive goal and its owned learning records through a clear confirmation, while protecting the Active goal, learner skills and other goals.

**Blocked by:** 02 — Create a goal without losing previous goals; 04 — Persist path and step identities.

**Status:** ready-for-agent

**User stories:** 32–38, 40–41

- [ ] Offer Delete for inactive goals on Goals. Confirm by goal name and explain that the path and related history will be permanently removed. Cancel and Escape leave all records unchanged.
- [ ] Omit or disable deletion for the Active goal. Enforce the same restriction on the server, including direct and stale requests. Require the learner to select another goal before deleting the old one; never select a replacement automatically.
- [ ] Cascade removal through the inactive goal's direct requirements, saved path and all steps, including retained excluded steps. Use appropriate foreign keys and public lifecycle interfaces; keep owning persistence operations in their features.
- [ ] Preserve the learner profile, all held skill details, the active reference and every unrelated goal and its records. Reject unknown/invalid goal references without modifying saved goals.
- [ ] Keep deletion atomic. On a persistence failure, preserve the whole goal and its related records and provide recoverable feedback. Support HTMX responses and ordinary form redirects with accurate success/error states.
- [ ] Test cancellation, successful deletion, active-goal rejection, unknown references, retained excluded-step removal and restart. Check visible behavior through HTTP/HTMX and cascade integrity through the agreed schema integration seam using isolated SQLite.
- [ ] Build a verifiable fixture by creating a second goal, making the first inactive. Ticket 03 is not a blocker: creation already supplies an inactive goal; when activation is available, also verify making an old goal active protects it from deletion.
- [ ] Keep foreign-key relationships suitable for Step 7's future challenge/task cascades, but do not introduce empty tables or claim to test future records. Archive, restore and undelete remain out of scope.
- [ ] Follow red → green and run relevant goal, migration and cross-view regressions. The owner performs manual UI verification; do not report a browser walkthrough as completed.
