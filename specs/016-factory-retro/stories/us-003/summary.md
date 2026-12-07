# US-003 Checkpoint — Owner Accepted with Limitation

**Feature:** 016 — Factory Retrospective Skill  
**Story:** US-003 — Make the skill available in application repositories  
**Status:** **Accepted by owner with the live-install verification limitation explicitly waived**

## Approved behavior and actual changes

The approved story distributes the manually invoked `factory-retro` skill through the existing Factory installation mechanism, while ensuring retrospective invocation only creates a new report and does not overwrite existing content. Distribution support is implemented and covered by tests. The required live application-repository exercise remains blocked.

Implementation changes were made in 10 tracked paths (**84 insertions, 9 deletions**):

- `README.md`
- `pyproject.toml`
- `src/specfactory/bundle.py`
- `scripts/check_factory_readiness.py`
- `src/specfactory/assets/scripts/check_factory_readiness.py`
- `tests/unit/test_installer.py`
- `tests/unit/test_readiness_check.py`
- `tests/unit/test_public_package.py`
- `tests/integration/test_public_distribution.py`
- `tests/integration/test_install_workflow.py`

The final implementation diff SHA-256 was `AD2F7E489ED1D3D27C5EBE06A043341D539CF42FF5BF00B063A4B4B566556654`. The source and bundled `factory-retro/SKILL.md` predated US-003 and were not edited in this story. Lead updated `specs/016-factory-retro/tasks.md` to record completed implementation and verification tasks and added this checkpoint plus `qa.md` and `review.md`.

Pre-existing work was preserved. In particular, `test-app/README.md`, `test-app/app.py`, `.factory/model-preferences.json`, and `tests/unit/test_test_app.py` had existing changes; no `test-app/` files were changed by this story.

## Checks and outcomes

- `python -m unittest tests.unit.test_installer tests.unit.test_readiness_check tests.unit.test_public_package` — **PASS**, exit 0; 215 tests, 6 skipped.
- `python -m unittest tests.integration.test_public_distribution tests.integration.test_install_workflow` — **PASS**, exit 0; 75 tests.
- `python -m unittest tests.unit.test_factory_retro_skill` — **PASS**, exit 0; 13 tests.
- `pyproject.toml` TOML parse — **PASS**, exit 0.
- Scoped `git diff --check` — **PASS**, exit 0.
- After the narrow readiness-message correction, targeted readiness tests — **PASS**, exit 0; 2 tests. Bundled/source parity test — **PASS**, exit 0; 1 test. Readiness-script hashes and bytes matched; scoped `git diff --check` — **PASS**, exit 0.
- QA verdict: **PARTIAL**. Package, readiness, installer, archive, and regression checks passed; see `qa.md` for exact commands, outputs, skipped checks, and limitations.
- Code Reviewer verdict: **PASS for the final implementation diff**, with no remaining finding. The reviewer noted that a distinct delegated context was not established; see `review.md` for this caveat and review evidence.
- Final combined regression command `python -m unittest tests.unit.test_factory_retro_skill tests.unit.test_installer tests.unit.test_readiness_check tests.unit.test_public_package tests.integration.test_install_workflow tests.integration.test_public_distribution` — **PASS**, exit 0; 303 tests ran, 6 skipped, in 522.247 seconds. The output included `error: --root must be an existing directory` from a negative-test case; the suite passed.

## Accepted limitation and outstanding evidence

The live installation attempt for T019 was blocked. The no-write command

```powershell
$env:PYTHONPATH='src'
python -m specfactory init --target 'C:\Users\matt\OneDrive\Desktop\Apps\spec-factory\test-app' --dry-run
```

exited **2** and refused the target because `test-app/` is inside the Factory checkout rather than a separate Git project root. `test-app/.git` and `test-app/.specify` are absent. The installer reported that no project changes were made. No Git root or Spec Kit setup was created, no dependencies were installed, and installer gates were not bypassed.

Consequently, supported installation in an application repository, Copilot discovery, normal `/factory-retro` invocation, report creation, before/after repository comparison, and the sentinel collision/no-overwrite exercise were **not performed**. Automated installer-conflict coverage does not verify report-file collision behavior. No report was created during this story.

On 2026-12-07, the owner explicitly accepted US-003 despite the missing live evidence, saying: “Just approve it and if its bugged we can fix it later.” This is owner acceptance of the story with the live verification limitation, not evidence that the blocked runtime behavior passed. No implementation defect is established; live invocation and report collision behavior remain unverified and may need follow-up if an issue is encountered.

## Findings, readiness, and next step

The initial review found a stale readiness success message after adding the third skill. It was corrected in both source and bundled scripts, covered by an exact-message test, and passed focused QA and review. No unresolved issue ID remains.

The owner accepted the story with the stated limitation. T019's live behavior remains unverified; no separate test-target setup was authorized or performed. T023's final focused regression suite passed. No further story progression is pending.
