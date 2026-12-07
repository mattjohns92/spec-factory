# QA: Uppercase Task Display — US-001

**Feature**: [spec.md](../../spec.md)  
**Story**: US-001 — Display a task name in uppercase  
**Guide**: [quickstart.md](./quickstart.md)  
**Verdict**: PASS

## Checks

### Automated regression suite

- **Command**: `python -m unittest tests.unit.test_test_app`
- **Expected**: Existing tests and new uppercase cases all pass.
- **Actual**: `Ran 10 tests in 1.716s` — `OK`.
- **Exit status**: 0.

### Direct app scenarios

QA used a read-only Python subprocess harness with input piped to the app. Prompt values were supplied through stdin; this was not a real terminal and does not verify terminal input echo.

| Scenario and child arguments | Input | Expected result | Actual result |
|---|---|---|---|
| Unflagged positional: `test-app/app.py "Write a test"` | None | Exit 0; stdout `Task: Write a test\n`; no stderr | Matched |
| Flagged positional: `test-app/app.py --uppercase "Write a test"` | None | Exit 0; stdout `Task: WRITE A TEST\n`; no stderr | Matched |
| Flagged prompt: `test-app/app.py --uppercase` | `Write a test\n` | Exit 0; uppercase task, no stderr | stdout `Enter a task: Task: WRITE A TEST\n`; exit 0; no stderr |
| Unflagged prompt: `test-app/app.py` | `Write a test\n` | Exit 0; unchanged task, no stderr | stdout `Enter a task: Task: Write a test\n`; exit 0; no stderr |
| Blank flagged positional: `test-app/app.py --uppercase "   "` | None | Exit 1; empty stdout; empty-task error | stdout `''`; stderr `Task cannot be empty.\n`; exit 1 |
| Blank flagged prompt: `test-app/app.py --uppercase` | `   \n` | Exit 1; no task output | stdout `Enter a task: `; stderr `Task cannot be empty.\n`; exit 1 |
| EOF on flagged prompt: `test-app/app.py --uppercase` | Empty input | Exit 1; EOF error; no task output | stdout `Enter a task: `; stderr `No task was provided.\n`; exit 1 |
| Multiple task values with flag: `test-app/app.py --uppercase "First task" "Second task"` | None | Exit 1; empty stdout; multiple-argument error | stdout `''`; stderr `Only one task-name argument is allowed.\n`; exit 1 |
| Multiple task values without flag: `test-app/app.py "First task" "Second task"` | None | Same rejection | stdout `''`; stderr `Only one task-name argument is allowed.\n`; exit 1 |

### Hygiene and baseline

- **Command**: `git diff --check -- test-app/app.py tests/unit/test_test_app.py test-app/README.md`
- **Expected**: No whitespace errors.
- **Actual**: Clean.
- **Exit status**: 0.
- QA inspected baseline `HEAD` `a6dc755` using `git show HEAD:test-app/app.py` and `git show HEAD:tests/unit/test_test_app.py`. The baseline contains the original prompt, positional display, validation, EOF, and argument-count behavior. The baseline was inspected, not separately executed.

## Findings

No story-blocking findings. The tested implementation preserves unflagged behavior and rejects invalid or multiple inputs without task output.

## Paths and limitations

Observed story-scope paths: `test-app/app.py`, `tests/unit/test_test_app.py`, `test-app/README.md`.

Real terminal interaction and input echo were not tested. QA did not edit files or write this artifact before its handoff. Unrelated worktree paths were not assessed or attributed to this story.
