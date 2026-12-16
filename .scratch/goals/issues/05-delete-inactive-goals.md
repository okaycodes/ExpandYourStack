# 05: Delete inactive goals with cascading removal

**What to build:** Permanently remove an unwanted inactive goal and its owned learning records through a clear confirmation, while protecting the Active goal, learner skills and other goals.

**Blocked by:** 02 — Create a goal without losing previous goals; 04 — Persist path and step identities.

**Status:** closed

**User stories:** 32–38, 40–41

- [x] Offer Delete for inactive goals on Goals. Confirm by goal name and explain that the path and related history will be permanently removed. Cancel and Escape leave all records unchanged.
- [x] Omit or disable deletion for the Active goal. Enforce the same restriction on the server, including direct and stale requests. Require the learner to select another goal before deleting the old one; never select a replacement automatically.
- [x] Cascade removal through the inactive goal's direct requirements, saved path and all steps, including retained excluded steps. Use appropriate foreign keys and public lifecycle interfaces; keep owning persistence operations in their features.
- [x] Preserve the learner profile, all held skill details, the active reference and every unrelated goal and its records. Reject unknown/invalid goal references without modifying saved goals.
- [x] Keep deletion atomic. On a persistence failure, preserve the whole goal and its related records and provide recoverable feedback. Support HTMX responses and ordinary form redirects with accurate success/error states.
- [x] Test cancellation, successful deletion, active-goal rejection, unknown references, retained excluded-step removal and restart. Check visible behavior through HTTP/HTMX and cascade integrity through the agreed schema integration seam using isolated SQLite.
- [x] Build a verifiable fixture by creating a second goal, making the first inactive. Ticket 03 is not a blocker: creation already supplies an inactive goal; when activation is available, also verify making an old goal active protects it from deletion.
- [x] Keep foreign-key relationships suitable for Step 7's future challenge/task cascades, but do not introduce empty tables or claim to test future records. Archive, restore and undelete remain out of scope.
- [x] Follow red → green and run relevant goal, migration and cross-view regressions. The owner performs manual UI verification; do not report a browser walkthrough as completed.

## Comments

2026-12-16 — Implemented inactive-only deletion with named permanent-removal confirmation, server-side active/ownership validation, atomic foreign-key cascades and recoverable HTMX/form feedback. HTTP/schema tests cover successful removal including retained excluded steps, active and reactivated stale requests, invalid/unknown/foreign/oversized IDs, preservation of profile skills and unrelated goals, restart, and a database-trigger cascade abort followed by rollback and retry. Red → green began with the missing deletion endpoint returning 404. No challenge/task tables, archive or restore behavior were added.

The implementer verified the full suite (178 passed), app Pyright (zero errors), djlint and a clean whitespace check before the final CSS correction. Standards review reported zero hard violations; its optional duplicate-handler observation was left unchanged. Specification review identified a dialog CSS selector mismatch; the corrected selectors now share Add/Delete dialog width, backdrop, actions and idle/pending styles. The reviewer rechecked that finding and reported no remaining concrete findings. After that CSS-only correction, all four deletion tests passed, the stylesheet returned HTTP 200 with text/css, and the whitespace check passed. The full suite was not repeated after the CSS-only correction.

Cancel and Escape controls were checked through rendered markup and inspection only. No browser walkthrough was performed; the owner still needs to verify actual dialog cancellation, Escape and pending interaction visually. Checked acceptance items record implementation and automated evidence, not completion of that manual walkthrough.

All five goal implementation tickets are complete and need a `Decision: D19` trailer when committed. No worktrees were created or modified for closeout.
