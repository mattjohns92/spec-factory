# F012 US3 Summary

## Checkpoint

**Status: Accepted by owner with the QA PARTIAL limitation recorded; progression to US4 was authorized on 2026-12-04.**

The US3 profile changes and disposable finding-classification scenario are complete. No final code defect was reported, the focused profile suite passed, and the final diff review passed. QA's final verdict remains **PARTIAL** due to missing historical evidence: no standalone snapshot of the intentionally faulty intermediate fixture state and no retained initial numeric hash for the uncertain-origin untracked file. The owner explicitly accepted the checkpoint despite that limitation by replying, “yes i do, lets move on to us4.” The acceptance does not change QA's verdict or erase the evidence limitations.

## Scope and outcomes

- Updated the Factory Lead, QA Engineer, Code Reviewer, and Engineer profiles and their four packaged mirrors for evidence-based finding classification, scope-limited correction, and reassessment.
- Added profile assertions and verified source/package mirror equality.
- Ran the US3 scenario in the ignored disposable fixture `.test-workspaces/f012-us3-findings`.
- Corrected the introduced subtotal regression and the in-scope helper blocker in that fixture only.
- Left the unrelated DEMO-001 formatting defect and uncertain-origin `src/legacy.py` untouched. DEMO-001 and DEMO-002 remain `Open` in the fixture registry; issue lifecycle transitions are outside this feature's scope.
- Did not add optional rounding or make changes to a real application or customer data.

## Verification

| Action | Expected outcome | Actual result |
|---|---|---|
| `python -B -m unittest tests.unit.test_story_delivery_profiles` | Focused profile tests pass | **26 passed**, `OK`, exit 0 (Factory Lead run) |
| T015 source/package byte comparison | Four updated profile pairs are identical | All four pairs matched (Engineer result) |
| Initial fixture baseline suite | Establish baseline behavior | **3 tests, 2 failures**, exit 1; DEMO-001 and DEMO-002 failed while subtotal invariant passed (QA) |
| Initial intentionally faulty fixture suite | Surface injected regression and story blocker | **7 tests, 4 failures**, exit 1; included subtotal regression, discount/helper failures, and DEMO-001/DEMO-002 findings (QA) |
| Final fixture story subset: `PYTHONPATH=tests python -B -m unittest -v test_pricing.SubtotalInvariantTests test_pricing.PricingBaselineTests.test_percent_helper_returns_fraction test_pricing.DiscountedSubtotalTests` | Subtotal, helper, and discount acceptance checks pass | **7 passed**, exit 0 (QA) |
| Final fixture full suite: `python -B -m unittest discover -s tests -p 'test_*.py'` | Story checks pass; unrelated baseline defect remains isolated | **8 tests, 1 failure**, exit 1; sole failure DEMO-001 label casing (QA) |
| Direct fixture probes | Subtotal 6; rate for 10% is 0.1; discounts are 90, 20, and 0 | All matched, including a non-empty 100% basket (QA) |
| Fixture `git --no-pager diff --check` | No whitespace errors | Exit 0 (QA) |
| Fixture worktree/index comparison and final review of supplied diff | Only authorized fixture implementation/tests change | Diff contains only `src/pricing.py` and `tests/test_pricing.py`; uncertain-origin `src/legacy.py` is absent (QA and Code Reviewer) |
| Fixture registry/index comparison | Do not silently transition issue records | Registry unchanged; DEMO-001 and DEMO-002 remain Open (QA) |

The profile suite tests profile wording and packaging, not live specialist behavior. The full fixture suite is not green because the deliberately untouched DEMO-001 baseline failure remains.

## QA and review

- **QA Engineer: PARTIAL.** QA directly recorded the initial failing state and the final passing story-specific checks. It could not independently reconstruct the intermediate faulty source from a standalone snapshot or compare a retained initial numeric hash for `src/legacy.py`. An earlier Engineer report says that file's initial and final hashes matched during the first implementation, but the numeric hash was not retained.
- **Code Reviewer: PASS for the final story, with limitations.** The source review found no blocking issues. A focused follow-up explicitly inspected the final unified diff supplied by Factory Lead and found no blocking diff issues. That reviewer did not run tests or independently verify the index baseline; QA's recorded checks provide the test evidence.
- The fixture's financial-correctness issue existed only in this disposable scenario and was corrected before final checks.

See [qa.md](qa.md) and [review.md](review.md) for the full chronological reports and limitations.

## Changed paths

Repository profile/test and story evidence:

- `.github/agents/factory-lead.agent.md`
- `.github/agents/qa-engineer.agent.md`
- `.github/agents/code-reviewer.agent.md`
- `.github/agents/engineer.agent.md`
- `src/specfactory/assets/.github/agents/factory-lead.agent.md`
- `src/specfactory/assets/.github/agents/qa-engineer.agent.md`
- `src/specfactory/assets/.github/agents/code-reviewer.agent.md`
- `src/specfactory/assets/.github/agents/engineer.agent.md`
- `tests/unit/test_story_delivery_profiles.py`
- `specs/012-incremental-story-delivery/tasks.md`
- `specs/012-incremental-story-delivery/stories/us-002/summary.md`
- `specs/012-incremental-story-delivery/stories/us-003/qa.md`
- `specs/012-incremental-story-delivery/stories/us-003/review.md`
- `specs/012-incremental-story-delivery/stories/us-003/summary.md`

Ignored disposable fixture changes:

- `.test-workspaces/f012-us3-findings/src/pricing.py`
- `.test-workspaces/f012-us3-findings/tests/test_pricing.py`

Pre-existing unrelated worktree changes were preserved. No F012 US4/US5 or F015 US3 work was started.

## Next step

T016's scenario, verification, and reporting deliverables are complete. The owner accepted the US3 checkpoint with QA's PARTIAL limitation and authorized progression to US4. US5 has not been started.
