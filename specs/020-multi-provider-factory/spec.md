# Feature Specification: Multi-Provider Software Factory

**Feature Branch**: Not created; current checkout retained

**Created**: 2026-12-09

**Status**: US-003 accepted by the owner on 2026-12-11; Feature 020 remains in progress

**Input**: Owner request to support GitHub Copilot and Claude Code in one Software Factory, with shared engineering standards, provider-specific native integrations, installer selection, and provider choice between accepted features.

The feature prioritizes reliable, complete workflows and fewer routine owner steps over execution speed, without reducing required approval gates.

## Owner Decisions (2026-12-09)

- The shared Factory policies and workflows have one provider-neutral source, with provider-native adapters for each supported coding assistant.
- Factory installation supports Copilot, Claude, or Both; Copilot-only remains the default. Adding or changing provider assets is additive and does not remove previously installed provider assets or customizations.
- Both Factory adapters may be present in one application repository. Spec Kit's provider integration is changed with its native `specify integration switch <key>` command; the Factory does not force-install both integrations. Provider switching is sequential, not simultaneous Spec Kit integration use.
- Only GitHub Copilot and Claude Code are in scope. Conversation history is not transferred. The owner approved this specification on 2026-12-09; implementation remains gated on separate approval of the plan.
- **Workspace boundary (planning clarification, 2026-12-09)**: New provider modes target standard application Git repositories. Existing Gitless workspace installation remains unchanged; adding Claude/Both modes to workspace installs is deferred.
- **Story allocation (owner-approved, 2026-12-09)**: US-001 includes the provider-native agent and skill assets required for a complete installation. US-002 validates runtime behavior and policy consistency in both providers; story order and acceptance checkpoints remain unchanged.

## Owner Clarification (2026-12-11)

- Provider changes are intended between features, not during an in-progress feature. Finish and accept the current feature with its chosen provider before changing the active Spec Kit integration and starting a new feature with another provider.
- The owner performs any Spec Kit integration change with Spec Kit's native command. Factory agents and installation commands do not invoke the switch, force-install integrations, transfer conversation history, or claim to resume an in-progress feature in another provider.
- Previously accepted feature artifacts remain available as project records; the next feature starts from its own approved requirements and plan.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Select and install Factory providers (Priority: P1)

A developer installs the Software Factory into an application repository and chooses GitHub Copilot, Claude Code, or both. The selected provider assets are available without overwriting existing project customizations. Existing Copilot users retain the current default experience.

**Why this priority**: Provider selection is the entry point to using the Factory with either supported assistant.

**Independent Test**: Install into clean disposable repositories using each provider mode, then repeat installation using a different mode in a repository with existing Factory assets and local customizations.

**Acceptance Scenarios**:

1. **Given** a clean supported Spec Kit repository and no provider selection, **When** the Factory is installed, **Then** Copilot-only is selected and its existing Factory experience remains available.
2. **Given** a clean supported repository, **When** the owner selects Claude-only, **Then** the Claude Code Factory experience is installed without replacing unrelated project instructions or settings.
3. **Given** a clean supported repository, **When** the owner selects Both, **Then** the repository receives Factory assets for both providers without installing both Spec Kit integrations together.
4. **Given** a repository with a Factory installation and local customizations, **When** another provider mode is installed or selected, **Then** the new provider assets are added without deleting prior provider assets or overwriting customizations.

### User Story 2 - Use consistent Factory roles in either provider (Priority: P1)

A developer invokes Factory Lead and the appropriate specialists in Copilot or Claude Code. Each provider uses its native agent, skill, instruction, tool, and delegation mechanisms while following the same Factory authority, scope, QA, review, and completion policies.

**Why this priority**: Provider support is useful only if the existing Factory responsibilities and quality expectations remain consistent.

**Independent Test**: In each available provider runtime, verify role discovery and invocation, a bounded specialist delegation, scope/approval handling, QA and review behavior, and accurate reporting of any unavailable capability.

**Acceptance Scenarios**:

1. **Given** a repository configured for a supported provider, **When** a developer invokes Factory Lead, **Then** the provider discovers the role and it follows the shared Factory policies.
2. **Given** a Factory Lead task that requires specialist work, **When** the Lead delegates, **Then** the provider's native delegation mechanism is used and the assigned specialist retains its approved responsibility and authority.
3. **Given** a task that requires owner approval before implementation, **When** the workflow runs in either provider, **Then** implementation does not proceed before that approval.
4. **Given** a runtime capability differs or cannot be verified, **When** Factory reports workflow readiness, **Then** it identifies the limitation rather than claiming equivalent behavior without evidence.

### User Story 3 - Change providers between features (Priority: P1)

A developer finishes and accepts a feature with one provider, then chooses the other provider for a new feature in the same repository. Both Factory asset sets remain available, and the owner changes Spec Kit's active integration between features using its native command.

**Why this priority**: The owner can choose the most suitable supported assistant for each new feature without recreating the Factory installation or losing accepted project records.

**Independent Test**: Verify that both Factory asset sets can coexist, the active Spec Kit integration is not changed by Factory installation or readiness checks, and user-facing guidance limits provider changes to accepted feature boundaries. No in-progress feature handoff is required or claimed.

**Acceptance Scenarios**:

1. **Given** a feature is complete and accepted with one provider, **When** the owner prepares to start a new feature with the other provider, **Then** both Factory asset sets and the accepted feature's repository artifacts remain available.
2. **Given** the active Spec Kit integration does not match the provider selected for installation or readiness, **When** a Factory command checks the repository, **Then** it reports the native Spec Kit command needed and does not invoke it or write project files.
3. **Given** a feature is still in progress, **When** a provider change or cross-provider continuation is requested, **Then** Factory guidance says to finish and accept the feature first and does not claim that an in-progress handoff is supported.
4. **Given** the owner starts a new feature after changing Spec Kit's active integration, **When** the new provider begins work, **Then** it uses that feature's own approved requirements and repository records without relying on transferred conversation history.

### User Story 4 - Upgrade and verify provider support (Priority: P2)

A maintainer updates the Factory installation and distribution while retaining installed provider assets, current Copilot behavior, and a verifiable account of provider compatibility.

**Why this priority**: Reliable distribution and upgrades prevent new provider support from breaking existing installations or providing false compatibility assurances.

**Independent Test**: Build and inspect the distribution, install or upgrade all provider modes in disposable repositories, verify managed-file state, and exercise the representative workflows in each available live provider runtime.

**Acceptance Scenarios**:

1. **Given** a built Factory distribution, **When** its packaged assets and allowlists are checked, **Then** all required shared and provider-native assets are present and unrelated project or personal assets are absent.
2. **Given** an existing Copilot installation, **When** the Factory is upgraded, **Then** Copilot remains usable and customized files are not silently replaced or removed.
3. **Given** an existing installation with assets for one provider, **When** the other provider is added, **Then** the installation report accurately describes both installed asset sets and any unresolved conflicts.
4. **Given** a provider runtime is unavailable for testing, **When** compatibility is reported, **Then** the runtime checks are marked unverified or incomplete and are not represented as passing.

### Edge Cases

- The provider selection is omitted; the default must remain Copilot-only.
- A selected provider asset conflicts with an existing user-created or customized file; it must not be silently overwritten or deleted.
- The requested Factory provider differs from the active Spec Kit integration; the owner is directed to perform the native switch between accepted features, without a forced dual integration install or an automatic switch.
- A provider change is requested while a feature is in progress; the Factory must not present mid-feature continuation as supported.
- The owner encounters customized, unreadable, or untracked integration files while performing a native switch; Factory guidance must not claim the transition succeeded without evidence.
- Claude Code or Copilot is unavailable during verification; missing runtime evidence must remain explicit.
- A new feature's approved requirements or relevant project records are missing; the provider must preserve that uncertainty and must not infer conversation history.
- A local installation contains assets from a prior provider mode; choosing a new mode must not remove them.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The installer MUST support Copilot-only, Claude-only, and Both provider modes.
- **FR-002**: When no provider mode is specified, the installer MUST retain Copilot-only as the default.
- **FR-003**: A provider mode MUST select which Factory-native provider assets are added. Both mode MUST make both Factory adapters available without implying that both Spec Kit integrations are installed simultaneously.
- **FR-004**: Provider additions, repeated installations, and upgrades MUST be additive. They MUST NOT remove previously installed provider assets or silently overwrite project customizations.
- **FR-005**: The Factory MUST maintain one provider-neutral source for shared policies and workflows and provide native configurations for the supported providers without duplicating the Factory as independent implementations.
- **FR-006**: Copilot and Claude Code configurations MUST expose the Factory Lead and specialist responsibilities through their respective native agent, skill, instruction, tool, and delegation mechanisms where supported.
- **FR-007**: Provider-specific configurations MUST preserve the Factory's existing owner-approval boundaries, scope controls, QA expectations, code-review responsibilities, remediation workflows, and completion criteria.
- **FR-008**: Provider selection MUST NOT authorize bypassing an existing approval gate or weakening a provider's applicable permission controls for compatibility.
- **FR-009**: Provider changes MUST be owner-initiated between accepted features using Spec Kit's native integration-switch workflow. Factory agents and installation commands MUST NOT invoke the switch or require forced co-installation of both Spec Kit integrations.
- **FR-010**: Factory installation MUST distinguish Factory provider assets from Spec Kit-managed integration assets and MUST NOT silently change the active Spec Kit integration as a side effect of choosing Factory assets.
- **FR-011**: A provider change MUST occur between accepted features, not as a handoff of in-progress work. The next feature MUST use its own approved requirements and plan; previously accepted feature artifacts remain available as project records. No workflow MUST depend on transferring proprietary or inaccessible conversation history.
- **FR-012**: Installation and readiness reporting MUST identify the selected or installed Factory provider assets, the active Spec Kit integration when observable, conflicts, and any incomplete or unverified provider capability.
- **FR-013**: Packaging inventories, distribution allowlists, and installation metadata MUST account for all approved shared and provider-native assets for each supported mode.
- **FR-014**: Verification MUST cover installation and upgrade behavior, provider asset discovery, Factory Lead invocation, specialist delegation, specification and implementation workflows, scope and approval handling, QA and review, remediation, and owner-operated provider changes between accepted features. It MUST NOT require or claim mid-feature continuation.
- **FR-015**: Compatibility with each provider MUST be reported as verified only when supported by actual evidence from that provider's runtime; otherwise the relevant runtime behavior MUST be reported as unverified or incomplete.

### Key Entities

- **Factory provider mode**: The owner's installation choice of Copilot, Claude, or Both, with Copilot-only as the default.
- **Factory provider assets**: The shared and provider-native roles, skills, instructions, and supporting files available in an application repository.
- **Active Spec Kit integration**: The single provider integration currently selected for Spec Kit workflows; it may change through Spec Kit's native switch behavior.
- **Recorded project state**: Accepted feature artifacts and repository changes retained as project records; a new feature begins from its own approved requirements rather than a transferred in-progress handoff.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Clean-repository installation checks for Copilot-only, Claude-only, and Both report the selected provider assets correctly; omitting a mode selects Copilot-only.
- **SC-002**: Repeated installation, upgrade, and provider addition checks preserve previously installed provider assets and local customizations, and accurately report conflicts.
- **SC-003**: Built distribution checks confirm that all approved shared and provider-native assets are represented in the bundle, package allowlists, and installation metadata.
- **SC-004**: Representative Factory workflows pass in each provider runtime available for verification, including role discovery, delegation, approval handling, QA, review, and remediation; unavailable runtime checks are explicitly reported as incomplete.
- **SC-005**: With both Factory asset sets installed, the owner can select a provider for a new feature at an accepted feature boundary; Factory installation and readiness checks preserve the active Spec Kit integration and direct the owner to Spec Kit's native switch when needed.
- **SC-006**: No supported installation or switching workflow force-installs both Spec Kit integrations, silently changes the active Spec Kit integration, or reports unverified runtime behavior as verified.

## Assumptions

- The repository's supported Specify CLI remains pinned to version 1.0.6 for this feature unless a separately approved compatibility change is made. Any integration switch is performed by the owner at a feature boundary; Factory verification does not need to invoke it.
- Spec Kit owns its generated integration assets. Its switch operation may remove unmodified files from the outgoing integration and refresh shared files; customized files are preserved according to Spec Kit's own behavior. These actions are distinct from additive Factory asset installation.
- Both Factory adapters can be installed together, but complete Spec Kit workflows use one provider at a time. The owner changes the active integration through Spec Kit's native command between accepted features; Factory agents do not invoke it. Forced dual integration installation is excluded.
- Decisions and context absent from the repository cannot be recovered during a provider change, and an in-progress feature is not handed off between providers.
- No performance, capacity, or workload thresholds were requested; success is evaluated through observable acceptance scenarios and verification evidence.
