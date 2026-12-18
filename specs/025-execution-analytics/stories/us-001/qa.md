# US-001 QA Record

**Date**: 2026-12-18 | **Final verdict**: PASS WITH LIMITATIONS (QA Engineer, independent context)

## Passes

1. **Formal QA:** PASS WITH LIMITATIONS. No blocking defects.
   - Scenarios 1-9, SC-001, SC-004 and SC-005 were verified independently.
   - Findings:
     - F1: the evidence report was stale.
     - F2: events were lost when 20 processes appended at once on Windows. This was silent and undisclosed.
     - F3: an invalid `--purpose` or `--basis` dropped the whole event.
     - F4: a backwards clock was counted as a session gap.
     - F5: the same command run under a different `--class` is not treated as equivalent. Accepted as a limitation.
2. **First re-check after correction:** PASS WITH LIMITATIONS. F1-F3 were fixed. Residuals:
   - R1: a clock anomaly between sessions still inflated the gap.
   - R2: inline code passed with combined shell flags such as `bash -lc` was stored.
   - R3: `--cookie` values were not redacted.
3. **Second re-check:** PASS WITH LIMITATIONS. R1-R3 were fixed.
   - Real parallel runs showed no false clock anomaly.
   - New finding: inline code started through wrappers such as `uv run python -c` was stored.
4. **Final re-check:** PASS with one minor finding. Windows PowerShell 5.1 runs `-co "<code>"` as a command, and that code is stored. This was confirmed live.

5. **Fourth round (approved by the owner):** PASS. All four approved gaps are hidden, and ordinary commands are unchanged. 64 tests OK. Remaining minor finding: `deno eval` still stores the code.

## Key evidence

- `test_factory_events`: 61 tests, OK.
- Concurrency: 20 + 20 and 40 + 40 parallel processes. Every event was kept, with 0 invalid lines.
- Redaction:
  - 45 or more `redact_command` cases behaved correctly, both what must be removed and what must be kept.
  - Secrets, environment values and command output never appear in events.
- Failure isolation:
  - An unwritable events path, a corrupted active story, and `.factory` existing as a file never blocked a check.
  - None of these changed a check's exit status.
- Install, refresh and readiness: older v0.3.0-v0.5.0 manifests stay valid (161 tests OK).
- Governance files: the constitution, Spec Kit templates, shared policy and settings are unchanged.

## Not checked

- The wheel build. `hatchling` is unavailable offline. Packaging is covered by `test_public_package`.
- A Copilot runtime.
- PowerShell 7 (`pwsh`), which is not installed.
- The POSIX `fcntl` lock path.
- A real system clock change. It was simulated with injected events.
