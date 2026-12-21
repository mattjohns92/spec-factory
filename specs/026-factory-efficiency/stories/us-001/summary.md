# US-001 Summary: Risk-based verification during Engineering

**Status**: Accepted by the owner on 2026-12-22, with the limitations listed below.
**Risk tier**: High (owner-approved 2026-12-22).
**Execution report**: [execution-report.md](execution-report.md)
**Records**: [qa.md](qa.md), [review.md](review.md), [quickstart.md](quickstart.md)

## Baseline (T001)

- Worktree: clean at `c5ca812`, except for the new `specs/026-factory-efficiency/`.
- Command: `python -m unittest discover -s tests -t .`
- Result: exit 1. 881 tests ran in 771 s, with 2 failures, 1 error and 7 skipped.
- All three problems are known environmental issues:
  - 2 FAIL in `test_provider_asset_generation`: CRLF in the working-tree checkout against the LF output of the generator.
  - 1 ERROR in `test_public_distribution` `setUpModule`: the space in the repository path.

## What changed

The wording below appears in both providers and in both the root and packaged copies.

- **Shared policy** (`factory-source/shared/factory-policy.md`, regenerated into 4 outputs). It now sets out staged verification:
  - focused checks while implementing;
  - broader required verification once, when the coherent story is complete, against the delivered tree;
  - affected and regression checks during remediation, with broader suites only when the change, an earlier failure or the risk justifies them, for example security, data-integrity or destructive-action changes;
  - at readiness, every required result is no older than the last code change it covers;
  - no cap on full-suite runs, and no removal of required checks;
  - stronger constitution or project rules prevail.
- **Engineer, 4 copies:**
  - "Run relevant local checks continuously while developing" is removed and replaced by the staged approach.
  - Engineer follows the verification scope in its assignment. An intermediate part is not story completion.
  - Engineer investigates or narrows a failing check before rerunning it; one deliberate flakiness rerun is allowed.
  - Expensive suites run one at a time unless the project allows parallel runs.
  - The handoff states which checks ran, on what code state, and why.
- **Lead, 4 copies:**
  - Every Engineer assignment states its verification scope. Lead does not request every suite by default.
  - On Claude, "after corrections" now allows broader repetition only when the change or its risk justifies it.
- **QA, 4 copies:** QA may rely on current Engineer evidence for broad suites on the same tree. It always verifies the acceptance scenarios itself.
- **Tests:** `StagedVerificationProfileTests` in `tests/unit/test_story_delivery_profiles.py`, 8 tests.

### Changed paths

- `factory-source/shared/factory-policy.md`
- `.claude/rules/software-factory.md`
- `.github/instructions/software-factory.instructions.md`
- `.claude/agents/{engineer,factory-lead,qa-engineer}.md`
- `.github/agents/{engineer,factory-lead,qa-engineer}.agent.md`
- the same 8 files under `src/specfactory/assets/`
- `tests/unit/test_story_delivery_profiles.py`

Nothing is committed.

## Verification

| Check | Command | Result |
| --- | --- | --- |
| Full suite (Engineer, initial) | `factory_events.py run --class full-suite -- python -m unittest discover -s tests -t .` | Exit 1. 888 tests, 0 failures, 1 environmental error, 7 skipped. |
| Focused, QA | story_delivery_profiles, provider_asset_generation, public_package | Exit 0. 89/89. |
| Affected, Engineer, round 1 | the above plus agent_profiles and ux_engineering | Exit 0. 167/167. |
| **Full suite (Lead, after round 1; current tree)** | same as the first row | **Exit 1. 889 tests in 683 s, 0 failures, 1 error (`test_public_distribution`, space in path), 7 skipped. No new failure against the baseline.** |

- **QA**: PASS for the static scope (see `qa.md`).
- **Code Review**: PASS WITH FINDINGS. The blocking item was fixed and re-reviewed (see `review.md`).
- **UX**: not applicable (recorded in the plan).

## Remediation

One cycle (`unmet-criterion`):
- N2, which Lead classified as blocking although the reviewer labelled it non-blocking;
- small items in the same files: N1, N3, N4 and N5.

The re-review found that the full-suite evidence was stale. Lead reran the suite, with no code change.

## Deferred or optional findings, not addressed

- **N6 / QA F2** (pre-existing, environmental): the CRLF fragility in `test_provider_asset_generation`. The 2 baseline failures no longer occur only because the regenerated files are LF in the working tree. **They are not fixed**, and they may reappear after a fresh checkout with autocrlf.
- **R2-F2** (optional): the cap-detection regex only checks sentences that mention "full suite".
- **R2-F3** (cosmetic): two over-long lines in the Claude Engineer and Lead copies.

## Limitations

- **Live agent behaviour is unverified.** Quickstart steps 3 to 9 were not performed: the representative assignments in an installed `test-app/` copy. They are planned for T016 in US-002, which covers US-001 and US-002 together. Only the wording and its consistency are verified.
- **No Copilot runtime was exercised.**
- **Execution analytics.** These were recorded. The report's timestamps are UTC.
