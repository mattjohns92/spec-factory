# Manual Acceptance Guide - US-004: Upgrade and verify provider support

**Story ID:** US-004

**Objective:** Verify that distribution and installation updates account for approved shared and provider-native assets while retaining existing Factory assets and customizations and reporting provider compatibility only where supported by evidence.

**Acceptance coverage:** Story 4, scenarios 1-4; FR-004 and FR-012-015; SC-002-004 and SC-006.

## Prerequisites

- US-001 through US-003 are dependencies for the complete acceptance scope.
- Use the repository's existing distribution workflow to build a local wheel and sdist; the inspected artifacts do not provide an exact build command.
- Use disposable standard Git repositories for install and refresh checks.
- Use repository-local `test-app/` for live Factory runtime checks.
- Use the existing focused `unittest` modules identified by the root guide for installer, readiness, refresh, public CLI, agent profiles, package inventory, and public distribution. The root guide names these modules but does not provide exact invocation commands.
- Have provider runtime access for any live compatibility claim. If a runtime is unavailable, record its checks as incomplete or unverified.
- **Plan status:** The plan was approved on 2026-12-09; its US-003 provider-boundary scope was clarified on 2026-12-11. The approved refresh behavior updates validated installed assets only, without implicitly adding providers, and retains existing conflict protections.

## Required test data and configuration

Prepare:

1. A built local distribution.
2. A disposable existing Copilot installation with a customized managed file and unrelated project or personal assets present.
3. A separate disposable installation containing Factory assets for one provider, to which the other provider can be added.
4. Test data for each supported provider mode: Copilot-only, Claude-only, and Both; also retain a no-mode case for the Copilot default.
5. US-003's accepted feature-boundary artifacts for consistency checks. Do not perform a Spec Kit integration switch as part of this story.

## Exercise steps

1. **Distribution inspection (static):** Build the local wheel and sdist using the existing workflow. Run the existing focused tests named above. Inspect package assets, bundle contents, allowlists, and installation metadata for the approved shared and provider-native assets. Check that unrelated project or personal assets are absent.
2. **Copilot managed-file refresh:** In the disposable Copilot installation, run the existing `specfactory refresh` path. Check that it updates only validated assets already recorded as installed, does not implicitly add another provider, and preserves or reports customized files rather than silently replacing or removing them. Do not use `upgrade` as the routine managed-file update path: automatic `upgrade` is disabled and retained only for recovery.
3. **Add the other provider:** In the repository with one provider installed, add the other provider. Compare the installed-file state and installation report. Check that both asset sets are accounted for and any unresolved conflicts are reported.
4. **Provider-mode coverage:** In disposable repositories, verify Copilot-only, Claude-only, Both, and omitted-mode behavior as established in US-001. Keep static asset results separate from runtime results.
5. **Live runtime coverage:** For each available runtime, exercise representative role discovery, delegation, approval handling, QA, review, and remediation. Record the runtime, actual checks, and results. If a runtime is unavailable, explicitly mark its live checks incomplete or unverified.
6. **Provider-boundary consistency:** Confirm that installer/readiness behavior preserves the active Spec Kit integration and that guidance limits owner-operated provider changes to after feature acceptance and before the next feature. Do not run a switch or use `--force`.
7. Report static checks, live checks, unavailable checks, exact commands where established, and observed limitations separately. Do not describe the recovery-only `upgrade` behavior as a routine refresh or update.

## Expected results

- The built distribution and inventories account for all approved shared and provider-native assets for each supported mode and exclude unrelated project or personal assets.
- The existing Copilot installation remains usable after refresh. Refresh updates already-recorded installed assets without implicitly adding another provider; customized files are not silently replaced or removed.
- `upgrade` is not used as the routine managed-file update path: automatic `upgrade` is disabled and remains recovery-only.
- Adding the other provider results in an accurate report of both installed asset sets and any unresolved conflicts.
- Representative live Factory workflows pass only for the provider runtimes actually tested.
- Unavailable runtime checks are reported as unverified or incomplete, never as passing.
- No supported installation or switching workflow force-installs both Spec Kit integrations, silently changes the active integration, or reports unverified runtime behavior as verified.

## Negative and edge checks

- Check omitted provider selection for the Copilot-only default.
- Check that repeated installation or provider addition does not remove prior provider assets or silently overwrite customizations.
- During refresh, observe how customized managed files and conflicts are reported. Do not assume an unapproved recovery or overwrite behavior.
- Do not use `upgrade` as a substitute for `refresh`; its automatic path is disabled and its retained behavior is recovery-only.
- Where covered by existing focused tests and disposable fixtures, exercise conflicts, customized managed files, unknown manifest versions, unrecognized paths, missing integration status, and provider/integration mismatch. Record observed reporting and writes; do not infer an unapproved recovery behavior from the plan draft.
- If a runtime is unavailable, incomplete, or cannot be used with required authorization, mark its runtime evidence accordingly and do not claim compatibility.
- Retain the existing workspace boundary: Claude/Both workspace provider modes are deferred; existing workspace behavior remains unchanged.

## Later-story exclusions

US-004 is the final story in the plan's dependency table; no later story is identified. This guide does not expand support beyond Copilot and Claude Code, add Claude/Both workspace modes, transfer conversation history, or introduce performance, capacity, or workload targets.

## Dependencies and independent-verification limits

US-004 depends on accepted US-001 through US-003, and the approved plan requires distribution and readiness inventories to agree. Package contents, allowlists, and static tests can be checked without a live provider runtime, but cannot prove runtime compatibility. Refresh preservation and update checks require a disposable installation with previously recorded managed assets and customizations. Owner-operated provider changes occur only between accepted features; this story does not execute a switch or claim mid-feature continuation.
