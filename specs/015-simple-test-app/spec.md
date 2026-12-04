# Feature Specification: Simple Test App

**Feature Branch**: Current checkout; no branch created

**Created**: 2026-12-04

**Status**: US1 accepted by owner on 2026-12-04; specification and implementation plan approved on 2026-12-04. On 2026-12-04, the owner directed expansion of the repository-local app to support Feature 012's multi-story test exercise. The Lead-selected expansion adds one positional task input in US2 and reserves multiple positional inputs for US3.

**Input**: The owner wants a small application inside the Spec Factory repository to use as a target for trying Spec Factory features, and later directed its expansion to support a multi-story handoff test.

## User Scenarios & Testing

### User Story 1 - Use a small test app (Priority: P1)

The owner runs a small command-line application, enters a task name, and sees it displayed. The app is a starting point for trying Spec Factory features by changing the app directly in the repository.

**Why this priority**: A working, understandable target is all that is needed to start trying changes.

**Independent Test**: Start the app, enter a task name, and check that the same name is displayed.

**Acceptance Scenarios**:

1. **Given** the repository and the app's documented prerequisites, **When** the owner starts the app and enters a task name, **Then** the app displays that name.
2. **Given** a task entered during a run, **When** the app is closed and started again, **Then** that task is not restored from the previous run.
3. **Given** the owner wants to try a Factory feature, **When** they work on the test app, **Then** they can make changes directly in the repository without requiring a separate test copy.

### User Story 2 - Supply one task name without a prompt (Priority: P1)

The owner supplies one task name as a command-line argument and sees it displayed without an interactive prompt. The existing no-argument prompt flow remains unchanged.

**Why this priority**: It provides a small, directly testable story with a clear boundary before batch input is added.

**Independent Test**: Run the app with one nonblank positional argument and confirm that the exact task name is displayed, no prompt is shown, and stdin is not needed.

**Acceptance Scenarios**:

1. **Given** one nonblank task-name argument, **When** the app starts, **Then** it displays that exact name without prompting or reading stdin.
2. **Given** one whitespace-only argument, **When** the app starts, **Then** it reports an error, displays no task, and does not fall back to prompting.
3. **Given** two or more task-name arguments before the batch story is implemented, **When** the app starts, **Then** it rejects the invocation without displaying any task or prompting.
4. **Given** no positional arguments, **When** the app starts, **Then** the original prompt, validation, EOF handling, and no-persistence behavior remain unchanged.

### User Story 3 - Display several supplied task names in order (Priority: P2)

The owner supplies multiple task names as positional arguments and sees each displayed in the original order, without a prompt. This is a separate later story; it is not part of US2.

**Why this priority**: Batch input is a useful follow-on target while preserving a small, understandable command-line app.

**Independent Test**: Run the app with two or more nonblank task-name arguments and confirm one `Task:` line per argument in input order.

**Acceptance Scenarios**:

1. **Given** two or more nonblank task-name arguments, **When** the app starts, **Then** it displays one task line per argument in order and does not prompt.
2. **Given** a batch containing a whitespace-only argument, **When** the app starts, **Then** it reports an error and displays no partial task list.
3. **Given** zero or one positional argument, **When** the app starts, **Then** the established US1 and US2 behavior remains unchanged.

### Edge Cases

- Empty input must not be presented as a task; the app must explain the problem.
- End-of-input must not be reported as a successful task entry.

## Requirements

### Functional Requirements

- **FR-001**: The repository MUST contain a small command-line test app that accepts a task name and displays it.
- **FR-002**: The app MUST NOT save task data between runs.
- **FR-003**: The app MUST make invalid or unavailable input clear rather than reporting a successful task entry.
- **FR-004**: The app MUST be usable as a direct in-repository target for trying Spec Factory changes, without a required external seed or disposable-copy workflow.
- **FR-005**: The repository MUST document how to start the app and what its initial behavior does.
- **FR-006**: The replacement MUST identify material specific to the original Feature 014 for removal, preserving unrelated work and shared behavior. Specific deletions and shared-file changes require owner approval after the inventory is presented.
- **FR-007**: The app MUST accept exactly one positional task-name argument without prompting, applying the existing invalid-input handling and exact-display behavior.
- **FR-008**: After US3 is implemented, the app MUST accept multiple positional task-name arguments and display them in order; a batch containing invalid input MUST NOT display a partial batch.

### Key Entities

- **Task name**: The text entered by the user and displayed during the current app run.

## Success Criteria

### Measurable Outcomes

- **SC-001**: A user can follow the repository instructions, enter one task name, and observe that same name displayed.
- **SC-002**: A subsequent run does not restore the task entered in the previous run.
- **SC-003**: The app can be changed directly in the repository without preparing a separate test workspace.
- **SC-004**: Original Feature 014 material is identified for owner-approved removal without treating unrelated work as disposable.
- **SC-005**: With one nonblank positional argument, the app displays the exact value without prompting; invalid arguments fail clearly.
- **SC-006**: After US3 is implemented, multiple valid positional arguments are displayed in their original order, with invalid batches rejected before any task output.

## Assumptions and Scope

- The owner chose a command-line app, direct in-repository testing, and no persistence.
- The owner later directed an expansion to support Feature 012's multi-story test. The Lead selected a single positional argument as US2 and multiple positional arguments as the later US3.
- The old Feature 014 seed-and-copy approach is replaced. Do not remove its records, shared code, or configuration until the exact proposed changes are identified and approved.
- This expansion adds no persistence, task history, completion tracking, list management, CLI flags, or separate test-project orchestration. The previously declined `--format` idea remains excluded.
- This specification does not claim that a real Spec Factory workflow has been tested or that the owner has accepted the app.
