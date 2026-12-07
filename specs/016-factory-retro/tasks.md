---
description: "Tasks for the Factory Retrospective Skill"
---

# Tasks: Factory Retrospective Skill

**Input**: [spec.md](./spec.md), [plan.md](./plan.md), [research.md](./research.md), [data-model.md](./data-model.md), [quickstart.md](./quickstart.md), and the approved story guides under [stories/](./stories/)

**Approval**: The owner approved the specification and implementation plan on 2026-12-06, and later explicitly approved the report-destination and feature-folder filename rules recorded in those artifacts.

**Tests**: Focused automated tests and manual acceptance checks are included because implementation testing and review are part of the approved workflow.

**Execution**: Work one story at a time in the order below. After each story, complete its QA and review checkpoint, record the actual outcome, and wait for owner acceptance before starting the next story.

## Phase 1: Setup

No separate project initialization or dependencies are required; the approved plan uses existing skill and packaging paths.

## Phase 2: Foundational

No shared runtime or infrastructure is required. Each user story owns its tests and implementation.

## Phase 3: User Story 1 — Review a completed development session (P1)

**Goal**: A manually invoked source skill reviews available current-session and project evidence and reports missing information without fabricating activity or measurements.

**Independent test**: Run the source skill natively against `test-app/` in rich and sparse conversations using [the US-001 guide](./stories/us-001/quickstart.md). Confirm current-session behavior, scope-based report placement, explicit evidence limits, and no unsupported claims.

- [X] T001 [US1] Extend focused tests in `tests/unit/test_factory_retro_skill.py` to cover the `retrospective.md` feature-folder name, numbered collision variants, and dated fallback names while retaining the existing invocation and evidence-limit assertions.
- [X] T002 [US1] Update the source and bundled `factory-retro` skills so one-feature reports use `retrospective.md` (or a numbered variant) in the existing feature folder, while multi-feature or unclear-scope reports retain dated names under `docs/retrospectives/`; never overwrite.
- [X] T003 [US1] Run the focused tests and available rich/sparse source-skill exercises in `specs/016-factory-retro/stories/us-001/quickstart.md`; rename the existing Feature 018 report to `retrospective.md` without changing its contents; record exact actions, results, and unavailable checks.
- [X] T004 [US1] Have QA Engineer independently re-verify the US-001 criteria, updated guide, actual report, and relevant negative/regression checks after the filename change; append actual commands, results, and limits to `specs/016-factory-retro/stories/us-001/qa.md`.
- [X] T005 [US1] Have Code Reviewer independently inspect the final US-001 changes, approved criteria, and updated QA evidence; append the actual verdict and findings to `specs/016-factory-retro/stories/us-001/review.md`.
- [X] T006 [US1] Update `specs/016-factory-retro/stories/us-001/summary.md` with the actual changed paths, checks, QA/review outcomes, limitations, and status; then stop for explicit owner acceptance.

## Phase 4: User Story 2 — Hand off an actionable retrospective across repositories (P1)

**Goal**: A report recipient without source-session or repository access can understand the findings from embedded evidence and context, distinguish observations from hypotheses and recommendations, and investigate possible improvements without treating the report as authorization.

**Independent test**: Give a genuine rich-session report to a recipient with no source access. Use [the US-002 guide](./stories/us-002/quickstart.md) to check every finding, positive observation, evidence limitation, and handoff statement.

- [X] T007 [US2] Extend `tests/unit/test_factory_retro_skill.py` to check portable report requirements, self-contained evidence provenance, application-specific versus potential Factory-wide classification, observation/hypothesis/recommendation separation, positive observations, a quality-over-speed guardrail, no-authorization wording, and collision-safe output instructions.
- [X] T008 [US2] Extend the synchronized skill files `.github/skills/factory-retro/SKILL.md` and `src/specfactory/assets/.github/skills/factory-retro/SKILL.md` with the standalone report structure, self-contained finding evidence, safe omissions/redactions, application-versus-Factory classification, prioritization/confidence/verification guidance, a guard against reducing execution time at the expense of quality or reliability, and non-overwriting report creation behavior.
- [X] T009 [US2] Run `python -m unittest tests.unit.test_factory_retro_skill` and the source-independent recipient exercise in `specs/016-factory-retro/stories/us-002/quickstart.md`, recording whether the report stands alone without inaccessible references.
- [X] T010 [US2] Have QA Engineer independently verify the US-002 criteria, guide, and relevant negative/regression checks; record actual commands, results, and limits in `specs/016-factory-retro/stories/us-002/qa.md`.
- [X] T011 [US2] Have Code Reviewer independently review the current source and bundled skill instructions, focused tests, observed report, approved US-002 criteria, and QA evidence; record the verdict, evidence, and limitations in `specs/016-factory-retro/stories/us-002/review.md`. No historical diff or regression attribution is required or may be claimed.
- [X] T012 [US2] Record actual changed paths, checks, QA/review outcomes, limitations, and status in `specs/016-factory-retro/stories/us-002/summary.md`, then stop for explicit owner acceptance.

## Phase 5: User Story 3 — Make the skill available in application repositories (P1)

**Goal**: The existing Factory installation mechanism distributes the skill to a supported application repository, where manual invocation creates only a new report and leaves prior content and configuration untouched.

**Independent test**: Install the supported build in `test-app/`, confirm `/factory-retro` is discoverable, run it with a free output path and a pre-existing sentinel path, and verify installation and report creation against [the US-003 guide](./stories/us-003/quickstart.md).

- [X] T013 [P] [US3] Add installation and readiness assertions for the new skill's managed-file registration, presence, conflicts, and non-overwrite behavior in `tests/unit/test_installer.py` and `tests/unit/test_readiness_check.py`.
- [X] T014 [P] [US3] Add exact wheel/sdist membership, bundle parity, and fresh-install coverage for the new skill in `tests/unit/test_public_package.py`, `tests/integration/test_public_distribution.py`, and `tests/integration/test_install_workflow.py`.
- [X] T015 [P] [US3] Register `.github/skills/factory-retro/SKILL.md` in `src/specfactory/bundle.py` and in both wheel and sdist allowlists in `pyproject.toml`, preserving explicit package membership.
- [X] T016 [P] [US3] Add `.github/skills/factory-retro/SKILL.md` to the managed-file and skill-validation inventories in `scripts/check_factory_readiness.py` and `src/specfactory/assets/scripts/check_factory_readiness.py`; update `src/specfactory/assets/BUNDLE_VERSION` only if the existing asset-version convention requires it.
- [X] T017 [P] [US3] Document the installed `/factory-retro` invocation and its evidence limitations alongside existing skill guidance in `README.md`, without promising hidden session access or automatic execution.
- [X] T018 [US3] Run focused installer, readiness, package, distribution, and install-workflow tests; verify source and bundled skill contents remain synchronized and the wheel/sdist contain the skill.
- [X] T019 [US3] Attempt the supported installation and live invocation plus existing-output check in `specs/016-factory-retro/stories/us-003/quickstart.md`; record the target blocker and, if explicitly accepted by the owner, the resulting unverified live-behavior limitation. Do not claim that installation, invocation, or collision behavior was verified when it was not.
- [X] T020 [US3] Have QA Engineer independently verify the US-003 criteria, guide, installation result, no-overwrite check, and relevant regression checks; record actual commands, results, and limits in `specs/016-factory-retro/stories/us-003/qa.md`.
- [X] T021 [US3] Have Code Reviewer independently inspect the actual US-003 change, approved criteria, and QA evidence; record the actual verdict and findings in `specs/016-factory-retro/stories/us-003/review.md`.
- [X] T022 [US3] Record actual changed paths, checks, QA/review outcomes, limitations, and status in `specs/016-factory-retro/stories/us-003/summary.md`, then stop for explicit owner acceptance.

## Phase 6: Polish and Cross-Cutting Concerns

- [X] T023 Run the combined focused regression command `python -m unittest tests.unit.test_factory_retro_skill tests.unit.test_installer tests.unit.test_readiness_check tests.unit.test_public_package tests.integration.test_install_workflow tests.integration.test_public_distribution` after all approved story changes and record the actual result in the final story checkpoint.

## Dependencies and execution order

- T001 precedes T002; T002 precedes the US-001 manual invocation and QA/review tasks.
- T004 and T005 follow implementation and checks; T005 receives QA evidence. T006 follows QA and review, including any authorized narrow corrections.
- Owner acceptance of US-001 is required before starting US-002. T007 precedes T008; T008 precedes its manual check and QA/review. T010 and T011 precede T012.
- Owner acceptance of US-002 is required before starting US-003. T013 and T014 may be authored in parallel because they touch separate test modules. After tests are in place, T015, T016, and T017 may proceed in parallel in distinct files. T018 and T019 follow distribution implementation; T020 and T021 follow verification, with review using QA evidence. T022 follows both.
- T023 follows all story changes and acceptance checkpoints. Passing automated checks or readiness does not replace owner acceptance.

### Parallel opportunities

- During US-003, T013 and T014 can be prepared independently in their separate test modules.
- After US-003 test tasks, T015 (bundle/package lists), T016 (readiness inventories), and T017 (README) use distinct files and can be implemented independently.
- Do not parallelize US-001 and US-002 skill edits; they modify the same skill files and story checkpoints require sequential owner acceptance.

## Implementation strategy

### MVP

The feature's installable, cross-repository value requires all three P1 stories: US-001 provides evidence-aware review, US-002 makes the report portable and actionable, and US-003 distributes the complete skill to application repositories. Treat US-001 as the first checkpoint, not as a releasable installable feature.

### Incremental delivery

1. Complete US-001 and its QA/review checkpoint; wait for owner acceptance.
2. Complete US-002 and its QA/review checkpoint; wait for owner acceptance.
3. Complete US-003 distribution and live installation checks; wait for owner acceptance.
4. Run the combined targeted regression task and present the final feature status.

### Execution notes

- Work only on the current story selected by the Factory Lead. The presence of later-story tasks is not authorization to start them.
- If live evidence, runtime access, QA, or review is unavailable, record the actual limitation and report the checkpoint as incomplete or blocked; do not claim readiness.
- Do not create empty QA, review, or summary artifacts. Populate them only with actual story work or evidence.
