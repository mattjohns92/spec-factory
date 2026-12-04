# Quickstart: Simple Test App

From the repository root, with Python 3.11 or newer:

1. Run `python test-app\app.py`.
2. Enter a task name and confirm it is displayed.
3. Run it again and confirm the earlier task is not restored.
4. Try an empty input and end-of-input; neither should be reported as a successful task.
5. After US2, run `python test-app\app.py "Write a test"` and confirm the exact name is displayed without a prompt. A whitespace-only argument must fail clearly; two arguments must still be rejected.
6. Only after US3 is accepted and implemented, run `python test-app\app.py "First task" "Second task"` and confirm both names appear in order. A batch with whitespace-only input must fail without partial output.
7. Run `python -B -m unittest tests.unit.test_test_app` and check that it passes.

The multi-argument check is later-story behavior and is not expected before US3. This guide does not establish a live Spec Factory run or owner acceptance.
