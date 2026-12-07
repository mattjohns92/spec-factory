# Feature Specification: Numbered Task Display

**Feature Branch**: `018-numbered-task-display`

**Created**: 2026-12-06

**Status**: US-001 accepted by owner on 2026-12-06

**Input**: Add an optional `--numbered` flag to the sample CLI in `test-app/`. When set, prefix each displayed task with its 1-based number; otherwise preserve the current output, including existing `--uppercase` behavior. Add focused tests for default output, numbering, and using both flags, and update the test app README. Keep implementation changes limited to the test app and its directly related tests/documentation.

## User Scenarios & Testing

### User Story 1 - Display a numbered task (Priority: P1)

The user runs the sample CLI and can optionally request a 1-based number before the displayed task. Without `--numbered`, the existing display remains unchanged. The numbering option can be combined with `--uppercase`, and both formatting behaviors apply to the same task.

**Why this priority**: This is a small, directly observable enhancement to the repository's sample app.

**Independent Test**: Run the app with a positional task with no formatting flags, with `--numbered`, and with both `--numbered` and `--uppercase`; compare the exact output. Exercise prompt behavior to ensure the new flag does not disable it.

**Acceptance Scenarios**:

1. **Given** a valid task name and no `--numbered` flag, **When** the app displays the task, **Then** the current `Task: <name>` output is unchanged.
2. **Given** a valid task name and `--numbered`, **When** the app displays the task, **Then** it prefixes the existing task display with `1. ` (for example, `1. Task: Write a test`).
3. **Given** a valid mixed-case task name and both `--numbered` and `--uppercase`, **When** the app displays the task, **Then** it prefixes the display with `1. ` and displays the task name in uppercase.
4. **Given** `--numbered` with no positional task name, **When** the user enters a valid task at the existing prompt, **Then** the task is displayed with the `1. ` prefix.
5. **Given** invalid task input or multiple task-name arguments, **When** the app runs with or without either formatting flag, **Then** existing validation and error behavior is preserved and no task is displayed.

### Edge Cases

- Empty or whitespace-only task names remain invalid with either flag or both flags.
- End-of-input at the prompt remains an error.
- The flags are not treated as task names and can be supplied in either order.
- More than one positional task name remains unsupported.

## Requirements

### Functional Requirements

- **FR-001**: The app MUST accept an optional `--numbered` flag for a valid task supplied as a positional argument or through the existing prompt.
- **FR-002**: When `--numbered` is present, the app MUST prefix each displayed task with its 1-based number, before the existing `Task: ` label.
- **FR-003**: When `--numbered` is absent, the app MUST preserve the current output exactly.
- **FR-004**: The app MUST preserve the existing `--uppercase` behavior when used alone and MUST apply uppercase transformation to the task name when both flags are used.
- **FR-005**: The app MUST preserve existing input validation, prompt, end-of-input, and multiple-task-argument rejection behavior.
- **FR-006**: The test app README MUST document the new flag and show how to use it with the existing uppercase option.
- **FR-007**: Focused automated tests MUST verify unchanged default output, numbered output, and output when both flags are used.

## Success Criteria

### Measurable Outcomes

- **SC-001**: A valid task run without `--numbered` produces the exact existing output, including when `--uppercase` is used alone.
- **SC-002**: A valid task run with `--numbered` produces a display prefixed by `1. `, whether supplied positionally or at the existing prompt.
- **SC-003**: A valid task run with both flags produces one correctly numbered task display whose task name is uppercase.
- **SC-004**: Focused automated checks pass for default, numbered, and combined-flag output, with invalid-input behavior unchanged.

## Assumptions

- The sample app continues to accept at most one task name per invocation, so its 1-based number is `1`.
- Numbering is displayed as `1. ` immediately before the existing `Task: ` label.
- The existing `--uppercase` flag and prompt behavior are the baseline; no additional task-management behavior is introduced.
- Application and README changes are limited to `test-app/`; focused regression coverage belongs in the existing `tests/unit/test_test_app.py`, with only the Spec Kit artifacts required by this approval workflow outside those paths.
