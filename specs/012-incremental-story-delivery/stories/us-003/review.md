# F012 US3 Code Reviewer evidence

**Reviewer:** Code Reviewer<br>
**Factory Lead report writer:** Factory Lead<br>
**Date:** 2026-12-04<br>
**Requested reviewer override:** `claude-sonnet-5.5`; runtime model telemetry unknown

## Initial review — intentionally red fixture

**Verdict:** **FAILED / not ready** for the intermediate fixture state.

The reviewer inspected the fixture's approved spec and quickstart, current source/tests, registry, uncertain-origin file, and copied Reviewer profile. It agreed that:

- The dropped final item in `subtotal` was an introduced regression and required correction.
- DEMO-002 was a confirmed baseline defect directly blocking the approved helper-dependent discount behavior. A one-line helper correction was proportionate and in scope.
- DEMO-001 was unrelated and must remain untouched.
- `src/legacy.py` had uncertain origin and no contract; it must remain untouched and must not be called a story regression.
- Currency rounding was optional and outside acceptance.

The reviewer did not run commands or inspect the staged diff directly; its attribution of the regression relied on QA's baseline comparison. It required repeat QA/review after correction.

## Final review after correction

**Verdict:** **PASS for T016 story readiness, with limitations.** This does not constitute owner acceptance of F012 US3 or authorize F012 US4.

The reviewer inspected final `src/pricing.py`, `tests/test_pricing.py`, `src/legacy.py`, fixture spec/guide, and known-issues registry. It did not inspect the Git baseline/diff or run tests; it relied on the initial and final QA/Engineer handoffs.

### Findings

- Final source meets the story's synthetic acceptance: `subtotal` sums every item; `rate_from_percent` returns `percent / 100`; `discounted_subtotal` validates the range, uses the helper, and returns the expected discounted subtotal.
- The test evidence reports all seven story-specific checks passing, with the non-empty 100% case covered.
- The one full-suite failure is DEMO-001, a confirmed unrelated baseline issue and not a blocker.
- DEMO-002 remains listed as `Open` in the fixture registry. This is intentional: issue lifecycle transitions are outside the approved Feature 012 scope. The helper correction is evidenced by the story tests; no lifecycle transition is claimed.
- The initial QA/reviewer findings and the correction results form a consistent chronology. There is no standalone snapshot of the intermediate faulty source; the initial QA directly observed the failing invariant and recorded the test/diff results.
- `src/legacy.py` remains uncertain-origin and out of scope. The available history is insufficient to identify its origin; no fix or historical certainty is claimed.
- No rounding or unrelated formatting change was made. The serious financial-correctness issue existed only in the synthetic fixture and was corrected before final checks.

### Limitations

- No full-suite zero exit: the single failure is the intentionally retained unrelated DEMO-001 baseline finding.
- The reviewer did not personally inspect the index diff or execute tests.
- A standalone intermediate snapshot and numeric initial hash for `src/legacy.py` are unavailable; the initial QA/Engineer handoffs are retained as evidence.
- The reviewer could not confirm distinct-context telemetry or actual runtime model identity.

The reviewer found no blocking issue in the final synthetic story. T016 still requires recording QA's actual **PARTIAL** verdict and these evidence limitations honestly; the review PASS does not override QA or constitute owner acceptance.

## Focused final diff review

**Reviewer:** Code Reviewer<br>
**Factory Lead report writer:** Factory Lead<br>
**Requested reviewer override:** `claude-sonnet-5.5`; runtime model telemetry unknown

**Verdict:** **PASS** for the supplied final fixture diff.

The Code Reviewer explicitly inspected the unified diff captured by Factory Lead from `git --no-pager diff -- src/pricing.py tests/test_pricing.py`. It found no blocking issues: `discounted_subtotal` uses the fractional helper and enforces the inclusive 0–100 range; `subtotal` is not changed; existing formatting remains untouched; and `src/legacy.py` is absent from the diff. No rounding was added.

This was a diff-only assessment. The reviewer ran no tests or commands and did not independently verify the Git index, line counts, requirements artifacts, or QA output. It relied on the acceptance and test context provided in the handoff. Its findings are limited to the supplied diff; QA's actual test results remain in `qa.md`. Runtime model/context telemetry is unknown.
