---
description: "Implementation tasks for the approved Multi-Provider Software Factory plan"
---

# Tasks: Multi-Provider Software Factory

**Input**: Approved design documents from `specs/020-multi-provider-factory/`

**Prerequisites**: Approved `spec.md` and `plan.md`; `research.md`, `data-model.md`, `contracts/`, and root/story quickstarts.

**Tests**: Tests are required by the specification's installation, distribution, compatibility, and live-workflow verification criteria. Add or extend regression tests before the corresponding implementation tasks.

**Organization**: Tasks follow the approved sequential story dependencies. Each story ends with independent QA, Code Review, and a recorded checkpoint. Do not start the next story until the owner explicitly accepts the current checkpoint.

## Format

- `[P]` marks tasks that can proceed in parallel because they use different files and have no unfinished dependency.
- `[US1]` through `[US4]` identify the user story served by a task.
- Every task names its source, test, documentation, or story-evidence path.

## Path Conventions

- Python package code: `src/specfactory/`
- Installer and readiness source mirrored into the distributable asset bundle: `scripts/` and `src/specfactory/assets/scripts/`
- Provider assets: `src/specfactory/assets/.github/` and `src/specfactory/assets/.claude/`
- Tests: `tests/unit/` and `tests/integration/`
- Live Factory verification target: repository-local `test-app/`
- Feature records: `specs/020-multi-provider-factory/`

## Phase 1: Setup

**Purpose**: Confirm existing project tooling; no new dependencies or project initialization are approved for this feature.

No setup tasks are required. Use the existing Python 3.11+ package, build, and `unittest` infrastructure.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish one shared policy/skill source and deterministic provider-native generated assets before the installation modes depend on them.

**Checkpoint**: Shared assets can be regenerated and checked against their canonical source; this phase blocks all user stories.

- [x] T001 [P] Add source-to-generated parity and output tests in `tests/unit/test_provider_asset_generation.py`.
- [x] T002 Create the canonical Factory policy in `factory-source/shared/factory-policy.md` and shared skill sources in `factory-source/shared/skills/factory-handoff/SKILL.md`, `factory-source/shared/skills/factory-retro/SKILL.md`, and `factory-source/shared/skills/requirements-discovery/SKILL.md`.
- [x] T003 Implement `scripts/generate_provider_assets.py` to generate the Copilot instruction, Claude rule, and provider skill copies under `src/specfactory/assets/.github/` and `src/specfactory/assets/.claude/` from the canonical sources.
- [x] T004 Run the generator and pass `tests/unit/test_provider_asset_generation.py`; confirm generated policy/skill outputs match the canonical sources and are ready for package allowlisting.

---

## Phase 3: User Story 1 - Select and install Factory providers (Priority: P1, MVP)

**Goal**: Install Copilot-only, Claude-only, or Both Factory asset groups with Copilot as the default, additive provider changes, and preserved customizations.

**Independent Test**: In disposable supported repositories, verify omitted mode selects Copilot, install each provider mode with its provider-native roles and skills, then add a provider to an existing installation and confirm prior assets and customizations remain. This story verifies installed assets, not live specialist workflow parity.

### Tests for User Story 1

- [x] T005 [P] [US1] Add default, mode parsing, invalid selection, and existing-option regression tests in `tests/unit/test_public_cli.py`.
- [x] T006 [P] [US1] Add provider-group selection, cumulative manifest, conflict, customization, and no-deletion tests in `tests/unit/test_installer.py`.
- [x] T007 [P] [US1] Add installed-provider versus active-Spec-Kit-integration reporting tests in `tests/unit/test_readiness_check.py`.
- [x] T008 [P] [US1] Add clean-install, additive-install, and workspace-boundary cases in `tests/integration/test_install_workflow.py`.
- [x] T009 [P] [US1] Add Copilot and Claude native profile discovery/asset validation tests in `tests/unit/test_agent_profiles.py`.
- [x] T010 [P] [US1] Add canonical-to-provider skill output checks in `tests/unit/test_factory_retro_skill.py`.

### Implementation for User Story 1

- [x] T011 [US1] Add `--provider copilot|claude|both` to `specfactory init` in `src/specfactory/cli.py`, default it to Copilot, and propagate it through existing preview, approval, target, and workspace handling.
- [x] T012 [US1] Implement selected provider asset groups and cumulative version-1 manifest updates in both `scripts/install_factory.py` and `src/specfactory/assets/scripts/install_factory.py`; preserve existing entries and conflict/customization safeguards.
- [x] T013 [US1] Make readiness distinguish installed Factory providers from the active Spec Kit integration in both `scripts/check_factory_readiness.py` and `src/specfactory/assets/scripts/check_factory_readiness.py`; refuse incompatible or unsupported selections before writes without invoking a switch.
- [x] T014 [US1] Extend the bundle inventory in `src/specfactory/bundle.py` and both wheel/sdist allowlists in `pyproject.toml` to include all generated shared and provider-native assets.
- [x] T015 [P] [US1] Add native Claude Code profiles in `src/specfactory/assets/.claude/agents/factory-lead.md`, `src/specfactory/assets/.claude/agents/architect.md`, `src/specfactory/assets/.claude/agents/engineer.md`, `src/specfactory/assets/.claude/agents/qa-engineer.md`, and `src/specfactory/assets/.claude/agents/code-reviewer.md`, retaining provider-native tool and delegation declarations.
- [x] T016 [P] [US1] Refactor `src/specfactory/assets/.github/agents/factory-lead.agent.md`, `src/specfactory/assets/.github/agents/architect.agent.md`, `src/specfactory/assets/.github/agents/engineer.agent.md`, `src/specfactory/assets/.github/agents/qa-engineer.agent.md`, and `src/specfactory/assets/.github/agents/code-reviewer.agent.md` into native adapters that inherit shared instructions without duplicating shared Factory policy or changing authority.
- [x] T017 [US1] Extend specialist-profile validation in `scripts/validate_specialist_profiles.py` and `src/specfactory/assets/scripts/validate_specialist_profiles.py` to validate both provider profile sets and required shared-instruction inheritance.
- [x] T018 [US1] Document provider modes, Copilot default, additive installation, workspace limitation, and active-integration prerequisite in `README.md`.
- [x] T019 [US1] Run `python -m unittest tests.unit.test_public_cli tests.unit.test_installer tests.unit.test_readiness_check tests.integration.test_install_workflow tests.unit.test_agent_profiles tests.unit.test_factory_retro_skill` against `tests/unit/test_public_cli.py`, `tests/unit/test_installer.py`, `tests/unit/test_readiness_check.py`, `tests/integration/test_install_workflow.py`, `tests/unit/test_agent_profiles.py`, and `tests/unit/test_factory_retro_skill.py`; run both profile validators and resolve in-scope failures.

### Acceptance and checkpoint for User Story 1

- [x] T020 [US1] Have QA Engineer exercise `stories/us-001/quickstart.md` against disposable standard Git repositories under `test-app/provider-fixtures/`, verify each Git root before installation, and record installed provider roles/skills, actions, outputs, exit statuses, and limitations in `specs/020-multi-provider-factory/stories/us-001/qa.md`; pause if isolation cannot be confirmed without disturbing existing work.
- [x] T021 [US1] Have Code Reviewer inspect the actual US1 diff, approved criteria, and QA evidence; record the verdict and findings in `specs/020-multi-provider-factory/stories/us-001/review.md`.
- [x] T022 [US1] Record actual changes, approximate size, QA/review outcomes, outstanding work, and readiness status in `specs/020-multi-provider-factory/stories/us-001/summary.md`; stop for explicit owner acceptance.

**Parallel opportunity**: T005-T010 can be authored in parallel because they touch separate test modules. After the shared provider inventory is defined, T015 and T016 can proceed in parallel in distinct profile directories. Integration, implementation, and acceptance tasks follow their test and dependency order.

---

## Phase 4: User Story 2 - Use consistent Factory roles in either provider (Priority: P1)

**Goal**: Expose Factory Lead and specialist responsibilities through native Copilot and Claude Code roles, instructions, skills, tools, and delegation while retaining one shared policy source.

**Independent Test**: With US1 assets installed, inspect provider-native profiles and shared instructions, then exercise role discovery, delegation, approval handling, scope control, QA, review, remediation, and truthful capability reporting in each available live runtime.

### Tests for User Story 2

- [x] T023 [US2] Extend `tests/unit/test_agent_profiles.py` with checks that shared policy covers approval boundaries, scope controls, QA/review responsibilities, remediation, and completion behavior for both provider adapters.
- [x] T024 [US2] Run `python -m unittest tests.unit.test_agent_profiles` against `tests/unit/test_agent_profiles.py` and resolve in-scope policy consistency failures without weakening approved requirements.

### Acceptance and checkpoint for User Story 2

- [ ] T025 [US2] Have QA Engineer exercise `stories/us-002/quickstart.md` in each authorized available provider runtime using `test-app/`; record live and static evidence separately in `specs/020-multi-provider-factory/stories/us-002/qa.md`.
- [x] T026 [US2] Have Code Reviewer inspect the actual US2 diff, approved criteria, and QA evidence; record the verdict and findings in `specs/020-multi-provider-factory/stories/us-002/review.md`.
- [x] T027 [US2] Record actual changes, approximate size, QA/review outcomes, unavailable runtime checks, and readiness status in `specs/020-multi-provider-factory/stories/us-002/summary.md`; stop for explicit owner acceptance.

**Parallel opportunity**: T023's policy assertions are a focused test extension. Runtime checks require the installed assets from US1 and are separate from US3's feature-boundary provider-change guidance.

---

## Phase 5: User Story 3 - Change providers between features (Priority: P1)

**Goal**: Let the owner choose a provider for a new feature after the current feature is accepted, retaining both Factory asset sets and accepted project records without Factory-invoked switching or mid-feature handoff.

**Independent Test**: Verify that both Factory asset sets remain available, Factory installation/readiness does not change the active Spec Kit integration, and guidance requires an owner-operated switch only between accepted features. Do not execute a switch or claim same-feature continuation.

### Tests for User Story 3

- [x] T028 [P] [US3] Add CLI regression checks that Factory installation does not invoke Spec Kit switching or pass `--force` in `tests/unit/test_public_cli.py`.
- [x] T029 [P] [US3] Add installation workflow checks that the active Spec Kit integration is not silently changed in `tests/integration/test_install_workflow.py`.

### Implementation for User Story 3

- [x] T030 [US3] Document the accepted-feature boundary, owner-operated native `specify integration switch <key>` procedure, customization limitations, and no-mid-feature-handoff boundary in `README.md` and `specs/020-multi-provider-factory/quickstart.md`.
- [x] T031 [US3] Run `python -B -m unittest tests.unit.test_public_cli tests.integration.test_install_workflow` against `tests/unit/test_public_cli.py` and `tests/integration/test_install_workflow.py`; resolve in-scope failures in the referenced code and test files.

### Acceptance and checkpoint for User Story 3

- [x] T032 [US3] Have QA Engineer verify `stories/us-003/quickstart.md` in `test-app/`: both Factory asset sets remain available, Factory checks preserve active Spec Kit integration, and guidance limits provider changes to accepted feature boundaries; do not invoke a switch and record exact checks and limitations in `specs/020-multi-provider-factory/stories/us-003/qa.md`.
- [x] T033 [US3] Have Code Reviewer inspect the revised US3 changes, clarified acceptance criteria, and QA evidence; record the verdict and findings in `specs/020-multi-provider-factory/stories/us-003/review.md`.
- [x] T034 [US3] Record actual changes, feature-boundary behavior, approximate size, QA/review results, limitations, and readiness status in `specs/020-multi-provider-factory/stories/us-003/summary.md`; stop for explicit owner acceptance.

**Parallel opportunity**: T028 and T029 can be prepared independently because they use separate test modules. Factory QA verifies boundary guidance and preservation without running a native switch.

---

## Phase 6: User Story 4 - Upgrade and verify provider support (Priority: P2)

**Goal**: Preserve installed provider assets and customizations through managed-file refresh, verify package/distribution completeness, and report provider compatibility only when supported by evidence.

**Independent Test**: With US1-US3 accepted, build wheel and sdist, test refresh and additive provider installation in disposable repositories, inspect exact package allowlists, and complete available live-provider checks; report unavailable runtime checks as incomplete.

### Tests for User Story 4

- [x] T035 [P] [US4] Add refresh and recovery-only upgrade regression checks in `tests/unit/test_refresh.py` and `tests/unit/test_upgrade.py` for cumulative provider assets, retained manifest entries, customization handling, no implicit provider addition, and unchanged disabled automatic-upgrade behavior.
- [x] T036 [P] [US4] Extend wheel/sdist inventory and source-to-package checks in `tests/unit/test_public_package.py`.
- [x] T037 [P] [US4] Extend published-distribution and refresh workflow checks for all provider assets in `tests/integration/test_public_distribution.py` and `tests/integration/test_refresh_workflow.py`.

### Implementation for User Story 4

- [x] T038 [US4] Update managed-file refresh behavior in `src/specfactory/refresh.py` to refresh validated installed provider assets without deleting prior provider files or silently overwriting customizations; retain disabled, recovery-only `upgrade` behavior.
- [x] T039 [US4] Update `README.md` to distinguish additive provider installation, refresh of already-installed assets, and the disabled recovery-only automatic-upgrade path.
- [x] T040 [US4] Run `python -m unittest tests.unit.test_refresh tests.unit.test_public_package tests.integration.test_refresh_workflow tests.integration.test_public_distribution` against `tests/unit/test_refresh.py`, `tests/unit/test_public_package.py`, `tests/integration/test_refresh_workflow.py`, and `tests/integration/test_public_distribution.py`; build and inspect the wheel and sdist using the repository's existing distribution workflow.

### Acceptance and checkpoint for User Story 4

- [x] T041 [US4] Have QA Engineer exercise `stories/us-004/quickstart.md` in disposable install targets and `test-app/` for authorized live-provider checks; record distribution, refresh, runtime, and unavailable-check evidence in `specs/020-multi-provider-factory/stories/us-004/qa.md`.
- [x] T042 [US4] Have Code Reviewer inspect the actual US4 diff, approved criteria, and QA evidence; record the verdict and findings in `specs/020-multi-provider-factory/stories/us-004/review.md`.
- [x] T043 [US4] Record actual changes, approximate size, package/refresh evidence, QA/review results, known limitations, and readiness status in `specs/020-multi-provider-factory/stories/us-004/summary.md`.

**Parallel opportunity**: T035-T037 can be authored in parallel because they use separate test modules. Refresh implementation, distribution inspection, and live provider-runtime checks must follow their respective prerequisites.

---

## Phase 7: Polish and Cross-Cutting Verification

**Purpose**: Verify the complete approved feature and reconcile cross-story evidence without creating a parallel progress record.

- [x] T044 Run the full `unittest` suite and end-to-end checks in `specs/020-multi-provider-factory/quickstart.md`; append actual final cross-story results and any limitations to `specs/020-multi-provider-factory/stories/us-004/qa.md` and `specs/020-multi-provider-factory/stories/us-004/summary.md`.

---

## Dependencies and Execution Order

### Phase dependencies

- **Setup (Phase 1)**: Existing tooling is used; no setup tasks.
- **Foundational (Phase 2)**: T001-T004 establish and verify canonical shared assets; they block all user stories.
- **US1 (Phase 3)**: Starts after Phase 2 and delivers provider-mode installation with the required native role and skill assets.
- **US2 (Phase 4)**: Starts only after US1 is complete and explicitly accepted.
- **US3 (Phase 5)**: Starts only after US2 is complete and explicitly accepted.
- **US4 (Phase 6)**: Starts only after US3 is complete and explicitly accepted.
- **Polish (Phase 7)**: Runs after all accepted stories; it does not substitute for any story checkpoint.

### User story dependencies

- **US1 (P1)**: Depends on the shared policy/asset generator foundation.
- **US2 (P1)**: Depends on accepted US1 installation and provider-asset grouping; verifies live behavior and policy consistency rather than creating the first provider profiles.
- **US3 (P1)**: Depends on accepted US1 and US2; both native Factory adapters and accepted-feature boundary guidance must be available.
- **US4 (P2)**: Depends on accepted US1-US3; distribution/readiness inventories and provider-boundary documentation must agree.

### Within each user story

- Add or extend regression tests before implementation tasks.
- Run focused tests before manual acceptance.
- QA Engineer verifies the story independently; Code Reviewer inspects the actual final change and QA evidence.
- Any correction affecting acceptance repeats affected QA checks and obtains focused re-review.
- Write story `summary.md` only after actual work/evidence exists. Do not report readiness as owner acceptance.
- Stop after each story and wait for explicit owner acceptance before starting the next story.

### Parallel opportunities

- T005-T010: independent US1 CLI, installer, readiness, workflow, profile, and skill test modules.
- T015-T016: independent US1 provider-native role directories.
- T023: US2 policy consistency assertions in the already-created profile tests.
- T028-T029: independent US3 test modules.
- T035-T037: independent US4 refresh, package, and distribution test modules.
- Do not parallelize across story checkpoints. Do not run Spec Kit integration switching as Factory QA.

## Parallel Execution Examples

### User Story 1

T005 (`tests/unit/test_public_cli.py`), T006 (`tests/unit/test_installer.py`), T007 (`tests/unit/test_readiness_check.py`), T008 (`tests/integration/test_install_workflow.py`), T009 (`tests/unit/test_agent_profiles.py`), and T010 (`tests/unit/test_factory_retro_skill.py`) can be prepared in parallel. Implementation waits for the relevant regression tests.

### User Story 2

T023 (`tests/unit/test_agent_profiles.py`) validates shared policy coverage across the already-installed provider adapters before live workflow checks.

### User Story 3

T028 (`tests/unit/test_public_cli.py`) and T029 (`tests/integration/test_install_workflow.py`) can be prepared independently. T032 checks the owner-operated feature-boundary workflow without running a native switch.

### User Story 4

T035 (`tests/unit/test_refresh.py`, `tests/unit/test_upgrade.py`), T036 (`tests/unit/test_public_package.py`), and T037 (`tests/integration/test_public_distribution.py`, `tests/integration/test_refresh_workflow.py`) can be prepared in parallel.

## Implementation Strategy

### MVP first

1. Complete the shared-asset foundation (Phase 2).
2. Implement and independently verify US1 provider-mode installation.
3. Stop at the US1 checkpoint and obtain explicit owner acceptance before US2.

### Incremental delivery

Proceed US1 → US2 → US3 → US4 in the approved dependency order. Each story must pass its own tests, guide, QA, and review before it is presented for owner acceptance. A passing check or readiness report does not authorize the next story.

### Scope constraints

- Support only Copilot and Claude Code.
- Keep Copilot-only as the default and provider installs additive.
- Keep workspace provider modes unchanged (Copilot-only); Claude/Both workspace modes are deferred.
- Limit provider changes to the boundary after feature acceptance; the owner may use Spec Kit's native switch before the next feature. Factory agents and installer commands do not invoke the switch or claim mid-feature continuation.
- Do not add a provider orchestrator, a new runtime dependency, or automatic upgrade behavior.
