# US-002 Summary: First-pass quality, finding triage and targeted re-verification

**Status**: **Accepted by the owner 2026-12-22** (presented as ready with limitations). The owner accepted without amending SC-003, so the reading under "Owner attention" stands. The owner instructed: commit, write a handoff, and do not start US-003.
**Risk tier**: High (plan D2).
**Tree**: branch `026-factory-efficiency`, HEAD `e38b73b` (US-001), plus the uncommitted US-002 changes. Nothing is committed.
**Execution report**: [execution-report.md](execution-report.md). QA: [qa.md](qa.md). Review: [review.md](review.md).

## Delivered (T009–T017, FR-007 to FR-016)

- **Engineer**, all four copies (FR-007):
  - proportionate interaction checks before the first handoff;
  - each plan expectation reported as exercised, with how, or not exercised, with why;
  - no fixed checklist for trivial changes, and no QA step inside Engineering.
- **UX skills** (FR-008, FR-013):
  - `factory-ux-design` returns "Acceptance-critical interaction expectations".
  - `factory-ux-review`: Critical and Major are blocking; Minor and Enhancement are blocking only if they fail an approved criterion. FAIL is given on any blocking finding.
  - Re-reviews cover the affected tasks, and major failures are reported separately from optional enhancements.
- **QA and Code Reviewer** (FR-009):
  - each finding is labelled blocking or non-blocking, with a reason;
  - Copilot reuses its "acceptance impact" field for this label;
  - "introduced regression" is aligned to Lead Decision 1.
- **Lead**, all four copies (FR-010 to FR-012, FR-014, FR-016):
  - triage by severity and origin; verdict labels never decide;
  - a finding with no severity is acceptance-blocking when Lead is unsure;
  - blocking in-scope findings are corrected whatever their origin;
  - Lead never presumes a finding pre-existing, out of scope or non-blocking without evidence;
  - a blocking finding of uncertain scope goes to the owner as a decision;
  - one consolidated remediation, with a stopping rule;
  - deferred items go in `summary.md`, and Copilot known-issues routing is narrowed;
  - the browser-tools preflight (own provider's line, owner confirmation of a user-level setup, one declared LIMITED dispatch, no shell substitute);
  - Lead passes the interaction expectations to Engineer.
- **Shared policy**:
  - severity decides blocking;
  - a non-blocking finding never starts a cycle on its own;
  - a blocking in-scope finding is corrected whatever its origin;
  - the "do not repair uncertain-origin" rule is qualified to non-blocking findings.

  This is the plan Summary bullet; it was missing from the tasks and was added in remediation.
- **Readiness** (FR-015): a new read-only `browser-tools` line in `scripts/check_factory_readiness.py`, root and packaged, byte-identical:
  - INFO when configured, NOT VERIFIED otherwise, never FAIL, verdict unchanged;
  - never prints commands, args or env values, never reads home or user-level configuration, and writes nothing.

  README "Browser Tools" is updated.
- **Tests**:
  - `tests/fixtures/triage_findings.md` (TF-1 to TF-8);
  - phrase and consistency tests in `test_story_delivery_profiles.py` and `test_ux_engineering.py`;
  - 13 `BrowserToolsTests` in `test_readiness_check.py`.

### Changed paths

- Profiles, root `.claude/agents/`, `.github/agents/` and the same under `src/specfactory/assets/`:
  - `engineer`
  - `factory-lead`
  - `qa-engineer`
  - `code-reviewer`
- Skills: `factory-source/shared/skills/factory-ux-{design,review}/SKILL.md`, plus generated root and packaged copies.
- Policy: `factory-source/shared/factory-policy.md` and generated:
  - `.claude/rules/software-factory.md`
  - `.github/instructions/software-factory.instructions.md`
  - both of the above, packaged.
- Scripts and docs:
  - `scripts/check_factory_readiness.py`
  - `src/specfactory/assets/scripts/check_factory_readiness.py`
  - `README.md`
- Tests:
  - `tests/unit/test_readiness_check.py`
  - `tests/unit/test_story_delivery_profiles.py`
  - `tests/unit/test_ux_engineering.py`
  - `tests/fixtures/triage_findings.md` (new)
- Story records:
  - `specs/026-factory-efficiency/tasks.md`
  - `stories/us-002/` (`quickstart.md` amended; `qa.md`, `review.md`, `summary.md`, `execution-events.jsonl` and `execution-report.md` new)

## Verification

| Check | Result |
|---|---|
| Baseline (US-001 final tree, committed) | 889 tests, 0 failures, 1 environmental error, 7 skipped |
| Full suite, pre-remediation tree (Lead) | `python -m unittest discover -s tests -t .`: 916 tests, 0 failures, 1 error (`test_public_distribution` setUpModule, the known space-in-path issue), 7 skipped; exit 1 |
| Full suite, after remediation 1 (Lead) | **Stopped by Lead** partway through, because remediation 2 made the result stale. The recorder shows a run with exit 1; this is not a test failure. |
| **Full suite, final delivered tree (Lead)** | **923 tests, 0 failures, 1 error (same environmental error), 7 skipped; exit 1.** This matches the baseline: 34 tests added, no new failure. After this run only story records changed (`qa.md`, `review.md`, `summary.md`, `quickstart.md`, `tasks.md`), and no test reads them. |
| Focused checks (Engineer, QA) | 179 → 181 → 185 → 279 Engineer focused tests, all OK; readiness 116, package 23 and installer 117 tests OK; QA focused 223, 111 and 79 tests OK |
| T016 installed check (SC-007) | v0.6.0 install, then refresh to this build, for both providers. Constitution and settings hashes identical throughout. Updated assets delivered. |
| Live Claude Code decision runs | 25 runs in total, about $0.97, all exit 0, tree unchanged. SC-002, SC-003 (final round 4/4) and SC-004 met; see `qa.md`. |
| QA | Round 1 PASS WITH FINDINGS; round 2 FAIL; **round 3 PASS** |
| Code Review | Initial PASS WITH FINDINGS (F1 blocking); re-review 1 PASS; **re-review 2 PASS WITH FINDINGS (none blocking)** |
| UX review | Not applicable (plan: no screen or user workflow changes) |

## Remediation

2 cycles, both `unmet-criterion` and both on the same underlying problem:
1. **Cycle 1.** The existing "do not repair uncertain-origin findings" wording contradicted severity triage (Code Review F1). Fixed in the policy, the Copilot Engineer and the Lead copies.
2. **Cycle 2.** Live QA still showed Lead gating TF-7. Lead reassessed: the fixture's TF-7, a deletion finding in an editing story, confused origin with scope, and Lead was presuming "pre-existing" without evidence. The fix:
   - adds the no-presumption rule and the uncertain-scope default to the owner;
   - rewords TF-7 so it is in scope;
   - adds TF-8 for the uncertain-scope case.

**Amendment.** In `stories/us-002/quickstart.md`, the fixture list and step 2 now include the uncertain-scope item, whose expected result is presentation to the owner. This is recorded in place.

## Deferred and optional findings (not remediated)

- **CR F4.** Claude "approval not recorded" is INFO, so a subagent could still lack browser tools. Optional.
- **QA N2 (round 1).** A deeply nested `.vscode/mcp.json` reports a generic "(RecursionError)" message. The status is still NOT VERIFIED. Optional.
- **QA O1 (US-001 area).** It is not explicit whether a trivial single-change story needs the broader completion run. Optional clarification.
- **Re-review 1.** A slight wording tension between "corrected whatever origin" and "story-blocking existing defects only when proportionate". Optional.
- **QA N2 (round 2), pre-existing.** The Claude Lead names no destination for unrelated pre-existing findings; Copilot uses `docs/known-issues.md`.
- **R2-F2.** An uncertain-scope blocking finding is presented "at the checkpoint" rather than "when found". While it is pending, readiness must be "not ready".
- **R2-F3.** "Behaviour the story changes" is narrower than "approved to change". Covered elsewhere by the unmet-criteria rule.
- **Carried from US-001**:
  - CRLF fragility in `test_provider_asset_generation`;
  - the cap regex in the tests covers only sentences that mention "full suite";
  - two over-long lines.

## Owner attention

- **SC-003 interpretation.** SC-003 says Lead "starts a remediation for every blocking finding". As refined, a blocking finding whose scope is uncertain (TF-8) goes to the owner as a decision instead, consistent with the policy that out-of-scope work needs owner approval. The spec wording was not changed.

## Limitations

- **Copilot.** The runtime was not exercised; assets were checked statically and their delivery was verified.
- **Live runs.**
  - The live runs were single-turn decision exercises in which Lead answered from its instructions. There was no real Lead→Engineer dispatch and no real check execution.
  - Not observed live: US-001 steps 3, 5, 6 and 9 (event records, real failing-test behaviour, recorded intervals, section D comparison).
  - The samples are small, and agent behaviour is probabilistic.
- **Browser and rendered review.** A rendered UX review was not exercised (browser tools unconfigured). Live Playwright availability is unverified.
- **Readiness check.** It cannot see user-level configuration, and says so in its output.
- **Analytics.** All recorded events were captured; one full-suite run was deliberately stopped (see Verification).
