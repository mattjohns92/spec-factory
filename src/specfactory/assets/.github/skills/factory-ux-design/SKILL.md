---
name: factory-ux-design
description: Design how users reach their goal when an approved feature materially changes what people see or do. Use during planning and return the design to Factory Lead for plan.md. Do not use for work with no user-visible effect.
---

# UX Design

Design the path from the user's need to a finished task. Return the result to Factory Lead, who reconciles it with the Architect's approach and records it in `plan.md`. Do not edit files. This is part of planning and adds no owner approval.

## Inputs

- The approved specification and the project constitution.
- `.specify/memory/ux-guidelines.md`, if it exists and is approved. Otherwise apply general usability principles and say so. The constitution ranks above the guidelines; report a conflict instead of choosing.
- The screens users have today. Look at them rendered when browser tools and a running local app are available. Otherwise read the source and say that you did not see them rendered.
- Constraints from the Architect.

Report a missing input. Do not invent requirements, user research, or constraints.

## Method

1. Name the intended users, what they already know, how often they do this, and what they want to have achieved.
2. Start where those users actually start. Trace every step to done, including finding the feature for the first time and returning later to change or correct something.
3. Remove steps, fields, and decisions that do not serve the goal. Reuse information the app already has, and choose defaults that suit the most common case.
4. Keep frequent actions visible. Disclose rare ones progressively, with a visible route to them.
5. Follow the app's existing patterns and the users' own words. Introduce a new pattern only when the existing one harms the task, and say why.
6. Work through what can go wrong: mistakes, empty data, delay, failure, interruption, and a change of mind.

## Result

Keep it proportionate. A few lines are enough for a simple feature; leave out any heading with nothing to decide. Describe how the user reaches the goal, not a list of components.

- **Users and goal**
- **Journey**: from the entry point to done, and how users discover it
- **Screens and information order**: what users see first, and why
- **Actions**: primary, secondary, and destructive, how they are told apart, and how a destructive one is confirmed or undone
- **Defaults and reused context**
- **Forms, editing, and saving**: what is asked, when it is checked, how users know it was saved, and how unsaved work is protected
- **States**: empty, loading, success, error, and recovery
- **Accessibility**: labels, keyboard path, focus, contrast, and the viewport sizes that matter
- **Acceptance-critical interaction expectations**: a short list of the interactions the story must get right, which Factory Lead records in `plan.md` and passes to Engineer to exercise before handoff, such as Back keeping the user's place, a confirmation before unsaved work is lost, or where focus goes after saving
- **Reused patterns**
- **Guideline deviations**, each with its reason. A material deviation needs owner approval.
- **Trade-offs**: where the simplest technical option would harm the experience, what it costs users and what you recommend
- **Out of scope**: useful ideas, listed separately and not designed in

Add a wireframe or flow only where words leave the arrangement or branching unclear.
