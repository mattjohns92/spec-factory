---
description: "Task list for the simple repository-local test app"
---

# Tasks: Simple Test App

**Input**: Design documents from `/specs/015-simple-test-app/`

**Prerequisites**: Approved `spec.md` and `plan.md`; `research.md`, `data-model.md`, `contracts/`, and `quickstart.md`

**Tests**: Focused standard-library unit tests and manual acceptance checks are required by the approved plan.

## Phase 1: Setup

**Purpose**: Use the existing repository Python setup; no new dependencies or project initialization are needed.

No setup tasks.

## Phase 2: Foundational

**Purpose**: No shared infrastructure blocks this standalone repository-local app.

No foundational tasks.

## Phase 3: User Story 1 - Use a small test app (Priority: P1)

**Goal**: Run a small CLI app, enter one task name, and see it displayed without persistence.

**Independent Test**: Run `python test-app\app.py`, enter a task, and confirm the same task is displayed. Run it again to confirm the previous task is not restored; verify empty input and EOF are errors.

- [x] T001 [US1] Draft and verify the manual acceptance guide in `specs/015-simple-test-app/stories/us-001/quickstart.md`
- [x] T002 [P] [US1] Add focused valid-input, empty-input, EOF, and no-restoration tests in `tests/unit/test_test_app.py`
- [x] T003 [P] [US1] Implement task input, display, and invalid-input handling in `test-app/app.py`
- [x] T004 [P] [US1] Document prerequisites, invocation, and initial behavior in `test-app/README.md`
- [x] T005 [US1] Record the Feature 014 inventory and any exact removal proposal in `specs/015-simple-test-app/research.md`; do not alter any target without specific owner approval
- [x] T006 [US1] Run the focused tests and story acceptance steps, recording actual commands and results in `specs/015-simple-test-app/stories/us-001/qa.md`
- [x] T007 [US1] Review the actual change against the approved spec and plan, recording findings in `specs/015-simple-test-app/stories/us-001/review.md`
- [x] T008 [US1] Record implementation evidence, QA and review verdicts, limitations, and the owner checkpoint in `specs/015-simple-test-app/stories/us-001/summary.md`

**Checkpoint**: The story is ready for owner decision only after its guide outcomes are verified, required tests pass, QA and review pass, and no blocking finding remains. Owner acceptance remains separate.

## Phase 4: User Story 2 - Supply one task name without a prompt (Priority: P1)

**Goal**: Accept one nonblank positional task name and display it exactly without prompting, while preserving the original no-argument flow.

**Independent Test**: Run with one positional name and closed stdin; verify exact display and exit 0. Verify a whitespace-only argument and two arguments fail without a prompt or task output. Re-run the no-argument tests.

- [x] T009 [US2] Draft and verify `stories/us-002/quickstart.md` and the staged CLI contract before implementation.
- [x] T010 [US2] Add failing subprocess tests for one positional name, preserved whitespace, whitespace-only input, multiple-argument rejection, and unchanged no-argument behavior.
- [x] T011 [US2] Implement exactly-one positional task input while preserving prompt behavior for zero arguments; reject more than one argument and update `test-app/README.md`.
- [x] T012 [US2] Run the US2 guide and focused tests; record actual QA, review, and checkpoint evidence in `stories/us-002/qa.md`, `review.md`, and `summary.md`.

**Checkpoint**: US3 remains unstarted until US2 passes its guide and checks and the owner explicitly accepts its checkpoint.

## Phase 5: User Story 3 - Display several supplied task names in order (Priority: P2)

**Goal**: Add a separate batch-input story after US2 acceptance.

**Independent Test**: Run with multiple nonblank positional names and verify one task line per name in argument order; a batch containing whitespace-only input fails without partial output.

- [ ] T013 [US3] Draft and verify `stories/us-003/quickstart.md` after the US3 scope is approved and before implementation.
- [ ] T014 [US3] Add failing subprocess tests for ordered multi-argument output, invalid-batch rejection, and unchanged zero/one-argument behavior.
- [ ] T015 [US3] Implement multiple positional task names without changing the no-argument or one-argument behavior.
- [ ] T016 [US3] Run the US3 guide and focused tests; record actual QA, review, and checkpoint evidence in `stories/us-003/qa.md`, `review.md`, and `summary.md`.

## Dependencies & Execution Order

### Phase Dependencies

- **Setup**: No tasks; the existing repository runtime is sufficient.
- **Foundational**: No tasks; no shared infrastructure is required.
- **US1**: Completed and accepted by the owner.
- **US2**: Depends on the accepted US1 baseline; T009-T012 execute sequentially.
- **US3**: Depends on explicit owner acceptance of the US2 checkpoint; T013-T016 execute sequentially.
- **Final checkpoint**: T006 depends on T001-T005 and remains open until all required acceptance steps are evidenced; T007 follows the implementation and available QA evidence; T008 records the actual QA/review status, including partial or blocked outcomes, after those reports exist.

### User Story Dependencies

- **US1 (P1)**: No dependency on another story.
- **US2 (P1)**: Depends on accepted US1 behavior; multiple arguments remain rejected until US3.
- **US3 (P2)**: Depends on the US2 checkpoint being accepted by the owner.

### Parallel Opportunities

- Existing US1 tasks T001-T008 are complete.
- For US2, T010 precedes T011; T012 follows implementation and recorded test results.
- US3 remains unstarted until the US2 checkpoint is accepted; within US3, T014 precedes T015 and T016 follows implementation and test results.

## Implementation Strategy

US1 remains the accepted baseline. Deliver US2 as the current one-argument positional story, keeping multiple-argument behavior for US3. Preserve the direct-in-repository app approach, no persistence, and clear invalid-input handling. Feature 014 inventory identified no additional removal target; preserve unrelated and historical feature material.
