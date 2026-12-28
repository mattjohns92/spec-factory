# QA: US-002

**Result**: Pass. Independent QA on Windows 11 with the real command and `uv` 0.12.13, in isolated `uv` folders.

| Check | Result |
| --- | --- |
| Full suite on the final code | 1,136 ran, 0 failed, 7 skipped |
| Earlier full suite, before review corrections | 1,131 ran; 2 tests failed because they expected the old `upgrade` message and command list. Updated |
| `python -B scripts/validate_specialist_profiles.py` | Pass |
| Acceptance scenarios 1 to 10 | Pass, before the final corrections; the corrected areas were then re-checked |
| Real v0.8.0 and v0.9.0 projects (Claude, Copilot, both, workspace) on the final code | All 8 updated; edited files kept; rerun found nothing to do. Run by the coordinating session |

QA covered real Ctrl+C at 18 moments, forced stops, two terminals at once, locked and read-only files, late edits, long, spaced and accented paths, pinned, file and temporary installations, a missing source, and folders where updating must stop. File hashes were compared before and after.

## Corrected after QA and review

Ctrl+C could break the command while `uv` replaced it; long project paths failed on every attempt; a forced stop followed by a newer release left files wrongly marked as edited; some interruption messages were unclear.

## Known limitations, non-blocking

- A program that locks the command's files during an update can break the command. The project is unchanged, and `uv tool install --force specfactory` repairs it.
- Ctrl+C just after `uv` finishes gives an incomplete account of what changed. Rerunning continues correctly.
- If `uv` stalls while replacing the command, Ctrl+C does not stop it. Closing the window does.
- A forced stop at the moment the install record is replaced needs a manual copy. The message says which file, except in a workspace, where it wrongly suggests Git, and in very long paths, where it says Spec Factory is not installed.
- If one file fails during an update and a newer release follows, that file may be listed as edited.
- If the finished update cannot delete its own progress file, it reports a failure although the project is updated.
- A forced stop can leave a small `.sf-upgrade-` file behind.
- With input from the Windows null device, `update` asks and then cancels instead of previewing.

## Not verified

Linux, macOS, and the real PyPI.
