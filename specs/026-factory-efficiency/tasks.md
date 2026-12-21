# Tasks: Factory Efficiency Optimisation and Retrospective Intelligence

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

Each story ends at its own owner-acceptance checkpoint. Mark a task complete only after its result has been inspected. Asset edits apply to every copy named in the plan: packaged and root, for both Claude and Copilot. The root Copilot Lead file is edited by hand. After any edit to shared sources, run `python scripts/generate_provider_assets.py`.

## US-001 - Risk-based verification during Engineering (High)

- [X] T001 Record the worktree state and the full-suite baseline (`python -m unittest discover -s tests -t .`) in `stories/us-001/summary.md`.
- [X] T002 Make the FR-006 change in the shared policy (`factory-source/shared/factory-policy.md`):
  - add the staged-verification bullet;
  - state that full suites are not capped and required checks are not removed;
  - state that project and constitution rules prevail.

  Then regenerate the provider assets and sync the root copies.
- [X] T003 Make the FR-001 to FR-003 changes in all four Engineer copies:
  - replace "Run relevant local checks continuously" with the staged approach;
  - add: investigate a failure before rerunning it;
  - add: run expensive suites sequentially by default;
  - extend the handoff to state which checks ran, on what code state, and why.
- [X] T004 Make the FR-004 change in both providers' Lead profiles, root and packaged: Engineer assignments state the verification scope, intermediate parts are treated as intermediate, and Lead does not request every suite by default.
- [X] T005 Make the FR-005 change in both providers' QA profiles, root and packaged: for broad suites, rely on current Engineer evidence for the same tree, and verify the acceptance scenarios independently.
- [X] T006 Add phrase and consistency tests:
  - the staged approach is present in all copies;
  - "continuously" and "all suites" are absent as defaults;
  - there is no full-suite cap;
  - project rules prevail.

  Cover the high-tier failure cases in the wording tests: a blocking defect still remediated, a project full-suite rule, and a high-risk remediation.
- [X] T007 Run the full suite once and compare it with the baseline.
- [X] T008 Run QA and Code Review in parallel. Correct the blocking findings, then record `qa.md`, `review.md`, `summary.md` and the execution report.

## US-002 - First-pass quality, triage and UX verification (High)

- [X] T009 Make the FR-007 change in all four Engineer copies: proportionate interaction checks before the first handoff, with each expectation reported as exercised or not.
- [X] T010 Make the FR-008 and FR-013 changes:
  - `factory-ux-design` gets the "Acceptance-critical interaction expectations" result;
  - `factory-ux-review` gets the severity-to-blocking mapping and targeted re-review;
  - stay within the skill character limits.
- [X] T011 Make the FR-009 change in the QA and Code Reviewer profiles: label findings blocking or non-blocking. On Copilot, use the existing "acceptance impact" field and align the "Flag introduced regressions" sentence.
- [X] T012 Make the FR-010 to FR-012, FR-014 and FR-016 changes in both Lead profiles:
  - triage by severity and origin;
  - one consolidated remediation and a stopping rule;
  - deferred findings go in `summary.md`, and the Copilot known-issues routing is narrowed;
  - the browser-tools preflight, with a single disclosed LIMITED dispatch;
  - pass the interaction expectations to Engineer.
- [X] T013 Add the FR-015 `browser-tools` check to `scripts/check_factory_readiness.py` (root and packaged), with tests: absent, present, wrongly named, malformed, JSONC, disabled, `env` secret not printed, verdict unchanged, no writes. Update the README "Browser Tools" section.
- [X] T014 Add the triage fixture `tests/fixtures/triage_findings.md` and phrase tests, covering the high-tier failure cases (PASS WITH FINDINGS with a substantive defect, a finding with no severity).
- [X] T015 Run the full suite once and compare it with the baseline.
- [X] T016 Run the representative installed check: a disposable `test-app/` copy (v0.6.0 install, then refresh), hash comparison (SC-007), and Claude Code representative assignments for SC-002 to SC-004, covering US-001 and US-002.
- [X] T017 Run QA and Code Review, correct the blocking findings, and record the checkpoint.

## US-003 - Multi-story Factory Retro (Low)

- [x] T018 Rewrite `factory-source/shared/skills/factory-retro/SKILL.md` for FR-017 to FR-021. Regenerate and sync the copies.
- [x] T019 Update `tests/unit/test_factory_retro_skill.py`.
- [x] T020 Run the retro on the three Lyniq records, which are read-only. Verify that the Lyniq status and hashes are unchanged, and check the findings against SC-005.
- [x] T021 Run QA and Code Review, correct the blocking findings, and record the checkpoint.

## US-004 - Analytics accuracy (Medium)

- [x] T022 Add the neutralised fixtures (D1 Option B) and the planted fixtures under `tests/fixtures/analytics/`.
- [x] T023 Make the FR-022 change: `record return --interrupted`. Document it in both Lead recording paragraphs.
- [x] T024 Make the FR-023 change: duration labels, the long-interval flag, and the overlapping check-runs row.
- [x] T025 Make the FR-024 change: `check_scope`, the derived-scope column, disagreement disclosure, the rerun key by command, and full-suites-per-pass counted on derived scope.
- [x] T026 Make the FR-025 to FR-027 changes: missing-telemetry disclosure, the cycles-versus-dispatches explanation, the purpose-conflict flag, unknown event types counted, and the new summary measures.
- [x] T027 Copy the script to the packaged location, add the tests for SC-006, and run the full suite once.
- [x] T028 Run QA and Code Review, correct the blocking findings, and record the checkpoint.
