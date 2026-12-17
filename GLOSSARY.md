# Expand Your Stack

This context describes a learner's skills and the skills they need to reach a learning goal.

## Language

**Skill**:
A capability represented in the supplied skill catalog.

**Skill graph**:
The catalog of **Skills** connected through parent-child relationships; each parent is a prerequisite of its child.

**Prerequisite**:
A parent **Skill** that must be addressed before its child **Skill** in the learning path. Prerequisite relationships apply through the full ancestor chain, and a child **Skill** does not imply that its parent is present in a learner's profile.

**Learner profile**:
A learner's recorded **Skills**, including proficiency level and years of experience, and their **Active goal**.

**Learning goal**:
A learner-owned objective with its own **Goal requirements** and **Learning path**. Previous learning goals remain available until deleted.

**Active goal**:
The **Learning goal** currently selected for the learner's dashboard, requirements, path and coaching. A learner can select a previously saved learning goal again.

**Goal skill**:
A **Skill** selected as a direct target for the learner's current goal. Its prerequisite ancestors remain part of the goal's requirements while the target is selected.

**Goal requirements**:
The **Goal skills** selected for the current goal together with the full ancestor chain of each skill in the **Skill graph**.

**Held skill**:
A **Skill** explicitly recorded in the **Learner profile**. A held skill satisfies only its own catalog entry, regardless of proficiency; it does not imply that its parent skills are held.

**Intermediate+**:
The group of **Held skills** with Intermediate, Advanced or Expert proficiency.

**Average experience**:
The arithmetic mean of years of experience across all **Held skills**, including those with zero years. A **Learner profile** with no held skills has no average experience.

**Learning path**:
An ordered sequence containing each skill in the current **Goal requirements** once, with each **Prerequisite** before the skill that depends on it.

**Learning path step**:
A single **Skill** in the **Learning path**, with a status that describes whether it is completed, active, or pending.

**Completed step**:
A **Learning path step** whose **Skill** is held in the **Learner profile**.

**Active step**:
The first **Learning path step** in order whose **Skill** is not held in the **Learner profile**. It identifies the next recommended step but does not prevent completing another step first.

**Pending step**:
A **Learning path step** after the **Active step** whose **Skill** is not held in the **Learner profile**.

**Goal progress**:
The percentage of **Goal requirements** that are **Held skills**, including prerequisites. A goal with no requirements has 0% progress.

**Selected skill**:
The **Skill** the learner is currently inspecting in the requirement graph. Selecting a skill leaves the **Active step** and **Goal requirements** unchanged.

**Practice challenge**:
A contextual exercise created for the **Active step** that connects the learner's existing knowledge to their goal. It remains associated with that **Learning path step** for later review.

**Challenge task**:
An ordered instruction within a **Practice challenge**.

**Task completion**:
The learner's recorded done or not-done state for an individual **Challenge task**. It belongs to that task's **Practice challenge** and does not by itself make its **Learning path step** a **Completed step**.

**Local challenge**:
A **Practice challenge** based on a pre-authored exercise for a catalog **Skill**, available when AI coaching cannot produce a usable response.
