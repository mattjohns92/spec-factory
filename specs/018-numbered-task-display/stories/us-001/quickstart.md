# Story Acceptance Guide: US-001 - Display a numbered task

## Objective

Verify that the CLI optionally prefixes its single displayed task with `1. ` before the existing `Task: ` label, while preserving default output, existing `--uppercase` behavior, prompt behavior, and input validation.

## Prerequisites

- Run commands from the repository root in PowerShell.
- Python 3.11 or newer is available.
- The implementation is available after owner approval of the plan.

## Required data and configuration

- No additional configuration, dependencies, or persistent data are required.
- Use `Write a test` as the sample task to check mixed-case input and uppercase output.
- Tasks are transient and are not saved.

## Exercise steps and expected results

For each positional invocation, check the exit status and exact standard output. Successful runs return exit status `0`; the task line ends with the platform's normal newline.

1. **Default output remains unchanged**

   ```powershell
   python test-app\app.py "Write a test"
   ```

   Expected stdout: `Task: Write a test`; no number prefix.

2. **Existing uppercase behavior remains unchanged**

   ```powershell
   python test-app\app.py --uppercase "Write a test"
   ```

   Expected stdout: `Task: WRITE A TEST`; no number prefix.

3. **Numbered output**

   ```powershell
   python test-app\app.py --numbered "Write a test"
   ```

   Expected stdout: `1. Task: Write a test`.

4. **Both formatting flags compose and their order does not matter**

   ```powershell
   python test-app\app.py --numbered --uppercase "Write a test"
   python test-app\app.py --uppercase --numbered "Write a test"
   python test-app\app.py "Write a test" --uppercase --numbered
   ```

   Each invocation returns exit status `0` and outputs exactly `1. Task: WRITE A TEST`.

5. **Numbering works with the existing prompt**

   ```powershell
   python test-app\app.py --numbered
   ```

   Enter `Write a test` at the prompt. Expected: the existing `Enter a task: ` prompt remains and the displayed task line is `1. Task: Write a test`; exit status is `0`.

6. **Both flags work with the existing prompt**

   ```powershell
   python test-app\app.py --uppercase --numbered
   ```

   Enter `Write a test` at the prompt. Expected: the existing prompt remains and the displayed task line is `1. Task: WRITE A TEST`; exit status is `0`.

7. **Unformatted prompt remains unchanged**

   ```powershell
   python test-app\app.py
   ```

   Enter `Write a test` at the prompt. Expected: the existing prompt remains and the displayed task line is `Task: Write a test`; exit status is `0`.

8. **Run focused regression tests**

   ```powershell
   python -m unittest tests.unit.test_test_app
   ```

   Expected: all tests pass, including the exact-output checks for default, numbered, and combined-flag behavior.

## Negative and edge checks

1. Run `python test-app\app.py --numbered --uppercase "   "`. Expected: nonzero exit status, existing invalid-task error behavior, and no successful task display.
2. Run `python test-app\app.py --numbered "First task" "Second task"`. Expected: nonzero exit status, existing multiple-task rejection, and no task output or prompt.
3. Run `python test-app\app.py --numbered` and send end-of-input (Ctrl+Z, then Enter in a Windows terminal). Expected: nonzero exit status, existing end-of-input error behavior, and no successful task display.

## Later-story exclusions

US-001 is the only story in this feature. This guide does not add multiple-task support, numbering across invocations, persistence, new configuration, or changes to prompt or validation semantics.

## Dependencies and limitations

- This guide describes checks to run after the plan is approved and implementation is available; none of these checks has been run as part of planning.
- The app accepts at most one task per invocation, so the displayed 1-based number is always `1`.
