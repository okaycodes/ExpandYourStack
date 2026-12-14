# 03: Separate learner profile actions

**What to build:** The learner can save the goal and skill entries, add one skill, and remove one skill through distinct actions. Successful requests refresh the profile section, and invalid or unknown skills return 422 without changing saved data.

**Blocked by:** None (can start immediately).

**Status:** ready-for-human

- [x] Save goal and skill entries through `PUT /profile`, preserving the four proficiency levels and rejecting malformed entries.
- [x] Add one graph skill with Basic proficiency and zero years through `POST /profile/skills`.
- [x] Remove one graph skill through `DELETE /profile/skills/{skill_id}`.
- [x] Return updated dashboard content for each successful action and centralize profile error handling.
- [x] Verify service and HTTP behavior with isolated database tests.

## Review notes

- `uv run pytest -q` passes (36 tests).
- Standards and spec reviews found no blocking issues.
- The save route requires the requested HTMX PUT; ordinary non-HTMX form submission is not supported.
