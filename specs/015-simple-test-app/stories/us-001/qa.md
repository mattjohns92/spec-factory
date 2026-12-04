# QA Report: US1 - Use a small test app

**Feature:** 015-simple-test-app<br>
**Story:** US1 - Use a small test app<br>
**Guide:** `specs/015-simple-test-app/stories/us-001/quickstart.md`<br>
**Verifier:** QA Engineer<br>
**Report writer:** Factory Lead, transcribed from the QA handoff<br>
**Initial verdict:** Partial.<br>
**Updated verdict:** Verified, based on the QA Engineer's reassessment of automated checks and owner-reported interactive evidence.

## Checks

| Check | Expected | Actual | Result |
|---|---|---|---|
| `python --version` | Python 3.11 or newer | Exit 0; `Python 3.11.0` | Pass |
| `python -B -m unittest tests.unit.test_test_app` | Focused app tests pass | Exit 0; 4 tests passed | Pass |
| `python -B -m unittest tests.unit.test_constitution_governance` | Updated live-test policy is covered | Exit 0; 4 tests passed | Pass |
| Valid app input: `Write a test\n` | Prompt and display the entered task; exit successfully | Piped subprocess; exit 0; stdout `Enter a task: Task: Write a test\n`; stderr empty | Pass |
| Second app run: `Second task\n` | Display second task and do not restore the first | Piped subprocess; exit 0; stdout `Enter a task: Task: Second task\n`; `First task` absent | Pass |
| Whitespace-only input: `   \n` | Report an input error, not success | Piped subprocess; exit 1; stderr `Task cannot be empty.\n` | Pass |
| EOF input: empty stdin | Report an input error, not success | Piped subprocess; exit 1; stderr `No task was provided.\n` | Pass |
| In-repository app target | Resolve to this checkout, without a separate copy | `Resolve-Path test-app\app.py` resolved to the repository file; corrected native-path containment check reported `inside_repo=True` | Pass |

The direct app checks used controlled piped stdin from a PowerShell/Python subprocess harness. They did not simulate an interactive terminal session.

## Owner interactive evidence

The owner reported running `python test-app\app.py` from the repository root twice:

1. Entered `Write a test`; observed `Task: Write a test`.
2. Started a new run and entered `second task`; observed `Task: second task`, with no previous task restored.
3. Entered spaces and pressed Enter; observed `Task cannot be empty.` and the prompt returned.
4. Sent EOF with Ctrl+Z then Enter; observed the terminal echo `^Z`, followed by `No task was provided.` and the prompt returned.

This confirms all four interactive guide outcomes from the owner's reported observations. The owner did not capture exit statuses or stderr for these manual runs. QA's automated subprocess checks separately observed exit 1 and the expected stderr for whitespace-only input and EOF.

## Limitations

- QA did not personally perform a native interactive session; all four interactive outcomes are owner-reported.
- No live Spec Factory workflow or interactive native dispatch was performed or claimed.
- The bug-specific reproduction procedure does not apply to this feature story.
- QA reported that `git status --short` was unchanged during its checks and that it made no file edits.

The QA Engineer reassessed the full evidence and returned **Verified**. The interactive steps were owner-performed and owner-reported, not personally performed by QA. No live Spec Factory workflow or interactive native dispatch is claimed.
