# F015 US2 QA evidence

**Verifier:** QA Engineer<br>
**Factory Lead report writer:** Factory Lead<br>
**Date:** 2026-12-04

The owner accepted the F015 US2 checkpoint on 2026-12-04 at 14:42 (+10:30); this QA verdict itself is not owner acceptance.

## Verdict

**VERIFIED for F015 US2.** This does not constitute owner acceptance and does not authorize F015 US3.

## Manual checks

QA ran the probe in `quickstart.md` from the repository root in PowerShell with Python 3.11.0.

| Action | Expected result | Actual result |
|---|---|---|
| One positional name with stdin at EOF | Exit 0, exact `Task:` line, no prompt | Pass: stdout `'Task: Write a test\n'`, stderr empty, exit 0 |
| One name with two leading/trailing spaces and stdin left open | Exit without waiting; exact input preserved | Pass: stdout `'Task:   Write a test  \n'`, stderr empty, exit 0 |
| Whitespace-only and empty positional argument | Nonzero, clear error, no prompt or task output | Pass: both exit 1, stdout empty, stderr `'Task cannot be empty.\n'` |
| Two or three valid positional arguments | Reject without prompt or partial output until US3 | Pass: both exit 1, stdout empty, stderr `'Only one task-name argument is allowed.\n'` |
| No-argument valid, fresh-run, empty, whitespace-only, and EOF behavior | Preserve accepted US1 behavior | Pass: interactive prompt observed before input; fresh process did not restore prior task; invalid cases exited 1 with the established errors and no task output |

## Automated checks

From the repository root:

```text
python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles
Ran 25 tests
OK
Exit status: 0
```

The 25-test result is the historical run recorded at that time. A later focused retest after the profile suite grew ran `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles`: **43 tests, OK, exit 0**.

## Findings and limitations

- US3 batch output is absent; the multiple-argument rejection cases verify the later behavior was not implemented early.
- Factory Lead observed the native Engineer task dispatch and result. QA did not independently observe that dispatch; no separate interactive VS Code Chat session was run.
- The app, README, and test file are untracked, so Git cannot independently establish their exact delta from the prior untracked baseline. Engineer task results and the recorded baseline fingerprints identify the intended write scopes.
- QA did not execute the later US3 guide, and no app state is persisted or audited on disk.
- The earlier proposed format-option expansion was declined by the owner and remains excluded.
- No large change was manufactured. Lead's pre-start assessment treated the cross-file positional-input work as proportionate to the owner-directed test-target expansion; no fixed size threshold was used.

No files were edited by QA.
