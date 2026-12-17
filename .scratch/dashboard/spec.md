# Step 5 — ExpandStack dashboard and detail views

**Status:** ready-for-agent

## Problem Statement

The learner has to scan an editable profile, requirement cards and the entire learning path on one page to answer three questions. What am I working towards? How far have I come? What should I do next? The current page gives editing and exploration as much space as the next action. It also makes prerequisite relationships difficult to follow across cards.

## Solution

Give the learner a ExpandStack overview with the current goal, live progress, a preview of the next step with the AI Learning Coach, a short learning path and an interactive graph. Keep common actions close to the overview. Provide dedicated views for managing the profile, following the complete path, exploring and editing goal requirements, and seeing the coach recommendation. Each view remains reachable by a normal link. My Profile summarises held skills and lets the learner manage one skill at a time. Dashboard is the only place to edit the learning goal.

## User Stories

1. As a learner, I want to recognise ExpandStack and its “Expand your capabilities” tagline across views, so that I know I am in the same workspace.
2. As a learner, I want to navigate between Dashboard, My Profile, Learning Path, Skill Gap Analysis and AI Learning Coach, so that I can concentrate on one task at a time.
3. As a learner, I want to open, bookmark and reload each view directly, so that I can return to the same destination.
4. As a learner, I want navigation to update the current address and support Back and Forward, so that I can retrace my steps.
5. As a learner, I want to see my current goal and overall progress first, so that I can assess where I stand.
6. As a learner, I want to see how many skills my profile contains, so that I can recognise skills beyond this goal.
7. As a learner, I want to see how many requirements remain unheld, so that I can estimate the remaining work.
8. As a learner, I want a completion count, percentage and progress bar based on the same requirements, so that I can trust the numbers.
9. As a learner, I want Edit goal to open my existing goal and explain how a change affects requirements, so that I can make an informed choice.
10. As a learner, I want to cancel a goal edit without saving, so that I can keep my current goal and manual choices.
11. As a learner, I want to save a new goal without losing my profile skills or their details, so that I can reuse what I already know.
12. As a learner, I want to know when my previous requirements were kept after a failed suggestion, so that I can adjust them manually.
13. As a learner, I want to add and remove catalog skills in My Profile and edit proficiency and years of experience, so that my profile reflects my abilities.
14. As a learner, I want to see up to five ordered steps including the active step, so that I can focus on what comes next.
15. As a learner, I want to open the full learning path from the preview, so that I can review every requirement and its status.
16. As a learner, I want to distinguish completed, active and pending steps, so that I can see both progress and the recommendation.
17. As a learner, I want to see prerequisites connected to dependent skills, so that I understand why each requirement appears.
18. As a learner, I want the graph to select my active step initially, so that I can locate the recommendation.
19. As a learner, I want to inspect another skill’s name, held status, role and relationships, so that I can explore without changing the recommendation.
20. As a learner, I want to expand the dashboard graph into Skill Gap Analysis, so that I can manage my requirements.
21. As a learner, I want to search the full catalog and add or remove direct goal skills, so that I can tailor the path.
22. As a learner, I want shared prerequisites to remain while still required, so that editing one branch preserves the others.
23. As a learner, I want to mark a missing requirement complete from either the graph or the path, so that I can record progress where I am working.
24. As a learner, I want to complete a pending step out of order, so that the suggested sequence accommodates skills I acquire independently.
25. As a learner, I want affected counts, statuses and recommendations to refresh after an edit, so that I can see its effect immediately.
26. As a learner, I want the coach preview and dedicated coach view to identify the same active step, so that I get consistent guidance.
27. As a learner, I want a clear way to find goal skills when no requirements remain, so that I can rebuild my path.
28. As a learner, I want to see when every requirement is complete, so that I know there is no next step.
29. As a learner, I want clear feedback while an action runs, succeeds or fails, so that I know whether to wait, continue or correct my input.
30. As a learner on a small screen, I want collapsible navigation, stacked sections and readable graph labels, so that I can use the same features on my phone.
31. As a learner, I want to see my skill counts and average experience, so that I can understand my profile at a glance.
32. As a learner, I want to add a catalog skill with its proficiency and experience in one action, so that the saved entry is accurate from the start.
33. As a learner, I want to edit one held skill independently, so that saving it leaves my goal and other entries intact.
34. As a learner, I want to know whether removing a skill affects my goal before I confirm, so that I can avoid losing progress unintentionally.
35. As a learner on a phone, I want to read and manage each held skill without scrolling sideways, so that I can review my entire profile.

## Implementation Decisions

### Navigation and presentation

- Under D16, load shared and feature-owned stylesheets in the initial shell. Keep each feature's CSS and responsive rules beside its templates and reuse the same styles during HTMX navigation.

- Under D15, the dashboard feature owns home navigation, overview rendering and composition through public feature services. Profile editing remains in skill profile. Successful non-HTMX profile PUT and skill DELETE actions redirect to the overview. Ordinary POST forms keep their My Profile redirects.

- Follow decision D14. Keep the dashboard at the existing home destination. Give each of the five views a distinct, directly loadable URL. Render a complete Jinja page for normal navigation and the appropriate content for HTMX navigation. Keep the address, navigation state and visible view in sync. Existing panel refreshes must continue to return the requested panel without nesting the page shell.
- Use the shared layout for branding, navigation and common visual elements. Keep feature-specific templates and controls with their owners. Reuse the existing FastAPI, Jinja, HTMX and CSS stack and local assets. No new dependency, persistence model or architectural layer is approved.
- Follow the design guide and approved desktop reference. Use the light theme, primary colour `#176b57`, left sidebar, spacious cards and consistent typography, icons and component states. Omit the header avatar, notification bell and skill descriptions throughout.
- On desktop, group the goal and progress overview with the three metrics, place the coach across the full content width, then show the path on the left and the graph on the right. On small screens collapse the sidebar and stack goal, metrics, coach, path and graph in that order. Preserve readable labels and usable controls.

### Goal, profile and metrics

- Skill profile owns the learner's goal and held skills. My Profile retains catalog-backed additions, removal and editing of proficiency and nonnegative whole years of experience. Preserve existing saved data and single-learner scope.
- Edit goal opens a prefilled modal with Save, Cancel and a warning that changing the goal regenerates requirements. Cancel has no side effects. A goal-only save must preserve every profile entry and its details, including skills outside the goal.
- Trigger suggestions only on an actual goal change. Preserve existing validation, deterministic fallback, manual edits on unchanged saves, and the visible notice when no match is found. Support both HTMX updates and regular form redirects.
- Count all distinct profile skills as Current skills. Skills to learn counts unheld goal requirements. Goal progress uses the number of held requirements divided by all distinct requirements, including derived prerequisites. Round to the nearest whole percent. Use the same counts for the progress bar, summary and path. An empty set shows 0% and a prompt to add requirements.

### My Skill Profile

- Follow the approved My Profile reference and design guide. Keep My Profile in the sidebar and use My Skill Profile as the page heading. Dashboard is the only goal-editing UI. This supersedes the inline editor in ticket 01. Keep skill profile responsible for the goal and all held skills.
- Calculate four summary cards from every held skill, including skills outside the current goal. Total skills counts distinct entries. Intermediate+ counts Intermediate, Advanced and Expert. Basic level counts Basic. Avg. experience is the arithmetic mean of years across all entries, including zeroes, displayed to one decimal place. An empty profile shows three zero counts, an em dash for the average and an invitation to add the first skill.
- Show Your Skills in the existing ascending catalog ID order. Use Skill, Proficiency Level, Years of Experience and Actions columns. Use coloured text badges for proficiency and accessible pencil and trash buttons labelled with the skill name. Omit individual skill icons, per-skill progress, table search, sorting controls and the bulk Save profile button. On narrow screens show two cards per row and stack each skill’s labelled fields and actions without horizontal scrolling.
- Add Skill opens a native dialog with a searchable picker limited to unheld catalog skills. Default to Basic and zero years. Save the chosen level and experience together in one action. Edit opens a prefilled dialog with the name read-only. Support Basic, Intermediate, Advanced and Expert and nonnegative whole years. Reject duplicate adds, unknown skills and edits to missing entries without changing saved data.
- Confirm removal by name. Use gap analysis’s public interface to check all current requirements, including derived prerequisites. Warn that removing a required skill will affect progress and the learning path. Use a simple confirmation for an unrelated skill. Removal changes only the profile entry. Preserve direct goal skills and prerequisite relationships.
- Save only the affected entry. Cancel and Escape dismiss unsaved changes. Show loading and success feedback. Keep invalid drafts available for correction and retry. Refresh the cards and rows together through the skill profile panel and emit `profileChanged` after a successful HTMX update. The next visit to each other view reflects the saved profile.
- Extend `POST /profile/skills` to accept proficiency and years while preserving the existing defaults when omitted. Use `PUT /profile/skills/{skill_id}` for edits and `DELETE /profile/skills/{skill_id}` for removal. Preserve ordinary POST form fallbacks and redirects. Retain the existing bulk profile API for compatibility. Individual skill actions must never regenerate goal requirements. Keep route definitions, HTTP responses and service logic within their established feature boundaries. No new storage or dependency is needed.

### Learning path, graph and progress

- Gap analysis owns direct goal skills and derives the full prerequisite closure through the skill catalog. Learning paths retains the accepted prerequisite-first ordering, curriculum priorities and alphabetical ties. Progress derives status from exact profile membership. Keep the existing public feature interfaces for cross-feature work.
- The full path contains each requirement once in a flat ordered list. Show completed steps, the first unheld step as active, and subsequent unheld steps as pending. The preview shows at most five consecutive steps with up to two completed steps before the active step where possible. Keep the active step visible even near the end. Provide View full learning path.
- Show a distinct all-complete state for a nonempty, fully held path. For an empty path, offer a link to skill search. Neither state has an active step or a coach recommendation for a missing skill.
- Render the current requirements as an interactive graph. Use actual catalog parent-to-child relationships, independent of path order. Represent each skill once, including standalone skills. Show held status and distinguish direct goal skills from derived prerequisites.
- Default selection to the active step when one exists. Selecting a node reveals its name, held status, direct or derived role and prerequisite relationships. Selection is temporary. It leaves the learner profile, requirements, path order, active step and coach recommendation unchanged.
- The expand control opens Skill Gap Analysis. Retain full-catalog search and direct goal skill edits there. Removing a direct skill keeps it as a prerequisite while another goal skill depends on it. Excluding a requirement preserves any held skill in the profile.
- Both the path and graph use the existing progress action for any missing requirement, including pending steps. Add that exact skill at Basic proficiency and zero years. Preserve existing held entries on repeated completion. Recalculate affected views from current profile and requirements without storing separate progress.

### Coach and updates

- The agent feature presents the active step in the full-width coach preview and dedicated AI Learning Coach view. Keep the preview consistent with progress, including after out-of-order completion. Step 5 must work without invoking a model to populate the preview.
- Reuse feature-owned HTMX responses and update events for edits, search, requirement changes and completion. Refresh all affected visible components without a full-page reload. Views opened later must reflect saved changes. Preserve ordinary browser redirects for regular form submissions.
- Give clear loading, success, empty and error feedback. A failed action must not appear successful. Keep the learner able to correct invalid input and retry. Retain the existing fallback notice when requirements are preserved.

## Testing Decisions

The owner approved the existing FastAPI TestClient with isolated SQLite for automated behaviour tests, plus a separate browser acceptance walkthrough. Follow the dashboard, profile, gap analysis, learning path and progress HTTP tests. Exercise the coach through its rendered interface. Use the existing fake suggestion provider for success and failure cases. Avoid live OpenAI calls.

### Automated HTTP checks

- Test public responses, links, submitted forms, redirects, HTMX fragments, events and subsequent reads. Avoid assertions about template names, internal service calls, database rows, CSS selectors used only for styling or graph coordinates.
- Check direct and HTMX navigation for all five destinations. Verify standalone pages, panel responses and regular form redirects. Update older assertions for the individual skill dialogs and dashboard-only goal editor. Retain coverage of the existing bulk API.
- On fresh setup expect three current skills, nine skills to learn, zero of nine complete and Python active. After completing Python and API expect five current skills, seven to learn, two of nine complete, 22% progress and REST API active in both path and coach.
- Verify the demo edges Python → FastAPI, API → REST API, SQL → SQLite and QA → Automation Testing. Docker stands alone. Exercise shared ancestors, manual edits and re-adding a held requirement.
- Check out-of-order completion from both surfaces, repeated completion, profile removal, active-step movement through a long preview, all-complete and empty states, and persistence after reload and restart.
- Check goal-only saves preserve profile details. Exercise unchanged goals, valid suggestions, invalid output, provider failures and missing credentials. Verify a no-match fallback retains requirements and displays its notice in both submission modes.
- Verify the seeded profile shows 3 total, 1 Intermediate+, 2 Basic and 0.7 years. After completing Python and API, expect 5 total, 1 Intermediate+, 4 Basic and 0.4 years. Test empty and all-zero averages separately. Verify all four proficiency levels, catalog exclusions, add defaults, edited values, invalid submissions, stale edits, redirects, HTMX feedback and persisted values after restart.
- Check that skill edits leave the goal, unrelated entries and manual requirements unchanged without provider calls. Removing a held prerequisite must make it missing again. Removing an unrelated skill must leave goal progress unchanged. Exercise the retained bulk API separately.

### Browser acceptance walkthrough

1. Compare the desktop dashboard with the approved reference at 1536 × 1024, allowing for the documented exceptions and real learner data. Check hierarchy, legibility, spacing and side-by-side panels.
2. Visit every destination through navigation and a direct URL. Check Back, Forward and refresh. Confirm HTMX navigation and panel updates work without duplicated layouts or stale data.
3. Cancel a goal edit, then save a changed goal. Check the warning, feedback, retained profile details and resulting graph, metrics, path and coach. Exercise validation and provider fallback.
4. With REST API active, inspect Docker and verify the coach still recommends REST API. Complete a pending skill from the graph and the active skill from the path. Verify the profile, preview, full path, metrics and recommendation agree.
5. Expand the graph, search, edit requirements and inspect a shared prerequisite. Exercise empty and all-complete states. Check the active step stays visible as the preview advances.
6. Compare My Profile with the approved profile reference at desktop and narrow widths. Check table order, cards, empty state, catalog search inside Add Skill, independent edits, both removal warnings, Cancel, Escape, invalid input and retry. Verify refreshes with HTMX and ordinary form submission. Revisit Dashboard, Learning Path, Skill Gap Analysis and AI Learning Coach to check consistency.
7. Repeat core navigation and actions at a narrow viewport. Verify the sidebar collapses, sections stack in the agreed order, and labels, modal controls and graph interactions remain usable. Report browser results separately from automated tests.

## Out of Scope

- Practice challenge generation, generated difficulty, duration and offline challenge fallback belong to Step 6. Existing goal-suggestion fallback remains in scope.
- Additional learners or goals, authentication, settings, notifications, a mobile client, persisted graph selection and separate progress records.
- New catalog relationships inferred from the mockup, AI-generated progress or ordering, and educational skill descriptions.

## Further Notes

The approved design guide governs appearance and exceptions. The build plan, glossary and D13–D14 govern behaviour and ownership. The reference illustrates a learner who has already completed two steps.

Round 3 proposals remain open. This specification does not require a particular graph renderer, node styling, legend, slide-in panel, graph filters, list toggle, zoom controls or a new undo workflow. Resolve any proposal that changes scope or architecture with the owner before adding it to implementation tickets.
