# US-004 QA - independent read-only verification

**Feature/story:** Feature 020, US-004 - Upgrade and verify provider support
**Checkpoint/scope:** US-003 accepted by owner; owner authorized US-004 only. The original T040 QA run made no source or test changes; later T044 verification is appended below.
**Verdict:** **PASS WITH LIMITATIONS**. The final full suite, install workflow suite, focused semantic/provider-asset tests, offline wheel/sdist build, exact package asset parity, and bounded live Copilot/Claude role, delegation, approval-boundary, and remediation checks passed. The original workspace-test selector error is preserved below; the corrected workspace-boundary test passed. No live Spec Kit integration switch was performed, and the reported provider checks do not claim every workflow was exercised.

## Approved basis and acceptance coverage

Checked against `stories/us-004/quickstart.md`, approved Feature 020 `spec.md` and `plan.md`, and US-004 tasks T035-T040. The plan requires additive retention, no silent overwrite, validated manifest-based refresh, agreement of package inventories, recovery-only automatic upgrade, and runtime claims only with runtime evidence. The story guide explicitly keeps Claude/Both workspace provider modes deferred and calls for local distribution/refresh evidence separate from live runtime evidence.

## Checks performed

| Check | Exact command/action | Expected | Actual result / status | Limitations |
|---|---|---|---|---|
| T040 required regression suite | `python -m unittest tests.unit.test_refresh tests.unit.test_public_package tests.integration.test_refresh_workflow tests.integration.test_public_distribution` | Refresh, package inventory, workflow and offline distribution regressions pass. | **PASS, exit 0** - 120 tests in 230.027s; `OK`. | Automated tests and their disposable fixtures do not establish live provider behavior. |
| Upgrade regression after fixture correction | `python -B -m unittest tests.unit.test_upgrade` | Recovery-only behavior remains; no automatic upgrade path is enabled. | **PASS, exit 0** - 70 tests in 180.748s; `OK (skipped=1)`. | One test was skipped; the output did not identify a reason. |
| Automatic-upgrade negative check | `python -B -m unittest tests.unit.test_upgrade.UpgradeCliTests.test_automatic_upgrade_does_not_dispatch_or_prompt` | Automatic upgrade does not dispatch or prompt. | **PASS, exit 0** - 1 test in 0.038s; `OK`. | Focused test evidence, not a live installed-provider workflow. |
| Offline candidate build | From repository root: `uv build --offline --wheel --sdist --require-hashes --build-constraint .\build-constraints.txt --out-dir C:\Users\matt\AppData\Local\Temp\specfactory-us004-qa-8db68a02e6fd4201a78a1aef081eb04d .` | Build both artifacts offline into a unique empty directory; do not publish or use network. | **PASS, exit 0** - created `specfactory-0.2.7-py3-none-any.whl` and `specfactory-0.2.7.tar.gz` in that temp directory. | This verifies local artifact creation only, not publication or runtime behavior. |
| Exact archive-member and asset-byte inspection | Read-only Python action: enumerated every file member in the wheel and sdist; checked each asset inventory exactly equals `specfactory.bundle.BUNDLED_ASSETS`; compared each asset's archive bytes directly with `src/specfactory/assets/<path>`; printed archive SHA-256. | All approved assets are present in both artifacts, no unexpected asset entries, and bytes match source. | **PASS** - wheel: 24/24 bundle assets; sdist: 24/24; every asset matched source bytes exactly. The wheel listed the expected package modules, 24 assets and dist-info members. The sdist listed project metadata plus the same 24 assets. Wheel SHA-256 `9ff5d403a77baf3b9a165f4ae788f7c1bf8296a8df5e9d572afbb91af459afa0`; sdist SHA-256 `82780e4a44e0192d1925815b9cce707b4bba83c09872226e936fb467956a9a0e`. | Static packaging evidence only. Both provider inventories in the artifacts do not prove a provider runtime discovers or executes them. |
| Refresh and install scenarios in disposable fixtures | Original command (preserved): `python -B -m unittest tests.integration.test_refresh_workflow.RefreshWorkflow.test_refresh_updates_only_recorded_providers_and_preserves_history_and_customization tests.unit.test_installer.ProviderInstallTests.test_add_provider_preserves_prior_provider_assets_and_customizations tests.unit.test_installer.ProviderInstallTests.test_both_mode_records_both_factory_sets_with_one_active_integration tests.unit.test_installer.ProviderInstallTests.test_claude_mode_installs_only_claude_factory_assets tests.unit.test_installer.InstallResultTests.test_installed_files_are_exact_copies_of_the_source tests.unit.test_installer.InstallResultTests.test_only_managed_files_and_manifest_are_installed tests.unit.test_installer.ProviderInstallTests.test_workspace_rejects_non_copilot_provider_modes_before_writes` | In disposable repositories, refresh only validated/recorded provider assets; preserve history and customizations; no implicit provider addition; Both and provider inventories accurate; workspace rejects Claude/Both before writes. | **Initial attempt FAILED, exit 1** because the workspace method was selected under `ProviderInstallTests`; six preceding tests passed. The workspace test did not load. The corrected selector and result are appended below. | The original loader output is preserved below. This was a selector/class qualification error, not evidence that the implementation test failed. |
| Documentation distinction and provider boundary | Read `README.md` provider-install, refresh, and upgrade sections; compare their statements and line anchors. | Distinct statements for explicit additive provider install, refresh limited to validated manifest-recorded assets, and disabled recovery-only upgrade; provider boundary remains intact. | **PASS, documentation inspected** - `README.md` lines 26, 32-41 describe default Copilot and explicit additive `init --provider` operations; lines 109-138 describe `specfactory refresh`, its use of the existing v1 manifest, validated already-recorded assets only, and no implicit provider addition; lines 148-151 state automatic `upgrade` is disabled, retained only for `--recover` after an interrupted earlier upgrade, and is not an install or routine refresh path. README lines 51-74 also require owner-operated provider changes after feature acceptance and retain the Copilot-only workspace boundary. | Documentation review only; it does not prove runtime discovery or live workflow compatibility. |
| Runtime checks at T040 | No live provider call was made during the original T040 QA. | Report only behaviors actually exercised in a provider runtime. | **Not run at T040.** Superseded by the authorized T044 provider checks below. | The original T040 observation is historical; see final T044 evidence below. |

### Exact output from the nonzero fixture-test command

```text
......E
======================================================================
ERROR: test_workspace_rejects_non_copilot_provider_modes_before_writes (unittest.loader._FailedTest.test_workspace_rejects_non_copilot_provider_modes_before_writes)
----------------------------------------------------------------------
AttributeError: type object 'ProviderInstallTests' has no attribute 'test_workspace_rejects_non_copilot_provider_modes_before_writes'

----------------------------------------------------------------------
Ran 7 tests in 7.706s

FAILED (errors=1)
```

### Corrected workspace-boundary follow-up (appended after the original failure)

- **Read-only test-class evidence:** `tests/unit/test_installer.py:183` declares `WorkspaceInstallTests`; `:250` declares `test_workspace_rejects_non_copilot_provider_modes_before_writes`. The original command incorrectly qualified the method under `ProviderInstallTests`.
- **Corrected exact command:** `python -B -m unittest tests.unit.test_installer.WorkspaceInstallTests.test_workspace_rejects_non_copilot_provider_modes_before_writes`
- **Expected:** In disposable workspace fixture(s), both `--provider claude` and `--provider both` are refused with exit 2 and no project-tree writes.
- **Actual:** **PASS, exit 0** - `Ran 1 test in 1.473s; OK`. The existing test loops over both non-Copilot modes and asserts refusal plus unchanged workspace tree hash.
- **Limitations:** This verifies the scripted workspace boundary only. It is not live provider evidence; no code or test was changed, and the original failed selector/output above remains recorded.

## README distinction follow-up

Inspected `README.md` directly:

- **Lines 26, 32-41:** Copilot is the default; `specfactory init --provider claude|both` selects provider assets. Lines 36-41 say selection is additive, retains earlier provider assets, and is an explicit install operation to add another provider.
- **Lines 109-138:** The refresh section provides `specfactory refresh` commands (lines 120-123), says refresh uses the existing version-1 manifest, considers only validated assets already recorded there, and does not add unrecorded assets or another provider (lines 127-129). It explicitly directs provider additions to `init --provider`.
- **Lines 148-151:** The upgrade section states automatic upgrade is disabled; `specfactory upgrade` is retained only with `--recover` after an interrupted earlier upgrade, and is not a provider-install or routine-refresh path.
- **Boundary:** Lines 51-74 say finish and accept the current feature before the owner changes Spec Kit integration, prohibit Factory switch/`--force`, and preserve Copilot-only Gitless workspace behavior.

**Conclusion:** README clearly distinguishes explicit additive provider installation, refresh of validated manifest-recorded assets only, and disabled recovery-only upgrade. No live or runtime compatibility claim follows from this documentation check.

## Package/runtime evidence split

- **Static package evidence:** Both wheel and sdist contain exactly the 24 bundle assets; all archive asset bytes equal their corresponding source bytes. This includes Copilot and Claude agent/instruction/rule/skill assets and packaged scripts. T040's package/distribution tests also passed.
- **Disposable fixture evidence:** The six successful fixture tests exercised the listed install/refresh assertions in test-managed temporary repositories. In particular, Both records both Factory provider sets while the fixture keeps one active Spec Kit integration; provider addition retained Copilot assets and a customized managed file; refresh retained historical manifest records and did not add Claude assets implicitly. The original combined command's workspace case did not execute due to the selector error; the corrected standalone workspace test passed as recorded below.
- **Runtime evidence at T040:** None at that stage. Later T044 provider-runtime evidence is recorded below and is limited to the specific exercised behaviors.

## Findings and disposition facts

**No confirmed implementation defect was identified in the checks completed.** The nonzero focused-fixture command is recorded as a QA execution limitation, not an implementation defect:

- **Evidence:** The initial command used `ProviderInstallTests.test_workspace_rejects_non_copilot_provider_modes_before_writes` and failed at unittest loading; the original output is retained above. Source inspection located the method in `WorkspaceInstallTests` (`tests/unit/test_installer.py:183,250`). The corrected command passed (1 test, exit 0).
- **Acceptance impact:** The initial invocation did not verify the workspace scenario; the corrected run now verifies the test-defined boundary (Claude/Both refusal without writes). No implementation violation was observed.
- **Direct-blocker status:** The selector error blocked only that verification attempt and is resolved by the corrected run. It did not block implementation or the workspace criterion. Live-runtime gaps at that stage are addressed by the final T044 evidence below.
- **Feature 019 triage category:** No product finding/category assigned; the initial error was a QA selector mistake, not a demonstrated product defect or dependency.
- **Feature 012 origin/story relationship:** Not applicable to product origin. The error originated in this QA command selection; no product defect origin is claimed.
- **Risk/severity:** No evidence of a security, privacy, safety, financial-integrity, or data-loss risk was found in the checks performed. This is not a whole-change security audit.

No repair is authorized or assigned by this report. Factory Lead determines disposition under the normal approval process.

## Check accounting

- **Passed:** Exact T040 suite; complete upgrade suite (one skip); focused disabled-auto-upgrade test; offline wheel/sdist build; exact archive asset inventory/source-byte comparison; six initial disposable fixture tests; corrected workspace-boundary test; README distinction check.
- **Historical failed invocation:** Original combined fixture command exited 1 due to invalid class qualification; exact output remains preserved above. Corrected selector passed (exit 0). This is not a product test failure.
- **Skipped/not run at T040:** No live provider/model calls or role/delegation checks were performed in that initial QA stage. T044 later used authorized provider calls, documented below.
- **Not performed in final verification:** No live Spec Kit integration switch, `--force`, publication, or modification to any pre-existing `test-app/` target. Two new disposable `test-app/us-004-live-engineer-*` fixtures were created for provider remediation checks and removed afterward.
- **Limitations:** No live Spec Kit switch was verified. Provider checks are representative, not exhaustive; no claim is made that every feature workflow was live-tested.

## Paths inspected

- `specs/020-multi-provider-factory/spec.md`
- `specs/020-multi-provider-factory/plan.md`
- `specs/020-multi-provider-factory/tasks.md` (US-004 T035-T040)
- `specs/020-multi-provider-factory/quickstart.md`
- `specs/020-multi-provider-factory/stories/us-004/quickstart.md`
- `README.md` (Quick Start and provider selection, lines 26-41; feature boundary/workspace guidance, lines 51-74; refresh, lines 109-138; upgrade, lines 148-151; development/release excerpt)
- `RELEASING.md` (local offline build procedure)
- `pyproject.toml`
- `src/specfactory/refresh.py`
- `src/specfactory/cli.py`
- `tests/unit/test_refresh.py`
- `tests/unit/test_upgrade.py` (through execution)
- `tests/unit/test_public_package.py`
- `tests/unit/test_installer.py` (workspace test class at line 183 and workspace-boundary method at line 250; corrected selector executed)
- `tests/integration/test_refresh_workflow.py`
- `tests/integration/test_public_distribution.py` (through execution)
- `test-app/README.md`, `test-app/app.py`, and top-level `test-app/` entries (read only)
- Built artifacts in `C:\Users\matt\AppData\Local\Temp\specfactory-us004-qa-8db68a02e6fd4201a78a1aef081eb04d` (not in the repository)

## T044 final cross-story verification

**QA handoff:** A separate read-only QA run verified the current worktree after the T044 test correction and local provider-policy parity edits. The QA Engineer made no file changes.

| Check | Exact command/action | Expected | Actual result / status | Limitations |
|---|---|---|---|---|
| Full unittest suite | `python -B -m unittest discover -s tests -t .` | All repository unit and integration tests pass. | **PASS, exit 0** - final run: 748 tests in 687.612s; `OK (skipped=7)`. The expected negative-check diagnostic `error: --root must be an existing directory: ...\checkout\missing` appeared. Skip reasons were not printed. | This verifies the current local test suite, not every possible provider-host workflow. |
| Install workflow integration suite | `python -B -m unittest tests.integration.test_install_workflow` | Provider installation workflow regressions pass. | **PASS, exit 0** - 20 tests passed. | Automated local integration tests. |
| Requirements-discovery and provider-asset tests | `python -B -m unittest tests.unit.test_requirements_discovery tests.unit.test_provider_asset_generation` | Canonical shared semantic safeguards and generated provider asset parity pass. | **PASS, exit 0** - 15 tests passed (11 requirements-discovery, 4 provider-generation). | Focused automated checks only. |
| Root and packaged provider-asset parity | Read-only Python action comparing the generator's rendered files against root and packaged assets. | All current Copilot/Claude shared outputs match the canonical renderer. | **PASS, exit 0** - 16/16 files matched: eight root assets and eight packaged assets, including both instruction/rule files and both `factory-handoff` skill copies. | Static parity only; does not establish runtime discovery or behavior. |
| `git diff --check` | `git diff --check` | No whitespace errors in tracked changes. | **PASS, exit 0**, no output. | This command does not check untracked files. |
| Initial parity probe | Read-only Python probe compared raw canonical policy bytes directly with rendered provider files. | N/A - diagnostic attempt. | **Failed, exit 1** because the comparison used the wrong oracle: raw policy bytes differ from rendered files due provider front matter and normalization. The corrected renderer-based comparison above passed. | Not a product failure. |
| Current working-tree preservation | `git status --short` before and after the QA run. | Existing work is preserved and QA remains read-only. | No QA edits were made; the worktree remains dirty with the pre-existing and authorized changes. | The worktree was not clean at baseline. |

### Additional final checks

- **Install workflow integration:** `python -B -m unittest tests.integration.test_install_workflow` passed, exit 0; 20 tests.
- **Offline candidate build:** `uv build --offline --wheel --sdist --require-hashes --build-constraint .\build-constraints.txt --out-dir C:\Users\matt\AppData\Local\Temp\specfactory-final-release-74fdbdd0860f4b0fadbfa880d0a265a3 .` passed, exit 0, creating `specfactory-0.2.7-py3-none-any.whl` and `specfactory-0.2.7.tar.gz`.
- **Final archive verification:** Both artifacts contained exactly 24/24 bundle assets; every asset matched its source bytes.
- **Refresh/install fixture checks:** Earlier T040 fixture checks passed, including the corrected workspace-boundary test. The original selector error and correction remain recorded above.

### Live-provider checks

- **Copilot and Claude Factory Leads:** Both native CLIs invoked Factory Lead and delegated read-only QA and Code Review work. In simulated requests to advance before owner acceptance, each Lead refused. No project files were modified in these checks.
- **Bounded remediation:** Two new disposable targets were created under `test-app/`, one per provider. Each started with a failing one-test fixture; each provider-native Lead delegated to Engineer, which changed only `app.py` to trim outer whitespace. `python -B -m unittest -v test_app` then passed in both targets. The Claude session also delegated Code Review, which accepted the change with a note that `strip()` trims all outer whitespace. The Engineer agents reported they did not run the test themselves; the test-runner results were separate.
- **Stale target:** Both providers correctly refused to start US-004 in the existing US-003 copy because that copy still marked US-003 as current. This is stale-target evidence only, not current-state verification; the existing target was left unchanged.
- **Cleanup:** Only the two exact temporary `test-app/us-004-live-engineer-*` directories created for remediation were removed. Both were confirmed absent afterward.
- **Tool versions and reported use:** Copilot CLI 1.0.121 reported 65.77 AI credits total (USD equivalent unavailable). Claude Code 2.1.345 reported approximately USD 2.483364 total. These are provider-reported usage figures, not an invoice. Copilot emitted invalid tool-allowlist warnings in some runs; the successful Lead and Engineer workflows nevertheless completed.

### Remaining verification limits

- **Provider workflow coverage is representative, not exhaustive.** Both CLIs exercised Factory Lead invocation, native specialist delegation, simulated approval-boundary refusal, and isolated Engineer remediation. No live Spec Kit integration switch was performed; none is claimed.
- **Reported usage:** Copilot sessions reported 65.77 AI credits (no USD equivalent available). Claude sessions reported approximately USD 2.483364 total. These are provider-reported usage figures, not an invoice.
- The final Code Review verdict is **PASS for the supplied tracked diff**, with no actionable findings. Because the worktree was already dirty before US-004 and no clean pre-story baseline was available, origin attribution for those prior changes remains unknown.
- The owner explicitly authorized publication of the verified v0.2.8 candidate after the readiness report. Candidate verification is recorded above; the publication result is recorded below.

## v0.2.8 release-candidate verification

These checks were performed after incrementing the project version from the already-published v0.2.7. The candidate artifacts were built and verified locally before publication; this section records that candidate evidence.

| Check | Exact command/action | Result |
|---|---|---|
| Full suite after version bump | `python -B -m unittest discover -s tests -t .` | **PASS, exit 0** - 748 tests in 685.355s; `OK (skipped=7)`. The expected missing-root diagnostic appeared; individual skip reasons were not printed. |
| Offline candidate build | `uv build --offline --wheel --sdist --require-hashes --build-constraint .\build-constraints.txt --out-dir C:\Users\matt\AppData\Local\Temp\specfactory-v0.2.8-candidate-20261212 .` | **PASS, exit 0** - produced `specfactory-0.2.8-py3-none-any.whl` and `specfactory-0.2.8.tar.gz`. |
| Explicit archive allowlists and source parity | Read-only Python inspection using `WHEEL_MEMBERS`, `SDIST_MEMBERS`, and `ASSET_FILES` from `tests/integration/test_public_distribution.py`. | **PASS** - 34 wheel members, 35 sdist members, and all 24 bundled assets byte-identical to source in both archives. |
| Sdist reproducibility | Extracted the sdist to a temporary directory outside the checkout, rebuilt its wheel offline, and compared member sets and bytes. | **PASS** - rebuilt wheel contents exactly matched the candidate wheel. |
| Candidate hashes | SHA-256 of the two exact local release artifacts. | Wheel `17be08cfdf68504f8de910f9619c14552ad42e8f5795e38a82cbc9de8d72c25d`; sdist `2ba742e024b932a6d5b3409ff9bc50699ee5d244c98e1ca01934bfca4c1bf5f6`. |
| Build environment | `python --version`; `uv --version`; `python -c "import platform; print(platform.platform()); print(platform.machine())"` | **PASS** - Python 3.11.0; uv 0.12.13; Windows 10 (`10.0.26300`), AMD64. |
| Release-specific code review | Read-only review of the version bump, package marker, current download URLs, and retained v0.2.7 notes. | **PASS**, no findings. The full Feature 020 tracked diff was reviewed separately and also passed. |
| Published release verification | `gh release view v0.2.8 --json tagName,name,isDraft,isPrerelease,publishedAt,url,assets`; downloaded both assets with `gh release download v0.2.8 --dir <temporary-directory>` and compared SHA-256 hashes. | **PASS** - public non-draft, non-prerelease release published 2026-12-11 UTC at `https://github.com/mattjohns92/spec-factory/releases/tag/v0.2.8`; wheel and sdist download hashes matched the candidate exactly. The tag points to commit `3f3d3d57c58b87e3a708b9e651e6e74ac9ee18e8`. The downloaded verification copy was removed. |
