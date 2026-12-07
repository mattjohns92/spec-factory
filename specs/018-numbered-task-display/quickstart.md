# Quickstart: Numbered Task Display

Run these checks from the repository root against the approved implementation.

## Prerequisites

- Python 3.11 or newer.
- The repository checkout and implementation approved for this feature.
- No additional dependencies or configuration.

## Automated checks

Run:

```powershell
python -m unittest tests.unit.test_test_app
```

**Expected result:** The focused test module passes, including exact-output coverage for default, numbered, and combined-flag output and the existing input regressions.

## Manual scenarios

1. Run `python test-app\app.py "Write a test"`; expect exit 0 and exactly `Task: Write a test` on stdout.
2. Run `python test-app\app.py --numbered "Write a test"`; expect exit 0 and exactly `1. Task: Write a test` on stdout.
3. Run `python test-app\app.py --numbered --uppercase "Write a test"`; expect exit 0 and exactly `1. Task: WRITE A TEST` on stdout. Repeat with the flags reversed; output must be identical.
4. Run `python test-app\app.py --numbered`, enter `Write a test`, and confirm the prompt remains and the task line is numbered.

## Negative and regression checks

1. Run `python test-app\app.py --numbered "   "`; expect an error, nonzero exit, and no task line.
2. Run `python test-app\app.py --numbered "First task" "Second task"`; expect the existing multiple-task error and no task output or prompt.
3. Run `python test-app\app.py --uppercase "Write a test"`; expect the existing unnumbered uppercase output `Task: WRITE A TEST`.
4. Run `python test-app\app.py` and enter a task; expect the existing unnumbered prompt flow.

This guide describes required checks, not their execution. Record actual output, commands, and exit status during the story checkpoint.
