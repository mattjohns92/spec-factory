# Quickstart: Uppercase Task Display

Run these checks from the repository root. They exercise the app under `test-app/`, the required live target for Factory workflow testing.

## Prerequisites

- Python 3.11 or newer.
- The repository checkout and approved implementation.

## Automated checks

Run:

```powershell
python -m unittest tests.unit.test_test_app
```

**Expected result:** All tests pass, including the existing regression checks and the new uppercase cases.

## Manual scenarios

1. Run `python test-app\app.py "Write a test"` and verify the output remains `Task: Write a test`.
2. Run `python test-app\app.py --uppercase "Write a test"` and verify the output is `Task: WRITE A TEST`.
3. Run `python test-app\app.py --uppercase`, enter `Write a test`, and verify the output is `Task: WRITE A TEST`.
4. Run `python test-app\app.py --uppercase "   "` and verify it reports the existing empty-task error without task output.
5. Run `python test-app\app.py --uppercase "First task" "Second task"` and verify it rejects the multiple task names without task output.

**Expected result:** Only valid displayed task text is uppercased when the flag is present; unflagged output and all existing input/error behavior remain unchanged.
