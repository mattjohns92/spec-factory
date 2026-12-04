# Review Report: US1 - Use a small test app

**Reviewer:** Factory Lead (self-review)<br>
**Review basis:** Approved `spec.md`, `plan.md`, US1 acceptance guide, implementation, focused tests, and QA handoff<br>
**Verdict:** Ready for owner decision; US1 app implementation passes and the approved cross-document alignment is applied

## What this change does

The app prompts for one task name and displays it without saving it. It rejects whitespace-only input and EOF, and it lives directly in the repository as required.

## Findings

No correctness, input-handling, persistence, or test-coverage defect was found in the US1 app implementation.

### Resolved finding

1. **Forward-looking live-test directions conflict with the new policy** (`ROADMAP.md:18`, `specs/011-factory-bug-fixing/quickstart.md:5`)
   - **What this is:** The roadmap and the Feature 011 quickstart still direct future live tests to disposable projects.
   - **Problem:** Those directions conflict with the new constitution rule requiring live Spec Factory workflow tests to target `test-app/`.
   - **Fix:** The owner approved updating these two forward-looking documents. Both now direct tests to `test-app/` and disclose that unsupported scenarios require separate approval.
   - **Result:** The owner-approved roadmap and quickstart updates are applied. Older Feature 011 plan/spec and Feature 012 spec text remains unchanged as historical material; the constitution is authoritative. Any further rewrite is a separate owner decision.

## Evidence

- Reviewed `test-app/app.py`, `test-app/README.md`, and `tests/unit/test_test_app.py` against the accepted story criteria.
- `python -B -m unittest tests.unit.test_test_app tests.unit.test_constitution_governance tests.unit.test_story_delivery_profiles` — exit 0; 25 tests passed.
- QA's controlled-input checks confirm valid input, a fresh second run, whitespace-only input, EOF handling, and in-repository location. See `qa.md` for exact outputs and statuses.

## Limitations

- This is a self-review, not an independent Code Reviewer pass.
- The interactive manual steps were owner-reported; QA reassessed the outcome as Verified.
- No live Spec Factory workflow or full repository test suite was run.
