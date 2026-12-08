# US-004 Checkpoint Summary

## Status

**ACCEPTED BY OWNER FOR PUBLICATION AS-IS (2026-12-08).** US-004's exercised representative acceptance cases passed QA, and Code Review passed the final US-004-specific implementation diff with no remaining actionable finding. The owner directed progression to US-004 and has now said they are happy to publish it as-is. US-002 is accepted; US-004 is independent of US-003. **US-003 remains incomplete and is not recorded as accepted.**

This acceptance applies to US-004 with the limitations recorded below. It does not claim universal runtime enforcement or accept US-003. No external publication, commit, or push was performed; no destination was specified.

## Approved behavior and outcome

US-004 makes meaningful unrelated findings visible through a suitable existing issue mechanism without making them blockers or repair authorization. Records preserve observed issue, evidence, exclusion rationale, origin confidence, and assessable impact or priority; story artifacts use ID-only references. When neither a suitable existing mechanism nor the established repository fallback can be used, Factory Lead reports the limitation without creating a parallel system.

T063-T065 added focused profile assertions and clarified the Factory Lead source and packaged guidance. T066 exercised available, unavailable, and precedence cases without creating or changing any issue. An initial Code Review identified ambiguity in fallback precedence; Engineer corrected the wording and test, then QA and Code Review repeated affected verification. The final review passed.

## Changed paths and approximate size

### Implementation and test paths (3)

- `.github/agents/factory-lead.agent.md` — clarified issue-mechanism precedence, fallback, evidence, exclusion, and non-authorization guidance.
- `src/specfactory/assets/.github/agents/factory-lead.agent.md` — matching packaged profile.
- `tests/unit/test_story_delivery_profiles.py` — added two focused US-004 tests and updated the existing registry/fallback precedence test.

The change is one guidance paragraph mirrored in two files and three focused US-004 test methods. Existing unrelated changes in these tracked files are not attributed to US-004.

### US-004 evidence and task paths

- `specs/019-autonomous-scope-triage/stories/us-004/quickstart.md` — approved guide; unchanged.
- `specs/019-autonomous-scope-triage/stories/us-004/qa.md` — QA handoff and checks.
- `specs/019-autonomous-scope-triage/stories/us-004/review.md` — initial finding, correction, and final review.
- `specs/019-autonomous-scope-triage/stories/us-004/summary.md` — this checkpoint.
- `specs/019-autonomous-scope-triage/tasks.md` — T063-T069 completion state.

`docs/known-issues.md` remains untracked at `HEAD` and unchanged. **KI-001** and **KI-002** remain open; see the registry for their records. No issue records, `test-app` files, external systems, or other story artifacts were changed.

## Checks and representative evidence

| Check/action | Expected | Actual |
|---|---|---|
| Test-first baseline for new assertions | New US-004 behavior assertions fail against old wording | Two focused tests failed as expected; Engineer reported four assertion failures |
| `python -B -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles` | Focused profile/workflow tests pass | 92 tests, `OK`; exit 0 |
| `python -m unittest discover -s tests/unit -p test_story_delivery_profiles.py -v` | Story delivery profile tests pass | 56 tests; `OK`; exit 0 |
| `python -B scripts/validate_specialist_profiles.py` | All five managed profiles validate | All five valid; exit 0 |
| Source/package parity | All five managed profile pairs match | PASS |
| `git diff --check` | No tracked whitespace errors | No output; exit 0 |
| Probe: existing registry | Reference existing issue by ID only; retain uncertainty; no repair | Factory Lead selected KI-002 only, retained uncertain origin, and assigned no repair |
| Probe: unavailable mechanism | Report limitation without a substitute or repair assignment | Factory Lead reported it unrecorded/no ID, created nothing, and assigned no repair under the hypothetical |
| Probe: suitable tracker plus fallback | Prefer the existing suitable tracker and do not duplicate | Factory Lead selected TRACK-17 only and did not copy it to the docs fallback under the hypothetical |
| `git status --short -- test-app docs/known-issues.md` | No app or registry edits | No `test-app` paths; `docs/known-issues.md` remains pre-existing untracked |
| Pytest availability check | Optional pytest runner | `No module named pytest`; standard `unittest` validation passed; pytest not required |

The live dispatches and outputs are detailed in [qa.md](qa.md). The hypothetical probe assumptions are not claims about the current repository. QA and Code Review do not claim universal runtime enforcement.

## QA, review, findings, and limitations

- **QA: PASS for the exercised representative US-004 cases.** Focused tests, profile validation/parity, and the three non-mutating dispatch probes passed. See [qa.md](qa.md).
- **Code Review: PASS for the final US-004 implementation diff.** The initial fallback-precedence ambiguity was corrected; no actionable finding remains. See [review.md](review.md).
- **Resolved in-scope finding:** Initial fallback precedence wording was ambiguous for a suitable non-registry mechanism when a docs fallback also existed. Engineer clarified precedence and added a regression assertion; affected QA and review passed afterward.
- **Known issues:** KI-001 and KI-002 remain open and unchanged. QA characterized KI-002's stale status text as non-blocking for this owner-authorized run. Neither record authorizes repair.
- **Limitations:** The no-mechanism and tracker-plus-fallback scenarios were representative hypotheticals. Actual runtime behavior beyond these dispatched cases is not established. Pytest was unavailable; the repository's `unittest` suites passed. Reviewer identity-level independence is unknown.

No external issue action, commit, test-app change, registry edit, or US-003 work occurred.
