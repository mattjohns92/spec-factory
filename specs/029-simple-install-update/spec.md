# Feature Specification: Simple Install and Update

**Feature Branch**: `029-simple-install-update` (to be created locally when implementation starts)
**Created**: 2026-12-28
**Status**: Specification approved by the owner on 2026-12-28, including the five details presented with it. Plan approved separately on 2026-12-28.
**Input**: "I really would love to just get our own cli that we can just go specfactory update or specfactory init and everything just works."

**Problem**: Every install or update needs a long web address containing a version number. `init` stops if Spec Kit is not already set up, `upgrade` refuses to upgrade, and `refresh` asks the user to type file paths.

**Outcome**: Install Spec Factory once per machine with `uv tool install specfactory`. After that, `specfactory init` and `specfactory update` are the only commands most users need.

## Owner Decisions (2026-12-28)

| Decision | Origin |
| --- | --- |
| `init` takes a Git project from nothing to ready; `update` brings everything up to date | Owner request |
| Publish to PyPI | Approved recommendation |
| `update` covers the command itself and the current project, with one confirmation; edited files are kept | Approved recommendation |
| `init` installs the Spec Kit command and sets up Spec Kit when missing. This replaces the earlier rule that Spec Factory never initializes Spec Kit | Approved recommendation |
| The provider follows the project's active Spec Kit integration | Approved recommendation |
| `refresh` becomes a hidden, project-only command; `upgrade` remains only for recovery | Approved recommendation |

## Evidence (2026-12-28)

Checked with Spec Kit 1.0.6 on Windows in throwaway Git projects. Other platforms are unverified.

| # | Finding |
| --- | --- |
| E1 | Spec Kit can be set up in a non-empty project without `--force` by answering its "directory is not empty" question. This worked for Claude and Copilot. |
| E2 | Existing project files kept their content. For Claude, `.claude/settings.json` was reformatted. |
| E3 | An existing `speckit-plan` skill was overwritten without a specific warning. An existing constitution and specification template were kept. |
| E4 | Spec Kit reports success (exit status 0) even when its setup is cancelled. |
| E5 | Neither `specfactory` nor `spec-factory` had a public PyPI project. The name is not reserved until the first release. |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Set up a project with one command (Priority: P1)

A developer runs `specfactory init` in a Git project. It works out what is missing, shows one short plan, asks once, and leaves the project ready to use.

**Why this priority**: Setup is where new users meet the most manual steps.

**Independent Test**: Run `init` from a locally built package in disposable Git projects with no Spec Kit, a working Spec Kit, and a partial Spec Kit.

**Acceptance Scenarios**:

1. **Given** a Git project without Spec Kit, **When** the user runs `init`, chooses Claude or Copilot and confirms once, **Then** Spec Kit and Spec Factory are set up and the result says whether the project is ready.
2. **Given** the Spec Kit command is not installed, **When** the user confirms the plan, **Then** it is installed as part of the same run without a second confirmation.
3. **Given** a project whose active Spec Kit integration is Claude or Copilot, **When** the user runs `init`, **Then** the matching provider is selected without a question.
4. **Given** `--provider` is supplied, **Then** it takes precedence over detection, and existing compatibility rules still apply.
5. **Given** any plan that sets up Spec Kit, **Then** it states, before confirmation, each step, that Spec Kit's "directory is not empty" question will be answered for the user, and that Spec Kit may reformat existing agent settings.
6. **Given** a partial or invalid Spec Kit setup, or any existing file or folder using Spec Kit's names without a valid setup, **When** the user runs `init`, **Then** it stops before changing anything and names what it found.
7. **Given** the user declines, **Then** nothing on the machine or in the project changes.
8. **Given** Spec Kit setup does not finish, **Then** `init` detects this from the resulting project state, does not install Spec Factory, and explains what changed and what to do next.

---

### User Story 2 - Update everything with one command (Priority: P2)

A developer runs `specfactory update` in a project. It finds the newest release, shows a short summary, asks once, then updates the command and the project.

**Why this priority**: Updates happen for every release and every project, but need an installed project first.

**Independent Test**: Publish two versions to a local test package source, install the older one, and update disposable projects with unedited, edited and conflicting files.

**Acceptance Scenarios**:

1. **Given** a newer release, **When** the user runs `update`, **Then** a summary shows the current and new versions and how many project files will be added, updated and kept, before anything changes.
2. **Given** the user confirms, **Then** the command is updated first, and the project is then updated from that same new version without another question.
3. **Given** files the user has edited, **Then** they are kept unchanged and listed by path.
4. **Given** files the user has not edited, **Then** they are updated, and saved model choices are preserved.
5. **Given** the command cannot be updated, **Then** the project is unchanged and the message explains the cause.
6. **Given** the command is current but the project is older, **Then** only the project is updated.
7. **Given** everything is current, **Then** it says so and asks nothing.
8. **Given** `--dry-run`, **Then** full file differences are shown and nothing changes.
9. **Given** a folder without Spec Factory, **Then** `update` offers to update only the command and points to `init`.
10. **Given** an existing installation made with an earlier release or a multi-repository workspace, **Then** `update` works there without reinstalling, and child repositories are not changed.

---

### User Story 3 - Install by name (Priority: P3)

A developer installs Spec Factory with `uv tool install specfactory`, without finding a version or web address. The owner publishes each release through a controlled, approved step.

**Why this priority**: It completes the experience, but `init` and `update` can be built and tested first. It must be finished before the new instructions are announced.

**Independent Test**: Check the release process without publishing. After the owner approves the first real release, install it by name on a clean environment and run `init`.

**Acceptance Scenarios**:

1. **Given** a published release, **When** a user runs the install command, **Then** `specfactory` is available in any folder.
2. **Given** a release is prepared, **Then** nothing is published until the owner approves that release.
3. **Given** publishing runs, **Then** it uses a trusted link between GitHub and PyPI, with no stored password or token.
4. **Given** the package version does not match the release, or its checks fail, **Then** publishing stops.
5. **Given** the README quick start, **Then** it uses only the short commands and tells existing users how to move to them once.

### Edge Cases

- **Not a Git project, or not its root**: `init` stops and explains; it does not run `git init`.
- **Unsupported active integration**: `init` stops and explains; it never switches integrations.
- **`--provider both` without Spec Kit**: the user chooses which integration Spec Kit should use; both sets of Factory files are installed.
- **`init` in a project that already has Spec Factory**: it still adds missing files or a requested provider, and points to `update` for newer versions.
- **`init` interrupted after Spec Kit succeeds**: running it again continues from there.
- **No internet or PyPI unavailable**: `update` says it could not check for a release and changes nothing.
- **Command not installed through `uv tool`** (for example, run temporarily with `uvx`): if it is not the latest version, `update` shows the one-time install command and changes nothing.
- **Windows locks the running command**: updating must still work, or fail without damaging the installed command.
- **Project files change after the summary**: affected files are not overwritten.
- **Project update interrupted**: the message lists what was completed, and running `update` again finishes the rest.
- **Project is newer than the command after updating**: nothing is downgraded.

## Requirements *(mandatory)*

### Functional Requirements

**Setup**

- **FR-001**: `init` MUST detect what is missing and present one plan covering every machine and project change.
- **FR-002**: `init` MUST ask for one confirmation. The only other question allowed is the provider or integration, when it cannot be determined.
- **FR-003**: After confirmation, `init` MUST install the supported Spec Kit command version if none is installed, set up Spec Kit if absent, install Spec Factory, and report readiness.
- **FR-004**: `init` MUST set up Spec Kit only when no Spec Kit files are present. It MUST NOT repair, upgrade, switch or overwrite an existing setup, or use `--force`.
- **FR-005**: `init` MUST confirm Spec Kit setup from the project's resulting state, not from the exit status alone.
- **FR-006**: The provider MUST follow the active Spec Kit integration unless `--provider` is supplied.
- **FR-007**: `init` MUST NOT ask model-preference questions. It MUST show how to set them later.

**Update**

- **FR-008**: `update` MUST show the version change and project file counts from the new version before one confirmation, with no installed command or project change before it.
- **FR-009**: `update` MUST update the command before the project, and MUST NOT change the project if that fails.
- **FR-010**: `update` MUST update unedited managed files, add files new to the installed providers, keep and list edited files, and never adopt or overwrite unknown files.
- **FR-011**: `update` MUST NOT add a provider, change Spec Kit, or change model preferences.
- **FR-012**: The default summary MUST be short; full differences MUST be available with `--dry-run`.

**Compatibility**

- **FR-013**: `refresh` MUST remain available but hidden from help. It updates only the project from the installed version, and MUST keep its existing option to replace selected edited files.
- **FR-014**: `upgrade --recover` MUST keep working. `upgrade` without it MUST change nothing and point to `update`.
- **FR-015**: Existing `init` options, installation records and workspaces MUST keep working. Workspaces remain Copilot-only and still require Spec Kit to be set up first.
- **FR-016**: Without a terminal, `init` and `update` MUST only preview unless `--non-interactive --yes` is supplied. For `init`, those options MUST keep their current meaning: they authorize installing Spec Factory, not installing or setting up Spec Kit.
- **FR-017**: Every stop or failure MUST state what changed, what did not, and the next step, and MUST return a non-success exit status.

**Publishing and guidance**

- **FR-018**: Each release MUST be publishable to PyPI only after explicit owner approval, without stored publishing credentials.
- **FR-019**: Publishing MUST stop if the version, contents or required checks do not match the approved release.
- **FR-020**: The README and installed guidance MUST use the new commands, including a one-time step for existing users. Guidance that recommends `refresh` for updates MUST recommend `update`.

### Key Entities

- **Installed command**: The `specfactory` version on the machine.
- **Project installation**: The managed files, providers and version recorded in a project or workspace.
- **Managed file**: A file supplied by Spec Factory; it is new, unedited, edited or conflicting.
- **Release**: An owner-approved version available on PyPI.

## Success Criteria *(mandatory)*

- **SC-001**: After the one-time install, a Git project with no Spec Kit becomes ready using one command, at most one choice and one confirmation.
- **SC-002**: An outdated command and project are both brought up to date using one command and one confirmation.
- **SC-003**: No normal install or update instruction contains a version number or download address.
- **SC-004**: In every tested update, 100% of edited and unknown files are unchanged.
- **SC-005**: In every tested refusal, declined confirmation or failed command update, the project is unchanged.
- **SC-006**: Existing installations covered by the current refresh tests can be updated without reinstalling.

## Assumptions

- Users have Git, Python 3.11 or newer, and `uv`. Installing these is not part of this feature.
- The owner creates the PyPI account, turns on two-factor authentication and links it to GitHub.
- Existing GitHub Releases continue, and older wheels remain available.
- Spec Kit is installed at the version Spec Factory currently supports.

## Out of Scope

- Switching Spec Kit integrations.
- Upgrading or repairing an existing Spec Kit.
- Automatic background updates.
