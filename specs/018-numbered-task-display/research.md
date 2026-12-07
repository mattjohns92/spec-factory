# Research: Numbered Task Display

## Decision 1: Extend the existing manual CLI option handling

- **Decision**: Recognize `--numbered` alongside the existing `--uppercase` option, keeping the current positional-task and prompt flow.
- **Rationale**: The app already handles `--uppercase` as an optional formatting flag without a third-party parser. Reusing the existing structure is the smallest change and retains option order flexibility.
- **Alternatives considered**: Introducing a new parser or a general formatting abstraction. Neither is needed for one additional boolean output option.

## Decision 2: Prefix the existing task line

- **Decision**: When numbering is enabled, format the display as `1. Task: <task>`. Keep the task text transformation separate so `--uppercase` applies to the task name, not the label or number.
- **Rationale**: This preserves the existing `Task: ` label and makes the requested 1-based number an unambiguous prefix.
- **Alternatives considered**: Replacing the existing label with a different format. This would unnecessarily change established output.

## Decision 3: Add coverage to the existing subprocess test module

- **Decision**: Extend `tests/unit/test_test_app.py` with exact-output checks for default, numbered, and combined-flag behavior; retain the existing suite for prompt and invalid-input regressions.
- **Rationale**: The module already launches the real CLI in subprocesses and asserts its output, error stream, and exit status.
- **Alternatives considered**: Adding a new test harness or testing only an internal function. Neither validates the user-visible CLI contract as directly.

## Unknowns

No material technical unknowns remain. Python 3.11+ and the standard-library unittest setup are confirmed by the repository configuration and existing tests.
