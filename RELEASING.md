# Build and Release

Spec Factory is developed and packaged from this repository root. The root `pyproject.toml` is authoritative; keep `src/specfactory/assets/BUNDLE_VERSION` equal to `specfactory-<project version>`.

## Local Verification

Run the product unit tests:

```text
python -m unittest tests.unit.test_installer tests.unit.test_agent_profiles tests.unit.test_readiness_check tests.unit.test_specialist_models tests.unit.test_public_package tests.unit.test_public_cli tests.unit.test_project_setup tests.unit.test_update tests.unit.test_release_check
```

The disposable installer workflow needs the `specify` CLI on `PATH` and otherwise skips. Distribution tests require `uv`, Git, and the pinned build dependencies available locally; they build the wheel and source distribution, install the wheel in a clean virtual environment, test without the source checkout, and exercise installation only in disposable projects.

## Candidate Build

Use a new empty output directory outside the checkout for each candidate. Build offline with the pinned, hash-checked requirements:

```text
uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir <empty-output-directory> .
```

Run the full product and distribution suite before release:

```text
python -m unittest discover -s tests -t .
```

Report the commands actually run, their results and any skipped checks. Assess whether the checks and review cover the final change; do not treat missing runtime telemetry as proof of success or enforcement.

Inspect both archives against the tests' explicit file allowlists, record their SHA-256 hashes and build environment, and verify that the sdist can rebuild the same wheel without the checkout. Hatchling always includes `.gitignore` and generated `PKG-INFO` in an sdist; the former is listed explicitly and the latter is backend metadata. Do not include tests, other development-only files, local paths, personal configuration, or the internal release notes in either artifact.

## Publishing

The public `v0.1.0` tag, release assets, and download URLs are immutable. Never replace or republish them. Increment the project version and matching bundle marker for every release candidate; publish only a new version and tag after the owner separately authorizes the reviewed commit and release. This document does not authorize commits, pushes, or publication.

### Publishing to PyPI

`uv tool install specfactory` and `specfactory update` get releases from PyPI. The `Publish to PyPI` workflow uploads the files of an existing GitHub release; it never rebuilds them. A PyPI version can never be replaced or reused. If a release is faulty, yank it on PyPI and publish a new version.

For each release:

1. Record the candidate verification below, with the wheel and sdist SHA-256 hashes, in the commit that will be tagged. The workflow compares the files with this record.
2. Before the first release only, confirm that <https://pypi.org/project/specfactory/> does not exist before merging the README that names it. If publishing fails because someone else has taken the name, revert the README install commands at once.
3. After the owner authorizes it, create the tag on `main` and the GitHub release with both files.
4. From a checkout of the tag, check the downloaded files: `python scripts/check_release.py --tag v<version> --dist <folder>`.
5. In GitHub, open Actions, then `Publish to PyPI`, then `Run workflow`. Keep the `main` branch and enter the tag.
6. The workflow checks the tag, versions and hashes, then waits. The owner reviews the listed hashes and approves the `pypi` deployment. Nothing is uploaded before that.
7. On a clean machine or with isolated `uv` folders, run `uv tool install specfactory` and `specfactory init`, and record the result.

One-time setup by the owner: a PyPI account with two-factor authentication, a trusted publisher for owner `mattjohns92`, repository `spec-factory`, workflow `publish.yml` and environment `pypi`, and a GitHub environment named `pypi` with the owner as required reviewer, limited to the `main` branch. No password or token is stored. The workflow stops if the environment has no required reviewer or no branch limit. Approve only runs from `main` whose check job passed.

The workflow uses these actions, pinned to exact commits. Review the changes and update both places when changing one.

| Action | Version | Commit | Licence | Purpose |
| --- | --- | --- | --- | --- |
| `actions/checkout` | v7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` | MIT | Read the tagged release record |
| `actions/upload-artifact` | v7.0.2 | `cf430e030ddbb5b0abf93d22962f4752f3646cd9` | MIT | Pass the checked files to the publish job |
| `actions/download-artifact` | v8.0.2 | `9000827ccba6bdab643e8b6fd33ac0654aef8333` | MIT | Receive the checked files |
| `pypa/gh-action-pypi-publish` | v1.14.3 | `7245906fb61fa33a13554f9d5fb856fe61758086` | BSD-3-Clause | Upload with PyPI trusted publishing |

## v0.10.0 Release Notes

- Installs by name (Feature 029): `uv tool install specfactory`, once per computer. Releases are now also published to PyPI.
- `specfactory init` takes a Git project from nothing to ready. It installs the Spec Kit command and sets up Spec Kit when they are missing, after one plan and one confirmation. It never uses `--force`, and never repairs, upgrades, switches or overwrites an existing Spec Kit setup.
- `init` follows the project's active Spec Kit integration, and asks only when there is none. It previously defaulted to Copilot. It no longer asks about models.
- `specfactory update` updates the command and then the current project, after one summary and one confirmation. Edited and unknown files are kept and listed. `--dry-run` shows every difference.
- `refresh` and `upgrade` still work but are hidden from help. `refresh` can replace files you have edited. `upgrade` is only for `--recover`.
- Project paths with accented characters now work on Windows, and so do longer project paths when updating.
- Backups made while updating no longer appear in `git status`.
- To move from an earlier version, run `uv tool install --force specfactory` once, then `specfactory update` in each project. Projects from v0.1.8, v0.4.0, v0.6.0, v0.8.0 and v0.9.0 were updated this way in testing.
- Tested on Windows only. Linux, macOS and live Copilot or Claude Code sessions are unverified. Known limitations are listed in the Feature 029 story records.

### Candidate Verification

- The candidate was built and tested from commit `0e06bec`. The release commit differs from it only in this file and the US-003 execution report, which are not packaged.
- The full suite as discovered by `python -B -m unittest discover -s tests -t .` — **PASS**, 1152 tests, 7 skipped, exit 0. Every discovered test ran once on a clean LF checkout at a path without spaces, split across parallel processes by a local runner, so the distribution tests ran. Individual skip reasons were not printed.
- `python -B scripts/validate_specialist_profiles.py` — **PASS**, exit 0.
- `git diff --check 94b977f HEAD` — **PASS**, exit 0.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir <empty-output-directory> .` — **PASS**.
- `twine check --strict` on both files — **PASS**.
- The candidate wheel and sdist have 76 and 77 files, matching the tests' allowlists. They contain no tests, specs, release notes or local paths. All 64 bundled assets are byte-identical to their source files, and the bundle marker is `specfactory-0.10.0`.
- Rebuilding the wheel from the extracted sdist outside the checkout produced a byte-identical wheel.
- Real projects set up by the published v0.1.8, v0.4.0, v0.6.0, v0.8.0 and v0.9.0 wheels (14 projects across Copilot, Claude, both and Gitless workspaces) were updated with a wheel built from the same commit and a simulated newer release — **PASS**. One edited file per project was kept, every other managed file matched the new version, no other file changed, and a second update had nothing to do.
- SHA-256 wheel: `7d71efe956bf7806183c677cfd0d76dd5df19606828c49886bf117d6e965519d`.
- SHA-256 sdist: `730827dad4401dfee879d81955de4269bdefe91b9d3c60a7b48e9242449e241d`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Feature 029 QA and Code Review — **PASS** for all three stories after blocking findings were corrected and re-checked. The owner accepted all three stories with their disclosed limitations. Installing from PyPI could not be verified before the first publication.
- Published 2026-12-28 UTC as [Spec Factory v0.10.0](https://github.com/mattjohns92/spec-factory/releases/tag/v0.10.0); tag points to commit `5523a0d65f8e4f395f0fb58e12f014db73fe0afe`. The release assets were downloaded again and match the hashes above.
- Published to [PyPI](https://pypi.org/project/specfactory/0.10.0/) the same day by [workflow run 52252356273](https://github.com/mattjohns92/spec-factory/actions/runs/52252356273) after the owner approved it. PyPI reports the same two SHA-256 hashes.
- With isolated `uv` folders on Windows, `uv tool install specfactory` installed 0.10.0 from PyPI — **PASS**. With no Spec Kit command available, `init` installed Spec Kit 1.0.6 and set up a new Claude project; the confirmation was supplied through the CLI's input function, not typed at a terminal. A project set up by the published v0.9.0 wheel was updated with `specfactory update`. Both projects were ready with the usual limitations. Upgrading the command itself from PyPI can only be checked when a newer version is published.

## v0.9.0 Release Notes

- Adds Frontend Engineer and Backend Engineer (Feature 028) beside the general-purpose Engineer, for Copilot and Claude Code. They are generated from the Engineer profile, with the same rules and tools. Factory Lead chooses the Engineer from the nature of the work, defaults to the general-purpose Engineer, and does not ask the owner. A story that needs both specialists is done one after the other from a recorded contract, then verified and reviewed once. Only one Engineer edits a story at a time.
- Adds eleven technical skills that Engineers load only when the project and task match: `factory-react`, `factory-web-ui`, `factory-typescript`, `factory-browser-testing`, `factory-api`, `factory-data`, `factory-postgres`, `factory-orm` (Prisma, Drizzle, Kysely, SQLAlchemy and Django), `factory-caching` (including Redis and rate limits), `factory-background-jobs` and `factory-python`. Project instructions, approved designs and the project's own skills take precedence.
- A specialist without its own model override uses the `engineer` override. Existing model preference files stay valid.
- Execution reports show dispatches, time and check time for each Engineering role and in total, work by purpose including a new `integration` purpose, and time with two or more Engineers active. `scripts/factory_events.py record cycle` accepts `--found-by <role>`, and reports count remediation cycles by the role that found the problem. `summary` adds the matching measures. Older records keep their existing values.
- Run `specfactory refresh` to upgrade. Customized managed files are kept unless you select them, so they won't have the new instructions. If a file of your own already exists at a new skill or profile path, refresh keeps it and reports that it is incomplete until you move it.
- These are agent instructions, not runtime enforcement. No live agent run was made in either provider, so how Lead chooses Engineers and which skills load were not observed. The skills are concise general guidance, and Engineers are told to check installed versions.
- The packaged Copilot Factory Lead profile is 36,826 characters, slightly shorter than in v0.8.0 but above GitHub's documented 30,000-character maximum. Its effect is unknown, and reducing it is separate work.
- Whether specialists reduce rework is still to be measured on the next three to five application stories.

### Candidate Verification

- The candidate was built and tested from commit `e7edc3c`. The release commit differs from it only in this file, which is not packaged.
- The full suite as discovered by `python -B -m unittest discover -s tests -t .` — **PASS**, 1075 tests, 7 skipped, exit 0. Every discovered test ran once on a clean LF checkout at a path without spaces, split across parallel processes by a local runner, so the distribution tests ran. Individual skip reasons were not printed.
- `python -B scripts/validate_specialist_profiles.py` — **PASS**, exit 0.
- `git diff --check 64d2c3c HEAD` — **PASS**, exit 0.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir <empty-output-directory> .` — **PASS**.
- The candidate wheel and sdist have 74 and 75 files, matching the tests' allowlists. They contain no tests, specs, release notes or local paths. All 64 bundled assets are byte-identical to their source files, and the bundle marker is `specfactory-0.9.0`.
- Rebuilding the wheel from the extracted sdist outside the checkout produced a byte-identical wheel.
- Installed the published v0.8.0 wheel, downloaded from its GitHub release, in disposable Spec Kit projects for Copilot, Claude and both, then ran one confirmed v0.9.0 `refresh`. The confirmation was supplied through the CLI's input function, not typed at a terminal. In each case the 29, 28 and 57 managed files matched a fresh v0.9.0 install, the constitution, `.claude/settings.json` and `.claude/settings.local.json` were unchanged, and readiness exited 0. Customized profiles, declined refreshes and user files at new paths were checked during Feature 028 QA, not repeated for this candidate.
- SHA-256 wheel: `02c981ebd65cbe62f6c2d6b4e5682cb148731d8983ea4fb8c2b5c723b895e8a6`.
- SHA-256 sdist: `fedf143f0acb8a145d888db0a15af780db2230a37611a58ddeb9407b1134018c`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Feature 028 QA and Code Review — **PASS** for all three stories after blocking findings were corrected and re-checked. Three short Prisma 8 wording changes made after the last re-review were not reviewed again. The owner accepted all three stories, with the unverified live behaviour disclosed.
- Published 2026-12-27 UTC as [Spec Factory v0.9.0](https://github.com/mattjohns92/spec-factory/releases/tag/v0.9.0); tag points to commit `cd399b77845130c281423dd43ed459999f39cf6c`.
- Downloaded both release assets after publication and confirmed they are byte-identical to the verified candidate artifacts above.

## v0.8.0 Release Notes

- Adds three verification levels (Feature 027) for Copilot and Claude Code: story, feature-completion and release. Story verification is the default during a story: focused checks of the story and what it could plausibly affect, with evidence for every approved acceptance criterion. The full application E2E suite and other expensive whole-application suites are not a story default. Inexpensive whole-project checks such as typecheck, lint or a fast unit suite are still fine at story level.
- Feature-completion verification runs on the delivered tree of the final story of a feature, as part of that story's readiness and with no extra approval. The final story's `summary.md` states that it ran, with commands, outcomes and code state, or that it has not run and the feature is not complete. A failed or missing feature-completion verification means the story is not ready. Release verification is what the application's release policy and risk require, and is never reduced.
- Risk broadens verification within a story, up to the full suites, and the agent states which risk applied: authentication or authorization, security-sensitive behaviour, payments or billing, data migrations or destructive operations, shared infrastructure, architecture or major dependencies, a critical user workflow, the test infrastructure, or a failure that suggests a wider problem. Project rules prevail, nothing caps how often a suite may run, and a failing required check is never deferred to a later level.
- Factory Lead chooses the level and states it and the expected scope in each Engineer and QA assignment, preserves valid evidence, and does not order a duplicate broad run without a stated reason or ask the owner about routine test selection. Engineer prefers the application's existing targeted commands and reports an overly broad default test command as a finding. QA may rely on current Engineer evidence for the same tree, adds focused checks where coverage is missing, and re-checks only the correction and what it affects after remediation. Code Reviewer names any additional check that would add meaningful confidence; a review is never by itself a reason to run a suite.
- `scripts/factory_events.py run` accepts an optional `--reason "<a few words>"` for an expensive whole-application run during story work. It is metadata, never an approval request, and never changes the exit status.
- Execution reports show focused, broad and other runs with their time, full-application E2E runs, check time by role, each broad run with its reason or "no reason recorded", and failed checks with the runs that followed. `summary` adds focused runs, broad runs and full-application E2E runs. A broad run is a derived whole-suite test run that is expensive by its declared class or by taking at least 60 seconds. Older records still report.
- Run `specfactory refresh` to upgrade. Customized managed files, including the shared policy, profiles, skills and scripts, are kept unless you select them, so they won't have the new instructions.
- These are agent instructions, not runtime enforcement. No live Copilot runtime was exercised. Claude Code live runs were seven single-turn Factory Lead decision exercises, so how Engineer and QA behave under the new wording, and whether agents record a reason, were not observed live.
- Scope classification is a heuristic based on the command text; a fast run declared `full-suite` is listed as broad. An unquoted multi-word reason is cut to its first word, so quote it.
- The comparison of the next three to five real application stories with the baseline is still to be done. Success is not claimed from fewer test runs alone.

### Candidate Verification

- The candidate was built and tested from commit `295c8de`. The release commit differs from it only in this file, which is not packaged.
- `python -B -m unittest discover -s tests -t .` — **PASS**, 1048 tests, 7 skipped, exit 0, run once on a clean LF checkout at a path without spaces, so the distribution tests ran. Individual skip reasons were not printed.
- `python -B scripts/validate_specialist_profiles.py` — **PASS**, exit 0.
- `git diff --check 21c9598 HEAD` — **PASS**, exit 0.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir <empty-output-directory> .` — **PASS**.
- The candidate wheel and sdist have 48 and 49 files, matching the tests' allowlists. They contain no tests, specs, release notes or local paths. All 38 bundled assets are byte-identical to their source files, and the bundle marker is `specfactory-0.8.0`.
- Rebuilding the wheel from the extracted sdist outside the checkout produced a byte-identical wheel.
- Installed the published v0.7.0 wheel, downloaded from its GitHub release, in disposable Spec Kit projects for Copilot, Claude and both, then ran one confirmed v0.8.0 `refresh`. The confirmation was supplied through the CLI's input function, not typed at a terminal. In each case the managed files matched a fresh v0.8.0 install (20, 19 and 35 files; 7, 7 and 13 refreshed). The constitution, `.claude/settings.json` and `.claude/settings.local.json` were unchanged, and readiness exited 0. Refresh keeping customized profiles was not re-checked for this candidate.
- SHA-256 wheel: `edeca734c280ef641a8b8dfa45ee57122185325407d0b364acb635a7c3d8f498`.
- SHA-256 sdist: `59f03ca200f33fc833ccf726bafaba8df0ce1d0c0b47c87ac744c2eb3cad43ab`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Feature 027 QA — **PASS** for both stories, the first with limitations; Code Review found no blocking defect in either. All findings were non-blocking and deferred. The owner accepted both stories, with the unverified behaviour disclosed. The feature-completion run before the merge exited 1 on the distribution module's setup error, caused by the space in the repository path; that module ran in the release run above.
- Published 2026-12-23 UTC as [Spec Factory v0.8.0](https://github.com/mattjohns92/spec-factory/releases/tag/v0.8.0); tag points to commit `74db73575e2d932269c8d3b0472a4427227111cb`.
- Downloaded both release assets after publication and confirmed they are byte-identical to the verified candidate artifacts above.

## v0.7.0 Release Notes

- Stages verification by risk (Feature 026) for Copilot and Claude Code. Engineer runs focused checks while implementing and the broader required verification once, on the delivered tree, when the story is complete. Remediation reruns affected checks, with broader suites only when the change, an earlier failure or the risk justifies them. At readiness every required result must be newer than the code it covers. There is no cap on full-suite runs, and stronger project rules prevail.
- Engineer checks user-facing work against the plan's interaction expectations before the first handoff. QA and Code Review label each finding blocking or non-blocking. Severity decides; a non-blocking finding never starts a remediation cycle on its own, and a blocking in-scope finding is corrected whatever its origin.
- The readiness check gains a read-only `browser-tools` line: INFO when configured, NOT VERIFIED otherwise, never FAIL.
- Factory Retro now analyses several stories at once, ranks recommendations, and says when recurrence cannot be assessed.
- Execution reports are more accurate. `record return --interrupted` marks interrupted intervals; durations show their kind; check scope is derived from the command; missing check telemetry is disclosed instead of shown as zero; cycle and dispatch counts are explained; and the Lead profiles define the dispatch purposes. Older records still report.
- When browser tools are not configured, Factory Lead tells the owner once and runs the UX review as a declared LIMITED review, rather than re-dispatching it through another agent.
- Run `specfactory refresh` to upgrade. Customized managed files, including the shared policy, profiles, skills and scripts, are kept unless you select them, so they won't have the new instructions.
- These are agent instructions, not runtime enforcement. No live Copilot runtime was exercised. Claude Code live runs were limited to single-turn decision exercises and the retro, so full Lead-to-Engineer delivery under the new rules, and Lead recording `--interrupted`, were not observed live. The readiness check cannot see user-level browser configuration.
- Check scope and E2E counts are heuristics that report unknown when unclear. Running separate unit, integration and E2E whole suites once each in one pass is still counted as several full-suite runs and may be flagged as potentially redundant.

### Candidate Verification

- The candidate was built and tested from commit `7e6150a`. The release commit differs from it only in this file, which is not packaged.
- `python -B -m unittest discover -s tests -t .` — **PASS**, 1015 tests, 7 skipped, exit 0, on a clean LF checkout at a path without spaces, so the distribution tests ran.
- `python -B scripts/validate_specialist_profiles.py` — **PASS**, exit 0.
- `git diff --check bdb033f HEAD` — **PASS**, exit 0.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir <empty-output-directory> .` — **PASS**.
- The candidate wheel and sdist have 48 and 49 files, matching the tests' allowlists. They contain no tests, specs, release notes or local paths. All 38 bundled assets are byte-identical to their source files, and the bundle marker is `specfactory-0.7.0`.
- Rebuilding the wheel from the extracted sdist outside the checkout produced a byte-identical wheel.
- Installed the published v0.6.0 wheel in disposable Spec Kit projects for Copilot, Claude and both, then ran one confirmed v0.7.0 `refresh`. In each case the managed files matched a fresh v0.7.0 install (20, 19 and 35 files). The constitution, `.claude/settings.json` and `.claude/settings.local.json` were unchanged, and readiness exited 0. Refresh keeping customized profiles was not re-checked for this candidate.
- SHA-256 wheel: `3d913169939068774833d2c380a11bac510f6546a4785465d69adfd84bf2fe53`.
- SHA-256 sdist: `44029e41261f6ef4349c14a5d5e0405bf83596c241b99756c764323641832ebd`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Feature 026 QA and Code Review — **PASS** or **PASS WITH FINDINGS** for all four stories, after corrections where needed, with no blocking findings open. The owner accepted all four stories, with the unverified behaviour disclosed.
- Published 2026-12-22 UTC as [Spec Factory v0.7.0](https://github.com/mattjohns92/spec-factory/releases/tag/v0.7.0); tag points to commit `a4dff471a4c999afaff539282ea640cba84f8cef`.
- Downloaded both release assets after publication and confirmed they are byte-identical to the verified candidate artifacts above.

## v0.6.0 Release Notes

- Adds execution analytics (Feature 025) for Copilot and Claude Code. Factory Lead records dispatches, returns and rework cycles, and writes `execution-report.md` at story readiness without being asked. Unmeasured values are reported as unknown, never estimated.
- Engineer and QA run checks through `scripts/factory_events.py run`, which records timing and passes the exit status through. Which checks are required is unchanged.
- Adds `.github/hooks/factory-analytics.json` for Copilot, limited to session and subagent start and stop, and a documented opt-in snippet for Claude Code. Recording never blocks delivery.
- Adds a `summary` command across stories, and lets Factory Retro cite these records as evidence.
- Gives the Claude Code Factory Lead the story records that the Copilot one already had.
- Built from a clean LF checkout. v0.5.0 was built with mostly CRLF files, so refresh lists every managed file as outdated once. Customized files are still kept, without the new instructions.
- Inline-code removal from recorded commands is best-effort. VS Code Copilot Chat, PowerShell 7 and interactive Claude Code hooks are unverified.

### Candidate Verification

- `python -B -m unittest discover -s tests -t .` — **PASS**, 941 tests, 7 skipped, exit 0, on a clean checkout.
- `python -B scripts/validate_specialist_profiles.py` — **PASS**, exit 0.
- `git diff --check e061a57 HEAD` — **PASS**, exit 0.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir <empty-output-directory> .` — **PASS**.
- Candidate wheel and sdist have 48 and 49 files, contain no tests, specs, release notes or local paths, and all 38 bundled assets are byte-identical to their source files, with the bundle marker `specfactory-0.6.0`.
- Rebuilding the wheel from the extracted sdist outside the checkout produced a byte-identical wheel.
- Installed the published v0.5.0 wheel in disposable Spec Kit projects for Copilot, Claude and both, then ran one confirmed v0.6.0 `refresh`. The managed files matched a fresh v0.6.0 install in each case, the constitution and `.claude/settings.json` were unchanged, and readiness exited 0.
- With two customized Claude profiles, one adding a `model` setting, refresh kept both and updated the rest.
- SHA-256 wheel: `704e22558792bc9ea2b703a1a6ddebcb9fe5fee63823d465e9d4bad420c41886`.
- SHA-256 sdist: `08cb1e46ddc2ccdc5a32dbce3995c6cacc634de261ab03a56c28518b9af94727`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Feature 025 QA and Code Review — **PASS** for all three stories after corrections, with no blocking findings. All three stories were explicitly accepted by the owner, with the unverified behavior disclosed. A report from a real application story is still outstanding.
- Published 2026-12-18 UTC as [Spec Factory v0.6.0](https://github.com/mattjohns92/spec-factory/releases/tag/v0.6.0); tag points to commit `61ca6f03d2613494072a0055436c31edea56f79d`.
- Downloaded both release assets after publication and confirmed they are byte-identical to the verified candidate artifacts above.

## v0.5.0 Release Notes

- Adds a UX Designer specialist (Feature 024) for Copilot and Claude Code. Factory Lead decides once per feature whether it materially changes what people see or do. If it does, the UX Designer contributes a design during planning, recorded in `plan.md` with no extra approval, and a fresh context attempts user goals in the running app before reading the design or code. Backend-only work gets neither.
- Open critical or major usability findings block story acceptance unless the owner waives them.
- Adds project UX guidelines. On request, Factory Lead drafts `.specify/memory/ux-guidelines.md` and writes or amends it only after owner approval. The file ranks below the constitution, and `init` and `refresh` never create, change or track it.
- Adds on-demand usability audits, which return a prioritized backlog and change nothing.
- `specfactory refresh` now also offers files that are new in the package, for providers whose Factory Lead profile is recorded in the install manifest. Upgrading from v0.4.0 no longer needs a separate `init`.
- A rendered review or audit needs browser tools, which Spec Factory does not install. Without them it is labeled limited.
- These are agent instructions, not runtime enforcement, and results vary between runs. A review or audit is an AI walkthrough, not feedback from real users. Use in a live Copilot session is unverified.

### Candidate Verification

- `python -B -m unittest discover -s tests -t .` — **PASS**, 829 tests, 7 skipped, exit 0.
- `python -B scripts/validate_specialist_profiles.py` — **PASS**, exit 0.
- `git diff --check` — **PASS**, exit 0.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir <empty-output-directory> .` — **PASS**.
- Candidate wheel and sdist have 46 and 47 files, contain no tests, specs or release notes, and all 36 bundled assets are byte-identical to their source files, with the bundle marker `specfactory-0.5.0`.
- Rebuilding the wheel from the extracted sdist outside the checkout produced a byte-identical wheel.
- Installed the published v0.4.0 wheel's files in disposable Spec Kit projects for Copilot, Claude and both, then ran one v0.5.0 `refresh`. The managed files matched a fresh v0.5.0 install in each case, and readiness exited 0.
- SHA-256 wheel: `d46834a3173ce526b43536e9e621579fd0bedbc6b921283c3be27c9509985cd0`.
- SHA-256 sdist: `7dfe820e28d9730a51ad09cedabc4175f48e665e4f99a979e40657815e326e0b`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Feature 024 QA and Code Review — **PASS** for all three stories after corrections, with no blocking findings. Claude agents ran blind browser reviews and audits of a test page with eight planted flaws and found all eight. All three stories were explicitly accepted by the owner, with the unverified behavior disclosed.
- Published 2026-12-17 UTC as [Spec Factory v0.5.0](https://github.com/mattjohns92/spec-factory/releases/tag/v0.5.0); tag points to commit `0f310d9e7ecda7dc7fb9269472af25571cb0dc80`.
- Downloaded both release assets after publication and confirmed their SHA-256 hashes match the verified candidate artifacts above.

## v0.4.0 Release Notes

- Adds the `factory-session-handoff` skill (Feature 023) for Copilot and Claude Code. `/factory-session-handoff` needs no arguments and writes one portable Markdown document with the session's objective, decisions, progress and next action to `specs/<feature>/handoffs/`, or to `.factory/handoffs/` for work outside a feature. Earlier handoffs are never changed.
- Factory Lead resumes from the newest relevant handoff when the owner asks to continue, checks it against the Spec Kit artifacts and current files, which take precedence, and continues with the next authorized action. A handoff grants no approval and is not a stopping point.
- The skill records an explicit, unconditional owner approval in the artifact's status text when it is missing there. Conditional, withdrawn or outdated approvals are not recorded.
- A handoff can carry in-progress work to the other provider, replacing the Feature 020 rule against it. The active Spec Kit integration is still switched only by the owner, between accepted features.
- v0.3.0 installations stay valid without the skill. To add it, run `specfactory refresh`, then `specfactory init`. `init` writes nothing if an existing provider file differs from the package, so customized installations must resolve those conflicts first.
- These are agent instructions, not runtime enforcement. Redaction depends on the agent, so review a handoff before sharing it. Use in a live Copilot session, including Copilot-to-Claude resumption, is unverified.

### Candidate Verification

- Full suite, run as `python -m unittest <module>` for every module under `tests/unit` and `tests/integration`, in parallel: **PASS**, 764 tests, 7 skipped, every module exit 0.
- `python -B scripts/validate_specialist_profiles.py` — **PASS**, exit 0.
- `git diff --check` — **PASS**, exit 0.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir <empty-output-directory> .` — **PASS**.
- Candidate wheel and sdist have 36 and 37 members, contain no tests, specs or release notes, and all 26 bundled assets are byte-identical to their source files, with the bundle marker `specfactory-0.4.0`.
- Rebuilding the wheel from the extracted sdist outside the checkout produced identical wheel contents.
- SHA-256 wheel: `c21a34c1d0fd9899ce40abec34c7497dcbb84234b1b62089dcd26d32b2978e52`.
- SHA-256 sdist: `b4b87973f92c4c279a49f052845cd6f0f26ecfef3d14d09f20c69cc9d1781658`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Feature 023 QA — **PASS WITH LIMITATIONS**, including refresh then init on real v0.3.0 installations for each provider selection; Code Review — **PASS WITH NOTES** after corrections, with no blocking findings. Fresh Claude agents created and resumed handoffs in a disposable `test-app/` project, before the final wording edits to the resume instructions. The story was explicitly accepted by the owner.
- Published 2026-12-15 UTC as [Spec Factory v0.4.0](https://github.com/mattjohns92/spec-factory/releases/tag/v0.4.0); tag points to commit `e2634c90ada965b48e5f49d8ac268b7cf2fd7ec8`.
- Downloaded both release assets after publication and confirmed their SHA-256 hashes match the verified candidate artifacts above.

## v0.3.0 Release Notes

- Ratifies constitution 3.1.0 (Feature 022, Continuous Story Refinement). Before the owner accepts the active story, during implementation, quickstart verification or the acceptance checkpoint, Factory Lead classifies each owner-requested adjustment by its actual and cumulative impact, without asking the owner to classify it.
- A minor, localized refinement (for example, "Add a Settings link to the dashboard") is implemented directly through the normal Engineer workflow, verified with targeted checks and focused QA and review, and returned for acceptance. A meaningful change to the same story amends that story's existing Spec Kit artifacts instead of creating a separate feature. Substantial independent functionality uses the normal new-feature process, and an adjustment requested after acceptance is new work.
- Lead still pauses when a refinement is materially ambiguous, conflicts with other approved requirements, changes the approved plan's approach, raises the story's risk tier, draws in another story's scope, or needs a new consequential risk, cost, permission or action. Acceptance given together with a requested change is treated as a refinement before acceptance. Explicit story acceptance, approval gates and security boundaries are unchanged.
- Engineer and `factory-handoff` gain matching refinement-assignment guidance for both Copilot and Claude Code.
- These are agent instructions, not runtime enforcement. Refinement classification has not been verified in a live Copilot or Claude runtime; this release is intended for real-world pilot use.

### Candidate Verification

- `python -B -m unittest discover -s tests -t .` — 750 tests, `FAILED (failures=1, skipped=7)`, exit 1. The single failure, `test_building_does_not_modify_the_source_distribution_directory`, differed only in a `.git/objects/info/commit-graphs` file rewritten by Git maintenance after the preceding commit; it is not a product defect. Rerun in isolation, `python -B -m unittest tests.integration.test_public_distribution` — **PASS**, 60 tests, `OK`, exit 0. Feature 022 QA earlier observed a clean full run (750 tests, `OK (skipped=7)`).
- `python -B scripts/validate_specialist_profiles.py` — **PASS**, exit 0.
- `git diff --check` — **PASS**, exit 0.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir C:\Users\matt\AppData\Local\Temp\specfactory-v0.3.0-candidate-20261213 .` — **PASS**.
- Candidate wheel and sdist have 34 and 35 members, contain no tests, specs or release notes, and all 24 bundled assets are byte-identical to their source files, with the bundle marker `specfactory-0.3.0`.
- Rebuilding the wheel from the extracted sdist outside the checkout produced identical wheel contents.
- SHA-256 wheel: `325c3abc04dfdc08a92ac173154ff2e1417980ac1fc0fd5bd83fcb9f7a13ef58`.
- SHA-256 sdist: `c838482f3868d9d736a79c54b43075a0b2b43d0ee2c02ad5e593361d47c13cb8`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Feature 022 QA — **PASS**; Code Review — **PASS WITH NOTES**, with no blocking findings. Non-blocking findings were corrected and passed focused re-review. Constitution 3.1.0 and the story were explicitly accepted by the owner. No live provider pilot was run.
- Published 2026-12-12 UTC as [Spec Factory v0.3.0](https://github.com/mattjohns92/spec-factory/releases/tag/v0.3.0); tag points to commit `4e36d80a6f345c76c66f63d98f36440859b93808`.
- Downloaded both release assets after publication and confirmed their SHA-256 hashes match the verified candidate artifacts above.

## v0.2.9 Release Notes

- Ratifies constitution 3.0.0 (Feature 021). Once the specification and plan are approved, Factory Lead owns delivery of the active story and continues authorized work until the story is ready for owner acceptance or a defined stopping point applies; it does not ask the owner to confirm work that is already authorized.
- Adds a structured owner decision request, risk-proportionate verification, reporting of unobtainable evidence as unverified rather than repeatedly pursuing it, and a "ready with limitations" checkpoint state. Failing checks and unresolved blocking findings are never limitations.
- Runs formal QA and Code Review once per coherent story, with focused re-review after corrections; the reviewer receives the actual diff. Evidence records are updated in place.
- Allows controlled pilot use of low-risk Factory self-improvements. Story-level owner acceptance, spec and plan approval, high-risk action approval, and security boundaries are unchanged.
- These are agent instructions, not runtime enforcement. Lead continuation and stopping behavior has not been verified in a live Copilot or Claude runtime; this release is intended for real-world pilot use.

### Candidate Verification

- `python -B -m unittest discover -s tests -t .` — **PASS**, 749 tests, `OK (skipped=7)`, exit 0. The expected missing-root diagnostic appeared; individual skip reasons were not printed.
- `python -B scripts/validate_specialist_profiles.py` — **PASS**, exit 0.
- `git diff --check` — **PASS**, exit 0.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir C:\Users\matt\AppData\Local\Temp\specfactory-v0.2.9-candidate-20261213 .` — **PASS**.
- Candidate wheel and sdist matched the explicit archive allowlists (34 wheel members; 35 sdist members), with all 24 bundled assets byte-identical to their source files and the bundle marker `specfactory-0.2.9`.
- Rebuilding the wheel from the extracted sdist outside the checkout produced identical wheel contents.
- SHA-256 wheel: `6bf442f2399b89b981b3c30e5ba2494e0cb7b171a3b5206a52813f1a3fc5880b`.
- SHA-256 sdist: `63a4e1d5b8b3bf85f03630e9a55b109afe33a77d52554156aa786694b0f00d63`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Feature 021 QA and Code Review — **PASS**; four non-blocking review findings were corrected and passed focused re-review. No live provider pilot was run.
- Published 2026-12-12 UTC as [Spec Factory v0.2.9](https://github.com/mattjohns92/spec-factory/releases/tag/v0.2.9); tag points to commit `b7c4fd900c2fcc2b1bf72878196d32946991603c`.
- Downloaded both release assets after publication and confirmed their SHA-256 hashes match the verified candidate artifacts above.

## v0.2.8 Release Notes

- Adds GitHub Copilot and Claude Code support using shared Factory definitions and provider-native assets.
- Extends standard-repository installation and distribution for Copilot-only (the default), Claude-only, or Both provider assets without overwriting existing project customizations. Gitless workspace mode remains Copilot-only.
- Keeps Spec Kit integration switching separate and owner-operated; users switch integrations at accepted feature boundaries rather than mid-feature.
- Refresh updates only validated assets recorded in the install manifest. It does not silently add another provider.

### Candidate Verification

- `python -B -m unittest discover -s tests -t .` — **PASS**, 748 tests, `OK (skipped=7)`, exit 0. The expected missing-root diagnostic appeared; individual skip reasons were not printed.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint .\build-constraints.txt --out-dir C:\Users\matt\AppData\Local\Temp\specfactory-v0.2.8-candidate-20261212 .` — **PASS**.
- Candidate wheel and sdist matched the explicit archive allowlists (34 wheel members; 35 sdist members), with all 24 bundled assets byte-identical to their source files.
- Rebuilding the wheel from the extracted sdist outside the checkout produced identical wheel contents.
- SHA-256 wheel: `17be08cfdf68504f8de910f9619c14552ad42e8f5795e38a82cbc9de8d72c25d`.
- SHA-256 sdist: `2ba742e024b932a6d5b3409ff9bc50699ee5d244c98e1ca01934bfca4c1bf5f6`.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows AMD64.
- Release-specific version and download-reference review — **PASS**. The full Feature 020 tracked diff review also found no actionable findings.
- Provider CLIs exercised Factory Lead delegation, approval-boundary refusal, and isolated Engineer remediation. No live Spec Kit integration switch was performed.
- Published 2026-12-11 UTC as [Spec Factory v0.2.8](https://github.com/mattjohns92/spec-factory/releases/tag/v0.2.8); tag points to commit `3f3d3d57c58b87e3a708b9e651e6e74ac9ee18e8`.
- Downloaded both release assets after publication and confirmed their SHA-256 hashes match the verified candidate artifacts above.

## v0.2.6 Release Notes

- Adds the manually invoked `factory-retro` skill and distributes it through the existing installer, package, and readiness paths.
- The skill creates evidence-based retrospective reports and must not overwrite an existing report. It uses only session and project evidence available to it; it does not provide hidden session or specialist telemetry access.
- The owner accepted US-003 with live installation, Copilot discovery/invocation, and report-collision behavior unverified. Automated distribution and installer-conflict tests passed, but they do not establish those runtime behaviors.

### Candidate Verification

- The first `python -m unittest discover -s tests -t .` run found two expectation failures: the refresh workflow still expected ten managed assets after the new skill added an eleventh, and the README assertion expected its version-published wording. The refresh test expectations and README text were corrected.
- `python -m unittest tests.integration.test_refresh_workflow.RefreshWorkflow.test_eleven_recorded_updates_and_one_new_skill` — **PASS**, 1 test, exit 0.
- `python -m unittest tests.unit.test_public_package.DistributionMetadataTests.test_release_readme_uses_the_versioned_github_wheel` — **PASS**, 1 test, exit 0.
- Final `python -m unittest discover -s tests -t .` — **PASS**, 698 tests, `OK (skipped=7)`, exit 0. The expected missing-root diagnostic appeared; individual skip reasons were not printed.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir C:\Users\matt\AppData\Local\Temp\specfactory-v0.2.6-candidate .` — **PASS**.
- The candidate wheel and sdist matched the tests' explicit archive allowlists (24 wheel files; 25 sdist files). The bundle marker and `factory-retro` skill contents matched between both archives.
- Rebuilding the wheel from the extracted sdist outside the checkout produced identical wheel contents (24 files).
- Build environment: Python 3.11.0; uv 0.12.13 on Windows x86_64.
- SHA-256 wheel: `ad4f960be44bf01cd706d9e64864492a5711b528e547f486c1f7265e2e79685d`.
- SHA-256 sdist: `97d1c436826605cbe7c251fa155dbdde8a9ccb1a0f6a3367aec481d2b4fec675`.

## v0.2.7 Release Notes

- Expands Factory Lead guidance for scope triage, story checkpoints, and reuse of existing known-issue registries without authorizing unrelated repairs.
- These instructions guide agent behavior but do not provide universal runtime enforcement.
- Feature 019 US-003 remains incomplete: repeated-correction reassessment was not verified. US-004 was accepted by the owner for publication as-is.

### Candidate Verification

- `python -m unittest discover -s tests -t .` — **PASS**, 719 tests, `OK (skipped=7)`, exit 0. The expected missing-root diagnostic appeared.
- `python scripts/validate_specialist_profiles.py` — **PASS**, all five managed specialist profiles are valid.
- `git diff --check` — **PASS**.
- Offline wheel and sdist build — **PASS**; candidate built in a fresh directory outside the checkout.
- Candidate archives matched the explicit allowlists (24 wheel files; 25 sdist files), passed denylist checks, and matched the checkout's packaged asset sources.
- Rebuilding the wheel from the extracted sdist outside the checkout produced identical wheel contents (24 files).
- Build environment: Python 3.11.0; uv 0.12.13 on Windows x86_64.
- SHA-256 wheel: `0a335fbd4987c67aa90b37edba1ee54b4b48e134e3114b2686c9d9d0ddb4b966`.
- SHA-256 sdist: `463676ccb16ecffb0edc4c197523afe9cc4d7c9dd5ff41efa6cbfc268b4ce822`.

## v0.2.5 Release Notes

- Adds incremental story-delivery guidance for story-scoped handoffs, per-story guides and checkpoints, QA/review evidence, and known-issue references.
- Updates the packaged Factory Lead and specialist profiles. These are instructions, not runtime-enforced permission controls.
- The final T029 manual integration was partial: automatic continuation was waived and not tested, and direct native dispatch/authentication telemetry was unavailable.

### Candidate Verification

- The first full-suite attempt found one reliability wording assertion failure. The missing phrase was restored in the source and packaged Code Reviewer profiles; the focused reliability/profile check then passed 91 tests.
- `python -m unittest discover -s tests -t .` — **PASS**, 676 tests, `OK (skipped=7)`, exit 0. The expected missing-root diagnostic appeared; skip reasons were not individually inspected.
- Focused Code Reviewer re-review of the wording correction — **PASS** for the exact guard phrase and source/package parity; this was not a broad diff review.
- `uv build --offline --wheel --sdist --require-hashes --build-constraint ./build-constraints.txt --out-dir <empty-directory-outside-checkout> .` — **PASS**.
- The wheel and source distribution matched the explicit archive allowlists (23 wheel files; 24 sdist files). Rebuilding the wheel from the extracted sdist outside the checkout produced identical wheel contents.
- Build environment: Python 3.11.0; uv 0.12.13 on Windows x86_64.
- SHA-256 wheel: `15aba7386ff29da2a5774af74cb89944871c596dc62e3370a7f1d827e30fa7ca`.
- SHA-256 sdist: `5886dd8c618fb49a6a1e6d3a2b27cfa81c69530c8bc0b409324cd645bd058ae1`.

## v0.2.4 Release Notes

- Adds a Factory Lead bug-fixing workflow using the opt-in Spec Kit bug extension, with Engineer assessment and fixes, read-only QA and separate review.
- Gates consequential high-risk repairs on owner approval and preserves prior reports across linked correction attempts. QA returns evidence for Lead to write the verification report.
- Instructions are not a permission enforcement mechanism. Retry-limit exhaustion and some boundary behavior were not verified in live exercises.

## v0.2.3 Release Notes

- Adds an explicit managed-file refresh with a read-only preview, reviewed batch confirmation, verified backups, and conservative handling of customizations and unknown ownership.
- Supports existing Git repositories and Gitless multi-repository workspaces without changing child repositories. Existing automatic upgrade safeguards remain in place.
- The candidate requires the release verification above and separate owner authorization before any project commit, tag, or publication.

## v0.2.2 Release Notes

- Adds a reusable Requirements Discovery skill and Factory Lead handoff guidance for proportionate interviews, owner-confirmed scope, and preservation of declined optional ideas.
- Keeps specification and plan approval separate from scope confirmation. Agent instructions are not guaranteed enforcement.
- Includes the skill and its upstream attribution in fresh installations. Existing installations are not automatically changed; retain the [side-by-side migration and recovery guidance](README.md#upgrading-an-existing-installation).

The local v0.2.0 and v0.2.1 candidate artifacts remain unpublished and must not be overwritten.

## v0.1.8 Release Notes

- Simplifies Factory Lead and specialist handoffs around the existing Spec Kit workflow and native Copilot tools and permissions. Specification and plan approval, final acceptance, and explicit approval for high-risk actions remain required.
- Does not install the legacy workflow controller or its hook configuration. Controller records and hook telemetry are no longer required for routine work. Native permissions and instructions are not a sandbox.
- Makes model preferences optional: an unset preference inherits the runtime default within the approved cost policy. Configured models and approved fallbacks remain subject to that policy.
- Keeps existing installations unchanged. Automatic upgrades remain disabled; use the [side-by-side migration instructions](README.md#upgrading-an-existing-installation) and review any old hooks and instructions.

## v0.1.7 Workflow Notes

The following describes the published v0.1.7 controls, not the simplified candidate:

1. **Runtime hooks.** The published hooks enforce recognized restrictions only when invoked and honoured by the runtime.
     Hooks also log owner prompts and subagent lifecycle events, and re-inject open-decision context into owner turns. In the tested CLI, a hook process error produced an actual denial, while an internal pre-tool exception is designed to deny state-changing tools and allow recognized read-only tools. A CLI hook timeout may instead fall through to the runtime's normal permission handling; do not assume timeout is fail-closed. Hook crash, internal exception and timeout are distinct cases. Hooks are inert inside the Spec Factory source checkout.
     Terminal command filtering is not a filesystem sandbox. The hook enforces its rules on recognized operations only when the runtime invokes it and honours its decision. Unknown tools, unsupported payload shapes and unclassified shell commands can limit coverage. In the tested Copilot CLI version, subagent lifecycle events were observed but Engineer pre-tool calls were not covered.

Acceptance waivers in v0.1.7 are not passing checks. Use `exception --kind ... --scope ... --reason ... --quote ...` with a recorded owner prompt and a quote that both say exactly:

| Exception kind    | Scope               | Owner prompt and quote (example)                     |
| ----------------- | ------------------- | ---------------------------------------------------- |
| `verification`    | `T001`              | `waive verification for T001 in specs/001-feature`   |
| `review-findings` | `RV1`               | `waive review-findings for RV1 in specs/001-feature` |
| `qa`              | `specs/001-feature` | `waive qa for specs/001-feature`                     |
| `review`          | `specs/001-feature` | `waive review for specs/001-feature`                 |

## Proposed v0.1.5 Release Note Amendment

Do not use v0.1.5 to upgrade. Its automatic replacement can overwrite a concurrent save, and its backup can fail on deep Windows paths. v0.1.6 disables automatic upgrades; fresh installation is supported. Use the [side-by-side migration instructions](README.md#upgrading-an-existing-installation) and keep the original installation. Before release, independently verify no-write refusal, fresh installation, and that recovery reports stranded contents by path without claiming success.