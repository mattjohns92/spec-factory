# US-001 Checkpoint: Automatic Execution Report

**Date**: 2026-12-18 | **Status**: ACCEPTED by the owner on 2026-12-18, after the owner-approved fourth redaction round, with the limitations below disclosed

## Evidence

- **Full suite (final tree):** 832 tests run, failures=2, errors=1, skipped=7. These are the same three environmental failures as the baseline:
  - Two CRLF asset comparisons in this Windows checkout.
  - `test_public_distribution`'s build failing because the repository path contains a space. That module passes 60 of 60 tests in a copy whose path has no spaces.
- **Baseline before the change:** 769 tests, failures=2, errors=1, skipped=7.
- **`test_factory_events`:** 64 tests, OK, after the fourth round. `test_factory_events` and `test_public_package` together: 87 tests, OK. The full suite was not rerun, because only the script and its tests changed.
- **QA:** PASS WITH LIMITATIONS after four focused re-checks, including the fourth round. See [qa.md](qa.md).
- **Code Review:** APPROVE WITH NON-BLOCKING FINDINGS after four focused re-reviews, including the fourth round. See [review.md](review.md).
- **Live Claude Code run (SC-001):** a real story was run in a disposable installed copy of `test-app/` with the prompt *not* mentioning analytics.
  - Lead recorded `story-start`, the dispatch and return of Architect, Engineer, QA and Code Reviewer, and the checkpoint. It generated the report without being asked.
  - Every duration in the report matched the event timestamps.
  - Evidence is in [evidence/](evidence/), together with a note on how the evidence was corrected afterwards.
- **Broken-recorder live run (SC-002):** the story still reached readiness. QA passed it and Code Review approved it. Lead disclosed that analytics were not recorded, gave no estimates, and recommended `specfactory refresh`.
  - No artifact from this run was kept. This result comes from the Engineer's run report, and is supported by QA's failure-isolation checks.
- **Overhead (no target set):**
  - Engineer, small repository: `run` adds about 265 ms per check (median) and `record` takes about 110 ms.
  - QA, scratch repository: about 424 ms per check and about 196 ms per `record`.
  - Most of the cost is the git fingerprint.
- **Governance (SC-004):** the constitution, Spec Kit templates, shared policy and settings files are unchanged.
- **Execution report for this story:** none. This story was delivered in the Factory's own repository before the recorder existed, so its analytics were not recorded. Nothing is reconstructed.

## Corrections made in this story

- **Report and attribution:** report sections aligned to A-G, role names normalised, and `--role` added to check runs.
- **Active-story state:** `story-end` added. Active-story state moved to a folder that ignores itself.
- **Redaction:** inline code, credentials, cookies and home paths are now removed.
- **Concurrency:** appends are locked, so no events are lost.
- **Timestamps:** clock-anomaly and session-gap handling corrected.
- **Report wording:** fixed.
- **QA profile:** now states that the runner's analytics write is permitted.
- **Evidence:** sanitised and regenerated.

## Limitations (unverified or accepted)

- **Inline-code hiding is best-effort, using lists of known programs and options.**
  - The owner approved a fourth round of fixes on 2026-12-18. It closed these gaps:
    - `bash -e -c` stored the code.
    - `powershell -co`, `-CommandWithArgs` and the `/Command` forms were not caught.
    - Values of wrapper options such as `uv run --extra` stopped detection.
    - Code passed through `env -S` and `npx -c` was stored.
  - Gaps that remain and are not fixed:
    - `deno eval`.
    - Options that are not on the list, such as `uv run -w`, `--with-requirements` and `uv --cache-dir … run`.
    - `pwsh --command` with a double dash. This one is unverified.
    - Shell flags where `c` is not the last letter, as in `bash -ce`.
    - Backslash program paths inside `env -S` on Windows.
  - Secret patterns, `KEY=value` assignments, URL credentials and opaque tokens are still removed in every case.
- **Copilot:** runtime behaviour is unverified, and only the profile text is checked. The Copilot cloud agent cannot keep local analytics.
- **Profile corrections:** the `--role`, `story-end` and QA-exception wording were added after the live run. They are verified by text and unit tests only.
- **Platform coverage:**
  - The POSIX lock path is not exercised.
  - Behaviour with a real clock change is not exercised.
  - Overhead in large repositories is unknown.
- **Documented in the README:**
  - Nested repositories are ignored by the fingerprint.
  - Exit codes: POSIX signal deaths are reported as 128+N. Windows NTSTATUS exit codes may not pass through on older Python versions.
  - The same command run under a different `--class` is not treated as equivalent.
- **Out of scope for this story:**
  - US-002 hooks and US-003 summary and retro work.
  - The installer's "Next steps" text tells a Claude-only installation to select Factory Lead in Copilot Chat. This was noted, not changed.
  - A recommendation for the risk-tier, repair-limit and QA-timing policy summary, which is US-003 T017.
