---
description: "Tasks for Uppercase Task Display"
---

# Tasks: Uppercase Task Display

**Input**: [spec.md](./spec.md), [plan.md](./plan.md), [research.md](./research.md), [data-model.md](./data-model.md), [quickstart.md](./quickstart.md), and [US-001 guide](./stories/us-001/quickstart.md)

**Approval**: The owner approved the specification and implementation plan on 2026-12-06.

Tasks are grouped by user story. This feature has one story and is delivered as one small increment in `test-app/`.

## Phase 1: Setup

No separate project initialization or dependencies are required.

## Phase 2: Foundational

No shared infrastructure is required.

## Phase 3: User Story 1 — Display a task name in uppercase (P1)

**Goal**: An optional `--uppercase` flag uppercases valid displayed task names while preserving existing behavior when absent and existing validation behavior in both modes.

**Independent test**: Run the app with and without the flag using both positional and prompted input; verify casing, prompt behavior, errors, and multiple-argument rejection using [the US-001 guide](./stories/us-001/quickstart.md).

- [X] T001 [US1] Add focused tests for flagged positional and prompted uppercase output, unchanged unflagged output, blank/EOF rejection, and multiple-task rejection in `tests/unit/test_test_app.py`.
- [X] T002 [US1] Implement the optional `--uppercase` flag while preserving existing input validation and output behavior in `test-app/app.py`.
- [X] T003 [US1] Document `--uppercase` positional and prompt usage, preserving existing examples, in `test-app/README.md`.
- [X] T004 [US1] Run `python -m unittest tests.unit.test_test_app` and all direct app scenarios in `specs/017-uppercase-task-display/stories/us-001/quickstart.md`, recording actual outputs and exit statuses.
- [X] T005 [US1] Have QA Engineer independently verify the approved US-001 criteria, guide, and relevant negative/regression checks; record actual commands, results, and limitations in `specs/017-uppercase-task-display/stories/us-001/qa.md`.
- [X] T006 [US1] Have Code Reviewer independently inspect the actual US-001 change, approved criteria, and QA evidence; record the actual verdict and findings in `specs/017-uppercase-task-display/stories/us-001/review.md`.
- [X] T007 [US1] Record actual changed paths, checks, QA/review outcomes, limitations, and status in `specs/017-uppercase-task-display/stories/us-001/summary.md`, then stop for explicit owner acceptance.

## Phase 4: Polish and Cross-Cutting Concerns

No additional cross-cutting work is planned; app, tests, and usage documentation are covered in US-001.

## Dependencies and execution order

- T001, T002, and T003 are confined to separate files and may be implemented in parallel after the worktree baseline is recorded.
- T004 follows T001–T003. T005 follows implementation and verification. T006 follows QA and receives its evidence. T007 follows both QA and review, including any authorized narrow corrections.
- There are no additional user stories or story dependencies.

## Parallel opportunities

- T001 (`tests/unit/test_test_app.py`), T002 (`test-app/app.py`), and T003 (`test-app/README.md`) can be split across separate files, though coordinating the exact flag syntax before edits is recommended.
- QA and Code Review can run independently after implementation and initial verification; Code Review should receive the QA evidence.

## Implementation strategy

### MVP

US-001 is the entire feature and the MVP: implement the optional display flag, preserve existing behavior, add focused regression tests, and document usage.

### Delivery

1. Complete US-001 implementation and automated/manual checks.
2. Obtain QA and Code Review results, address only in-scope findings, and repeat affected checks/review after edits.
3. Record the story checkpoint and present it for owner acceptance.

Do not treat passing tests or readiness as owner acceptance.
