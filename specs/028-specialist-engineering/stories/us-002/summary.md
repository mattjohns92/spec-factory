# Story Summary: US-002 Reports show whether this helps

**Status**: Accepted by the owner on 2026-12-28, with the limitations below. It was the final story when presented; the owner then added US-003.

## Delivered

- The execution report shows dispatches, purposes, time and check time for each Engineering role and for all Engineering, with elapsed and overlapping time.
- Integration work has its own purpose, and each remediation cycle can name the role that found the problem.
- The multi-story summary shows the same measures. Older records keep their existing values.
- Factory Lead and `factory-retro` guidance records and uses the new information.

## Verification

Implementation was done directly by the coordinating session, not a delegated Engineer. QA and Code Review were independent.

**Feature-completion verification: ran**, on the uncommitted tree of branch `028-specialist-engineering`, after the last code change.

| Check | Result |
| --- | --- |
| Full suite, split into parallel parts | 1,014 tests ran; 1 failed, then passed on rerun (see below) |
| `python -m unittest tests.unit.test_installer` | Pass (exit 0) |
| Packaging module, from an identical copy at a path without spaces | 60 of 60 pass. It cannot build in this checkout, whose path contains a space; this was so before the feature |
| `python scripts/validate_specialist_profiles.py` | Pass (exit 0) |
| QA | Pass: [qa.md](qa.md) |
| Code Review | Approved: [review.md](review.md) |

The failing test, `test_canonical_source_checkout_is_refused_as_install_target`, compares the whole repository before and after a refused install. A story record was written to the repository while it ran. An earlier full run, before the corrections, had no failure outside packaging. Because of the failure and the packaging module, the full-suite event in the execution report shows a non-zero exit.

## Limitations

- Live agent behaviour is unverified in both providers, by owner decision: how Lead chooses an Engineer, which skills load, and whether Lead records `integration` and `--found-by`.
- This story's own Engineering figures are not representative: the implementation was not recorded as a dispatch, and the remediation was drafted before its dispatch was recorded.
- Whether specialists reduce rework can only be judged from the next three to five application stories (SC-006).
- The packaged Copilot Lead profile is 36,826 characters, above GitHub's documented 30,000. Reducing it is separate work.

[Execution report](execution-report.md)
