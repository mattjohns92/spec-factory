# US-001 Code Review Record

**Date**: 2026-12-18 | **Final verdict**: APPROVE WITH NON-BLOCKING FINDINGS (Code Reviewer, read-only, no commands run)

## Passes

1. **Initial review: APPROVE WITH NON-BLOCKING.**
   - M1: a stale active story would attribute later runs to an accepted story.
   - M2: inline code from `-c` and `-e` was stored.
   - M3: redaction had gaps (whitespace handling, spaced arguments, `-u user:pass`, home-directory prefixes).
   - M4: the stale evidence report presented pre-correction defects as results.
   - Low findings L1-L11.
   - L5 (nested repositories), L7 (Windows NTSTATUS and the 128+N exit mapping) and L9 (fingerprint cost) were accepted as documented limitations.
2. **First re-review: APPROVE WITH NON-BLOCKING.** All of M1-M4 and the assigned L items were resolved. New findings:
   - N1: false clock anomalies for check runs that overlap other events.
   - N2: inline-code redaction matched options regardless of program, so it over-redacted options such as `tox -e` and `dotnet test -c`.
   - N3: the anomaly wording was wrong across sessions.
   - N4: `python -u <path>` was mangled.
3. **Second re-review: APPROVE WITH NON-BLOCKING.** N1-N4 were resolved. New findings:
   - F1: a long final check inflated the session gap.
   - F2: PowerShell `-e` and abbreviated option forms were not redacted.
   - F3: inline-code coverage is best-effort.
4. **Final re-review: APPROVE WITH NON-BLOCKING.** F1, F2 and the wrapper gap were resolved. Remaining minor findings are recorded in [summary.md](summary.md) under Limitations.

5. **Fourth round (approved by the owner): APPROVE WITH NON-BLOCKING.** All four items are fixed, with no infinite loop, no shlex failure and no exception that reaches `run`. Remaining low-severity coverage gaps are listed in [summary.md](summary.md).

## Verified correct

- The runner:
  - Passes exit status and output through, without a shell.
  - Keeps memory use bounded.
  - Cannot be blocked or have its exit status changed by a recording failure.
- Locked single-write appends, with no deadlock.
- Report arithmetic and labelling:
  - Wall-clock, cumulative, union and concurrent time are kept separate.
  - Unknown values are labelled.
  - Repeated checks are listed as candidates, not as waste.
  - Sections A-G are present.
- Registration and handling of older manifests.
- Profile wording against Decisions 3 and 4.
- Packaged and root copies are the same.
- The work stays within the scope of US-001.
