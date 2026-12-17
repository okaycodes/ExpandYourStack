# UI/UX Design

This guide governs visual design and interaction conventions for ExpandStack. See [project documentation](../../../AGENTS.md#project-documentation) for the scope of each authoritative reference.

## Design principles

- Prioritise the learner's goal, progress and next recommended action.
- Keep the interface clean, spacious and responsive.
- Use progressive disclosure to avoid overcrowding the dashboard.
- Maintain consistent visual patterns across features.
- Preserve existing functionality and domain behaviour when implementing visual changes.

## Visual foundations

- Primary colour: `#176b57`
- Theme: Light
- Style: Modern, minimal, productivity-oriented
- Use consistent typography, spacing, border radii and component states.

## Design references

| Reference                                        | Scope                                                                               |
| ------------------------------------------------ | ----------------------------------------------------------------------------------- |
| [dashboard.png](dashboard.png)                   | Dashboard layout, goal overview, progress metrics and visual hierarchy              |
| [profile.png](profile.png)                       | Skill profile management, proficiency levels and years of experience                |
| [learning-path.png](learning-path.png)           | Prerequisite-first learning roadmap, skill completion states and progress tracking  |
| [skill-gap-analysis.png](skill-gap-analysis.png) | Interactive skill graph, prerequisite relationships and goal requirement management |
| [learning-coach.png](learning-coach.png)         | Personalised AI practice challenges, learning guidance and local fallback states    |

## Dashboard composition

- Learning goal and progress overview.
- Full-width next recommended action and AI learning coach.
- Learning path and skill gap analysis displayed side by side on desktop.
- Skill profile accessible through a dedicated profile page.
- Responsive stacked layout on smaller screens.

## Approved exceptions to dashboard.png

- Omit the header avatar and notification bell. Keep My Profile in the sidebar.
- Omit skill descriptions throughout, including the active learning step and graph details.
- Draw prerequisite arrows only for relationships in [skills.json](../../../skills.json). For example, Docker has no prerequisite in the catalog.
- Calculate skill counts and progress from the current profile and goal requirements. The example figures in the mockup illustrate one learner's progress.
- In Step 5, show the coach preview for the active step. Challenge generation, difficulty, duration and offline fallback belong to Step 7 of the [build plan](../../../BUILD_PLAN.md).

## My Profile

Follow [profile.png](profile.png) for the My Skill Profile heading, four summary cards and Your Skills table. Keep the shared shell and omit the avatar, notification bell and settings.

- Calculate Total skills, Intermediate+, Basic level and Avg. experience across all held skills. Show average experience in years to one decimal place, including zero-year entries. Keep all four cards visible for an empty profile, with three zero counts, an em dash for the average and a prompt to add the first skill.
- Use Skill, Proficiency Level, Years of Experience and Actions as the table columns. Keep the existing catalog ID order. Show coloured proficiency badges and pencil and trash actions. Omit individual skill icons, per-skill progress, table search and sorting controls.
- Add Skill opens a modal with a searchable catalog of unheld skills. Default proficiency to Basic and experience to zero years.
- Edit opens a prefilled modal with the skill name read-only. Save proficiency and years of experience for that skill independently. Replace the bulk Save profile control.
- Confirm removal by name. Explain the impact on the path and progress for a direct requirement or derived prerequisite. Use a simple confirmation for an unrelated skill.
- Follow the Edit goal dialog pattern. Cancel and Escape discard unsaved changes. Show pending and success feedback, preserve input for retry and refresh the summary cards and table together after a successful save.
- On narrow screens, arrange summary cards in two columns and stack each row's labelled fields and actions without horizontal scrolling.
- Keep Edit goal exclusively on Dashboard. This supersedes the inline My Profile goal editor from dashboard ticket 01. Goals owns saved goal records; skill profile retains learner skills and the active-goal reference (D19).

## Learning path

- Omit visible Active, Pending and Completed badges on step rows. Retain the Active highlight and completed check marker; fade completed rows while preserving accessible status labels.
- Align row controls on the right: show Mark complete only on the Active row, followed by an accessible play-icon link to AI Learning Coach using that step's existing goal/skill URL. Other rows retain the view link without a completion button. Keep controls usable when the layout wraps on narrow screens.

## Skill Gap Analysis

- Put an accessible plus button at the right of the Goal requirements header on Dashboard and Skill Gap Analysis. Both open the same native dialog with one required select listing available catalog skills. Align equal-size Save and Cancel actions to the right.
- Align the selected skill's requirement action buttons together at the right of the inspector, keeping their existing gap.

## Goals

- Use the shared sidebar and shell for Goals. Show saved goal descriptions and identify the active goal.
- Add goal opens a dialog with a free-text goal, Save and Cancel. Explain that the new goal becomes active and earlier goals are kept. Retain Dashboard's Edit goal entry point with the same explanation.
- Unchanged saves preserve the current goal. Invalid or failed submissions keep drafts available for retry. Cancel and Escape discard unsaved input. Use pending, success and error feedback and the existing responsive controls.
- Unmatched goals start with empty requirements and a notice linking to manual skill search. Inactive saved goals offer Make active with pending, success and retry feedback. Activation restores saved requirements and preserves profile skills. Inactive goals offer Delete with a named confirmation warning that the path and related history will be permanently removed. Cancel and Escape dismiss without changes; the active goal has no Delete control. Show pending, success and recoverable failure feedback.

## AI Learning Coach (D21; agreed follow-up)

- Dashboard shows the compact next-step card linking to AI Learning Coach. Keep generation controls and challenge details in Coach.
- Coach defaults to the latest saved challenge for the Active step, or an explicit Create practice challenge action. Opening the page does not generate an exercise.
- In Coach, align View learning path on the right of the recommendation heading, with the accessible regeneration/retry icon immediately before it. Keep Dashboard's Coach link beneath the title. Regeneration retains earlier challenges and their checkbox states; the new challenge starts unchecked.
- Confirm challenge regeneration in a native modal that explains a new challenge and tasks will be generated and the current challenge and task checks will remain in Practice history. Cancel leaves the current challenge unchanged.
- Show persisted checkboxes alongside ordered task instructions. Existing tasks start unchecked when this feature is introduced. Historical task checks remain editable, including for completed and excluded steps; changing checks does not change held skills.
- Reveal Mark skill complete only when every task is saved as checked and the challenge belongs to the current Active step. An older challenge for that same step can qualify. Enforce this rule on the server and reject stale goal/step submissions. Path and graph completion remain available independently.
- After explicit completion, remain in Coach and display the next Active step's saved challenge or Create action, or the existing all-complete guidance. Do not automatically generate another exercise.
- Keep practice history in a native accordion, collapsed by default. Filter it to the displayed challenge's skill within the selected goal; default to the Active step's skill. Inside, show Challenge, Skill, Step status, Source, Created and a compact View action, with the displayed exercise highlighted. Keep the table's horizontal scrolling within its container on narrow screens. Show Return to current practice only for a selected history view.
- These decisions supersede the earlier instruction-only scope, the previous bottom regeneration placement and the mockup's challenge-completion label. Difficulty, solution submission and bookmarks remain outside scope.

## Readiness quiz (D22)

- Keep the practice challenge as the primary AI Learning Coach card. Link to Readiness quiz from a separate compact card below it; the quiz questions and results live on their own Coach page.
- Put the Generate or Regenerate quiz action in the top-right of the quiz card title row, using the same normal-flow flex alignment as the challenge header.
- When a quiz already exists, make Regenerate open a confirmation modal explaining that a new 20-question quiz becomes current while the existing quiz and any submitted result remain in Readiness quiz history. Generate only after confirmation.
- Show quiz and result history for the displayed quiz's skill across saved goals in a native collapsed accordion; default to the Active step's skill, and follow the selected quiz when viewing history. Keep the compact, horizontally scrollable table pattern from Practice history.

## Implementation guidance

The mockups communicate visual intent, layout and interaction hierarchy. They are not authoritative sources for domain logic, skill relationships, progress calculations or application state.

Apply the approved exceptions above. Raise any additional conflict with the [domain glossary](../../../GLOSSARY.md), ADRs or accepted build requirements before implementing the change.

Use the existing Jinja, HTMX and CSS stack. Preserve feature ownership and avoid introducing unnecessary dependencies.

Update this documentation when a design decision is approved or changed.

## CSS ownership

- Keep tokens, resets and typography in shared `base.css`, reusable controls, cards, badges and feedback in `components.css`, and navigation and page layout in `layout.css`.
- Keep feature selectors and responsive overrides in that feature's `static/css/` directory. Dashboard owns the arrangement of panels. Each panel's feature owns its contents.
- Use shared component classes for recurring patterns. Scope feature overrides to the component they style.
- Register new feature assets explicitly and link the stylesheet in the shared page head after shared styles. HTMX swaps reuse the loaded styles. Check both direct visits and navigation at desktop and narrow widths.
