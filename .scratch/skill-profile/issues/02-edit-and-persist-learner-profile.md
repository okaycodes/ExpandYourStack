# 02: Edit and persist the learner profile

**What to build:** The learner can update their goal and profile skills through the browser, including adding or removing catalog skills and changing proficiency or experience. The dashboard reflects successful changes, and those changes remain saved across reloads and application restarts.

**Blocked by:** 01 — Show the seeded learner profile from the skill graph.

**Status:** ready-for-agent

- [ ] Allow the learner to edit the free-text goal.
- [ ] Allow the learner to add skills from the supplied graph and remove skills from the profile.
- [ ] Allow each profile skill’s proficiency to be set to Basic, Intermediate, Advanced, or Expert.
- [ ] Allow each profile skill’s experience to be set to a nonnegative whole number of years.
- [ ] Reject unknown graph skills and invalid proficiency or experience values without replacing the saved profile.
- [ ] Return rendered profile content after a successful update so the browser shows the saved values.
- [ ] Verify successful edits, invalid updates, and persistence across reloads and a new app instance using FastAPI `TestClient` and an isolated database.
