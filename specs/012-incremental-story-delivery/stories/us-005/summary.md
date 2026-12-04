# F012 US5 Summary

## Checkpoint

**US5 checkpoint: Accepted by owner. Final integration: Incomplete; T029 open with partial evidence.**

The owner selected option 1: use disposable repository fixtures for US5 Stage A and leave the in-repository `test-app/` unchanged. The US5 profile guidance and tests are complete, Stage A registry checks passed within the evidence and provenance limits recorded in [qa.md](qa.md), and the final artifact-reference QA check passed. Code Review passed for the implementation content, with review scope limitations recorded in [review.md](review.md).

The owner accepted the US5 checkpoint by replying “Yes” on 2026-12-04 at 13:55 (+10:30), authorizing final integration. This is manual checkpoint acceptance, not selection of automatic continuation. T026 is complete. T020 remains open with the previously accepted US4 auto-scenario limitation.

## Approved behavior

- Reuse a suitable existing project-level registry; otherwise use the affected repository's `docs/known-issues.md`.
- Record only initial Open entries with the specified provenance and repository identity.
- Reference issues by ID in story artifacts without copying their full records.
- Recording does not block the current story or authorize Engineer repair.
- Keep Feature 012's approved issue-management exclusions; Stage B final integration is deferred.

## Actual changes

- Updated the Factory Lead, QA Engineer, and Code Reviewer profiles and their packaged mirrors.
- Added US5 registry, reference, exclusion, and parity assertions to `tests/unit/test_story_delivery_profiles.py`. This test file was already untracked at the start of the US5 work.
- Marked T021-T025 complete in [tasks.md](../../tasks.md); T026 was subsequently completed after the final artifact-reference QA check.
- Created this story's QA, review, and summary evidence.
- Created and exercised synthetic disposable fixtures under [`f012-us5-known-issues`](../../../../.test-workspaces/f012-us5-known-issues/), including two independent repository roots. These fixtures are ignored and are not real project issues.
- No real project registry, app source, constitution, or F015 artifact was changed.

## Checks and results

| Action | Expected | Actual |
|---|---|---|
| `python -B -m unittest tests.unit.test_story_delivery_profiles` | Profile instructions, exclusions, and packaging checks pass | **35 tests passed**, exit 0 (QA). |
| Native Factory Lead Stage A tasks in the disposable fixtures | Reuse/fallback and multi-repository identities are recorded without repair | Task-result summaries reported the operations; QA inspected the resulting registry entries. The summaries are parent-observed and not raw transcripts. |
| Separate-root checks with `git -C ... rev-parse --show-toplevel` | Each fixture is its own repository | Both paths resolved to distinct Git roots; exit 0. |
| Source/package profile comparison | Three managed source profiles match their assets | **Passed**; each SHA-256 pair matched (details in [qa.md](qa.md)). |
| Code Review of T021-T025 content | No blocking scope or logic issue remains | **PASS** for the reviewed content and supplied plan/diff excerpts; documented limitations and Low test-precision observations remain. |
| QA review of this story's QA, review, and summary artifacts | Issue references use IDs only without duplicating records | **PASS**; final focused QA recheck confirmed the IDs, provenance, scope, and status wording. |

## Phase 8 final integration

| Task | Action | Actual |
|---|---|---|
| T027 | Run the focused and broader unit checks | **PASS:** 96 tests, `OK`, exit 0. See the exact command and duration in [qa.md](qa.md). |
| T028 | Run install, refresh, and public-distribution regressions | **PASS:** 427 tests, `OK (skipped=6)`, exit 0. One missing-root diagnostic was emitted; QA could not tie it to a specific test. |
| T029 | Observe an actual Factory Lead-to-Engineer delegation in an authorized interactive Copilot session at a disposable project root, then run Stage B | **OPEN / partial evidence:** the owner supplied and accepted an F015 US2 checkpoint reporting the native Engineer handoff. The parent inspected the fixture diff and reran its eight unit tests and `git diff --check`, all passing. The focused final suite passed 83 tests; the app/profile suite passed 43. The owner waived the separate automatic-continuation check; it remains unverified. QA's final assessment is PARTIAL because raw assignment/authentication telemetry is unavailable and complete live root-guide integration remains unverified. Code Review passed for the staged diff snapshot. |

**Final integration is incomplete.** T027 and T028 passed, and the non-auto checks listed in the root [quickstart.md](../../quickstart.md) have recorded results. The owner-provided checkpoint reports native delegation; the parent verified the resulting fixture diff and checks but did not observe the raw task assignment/result or authenticate the VS Code session. The automatic-continuation check was waived and not run. QA's final verdict is PARTIAL, so T029 remains open and unchecked in [tasks.md](../../tasks.md).

### Fixture issue references (IDs only)

- `repo-with-registry`: KI-002, KI-003
- `repo-without-registry`: KI-001, KI-002

These are synthetic test-fixture identifiers. The full records remain in their disposable project registries.

## QA, review, and outstanding work

- **QA:** **PASS** for T026 after the final artifact-reference recheck. Earlier PARTIAL/FAIL handoffs and their corrections are documented in [qa.md](qa.md).
- **Code Review:** PASS for T021-T025 implementation content and the focused T024 correction. Review limitations and three Low non-blocking test-precision observations are documented in [review.md](review.md).
- **Final PR-scope Code Review:** PASS for the staged diff snapshot; coverage limitations and the distinction from T029 live verification are recorded in [review.md](review.md).
- **T020:** Remains open; the owner accepted US4 with the separate automatic-continuation scenario unverified.
- **T027-T028:** Complete and passing.
- **T029 / Stage B:** Open / partial; owner-reported handoff evidence and the automatic-continuation waiver are documented. Direct native-session telemetry is unavailable, and the root guide is not fully verified.
- **Test app:** Not run or changed during US5 Stage A. A disposable copy was used later for the F012 T029 replay; the repository-local app was not changed by that replay.
- **Requested Engineer/QA/Reviewer overrides:** `gpt-6.2-sol`, `gpt-6.1-terra`, and `claude-sonnet-5.5`. Actual runtime model telemetry is unknown; Factory Lead telemetry is also unknown.

## Changed paths for this story

- `.github/agents/factory-lead.agent.md`
- `.github/agents/qa-engineer.agent.md`
- `.github/agents/code-reviewer.agent.md`
- `src/specfactory/assets/.github/agents/factory-lead.agent.md`
- `src/specfactory/assets/.github/agents/qa-engineer.agent.md`
- `src/specfactory/assets/.github/agents/code-reviewer.agent.md`
- `tests/unit/test_story_delivery_profiles.py` (untracked at the starting worktree)
- `specs/012-incremental-story-delivery/tasks.md`
- `specs/012-incremental-story-delivery/stories/us-005/qa.md`
- `specs/012-incremental-story-delivery/stories/us-005/review.md`
- `specs/012-incremental-story-delivery/stories/us-005/summary.md`
- Ignored disposable fixture files under `.test-workspaces/f012-us5-known-issues/`
