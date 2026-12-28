# QA: US-003 and Feature 029 completion

**Result**: Pass with limitations. One blocking finding was corrected. Publishing itself cannot be tested before the first real release.

| Check | Result |
| --- | --- |
| Full suite with US-003 in place | 1,150 ran, 0 failed, 7 skipped |
| Affected suites after the last corrections | 332 ran, 0 failed |
| `python -B scripts/validate_specialist_profiles.py` | Pass |
| `actionlint` 1.7.12 on the workflow | No errors |
| `twine check --strict` on the wheel and sdist | Pass (before the last corrections) |
| Release check on the real v0.9.0 files | Pass; altered, missing, renamed, extra and mismatched files refused |
| README followed as a new user and as a v0.9.0 user, with a local package source | Pass |
| Updates from real v0.1.8, v0.4.0 and v0.6.0 projects | Pass, run by the coordinating session |

These commands ran on clean copies at a path without spaces, in parallel groups.

## Success criteria

SC-001 to SC-005 pass. SC-006 passes from the refresh tests in the full suite and the updates of real older projects.

## Corrected

- The README still recommended `refresh` in one place (blocking).
- On a busy machine, the first `init` could call the Spec Kit command it had just installed unusable. It now waits for the first start.
- The workflow now also requires the approval environment to be limited to chosen branches.

## Known limitations, non-blocking

- `init --provider both` stops if you have edited a Spec Factory file, although the specification says a requested provider is still added. The README says so. Changing it is an owner decision.
- Limitations from [US-001](../us-001/qa.md) and [US-002](../us-002/qa.md) remain.

## Not verified

- Installing from the real PyPI, the approval pause, and PyPI accepting the upload. The first release proves these.
- Linux, macOS, and live Copilot or Claude Code sessions.
