# Implementation Plan: Risk-Based Testing and Verification Levels

**Branch**: `027-verification-levels`, created locally from `main` when implementation starts (no push) | **Date**: 2026-12-23 | **Spec**: [spec.md](spec.md)
**Status**: Approved by the owner on 2026-12-24 with D1 option A, D2 (US-001 High, US-002 Medium) and D3 (live Claude Code runs of the order of Feature 026's, about USD 1.65). Specification approved 2026-12-23.
**Basis**: Architect's technical approach (2026-12-23, read-only) reconciled by Factory Lead. The source, generation and copy structure is the one documented in the [Feature 026 plan](../026-factory-efficiency/plan.md) and is not repeated here.

## Summary

The work is a small set of wording replacements in existing instruction assets, plus one optional field and a few report lines in the existing analytics script. There are no new agents, gates, documents, stores or frameworks.

- **Shared policy.** The three verification levels are defined once, in one new bullet. The existing "Verify in stages" bullet keeps its structure, and its story-completion clause is replaced so that it points at story verification instead of "the broader verification the project and story require".
- **Role files.** Lead, Engineer, QA and Code Reviewer get short role-specific sentences that refer to the policy's levels. The 026 sentences that read as "every suite" are replaced, not added to.
- **Handoff skill.** Assignments state the level and scope; results state the level, the code state and the reason for any expensive broad run.
- **Analytics.** `factory_events.py run` accepts an optional `--reason`. The report and the multi-story summary show focused and broad runs, full-application E2E runs, check time by role, and the reason for each broad run.

## UX Applicability

**Decision: not applicable.** The outputs are agent instructions and a Markdown report; no screen or user workflow changes. No UX design or UX review is created.

## Risk Tier

- **US-001: High.** It changes verification rules (constitution VII.3; IV.2 applies the higher tier when uncertain). The high tier adds explicit failure-case review and regression tests, listed under US-001 below. Pilot validation alone is not sufficient.
- **US-002: Medium.** Recorder and report logic, as for 026 US-004. Its one instruction sentence concerns metadata only and leaves "does not change which checks are required" in place.

Owner authorisation for the high tier is part of plan approval.

## Lead Decisions (within the approved spec)

1. **Definitions live once, in the shared policy.** Role files carry only role sentences. "No cap" and "project rules prevail" stay only in the existing staged-verification bullet, so nothing is stated twice.
2. **Feature-completion record.** Engineer's handoff carries the commands and outcomes. Lead writes the authoritative statement in the final story's existing `summary.md`: either "Feature-completion verification: ran", with commands, outcomes and code state, or "not run; feature not complete". QA's `qa.md` says whether QA relied on that evidence or re-ran it. No new document.
3. **Final story.** Lead names the level in the assignment, because Engineer cannot know which story is last. The rule covers "whichever story is last delivered", including single-story features and features that end early.
4. **Wording constraint.** An existing test rejects any sentence that combines "full suite" with a frequency limit. Feature-completion verification is therefore described as "the application's broader regression suites" and never as a full suite run "once".
5. **Meaning of "broad" in the report.** See owner decision D1.
6. **Story order.** US-001, then US-002. US-002 is this feature's own final story and carries its feature-completion verification.
7. **Representative installed check** runs in US-001, because SC-002, SC-003 and SC-005 concern US-001 and it is the high-tier story.

## Changes by Story

### US-001: Verification levels (FR-001 to FR-014, FR-019 to FR-021)

- **Shared policy** (`factory-source/shared/factory-policy.md`, regenerated for both providers and copied to the root copies):
  - In "Verify in stages", replace the story-completion clause with "run story verification once when the coherent story is complete, against the delivered tree". The remediation, currency, no-cap and project-rules clauses are unchanged.
  - Add one bullet defining the levels:
    - the three levels, with story verification as the default, and the levels as defaults that risk, project rules and security obligations override;
    - what story verification contains, with evidence for every approved criterion and coverage of affected dependencies and plausible regressions;
    - the full application E2E suite and other expensive whole-application suites are not a story default; inexpensive whole-project checks are acceptable;
    - feature-completion verification on the final story's delivered tree, inside its readiness, with no extra approval;
    - release verification follows the application's release policy and risk and is never reduced;
    - the risk list from FR-007, with the agent stating which risk applied;
    - a failing required check is never deferred to a later level, and every story meets its own criteria.
- **Engineer, four copies:**
  - Replace the same story-completion clause.
  - Replace "Follow the verification scope stated in the assignment … leave the broader verification to the final part" with following the verification level and scope stated in the assignment, intermediate parts getting focused checks.
  - Add: on the final story, run feature-completion verification on the delivered tree and report commands and outcomes.
  - Add: prefer the application's existing targeted commands and runner filters, report the commands used, and report an overly broad default command to Lead.
  - Replace the handoff sentence: state which checks ran, at which level, on what code state, and why an expensive broad run was or was not made.
  - The failure-investigation, flakiness and one-at-a-time sentences are untouched.
- **Lead, four copies** (the root Copilot copy differs intentionally and is edited by hand, never copied):
  - Replace the block from "State the verification scope in each Engineer assignment" to "Do not request every suite by default" with: choose the level; state it and the expected scope in Engineer and QA assignments; intermediate parts get focused checks; preserve valid evidence; order no duplicate broad run without a reason; broaden and name the risk when the policy's risks apply; ask the owner nothing for routine test selection.
  - Story-records paragraph: add the feature-completion statement (Lead Decision 2).
  - Readiness sentence: on the final story, a failed or missing feature-completion verification means not ready.
  - Add one sentence on release verification, including what Lead does when the application has no stated release policy.
- **QA, four copies:** keep the 026 "For broad suites…" sentence and extend it: add focused checks where coverage is missing; expand when risk or a suspicious result justifies it; a re-check after remediation covers the corrected defect, the affected regression paths and the actual change, not the whole pass.
- **Code Reviewer, four copies:** add two sentences: assess the verification evidence and untested behaviour and name any additional check that would add meaningful confidence; after remediation, review the focused diff. Tools and permissions are unchanged.
- **`factory-handoff` skill** (source, regenerated and copied): one sentence in the assignment paragraph and one in the result paragraph.
- **Tests** (`tests/unit/test_story_delivery_profiles.py`):
  - Update the 026 phrase assertions for the replaced sentences, and assert that the removed sentences are absent. This is an intended behaviour change; every replacement assertion is equal or stronger, and all other 026 assertions stay.
  - Add level tests across the policy copies, all four copies of each role, and the handoff skill.
  - High-tier failure cases:
    1. a project rule requiring a full suite prevails;
    2. a risky story broadens, with the risk named;
    3. a failing required check is never deferred;
    4. feature-completion verification cannot be silently omitted (both branches of the `summary.md` statement, and the not-ready clause);
    5. no cap: the existing cap test is extended to the Code Reviewer copies and the handoff skill, and to "once per feature";
    6. every story meets its own criteria, and no phrase moves testing to the end of a feature.
  - A small fixture of six representative assignments (ordinary, risky, final, small remediation, release preparation, project full-suite rule), each mapped to the rule phrases that must exist.

### US-002: Analytics (FR-015 to FR-018)

- **`scripts/factory_events.py`** (copied byte-identically to the packaged copy):
  - `run` accepts an optional `--reason`. The text is clipped and redacted like existing summaries, stored on the check event only when given, never validated against a list, and has no effect on exit status. A reason given with no value does not fail the run.
  - Report section D gains: one line with focused, broad and other runs and their time, plus full-application E2E runs; a by-role table; a "Broad runs" table with the reason or "no reason recorded"; and a "Failed checks and what followed" list.
  - The multi-story `summary` gains focused, broad and full-application E2E measures, shown as unknown when the records cannot support them.
  - Definitions reuse what the script already derives: focused is derived scope `targeted`; full-application E2E is an E2E run with derived scope `whole-suite`; broad is defined in D1; everything else is counted as "other" so the totals reconcile.
  - Limits are disclosed in the report: scope is derived from the command text; E2E detection is by declared class or command wording; runs made outside the runner are invisible; a reason is free text and unverified.
- **Engineer and QA, eight copies:** one sentence after the runner sentence: give `--reason` with a few words for an expensive whole-application run during story work; it is metadata, never an approval request.
- **README:** mention the optional reason where the runner is described.
- **Tests** (`tests/unit/test_factory_events.py`): reason stored, clipped and redacted; no reason gives no field; exit status unchanged; a new neutral fixture with targeted runs, broad E2E runs with and without a reason, a fast whole-suite unit run, a failed broad run followed by targeted runs, and both Engineer and QA roles, with exact expected values; existing and old-format records still generate and show "no reason recorded"; the summary shows the new measures.
- **Compatibility (from the code):** older records have no reason and read as "no reason recorded". An older script given `--reason` ignores it, so a mismatch between instructions and script loses nothing.

## Owner Decisions at Plan Approval

- **D1: What the report counts as a "broad run".** The spec calls it "a whole-suite run of an expensive test suite". The script already has an "expensive" test: an expensive class (component, integration, E2E, full-suite, build) or a duration of at least 60 seconds.
  - **A (recommended):** a derived whole-suite test run that meets that existing test. A 20-second whole unit suite, typecheck and lint are then not listed as broad and are not marked "no reason recorded". The 60 seconds is an existing reporting constant; the instructions still carry no numeric threshold.
  - **Implementation note (2026-12-24, option A approved):** the script's existing `expensive` expression also has a "derived whole-suite" clause, which would make every whole-suite run broad (option B). Option A therefore applies only the class and duration clauses. A fast run declared `full-suite` is still listed as broad, because that class is in the expensive list; this is disclosed as a report limitation. `run --reason` with no value must keep the class and role (an optional-value argument, as `--interrupted` has).
  - **B:** every derived whole-suite test run is broad. Simpler, but fast whole-suite runs would be flagged for a missing reason, which works against the "inexpensive whole-project checks are acceptable" rule.
- **D2: Risk tier.** US-001 High, US-002 Medium. Approving the plan approves this.
- **D3: Live Claude Code runs.** The representative assignment checks (SC-002, SC-003) need a few non-interactive Claude Code runs in a disposable copy of `test-app/`. The equivalent runs in Feature 026 cost about USD 1.65 in total. Approving the plan authorises runs of that order. Without them, SC-002 and SC-003 would be verified by text and tests only and reported as limited.

## Verification

- **Baseline:** before any change, run `python -m unittest discover -s tests -t .` once, alone, and record the counts. Known environmental failures (CRLF comparisons, the space in the repository path, and the relocation test under load) are compared with the baseline, not counted as introduced.
- **US-001:**
  - focused: `python scripts/generate_provider_assets.py`, then `python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_agent_profiles`;
  - the full suite once at story completion, with the reason recorded: a verification-rules change in assets that many test modules assert on;
  - the representative installed check: install v0.7.0 into a disposable copy of `test-app/` for both providers, hash the constitution and user settings, refresh to the new build, compare the hashes (SC-005), then run the representative assignments in Claude Code (SC-002, SC-003).
- **US-002:**
  - focused: `python -m unittest tests.unit.test_factory_events tests.unit.test_public_package tests.unit.test_story_delivery_profiles`;
  - regenerated reports for the fixtures in a scratch directory (SC-004);
  - **feature-completion verification for this feature:** the full suite once on the delivered tree, compared with the baseline, recorded in `stories/us-002/summary.md`.
- **Remediation:** affected tests only, unless the correction or its risk justifies more.
- **QA and Code Review:** each story gets both, in parallel, once its implementation is coherent. No UX review (not applicable).
- **Copilot:** asset presence and consistency are tested; runtime behaviour is reported as unverified unless a runtime is available.
- **SC-006:** post-release comparison over the next three to five application stories. Not an acceptance gate.

## Constitution Check

- **I to III:** satisfied. The feature works through the existing Spec Kit artifacts, specialist delegation and approval gates, and adds no tracker or agent.
- **II.5:** no push, release or deployment. Paid live runs are authorised only through D3.
- **IV.2:** the tiers above apply, with failure-case review for US-001.
- **IV.5 and IV.6:** no check is removed and no suite is capped. The 026 assertions that change are replaced by equal or stronger ones, and the change is disclosed here.
- **VII.3:** verification rules change under owner approval of this plan.
- **Constitutions:** none is changed, in this repository or in applications; SC-005 checks the application side.

## Risks

- **Under-verification.** An agent could read "story level" as permission to skip a suite the story needs. Mitigated by the risk list, project rules prevailing, never deferring a failing required check, and the mandatory feature-completion statement.
- **Feature-completion pass missed** when the final story is misjudged or a feature stops early. Mitigated by the "whichever story is last delivered" rule and the explicit "not run; feature not complete" branch.
- **Defects found later.** A regression in unrelated functionality may now surface at feature completion instead of in the story that caused it. This is the intended trade-off; SC-006 watches escaped defects.
- **Copies drifting,** especially the root Copilot Lead file. Mitigated by phrase tests across all four copies and by diff review.
- **Prompt length.** The Copilot Lead file is already about 36,000 characters (40,000 for the root copy). No test limits it; replacing sentences rather than appending keeps the growth small, and the net change is reported at the checkpoint.
- **Report output changes.** Section D and the summary table gain rows and columns. Existing values are unchanged.
- **Evidence limits.** Agent compliance is probabilistic, and each live scenario is run once.

## Project Structure

```text
specs/027-verification-levels/
├── spec.md, plan.md, tasks.md (after plan approval), checklists/requirements.md
└── stories/us-001, us-002/ quickstart.md (drafted with Architect before implementation),
    qa.md, review.md, summary.md, execution-report.md (during delivery)
```
