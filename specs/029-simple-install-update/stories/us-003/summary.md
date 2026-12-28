# Story Summary: US-003 Install by name

**Status**: Completed with limitations; accepted by the owner 2026-12-28, including the `init --provider both` limitation.

## Delivered

- A manually started workflow that publishes an existing GitHub release to PyPI after the owner approves it. It uploads the verified files and stores no password or token.
- `scripts/check_release.py`, which refuses files whose versions or hashes differ from the approved release.
- A README that installs with `uv tool install specfactory` and updates with `specfactory update`, with one step for existing users.
- Release instructions, v0.10.0 release notes and the version number 0.10.0.
- An [owner setup and release guide](quickstart.md).

## Feature-completion verification

Run on the delivered tree: full suite, build, workflow lint, profile validation, README walkthrough and updates from older releases. Results are in [qa.md](qa.md). [Code Review](review.md) passed. The full suite predates the last small corrections; the suites they affect were run again. It will run once more on the release candidate.

Implementation was done by the coordinating session, not a delegated Engineer.

## Limitations

- v0.10.0 was published to PyPI on 2026-12-28 and installing by name was verified on Windows. Upgrading the command from PyPI is unverified until a newer version is published.
- Linux and macOS are unverified.

[Execution report](execution-report.md)
