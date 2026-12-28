# QA: US-001

**Result**: Pass. Independent QA on Windows 11 with real Spec Kit 1.0.6, in disposable projects.

| Check | Result |
| --- | --- |
| Baseline full suite, before changes | 1,075 ran, 0 failed, 7 skipped |
| Full suite with the main corrections | 1,097 ran, 0 failed, 7 skipped |
| Affected suites on the final code | 350 ran, 0 failed, 6 skipped |
| `python -B scripts/validate_specialist_profiles.py` | Pass |
| Acceptance scenarios 1 to 8 | Pass |

The suites ran in parallel groups on clean copies at a path without spaces. The full suite predates five small review corrections; every suite those corrections touch was run again afterwards.

QA covered: setup for Claude, Copilot and both; Spec Kit command missing; partial and colliding files; declined, cancelled, failed and timed-out setup; reruns; dirty, empty, worktree and submodule projects; accented paths; offline use; scripted use; workspaces; Ctrl+C in a real terminal at each step. File hashes were compared before and after.

## Findings

Four blocking findings were corrected and re-checked: ignored files missing from failure reports, a traceback on Ctrl+C, refusal of accented paths (present before this feature), and a healthy setup called broken when offline.

Not corrected, non-blocking:

- Interrupting in the moment after Spec Kit finishes gives a general message without the file list. A rerun continues correctly.
- With an older installation, the output recommends `specfactory refresh` first but still ends with advice to move files. US-002 replaces this message.
- An edited Spec Kit file is reported with a technical phrase.
- On Windows, input from the null device counts as a terminal; `init` asks, then cancels without changes.

## Not verified

Linux, macOS, live Claude Code and Copilot sessions. Partial, timed-out and non-zero results were injected after a real setup.
