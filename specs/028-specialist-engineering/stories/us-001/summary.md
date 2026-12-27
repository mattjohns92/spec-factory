# Story Summary: US-001 The right Engineer with the right expertise

**Status**: Accepted by the owner on 2026-12-28, with the limitations below

## Delivered

- Frontend Engineer and Backend Engineer for both providers, generated from the Engineer profile with the same rules and tools.
- Seven on-demand technical skills: React, web UI, TypeScript, browser testing, APIs, data and Python.
- Rules for Factory Lead to choose the Engineer, one editor at a time, and a recorded contract when both specialists contribute.
- Installation, refresh, readiness, validation, model preferences and analytics role names for the new files.

## Verification

Implementation was done directly by the coordinating session, not a delegated Engineer. QA and Code Review were independent.

| Check | Result |
| --- | --- |
| Full suite before the change | 988 tests ran; 2 failures, both comparing line endings in one existing test |
| Full suite after the implementation | 1,004 ran; 1 failure, an inventory count, since corrected. The two line-ending failures no longer occur because those files were regenerated |
| Affected modules after the last code change | 47, 109, 135 and 140 tests, all pass |
| Packaging module after the last code change | 60 of 60 pass from a copy at a path without spaces. It cannot build in this checkout, whose path contains a space; this was so before the change |
| Install and refresh from v0.8.0 in disposable repositories | Pass; see [qa.md](qa.md) |
| QA | Pass with limitations: [qa.md](qa.md) |
| Code Review | Approved after correction: [review.md](review.md) |

The full suite was not repeated after the text corrections; the affected modules were. The full-suite event in the execution report shows exit 0 because the scratch runner did not pass on the failure; the table above gives the true result.

Feature-completion verification: not run; feature not complete.

## Limitations

- How Lead chooses, and which skills Engineers load, is unverified live in both providers, by owner decision. Claude Code did list the new agents and skills in the implementing session.
- Until US-002, reports count Engineering passes for the general-purpose Engineer only.
- The packaged Copilot Lead profile is 36,826 characters (36,847 before), still above GitHub's documented 30,000. Reducing it is separate work.

[Execution report](execution-report.md)
