# US-004 Checkpoint Summary

**Status: RELEASED.** The owner explicitly authorized release after readiness was confirmed. Feature 020 was published as v0.2.8 on 2026-12-11 UTC; the final local tests, package verification, representative live checks in both provider CLIs, and Code Review pass are recorded below.

## Approved behavior

US-004 preserves previously installed provider assets and customizations during refresh, verifies package/distribution completeness, and reports compatibility only when supported by evidence. Refresh updates only validated assets recorded in the install manifest; adding another provider remains an explicit `specfactory init --provider ...` operation. Automatic `upgrade` remains disabled and recovery-only. The owner-approved plan is dated 2026-12-09; US-003's accepted-feature boundary clarification is dated 2026-12-11.

## Actual changes

- Updated `src/specfactory/refresh.py` to inspect the full bundled provider inventory while applying refresh only to validated manifest-recorded assets. Unrecorded absent provider assets are not added; unknown occupied destinations remain protected.
- Added refresh unit/workflow coverage for provider-specific refresh, retained manifest history, customization protection, and no implicit provider addition.
- Updated upgrade test fixtures so standard repositories exercise Both-provider state while workspace fixtures remain Copilot-only and operate on their installed manifest inventory. No production upgrade behavior changed.
- Added a published-wheel Both-provider inventory/install check. Existing exact package inventory and source-to-package checks in `tests/unit/test_public_package.py` were verified but not changed for this story.
- Updated `README.md` to distinguish additive provider installation, manifest-recorded refresh, and recovery-only upgrade.
- Corrected the stale US-004 guide/plan approval note to match the owner-approved plan and the recorded US-003 scope clarification.
- Corrected the T044 requirements-discovery semantic test to assert safeguards against the canonical shared skill, retaining package parity checks.
- Updated root Copilot/Claude instruction and rule files and both local `factory-handoff` copies to match canonical rendered behavior. These were limited local-file updates; the generator was not used to overwrite root configuration.
- Recorded QA and Code Review evidence in the story artifacts.

Approximate size: Engineer reported about 90 lines added and 15 adjusted across implementation, tests, and documentation; generated assets: none. This is an estimate and excludes earlier dirty changes and checkpoint artifacts.

## Changed paths

- `src/specfactory/refresh.py`
- `tests/unit/test_refresh.py`
- `tests/integration/test_refresh_workflow.py`
- `tests/unit/test_upgrade.py`
- `tests/integration/test_public_distribution.py` — already dirty at story start; only the US-004 Both-provider distribution hunk is attributed here
- `tests/unit/test_requirements_discovery.py` — T044 semantic-assertion target correction; the broader pre-existing test diff is not attributed here
- `.github/instructions/software-factory.instructions.md` — local shared-policy parity update
- `.claude/rules/software-factory.md` — local shared-policy parity update
- `.github/skills/factory-handoff/SKILL.md` — provider-neutral delegation wording aligned with canonical skill
- `.claude/skills/factory-handoff/SKILL.md` — provider-neutral delegation wording aligned with canonical skill
- `README.md` — already dirty at story start; only the US-004 refresh/upgrade documentation updates are attributed here
- `specs/020-multi-provider-factory/plan.md`
- `specs/020-multi-provider-factory/stories/us-004/quickstart.md`
- `specs/020-multi-provider-factory/stories/us-004/qa.md`
- `specs/020-multi-provider-factory/stories/us-004/review.md`
- `specs/020-multi-provider-factory/stories/us-004/summary.md`
- `specs/020-multi-provider-factory/tasks.md`

`tests/unit/test_public_package.py` was inspected and tested but not changed during US-004. The repository was already dirty before this story; prior changes were preserved. The release commit `3f3d3d57c58b87e3a708b9e651e6e74ac9ee18e8` includes the approved Feature 020 implementation, artifacts, tests, and release documentation.

The four root provider files were untracked before this correction and remain local files. T044 generated no new asset files. The added/adjusted lines for the T044 correction and local parity updates were not separately counted.

## Verification

| Check | Expected | Actual |
|---|---|---|
| `python -m unittest tests.unit.test_refresh tests.unit.test_public_package tests.integration.test_refresh_workflow tests.integration.test_public_distribution` | T040 refresh, package, integration, and distribution checks pass. | Exit 0; 120 tests passed. |
| `python -B -m unittest tests.unit.test_upgrade` | Recovery-only upgrade behavior remains intact. | Exit 0; 70 tests passed, 1 skipped. |
| `python -B -m unittest tests.unit.test_upgrade.UpgradeCliTests.test_automatic_upgrade_does_not_dispatch_or_prompt` | Disabled automatic upgrade does not dispatch or prompt. | Exit 0; 1 test passed. |
| `python -B -m unittest tests.unit.test_installer.WorkspaceInstallTests.test_workspace_rejects_non_copilot_provider_modes_before_writes` | Claude/Both workspace selections refuse before writes. | Exit 0; 1 test passed. |
| `python -B -m unittest discover -s tests -t .` | Full cross-story local test suite passes for the v0.2.8 release candidate. | Final post-version-bump run: exit 0; 748 tests in 685.355s, 7 skipped. |
| `python -B -m unittest tests.integration.test_install_workflow` | Provider installation workflow regressions pass. | Exit 0; 20 tests passed. |
| `python -B -m unittest tests.unit.test_requirements_discovery tests.unit.test_provider_asset_generation` | Canonical semantic safeguards and generated provider-asset parity pass. | Exit 0; 15 tests passed (11 + 4). |
| Renderer-based root/package parity | Root and packaged Copilot/Claude shared assets match canonical rendered outputs. | Independent QA: exit 0; 16/16 files matched. |
| `uv build --offline --wheel --sdist --require-hashes --build-constraint .\\build-constraints.txt --out-dir C:\\Users\\matt\\AppData\\Local\\Temp\\specfactory-v0.2.8-candidate-20261212 .` | Build v0.2.8 wheel and sdist offline without publication. | Exit 0; both v0.2.8 artifacts created. |
| Exact archive inventory and source-byte comparison | Both archives match explicit allowlists and contain the exact approved bundle assets. | PASS: 34 wheel members, 35 sdist members, and 24/24 assets in each archive matched source bytes. |
| Rebuild wheel from sdist | Extract the sdist outside the checkout and build a wheel offline. | PASS: rebuilt wheel member set and every member's bytes matched the candidate wheel. |
| Candidate SHA-256 | Record hashes of exact release artifacts. | Wheel `17be08cfdf68504f8de910f9619c14552ad42e8f5795e38a82cbc9de8d72c25d`; sdist `2ba742e024b932a6d5b3409ff9bc50699ee5d244c98e1ca01934bfca4c1bf5f6`. |
| Build environment | Record Python, uv, OS, and architecture. | Python 3.11.0; uv 0.12.13; Windows 10 (`10.0.26300`), AMD64. |
| Refresh/provider disposable fixtures | Refresh only recorded assets; preserve history/customizations; no implicit provider addition; Both inventory accurate. | Six fixture tests passed; the corrected workspace test passed separately. The initial combined command had a unittest selector error, preserved in `qa.md`. |
| `git diff --check` | No whitespace errors in tracked changes. | Independent QA: exit 0, no output. Untracked files are not checked by this command. |
| Live Copilot/Claude workflow checks | Verify representative role invocation, delegation, approval handling, and remediation in actual runtimes. | Both providers invoked Factory Lead and delegated specialists; both Leads refused simulated premature advancement. Each provider also completed bounded Engineer remediation in a disposable target; the test passed afterward. Full detail and limitations are in `qa.md`. |

An alternate `python -m build --no-isolation --outdir <temporary-directory> .` attempt could not run because the local Hatchling backend was unavailable. No dependency was installed; the repository's existing offline `uv build` workflow succeeded. No Spec Kit integration switch or `--force` was performed. The two new disposable Engineer targets under `test-app/` were removed after use; existing targets were left unchanged. The later release commit, tag, and publication are recorded below.

## QA and review

- **QA: PASS WITH LIMITATIONS.** Full and focused test suites, final offline build and archive parity passed. Both providers completed representative native role/delegation/approval/remediation checks. No live Spec Kit integration switch was performed; see `qa.md` for evidence, costs, and limitations.
- **Code Review: PASS for the supplied tracked diff.** No actionable finding remains. No clean pre-story baseline was available, so origin attribution for pre-existing dirty changes remains unknown; see `review.md`.
- **Owner authorization:** The user explicitly authorized publication of the verified v0.2.8 candidate. A separate story-acceptance statement was not recorded.

## Outstanding work and limitations

- Provider runtime checks are representative, not exhaustive. No live Spec Kit integration switch was performed, and none is claimed.
- The already-dirty worktree prevented confident attribution of pre-existing changes to US-004; this does not change the PASS verdict on the supplied tracked diff.
- GitHub release: [Spec Factory v0.2.8](https://github.com/mattjohns92/spec-factory/releases/tag/v0.2.8), tag commit `3f3d3d57c58b87e3a708b9e651e6e74ac9ee18e8`. Both downloaded release assets matched the recorded candidate hashes.

T035-T044 are recorded complete. Feature 020 is released as v0.2.8. No Spec Kit integration switch was performed as part of this release.
