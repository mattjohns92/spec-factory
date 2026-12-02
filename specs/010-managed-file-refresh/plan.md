# Implementation Plan: Managed-File Refresh

**Branch**: `main` (existing checkout; no branch created) | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

**Status**: Approved by owner on 2026-12-02. The specification was also approved on 2026-12-02.

## Summary

Add a distinct `specfactory refresh` operation that reads the currently installed package's managed assets and an existing installation's metadata, shows a read-only preview, and applies the owner's selected actions after one final confirmation. Use recorded fingerprints to distinguish routine updates from customized files; do not infer ownership for unrecorded destinations. Verify backups before replacement, keep the manifest truthful, and report conflicts and partial failures. Reuse existing installer and workspace safeguards rather than reviving the disabled automatic upgrade or building a general transaction system.

## Technical Context

**Language/Version**: Python 3.11+.

**Primary Dependencies**: Existing package and standard-library tooling; no new dependency planned.

**Storage**: Existing version-1 installation manifest and workspace metadata; local verified backups for replacement.

**Testing**: Existing unittest unit and integration suites, including disposable projects and distribution tests.

**Target Platform**: Supported local Spec Factory installations in Git repositories and Gitless multi-repository workspaces.

**Project Type**: Packaged command-line tool and bundled project assets.

**Performance Goals**: No additional quantitative target authorized.

**Constraints**: Preview is read-only; user confirmation precedes modification; no automatic overwrite without evidence and approval; no writes to child repositories or unrelated work; no claim of race-free operation.

**Scale/Scope**: Current package's managed inventory, including the owner-requested ten-conflict and one-new-skill acceptance fixture.

## Constitution Check

*Before research*: PASS, conditional on plan approval before implementation. This uses existing Spec Kit artifacts, bounded specialist expertise, local-only work, explicit owner consent, evidence-based tests, and existing safeguards. It adds no new approval engine or external operation.

*After design*: PASS, subject to implementation and verification. Data preservation is addressed by reviewed selection, verified backups, path checks, truthful metadata and explicit incomplete outcomes. The design does not claim independent enforcement or race-free operation. Publication, commits and real-project modification remain unauthorized.

## Project Structure

### Documentation (this feature)

```text
specs/010-managed-file-refresh/
  spec.md
  plan.md
  research.md
  data-model.md
  quickstart.md
  contracts/cli.md
  tasks.md             # Generated after plan approval
```

### Source Code (repository root)

```text
src/specfactory/             # Public CLI, package assets and bundle access
scripts/                     # Existing installation, readiness and upgrade helpers
tests/unit/                  # Classification, safety and CLI coverage
tests/integration/           # Disposable installations and distribution coverage
README.md                    # Installation, refresh and recovery guidance
```

**Structure Decision**: Extend the existing public CLI and reuse focused helpers where appropriate. Synchronize source and packaged copies of any changed bundled scripts, and update explicit distribution inventories and tests if required. The exact module placement should minimize coupling and avoid a new general-purpose framework.

## Implementation Approach

1. Read the packaged managed inventory and contents, existing installation manifest, workspace conventions and any relevant model settings without writing. Validate target paths and boundaries, including child repositories; do not trust manifest paths as write targets.
2. Classify each current package destination using installed bytes, packaged bytes and trustworthy recorded fingerprints. Show exact paths, classifications, customized-file differences, and preference effects. Treat missing or unreliable ownership evidence as a conflict; do not silently adopt or overwrite it. Do not remove formerly managed files absent from the current package.
3. Default customized files to keep. Allow the owner to select multiple reviewed customized managed files together and show the final selection. Apply nothing until one final confirmation; unavailable input, cancellation or rejection must leave the workspace untouched. Routine recorded, uncustomized updates and available new destinations can be approved together.
4. Revalidate the reviewed target, metadata and affected destinations before writing. For each existing file being replaced, create a root-local backup, read it back and verify its original bytes before replacement. Use existing applicable path and exclusive-write safeguards; do not claim these eliminate all races. Preserve available versions if an unsafe change or failure is detected.
5. Carry forward recognizable agent model settings only where it is safe to do so and show the resulting proposed content or differences. Otherwise highlight the preference change and require explicit selection of replacement. Leave personal model-preferences configuration untouched absent separate authorization.
6. Record only verified completed actions. Keep the prior recorded fingerprint for a preserved customization or failed update, retain valid records for no-longer-packaged assets, and do not claim the entire installation is current when it is mixed. Back up and verify the existing manifest before replacing it. On a partial write or metadata failure, report affected paths and recovery material without presenting full success; handle an interrupted file/metadata mismatch conservatively on the next run. Do not build an automatic upgrade transaction system.
7. Report installed, unchanged, kept, conflicted and failed paths, preserved settings, backup location and restoration instructions. Document that restoring an older file may require reconciling its manifest record. Keep existing `init` behavior, disabled automatic upgrade, and their safety tests intact.
8. Add focused unit and disposable integration tests, including the exact owner-requested ten-file fixture and multiple-child Gitless workspace. Test the packaged distribution and source/bundle parity where those surfaces change.

## Verification and Handoffs

- After approval, generate dependency-ordered Spec Kit tasks. Assign bounded implementation to Engineer; QA Engineer verifies the actual change and approved requirements; Code Reviewer independently reviews the actual final change. Any change after review receives focused re-review.
- Run targeted unit and integration checks covering classification, preview, batch selection, backup verification and failure, partial results and metadata, model preferences, unknown ownership, path boundaries and existing installation behavior. Use disposable fixtures, not CB Web App.
- Exercise the built package through existing distribution tests when relevant prerequisites are already available; report unavailable prerequisites and skipped checks.
- Report actual delegation results, exact checks, failures, remaining risks and final owner acceptance status. Model telemetry is reported only if the runtime exposes it.

## Complexity Tracking

No constitution violation or additional framework is planned. The implementation must not re-enable or recreate the prior automatic upgrade transaction.
