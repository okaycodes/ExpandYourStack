# 05: Focus practice in AI Learning Coach

**What to build:** Use Dashboard as a compact next-step entry point and AI Learning Coach as the dedicated practice workspace, with explicit initial generation and an accessible regeneration icon below the exercise.

**Blocked by:** None (tickets 01–03 are complete).

**Status:** closed

**User stories:** 1–4, 31–36, 42, 45–49

**Decision:** D21

**Delivery instructions:** Implement without TDD or red → green testing. Do not inspect the Git tree before implementation. Verify the completed change afterward using the confirmed public HTTP/HTMX seam, isolated SQLite and fake providers. Manual browser verification remains with the owner.

- [x] Restore Dashboard's compact next-step card and link to AI Learning Coach. Render no challenge details, task controls, generation, Regenerate or Retry AI actions on Dashboard. Preserve empty/all-complete guidance and the current recommendation.
- [x] Keep Coach's default exercise scoped to the current Active step, preserving ticket 03's existing history navigation and explicit older selection. If the Active step has no saved challenge, show Create practice challenge even when other steps have history.
- [x] Keep initial generation explicit. Direct loading, navigation, refresh and history inspection must not call the provider or create an exercise.
- [x] Place regeneration below the challenge as an icon button with a clear accessible name. For a local result, retain its saved fallback reason and make Retry AI identifiable through that control. Do not regenerate automatically.
- [x] Continue targeting the server-derived current Active step, including when the learner is inspecting another step's history. Keep historical origin visible and preserve all earlier challenges.
- [x] Preserve immediate pending feedback, duplicate-click prevention, the ten-second delayed message, one-minute provider deadline and usable retry/error behavior. Clear pending states after success, local fallback, network failure or storage failure.
- [x] Support normal forms/redirects, HTMX actions, direct navigation and history restoration. Errors from Coach generation remain in the dedicated workspace with recoverable feedback.
- [x] Preserve existing history behavior and any checkbox/completion controls delivered by tickets 06–07. This presentation change must not implement or gate their persistence or progress rules.
- [x] Keep exercise presentation and controls Agent-owned, Dashboard responsible only for composition and feature-specific CSS within its owner. Reuse existing dependencies, public interfaces and response conventions; add no framework or dependency.
- [x] Verify rendered Dashboard/Coach behavior, target selection, absence of generation on reads, normal/HTMX success/failure and existing progress/history behavior after implementation. Run relevant existing checks and app type checking; actual timing, keyboard and responsive checks remain manual.

## Comments

Publishes the previously proposed ticket 08 as ticket 05. It is independent of catalog authoring and checkbox persistence; ticket 03 already supplies Active-step default selection and history.

## Completion notes

Dashboard now renders only the compact recommendation/link and no longer queries saved challenges. Coach keeps saved exercise details, history and explicit creation; regeneration/Retry AI uses an accessible icon below the exercise. Generation always returns to Coach through normal redirects or HTMX fragments. Removed unused goal-wide latest-exercise helpers; kept the existing provider, persistence and pending/deadline behavior. No schema, dependency or framework changes.

Post-implementation verification: the full suite reports 340 passed with the same three known Goals baseline failures. App Pyright reports zero errors/warnings, template lint and whitespace checks pass, and independent Standards and Specification reviews have zero findings. New HTTP checks cover compact direct/HTMX/restored Dashboard previews, no generation on reads, accessible icon placement, local retry, Coach redirects and Create for the next Active step without a saved challenge. Existing persistence assertions now read exercise details from Coach rather than Dashboard.

Implemented without TDD, red → green testing or Git-tree inspection before implementation, per the owner's instructions. Manual visual, keyboard, responsive and actual timing verification remains pending; no browser walkthrough or live API call was performed. Tickets 06–07 remain open. Changes are uncommitted.
