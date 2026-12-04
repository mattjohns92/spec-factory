# Tasks: Incremental Story Delivery and Acceptance

**Input**: Design documents from `specs/012-incremental-story-delivery/`

**Prerequisites**: Approved `spec.md` and `plan.md`; `research.md`, `data-model.md`, feature `quickstart.md`, and `stories/us-NNN/quickstart.md` guides.

**Tests**: Required by the approved specification. Add focused tests for each story before changing its profile instructions, then run disposable-project acceptance checks.

**Organization**: Tasks are grouped by approved user story. Complete and verify one story checkpoint before beginning the next unless the owner explicitly selects automatic continuation for this feature run.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Task can run in parallel with another task in the same phase because it edits a different file and has no unmet dependency.
- **[Story]**: Maps the task to its approved user story.
- Every task names its target file or acceptance artifact.

## Path Conventions

- Product profiles: `.github/agents/`
- Packaged managed profiles: `src/specfactory/assets/.github/agents/`
- Focused profile tests: `tests/unit/test_story_delivery_profiles.py`
- Integration and distribution tests: `tests/integration/`
- Feature artifacts and acceptance evidence: `specs/012-incremental-story-delivery/`
- Disposable behavior fixtures: `tests/integration/test_story_delivery_workflow.py`

## Phase 1: Setup

**Purpose**: Use the existing Spec Factory, Spec Kit, packaging, and test setup.

No new dependency, project initialization, framework, or shared infrastructure task is required. Existing project setup and approved planning artifacts are the prerequisites.

## Phase 2: Foundational

**Purpose**: Establish blocking shared infrastructure before user-story work.

No new foundational infrastructure is required. Do not add a controller, issue database, generic artifact manager, or persistent progression setting.

---

## Phase 3: User Story 1 - Prepare independently verifiable stories (Priority: P1)

**Goal**: Factory Lead has each story guide prepared from approved criteria before implementation and preserves the root end-to-end guide.

**Independent Test**: In a disposable multi-story Spec Kit project, inspect the plan and all story guides before implementation; verify prerequisites, test steps, expected outcomes, edge checks, later-story exclusions, dependency disclosures, and root integration coverage. Verify a legacy no-story feature remains usable.

### Tests for User Story 1

- [X] T001 [US1] Add failing profile tests for pre-implementation story guides, required guide contents, real dependency disclosure, and root quickstart preservation in `tests/unit/test_story_delivery_profiles.py`.

### Implementation for User Story 1

- [X] T002 [US1] Update `.github/agents/factory-lead.agent.md` to identify story criteria/dependencies before implementation and request Architect-prepared `stories/us-NNN/quickstart.md` guides without changing approved behavior or story order.
- [X] T003 [US1] Mirror the approved Factory Lead planning instructions in `src/specfactory/assets/.github/agents/factory-lead.agent.md`.
- [X] T004 [US1] Run the US1 profile tests and complete the US1 guide-planning acceptance in `specs/012-incremental-story-delivery/stories/us-001/quickstart.md`; record actual QA, review, and checkpoint evidence in `stories/us-001/qa.md`, `stories/us-001/review.md`, and `stories/us-001/summary.md`.

**Checkpoint**: US1 passes its focused tests and independent QA/review, with a meaningful guide and checkpoint. Pause for owner acceptance before US2 unless automatic continuation has been explicitly selected.

---

## Phase 4: User Story 2 - Deliver one bounded story at a time (Priority: P1)

**Goal**: Engineer receives only the current story and necessary approved dependencies; material scope expansion is reassessed and escalated.

**Independent Test**: For the F012 US2 bounded-handoff exercise, use the owner-directed in-repository F015 test app. Inspect the actual native handoff and resulting changes for F015 US2, confirm F015 US3 behavior is absent, and record any material scope-pause or justified-large-change scenarios that do not arise as unverified. Broader disposable-project checks remain part of the feature-level verification.

### Tests for User Story 2

- [X] T005 [US2] Add failing profile tests for current-story-only Engineer handoffs, minimum foundational work, preceding checkpoint gating, material deviation reassessment, and absence of fixed size limits in `tests/unit/test_story_delivery_profiles.py`.

### Implementation for User Story 2

- [X] T006 [US2] Update `.github/agents/engineer.agent.md` to accept the selected story's criteria, guide, dependencies, constraints, deliverables, and correction scope without treating the whole feature task list as authorization.
- [X] T007 [US2] Update `.github/agents/factory-lead.agent.md` to gate story start on the preceding checkpoint, bound the Engineer handoff, reassess scope/complexity, and pause before material out-of-scope work.
- [X] T008 [US2] Mirror the approved Engineer and Factory Lead story-boundary instructions in `src/specfactory/assets/.github/agents/engineer.agent.md` and `src/specfactory/assets/.github/agents/factory-lead.agent.md`.
- [X] T009 [US2] Run the US2 profile tests and execute the owner-directed F015 in-repository-app bounded-handoff scenario in `specs/012-incremental-story-delivery/stories/us-002/quickstart.md`; record actual QA, review, and checkpoint evidence in `stories/us-002/qa.md`, `stories/us-002/review.md`, and `stories/us-002/summary.md`.

**Checkpoint**: The actual assignment and resulting changes remain within F015 US2, focused tests and independent QA/review pass, and no F015 US3 behavior is implemented early. Record material scope-pause and justified-large-change scenarios as unverified if they do not arise; do not manufacture work. Confirm actual native delegation when available; do not claim a mock as live evidence.

---

## Phase 5: User Story 3 - Verify and review within story scope (Priority: P1)

**Goal**: QA and Code Reviewer independently verify one story and classify findings without automatically repairing unrelated existing issues.

**Independent Test**: In a disposable repository with a suitable baseline, exercise all five finding classes, correct an introduced regression, repeat affected checks/review, and confirm the project issue record does not grant repair authority.

### Tests for User Story 3

- [X] T010 [US3] Add failing profile tests for the five finding classifications, QA evidence/limitations, independent review scope, in-scope regression correction, and reassessment after repeated substantial corrections in `tests/unit/test_story_delivery_profiles.py`.

### Implementation for User Story 3

- [X] T011 [P] [US3] Update `.github/agents/factory-lead.agent.md` with evidence-based finding disposition, scope-limited correction coordination, serious-risk escalation, and reassessment after approximately two substantial corrections to the same design problem.
- [X] T012 [P] [US3] Update `.github/agents/qa-engineer.agent.md` to verify story criteria and guide, report actual checks, and classify finding origin and story relationship without editing implementation.
- [X] T013 [P] [US3] Update `.github/agents/code-reviewer.agent.md` to review the actual story diff and QA evidence, classify finding origin/scope, and avoid unrelated whole-application repair mandates.
- [X] T014 [P] [US3] Update `.github/agents/engineer.agent.md` to correct introduced regressions and approved in-scope blockers narrowly, and to stop for material scope expansion.
- [X] T015 [US3] Mirror the approved Factory Lead, QA Engineer, Code Reviewer, and Engineer profile changes in their corresponding `src/specfactory/assets/.github/agents/` files.
- [X] T016 [US3] Run the US3 profile tests and execute the finding-classification scenario in `specs/012-incremental-story-delivery/stories/us-003/quickstart.md`; record actual QA, review, and checkpoint evidence in `stories/us-003/qa.md`, `stories/us-003/review.md`, and `stories/us-003/summary.md`.

**Checkpoint**: Introduced defects are corrected and affected verification/review repeated; unrelated, uncertain, or optional findings remain classified and do not silently expand Engineer's work.

---

## Phase 6: User Story 4 - Record a story checkpoint and control progression (Priority: P1)

**Goal**: Each story has an honest checkpoint; default progression pauses for owner acceptance and automatic continuation requires explicit run-local selection.

**Independent Test**: Verify the checkpoint contents, default pause, explicit automatic continuation after a clean story result, and blocking behavior when evidence is missing or unresolved findings remain.

### Tests for User Story 4

- [X] T017 [US4] Add failing profile tests for required checkpoint contents, default owner pause, explicit run-local automatic continuation, blocked evidence, and meaningful progress updates in `tests/unit/test_story_delivery_profiles.py`.

### Implementation for User Story 4

- [X] T018 [US4] Update `.github/agents/factory-lead.agent.md` to record the story summary, keep owner review as default, continue only after explicit run-local selection and successful non-blocked QA/review, and report meaningful milestones concisely.
- [X] T019 [US4] Mirror the approved checkpoint and progression instructions in `src/specfactory/assets/.github/agents/factory-lead.agent.md`.
- [ ] T020 [US4] Run the US4 profile tests and execute the checkpoint/progression scenarios in `specs/012-incremental-story-delivery/stories/us-004/quickstart.md`; record actual QA, review, and checkpoint evidence in `stories/us-004/qa.md`, `stories/us-004/review.md`, and `stories/us-004/summary.md`.

**Checkpoint**: No next story starts by default before owner acceptance; selected automatic continuation requires explicit authorization and a successful, non-blocked checkpoint.

---

## Phase 7: User Story 5 - Record known issues and validate final integration (Priority: P2)

**Goal**: Relevant findings are recorded once at project level with the required initial fields, story artifacts reference IDs, and final cross-story integration is verified after applicable stories finish.

**Independent Test**: Independently verify registry reuse/fallback, issue fields, multi-repository identity, ID-only story references, and no repair authority. Separately, after applicable stories complete, run the root guide and cross-story checks; do not treat registry success as final integration success.

### Tests for User Story 5

- [X] T021 [US5] Add failing profile tests for project-level registry reuse or `docs/known-issues.md`, required issue fields and initial Open status, multi-repository identity, ID-only artifact references, no automatic repair, and explicit exclusions in `tests/unit/test_story_delivery_profiles.py`.

### Implementation for User Story 5

- [X] T022 [US5] Update `.github/agents/factory-lead.agent.md` to record relevant deferred/unrelated findings in a suitable project-level registry or the affected repository's `docs/known-issues.md`, with the required fields, initial Open status, and no feature-local registry or issue-management lifecycle.
- [X] T023 [P] [US5] Update `.github/agents/qa-engineer.agent.md` so story QA artifacts reference known-issue IDs without duplicating project-level records or authorizing fixes.
- [X] T024 [P] [US5] Update `.github/agents/code-reviewer.agent.md` so review artifacts reference known-issue IDs and preserve the explicit exclusions from Feature 012.
- [X] T025 [US5] Mirror the approved Factory Lead, QA Engineer, and Code Reviewer changes in their corresponding `src/specfactory/assets/.github/agents/` files.
- [X] T026 [US5] Run the US5 profile tests and Stage A registry checks in `specs/012-incremental-story-delivery/stories/us-005/quickstart.md`; record QA, review, and checkpoint evidence in `stories/us-005/qa.md`, `stories/us-005/review.md`, and `stories/us-005/summary.md`, leaving Stage B integration for the final phase.

**Checkpoint**: The initial project registry behavior and issue references pass independently. US-005 final integration remains pending until the applicable stories are complete.

---

## Phase 8: Polish and Cross-Cutting Verification

**Purpose**: Verify final source/package consistency, compatibility, live delegation, and feature integration.

- [X] T027 [P] Run the focused and broader unit suites, including `tests/unit/test_story_delivery_profiles.py`, `tests/unit/test_agent_profiles.py`, `tests/unit/test_installer.py`, `tests/unit/test_readiness_check.py`, `tests/unit/test_refresh.py`, `tests/unit/test_public_package.py`, and `tests/unit/test_public_cli.py`.
- [X] T028 [P] Run install, refresh, and public-distribution regressions in `tests/integration/test_install_workflow.py`, `tests/integration/test_refresh_workflow.py`, and `tests/integration/test_public_distribution.py`.
- [ ] T029 In an authorized interactive Copilot session at a disposable multi-story project root, observe the actual Factory Lead-to-Engineer delegation and final one-story diff; run final Stage B integration in `specs/012-incremental-story-delivery/quickstart.md` and update affected QA/review evidence under `specs/012-incremental-story-delivery/stories/`.

**T029 status: OPEN / partial evidence.** The owner supplied an F015 US2 checkpoint reporting a native Engineer handoff in `.test-workspaces/f012-t029-test-app/` and accepted that checkpoint on 2026-12-04 at 14:42 (+10:30). The parent inspected the resulting US2 app/test diff and reran the fixture's eight unit tests and `git diff --check`; both passed. F015 US3 remains unstarted and outside the T029 replay scope. The owner waived the separate automatic-continuation check on 2026-12-04 at 16:19 (+10:30); it was not run and is not verified. The final focused regression command passed 83 tests, and the F015 app/profile command passed 43 tests. QA's final assessment remains PARTIAL: the native handoff is owner-reported and raw assignment/authentication telemetry is unavailable. Code Review passed for the staged diff snapshot, but that does not establish direct native-session evidence or complete live root-guide integration. T029 remains unchecked and must not be represented as fully verified.

---

## Dependencies and Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Existing project setup is reused; no new setup task is required.
- **Foundational (Phase 2)**: Existing agent profiles, packaging, and tests are the foundation; no new infrastructure task is required.
- **User Stories**: Complete each story and its focused tests, independent QA/review, and owner checkpoint before starting the next story by default. An explicit automatic-continuation selection applies only to the current feature run.
- **Polish (Phase 8)**: Depends on all applicable story checkpoints; final integration and final native delegation evidence are assessed against the completed profile set.

### User Story Dependencies

- **US1 (P1)**: First; no prior story dependency.
- **US2 (P1)**: Follows accepted US1 guide-planning checkpoint.
- **US3 (P1)**: Follows accepted US2 bounded-handoff checkpoint; it verifies the story QA/review and correction boundaries.
- **US4 (P1)**: Follows accepted US3 verification/checkpoint behavior.
- **US5 (P2)**: Follows accepted US4 in the delivery sequence. Registry recording can be verified independently, but final integration depends on applicable story deliveries and remains a separate Stage B check.

### Within Each User Story

- Add focused tests first and confirm they fail for the missing behavior.
- Change source agent instructions, then mirror the approved content in packaged assets.
- Run focused tests and disposable-project acceptance before QA and Code Review.
- Record only actual QA/review evidence and present the checkpoint; do not advance without the required owner authorization.

### Parallel Opportunities

- In US3, the QA Engineer, Code Reviewer, Engineer, and Factory Lead source-profile edits are separate files and can proceed in parallel after the US3 tests are defined.
- In US5, QA Engineer and Code Reviewer reference rules can be updated in parallel after registry behavior is specified.
- In Phase 8, the unit suite and integration/distribution suites can run in parallel after all final profile changes are present.
- No different user stories are parallelized; that would conflict with the approved one-story-at-a-time progression.

## Parallel Example: User Story 3

After T010 defines the failing assertions, the following profile edits use separate source files:

```text
Task: Update .github/agents/factory-lead.agent.md
Task: Update .github/agents/qa-engineer.agent.md
Task: Update .github/agents/code-reviewer.agent.md
Task: Update .github/agents/engineer.agent.md
```

Mirror the four approved files only after the source edits are complete.

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Implement US1's pre-implementation guide workflow.
2. Verify it with focused tests, the disposable US1 guide, independent QA, and review.
3. Present the US1 checkpoint and wait for owner acceptance before US2 unless automatic continuation has been explicitly selected.

### Incremental Delivery

1. Complete US1, then report and obtain the required checkpoint authorization.
2. Complete US2 bounded handoffs, verify, and checkpoint.
3. Complete US3 classification/correction boundaries, verify, and checkpoint.
4. Complete US4 summaries and progression behavior, verify, and checkpoint.
5. Complete US5's initial project-level recording and ID references; after applicable stories are complete, run final integration as a separate stage.
6. Run final unit, install/refresh/distribution, and actual native delegation checks. Report unavailable runtime evidence honestly.

## Notes

- `[P]` means different files and no incomplete task dependency; all tasks use checkbox, sequential ID, optional parallel marker, required story label where applicable, and explicit paths.
- Do not add or modify files under `CB Web App` or another real application.
- Do not create a feature-local known-issues registry or implement deferred Feature 013 behavior.
- No commit, push, tag, release, or publication is authorized.
