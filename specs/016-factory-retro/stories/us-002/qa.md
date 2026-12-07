# Independent QA: US-002 - Portable retrospective handoff

**Verdict: PARTIAL** - The instruction-level implementation and focused structural checks pass, but the only permitted genuine rich report fails the recipient-portability check, and it predates the US-002 instruction change. No current-skill live report was generated, so current runtime behavior remains unverified. **US-002 is not ready for acceptance on this evidence.**

## Scope and evidence

- Reviewed the approved US-002 criteria in `specs/016-factory-retro/spec.md` (FR-006 through FR-013), `plan.md`, `data-model.md`, and the US-002 `quickstart.md`; checked T007/T008 scope and completion in `tasks.md`.
- Inspected both authorized implementation paths: `.github/skills/factory-retro/SKILL.md` and `src/specfactory/assets/.github/skills/factory-retro/SKILL.md`; inspected `tests/unit/test_factory_retro_skill.py`.
- The US-002 report recipient exercise was performed first with only `specs/018-numbered-task-display/retrospective.md`. During that blind read, no links were opened and no source, session, or supplemental artifact was consulted. The report is stated to predate US-002; it was neither rewritten nor treated as output from the updated skill.
- No `/factory-retro` invocation was made, and no assets were installed or copied into `test-app/`, as prohibited. No private session files were inspected.
- Baseline is limited: the worktree has numerous pre-existing/untracked paths, and no clean before-state snapshot for all those paths was available. The Feature 018 retrospective's pre-US-002 timing is supplied by the task context; no independent history reconstruction was performed. Do not attribute its omissions to the current implementation.

## T009 recipient exercise - report-only blind read

**Action:** Read only `specs/018-numbered-task-display/retrospective.md`, without following its Markdown links or consulting source/session material.

**Expected:** A recipient can explain each finding's observed behavior, inline evidence/provenance or a clear evidence limitation, impact, cause hypothesis or unknown, recommendation/investigation, priority, confidence, and verification; also identify scope, limitations, supported positives, and the non-authorization handoff.

**Observed:** The report identifies `spec-factory` and Feature 018, describes a reviewed scope, summarizes two workflow observations, includes positive-observation bullets, and says limitations include unavailable/unrun checks and unavailable telemetry. It does not provide finding-level inline evidence: finding 1 refers to the plan and story summary, and finding 2 refers to the review record, without embedding the contents or explaining why they could not be embedded. Since links were not followed, I could only restate the report's claims, not explain or trace the underlying events. A source reference alone does not meet the criterion.

- **Finding 1 as described by the report:** A stale plan-status discrepancy is alleged, but no relevant plan/summary excerpts or equivalent traceable context are included. The report does not give a clearly labeled potential impact, priority basis, confidence, investigation/improvement recommendation, or verification method. The text says the cause is unknown, but recipient evidence is insufficient to assess the observation independently.
- **Finding 2 as described by the report:** The report says the initial review handoff omitted the raw diff, a follow-up could not access it, and the Lead later supplied it. The review record is only linked, not summarized with evidence/provenance. A possible improvement is suggested, but impact, priority, confidence, and a way to verify a future improvement are not distinguished or provided.
- The numbered list does not establish a contextual priority. The findings do not explicitly classify their scope as application-specific or potential Factory-wide. The report's caveat that positive observations do not establish a broader Factory-wide trend does not resolve finding classification.
- Positive practices are stated, and the report explicitly says it does not change the plan / made no workflow change, but it does not clearly state that recommendations are evidence for Factory Lead evaluation and **not authorization to implement**. The report contains a scope and limitations section and summary, but the described findings are not standalone.

**Result:** The recipient exercise **fails for this report** against US-002's finding portability requirements. This is a stale-sample/report limitation, not evidence that T008 introduced a defect: the artifact predates T008. Because this report is the only permitted rich report and the guide requires a genuine live report, T009 also **requires a new live report generated with the updated skill** before the current implementation's end-to-end report behavior can be accepted. That dependency was not exercised here.

## Implementation and regression checks

### Passed

1. **Focused unit tests**
   - Command: `python -m unittest tests.unit.test_factory_retro_skill`
   - Expected: focused US-002 skill-structure checks pass.
   - Actual: `.............
----------------------------------------------------------------------
Ran 13 tests in 0.003s

OK`; process exit code **0**.
   - Scope: structural/text assertions only; this does not execute the skill or establish live report quality.

2. **Source/bundle byte parity**
   - Command: `python -c "from pathlib import Path; a=Path('.github/skills/factory-retro/SKILL.md').read_bytes(); b=Path('src/specfactory/assets/.github/skills/factory-retro/SKILL.md').read_bytes(); print(f'BYTE_PARITY={a == b}; source_bytes={len(a)}; bundled_bytes={len(b)}'); raise SystemExit(0 if a == b else 1)"`
   - Expected: exact byte equality.
   - Actual: `BYTE_PARITY=True; source_bytes=6114; bundled_bytes=6114`; exit code **0**.

3. **Manual implementation-vs-criteria inspection**
   - Action: Read the current skill text, its identical bundled copy, tests, accepted requirements and guide.
   - Expected: instruction text covers self-contained evidence and provenance, report scope/limitations and handoff, claim-type separation, classification without unsupported generalization, priority/confidence/verification, supported positives, quality/reliability guardrail, and no-authorization language.
   - Actual: those requirements are explicitly directed by the current skill text; the test suite checks corresponding structural phrases and byte parity. No omission in the inspected US-002 instruction text was identified. This is static review only, not behavioral proof.

### Passed with scope limitation

4. **Tracked-diff whitespace check**
   - Command: `git diff --check`
   - Expected: no whitespace errors in files represented in the tracked diff.
   - Actual: no output; exit code **0**.
   - Limitation: this repository state contains many untracked files, including both skill files, tests, and feature artifacts. `git diff --check` does not validate untracked content, so it is not evidence that those files are whitespace-clean.

### Unavailable / not run

- **Updated-skill live invocation and fresh rich report:** Not run; invoking `/factory-retro` was explicitly prohibited. The report required by the guide is therefore unavailable. No runtime behavior claim is made.
- **Baseline comparison of old report vs current skill:** Not possible because the old report predates the US-002 change and no pre-change skill snapshot was inspected. Its failure is not classified as an introduced regression or a current-implementation defect.
- **Full project regression suite, installation/package checks, or test-app checks:** Not run; these are outside this US-002 check or prohibited/not required by the approved story scope. No claim is made about US-003 distribution behavior.

## Finding

**QA-1 - Current rich sample is not a portable US-002 handoff; current runtime report evidence is outstanding.**

- **Origin/relationship:** Stale sample-report limitation; the sample predates US-002. No evidence links this shortcoming to the T007/T008 change. Not classified as an introduced regression or an implementation defect.
- **Observed behavior:** In a blind read, report claims could be repeated but underlying evidence and several required per-finding decision fields could not be explained from the report alone.
- **Evidence/provenance:** Directly observed in `specs/018-numbered-task-display/retrospective.md` during the report-only read; it links to supporting records instead of embedding finding evidence/context. The finding descriptions above summarize the observed report, not the linked records.
- **Impact:** The cross-repository recipient cannot independently investigate or assess the findings from this report alone; US-002 portability is not demonstrated.
- **Cause:** Unknown for the stale report; it predates the change under QA and was not regenerated.
- **Recommendation/investigation:** Obtain the official manual exercise with a genuine rich report produced by the updated skill, then repeat the same blind-read check. This is a verification dependency, not authorization to modify implementation or source artifacts.
- **Priority/confidence:** Blocks demonstrated US-002 acceptance; high confidence about the sample's missing inline content/fields because the exercise used the report alone. No conclusion about current skill runtime output.
- **Verification:** Recipient without source/session access can explain each finding from inline evidence or state its explicit limitation, and can identify all required fields and the no-authorization handoff in a fresh report.

## Worktree state observed

Command: `git status --short --untracked-files=all` (snapshot before creating this QA artifact). This is a worktree inventory, **not** a claim that every path was changed by US-002. The pre-existing/untracked state and lack of a complete baseline prevent origin attribution for these paths.

```text
M .factory/model-preferences.json
M test-app/README.md
M test-app/app.py
M tests/unit/test_test_app.py
?? .github/skills/factory-retro/SKILL.md
?? docs/retrospectives/factory-retro-2026-12-06-2.md
?? docs/retrospectives/factory-retro-2026-12-06.md
?? specs/016-factory-retro/checklists/requirements.md
?? specs/016-factory-retro/data-model.md
?? specs/016-factory-retro/factory-retro-2026-12-06.md
?? specs/016-factory-retro/plan.md
?? specs/016-factory-retro/quickstart.md
?? specs/016-factory-retro/research.md
?? specs/016-factory-retro/spec.md
?? specs/016-factory-retro/stories/us-001/qa.md
?? specs/016-factory-retro/stories/us-001/quickstart.md
?? specs/016-factory-retro/stories/us-001/review.md
?? specs/016-factory-retro/stories/us-001/summary.md
?? specs/016-factory-retro/stories/us-002/quickstart.md
?? specs/016-factory-retro/stories/us-003/quickstart.md
?? specs/016-factory-retro/tasks.md
?? specs/017-uppercase-task-display/checklists/requirements.md
?? specs/017-uppercase-task-display/data-model.md
?? specs/017-uppercase-task-display/plan.md
?? specs/017-uppercase-task-display/quickstart.md
?? specs/017-uppercase-task-display/research.md
?? specs/017-uppercase-task-display/spec.md
?? specs/017-uppercase-task-display/stories/us-001/qa.md
?? specs/017-uppercase-task-display/stories/us-001/quickstart.md
?? specs/017-uppercase-task-display/stories/us-001/review.md
?? specs/017-uppercase-task-display/stories/us-001/summary.md
?? specs/017-uppercase-task-display/tasks.md
?? specs/018-numbered-task-display/checklists/requirements.md
?? specs/018-numbered-task-display/contracts/cli.md
?? specs/018-numbered-task-display/data-model.md
?? specs/018-numbered-task-display/plan.md
?? specs/018-numbered-task-display/quickstart.md
?? specs/018-numbered-task-display/research.md
?? specs/018-numbered-task-display/retrospective.md
?? specs/018-numbered-task-display/spec.md
?? specs/018-numbered-task-display/stories/us-001/qa.md
?? specs/018-numbered-task-display/stories/us-001/quickstart.md
?? specs/018-numbered-task-display/stories/us-001/review.md
?? specs/018-numbered-task-display/stories/us-001/summary.md
?? src/specfactory/assets/.github/skills/factory-retro/SKILL.md
?? tests/unit/test_factory_retro_skill.py
```

The only file created by this QA action is this authorized artifact, `specs/016-factory-retro/stories/us-002/qa.md`. No implementation, tests, spec, plan, guide, or other report was modified. Recommendations remain non-authorizing; owner acceptance was not assessed or claimed.

## Follow-up QA — supplied Feature 016 report (2026-12-07)

**Verdict: PARTIAL.** The report-only recipient portability check passed for its content. Required report provenance remains unverified, so the complete US-002 guide prerequisite is not satisfied and the story is not ready.

### Blind recipient exercise

**Action:** Read `specs/016-factory-retro/retrospective.md` as a Factory Lead without access to the original session or application repository. For the blind exercise, used only the report and approved Feature 016 acceptance artifacts, including the US-002 guide. Did not follow report references or consult the original session, its repository, the skill source, earlier retrospectives, or prior QA/review conclusions.

**Expected:** A recipient can explain and investigate each finding using report content alone, with scope, limitations, inline evidence, observations, impact, cause or uncertainty, recommendations, priority, confidence, verification, positive observations, appropriate project classification, and non-authorization wording.

**Actual:** The recipient could explain all four findings and identify investigation steps using the report alone. The report states the Software Factory repository and Feature 016 as its source/reviewed work; it mentions `test-app/` as a workflow-testing target. Its evidence limits are disclosed, including dependence on checkpoint summaries rather than raw transcripts. The report provides the required finding details, positive observations, application-specific versus potentially Factory-wide labels, and non-authorization handoff. The report-only content check **passes**.

**Provenance limitation:** This QA exercise did not verify whether the report came from a live invocation of the updated skill. The approved US-002 guide requires a genuine rich report from a live invocation in `test-app/`; the supplied report identifies Feature 016 in the Software Factory repository. Therefore the report's content pass does not establish that the guide's prescribed source/session prerequisite was met. This is an evidence limitation, not an implementation defect.

### Follow-up checks

1. **Focused tests**
   - Command: `python -m unittest tests.unit.test_factory_retro_skill`
   - Expected: focused retrospective-skill tests pass.
   - Actual: 13 tests passed; output ended `OK`.
   - Exit status: **0**.
   - Limitation: structural/unit coverage does not invoke the skill or establish live report provenance.

2. **Source/bundled skill parity**
   - Action: compared the source and bundled skill files byte-for-byte.
   - Expected: exact equality.
   - Actual: `source_bytes=6114 bundled_bytes=6114 byte_identical=True`.
   - Exit status: **0**.
   - Limitation: parity does not verify runtime behavior.

**Failed:** None in the checks performed.

**Not performed:** No live invocation or original-session verification was performed by QA. No historical claims in the report were independently corroborated.

### Lead provenance note

The owner supplied this report after being asked to run `/factory-retro` in the completed `test-app/` feature session. The report itself identifies Feature 016 in the Software Factory repository as the reviewed work. The source/session mismatch is observable in the report; the invocation context is not independently established. Keep T009 open until a qualifying report from the guide's `test-app/` scenario is exercised, or the owner explicitly changes that test input.

## Final candidate QA status — Feature 018 `retrospective-2.md` (2026-12-07)

**Candidate QA status: PASS.** This is a focused addendum to the preceding report-only exercise; it does not replace its blind-read evidence or claim owner acceptance.

- **Report prerequisite:** The owner identified this as the correct report after the Lead explicitly requested `/factory-retro` output from the completed `test-app/` feature session. The report's Feature 018 identity, repository-local test-app context, and explanation that it followed an earlier Feature 016 report are consistent with that attestation. The guide requires a genuine rich report but does not require independent telemetry verification. The attestation satisfies the prerequisite for this exercise. Raw session or invocation records were not inspected.
- **Blind content result:** Preserve the previous blind read unchanged: all three findings were explainable and investigable from the report alone; required finding details, limitations, classifications, and non-authorization wording were present.
- **Positive observations:** The report identifies the QA, review, and summary artifacts it inspected and gives concrete summaries of approval gates, QA evidence and limitations, tests-before-implementation, and review progression. The guide requires supported positives, not a separate example excerpt for each. This is sufficient and is not a blocker.
- **Automated checks:** The previous QA run for this candidate reported 13 focused tests passed with exit status 0 and matching source/bundle SHA-256 values. This focused addendum did not rerun those checks.

**Limitations:** No raw session, invocation telemetry, or historical claims were independently verified. No owner acceptance is claimed.
