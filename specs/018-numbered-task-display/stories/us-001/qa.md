# QA: Numbered Task Display - US-001

**Feature**: [spec.md](../../spec.md)  
**Story**: US-001 - Display a numbered task  
**Guide**: [quickstart.md](./quickstart.md)  
**Verifier**: QA Engineer (delegated)  
**Report writer**: Factory Lead, from the QA handoff  
**Verdict**: PASS

## Checks

### Focused automated tests

- **Command**: `python -m unittest tests.unit.test_test_app`
- **Expected**: All focused tests pass, including default, numbered, combined-flag, and existing regression cases.
- **Actual**: `Ran 14 tests ... OK`.
- **Exit status**: 0.
- **Limitations**: QA received the test-runner transcript but did not separately capture stdout and stderr streams. The exact elapsed time was not included in the handoff.

### Manual subprocess scenarios

QA used a Python subprocess harness with the resolved `test-app/app.py` path, `-B`, captured text output, and a 10-second timeout. Prompt input was supplied through stdin; EOF used an empty stdin stream. The precise harness command was not included in the handoff; the actions and child arguments below reflect the QA report. `\n` denotes the observed newline.

| Action / child arguments | Input | Expected result | Actual result |
|---|---|---|---|
| Default positional: `["Write a test"]` | None | Exit 0; stdout `Task: Write a test\n`; empty stderr | Matched exactly; exit 0; stderr `''` |
| Numbered positional: `["--numbered", "Write a test"]` | None | Exit 0; stdout `1. Task: Write a test\n`; empty stderr | Matched exactly; exit 0; stderr `''` |
| Uppercase only: `["--uppercase", "Write a test"]` | None | Exit 0; stdout `Task: WRITE A TEST\n`; empty stderr | Matched exactly; exit 0; stderr `''` |
| Combined, numbered first | None | Exit 0; stdout `1. Task: WRITE A TEST\n`; empty stderr | Matched exactly; exit 0; stderr `''` |
| Combined, uppercase first | None | Exit 0; stdout `1. Task: WRITE A TEST\n`; empty stderr | Matched exactly; exit 0; stderr `''` |
| Combined, task before flags | None | Exit 0; stdout `1. Task: WRITE A TEST\n`; empty stderr | Matched exactly; exit 0; stderr `''` |
| Numbered prompt: `["--numbered"]` | `Write a test\n` | Exit 0; stdout `Enter a task: 1. Task: Write a test\n`; empty stderr | Matched exactly; exit 0; stderr `''` |
| Combined prompt: `["--uppercase", "--numbered"]` | `Write a test\n` | Exit 0; stdout `Enter a task: 1. Task: WRITE A TEST\n`; empty stderr | Matched exactly; exit 0; stderr `''` |
| Default prompt: `[]` | `Write a test\n` | Exit 0; stdout `Enter a task: Task: Write a test\n`; empty stderr | Matched exactly; exit 0; stderr `''` |
| Whitespace positional with both flags | None | Exit 1; empty stdout; empty-task error | stdout `''`; stderr `Task cannot be empty.\n`; exit 1 |
| Whitespace prompt with both flags | `   \n` | Exit 1; prompt may appear, but no task display; empty-task error | stdout `Enter a task: `; stderr `Task cannot be empty.\n`; exit 1 |
| Multiple task values with numbering | None | Exit 1; no task output or prompt; multiple-task error | stdout `''`; stderr `Only one task-name argument is allowed.\n`; exit 1 |
| Multiple task values with both flags | None | Exit 1; no task output or prompt; multiple-task error | stdout `''`; stderr `Only one task-name argument is allowed.\n`; exit 1 |
| Numbered prompt EOF | Empty input | Exit 1; prompt may appear, but no task display; EOF error | stdout `Enter a task: `; stderr `No task was provided.\n`; exit 1 |

The harness itself exited 0 after completing these cases. Valid child runs returned 0; invalid child runs returned 1 as shown.

### Baseline comparison and scope

- QA ran the current app's default positional and prompt cases and compared those outputs to the committed `HEAD` app executed in memory; both outputs matched.
- This was not a snapshot of the pre-US-001 working tree. The task-start worktree already contained uncommitted `--uppercase` work in the same three implementation paths; QA did not reconstruct that exact prior working tree.
- QA reported no file changes.

## Findings

No findings. No acceptance blocker or serious security, financial-correctness, or data-loss risk was observed.

## Limitations

- Prompt input was piped through stdin, not entered in a live terminal; terminal input echo was not tested.
- EOF was tested with an empty pipe, not by sending Ctrl+Z in a Windows terminal.
- The full repository test suite was not run.
- The exact subprocess harness command and separate test stdout/stderr streams were not available in the QA handoff.
