# Feature Specification: Managed-File Refresh

**Feature Branch**: Current checkout; no branch created

**Created**: 2026-12-02

**Status**: Approved by owner on 2026-12-02; implementation plan awaiting approval

**Input**: Owner request "Spec Factory — Simplify the Update Experience"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Refresh an existing installation (Priority: P1)

An owner updates Factory-managed files in an existing project or Gitless multi-repository workspace using the currently installed Spec Factory package. A single clear preview and confirmation replace routine manual conflict resolution.

**Why this priority**: Existing installations must receive updated profiles and skills without treating known, uncustomized managed files as unexplained conflicts.

**Independent Test**: In a disposable installation, present ten older, recorded, uncustomized managed files and one newly packaged skill. Approve the refresh and verify all ten updates and the new skill are installed without manually moving the existing files.

**Acceptance Scenarios**:

1. **Given** a recorded managed file matches its installed fingerprint but differs from the current packaged file, **When** the owner previews a refresh, **Then** the file is identified as managed and outdated and included in the proposed replacements.
2. **Given** ten such outdated files and one new skill with available destinations, **When** the owner reviews the preview and confirms the proposed refresh once, **Then** all ten files are replaced and the skill is installed, with verified backups for replaced files.
3. **Given** an installed file already matches the packaged version, **When** the owner refreshes, **Then** it is reported as unchanged and not replaced.
4. **Given** a Gitless workspace containing multiple child repositories and unrelated dirty or untracked files, **When** the owner runs `specfactory refresh --workspace`, **Then** only approved Factory-managed workspace-root paths and necessary refresh metadata or backups are changed, and child repositories and unrelated work remain unchanged.
5. **Given** a fresh installation followed by a refresh, **When** the package has not changed, **Then** the refresh reports that managed files are up to date; repeating it remains safe.

---

### User Story 2 - Review customizations and ownership conflicts (Priority: P1)

An owner sees where a managed file was locally customized and can preserve it or explicitly approve replacement after backup. Unrecognized ownership is never treated as permission to overwrite.

**Why this priority**: Updating the Factory must not silently discard users' changes or take ownership of their files.

**Independent Test**: Modify a recorded managed profile, add custom agent and skill files, and place a file of unknown ownership at a newly packaged destination. Review the preview and test both keeping and explicitly replacing the modified profile.

**Acceptance Scenarios**:

1. **Given** an installed managed file differs from its recorded installed fingerprint and from the packaged version, **When** it is previewed, **Then** it is identified as locally customized and its differences from the packaged version are presented before a choice is made.
2. **Given** one or more reviewed customized managed files, **When** the owner chooses to keep them, **Then** their contents remain unchanged; **When** the owner explicitly selects them for replacement and confirms, **Then** each is backed up and verified before replacement. The owner can approve multiple reviewed replacements together.
3. **Given** a destination is occupied but available metadata cannot establish Factory ownership, **When** the file is previewed, **Then** the conflict and path are explained, the file is not silently overwritten, and a clear resolution option is provided.
4. **Given** user-created agents or skills outside the explicitly approved managed paths, **When** refresh runs, **Then** those files remain unchanged.
5. **Given** identifiable configured model preferences, **When** an affected managed file is refreshed, **Then** preferences are carried forward where safe; otherwise the proposed change is highlighted before the owner can approve replacement. User-specific configuration is not changed without explicit authorization.

---

### User Story 3 - Recover safely from failed or declined refreshes (Priority: P1)

An owner can inspect a proposed refresh without changing the workspace, decline it, and recover replaced files from a clearly identified backup. Failures are reported honestly with affected paths.

**Why this priority**: A convenient update is useful only if it protects existing work and makes recovery understandable.

**Independent Test**: In disposable installations, decline a preview and simulate backup and installation failures. Compare original contents, inspect the reported paths and restore a replaced file from the reported backup.

**Acceptance Scenarios**:

1. **Given** any proposed refresh, **When** the owner previews it or declines confirmation, **Then** no workspace files, configuration, metadata, or backup locations are modified.
2. **Given** a replacement cannot be backed up and verified, **When** refresh attempts that replacement, **Then** it refuses the replacement, preserves the existing file, and reports the affected path and failure.
3. **Given** a conflict or partial failure, **When** refresh ends, **Then** available file versions and backups remain available, exact affected paths and completed versus incomplete actions are reported, and the result is not reported as full success.
4. **Given** files were replaced, **When** refresh finishes, **Then** it reports the backup location and straightforward restoration instructions, along with installed files and preserved settings.

### Edge Cases

- Missing, invalid, unsupported or incomplete installation metadata must not turn unknown ownership into permission to overwrite; the owner receives actionable information.
- A new packaged file whose destination is occupied is a conflict, not a new file to overwrite.
- If an installed file already equals the packaged file, it is unchanged even if its recorded fingerprint differs; metadata must not misrepresent a kept customization as the newly installed version.
- Unreadable files, non-regular files, links, obstructed paths, and changed destinations must not cause unrelated files or child repositories to be modified; affected paths and failures are reported.
- A package asset no longer listed as managed is not automatically deleted.
- Unavailable confirmation or a declined selection must not authorize modifications.
- A concurrent change can affect the outcome; the feature must not claim race-free behavior without evidence.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The product MUST provide an explicit `specfactory refresh` command, distinct from fresh installation, using the currently installed Spec Factory package as the source of managed files.
- **FR-002**: Refresh MUST support existing Git-repository installations and Gitless multi-repository workspaces under existing installation conventions, including `--workspace`.
- **FR-003**: Refresh MUST use available installation metadata and content comparisons to identify managed files and distinguish unchanged, outdated uncustomized, locally customized, new, and unknown-ownership destinations. It MUST NOT assert ownership or lack of customization without sufficient evidence.
- **FR-004**: Before any workspace modification, refresh MUST provide a concise preview identifying affected paths and classifications, including differences for locally customized managed files, unknown-ownership conflicts, and model-preference changes that cannot safely be carried forward.
- **FR-005**: The owner MUST be able to keep customized managed files or explicitly select them for replacement, and approve multiple reviewed managed-file replacements together. A single final confirmation MUST authorize the selected refresh actions; absent or declined confirmation MUST cause no writes.
- **FR-006**: After confirmation, refresh MUST install new packaged managed agents and skills at available destinations and replace approved outdated managed files, while skipping unchanged and owner-preserved files.
- **FR-007**: Unknown ownership MUST NOT be silently overwritten. Refresh MUST explain the conflict and offer a clear resolution option without assuming the file is Factory-owned.
- **FR-008**: Existing files selected for replacement MUST be backed up and the backup verified before replacement. If backup or verification fails, the affected replacement MUST be refused and its original preserved.
- **FR-009**: Refresh MUST identify the backup location and provide straightforward restoration instructions for replaced files.
- **FR-010**: Refresh MUST preserve safely identifiable configured model preferences when refreshing affected managed files; if safe preservation cannot be established, it MUST highlight the change before replacement. It MUST NOT change user-specific configuration without explicit authorization.
- **FR-011**: Refresh MUST NOT modify application source, feature specifications, plans or tasks, independent child Git repositories or their metadata, unrelated dirty or untracked files, or custom agents and skills outside explicitly approved managed paths.
- **FR-012**: Installation metadata MUST accurately describe the actual installed state after successful or partially successful actions, without recording a kept or failed file as successfully replaced. If metadata cannot be safely updated, the result MUST be reported as incomplete.
- **FR-013**: Conflicts and partial failures MUST preserve available versions, identify exact affected paths, distinguish completed and incomplete actions, and not be reported as full success.
- **FR-014**: Preview MUST be read-only, including installation metadata, workspace configuration and backups. Completion reporting MUST identify installed files, preserved settings, and the backup location when backups exist.
- **FR-015**: The existing fresh-installation and upgrade safeguards MUST remain effective. The refresh MUST NOT require an automatic three-way merge, a broad synchronization framework, or a new workflow controller or approval engine.
- **FR-016**: Documentation MUST distinguish installation from refresh and provide a simple workspace refresh example and backup restoration guidance.
- **FR-017**: Acceptance verification MUST use disposable installations and cover fresh install followed by refresh, older managed profiles, a new skill, custom agents and skills, model preferences, locally modified managed profiles, repeat refresh, backup failure, unknown ownership, and a Gitless workspace with multiple child repositories and unrelated dirty files.
- **FR-018**: Acceptance verification MUST include a CB Web App-inspired fixture with ten existing managed-file conflicts and one new skill, and verify that approved safe refresh requires no manual movement of those ten files. Child repositories MUST be verified unchanged.

### Key Entities

- **Managed file**: A Factory-provided destination with ownership supported by installation metadata; its installed content may be unchanged, outdated, or locally customized.
- **Refresh preview**: The proposed file classifications, differences, conflicts, settings effects and selected actions presented before confirmation.
- **Backup**: A verified copy of a file before replacement, identified by location so the owner can restore it.
- **Installation metadata**: Records of managed destinations and installed fingerprints used to assess ownership and installed state.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the ten-conflict and one-new-skill fixture, one reviewed and confirmed refresh replaces all ten eligible managed files and installs the new skill without manual relocation.
- **SC-002**: Each requested disposable acceptance scenario in FR-017 and FR-018 verifies its stated outcome, including unchanged child repositories and unrelated work.
- **SC-003**: In preview-only and declined-confirmation scenarios, workspace contents and metadata remain unchanged.
- **SC-004**: Every replaced existing file in acceptance tests has a verified backup and can be restored using the reported location and instructions; a simulated backup failure leaves the affected original intact.
- **SC-005**: Unknown ownership, customized files and any settings that cannot safely be preserved are visible before replacement, and partial failures are not reported as full success.

## Assumptions

- Installation metadata provides ownership and fingerprints where present; a fingerprint does not by itself provide the historical content needed for a three-way merge.
- The preview compares the current installed content with the current package; it does not promise reconstruction of a historical version.
- Unknown ownership can be resolved by explaining how to inspect and resolve the conflict; this does not imply automatic adoption or overwrite.
- Files no longer supplied by the package are not removed automatically.
- No additional performance, capacity, or workload target is imposed.
- Development uses disposable installations; the actual CB Web App is not modified. No commit, push, tag, or publication is authorized by this request.
