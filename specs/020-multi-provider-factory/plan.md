# Implementation Plan: Multi-Provider Software Factory

**Branch**: `main` (no feature branch created) | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

**Input**: Approved Feature 020 specification.

**Status**: Approved by owner on 2026-12-09; US-003 boundary scope revised and implementation authorized by owner on 2026-12-11.

## Summary

Add Copilot, Claude, and Both installation modes to the existing Factory distribution while preserving Copilot as the default. Keep shared Factory policy and skill content in canonical sources and generate provider-native instruction and skill assets from them. Keep provider-specific role definitions as thin native adapters. Track the cumulative set of installed Factory assets using the existing managed-file inventory and manifest. The owner may change the active Spec Kit integration with Spec Kit's native command between accepted features; Factory agents and installation commands do not perform the switch or hand off in-progress features.

## Technical Context

**Language/Version**: Python 3.11+ for the local installer and package.

**Primary Dependencies**: No new runtime dependency planned. The installer uses the pinned Specify CLI 1.0.6 to inspect the active Spec Kit integration. Provider runtimes are external applications, not package dependencies.

**Storage**: Repository files and the existing `.github/software-factory/install-manifest.json`; no database or conversation-transfer store.

**Testing**: Existing `unittest` unit and integration suites, source/package parity checks, and wheel/sdist tests. Live Factory workflow checks use the repository-local `test-app/` as required by the constitution.

**Target Platform**: Existing local Git application repositories used with VS Code GitHub Copilot Chat or Claude Code. The current Gitless workspace installation remains Copilot-only.

**Project Type**: Python CLI/package with installed agent, instruction, and skill assets.

**Performance Goals**: None specified; no performance, capacity, or workload target is introduced.

**Constraints**:

- Support only GitHub Copilot and Claude Code.
- Keep provider selection additive; do not delete previously installed Factory assets.
- Keep Copilot-only as the default.
- Do not force-install both Spec Kit integrations or invoke Spec Kit's switch command from Factory workflows. Provider changes are owner-operated after the current feature is accepted and before starting another feature.
- Preserve existing owner approvals, permission boundaries, conflict handling, and workspace behavior.
- If live Claude Code verification is unavailable, report it as incomplete rather than claim compatibility.

**Scale/Scope**: Two provider adapters and three installation modes for standard application Git repositories. Existing `--workspace` behavior is preserved; Claude/Both workspace installation is deferred.

## Constitution Check

**Before research: PASS.** Owner approval of the plan is recorded above.

- Spec Kit remains the authoritative source for specifications, plans, tasks, and recorded project progress; no parallel tracker or conversation-transfer mechanism is added.
- Shared Factory responsibilities and existing approval boundaries are retained. Provider-specific adapters do not authorize bypassing owner decisions.
- Runtime permissions remain provider-native. Differences or unavailable behavior are reported rather than weakened or represented as equivalent.
- Installation remains local and approval-gated. No forced Spec Kit co-installation, external publication, or new orchestration service is proposed.
- Shared rules use native project instruction locations and do not replace root `AGENTS.md`, `CLAUDE.md`, user settings, or other project customizations.
- Tests cover preservation, conflicts, and actual runtime evidence. Missing live-provider evidence cannot be reported as a pass.
- The new provider modes apply only to standard application repositories. The current workspace installation remains covered by regression tests without expanding it.

**After design: PASS.** Owner approval of the plan is recorded above; implementation must preserve the constraints above.

## Phase 0: Research Findings

See [research.md](research.md). The principal design findings are:

1. A shared policy can be carried by a canonical source and rendered into provider-native project instruction files. VS Code Copilot Chat custom agents receive project custom instructions; Claude Code subagents inherit project rules unless configured to omit them. Provider-specific agent definitions remain necessary.
2. VS Code Copilot's documented custom-instruction behavior does not automatically extend to every SDK-converted custom-agent path. Feature 020's Copilot target remains the existing VS Code Copilot Chat route.
3. Specify 1.0.6 supports native integration switching. Copilot is not declared multi-install safe, so provider changes remain sequential, owner-operated, and limited to accepted feature boundaries; Factory workflows do not invoke the switch or use `--force`.
4. The current install manifest already stores managed paths and fingerprints. The design keeps its version-1 shape and derives the accumulated installed provider set from validated provider-specific paths, while preserving legacy Copilot installations.

## Phase 1: Design

### Data and state

See [data-model.md](data-model.md). The implementation distinguishes:

- The provider mode requested for an installation operation.
- The cumulative Factory provider assets recorded as installed.
- The active Spec Kit integration observed from Specify, which is not changed by the Factory installer.
- Accepted feature artifacts retained as project records; each new feature starts from its own approved requirements and plan.

### External contracts

- [CLI contract](contracts/cli.md): provider selection, default behavior, additive reinstallation, active Spec Kit prerequisite, and unchanged workspace mode.
- [Provider asset contract](contracts/provider-assets.md): shared policy source, provider-native instruction and agent locations, and managed ownership boundaries.

### End-to-end verification

See [quickstart.md](quickstart.md). It exercises installation, provider discovery, provider-boundary guidance, distribution checks, and regression behavior without invoking a Spec Kit switch or assuming live runtime availability.

### Story objectives and dependencies

| Story | Objective | Primary acceptance coverage | Dependencies |
|---|---|---|---|
| US-001 | Select and install Copilot, Claude, or Both Factory assets, including the native agent and skill files required for a complete installation, while preserving prior assets and customizations. | FR-001–004, FR-006, FR-010, FR-012–013; SC-001–003, SC-006 | Establish shared/provider asset inventories and cumulative manifest handling. |
| US-002 | Use consistent Factory roles and workflows through native provider mechanisms. | FR-005–008, FR-014–015; SC-004, SC-006 | US-001 asset selection and installation. |
| US-003 | Change the active provider only between accepted features while retaining both Factory asset sets and prior accepted project records. | FR-009–012; SC-005–006 | Both Factory adapters available from US-001/US-002; owner-operated native switch; no forced integration co-installation or mid-feature handoff. |
| US-004 | Preserve existing installations through refresh and verify distribution and provider behavior. | FR-004, FR-012–015; SC-002–004, SC-006 | US-001 through US-003; distribution and readiness inventories must agree. |

Story guides under `stories/us-NNN/quickstart.md` are required before implementation. Each guide will be based on the approved story criteria, this plan, and its dependencies.

**Owner-approved story allocation (2026-12-09)**: US-001 installs the complete provider-native agent and skill assets needed for an installed Factory experience. US-002 remains the separate runtime-verification story for role discovery, delegation, policy consistency, and workflow behavior. This allocation does not reorder, combine, or remove story checkpoints.

### Implementation approach

1. **Separate shared policy from provider syntax.** Maintain provider-independent Factory policies, workflow responsibilities, and shareable skill content in one canonical source. Render managed native instruction and skill assets from those sources for VS Code Copilot Chat and Claude Code. Keep per-role agent definitions native and thin; adapt tool declarations and role-specific invocation to each provider.
2. **Use native instruction loading without modifying project roots.** Install a managed Copilot instruction file under `.github/instructions/` and a managed Claude rule under `.claude/rules/`. Do not replace root `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, or user settings. Each Factory role must inherit the shared policy in its supported runtime. Use unique managed filenames and existing conflict/refresh protections.
3. **Define explicit provider asset groups.** Maintain one shared asset group and provider-specific groups. Keep the union of paths in package and installer inventories, but select only the requested provider group for a fresh install. Both selects both Factory groups; it does not install both Spec Kit integrations.
4. **Preserve manifest compatibility and installed state.** Continue using the version-1 manifest's path-to-fingerprint entries. Treat validated prior entries as cumulative state and merge new selected paths without dropping existing entries. Infer installed providers from complete provider-specific path groups; preserve older Copilot-only manifests. Refuse unknown manifest versions, paths, or ownership conflicts rather than overwrite or adopt them.
5. **Add provider selection to `specfactory init`.** Add `--provider copilot|claude|both`, defaulting to `copilot`. Re-running `init` with another mode adds missing Factory assets and does not remove prior provider assets. `refresh` updates assets already recorded as installed and does not implicitly add a provider that was not selected. Keep automatic `upgrade` disabled; preserve its existing recovery-only behavior.
6. **Make readiness provider-aware.** Report Factory-installed providers separately from Specify's active integration. Require the selected mode to have a usable supported integration: Copilot-only requires active Copilot; Claude-only requires active Claude; Both accepts either one. If it does not match, refuse before writing and show the native `specify integration switch <key>` action for the owner to run between accepted features. Do not execute the switch or use `--force`. Report missing live runtime evidence separately from static asset readiness.
7. **Preserve workspace behavior.** Existing `--workspace` installs retain their current Copilot-only behavior. Reject Claude/Both selection in workspace mode before writing and keep workspace regression coverage.
8. **Update the package and documentation coherently.** Extend wheel/sdist allowlists, bundle inventories, managed-file mappings, installer/readiness/refresh logic, parity tests, public CLI docs, and provider-switch guidance together. Do not add a runtime dependency or provider orchestration service.

### Verification strategy

- **Unit**: provider defaults and validation; asset-group selection; legacy and cumulative manifest handling; readiness distinctions; conflict, dry-run, and workspace refusal behavior; no deletion on mode changes.
- **Installation/refresh integration**: clean install for each mode; repeated install; adding a provider to an existing Copilot installation; customizations and unknown-path conflicts; refresh only updates installed groups; installation and provider failures report partial/unverified state honestly.
- **Distribution**: build wheel and sdist; verify exact allowlists, generated instruction/skill assets, source-to-generated parity, bundle completeness, and exclusion of unrelated user/project data.
- **Copilot runtime**: preserve and exercise the existing VS Code Copilot Chat path, including role discovery, delegation, approval boundaries, QA, review, and remediation.
- **Claude runtime**: exercise Claude Code discovery, subagent delegation, shared-rule inheritance, skills, approval handling, and QA/review/remediation when the runtime is available. If unavailable, record exact unavailable checks and do not claim full verification.
- **Provider boundary**: verify both Factory asset sets remain available, installer/readiness behavior does not alter the active Spec Kit integration, and guidance requires an accepted feature boundary before the owner runs Spec Kit's native switch. Do not switch integrations or claim mid-feature continuation as part of Factory verification.
- **No external side effects**: tests use local disposable targets and local distributions. No install or provider switch is run against an unrelated project.

### Project Structure

#### Documentation (this feature)

```text
specs/020-multi-provider-factory/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── cli.md
│   └── provider-assets.md
└── stories/
    ├── us-001/quickstart.md
    ├── us-002/quickstart.md
    ├── us-003/quickstart.md
    └── us-004/quickstart.md
```

#### Source and tests (repository root)

```text
factory-source/
└── shared/
    ├── factory-policy.md
    └── skills/

src/specfactory/
├── cli.py
├── bundle.py
└── assets/
    ├── .github/agents/
    ├── .github/instructions/
    ├── .github/skills/
    ├── .claude/agents/
    ├── .claude/rules/
    └── .claude/skills/

scripts/
├── install_factory.py
├── check_factory_readiness.py
└── generate_provider_assets.py

tests/
├── unit/
└── integration/
```

**Structure Decision**: Extend the existing Python CLI, managed-file engine, refresh path, and explicit package inventories. Keep canonical shared policy separate from generated provider-native assets; update their source and packaged copies with parity coverage. Preserve current workspace handling.
