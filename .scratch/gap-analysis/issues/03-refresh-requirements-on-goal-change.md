# 03: Refresh requirements when the goal changes

**What to build:** When the learner changes the current goal text, have the agent suggest direct goal skills from the supplied catalog and update that goal's requirements. Keep manual edits until the next actual goal-text change, and preserve usable requirements if the provider or response fails.

**Blocked by:** 02 — Search and edit goal skills.

**Status:** ready-for-agent

- [ ] Supply the catalog's skill IDs and names to the agent and require a list of catalog IDs as the suggestion result.
- [ ] Only request suggestions when the saved goal text actually changes; a same-text profile save or dashboard reload does not call the agent.
- [ ] Replace the saved direct goal skills with a valid suggestion. Manual additions/removals remain saved until the next goal-text change.
- [ ] Reject the whole result if it is malformed, empty, or contains any unknown skill ID; do not partially apply it.
- [ ] On provider or response failure, use the seven agreed skills for the exact demo goal. For other goals, match catalog skill names and derive ancestors; if there are no matches, preserve existing requirements and show a notice.
- [ ] Keep LLM suggestion behavior behind the agent feature's public service; keep prerequisite expansion and gap calculation deterministic in gap analysis.
- [ ] Verify success, same-text no-call behavior, provider failures, malformed/empty output, unknown IDs, and each fallback path through FastAPI `TestClient` using a fake provider and isolated SQLite. Do not require credentials or live OpenAI calls.
