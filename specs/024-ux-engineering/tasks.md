# Tasks: UX Engineering and Usability Assurance

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

Each story stops at its own owner-acceptance checkpoint. Mark a task complete only after its result is inspected.

## US-001 - UX design and independent review in feature delivery

- [X] T001 Record the worktree and full-suite baseline
- [X] T002 Write the `factory-ux-design` and `factory-ux-review` skills in `factory-source/shared/skills/` and generate provider copies
- [X] T003 Add `ux-designer` profiles for both providers, root and packaged
- [X] T004 Add the shared policy paragraph and the Lead, Engineer and QA additions, root and packaged
- [X] T005 Register the new files and role in the generator, bundle, package lists, readiness check, validator and model roles; keep older installations valid
- [X] T006 Make refresh offer new files for installed providers only
- [X] T007 Add `test-app/web.py` with planted usability flaws, and its tests
- [X] T008 Add and update tests for T002-T006, including the failure cases in the plan
- [X] T009 Update the README
- [X] T010 Run the full suite and compare it with the baseline
- [X] T011 Run the blind rendered walkthrough and the QA/Code Review comparison. See [ux-review.md](stories/us-001/ux-review.md) and [summary.md](stories/us-001/summary.md).
- [X] T012 Complete QA and Code Review, correct findings and record the checkpoint

## US-002 - Governed project UX guidelines

- [X] T013 Write the `factory-ux-guidelines` skill with its built-in template, and register it
- [X] T014 Test preservation across install and refresh, and the skill's essential rules
- [X] T015 Exercise the new-app, existing-app and amendment modes in disposable copies
- [X] T016 Update the README; complete QA, Code Review and the checkpoint

## US-003 - On-demand usability audit

- [X] T017 Write the `factory-ux-audit` skill, register it and test its essential rules
- [X] T018 Audit the `test-app/` page and compare the backlog with the planted flaws
- [X] T019 Update the README; complete QA, Code Review and the checkpoint
