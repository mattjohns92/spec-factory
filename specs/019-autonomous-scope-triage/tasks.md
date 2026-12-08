---
description: "Task list for Autonomous Scope Control & Issue Triage"
---

# Tasks: Autonomous Scope Control & Issue Triage

**Input**: Approved design documents in `specs/019-autonomous-scope-triage/`

**Prerequisites**: Approved `spec.md` and `plan.md`, `research.md`, `data-model.md`, feature `quickstart.md`, and four story guides.

**Tests**: Tests are required by the approved specification. Static profile tests and representative story scenarios verify behavior within the limits of existing mechanisms; they do not prove universal runtime compliance.

**Organization**: Tasks are grouped by approved user story. This regenerated list retains prior work and the incomplete US-001 checkpoint without authorizing later-story progression.

## Prior Scope Status Carried Forward

- Original T001 and T002-T008 are complete for their recorded objectives: baseline checks, scope-boundary tests, Factory Lead/Architect/Engineer profile guidance, and corresponding package mirrors.
- Original T009 remains incomplete. The existing US-001 checkpoint is **INCOMPLETE** (QA PARTIAL; Code Review INCOMPLETE) and is not accepted.
- Original T010-T028 were pending under the earlier plan and are superseded by this regenerated task sequence. Their removal does not mark them complete.
- This list assigns new tasks T029-T070. T029 re-establishes the current baseline; T030-T042 address only US-001. Later story phases remain gated by the current story checkpoint and owner acceptance.

## Phase 1: Setup

**Purpose**: Reconfirm the current focused validation baseline before implementation.

- [X] T029 Run `python -B -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles` and `python -B scripts/validate_specialist_profiles.py` from the repository root; record actual results for comparison with the implementation run.

## Phase 2: Foundational

**Purpose**: Identify shared prerequisites for the user stories.

No separate foundational change is required. Existing role profiles, packaged mirrors, test suites, and project workflows are the foundation. Do not add a new agent, workflow layer, executable controller, issue system, or runtime dependency.

---

## Phase 3: User Story 1 - Keep specialist work within approved scope (Priority: P1)

**Goal**: Derive scope from existing approved artifacts and apply consistent routine-autonomy and approval-gate decisions across feature development, story implementation, bug fixing, QA remediation, and Code Review.

**Dependencies**: No prior Feature 019 story dependency. The current US-001 checkpoint remains incomplete and must be completed and presented for owner acceptance before any later story is selected.

**Independent Test**: Exercise [US-001 quickstart](stories/us-001/quickstart.md) across the five workflow contexts. Confirm equivalent findings receive consistent Lead dispositions, routine in-scope fixes do not trigger unnecessary owner approval, retained gates pause the proposed work, and Feature 012 checkpoints are not bypassed.

### Tests for User Story 1

- [X] T030 [US1] Extend focused tests in `tests/unit/test_story_delivery_profiles.py` for cross-workflow decision consistency, routine acceptance fixes and direct blockers, retained consequential/destructive/ambiguous/out-of-scope gates, specialist reporting authority, and preservation of Feature 012 checkpoints; verify the new assertions fail before profile changes.

### Implementation for User Story 1

- [X] T031 [P] [US1] Define Factory Lead's ordered scope decision procedure, cross-workflow authority, routine correction path, retained owner gates, and no-checkpoint-bypass rule in `.github/agents/factory-lead.agent.md`.
- [X] T032 [P] [US1] Clarify that Engineer may implement Lead-authorized routine in-scope corrections and necessary localized blockers without adding an owner gate, while returning material or unassigned work to Factory Lead in `.github/agents/engineer.agent.md`.
- [X] T033 [P] [US1] Require QA findings to report evidence and acceptance impact to Factory Lead without authorizing repair, and to use consistent scope-routing language in `.github/agents/qa-engineer.agent.md`.
- [X] T034 [P] [US1] Require Code Review findings to report evidence and acceptance impact to Factory Lead without authorizing repair, and to use consistent scope-routing language in `.github/agents/code-reviewer.agent.md`.
- [X] T035 [US1] Mirror the updated Factory Lead profile in `src/specfactory/assets/.github/agents/factory-lead.agent.md` after T031.
- [X] T036 [US1] Mirror the updated Engineer profile in `src/specfactory/assets/.github/agents/engineer.agent.md` after T032.
- [X] T037 [US1] Mirror the updated QA Engineer profile in `src/specfactory/assets/.github/agents/qa-engineer.agent.md` after T033.
- [X] T038 [US1] Mirror the updated Code Reviewer profile in `src/specfactory/assets/.github/agents/code-reviewer.agent.md` after T034.
- [X] T039 [US1] Run the focused profile/workflow tests and specialist profile validator, then exercise the non-mutating cases in `specs/019-autonomous-scope-triage/stories/us-001/quickstart.md`; do not modify `test-app/` and record actual results and limitations.
- [X] T040 [US1] Have QA Engineer independently verify the approved criteria and US-001 guide, record actual commands/actions, results, findings, and limitations in `specs/019-autonomous-scope-triage/stories/us-001/qa.md`.
- [X] T041 [US1] Have Code Reviewer independently inspect the actual US-001 change, approved criteria, and QA evidence; record the actual verdict and findings in `specs/019-autonomous-scope-triage/stories/us-001/review.md`.
- [X] T042 [US1] Update `specs/019-autonomous-scope-triage/stories/us-001/summary.md` with actual changed paths, checks, QA and review verdicts, limitations, and checkpoint status; do not report readiness or acceptance unless all required evidence and verdicts pass.

**Checkpoint**: Present the actual US-001 checkpoint for owner acceptance. Do not start US-002 based solely on passing tests or readiness.

---

## Phase 4: User Story 2 - Classify findings and take the appropriate bounded action (Priority: P1)

**Goal**: Apply the defined procedure to required acceptance fixes, direct implementation/verification blockers, unrelated work, and material risks while preserving evidence, acceptance impact, origin confidence, and Feature 012 classifications separately.

**Dependencies**: Depends on US-001 boundary communication and an accepted US-001 checkpoint.

**Independent Test**: Exercise [US-002 quickstart](stories/us-002/quickstart.md) with each required disposition, including uncertainty and a synthetic critical-risk case; verify the evidence, classification, action, and owner gate.

### Tests for User Story 2

- [X] T043 [US2] Add focused tests in `tests/unit/test_story_delivery_profiles.py` for required acceptance fixes, direct blockers, unrelated defects, optional improvements, critical risks, uncertain origin, and separation from Feature 012 origin/story classifications; verify new assertions fail before profile changes.

### Implementation for User Story 2

- [X] T044 [P] [US2] Define the five Feature 019 action-oriented finding categories and evidence-based disposition sequence separately from Feature 012 classifications in `.github/agents/factory-lead.agent.md`.
- [X] T045 [P] [US2] Clarify Engineer's response to required acceptance fixes, direct blockers, unrelated work, and material remedies without independently authorizing unassigned work in `.github/agents/engineer.agent.md`.
- [X] T046 [P] [US2] Require QA reports to preserve evidence, acceptance impact, origin confidence, Feature 019 category, and limitations as distinct facts in `.github/agents/qa-engineer.agent.md`.
- [X] T047 [P] [US2] Require Code Review reports to preserve evidence, acceptance impact, origin confidence, Feature 019 category, and limitations as distinct facts in `.github/agents/code-reviewer.agent.md`.
- [X] T048 [US2] Mirror the updated Factory Lead profile in `src/specfactory/assets/.github/agents/factory-lead.agent.md` after T044.
- [X] T049 [US2] Mirror the updated Engineer profile in `src/specfactory/assets/.github/agents/engineer.agent.md` after T045.
- [X] T050 [US2] Mirror the updated QA Engineer profile in `src/specfactory/assets/.github/agents/qa-engineer.agent.md` after T046.
- [X] T051 [US2] Mirror the updated Code Reviewer profile in `src/specfactory/assets/.github/agents/code-reviewer.agent.md` after T047.
- [X] T052 [US2] Run focused profile/workflow tests and the specialist profile validator, then exercise the cases in `specs/019-autonomous-scope-triage/stories/us-002/quickstart.md`; use synthetic critical-risk examples and report unavailable runtime behavior honestly.
- [X] T053 [US2] Have QA Engineer independently verify the approved criteria and US-002 guide, recording actual checks, findings, outcomes, and limitations in `specs/019-autonomous-scope-triage/stories/us-002/qa.md`.
- [X] T054 [US2] Have Code Reviewer independently inspect the actual US-002 change, approved criteria, and QA evidence; record the actual verdict and findings in `specs/019-autonomous-scope-triage/stories/us-002/review.md`.
- [X] T055 [US2] Update `specs/019-autonomous-scope-triage/stories/us-002/summary.md` with actual paths, checks, verdicts, limitations, and checkpoint status; do not advance automatically.

**Checkpoint**: Finding dispositions preserve evidence and uncertainty; only report readiness when the story-specific evidence, QA, and review pass.

---

## Phase 5: User Story 3 - Coordinate bounded remediation and evidence-based verification (Priority: P1)

**Goal**: Coordinate necessary corrections consistently across workflow stages, repeat affected checks and review, preserve existing retry/reassessment rules, and report only outcomes supported by evidence.

**Dependencies**: Depends on accepted US-001 and US-002 checkpoints.

**Independent Test**: Exercise [US-003 quickstart](stories/us-003/quickstart.md) with a required correction, direct blocker, QA finding, Code Review finding, unrelated finding, and unavailable-evidence case.

### Tests for User Story 3

- [X] T056 [US3] Extend focused tests in `tests/unit/test_story_delivery_profiles.py` for bounded correction assignments, QA/Code Review remediation routing, affected rechecks, existing retry/reassessment rules, and completion status when checks are incomplete.

### Implementation for User Story 3

- [X] T057 [US3] Clarify Factory Lead coordination of bounded corrections, repeated checks/review, and evidence-based completion status without changing existing retry or reassessment behavior in `.github/agents/factory-lead.agent.md`.
- [X] T058 [US3] Mirror the updated Factory Lead profile in `src/specfactory/assets/.github/agents/factory-lead.agent.md` after T057.
- [X] T059 [US3] Run focused profile/workflow tests and exercise the cases in `specs/019-autonomous-scope-triage/stories/us-003/quickstart.md`; distinguish actual code changes and native dispatch from representative probes.
- [X] T060 [US3] Have QA Engineer independently verify the approved criteria and US-003 guide, recording actual checks, findings, outcomes, and limitations in `specs/019-autonomous-scope-triage/stories/us-003/qa.md`.
- [X] T061 [US3] Have Code Reviewer independently inspect the actual US-003 change, approved criteria, and QA evidence; record the actual verdict and findings in `specs/019-autonomous-scope-triage/stories/us-003/review.md`.
- [X] T062 [US3] Update `specs/019-autonomous-scope-triage/stories/us-003/summary.md` with actual paths, checks, verdicts, limitations, and checkpoint status.

**Checkpoint**: Relevant corrections receive affected follow-up verification and review; no incomplete evidence is reported as successful completion.

---

## Phase 6: User Story 4 - Keep meaningful unrelated findings visible without a parallel system (Priority: P2)

**Goal**: Preserve meaningful unrelated findings through a suitable existing mechanism when available without making them current work or creating another tracking system.

**Dependencies**: Depends on accepted US-002 classification; independent of US-003.

**Independent Test**: Exercise [US-004 quickstart](stories/us-004/quickstart.md) for available and unavailable existing mechanisms. Do not create an external issue or new tracker during a probe without separate authorization.

### Tests for User Story 4

- [X] T063 [US4] Add focused tests in `tests/unit/test_story_delivery_profiles.py` for evidence/exclusion rationale, non-authorization of repair, and reporting the absence of a suitable existing mechanism without creating a parallel system.

### Implementation for User Story 4

- [X] T064 [US4] Clarify Factory Lead's use of a suitable existing issue mechanism, evidence and exclusion details, and non-authorization of repair in `.github/agents/factory-lead.agent.md`.
- [X] T065 [US4] Mirror the updated Factory Lead profile in `src/specfactory/assets/.github/agents/factory-lead.agent.md` after T064.
- [X] T066 [US4] Run focused profile/workflow tests and exercise the non-mutating cases in `specs/019-autonomous-scope-triage/stories/us-004/quickstart.md`; report mechanism availability and do not create external issues or modify `test-app/`.
- [X] T067 [US4] Have QA Engineer independently verify the approved criteria and US-004 guide, recording actual checks, findings, outcomes, and limitations in `specs/019-autonomous-scope-triage/stories/us-004/qa.md`.
- [X] T068 [US4] Have Code Reviewer independently inspect the actual US-004 change, approved criteria, and QA evidence; record the actual verdict and findings in `specs/019-autonomous-scope-triage/stories/us-004/review.md`.
- [X] T069 [US4] Update `specs/019-autonomous-scope-triage/stories/us-004/summary.md` with actual paths, checks, verdicts, limitations, and checkpoint status.

**Checkpoint**: Meaningful unrelated findings remain visible when a suitable mechanism exists, with no repair authorization or parallel lifecycle.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Verify the selected approved stories and preserve compatibility.

- [ ] T070 Run `python -B -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles`, `python -B scripts/validate_specialist_profiles.py`, and `git diff --check`; confirm no Feature 019 changes were made to `test-app/` and record actual results in the applicable story checkpoint.

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: T029 establishes the current test/profile baseline.
- **Foundational (Phase 2)**: No additional foundational implementation is required.
- **US-001 (Phase 3)**: Builds on the already completed original T002-T008 scope-boundary work and adds the revised cross-workflow decision behavior.
- **US-002 (Phase 4)**: Depends on US-001 and an explicit owner acceptance of its checkpoint.
- **US-003 (Phase 5)**: Depends on US-001 and US-002 and their accepted checkpoints.
- **US-004 (Phase 6)**: Depends on US-002 and its accepted checkpoint; does not depend on US-003.
- **Polish (Phase 7)**: Run for the stories selected and authorized; does not authorize progression to another story.

### User Story Dependencies

- **US-001**: No Feature 019 story dependency; current checkpoint is incomplete.
- **US-002**: Depends on US-001 boundary and decision routing plus owner acceptance of US-001.
- **US-003**: Depends on US-001 and US-002 plus their owner-accepted checkpoints.
- **US-004**: Depends on US-002 plus its owner-accepted checkpoint; independent of US-003.

The dependency graph is **US-001 â†’ US-002 â†’ {US-003, US-004}**. Passing tests or a ready checkpoint is not owner acceptance. Do not begin a later story without the required explicit owner acceptance. Automatic continuation has not been selected for this feature run.

### Within Each User Story

- Add or update focused tests before profile edits where applicable, and verify new assertions against the baseline.
- Update managed source profiles, then their corresponding packaged mirrors.
- Run story-specific automated and manual checks.
- Obtain independent QA and Code Review against the approved criteria, guide, actual change, and evidence.
- Record the actual checkpoint in that story's `summary.md`; do not advance automatically.

### Parallel Opportunities

- **US-001**: After T030 defines the tests, T031-T034 can proceed in parallel on distinct source profiles. T035-T038 can proceed after their matching source updates.
- **US-002**: After T043, T044-T047 can proceed in parallel on distinct source profiles; T048-T051 follow their respective source updates.
- **US-003**: Tests and the Factory Lead profile are on separate files, but the single Lead source/mirror pair limits implementation parallelism.
- **US-004**: The Lead profile and its package mirror are sequential; do not parallelize with US-003 because both modify the same source and test module.
- QA and review are independent after the final story change and the QA evidence is available to the reviewer.

## Parallel Examples

### User Story 1

```text
After T030's new assertions fail against the current profile baseline:
Task: T031 - update Factory Lead source profile
Task: T032 - update Engineer source profile
Task: T033 - update QA Engineer source profile
Task: T034 - update Code Reviewer source profile

After each corresponding source change:
Task: T035 - mirror Factory Lead profile
Task: T036 - mirror Engineer profile
Task: T037 - mirror QA Engineer profile
Task: T038 - mirror Code Reviewer profile
```

### User Story 2

```text
After T043's new assertions fail against the accepted US-001 baseline:
Task: T044 - update Factory Lead source profile
Task: T045 - update Engineer source profile
Task: T046 - update QA Engineer source profile
Task: T047 - update Code Reviewer source profile
```

## Implementation Strategy

### MVP First (US-001 Only)

1. Establish the baseline with T029.
2. Complete only US-001 tasks T030-T042.
3. Stop at the story checkpoint and present actual implementation, QA, and review evidence.
4. Wait for explicit owner acceptance before selecting US-002.

### Incremental Delivery

1. Complete US-001 and wait for owner acceptance.
2. Complete US-002 and wait for owner acceptance.
3. Complete US-003 and wait for owner acceptance.
4. Complete US-004 only after US-002 is accepted; US-004 does not require US-003.
5. Run cross-cutting checks for the selected story and report actual evidence.

## Notes

- `[P]` indicates distinct files with no dependency on another incomplete task.
- `[US1]` through `[US4]` map to the approved story identifiers.
- Static profile checks and representative probes do not prove universal runtime enforcement.
- If existing mechanisms cannot meet the approved routing behavior, stop and seek a further owner decision before proposing or adding infrastructure.
- Do not modify `test-app/`, create an external issue, or change unrelated existing work as part of these tasks.
- The project checkpoint rules, not task order alone, govern story selection and progression.
