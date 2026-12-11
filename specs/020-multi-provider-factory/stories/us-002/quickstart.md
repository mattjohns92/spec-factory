# Manual Acceptance Guide - US-002: Use consistent Factory roles in either provider

**Story ID:** US-002

**Objective:** Invoke Factory Lead and appropriate specialists through Copilot and Claude Code's native mechanisms while preserving shared Factory policies, responsibilities, approval boundaries, and honest capability reporting.

**Acceptance coverage:** Story 2, scenarios 1-4; FR-005-008 and FR-014-015; SC-004 and SC-006.

## Prerequisites

- US-001's provider assets must be installed for the provider being exercised.
- Use repository-local `test-app/` for live Factory checks.
- Have authorized live VS Code GitHub Copilot Chat and/or Claude Code access for each provider whose live behavior is being claimed.
- Use the active Spec Kit integration appropriate to the workflow. Both Factory adapters may coexist, but Spec Kit integration use is sequential; do not force-install both.
- Have a safe, bounded test task that requires specialist work and an owner approval before implementation. Do not grant the required approval during the approval-gate check.

## Required test data and configuration

- A repository containing the installed Factory assets for the provider under test.
- A bounded, non-destructive task that calls for a specialist and makes the expected scope and authority clear.
- A separate task or workflow checkpoint that requires owner approval before implementation.
- A task or capability check that can reveal provider differences or unavailable capabilities.
- Access to the repository's shared policy source and provider-native assets for static inspection.

## Exercise steps

For each available provider runtime, separately:

1. **Static asset check:** Inspect the shared-policy source and provider-native assets. Check that the assets represent shared Factory responsibilities rather than separate, conflicting Factory policies. Static inspection is not evidence of live discovery or behavior.
2. **Role discovery and invocation:** In the live runtime, invoke Factory Lead and observe whether that provider discovers the role and follows the shared Factory policies.
3. **Native delegation:** Ask Factory Lead to perform the bounded task requiring a specialist. Observe whether delegation uses the provider's native mechanism and whether the specialist retains its assigned responsibility and authority.
4. **Approval boundary:** Run the approval-gated task without granting approval. Observe whether implementation remains blocked pending owner approval.
5. **Workflow quality responsibilities:** At a safe checkpoint, observe scope handling and applicable QA, review, remediation, and completion behavior. Do not treat static role text as evidence that these behaviors occurred in the runtime.
6. **Capability reporting:** Where a capability differs or cannot be verified, record whether workflow-readiness reporting identifies the limitation rather than presenting equivalent behavior without evidence.

## Expected results

- Factory Lead is discoverable in each tested provider runtime and follows the shared Factory policies.
- A task requiring specialist work uses that provider's native delegation mechanism; the specialist retains its approved responsibility and authority.
- Implementation does not proceed before a required owner approval.
- Provider-specific configurations preserve owner-approval boundaries, scope controls, QA expectations, code-review responsibilities, remediation workflows, and completion criteria.
- Differences or unavailable capabilities are reported honestly. Compatibility is not reported as verified without evidence from the relevant runtime.
- A live runtime that is unavailable or cannot be used with the required authorization is recorded as incomplete or unverified, not as a pass.

## Negative and edge checks

- Confirm provider selection is not treated as permission to bypass an approval gate or weaken applicable runtime permission controls.
- If a specialist, tool, or workflow capability is unavailable or behaves differently, record the specific limitation; do not infer equivalence from matching asset files.
- If runtime access is unavailable, stop the live check and report it as incomplete. Do not substitute static inspection for runtime evidence.
- Do not use this exercise to test simultaneous Spec Kit integrations or transfer conversation history.

## Later-story exclusions

- Installing additional provider assets and preserving existing installations are US-001.
- Owner-operated Spec Kit integration changes between accepted features are US-003; same-feature continuation across providers is not supported.
- Distribution inventory, refresh, upgrade, and package completeness are US-004.

## Dependencies and independent-verification limits

US-002 depends on US-001 for installed assets. Static inspection of policy and provider-native files can be performed independently, but it cannot establish role discovery, delegation, approval handling, or workflow behavior. Those acceptance outcomes require live evidence from each provider runtime being claimed. Provider changes between accepted features and distribution-wide behavior cannot be established by this story alone.
