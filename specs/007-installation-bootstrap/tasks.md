# Tasks: Installation & Project Bootstrap

**Input**: [spec.md](spec.md), [plan.md](plan.md) (approved with amendments 2026-11-22), [research.md](research.md), [data-model.md](data-model.md), [contracts/cli.md](contracts/cli.md), [quickstart.md](quickstart.md)

**Authorization**: Original local-installer implementation approved 2026-11-22. Public-distribution extension approved with amendments 2026-11-23. The owner later authorized publishing only the clean source to `mattjohns92/spec-factory`, including commit/push, tag/release `v0.1.0`, both release assets, and remote-URL smoke validation in a disposable project. Do not expose development-repository history, publish to PyPI, or install into an external real project. A6 remains separately owner-authorized only.

**Format**: `- [ ] T### [P?] [Story?] description with path`. `[P]` = different files, no dependency. Test command: `$env:PYTHONPATH='src'; python -m unittest discover -s tests -t .` (the `PYTHONPATH` is needed only by the existing factory CLI tests).

**Delegation (bounded)**: Engineer E1 = T002–T005; Engineer E2 = T007–T012; QA Engineer = T013–T021; Code Reviewer = T023 (actual final diff). Factory Lead = T001, T006, T022, T024, T025.

## Phase 1: Setup

- [x] T001 Record the baseline: git HEAD, status, and the existing suite result. **Recorded**: HEAD `54f2ded`, tracked tree clean, untracked `specs/007-installation-bootstrap/` only; `PYTHONPATH=src python -m unittest discover -s tests -t .` = 176 tests OK, 2 skipped. (Without `PYTHONPATH=src` the six factory-CLI test modules fail to import `software_factory`; this is an existing environment condition, not a defect.)

## Phase 2: Foundational — approved portability edits (blocks all stories)

- [x] T002 Make PyYAML optional in `scripts/validate_specialist_profiles.py`: with PyYAML importable, behavior unchanged; otherwise use a built-in parser for the subset `key: scalar`, booleans, inline `["a", "b"]` lists; any other frontmatter line produces a finding ("unsupported frontmatter syntax; install PyYAML to validate"), never a silent pass.
- [x] T003 In `scripts/check_factory_readiness.py`: remove the unreachable "PyYAML is missing" FAIL branch; add `require_pointer` to `check_speckit` (default true; absent `.specify/feature.json` accepted when false; present-but-invalid still fails); export `fingerprint()` (SHA-256 of content with CRLF normalized to LF, prefixed `sha256:`); add the `install-manifest` check, run only when `.github/software-factory/install-manifest.json` exists: valid manifest (version 1, exactly the nine managed paths), each managed file present (FAIL if missing) and matching its fingerprint (FAIL naming the path with the plan's next step if it differs), preferences path ignored via `git check-ignore --no-index` (NOT VERIFIED with "re-run the installer" if not). In installed mode the pointer is not required. Source-checkout output must not change.
- [x] T004 [P] Wording-only edits to `.github/agents/factory-lead.agent.md` and `.github/skills/factory-handoff/SKILL.md` exactly as listed in plan section 3; keep `scripts/specialist_models.py resolve` text, tools, `strict-tools-list` and approval gates unchanged.
- [x] T005 Engineer verification of T002–T004: run the affected existing tests (`tests/unit/test_agent_profiles.py`, `test_readiness_check.py`, `test_specialist_models.py`); update only `test_readiness_check.py::test_pyyaml_missing_fails` as planned.
- [x] T006 Factory Lead checkpoint: confirm diff touches only the authorized files and the existing suite still passes.

## Phase 3: User Story 1 — install and use (P1)

**Goal**: one command installs the nine assets and manifest into a Spec Kit Git repository and runs the installed readiness check.

**Independent test**: A1, A2 on disposable repositories.

- [x] T007 [US1] Create `scripts/install_factory.py` (stdlib only): `MANAGED_FILES` (nine paths per data-model.md), argument parsing (`--target`, `--dry-run`), exit codes per contracts/cli.md, target validation (directory, Git root, not bare, not the source checkout), Spec Kit gate reusing `check_specify` and `check_speckit(require_pointer=False)` with the refusal text, plan printing, copying, manifest generation at `.github/software-factory/install-manifest.json` (written last, deterministic bytes), source revision via `git rev-parse HEAD`, and running the installed `scripts/check_factory_readiness.py --root <target>` as a subprocess (exit 3 if `not ready`). Source modules are imported from the installer's own directory only.

## Phase 4: User Story 2 — preview and non-destructive conflicts (P1)

**Goal**: preview first; nothing is silently overwritten.

**Independent test**: A3, A3b, A5.

- [x] T008 [US2] In `scripts/install_factory.py`: path classification (`create` / `unchanged` / `conflict` with reasons; LF-normalized fingerprints; symlinks including dangling ones, non-regular files, and symlink/junction/file ancestors refused without following), no writes at all when any conflict exists, `--dry-run` writes nothing.
- [x] T009 [US2] In `scripts/install_factory.py`: exclusive creation: temp file `.<name>.sf-tmp` via `O_CREAT|O_EXCL`, publish with `os.link` (never `os.replace` on a managed destination), fallback `O_CREAT|O_EXCL|O_WRONLY` (with `O_NOFOLLOW` where available) when hard links are unsupported, a destination that appears after classification is reported `conflict (appeared during installation)`, left untouched, exit 1; provide one small seam (for example an optional callback or module-level function) that tests can use to create a destination between classification and write.

## Phase 5: User Story 3 — repeatable and verifiable (P2)

**Goal**: repeat runs are no-ops; interrupted runs recover; readiness detects modified managed files.

**Independent test**: A4, A4b, A7.

- [x] T010 [US3] In `scripts/install_factory.py`: repeat-run behavior (all `unchanged` gives "already installed", exit 0, readiness still runs), recreate only missing managed files, remove leftover regular-file `.<name>.sf-tmp` temp files for managed names, partial-write handling (temp cleanup, created paths listed, exit 1, re-run completes).

## Phase 6: User Story 4 — project-local preferences (P2)

**Goal**: personal preferences stay local and untracked; nothing personal is installed.

**Independent test**: A2 exclude assertions, A3b.

- [x] T011 [US4] In `scripts/install_factory.py`: refuse (exit 2, nothing written) when `.factory/model-preferences.json` is tracked by Git (`git ls-files`, covers staged) with `git rm --cached` guidance; refuse when the manifest path is ignored (`git check-ignore --no-index`) naming the rule; exclude handling per plan section 4 (path from `git rev-parse --git-path info/exclude`, preview disclosure, append-only with trailing-newline handling, no duplicates, already-ignored detection, symlinked exclude file refused, dry run opens nothing for writing); exclude is applied and verified before any asset is written; final re-verification (preferences ignored, manifest not ignored) before reporting success; warn for other managed paths that are ignored.
- [x] T012 [US4] Engineer self-check of T007–T011: run the installer with `--dry-run` and a real install against two disposable repositories and report the actual output; confirm no personal model IDs are created.

## Phase 7: Verification (QA Engineer)

- [x] T013 [P] Add fallback-parser tests to `tests/unit/test_agent_profiles.py`: parity of PyYAML and fallback results for all six shipped files, unsupported syntax rejected, reviewer tool rules enforced without PyYAML.
- [x] T014 [P] Add installed-mode tests to `tests/unit/test_readiness_check.py`: pointer absence tolerated only when the manifest exists, missing managed file FAIL, fingerprint drift FAIL (path and next step in output, verdict `not ready`), preferences-ignore NOT VERIFIED, source-checkout output unchanged, validation passes without PyYAML.
- [x] T015 Create `tests/unit/test_installer.py`: target validation, Spec Kit refusal with nothing written, classification table, no writes on conflict, dry-run immutability, manifest content and location, line-ending equivalence, excluded assets never installed, no source path in installed files.
- [x] T016 Add the exclude tests to `tests/unit/test_installer.py`: appended once; existing bytes preserved; missing trailing newline; absent file and directory created; already ignored by another rule; duplicate line not re-added; verification failure stops before assets; dry run leaves the file byte-identical; symlinked exclude file refused.
- [x] T017 Add the amendment tests to `tests/unit/test_installer.py`: ignored manifest path refused before any write and verified at the end; tracked (and staged-only) `.factory/model-preferences.json` refused with guidance and nothing written; destination appearing between classification and write is not overwritten (hard-link path and no-hard-link fallback); symlink at a managed path, dangling symlink, symlinked or junctioned ancestor directory refused with pre-existing files untouched (skip with stated reason if the OS denies symlink creation).
- [x] T018 Add partial-write and repeat tests to `tests/unit/test_installer.py`: injected write failure leaves existing files unmodified and re-run completes; leftover temp cleanup; repeat install is a byte-identical no-op; deleted managed file recreated alone.
- [x] T019 Create `tests/integration/test_install_workflow.py` using real `git` and real offline `specify init --here --force --non-interactive --integration copilot` (skip with a stated reason if `specify` is absent): A1, A1b, A2, A3, A3b, A4, A4b, A5.
- [x] T020 In `tests/integration/test_install_workflow.py` add **A7 relocation**: install from a temporary copy of the source, record installed-tool results, move then delete that copy, run the installed validator, readiness checker and helper (`status`, `resolve`) as subprocesses with `FACTORY_*` and `PYTHONPATH` removed and `yaml` made unimportable, compare results with the pre-move run, and assert no source path appears in any installed file or output.
- [x] T021 QA Engineer runs the full suite (`$env:PYTHONPATH='src'; python -m unittest discover -s tests -t .`) and reports exact commands, counts and failures; reports defects to Factory Lead rather than weakening tests.

## Phase 8: Polish, review and acceptance

- [x] T022 Factory Lead reconciles QA defects: corrective changes are made by an Engineer within approved scope, then re-run T021 until green (at most three repair cycles per failure category).
- [x] T023 Code Reviewer reviews the actual final Git diff against spec.md and plan.md (read-only), returning findings or an explicit no-findings result.
- [x] T024 Factory Lead reconciles review findings (Engineer fixes within scope), re-runs the full suite and confirms only authorized files changed (`git status`, `git diff --stat`).
- [x] T025 Factory Lead updates `quickstart.md` test command and records the Acceptance Record below with actual evidence, A6 status "not run: awaiting owner selection and authorization", and stops for the owner. No commit, push or merge.

## Phase 9: Public package foundation (approved extension)

**Goal**: build an isolated, local-only provisional `specfactory` distribution that bundles the accepted interactive assets and installation engine without the source checkout or automated runner.

- [x] T026 Create `distributions/interactive/pyproject.toml` for the provisional `specfactory` package (Python 3.11+, no unnecessary runtime dependencies) and the `specfactory` console script; do not define a `factory` script, change the root `pyproject.toml` entry point, reserve/register/publish the name, or include `src/software_factory`.
- [x] T027 [P] Configure the minimal package resource layout and explicit Hatchling wheel/sdist allowlists under `distributions/interactive/`; include only onboarding code, the reusable `scripts/install_factory.py` engine and its required sibling helpers, five agent profiles, and factory-handoff skill. Preserve the mirrored `assets/scripts` and `assets/.github` structure expected by the engine; exclude `.git`, `.specify`, specs, tests, personal settings, model preferences, root CLI/runner, hooks, policy and sandbox.
- [x] T028 [P] Add package-content and resource-sync tests in `tests/unit/test_public_package.py`: required managed assets exist and match the accepted source files; forbidden files and user data are absent from the explicit asset manifest; no `factory` entry point is declared.

## Phase 10: User Story 5 — guided public installation (P1)

**Goal**: `uvx specfactory init` works from an existing project using bundled assets and the accepted installer engine, with separate approval for every write action.

**Independent test**: B1–B8 using disposable Git projects and local built artifacts only.

- [x] T029 [US5] Add failing tests in `tests/unit/test_public_cli.py` for command parsing, default/explicit target discovery, read-only preview, interactive consent sequencing, non-interactive preview default, `--yes` restrictions, and prevention of any `factory` command alias.
- [x] T030 [US5] Implement `distributions/interactive/src/specfactory/cli.py` and onboarding orchestration: inspect Git/Python/Specify/Spec Kit/Copilot state, invoke the packaged engine for preview and install, show the complete engine plan, request separate explicit install approval, preserve engine exit/results, and keep `--dry-run` read-only. Do not duplicate the engine's path classification or file-writing logic.
- [x] T031 [US5] Add tests and implementation for optional prerequisites in `tests/unit/test_public_cli.py` and `distributions/interactive/src/specfactory/cli.py`: when Specify CLI is missing, offer the official PyPI `specify-cli==1.0.6` installation only after separate approval and revalidate it; when project Spec Kit/Copilot setup is missing or incomplete, refuse the factory install with manual existing-project guidance. A real Specify 1.0.6 attempt confirmed `init --here --integration copilot --non-interactive` still requires `--force` in a Git-only project, so onboarding never attempts it. Decline/failure never invokes the factory installer; never run `--force`.
- [x] T032 [US5] Implement explicit non-interactive behavior in `distributions/interactive/src/specfactory/cli.py` and tests in `tests/unit/test_public_cli.py`: `--non-interactive` without `--yes` is preview-only; `--yes` authorizes only factory installation when prerequisites already pass; missing Spec Kit/Specify is refused, no prompt is emitted, and `--dry-run` with `--yes` is rejected.
- [x] T033 [US5] Add Budget, Balanced and Quality-first onboarding guidance in `distributions/interactive/src/specfactory/cli.py` and tests in `tests/unit/test_public_cli.py`; assert mappings match `scripts/specialist_models.py`; request user-selected model IDs only with explicit consent; create no model IDs or preferences by default and do not escalate tier/cost.
- [x] T034 [US5] Add post-install readiness and VS Code guidance in `distributions/interactive/src/specfactory/cli.py` and ready/not-ready tests in `tests/unit/test_public_cli.py`; show the actual verdict and limitations and explain how to open the project in Copilot Chat and select Factory Lead without claiming A6 verification.

## Phase 11: Built distribution, end-to-end gates, and docs

**Goal**: prove the built artifacts work independently and preserve all previous acceptance evidence.

- [x] T035 [US5] Add `tests/integration/test_public_distribution.py` to build the wheel and sdist locally from `distributions/interactive/`, inspect archive allowlists/denylists and entry-point metadata, and run from the built wheel in a clean isolated environment outside the checkout with checkout paths, `PYTHONPATH`, and `FACTORY_*` removed. Assert imports/assets resolve only from the installed artifact and no automated runner/source checkout is needed. **Recorded**: `uv build --offline --wheel --sdist`; wheel installed offline into a temporary venv; allowlisted child environment.
- [x] T036 [US5] Exercise B1–B8 in `tests/integration/test_public_distribution.py` using disposable repositories and injected `specify`/`uv` runners: clean wheel install; guided install; declined and approved CLI prerequisite paths with revalidation; manual Spec Kit refusal; independent factory-install approval; preview byte-identical; non-interactive modes; model guidance; bundle exclusions. Do not access a registry or publish artifacts. **Recorded**: final suite: `python -m unittest tests.integration.test_public_distribution` ran 51 tests, OK, no skips. Setup runners are fake `specify`/`uv`/`copilot` executables on the child's PATH; interactive consent is driven by importing the installed `specfactory.cli.main` in a venv child with scripted answers (no real terminal). Separately, a real Specify 1.0.6 non-force init attempt in a disposable Git-only root returned exit 1 and stated `--force` is required; that automatic project action was removed. Not covered: real `uv tool install`, successful real `specify init`, real tty detection, A6.
- [x] T037 [P] Update `specs/007-installation-bootstrap/quickstart.md` with the working provisional command `uvx specfactory init`, local wheel persistent-install instructions (`uv tool install <wheel>` then `specfactory init`), official uv setup link, prerequisites, preview/automation flags, model setup, readiness and VS Code launch guidance. State that `software-factory` is unavailable and `specfactory` is not approved/reserved for publication. **Recorded**: the bare `uvx specfactory init` resolves a registry package and does not work before an approved release; the quickstart documents the verified local form `uvx --from <wheel> specfactory init`.
- [x] T038 Build both wheel and sdist from `distributions/interactive/` using available local build tools; run package/CLI/distribution tests, all prior A1–A5/A7 installer tests, then the full regression; record exact commands, counts, skips and failures. Do not run A6 or publish. **Final evidence**: `$env:PYTHONPATH='src'; python -m unittest tests.unit.test_readiness_check tests.unit.test_public_package` ran 96 tests, OK; `$env:PYTHONPATH='src'; python -m unittest tests.unit.test_public_cli` ran 62 tests, OK; the final `$env:PYTHONPATH='src'; python -m unittest discover -s tests -t .` ran 476 tests in 822.164s, OK (skipped=8). A combined 170-test installer/integration run had two Specify-probe timeouts and one 300-second subprocess timeout under load; the three affected A4/A4b/A7 cases passed when rerun alone (3 tests, 86.293s, OK). The full suite emitted the expected missing-root diagnostic. Six skips are Windows symlink-privilege limits and two are pre-existing. Windows only; A6, real interactive wheel smoke and publication not run.

## Phase 12: Evidence, review, and acceptance

- [x] T039 Factory Lead provided an inspectable complete Feature 007 worktree patch, approved spec/plan, package metadata/assets and focused/full test evidence. Final patch: `[local temporary review patch path omitted]` (39 files; `git apply --stat` passed; SHA-256 recorded with the final handoff). The actual diff was reviewed against the approved scope; the material relative-PATH executable lookup gap was fixed, the closure scenarios were rerun, and the final full suite passed. Findings and dispositions are recorded below. A distinct earlier reviewer context is recorded, but effective read-only enforcement is not evidenced and the reviewer did not inspect the body of `tests/unit/test_installer.py`; independence is not claimed. No cosmetic review cycle was run.
- [x] T040 Factory Lead closes release acceptance evidence: public release `v0.1.0` is live at `mattjohns92/spec-factory`; clean-source commit `6df1ef719cdd6d922987b9032103c44c50534802`, `main`, tag, both assets, and their SHA-256 values are recorded in `distributions/interactive/RELEASE.md`. Direct downloads matched expected hashes. The remote URL dry-run proposed ten creates with zero changes; decline returned 2 with all 54 files, Git status, and exclude unchanged. After separate owner authorization, the downloaded wheel was approved in the fresh disposable Spec Kit project, created ten files, passed readiness as `ready with limitations`, preserved the prior fixture, and created no model preferences. A6 remains deferred; no real project or hosted Copilot session was used. Maintainer/support contact remains undeclared by choice.


## v0.1.6 Conservative Upgrade Amendment

- [x] T041 Refuse automatic upgrades before any writes at the public and direct script entry points. Keep fresh installation and synchronize the bundled recovery script. Source and bundled SHA-256: `ba9a2618dbe3b220c06be599940dd35b58366fb5bd1db323d9db949298dbfbf4`.
- [x] T042 Report and preserve unresolved displaced and unjournaled transaction material. Keep recovery nonzero and do not mark unresolved transactions recovered; add a regression with a live file matching its original backup and a newer stranded save.
- [x] T043 Document non-destructive side-by-side migration and the v0.1.5 warning. Verified refusal, fresh installation, migration preservation and recovery in disposable installations. Windows focused suite (`python -m unittest tests.unit.test_upgrade`): 68 run, 1 skipped, 0 failures. Full suite (`python -m unittest discover -s tests -t .`): 666 run, 7 skipped, 0 failures.
- [ ] T044 Obtain independent read-only QA of the candidate. No commit, tag, push or publication without separate owner authorization.

## Dependencies

- T001 → T002–T004 → T005 → T006 → T007 → T008 → T009 → T010 → T011 → T012 (same file `install_factory.py`).
- T013 and T014 depend on T005; T015–T020 depend on T012.
- T021 → T022 → T023 → T024 → T025.
- Parallel: T004 with T002/T003 (different files); T013 with T014.
- T026 → T027–T028 → T029–T034 → T035–T038 → T039–T040. T027 and T028 can proceed in parallel after the package layout is agreed; T029 can proceed in parallel with T027; implementation tasks T030–T034 follow their relevant tests. T037 is parallelizable with T029–T036. T038 depends on all implementation/test/docs tasks.

## Implementation Strategy

Historical strategy and T001–T025 remain as recorded. For the approved extension, establish an isolated distribution and asset allowlist, test the consent and CLI contracts, implement a thin adapter around the existing engine, build and test local artifacts outside the checkout, then run B1–B8 and the full regression before review. No registry operation or real-project installation is part of this strategy.

## Acceptance Record

**Status (2026-11-22)**: IMPLEMENTED; AUTOMATED GATES PASSED; A6 NOT RUN. Awaiting owner review. Nothing committed, pushed or merged. Git HEAD `54f2ded`; changes are uncommitted in the working tree.

**Changed paths**: new `scripts/install_factory.py`, `tests/unit/test_installer.py`, `tests/integration/test_install_workflow.py`; edited `scripts/validate_specialist_profiles.py`, `scripts/check_factory_readiness.py`, `.github/agents/factory-lead.agent.md`, `.github/skills/factory-handoff/SKILL.md`, `tests/unit/test_agent_profiles.py`, `tests/unit/test_readiness_check.py`; spec documents under `specs/007-installation-bootstrap/`. `scripts/specialist_models.py`, `src/`, hooks, policy, sandbox and the other four profiles are unchanged.

**Regression (actual)**: `$env:PYTHONPATH='src'; python -m unittest discover -s tests -t .` → `Ran 333 tests in 455.422s OK (skipped=8)`. Baseline before this feature: 176 tests OK (skipped=2). Earlier runs in this feature: 311 OK (before review fixes), 332 OK (after review fixes, before the last parser fix).

**Skips (8)**: 2 pre-existing; 6 true-symlink tests skip because this Windows account lacks the symlink privilege (WinError 1314). Junction and directory analogues of those branches run. Symlink refusal is therefore NOT VERIFIED on this machine.

**Matrix**: A1, A1b, A2, A3, A3b, A4, A4b, A5 and A7 each have passing automated tests (real `git` and real offline `specify init` in disposable repositories). **A7 relocation gate passed**: the installed validator, readiness checker and helper gave the same results after the source copy was moved and deleted, with `FACTORY_*` and `PYTHONPATH` removed and PyYAML unimportable, and no source path in any installed file or output. QA Engineer independently reproduced dry-run immutability, install, repeat no-op, modified-file FAIL, refusal without Spec Kit and relocation by hand in disposable repositories under the temp directory (deleted afterwards). **A6: not run** — awaiting the owner's choice of project and separate authorization.

**Reviews**: Code Reviewer reviewed the actual final diff twice: first review 0 blocker, 0 major, 9 minor, 4 nit; all minor findings were fixed by Engineer with tests; second review 0 blocker, 0 major, 1 minor (fallback parser and trailing non-breaking space; fixed by Factory Lead with a parity test) and nits (accepted: ancestor-swap TOCTOU, exit 3 for any nonzero readiness status, 120 s readiness timeout, Windows bare `git` search order, `RecursionError` on pathological nested frontmatter in fallback mode, `_has_entry` whitespace handling is fail-safe). Both reviews are self-reviews: a separate delegated context and the reviewer's effective read-only tools are NOT evidenced for this Chat session, so independence is not claimed.

**Delegation evidence**: the historical source describes use of the native task model argument and notes that the event source might not correspond to the active session. Exact model identifiers, session telemetry, and usage counts are omitted; actual models and effective permissions were not verified.

**Deviations and incidents**: (1) QA Engineer's profile has no edit tool, so Engineer authored the tests and QA ran and audited them. (2) A `specify init --here --force` was run with the workspace as the working directory by a delegated command around 23:57 UTC; it re-wrote Spec Kit files with identical content except `installed_at` in `.specify/integrations/copilot.manifest.json`, which Factory Lead restored by hand; the originating command was not identified. (3) Windows-only verification; macOS and Linux unverified. (4) The Engineer found and fixed a defect where the installer's readiness subprocess wrote `scripts/__pycache__` into the target.

**Limitations**: upgrades, customization of managed files, and uninstall tooling are out of scope; readiness treats a project as installed only when the manifest exists.

### Public Onboarding Acceptance Record (Historical Pre-Publication Snapshot)

**Status**: Provisional local distribution and onboarding implementation complete. Updated release materials and metadata are prepared; focused package tests pass. Actual-diff review is recorded, but independent review is not claimed. The real interactive smoke test, archive inspection, license/name/maintainer decisions, and owner acceptance remain open. No commit, push, merge, deployment, package installation from a public registry, or publication. A6 is not run and remains separately unauthorized.

**Public command**: Intended after a separately approved release: `uvx specfactory init`. The name remains provisional, unreserved and unpublished; use `uvx --offline --from <wheel> specfactory init` with an approved local artifact for local validation. Persistent `uv tool install <wheel>` is documented but not verified. `software-factory` is a distinct package name and must not be used. Any release requires separate owner approval after the provenance/security/history audit.

**Built artifacts and B1–B8**: `python -m unittest tests.integration.test_public_distribution` rebuilt the wheel and sdist offline in test setup and ran 51 tests, OK, no skips. Tests inspect allowlists/denylists, install from the wheel in a clean environment, exercise B1–B8 with local fake `specify`/`uv`/`copilot` tools, and verify project snapshots for preview, decline and refusal. No registry is used. `python -m unittest tests.unit.test_public_package` ran 19 tests, OK. Not verified: persistent `uv tool install`, actual `uvx --from` in the automated suite, a real pty, or successful real Specify initialization.

**Specify behavior**: a real Specify 1.0.6 command, `specify init --here --integration copilot --non-interactive`, was run in a disposable Git-only project and exited 1: the CLI reported the directory was non-empty and required `--force`. The product does not use `--force`; it now refuses missing/incomplete Spec Kit with manual existing-project guidance. CLI installation remains a separate approval for the pinned official PyPI package `specify-cli==1.0.6` through uv's configured index. No registry package installation was performed.

**Readiness visibility**: onboarding reports the Copilot CLI separately from the Spec Kit Copilot integration. In installed-project mode, absence of the CLI is informational and explicitly directs users to VS Code Copilot Chat; source-checkout behavior and all other readiness failures are preserved.

**Regression (final)**: `$env:PYTHONPATH='src'; python -m unittest discover -s tests -t .` ran 476 tests in 822.164s, OK (skipped=8). Six skips are Windows symlink-creation privilege limits and two are pre-existing. The suite printed one expected diagnostic from the negative missing-root installer test. Focused readiness/package tests ran 96 tests, OK; public CLI tests ran 62 tests, OK. A combined 170-test installer/integration run had two `specify integration status --json` timeouts and one 300-second subprocess timeout; the affected A4 repeat-install, A4b managed-file drift, and A7 relocation tests then passed in isolation (3 tests, 86.293s, OK). `git diff --check` passed; run it again after this record update.


**Review and dispositions**: The complete Feature 007 worktree patch was made inspectable and reviewed against the approved spec/plan, package entry-point metadata and bundled assets. Findings: (1) A1/A7 tests encoded the old Copilot-CLI failure rule; fixed by removing CLI-dependent skips/exit allowances, requiring readiness success, and adding a built-wheel guided-install test with Copilot CLI absent. (2) Windows subprocess lookup could select an executable via a relative/current-directory PATH entry, and inherited Git repository variables could redirect checks; readiness and installed entry points now resolve `git`/`specify` from absolute PATH entries and filter relative PATH entries and Git repository-selection variables. Focused tests cover these controls; the final 96-test readiness/package check, isolated A4/A4b/A7 reruns and full suite passed. (3) Installer refusal suggested a Specify command demonstrated to require prohibited `--force`; removed in both copies and replaced with manual existing-project guidance. (4) Plan/docs/counts were stale and updated. The earlier reviewer did not inspect the body of `tests/unit/test_installer.py`; a distinct reviewer context is evidenced, but effective read-only enforcement is not, so independence is not claimed. No further cosmetic review cycle was run.

**Read-only public-release audit (partial; no publication)**: Package allowlists, metadata and source were inspected. `distributions/interactive/pyproject.toml` declares Python `>=3.11`, zero runtime dependencies and exactly one `specfactory` console script; wheel/sdist allowlists are explicit, and tests assert exact contents, denied files and source-matched assets. Static scans found no credential-pattern or private path/email matches in the package source. A concise README and release checklist are prepared; the README is added to the sdist and wheel metadata. The sole project URL is derived from the configured local Git remote (`https://github.com/mattjohns92/software-factory`); this verifies local configuration, not hosted availability or authority. No author or maintainer is declared. `specs/007-installation-bootstrap/proposals/MIT-LICENSE-PROPOSAL.md` recommends MIT but remains unapproved and outside the distribution. Release blockers: owner-confirmed copyright holder and third-party rights; confirmed maintainership/support contacts; package-name ownership and availability; dependency hashes/provenance; source/build provenance beyond the `specfactory-0.1.0` bundle marker; and built-archive inspection. PyPI's `specfactory` JSON endpoint returned 404 when checked on 2026-11-23; this does not establish legal ownership or future name availability. Build dependencies are pinned but hashes/provenance are not established. Target-controlled builds/tests were not executed in an OS-enforced audit sandbox; this is a static source/metadata review, not a complete sandboxed security audit.

**Interactive smoke test**: NOT RUN; unverified, not completed. Docker is configured, but no cached Python/uv image or Windows Sandbox is available for an offline run. Only Docker Desktop's internal WSL distributions were present. Required isolation controls (no network, allowlisted empty environment, read-only target/toolchain, bounded writable scratch and resource limits) could not be established for a real interactive terminal and persistent `uv tool install`. Scripted-consent B1–B8 tests are not evidence of a real terminal run. `distributions/interactive/RELEASE.md` contains a bounded manual procedure using a disposable Spec Kit project, a local wheel, offline uv, isolated uv directories, prompt/decline and approval checks, readiness/model guidance, and safe temporary cleanup. It is functional validation guidance, not proof of OS isolation.

**Release-material verification**: `$env:PYTHONPATH='src'; python -m unittest tests.unit.test_public_package` ran 20 tests, OK. The unit checks validate README metadata, the configured Repository URL, the sdist allowlist, and exclusion of the internal release checklist and any license material from package artifacts. `pyproject.toml` parses as valid TOML; `git diff --check` passed and editor diagnostics found no errors in the touched Python/TOML files. The distribution build/archive integration suite and final wheel/sdist inspection were not run because they execute target-controlled build code and no OS-enforced sandbox was available. No candidate artifacts existed to inspect.

**Environment and remaining risks**: Windows PowerShell, Python 3.11.0, uv 0.12.13; macOS/Linux are unverified. The first new smoke-test attempt exposed a Windows cp1252 decoding issue, fixed with explicit UTF-8 replacement decoding before the confirmed Specify refusal. The combined installer/integration run was unstable under load, although each affected case passed alone and the final full suite passed. Model-preference writes still use the explicitly approved Feature 005 helper after consent and can leave partial preferences if a later tier write fails. A6, the real persistent-install/interactive smoke test, live Copilot Chat discovery/delegation, license/provenance/name confirmation, and public release authorization remain outstanding.

### Historical Preflight and Release Update (Before Publication, 2026-11-24)

This update supersedes earlier public-onboarding acceptance statements above where they conflict. The unverified repository URL was removed from package metadata. `$env:PYTHONPATH='src'; python -m unittest tests.unit.test_public_package` passed 20 tests; `$env:PYTHONPATH='src'; $env:UV_OFFLINE='1'; python -m unittest tests.integration.test_public_distribution` passed 53 tests. A fresh offline wheel and sdist build succeeded; both archives were inspected and contain 19 members, with no `Project-URL`, license material, or internal release checklist. Current artifact paths and SHA-256 values are in `distributions/interactive/RELEASE.md`.

The host functional smoke had passed on the preceding wheel, before metadata cleanup. At this snapshot the refreshed wheel had not had an interactive smoke. No real-project A6 preflight had been run: the owner had not selected a project or authorized the read-only inspection. The procedure was documented in `distributions/interactive/RELEASE.md` and stopped before installation, consent, preference changes, or any hosted Copilot session. At that time, T040 was still open pending exact-candidate smoke and owner decisions on license, attribution, third-party rights, name, maintainership, provenance, and release metadata. No registry action, publication, commit, push, or merge had yet been performed.

### Remote Release Preparation Update (Before Publication, 2026-11-24)

Owner confirmed MIT copyright holder `Matthew Johns` and public repository `mattjohns92/spec-factory`. The package now contains `LICENSE`, `License-Expression: MIT`, a versioned GitHub Releases README command, and hash-locked build constraints. PyPI-reported wheel/sdist hashes and license metadata for all six build dependencies were checked. Focused package tests passed (21); the distribution suite passed (54). Final licensed artifacts each passed exact archive inspection; a clean, external source staging rebuild reproduced the wheel and sdist byte-for-byte. Artifact hashes, staging path, and exact publication/remote-test instructions are recorded in `distributions/interactive/RELEASE.md`.

No GitHub repository was created, and no commit, push, tag, release, or remote URL smoke test was performed at the time of this snapshot. These actions then required explicit owner approval. The remote URL test was to use the downloaded GitHub wheel, never a local file; A6 remained deferred.

### Published Release and Remote Install Acceptance (2026-11-24)

**Status**: T040 complete. `specfactory` v0.1.0 is published at `https://github.com/mattjohns92/spec-factory/releases/tag/v0.1.0` from clean-source commit `6df1ef719cdd6d922987b9032103c44c50534802`; `main` and tag `v0.1.0` were pushed. Only the reviewed clean source was published; development-repository history was not exposed.

**Assets**: The wheel is 40,871 bytes with SHA-256 `4B6A6A4E5F892819B6207F56B42294F3DF12C77C5244420B090D66BF2B071862`. The sdist is 33,085 bytes with SHA-256 `21942840D3B1595A1C3CBDB4410830D041EF62CA2B3B9371DF235834F19C91E7`. Direct HTTPS downloads of both matched the recorded hashes.

**Remote URL smoke**: On a fresh disposable Spec Kit Copilot project, `uvx --from <GitHub wheel URL> specfactory init --target <disposable-project> --dry-run` exited 0, proposed ten creates, and preserved all 54 file hashes and Git status. The interactive command was first declined (exit 2) with file hashes, Git status, and `.git/info/exclude` unchanged. After separate owner authorization, the same downloaded-URL command was approved in that disposable project; it created ten files, passed installed readiness as `ready with limitations`, preserved the fixture's preexisting files, and created no model preferences. Authentication, live dispatch, and effective sandbox enforcement remain unverified; no hosted Copilot session was run.

**Scope boundary**: A6 remains deferred. No real project was inspected or modified, and no real-project install or live Copilot session was performed. Maintainer/support contact details remain undeclared.
