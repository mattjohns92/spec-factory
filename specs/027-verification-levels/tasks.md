# Tasks: Risk-Based Testing and Verification Levels

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

Each story ends at its own owner-acceptance checkpoint. Mark a task complete only after its result has been inspected. Asset edits apply to every copy named in the plan: packaged and root, for both Claude and Copilot. The root Copilot Lead file is edited by hand, never copied. After any edit to shared sources, run `python scripts/generate_provider_assets.py`. Sentences are replaced, not appended, wherever the plan says so.

## US-001 - Three verification levels in the distributed Factory (High)

- [X] T001 [US1] Record the worktree state and the full-suite baseline (`python -m unittest discover -s tests -t .`, run once, alone) in `specs/027-verification-levels/stories/us-001/summary.md`.
- [x] T002 [US1] Make the FR-001 to FR-008 and FR-014 changes in the shared policy (`factory-source/shared/factory-policy.md`):
  - in "Verify in stages", replace the story-completion clause with "run story verification once when the coherent story is complete, against the delivered tree"; leave the remediation, currency, no-cap and project-rules clauses unchanged;
  - add one bullet defining the three levels, as itemised in the plan.

  Then regenerate the provider assets and sync the root copies.
- [x] T003 [US1] Make the FR-009 and FR-013 changes in all four Engineer copies:
  - replace the story-completion clause;
  - replace the "leave the broader verification to the final part" sentence with following the level and scope stated in the assignment;
  - add feature-completion verification on the final story;
  - add the test-selection guidance (existing targeted commands and runner filters, commands reported, overly broad default reported to Lead);
  - replace the handoff sentence (checks, level, code state, reason for any expensive broad run or its absence).

  Leave the failure-investigation, flakiness and one-at-a-time sentences untouched.
- [x] T004 [US1] Make the FR-004, FR-005, FR-006 and FR-012 changes in all four Lead copies:
  - replace the block from "State the verification scope in each Engineer assignment" to "Do not request every suite by default";
  - add the feature-completion statement to the story-records paragraph (`summary.md`, both branches);
  - readiness: on the final story, a failed or missing feature-completion verification is not ready;
  - add one sentence on release verification, including the no-stated-policy case.
- [x] T005 [P] [US1] Make the FR-010 change in all four QA copies: keep and extend the "For broad suites" sentence (focused checks for missing coverage, expansion on risk or a suspicious result, re-check scope after remediation).
- [x] T006 [P] [US1] Make the FR-011 change in all four Code Reviewer copies: two sentences, with tools and permissions unchanged.
- [x] T007 [P] [US1] Make the handoff-skill change in `factory-source/shared/skills/factory-handoff/SKILL.md`: one sentence in the assignment paragraph and one in the result paragraph. Regenerate and sync the copies.
- [x] T008 [US1] Update `tests/unit/test_story_delivery_profiles.py`:
  - replace the 026 phrase assertions for the replaced sentences with equal or stronger ones, and assert the removed sentences are absent;
  - add level tests across the policy copies, all four copies of each role, and the handoff skill;
  - add the six high-tier failure cases from the plan;
  - add the fixture of six representative assignments, each mapped to the rule phrases that must exist.
- [x] T009 [US1] Run the focused checks from the plan, then the full suite once on the delivered tree, and compare it with the baseline.
- [X] T010 [US1] Run the representative installed check in a disposable copy of `test-app/`: v0.7.0 install for both providers, hashes of the constitution and user settings, refresh to the new build, hash comparison (SC-005), then the Claude Code representative assignments (SC-002, SC-003) within the D3 cost authorisation.
- [X] T011 [US1] Run QA and Code Review in parallel. Correct the blocking findings, then record `qa.md`, `review.md`, `summary.md` and the execution report under `specs/027-verification-levels/stories/us-001/`.

## US-002 - Analytics show focused and broad runs and why (Medium)

- [x] T012 [US2] Add the neutral fixture under `tests/fixtures/analytics/`: targeted runs, broad E2E runs with and without a reason, a fast whole-suite unit run, a failed broad run followed by targeted runs, and both Engineer and QA roles.
- [x] T013 [US2] Make the FR-015 change in `scripts/factory_events.py`: `run` accepts an optional `--reason`, clipped and redacted like existing summaries, stored only when given, never validated against a list, with no effect on exit status.
- [x] T014 [US2] Make the FR-016 change in `scripts/factory_events.py` report section D, using D1 option A for "broad": the focused, broad and other line with full-application E2E runs; the by-role table; the "Broad runs" table with the reason or "no reason recorded"; the "Failed checks and what followed" list; and the disclosed limits.
- [x] T015 [US2] Make the FR-017 and FR-018 changes in `scripts/factory_events.py`: the multi-story `summary` gains the focused, broad and full-application E2E measures, shown as unknown when the records cannot support them; older records still generate.
- [x] T016 [P] [US2] Add the `--reason` sentence after the runner sentence in all eight Engineer and QA copies, and mention the optional reason in `README.md` where the runner is described.
- [x] T017 [US2] Copy the script byte-identically to the packaged location and add the tests in `tests/unit/test_factory_events.py` for SC-004.
- [X] T018 [US2] Run the focused checks, regenerate the fixture reports in a scratch directory (SC-004), then run feature-completion verification for this feature: the full suite once on the delivered tree, compared with the baseline, recorded in `specs/027-verification-levels/stories/us-002/summary.md`.
- [X] T019 [US2] Run QA and Code Review in parallel, correct the blocking findings, and record the checkpoint.

## Order

US-001 is delivered and accepted before US-002 starts. Within US-001, T002 comes first; T003 to T007 touch different files and may be done in any order; T008 follows them. Within US-002, T013 to T015 edit one file and are sequential.
