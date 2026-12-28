# Story Summary: US-001 Set up a project with one command

**Status**: Completed with limitations; accepted by the owner on 2026-12-28.

## Delivered

- `specfactory init` installs the Spec Kit command and sets up Spec Kit when missing, then adds Spec Factory, after one plan and one confirmation.
- The provider follows the project's Spec Kit. `init` asks only when there is none.
- Existing, partial or clashing files stop it before any change. Success is judged by the project's resulting state.
- Failures and interruptions say what changed and what to do next.
- `init` no longer asks about models.
- Paths with accented characters now work on Windows.

The new module is `project_setup.py`, because a package safety rule rejects file names containing "speckit".

## Verification

[QA](qa.md) and [Code Review](review.md) passed. Implementation was done by the coordinating session, not a delegated Engineer. Try it with the [quickstart](quickstart.md).

## Limitations

- Linux, macOS and live provider sessions are unverified.
- Until US-002 and US-003, updates still use `specfactory refresh` and installation still needs a long command.
- Four small non-blocking findings remain; see [qa.md](qa.md).

[Execution report](execution-report.md)
