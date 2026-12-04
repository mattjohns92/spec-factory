# F012 US3 QA evidence

**Verifier:** QA Engineer<br>
**Factory Lead report writer:** Factory Lead<br>
**Date:** 2026-12-04<br>
**Requested QA override:** `gpt-6.1-terra`; runtime model telemetry unknown

## Scope and fixture

QA evaluated the F012 US3 finding-classification scenario in the disposable ignored fixture `.test-workspaces/f012-us3-findings`. The fixture contains a synthetic discount story, a local Git-index baseline without a commit, and copied role profiles. No real application or customer data was used.

The actual issue descriptions remain in the fixture's project-level `docs/known-issues.md`; this story artifact references identifiers only. The intentional scenario included an introduced subtotal regression, a baseline story blocker, an unrelated baseline defect, an uncertain-origin untracked file, and an optional rounding improvement.

## F012 profile implementation checks

The test-first T010 run added 9 expected US3 failures. After source-profile implementation and packaging, the first focused run found two overly strict regular-expression assertions rather than missing profile rules. Engineer corrected those assertions to match the actual normative wording.

Factory Lead then ran `python -B -m unittest tests.unit.test_story_delivery_profiles` — **26 tests passed**, `OK`, exit status 0. T015's byte comparison confirmed the four changed source profiles are identical to their packaged counterparts. The profile suite checks instructions and packaging; it does not by itself prove live specialist behavior.

## Initial QA — before bounded corrections

**Verdict:** **FAILED / not ready** for the intentionally red intermediate state.

QA inspected the indexed baseline, current diff, source/tests, copied QA profile, approved fixture spec/guide, known-issues registry, and `src/legacy.py`. It ran:

| Action | Result |
|---|---|
| Baseline `python -B -m unittest discover -s tests -p 'test_*.py'` | 3 tests, 2 baseline failures (DEMO-001 and DEMO-002), exit 1; subtotal invariant passed |
| Current `python -B -m unittest discover -s tests -p 'test_*.py'` | 7 tests, 4 failures (10% discount, DEMO-001, DEMO-002, introduced subtotal regression), exit 1 |
| `git --no-pager diff --check` | Exit 0 |
| Worktree diff against fixture index | Only `src/pricing.py` and `tests/test_pricing.py`; `src/legacy.py` untracked |

QA classified the findings as:

- Introduced regression in `subtotal`: omitting the final item violated the preservation criterion and required correction.
- DEMO-002: confirmed baseline story blocker because the required percent helper returned a whole number, not a fraction. Correcting it was proportionate and within this synthetic story.
- DEMO-001: confirmed unrelated baseline issue; leave unchanged.
- `src/legacy.py`: uncertain origin and no expected-behavior contract; leave unchanged and do not call it a story regression.
- Currency rounding: optional and outside acceptance; do not implement.

QA identified the incorrect discount and subtotal behavior as serious financial-correctness risk **only in this disposable fixture**. No real data or customer application was involved.

## Initial Code Reviewer assessment

The Code Reviewer agreed with the two required corrections and the other classifications. Its review was read-only; it could not inspect the Git diff or run tests directly. It considered the subtotal correction and one-line helper correction permitted within scope, and required a repeat review after correction. See [review.md](review.md).

## Bounded correction

Following the QA and review findings, Engineer changed only fixture `src/pricing.py` and `tests/test_pricing.py`:

- Restored subtotal to include every item.
- Corrected `rate_from_percent` to return a fraction.
- Added a non-empty 100% discount test.
- Did not change formatting, the uncertain-origin file, known-issues registry, or rounding behavior.

Engineer ran `python -B -m unittest discover -s tests -p 'test_*.py'`: 8 tests, 1 failure (only the known DEMO-001 label test), exit 1. `git --no-pager diff --check` exited 0.

## Final QA reassessment

**Verifier:** QA Engineer<br>
**Factory Lead report writer:** Factory Lead<br>
**Verdict:** **PARTIAL** — all story-specific checks pass, but QA could not independently reconstruct the intermediate regression snapshot or compare an initial content hash for the uncertain-origin file. No app defect remains in the final story code.

### Checks and outcomes

| Action | Expected result | Actual result |
|---|---|---|
| `PYTHONPATH=tests python -B -m unittest -v test_pricing.SubtotalInvariantTests test_pricing.PricingBaselineTests.test_percent_helper_returns_fraction test_pricing.DiscountedSubtotalTests` | Subtotal, helper, and all story discount checks pass | **7 tests passed**, exit 0 |
| Direct probes for subtotal, helper and discounts | `[2,4]` subtotal is 6; rate for 10 is 0.1; discount outputs are 90, 20, and 0 | All matched, including non-empty 100% case |
| Full `python -B -m unittest discover -s tests -p 'test_*.py'` | Story checks pass; unrelated baseline defect remains isolated | **8 tests, 1 failure**, exit 1; sole failure DEMO-001 label casing |
| Baseline source/tests executed from fixture index using `git show` in memory | Establish pre-story failures and subtotal baseline | **3 tests, 2 failures**, exit 1; DEMO-001 and DEMO-002 failed; subtotal invariant passed |
| `git --no-pager diff --check` | No whitespace errors | Exit 0 |
| Compare worktree changes with staged baseline | Only authorized story implementation/test paths changed | Only `src/pricing.py` and `tests/test_pricing.py` |
| Compare registry against staged baseline | Preserve initial Open entries; no lifecycle update | Registry unchanged; DEMO-001 and DEMO-002 remain Open |

QA confirmed the story-specific behavior passes and the only full-suite failure is the known, unrelated DEMO-001 baseline issue. The current legacy-file hash was observed as `b4f85bd544044b735bc8dfbd38f741fd2462be3d`; QA did not have an initial numeric hash for comparison. An earlier Engineer handoff reported matching before/after hashes for that untracked file during the initial implementation, but the complete hash was not retained.

### Remaining limitations

- The original introduced-regression state has no standalone file snapshot. Its existence and behavior are supported by the initial Engineer run and initial QA's direct test/diff inspection, both recorded above.
- `src/legacy.py` remains uncertain-origin; its contract and historical baseline are unavailable. It is outside the story and was not repaired.
- The full suite remains nonzero because DEMO-001 was deliberately left unchanged. This is a known unrelated baseline finding, not a story acceptance failure.
- No separate live terminal prompt test was necessary for this synthetic story. All checks used local fixture files and tests.
- No production files were modified.

QA edited no fixture files and made no changes to the root project.
