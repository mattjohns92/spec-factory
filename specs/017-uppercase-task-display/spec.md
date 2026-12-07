# Feature Specification: Uppercase Task Display

**Feature Branch**: `017-uppercase-task-display`

**Created**: 2026-12-06

**Status**: Approved by owner on 2026-12-06

**Input**: Owner-approved request to use the repository-root Spec Kit and Spec Factory workflow against `test-app/`, using the previously suggested optional `--uppercase` behavior as the small test feature.

## User Scenarios & Testing

### User Story 1 - Display a task name in uppercase (Priority: P1)

The owner supplies a task name with the optional `--uppercase` flag and sees the displayed task name in uppercase. Without the flag, the app continues to display task names exactly as before. If the owner uses the flag without supplying a positional task name, the app retains its prompt flow and displays the entered name in uppercase.

**Why this priority**: This is a small, directly observable enhancement that exercises the existing app and its normal Factory implementation and verification workflow.

**Independent Test**: Run the app with a mixed-case positional task name both with and without `--uppercase`. Confirm that only the flagged invocation transforms the displayed task name. Also exercise the existing prompt, validation, and argument-count behavior.

**Acceptance Scenarios**:

1. **Given** one valid positional task name and no flag, **When** the app runs, **Then** it displays the task name exactly as before.
2. **Given** one valid mixed-case positional task name and the `--uppercase` flag, **When** the app runs, **Then** it displays that task name in uppercase.
3. **Given** the `--uppercase` flag and no positional task name, **When** the app prompts for a task and the owner enters a valid name, **Then** it displays the entered name in uppercase.
4. **Given** invalid or unavailable task input, **When** the app runs with or without `--uppercase`, **Then** it rejects the input using the existing error behavior and displays no task.
5. **Given** multiple task-name arguments, **When** the app runs with or without `--uppercase`, **Then** it retains the existing rejection behavior and does not display a task.

### Edge Cases

- An empty or whitespace-only positional or prompted value remains invalid even when `--uppercase` is present.
- End-of-input during prompting remains an error and does not display a task.
- The flag must not be displayed or treated as the task name.
- The existing behavior for invocations without the flag remains unchanged.

## Requirements

### Functional Requirements

- **FR-001**: The app MUST accept an optional `--uppercase` flag with one positional task name and display the task name in uppercase.
- **FR-002**: The app MUST preserve existing behavior when `--uppercase` is absent, including exact task display, prompting, invalid-input handling, and rejection of multiple positional task names.
- **FR-003**: When `--uppercase` is supplied without a positional task name, the app MUST retain the existing prompt flow and display a valid entered task name in uppercase.
- **FR-004**: The app MUST continue to reject empty or whitespace-only task names, end-of-input, and unsupported multiple task-name arguments without displaying a task.

## Success Criteria

### Measurable Outcomes

- **SC-001**: For a valid mixed-case task name, an invocation with `--uppercase` displays the same letters in uppercase.
- **SC-002**: Without `--uppercase`, valid positional and prompted task names continue to display exactly as before.
- **SC-003**: Invalid input and multiple task-name arguments continue to produce the existing error behavior without task output.
- **SC-004**: The behavior can be verified with direct app runs and focused automated checks without additional setup or dependencies.

## Assumptions

- The accepted test feature is the optional `--uppercase` flag previously suggested to the owner; no unrelated task-management or formatting options are included.
- When `--uppercase` is used without a positional task, the existing interactive prompt is retained and the prompted value is uppercased. This is a bounded default to preserve the app's prompt capability.
- The app continues to accept no more than one positional task name; batch input is outside this feature.
- Work is limited to `test-app/` application behavior and directly related tests/documentation. Spec Kit and Factory configuration at the repository root are not changed by this feature.
