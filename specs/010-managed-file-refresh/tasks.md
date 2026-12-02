# Tasks: Managed-File Refresh

**Input**: Approved [specification](spec.md), [plan](plan.md), [data model](data-model.md), [CLI contract](contracts/cli.md), [research](research.md), and [verification guide](quickstart.md).

## Phase 1: Setup

- [X] T001 Confirm existing worktree baseline, packaged managed inventory, reusable installer and safety helpers in `src/specfactory/`, `scripts/`, and `tests/` without changing unrelated work.

## Phase 2: Foundational

- [X] T002 Add tests for trustworthy version-1 manifest interpretation, classifications, path boundaries, unknown ownership, and read-only previews in `tests/unit/test_refresh.py`.
- [X] T003 Implement minimal shared inspection and evidence-based classification using current packaged assets and existing conventions in `src/specfactory/` and applicable `scripts/` helpers.

## Phase 3: User Story 1 - Refresh Existing Installation (P1)

**Independent test**: Refresh ten recorded older managed files and install one new skill with one final confirmation, without manually moving the ten files; also test fresh and repeated refresh and Gitless child repositories.

- [X] T004 [US1] Add disposable ten-file plus one-skill, fresh, repeat and multi-child workspace coverage in `tests/integration/test_refresh_workflow.py`.
- [X] T005 [US1] Wire `specfactory refresh` and `--workspace`, preview, batch confirmation, safe new-file installation and recorded uncustomized updates in `src/specfactory/cli.py` and focused refresh helpers.
- [X] T006 [US1] Synchronize changed bundled scripts and inventories, and test installed-package behavior in `src/specfactory/assets/`, `src/specfactory/bundle.py`, and `tests/integration/test_public_distribution.py` as applicable.

## Phase 4: User Story 2 - Review Customizations and Ownership (P1)

**Independent test**: Review a customized recorded profile, keep it or explicitly replace it after backup, and verify custom files, ambiguous ownership, and model preferences are preserved or disclosed as specified.

- [X] T007 [US2] Add tests for customized diffs, batch keep/replace, unknown ownership, custom agents and skills, and safely preserved or highlighted model settings in `tests/unit/test_refresh.py` and `tests/integration/test_refresh_workflow.py`.
- [X] T008 [US2] Implement customization review and explicit selection, preserve identifiable model settings where safe, and explain ownership conflicts in `src/specfactory/` without modifying personal preferences.

## Phase 5: User Story 3 - Safe Recovery (P1)

**Independent test**: Decline a preview and simulate backup, replacement and metadata failures; verify no unauthorized write, preserved originals, exact failure paths and usable restoration.

- [X] T009 [US3] Add tests for declined or unavailable confirmation, verified backup and read-back failure, restoration, changed targets, manifest failures, interrupted state and partial results in `tests/unit/test_refresh.py` and `tests/integration/test_refresh_workflow.py`.
- [X] T010 [US3] Implement verified backups, conservative revalidation, truthful metadata and explicit partial failure reporting and recovery guidance in `src/specfactory/` and applicable existing helpers.

## Phase 6: Polish and Cross-Cutting Verification

- [X] T011 Document the refresh command, distinction from installation, conflict resolution and backup restoration in `README.md`.
- [X] T012 Run focused refresh, installer, upgrade, CLI and distribution regressions and record actual results in `specs/010-managed-file-refresh/quickstart.md` or the handoff.
- [X] T013 Ask QA Engineer to verify the actual implementation against `specs/010-managed-file-refresh/spec.md` and `specs/010-managed-file-refresh/plan.md`, including disposable acceptance cases.
- [X] T014 Ask Code Reviewer to independently review the actual final change against `specs/010-managed-file-refresh/spec.md` and `specs/010-managed-file-refresh/plan.md`; resolve actionable findings and obtain focused re-review after changes.
- [X] T015 Confirm task evidence, final scope and limitations in `specs/010-managed-file-refresh/tasks.md`, and present the result for owner acceptance.

## Verification Evidence and Limitations

- Final-source QA: `python -B -m unittest -v tests.unit.test_refresh tests.integration.test_refresh_workflow` passed 36 tests. Disposable checks also verified workspace children and their Git metadata unchanged, recovery from backups, and model-preference handling.
- Final-source offline distribution QA: `UV_OFFLINE=1` and `PYTHONDONTWRITEBYTECODE=1` with `python -B -m unittest -v tests.integration.test_public_distribution.BuildArtifactTests tests.integration.test_public_distribution.B1CleanWheelInstallTests.test_refresh_wheel_preserves_quoted_model_and_reports_retained_history tests.integration.test_public_distribution.B1CleanWheelInstallTests.test_refresh_uses_installed_wheel_and_preserves_preview` passed 16 tests. The selected wheel tests do not directly exercise the newly introduced inherited-model case; source-level tests do.
- Readiness and package QA passed 48 tests before the final model-handling-only fix. Full installer and upgrade regression modules passed in Engineer's earlier run (176 tests, 7 skipped), but were not rerun after final changes because their fixtures create commits.
- Engineer reported those earlier regression fixtures created commits in disposable repositories despite the no-commits instruction. The shared worktree was not committed. Subsequent checks did not create commits.
- The Code Reviewer identified model-preference and readiness issues that were fixed. Focused re-review of the supplied tracked diff and new implementation/test files found no new findings; test execution and effective read-only enforcement were not independently established by the reviewer. The tracked diff matched the supplied snapshot after review.
- At initial QA, real-terminal interaction and race-free behavior had not been verified. See the later terminal smoke evidence below; race-free behavior remains unverified. Specialist model identities were not exposed. Owner acceptance remains pending.

## Release Preparation (2026-12-02)

- A real Windows ConPTY smoke test passed using the current source CLI in a disposable Gitless workspace: nine recorded updates, one new packaged skill, one confirmation, verified backups, and unchanged child repositories and unrelated files.
- After the v0.2.3 candidate and documentation changes, `python -B -m unittest discover -s tests -t .` passed 598 tests with 9 skip records. Seven symlink cases lacked Windows privileges; two real-Specify fixture setups covering 18 cases were skipped to avoid unapproved upstream access.
- The final wheel and sdist were built offline with the documented hash-constrained command. Twelve archive checks passed on those candidate files, and the wheel rebuilt from the sdist had an identical SHA-256 hash.
- Candidate wheel SHA-256: `1dc0f233859b9f8fd41a64c999afc2e264a0b64f0cb94015e5da100712c9592c`.
- Candidate sdist SHA-256: `12128a761c577e507c0c42754d63669973bd0ee06a011459d3c92b5b031bf9ed`.
- The local and GitHub `v0.2.3` tag and GitHub release were absent when checked. No project commit, tag, or release was created; check again before publication. The candidate was built from uncommitted source and must be reconciled with the eventual approved release commit.

## Dependencies and Execution

- T001 precedes foundational work; T002 precedes T003. Shared path validation and evidence-based classification underpin all stories.
- Story 1 establishes the command and ordinary update; Stories 2 and 3 build on the same refresh flow and must be completed before delivery. Backup safety is mandatory even for the story 1 increment.
- Test tasks precede their corresponding behavior; tasks touching the same implementation or test files are sequential. Documentation and independently scoped QA preparation may proceed separately when they do not conflict with implementation, but final QA and review inspect the completed actual change.
- MVP demonstration is story 1 with all mandatory safety safeguards; final delivery includes all three P1 stories.
