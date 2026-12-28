# Story Summary: US-002 Update everything with one command

**Status**: Completed with limitations; accepted by the owner on 2026-12-28.

## Delivered

- `specfactory update` finds the newest release, shows a short summary, asks once, then updates the command and the project.
- Edited and unknown files are kept and listed. `--dry-run` shows every difference.
- If the command cannot be updated, the project is not touched.
- Workspaces and projects from earlier releases work without reinstalling.
- `refresh` and `upgrade` are hidden from help. `upgrade` points to `update`; `refresh` can still replace edited files.
- `init` and the installed guidance now recommend `update`.
- Backups no longer appear in `git status`.

## Verification

[QA](qa.md) and [Code Review](review.md) passed. Implementation was done by the coordinating session, not a delegated Engineer. Try it with the [quickstart](quickstart.md).

## Limitations

- `update` needs Spec Factory on PyPI, which is US-003. Until then it works only with a local package source.
- Linux, macOS and the real PyPI are unverified.
- The README still describes `refresh`; US-003 rewrites it.
- Small non-blocking findings are listed in [qa.md](qa.md).

[Execution report](execution-report.md)
