---
description: "Task list for optional 1-based task numbering"
---

# Tasks: Numbered Task Display

**Input**: Approved design documents in `/specs/018-numbered-task-display/`

**Prerequisites**: Approved `spec.md` and `plan.md`; `research.md`, `data-model.md`, `contracts/cli.md`, and `quickstart.md`

**Tests**: Focused subprocess regression tests are required by the approved specification.

## Phase 1: Setup

**Purpose**: Use the existing Python runtime and test setup; no project initialization is needed.

No setup tasks.

## Phase 2: Foundational

**Purpose**: No shared infrastructure blocks this standalone CLI change.

No foundational tasks.

## Phase 3: User Story 1 - Display a numbered task (Priority: P1)

**Goal**: Let the user opt into a 1-based prefix for a task display while preserving current default and uppercase behavior.

**Independent Test**: Run the app with no formatting flag, `--numbered`, and both formatting flags. Confirm exact output, then verify prompted input and existing invalid-input behavior remain unchanged.

### Tests

- [x] T001 [US1] Add subprocess assertions for exact default, numbered, and combined-flag output, option-order independence, and numbered prompt behavior in `tests/unit/test_test_app.py`

### Implementation

- [x] T002 [US1] Implement optional `--numbered` handling and prefix the existing task display with `1. ` only when enabled in `test-app/app.py`
- [x] T003 [P] [US1] Document `--numbered`, prompt usage, and combined `--numbered --uppercase` usage in `test-app/README.md`
- [x] T004 [US1] Run the focused unittest module and every positive and negative check in `specs/018-numbered-task-display/stories/us-001/quickstart.md`; record exact commands, outputs, exit statuses, limitations, and QA verdict in `specs/018-numbered-task-display/stories/us-001/qa.md`
- [x] T005 [US1] Review the actual US1 changes against the approved spec, plan, acceptance guide, and QA evidence; record findings and verdict in `specs/018-numbered-task-display/stories/us-001/review.md`
- [x] T006 [US1] Record implementation evidence, actual QA and review results, changed paths, limitations, and owner checkpoint status in `specs/018-numbered-task-display/stories/us-001/summary.md`

**Checkpoint**: US1 is ready for owner decision only after all guide outcomes and required checks are evidenced, QA and review pass, and no blocking finding remains. Readiness is not owner acceptance.

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: No additional cross-cutting work is in scope. Verification and checkpoint tasks are included in US1.

No polish tasks.

## Dependencies & Execution Order

### Phase Dependencies

- **Setup**: No tasks; the existing repository runtime is sufficient.
- **Foundational**: No tasks; no shared infrastructure is required.
- **US1**: Can begin immediately after the approved plan. T001 precedes implementation; T002 and T003 can proceed in parallel after T001. T004 follows both implementation and documentation; T005 follows implementation and QA evidence; T006 follows QA and review.
- **Polish**: No tasks.

### User Story Dependencies

- **US1 (P1)**: No dependency on another story. Existing `--uppercase` behavior is the required baseline.

### Parallel Opportunities

- After T001, T002 (app behavior) and T003 (README) touch separate files and can proceed independently.
- No other tasks are parallelizable without weakening the test-before-implementation order or story checkpoint evidence.

## Implementation Strategy

Deliver US1 as the sole MVP story. Add focused regression tests first, implement numbering while preserving existing behavior, update the README, then complete the guide, QA, review, and owner checkpoint. Do not add multi-task support or unrelated changes.
