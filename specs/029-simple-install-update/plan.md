# Implementation Plan: Simple Install and Update

**Branch**: `029-simple-install-update`, created locally from `main` when implementation starts (no push) | **Date**: 2026-12-28 | **Spec**: [spec.md](spec.md)
**Status**: Approved by the owner on 2026-12-28
**Basis**: Prepared by Factory Lead from the repository, local tests of uv and Spec Kit, and PyPI documentation. No separate Architect pass was made. Research, interface and design are kept in this file; each story has its own `quickstart.md`.

## Summary

Extend the existing `specfactory` command. `init` gains Spec Kit setup and a single confirmation. A new `update` previews with the newest release, upgrades the command through `uv`, then hands the project to the new version. An owner-approved GitHub workflow publishes already verified release files to PyPI. Python standard library only; no new runtime dependency.

## Technical Context

- Python 3.11+, `uv` 0.12.13 and Spec Kit 1.0.6 in the current environment. Tests use `unittest`.
- `cli.py` already covers three commands in 819 lines, so new behavior goes in two new modules: `src/specfactory/project_setup.py` and `src/specfactory/update.py`.
- File classification, backups, model preservation and change-after-preview checks in `refresh.py` are reused, not rewritten.

## Research: Updating a Running Command

Tested on 2026-12-28 on Windows 11 with a small test package in isolated `uv` folders. The running command called `uv` to update itself.

| # | Test | Result |
| --- | --- | --- |
| R1 | `uv tool install <name>@latest` | **Command left broken**: exit 2, module missing. The test copy was pinned to an exact version. |
| R2 | `uv tool install --force` | **Command left broken**: exit 2. |
| R3 | `uv tool upgrade`, normal install | New version installed and working, but exit 1, because Windows locks the running launcher. The old launcher starts the new version. |
| R4 | R3 repeated for a second upgrade | Same result; a later upgrade outside the command reports nothing to do. |
| R5 | `uv tool upgrade` with the package source unavailable | Exit 1; old version still works. |
| R6 | `uv tool upgrade` when pinned to a version or installed from a wheel file | Exit 0 and nothing changes. |
| R7 | `uv tool run <name>@latest` | Runs the newest version from uv's cache; the installed command is unchanged. |

**Conclusion**: use only `uv tool upgrade`. Its exit status is not reliable in either direction (R3, R6), so success means the installed version equals the version shown in the summary. Linux and macOS are untested.

## Risk Tier

| Story | Tier | Reason |
| --- | --- | --- |
| US-001 | Medium | Installs a tool and runs Spec Kit in a user's project |
| US-002 | High | Replaces the running command and project files |
| US-003 | High | Public, permanent release and publishing identity |

## UX Applicability

**Applicable, terminal text only.** There is no screen for a browser-based UX review. QA attempts each user goal in a real terminal, and Code Review checks wording. Expected output, with illustrative values:

```text
> specfactory init
Project: C:\work\shop
Which assistant will you use? [1] Claude  [2] Copilot: 1

This will:
  1. Install the Spec Kit command (specify-cli 1.0.6) on this machine
  2. Set up Spec Kit for Claude in this project
     Spec Kit will ask whether to continue in a non-empty folder; "yes" will be answered for you.
     It may reformat .claude/settings.json.
  3. Add 28 Spec Factory files
Your existing files are otherwise kept. Continue? [y/N]:
```

```text
> specfactory update
Command: 0.10.0 -> 0.11.0
Project: 3 files to add, 12 to update, 2 kept because you edited them
  kept: .claude/agents/engineer.md
  kept: .claude/rules/software-factory.md
Update now? [y/N]:
```

## Design Decisions

### `init`

1. **Inspect first, without installing.** If the Spec Kit command is missing but the project has Spec Kit files, their status is checked by running the supported version from uv's cache. A bad setup is therefore found before anything is installed.
2. **Three project states.** *Absent*: no `.specify` folder and no Spec Kit-named agent, skill, prompt or command files for either provider. *Working*: passes the existing readiness check. *Anything else*: stop and list what was found.
3. **Provider.** `--provider` wins, then the active integration, then the question. `both` with no Spec Kit asks which integration should be active. An active integration other than Claude or Copilot stops the run.
4. **Spec Kit setup.** After confirmation, run `specify init --here --integration <key>` with the platform's script type and `y` as its only input. The existing guard against `--force` stays. Presence is checked again immediately before running. Success requires a passing status check afterwards, because a cancelled setup exits 0.
5. **Model questions are removed** from `init` and replaced by one line of guidance.
6. **Recovery.** A rerun continues from a working Spec Kit. If Spec Kit is left partial, the message lists new and changed paths and leaves cleanup to the user.

### `update`

1. **Check eligibility.** Read uv's receipt for the installed command. If it is absent, pinned, or tied to a file or URL, show `uv tool install --force specfactory` for the user to run themselves, and stop. An uninstalled command already at the latest version may continue with the project only.
2. **Preview from the newest version.** Run `uv tool run specfactory@latest` with a hidden project-plan command. It returns its version, file counts, kept and conflicting paths, and a fingerprint of the plan. This uses the user's own package source settings and needs no separate PyPI client. It downloads to uv's cache only.
3. **Confirm once.** Nothing to do means no question. Outside an installation, only the command is offered.
4. **Upgrade, then verify.** Run `uv tool upgrade specfactory`, then ask the installed version in a new process. If it is not the previewed version, stop before the project. All modules needed afterwards are loaded beforehand, because their files are replaced.
5. **Apply with the new version.** A new process recalculates the plan and applies it only if the fingerprint matches. Otherwise nothing is replaced and the user is asked to run `update` again.
6. **Conflicts.** Unknown files are kept, listed and reported as incomplete, as `refresh` does today. Kept edited files alone still count as success.
7. **Workspaces** are recognized from their existing record; `--workspace` is accepted but not required.

The hidden plan command is an interface between different versions, so its output carries a format number. An unknown number stops the update with nothing changed.

### Existing commands

- `refresh` is hidden from help and otherwise unchanged. `upgrade --recover` is unchanged; plain `upgrade` points to `update` and still exits non-zero.
- `init --non-interactive --yes` keeps its current limits. `update --non-interactive --yes` authorizes both the command and the project update.

### Publishing

1. A manually started GitHub workflow takes an existing release tag. It downloads that release's wheel and source archive, so PyPI receives the same files that were verified. It does not rebuild them.
2. It stops unless the tag, package version and bundle marker match, and the SHA-256 hashes equal those recorded in `RELEASING.md` at that tag.
3. Publishing runs in a separate job in a protected `pypi` environment that requires the owner's approval each time. Only that job can request the short-lived PyPI identity. There is no stored token.
4. Third-party actions are reviewed, pinned to full commit hashes and recorded with their licence.
5. A PyPI "pending publisher" does not reserve the name. If someone else registers `specfactory` first, publishing stops and the name returns to the owner as a decision.

## Changes by Story

### US-001: `init`

- `project_setup.py`, `cli.py`, package and test allowlists.
- Tests: the three Spec Kit states for each provider, name collisions, declined and cancelled setup, partial failure, detection, `both`, scripted use, workspaces, and real Spec Kit runs in disposable projects.

### US-002: `update`

- `update.py`, a plan and fingerprint function in `refresh.py`, `cli.py`, and tests.
- `specfactory refresh` becomes `specfactory update` in Factory Lead, `factory-handoff`, `factory-ux-audit` and the readiness check. Edit the sources, then regenerate provider assets and this repository's copies.
- Tests: two built versions in a local package source with isolated `uv` folders, including a real self-update on Windows, unavailable source, pinned and URL installs, edited, unknown and changed files, interruption, workspaces, and projects installed by v0.8.0 and v0.9.0.

### US-003: Publishing

- `.github/workflows/publish.yml`, a small release-check script with tests, `RELEASING.md`, and the README quick start, update and existing-user sections. README tests change to require version-free commands.
- Prepared as v0.10.0. Feature-completion verification runs here.

## Owner Actions for US-003

1. Create a PyPI account with two-factor authentication.
2. Add a pending publisher for this repository, the `publish.yml` workflow and the `pypi` environment. Exact values will be supplied.
3. Create the `pypi` environment in GitHub with yourself as required reviewer.
4. Separately approve the push, the GitHub release and the PyPI publication.

US-003 can be accepted before publication with installation by name reported as unverified. After publication it is checked on a clean environment.

## Verification

- Full suite once before changes, then focused modules while working and story verification once per story. The full suite runs again at US-002 because of its risk, and at US-003.
- Independent test groups run side by side with a small process limit; the load-sensitive relocation test runs alone. No test is skipped to save time.
- QA and Code Review examine each finished story. Self-update tests use isolated `uv` folders and never touch the owner's installed tools.
- Linux is checked in a container if Docker is available; otherwise it is reported as unverified. macOS is unverified.

## Constitution Check

- **I, II**: existing Spec Kit workflow and approval gates. Pushes, releases and account setup stay with the owner.
- **IV**: tiers above; failure cases are tested for both High stories.
- **V**: machine and project changes are listed before consent, least privilege for publishing, backups before replacement, pinned actions.
- **VI**: extends the current command; no service, dependency or extra tool beyond `uv`.
- **VII**: ordinary Git revert undoes the source change. A PyPI version cannot be replaced; a faulty one is withdrawn and followed by a new version.

No exceptions or constitution amendments are needed.

## Risks

- **uv behavior may change.** Success is judged by the installed version, and a failed check leaves the project alone. The message gives the manual reinstall command.
- **An upgrade could be interrupted while uv replaces files.** The project is not touched, and the same reinstall command repairs the installation.
- **Spec Kit prompts may change.** Setup uses the supported version, sends one answer, and verifies the result.

## Sources

- [Creating a PyPI project with a trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
- [Publishing with a trusted publisher](https://docs.pypi.org/trusted-publishers/using-a-publisher/)
- [Publishing with GitHub Actions](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/)
