# Tasks: Simple Install and Update

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

Stories are delivered in order. Each stops for owner acceptance before the next begins.

## Phase 1: Setup

- [x] T001 Record the full test baseline before any product change in `specs/029-simple-install-update/stories/us-001/qa.md`

## Phase 2: US-001 - Set up a project with one command (P1)

**Engineer**: general-purpose, because it is command-line work.
**Goal**: `init` takes a Git project from nothing to ready with one confirmation.
**Independent test**: run `init` in disposable Git projects with no, working and partial Spec Kit.

- [x] T002 [P] [US1] Write tests for Spec Kit states, name collisions, provider detection and setup verification in `tests/unit/test_project_setup.py`
- [x] T003 [US1] Implement state detection and verified Spec Kit setup in `src/specfactory/project_setup.py`
- [x] T004 [US1] Rework `init` in `src/specfactory/cli.py`: provider detection and question, one plan, one confirmation, recovery messages, model guidance without questions
- [x] T005 [US1] Update `init` tests in `tests/unit/test_public_cli.py` and `tests/integration/test_public_distribution.py`, keeping scripted and workspace coverage
- [x] T006 [P] [US1] Register the module in `pyproject.toml`, `tests/unit/test_public_package.py` and `tests/integration/test_public_distribution.py`
- [x] T007 [US1] Correct the `init` behavior described in `README.md`; the short install instructions wait for US-003
- [x] T008 [US1] Exercise a built package with real Spec Kit in disposable projects and write `specs/029-simple-install-update/stories/us-001/quickstart.md`
- [x] T009 [US1] Story verification, QA and Code Review, remediation, and checkpoint in `specs/029-simple-install-update/stories/us-001/`

## Phase 3: US-002 - Update everything with one command (P2)

**Goal**: `update` brings the command and project up to date with one confirmation.
**Independent test**: update from a local package source holding two versions, in isolated `uv` folders.

- [ ] T010 [P] [US2] Write tests for eligibility, preview, version verification, fingerprint mismatch and failures in `tests/unit/test_update.py`
- [ ] T011 [US2] Add the versioned project plan and fingerprint to `src/specfactory/refresh.py`
- [ ] T012 [US2] Implement the update flow in `src/specfactory/update.py` and `src/specfactory/cli.py`; hide `refresh` and point `upgrade` to `update`
- [ ] T013 [US2] Replace `specfactory refresh` guidance in `factory-source/`, the Factory Lead profiles and `scripts/check_factory_readiness.py`, then regenerate assets
- [ ] T014 [US2] Add real self-update tests, including Windows, in `tests/integration/test_update_workflow.py`; register the module in `pyproject.toml` and the package tests
- [ ] T015 [US2] Check updates from v0.8.0 and v0.9.0 projects and workspaces, and Linux if Docker is available; write `specs/029-simple-install-update/stories/us-002/quickstart.md`
- [ ] T016 [US2] Story verification with the full suite, QA and Code Review, remediation, and checkpoint in `specs/029-simple-install-update/stories/us-002/`

## Phase 4: US-003 - Install by name (P3)

**Goal**: `uv tool install specfactory` works, and each publication needs owner approval.
**Independent test**: check the release process without publishing.

- [ ] T017 [P] [US3] Write tests for release checks in `tests/unit/test_release_check.py`
- [ ] T018 [US3] Implement tag, version, marker and SHA-256 checks in `scripts/check_release.py`
- [ ] T019 [US3] Add the approval-gated workflow in `.github/workflows/publish.yml`, with reviewed and pinned actions
- [ ] T020 [US3] Rewrite the quick start, update and existing-user guidance in `README.md`, and update `RELEASING.md` and README tests
- [ ] T021 [US3] Supply owner setup values in `specs/029-simple-install-update/stories/us-003/quickstart.md`
- [ ] T022 [US3] Feature-completion verification, QA and Code Review, remediation, and checkpoint in `specs/029-simple-install-update/stories/us-003/`

## Dependencies

- T001 → US-001 → US-002 → US-003, with owner acceptance between stories.
- T002 and T006 can be prepared alongside each other. T003 → T004 → T005 → T007 → T008 → T009.
- US-001 is the first usable increment. Only one Engineer edits at a time.
