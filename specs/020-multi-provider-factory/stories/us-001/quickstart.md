# Manual Acceptance Guide - US-001: Select and install Factory providers

**Story ID:** US-001

**Objective:** Select Copilot-only, Claude-only, or Both Factory assets in a supported application repository, keeping Copilot-only as the default and preserving prior provider assets and local customizations.

**Acceptance coverage:** Story 1, scenarios 1-4; FR-001-004, FR-010, FR-012-013; SC-001-003 and SC-006.

## Prerequisites

- Use standard Git application repositories for provider-mode checks. Use disposable repositories for installation and conflict cases.
- Use Specify CLI 1.0.6.
- Build the local Factory package using the repository's existing distribution workflow. The current artifacts do not provide an exact build command.
- `test-app/` is tracked inside the main repository, not a standalone Git project. For live install checks, create disposable standard Git repositories beneath `test-app/provider-fixtures/`; verify each case's Git root resolves to that case directory before running installation commands. Do not initialize or install into `test-app/` itself, or switch the main repository's Spec Kit integration.
- For any live provider-discovery check, use an isolated repository beneath `test-app/` and have the corresponding provider runtime available.
- Use the approved provider-selection interface, `specfactory init --provider copilot|claude|both`; omitting `--provider` selects Copilot.

## Required test data and configuration

Prepare these disposable cases:

1. A clean supported repository with Copilot as its active Spec Kit integration and no Factory installation.
2. A clean supported repository with Claude as its active Spec Kit integration and no Factory installation.
3. A clean supported repository with either one supported integration active and no Factory installation.
4. A repository with an existing Factory provider installation, a local customization of a Factory-related file, and unrelated project instructions or settings.
5. Where feasible, a repository with an existing provider asset that conflicts with a selected new asset, so the resulting report and preservation behavior can be observed.

Keep the active Spec Kit integration and installed Factory provider assets distinct in observations.

## Exercise steps

1. **Default selection:** In the clean Copilot case, install without specifying a provider mode. Record the selected mode and reported installed assets.
2. **Claude-only:** In the clean Claude case, select Claude-only. Inspect the reported assets and confirm the Claude-native Factory roles and skills are included. Ensure unrelated project instructions and settings remain present. Live role discovery and behavior are US-002.
3. **Both:** In the third clean case, select Both. Inspect the reported Factory roles and skills for both providers. Confirm this operation does not install both Spec Kit integrations together or silently switch the active integration.
4. **Additive installation:** In the existing-installation case, select a different provider mode. Compare relevant files and the installation report before and after. Check that the added assets appear, prior Factory provider assets remain, and customized and unrelated files have not been silently replaced or removed.
5. **Observe readiness and conflict reporting:** Where applicable, record the active Spec Kit integration, requested mode, reported conflicts, and any incomplete or unverified capability. Do not infer a successful provider transition from Factory asset installation alone.

## Expected results

- Omitting provider selection selects Copilot-only, and the existing Copilot Factory experience remains available.
- Claude-only adds the Claude Code Factory experience without replacing unrelated project instructions or settings.
- Both makes both Factory adapters available without implying that both Spec Kit integrations are installed simultaneously.
- Adding or changing Factory provider assets is additive: prior provider assets and local customizations are preserved, and conflicts are reported rather than silently overwritten.
- Factory installation does not silently change the active Spec Kit integration. If the requested provider differs from that integration, the user is directed to Spec Kit's native switch workflow; the Factory does not force-install both integrations.
- Any provider-asset or active-integration information that is not observable is reported as unavailable or incomplete, not assumed.

## Negative and edge checks

- Repeat the default case with no provider selection; confirm Copilot-only remains the result.
- With a selected provider asset conflicting with an existing user-created or customized file, confirm it is not silently overwritten or deleted.
- Try a provider selection that differs from the active Spec Kit integration. Confirm the Factory does not silently switch integrations or force dual integration installation. The approved plan requires incompatible or unsupported selections to be refused before writes; record actual behavior and verify that no files were written.
- If the implementation exposes the root guide's listed cases, check unknown manifest versions, unrecognized paths, customized managed files, and missing integration status. Record truthful refusal, conflict, or incomplete reporting and any writes; do not assume a particular unapproved recovery behavior.
- Confirm Claude/Both selection is not added to workspace mode; existing workspace behavior remains unchanged.

## Later-story exclusions

- This guide does not establish role invocation, specialist delegation, approval behavior, or live workflow consistency; those are US-002.
- It does not verify owner-operated provider changes between accepted features; that is US-003.
- It does not provide complete distribution, refresh, and upgrade verification; those are US-004, although packaging and installation metadata relevant to FR-013 may be inspected here.

## Dependencies and independent-verification limits

US-001's clean-install and additive-install outcomes can be checked independently using disposable repositories. Static file and report inspection can establish which assets are present, but cannot prove they are discoverable or usable in a provider runtime. Live confirmation of the provider experience requires the relevant runtime. A complete workflow, provider changes between accepted features, and distribution-wide verification depend on US-002, US-003, and US-004 respectively.
