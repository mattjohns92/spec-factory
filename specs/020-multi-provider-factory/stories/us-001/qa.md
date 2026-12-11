# US-001 QA Evidence — Feature 020

**Attempt:** Independent QA of the current worktree, 2026-12-09

**Approved basis:** `specs/020-multi-provider-factory/spec.md`, `plan.md`, `tasks.md`, and `stories/us-001/quickstart.md`; allocation honored: US-001 includes installable native provider roles/skills, while live runtime behavior belongs to US-002.

**Verdict:** **PARTIAL / BLOCKED — not verified.** Static checks that completed were positive, but the required T019 suite was interrupted and the manual acceptance cases were not run in their intended repositories. A Spec Kit initialization action was accidentally executed in the main repository after the fixture process lost its working-directory isolation. No code or plan repair was attempted.
**Runtime claims:** No live Copilot/Claude session or model call was made. No live-provider compatibility is claimed.

## Findings for Factory Lead

### QA-F01 — Main-repository Spec Kit initialization invalidated isolation

- **Supporting evidence:** Four concurrent actions were launched with `specify init --here --force --non-interactive --integration copilot|claude` while PowerShell remained at the repository root (`C:\Users\matt\OneDrive\Desktop\Apps\spec-factory`). Each `specify init` output identified that same root as `Working Path`; none ran from a fixture. The `claude` and `copilot` initialization commands returned exit status 0. Afterward, `git diff -- .specify/integrations/copilot.manifest.json` showed `installed_at` changed from `2026-11-24T02:17:41.042874+00:00` to `2026-12-09T07:15:47.008436+00:00`; `.specify/integrations/claude.manifest.json` appeared untracked. `specify integration status --json` then reported `default_integration: copilot`, `installed_integrations: [copilot]`, and no findings. The active integration therefore remained Copilot in that read-only status output, but an additional Claude manifest is present. The complete effects of the parallel initializations were not assessed.
- **Acceptance impact:** No US-001 product criterion was demonstrated to fail. However, the manual clean/additive/refusal-before-writes observations cannot be trusted as conducted in the intended fixtures; this directly blocks meaningful verification of those criteria.
- **Direct-blocker status:** **Yes for meaningful verification** of the manual US-001 cases. **No finding that implementation itself is directly blocked.**
- **Origin / story relationship (Feature 012):** The unintended manifest change is directly attributable to the QA commands (high confidence); it is a QA-action side effect, not evidence of a story-introduced product regression. The origin of any other incidental `.claude` files is not established because their exact pre-action contents were not inventoried.
- **Feature 019 triage:** **Critical risk** — an explicitly prohibited main-repository initialization changed Spec Kit manifest state. Lead should treat further main-repository install/init/switch activity as unsafe until the state and scope are assessed. No repair is authorized by this report.
- **Limitations:** No `specify integration switch` command was run. The active status still reports Copilot. No before-action hash/inventory for all `.specify` and `.claude` content exists, so effects beyond the manifest delta cannot be conclusively attributed or excluded.

### QA-F02 — Root-level provider assets exceed paths named in the approved implementation plan/tasks

- **Supporting evidence:** The initial worktree status already showed modified root `.github/agents/{architect,code-reviewer,engineer,factory-lead,qa-engineer}.agent.md` and untracked root `.github/instructions/` and `.claude/`. The approved plan's project structure and task path conventions identify packaged assets under `src/specfactory/assets/`; T014–T017 name the bundle, allowlists, and provider assets there. No task names root `.github/agents`, root `.github/instructions`, or root `.claude` as deliverables. The plan also says not to replace root `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, or user settings.
- **Acceptance impact:** No approved US-001 criterion is shown to fail solely because of these extra root paths; package/install acceptance requires the packaged asset set. Whether root-level changes are an intentionally approved dogfood setup is not established by the available plan/tasks.
- **Direct-blocker status:** **No direct technical blocker** to implementation or meaningful package verification established; this is an unresolved scope/approval discrepancy for Lead.
- **Origin / story relationship (Feature 012):** **Uncertain origin.** These paths were present in the worktree before QA began; comparison to HEAD establishes they differ from baseline, but not who added them or whether they were separately approved. No origin is inferred from impact or triage category.
- **Feature 019 triage:** **Optional improvement** if these are additional dogfood assets; they are not demonstrated as necessary for US-001 acceptance. Lead to determine disposition under the normal approval process.
- **Limitations:** QA did not modify these root paths. Their complete semantics and whether the owner approved them separately were not investigated.

## Checks performed

### Passed

| Check / exact command or action | Expected | Actual evidence | Exit |
|---|---|---|---:|
| `python --version` | Python 3.11+ | `Python 3.11.0` | 0 |
| `specify --version` | Specify CLI 1.0.6 | `specify 1.0.6` | 0 |
| `specify integration --help` | Inspect available commands without switching | Help listed `status`, `install`, `uninstall`, `switch`, etc.; no switch action was invoked by this command | 0 |
| `python -m unittest tests.unit.test_provider_asset_generation` | Canonical/generated asset checks pass | `Ran 2 tests ... OK` | 0 |
| `python scripts/validate_specialist_profiles.py` | Source profiles validate for Copilot and Claude | `Provider-native specialist profiles and shared assets are valid for Copilot and Claude.` | 0 |
| `python src/specfactory/assets/scripts/validate_specialist_profiles.py` | Packaged profiles validate for Copilot and Claude | Same success output as source validator | 0 |
| Git-root isolation probe, for each `test-app/provider-fixtures/{copilot-default,claude-only,both,additive}`: `git -C <case> rev-parse --show-toplevel` | Each root exactly equals its case path before install | All four emitted `CASE_ROOT_VERIFIED`; returned roots exactly matched their case paths | 0 each |
| `specify integration status --json` (read-only, main repository, after the incident) | Report active integration separately | JSON: `status=ok`, `default_integration=copilot`, `installed_integrations=[copilot]`, `missing_managed_files=0`, `modified_managed_files=0`, `findings=[]` | 0 |
| Cleanup of exact QA-created fixture directories | Remove only the four fixture paths created by this QA | Verified each root and that its only top-level entry was `.git`; removed the four exact case paths and then the empty parent. `Test-Path test-app/provider-fixtures` returned `False` | 0 |

### Failed / interrupted / unavailable

| Check / exact command or action | Expected | Actual evidence | Exit / status |
|---|---|---|---|
| Required T019: `python -m unittest tests.unit.test_public_cli tests.unit.test_installer tests.unit.test_readiness_check tests.integration.test_install_workflow tests.unit.test_agent_profiles tests.unit.test_factory_retro_skill` | Full US-001 regression suite completes | Started and emitted many progress dots plus `error: --root must be an existing directory: ...\checkout\missing` while still running. After discovering the main-repository isolation breach, the running process was stopped. No final unittest summary was obtained; the diagnostic cannot be classified as a test failure or expected negative result without the final summary. | **Interrupted; final exit unavailable; not passed** |
| `python -m specfactory --help; python -m specfactory init --help` | Inspect public CLI/default/provider interface | Both invocations reported `No module named specfactory`; the package is not installed in the selected Python environment. No project package installation was attempted. | 1 |
| Manual clean default / Claude / Both install, additive install, customization/conflict preservation, active-integration mismatch refusal-before-writes, and workspace-mode negative case | Each uses the intended isolated standard Git case and checks exact outputs/files | **Not performed.** The fixture roots were created and verified, but the subsequent `specify init` commands ran from the main repository, not those cases. No Factory installer command was run in any fixture. The four empty QA-created Git repositories were cleaned as described above. | Skipped / blocked |
| Build wheel/sdist and exact package allowlist-vs-bundle comparison | Distribution contains exactly the approved shared/native assets | `pyproject.toml` allowlists and `src/specfactory/bundle.py` were inspected and visibly enumerate Copilot and Claude roles, instruction/rule files, skills, and installer scripts. `python -m build --version` reported build 1.6.1. No wheel/sdist build or automated exact-set comparison was run. | Not run |
| Copilot/Claude runtime discovery, invocation, delegation, permission behavior, model cost, and workflow parity | Live runtime evidence | Intentionally not run: runtime behavior is US-002; no live sessions or potentially billable calls were authorized. | Unavailable by scope |

## Additional read-only interface and packaging probes

| Check / exact command or action | Expected | Actual evidence | Exit |
|---|---|---|---:|
| `specify init --help` | Inspect initialization options without running init | Help showed `--here`, `--force`, `--non-interactive`, and `--integration`; no action was taken by the help command itself | 0 |
| `python scripts/install_factory.py --help` | Inspect installer interface | Help showed `--target`, `--workspace`, `--provider {copilot,claude,both}`, and `--dry-run` | 0 |
| `python scripts/check_factory_readiness.py --help` | Inspect read-only readiness interface | Help showed optional `--root`; no readiness installation/write action was requested | 0 |
| `python -m build --version` | Confirm local build tool availability | `build 1.6.1 (C:\\Users\\matt\\AppData\\Local\\Programs\\Python\\Python311\\Lib\\site-packages\\build)`; this was a version probe, not a distribution build | 0 |
| Static inspection of `src/specfactory/bundle.py` and `pyproject.toml` | Check inventory mentions shared and provider-native assets | Both inspected listings enumerate Copilot and Claude agent, shared instruction/rule, and skill paths plus installer scripts. No exact automated set comparison was performed. A separate recursive asset listing command failed on a malformed path composition and was not retried. | Inspection only; listing attempt failed |
## Isolation incident: exact actions and observed result

The four fixture paths were created under the previously absent `test-app/provider-fixtures/`. Before any installation action, `git rev-parse --show-toplevel` returned the exact case path for all four repositories. The subsequent commands were invoked as four concurrent PowerShell actions without changing the current directory:

- `specify init --here --force --non-interactive --integration copilot`
- `specify init --here --force --non-interactive --integration claude`
- `specify init --here --force --non-interactive --integration copilot`
- `specify init --here --force --non-interactive --integration copilot`

Expected: respective disposable case directory. Actual: Specify output showed `Working Path C:\Users\matt\OneDrive\Desktop\Apps\spec-factory`. This violated the required isolation, so no additional tests/manual installs were started. The recorded `specify integration status --json` remained Copilot-active; no integration-switch command was used. Only the exact four empty fixture repositories created by this attempt were removed; no main-repository state was restored or edited after the incident.

## Plan/task scope observation

US-001 provider-native roles and skills are included per the owner-approved allocation and were inspected in the package tree/allowlists. The plan/tasks direct generated/packaged assets to `src/specfactory/assets/`, and do not list root `.github/agents`, `.github/instructions`, or `.claude` paths as implementation deliverables. Root-level changes were already present at QA start, so this is a scope-disposition question, not a QA repair request.

## Final changed-path inventory

The worktree was not clean at QA start. The following is the final observed `git status --short --untracked-files=all` inventory after cleanup and before this report was written. It is not a claim that QA caused every listed path. The `.specify` manifest delta is specifically evidenced above as an incident side effect. Most remaining paths were visible in the initial status; `.claude/` was initially reported as an untracked directory, so its individual children were not enumerated before the incident.

**Modified:**

- `.github/agents/architect.agent.md`
- `.github/agents/code-reviewer.agent.md`
- `.github/agents/engineer.agent.md`
- `.github/agents/factory-lead.agent.md`
- `.github/agents/qa-engineer.agent.md`
- `.specify/integrations/copilot.manifest.json` *(QA-side timestamp change)*
- `README.md`
- `pyproject.toml`
- `scripts/check_factory_readiness.py`
- `scripts/install_factory.py`
- `scripts/validate_specialist_profiles.py`
- `src/specfactory/assets/.github/agents/architect.agent.md`
- `src/specfactory/assets/.github/agents/code-reviewer.agent.md`
- `src/specfactory/assets/.github/agents/engineer.agent.md`
- `src/specfactory/assets/.github/agents/factory-lead.agent.md`
- `src/specfactory/assets/.github/agents/qa-engineer.agent.md`
- `src/specfactory/assets/scripts/check_factory_readiness.py`
- `src/specfactory/assets/scripts/install_factory.py`
- `src/specfactory/assets/scripts/validate_specialist_profiles.py`
- `src/specfactory/bundle.py`
- `src/specfactory/cli.py`
- `tests/integration/test_install_workflow.py`
- `tests/unit/test_agent_profiles.py`
- `tests/unit/test_factory_retro_skill.py`
- `tests/unit/test_installer.py`
- `tests/unit/test_public_cli.py`
- `tests/unit/test_readiness_check.py`

**Untracked:**

- `.claude/agents/architect.md`
- `.claude/agents/code-reviewer.md`
- `.claude/agents/engineer.md`
- `.claude/agents/factory-lead.md`
- `.claude/agents/qa-engineer.md`
- `.claude/rules/software-factory.md`
- `.claude/skills/factory-handoff/SKILL.md`
- `.claude/skills/factory-retro/SKILL.md`
- `.claude/skills/requirements-discovery/SKILL.md`
- `.claude/skills/speckit-analyze/SKILL.md`
- `.claude/skills/speckit-checklist/SKILL.md`
- `.claude/skills/speckit-clarify/SKILL.md`
- `.claude/skills/speckit-constitution/SKILL.md`
- `.claude/skills/speckit-converge/SKILL.md`
- `.claude/skills/speckit-implement/SKILL.md`
- `.claude/skills/speckit-plan/SKILL.md`
- `.claude/skills/speckit-specify/SKILL.md`
- `.claude/skills/speckit-tasks/SKILL.md`
- `.claude/skills/speckit-taskstoissues/SKILL.md`
- `.github/instructions/software-factory.instructions.md`
- `.specify/integrations/claude.manifest.json` *(appeared after the mis-targeted initialization; see QA-F01)*
- `factory-source/shared/factory-policy.md`
- `factory-source/shared/skills/factory-handoff/SKILL.md`
- `factory-source/shared/skills/factory-retro/SKILL.md`
- `factory-source/shared/skills/requirements-discovery/SKILL.md`
- `scripts/generate_provider_assets.py`
- `specs/020-multi-provider-factory/checklists/requirements.md`
- `specs/020-multi-provider-factory/contracts/cli.md`
- `specs/020-multi-provider-factory/contracts/provider-assets.md`
- `specs/020-multi-provider-factory/data-model.md`
- `specs/020-multi-provider-factory/plan.md`
- `specs/020-multi-provider-factory/quickstart.md`
- `specs/020-multi-provider-factory/research.md`
- `specs/020-multi-provider-factory/spec.md`
- `specs/020-multi-provider-factory/stories/us-001/quickstart.md`
- `specs/020-multi-provider-factory/stories/us-002/quickstart.md`
- `specs/020-multi-provider-factory/stories/us-003/quickstart.md`
- `specs/020-multi-provider-factory/stories/us-004/quickstart.md`
- `specs/020-multi-provider-factory/tasks.md`
- `src/specfactory/assets/.claude/agents/architect.md`
- `src/specfactory/assets/.claude/agents/code-reviewer.md`
- `src/specfactory/assets/.claude/agents/engineer.md`
- `src/specfactory/assets/.claude/agents/factory-lead.md`
- `src/specfactory/assets/.claude/agents/qa-engineer.md`
- `src/specfactory/assets/.claude/rules/software-factory.md`
- `src/specfactory/assets/.claude/skills/factory-handoff/SKILL.md`
- `src/specfactory/assets/.claude/skills/factory-retro/SKILL.md`
- `src/specfactory/assets/.claude/skills/requirements-discovery/SKILL.md`
- `src/specfactory/assets/.github/instructions/software-factory.instructions.md`
- `tests/unit/test_provider_asset_generation.py`

No issue IDs were available in the artifacts inspected; QA-F01 and QA-F02 are local report references only, not project issue records.

## QA retest — 2026-12-10

**Verdict:** **PASS for US-001 installation acceptance scenarios exercised.** The required T019 suite, generator parity/preservation tests, validators, and guarded disposable installation scenarios passed. This does not establish live Copilot or Claude runtime compatibility; runtime behavior is US-002.

### Checks and outcomes

| Check/action | Expected | Actual result | Exit/status |
|---|---|---|---|
| Inspect T019 Specify fixtures before running | Real-engine and integration setup use fresh temporary roots outside the workspace | Both relevant tests use `tempfile.mkdtemp()` and run Specify with `cwd` set to a temporary `template` directory under the OS temp root, outside the repository. | Passed |
| `python -m unittest tests.unit.test_public_cli tests.unit.test_installer tests.unit.test_readiness_check tests.integration.test_install_workflow tests.unit.test_agent_profiles tests.unit.test_factory_retro_skill` | Full required regression suite passes | `Ran 341 tests in 401.582s — OK (skipped=6)`. The `--root must be an existing directory: ...\checkout\missing` diagnostic occurred in the passing suite. Its `specify init --force` calls were confined to the verified temporary test fixtures. | Exit 0 |
| `python -m unittest tests.unit.test_provider_asset_generation` | Generated package outputs match canonical sources; root project files remain unchanged | `Ran 2 tests in 0.289s — OK`. Tests compare the checked-in generated package assets byte-for-byte to the canonical rendered outputs and exercise generation in a temporary tree while checking root-file preservation. The generator was not run against the repository. | Exit 0 |
| `python -B scripts/validate_specialist_profiles.py` and `python -B src/specfactory/assets/scripts/validate_specialist_profiles.py` | Source and packaged Copilot/Claude profiles validate | Both printed “Provider-native specialist profiles and shared assets are valid for Copilot and Claude.” | Exit 0 each |
| `git diff --check` | No whitespace errors | No output. | Exit 0 |
| `PYTHONPATH=<repo>\src python -m specfactory --help` and `python -m specfactory init --help` | Inspect source-tree Factory CLI without writes | Both displayed provider options. Each process used explicit `WorkingDirectory` under a verified disposable Git case; `PYTHONDONTWRITEBYTECODE=1` was set. | Exit 0 each |
| Create fresh Copilot, Claude, Both, and additive Specify projects | Each active integration is initialized in an empty disposable case without force | `specify init --here --non-interactive --integration copilot` succeeded for Copilot/Both/additive cases, and the same command with `--integration claude` succeeded for Claude-only. Each process ran with explicit child `WorkingDirectory` equal to the exact initially empty case; Git was initialized afterward and each root verified. | Exit 0 each |
| Default install: `python -m specfactory init --non-interactive --yes` with no provider flag | Default selects Copilot | 9/9 expected Copilot assets and 0/9 Claude assets. A dry-run reported Copilot installed and 10 managed paths unchanged. | Exit 0; passed |
| Claude-only: `python -m specfactory init --provider claude --non-interactive --yes` | Install Claude assets without changing the active integration | 9/9 Claude assets and 0/9 Copilot assets; readiness reported active Claude, profiles and manifest passed, and “ready with limitations.” | Exit 0; passed |
| Both: `python -m specfactory init --provider both --non-interactive --yes` | Install both Factory asset groups without co-installing Spec Kit integrations | 9/9 Copilot and 9/9 Claude assets; 21 managed files matched the manifest. `specify integration status --json` remained Copilot-only with no findings. | Exit 0; passed |
| Additive install: Copilot install, customize `.github/copilot-instructions.md` and `README.md`, then install Both | Add Claude assets while preserving Copilot assets, custom instructions, and unrelated files | Dry-run and install passed. Dry-run reported 9 creates and 9 unchanged paths. Install created 9 files and updated the manifest; inventory grew from 72 to 88 entries, with 0 removed. Custom-instruction and README hashes were unchanged. Readiness reported both providers and active Copilot. | Exit 0; passed |
| Managed-file conflict: customize installed Factory Lead and add unrelated note; dry-run and Both install | Report conflict and do not overwrite or partially write | Both commands reported `.github/agents/factory-lead.agent.md: different content` and “Nothing was written.” Before/after path and hash diffs were 0; custom content and note remained. | Exit 1; expected refusal passed |
| Active-integration mismatch: on Claude-active case request Copilot | Refuse before writes; do not switch integration | Reported Claude/Copilot mismatch and “No project changes were made.” Before/after path-set and hash diffs were 0. No switch command ran. | Exit 2; expected refusal passed |
| Workspace mode | Preserve existing workspace behavior | Covered by the T019 regression suite; no separate Gitless workspace installation was attempted. | Regression coverage passed; manual check not run |
| Live provider runtime checks and wheel/sdist build | Provider runtime compatibility and distribution artifacts | No Copilot/Claude session, integration switch, network/dependency install, model call, or wheel/sdist build was performed. | Not run; no live-compatibility claim |

### QA execution notes and remaining findings

- One non-empty setup attempt containing `.git` and a QA-created README was refused by Specify because non-interactive merge would require `--force`. No force was used. Repeating from a new empty directory succeeded.
- An initial PowerShell helper passed no arguments to Python and opened the REPL without running the intended Factory command. Inspection found no Factory assets or custom file written in that case; the successful additive scenario used a separate fresh case.
- All five QA-created fixture repositories were checked individually: each Git root matched its case and each top-level inventory contained only QA-generated files. Those exact cases and the empty `test-app/provider-fixtures/` parent were removed. No fixture paths remain.
- The main repository’s Spec Kit status is `status=ok`, default and installed integration Copilot, no findings, and no missing or modified managed files. The tracked Copilot manifest matches `HEAD`. The untracked Claude manifest remains untouched; its origin is unresolved due the earlier lack of a pre-incident inventory.
- Root-level `.github/agents/`, `.github/instructions/`, and `.claude/` assets remain untouched. Their approval/scope status is unresolved; packaged asset installation passed without relying on them.
- Code Review remains incomplete pending a review artifact and disposition of the root-level path scope discrepancy. No live-provider compatibility is asserted.

## Final QA retest after profile and inventory corrections — 2026-12-10

**Verdict:** **PASS for US-001 install and packaging criteria exercised.** The T019 suite, generated-asset parity, package inventories, wheel/sdist distribution tests, profile validators, and guarded provider-mode installation scenarios passed after the latest corrections. This does not verify live Copilot or Claude runtime behavior; that remains US-002.

### Checks

| Command/action | Expected | Actual result | Exit/status |
|---|---|---|---|
| `python -m unittest tests.unit.test_public_cli tests.unit.test_installer tests.unit.test_readiness_check tests.integration.test_install_workflow tests.unit.test_agent_profiles tests.unit.test_factory_retro_skill` (T019) | US-001 regression suite passes | `Ran 341 tests in 644.052s — OK (skipped=6)`. Diagnostic `--root must be an existing directory: ...\checkout\missing` appeared during the passing suite. Its `--force` calls were confined to inspected temporary fixtures outside the workspace. | Exit 0 |
| `python -m unittest tests.unit.test_provider_asset_generation` | Canonical/generated outputs match and root files are preserved | 2 tests passed, including byte-for-byte checks for all six checked-in generated policy/skill assets. | Exit 0 |
| `python -m unittest tests.unit.test_public_package tests.unit.test_agent_profiles` | Package inventory and provider profiles pass | 61 tests passed. | Exit 0 |
| `python -m unittest tests.integration.test_public_distribution` | Offline wheel/sdist build, exact inventory, and distribution checks pass | 59 tests passed. The test module built and inspected wheel/sdist artifacts and installed the wheel into its isolated test environment; its build/install procedure is offline. | Exit 0 |
| `python scripts/validate_specialist_profiles.py` and `python src/specfactory/assets/scripts/validate_specialist_profiles.py` | Source and package profiles validate | Both printed “Provider-native specialist profiles and shared assets are valid for Copilot and Claude.” | Exit 0 each |
| `git diff --check` | No whitespace errors | No output. | Exit 0 |
| `specify integration status --json` with guarded child working directory | Main repository remains Copilot-only and healthy | `status=ok`, default and installed integration Copilot, no missing/modified managed files, `findings=[]`. The status report does not include the untracked Claude manifest. | Exit 0 |

### Manual install scenarios

Every manual Specify and Factory command used an explicit child `WorkingDirectory` under `test-app/provider-fixtures/` and an immediate normalized Git-root equality check. Fresh empty directories were initialized with Specify without `--force`; Git was initialized in each exact case afterward. No command targeted the main repository or `test-app/` root.

| Scenario | Expected | Actual result | Exit/status |
|---|---|---|---|
| Default: `python -m specfactory init --non-interactive --yes` with no provider flag | Copilot default, no Claude Factory group | Selected Copilot, planned and installed the Copilot assets and shared scripts/manifest; readiness reported Copilot. | Exit 0 |
| Claude-only: `python -m specfactory init --provider claude --non-interactive --yes` | Claude group only; active integration unchanged | 9/9 Claude assets, 0/5 Copilot role assets; active integration and manifest reported Claude. | Exit 0 |
| Both: `python -m specfactory init --provider both --non-interactive --yes` | Both Factory groups, only one Spec Kit integration | 9/9 assets for each provider; active integration remained Copilot; Specify status listed only Copilot. | Exit 0 |
| Additive: Copilot install followed by Both with QA-created README and `.github/copilot-instructions.md` | Add Claude assets, retain Copilot assets and custom files | Both operation exited 0; created 9 Claude paths, removed none, modified only the install manifest, and reported unchanged custom-file hashes. Follow-up inventory showed 9/9 assets for both providers. The first Copilot install’s process exit was captured by a helper and is unavailable; the subsequent manifest/inventory provided the observed state. | Both operation exit 0; first process exit unavailable |
| Managed conflict: customized Factory Lead file before install | Refuse with no writes | Reported conflict and “Nothing was written”; before/after inventories showed no additions, modifications, or removals, and the conflict-file hash was unchanged. | Exit 1; expected refusal |
| Active-integration mismatch: on Claude-active case request Copilot | Refuse before writes; do not switch | Reported Claude/Copilot mismatch and native switch guidance; no path or hash changes; no switch command ran. | Exit 2; expected refusal |

One initial conflict setup failed because the target `.github/agents/` parent did not exist, so that attempt did not test conflict handling. A fresh, correctly staged conflict case then passed. One initial additive helper invocation did not capture the first process exit, but the subsequent additive operation and state were checked. These limitations do not change the recorded outcomes above.

All seven QA-created fixture repositories were individually checked for exact Git-root equality and QA-generated contents, then removed by exact path. `test-app/provider-fixtures/` is absent. No live provider session, runtime compatibility check, network call, dependency installation, model call, or Spec Kit integration switch was performed.

### Remaining findings

- **QA-F01 — prior Spec Kit initialization incident:** The Copilot manifest matches `HEAD`; current status is healthy and Copilot-only. The untracked `.specify/integrations/claude.manifest.json` remains untouched. Its origin and the complete effect of the prior initialization remain uncertain because no pre-incident inventory exists. **Acceptance impact:** no current US-001 criterion failure established. **Direct blocker:** none for current isolated verification. **Feature 012:** uncertain origin for the Claude manifest; prior Copilot timestamp change was attributed to earlier QA. **Feature 019:** critical risk retained for the repository-level configuration incident. No repair or deletion was performed.
- **QA-F02 — root-level provider paths:** Root `.github/agents/`, `.github/instructions/`, and `.claude/` changes remain. The approved T015/T016 paths target `src/specfactory/assets/`; no separate approval for root-level deliverables was established. **Acceptance impact:** no failure solely from their presence. **Direct blocker:** none for package installation verification. **Feature 012:** origin/approval uncertain. **Feature 019:** optional improvement. No root provider asset was changed in this retest; owner disposition is still needed before treating them as approved deliverables.

## Final post-correction QA — US-001

**Verdict:** **PASS for the tested US-001 installation and packaged-asset criteria, with the limitations below.** This section was recorded by Factory Lead from the read-only QA Engineer handoff. No files were changed by QA.

| Exact command/action | Expected | Actual result | Exit/status |
|---|---|---|---|
| `python -m unittest tests.unit.test_public_cli tests.unit.test_installer tests.unit.test_readiness_check tests.integration.test_install_workflow tests.unit.test_agent_profiles tests.unit.test_factory_retro_skill` (T019, prior post-policy retest) | US-001 regression suite passes | 341 tests; `OK (skipped=6)`. Diagnostic for a missing test fixture directory appeared during the passing suite. | Exit 0 |
| `python -m unittest tests.integration.test_public_distribution tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_agent_profiles` | Distribution, canonical generation, package, and profile checks pass after the source-mapping correction | 123 tests in 176.593s; `OK`. The distribution tests that previously failed against stale root copies now pass. | Exit 0 |
| `python scripts/validate_specialist_profiles.py` | Source Copilot and Claude profiles validate | Reported provider-native profiles and shared assets valid for both providers. | Exit 0 |
| `python src/specfactory/assets/scripts/validate_specialist_profiles.py` | Packaged Copilot and Claude profiles validate | Reported provider-native profiles and shared assets valid for both providers. | Exit 0 |
| `git diff --check` | No whitespace errors | No output. | Exit 0 |

### QA-F03 disposition

The earlier distribution-suite failure compared generated packaged policy files (`.github/instructions/software-factory.instructions.md` and `.claude/rules/software-factory.md`) against stale root-level copies. The correction excludes those generated files from the root-copy comparison; canonical-to-generated parity is checked by the generator tests. **QA-F03 is resolved**: the final distribution checks pass, and the earlier mismatch did not establish a product-asset divergence from canonical policy. Origin of the stale root-copy contents remains uncertain.

The previously recorded disposable-repository install scenarios remain applicable because the final corrections changed only test-source comparisons, not CLI, installer, readiness, or provider assets. QA did not rerun those manual cases. QA-F01 (uncertain-origin untracked Claude manifest) and QA-F02 (root-level provider-asset scope/origin) remain unresolved as recorded above; neither was modified. Live Copilot/Claude runtime behavior remains unverified and is outside US-001.

## Final QA follow-up — generated-skill source comparisons

The preceding post-correction result covered the instruction and rule comparisons; review subsequently identified that generated shared skills were still compared to root-level copies. This follow-up records the independent retest after correcting those remaining comparisons. The QA Engineer made no file changes; this section was recorded by Factory Lead from the QA handoff.

| Exact command | Expected | Actual result | Exit/status |
|---|---|---|---|
| `python -m unittest tests.integration.test_public_distribution tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_agent_profiles` | Distribution, canonical generation, package, and profile checks pass after all generated-source comparisons are corrected | 123 tests in 165.900s; `OK`. | Exit 0 |
| `python scripts/validate_specialist_profiles.py` | Source Copilot and Claude profiles validate | Reported provider-native profiles and shared assets valid for both providers. | Exit 0 |
| `python src/specfactory/assets/scripts/validate_specialist_profiles.py` | Packaged Copilot and Claude profiles validate | Reported provider-native profiles and shared assets valid for both providers. | Exit 0 |
| `git diff --check` | No whitespace errors | No output. | Exit 0 |

**QA-F03 is fully resolved** for all eight generated shared outputs: the Copilot instruction and three Copilot skill copies, plus the Claude rule and three Claude skill copies. Package and distribution tests no longer compare these generated files with root-level copies. Canonical-to-generated parity is covered by `test_provider_asset_generation.py`; the Factory Retro wheel test compares against the packaged checkout asset and retains wheel/sdist equality.

No manual installation scenario was rerun because the correction changed only test-source comparisons. Previously recorded isolated install outcomes remain applicable. No live provider runtime test or main-repository Spec Kit action was performed. QA-F01 and QA-F02 remain as previously recorded; this follow-up provides no new evidence about their origin or approval.

## Final QA after packaged-profile verification correction

**Verdict:** **PASS for the tested US-001 install, packaged-asset, and profile criteria, with the limitations below.** This section was recorded by Factory Lead from the read-only QA Engineer handoff. QA made no file changes.

| Exact command | Expected | Actual result | Exit/status |
|---|---|---|---|
| `python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles` | Existing story-delivery requirements and packaged provider profiles validate under the adapter architecture | 91 tests in 20.610s; `OK`. | Exit 0 |
| `python -m unittest tests.unit.test_public_cli tests.unit.test_installer tests.unit.test_readiness_check tests.integration.test_install_workflow tests.unit.test_agent_profiles tests.unit.test_factory_retro_skill` (T019) | US-001 regression suite passes | 341 tests in 521.470s; `OK (skipped=6)`. The passing suite printed the expected missing-directory diagnostic for a negative test fixture; individual skip reasons were not captured. | Exit 0 |
| `python -m unittest tests.integration.test_public_distribution tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_agent_profiles` | Distribution, canonical generation, package, and profile checks pass without root Claude assets | 123 tests in 153.766s; `OK`. | Exit 0 |
| `python scripts/validate_specialist_profiles.py --root src/specfactory/assets` | Source validator validates the approved packaged asset tree | Reported Copilot and Claude profiles valid. | Exit 0 |
| `python src/specfactory/assets/scripts/validate_specialist_profiles.py` | Packaged validator validates packaged profiles | Reported Copilot and Claude profiles valid. | Exit 0 |
| `git diff --check` | No whitespace errors | No output. | Exit 0 |

The serious-risk safeguard is present in the canonical shared policy and in both generated Copilot instructions and Claude rules. The updated story-delivery profile test checks the policy at those shared locations rather than requiring duplicated text inside a thin adapter. Package and distribution comparisons use the packaged asset tree for provider assets; they do not depend on root Claude profiles.

Earlier QA-F03 corrections remain verified: all eight generated shared outputs are excluded from stale root-copy comparisons, and canonical-to-generated parity is tested. The direct-diff review finding about package/profile tests depending on untracked root Claude agent files is resolved by the final source-path corrections above.

Manual disposable-repository install evidence remains applicable because installer and readiness implementation did not change; those scenarios were not rerun. No Spec Kit action, fixture setup, or live provider runtime test was performed. QA-F01 (uncertain-origin Claude manifest) and QA-F02 (root-level provider-asset scope/origin) remain unresolved as recorded earlier; this retest did not modify those paths or establish their provenance.

Known-issue registry references for those retained findings: KI-003 and KI-004.
