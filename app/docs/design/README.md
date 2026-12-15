# UI/UX Design

This guide governs visual design and interaction conventions for BeyondStack. See [project documentation](../../../AGENTS.md#project-documentation) for the scope of each authoritative reference.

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
- In Step 5, show the coach preview for the active step. Challenge generation, difficulty, duration and offline fallback belong to Step 6 of the [build plan](../../../BUILD_PLAN.md).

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
