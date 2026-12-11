# Manual Acceptance Guide - US-003: Change providers between features

**Story ID:** US-003

**Objective:** Allow the owner to choose Copilot or Claude Code for a new feature after the current feature is complete and accepted, while retaining both Factory asset sets and accepted project records. No in-progress feature handoff is supported.

**Acceptance coverage:** Story 3, scenarios 1-4; FR-009-012; SC-005-006.

## Prerequisites

- US-001's Factory adapters are available for both Copilot and Claude Code.
- US-002's provider-role workflow verification is available; distinguish its runtime evidence from this story's provider-boundary checks.
- Use repository-local `test-app/` for any live Factory checks. Do not run installer or switching commands against an unrelated project.
- Specify CLI 1.0.6 is available for read-only integration status checks.
- Do not invoke `specify integration switch` as part of Factory QA. The owner performs a native integration change only after accepting the current feature and before starting another.

## Required data and configuration

- A repository with both Factory asset sets present, or a disposable setup capable of verifying that Both mode retains them.
- An accepted feature's repository artifacts to confirm they remain available as records.
- The active Spec Kit integration and working-tree state recorded before any read-only verification.

## Exercise steps

1. Inspect the repository's current working-tree state and confirm the current feature is complete and accepted before considering a provider change. If it is not, stop: continue that feature with its current provider.
2. Confirm both Factory provider asset groups are present. Check the active Spec Kit integration with `specify integration status --json`; do not change it.
3. Run the existing CLI and installation regression checks that prove Factory commands do not invoke Spec Kit switching or use `--force`, and that installation preserves the active integration.
4. Review the README and feature quickstart. Confirm they tell the owner to finish and accept a feature before running the native switch, and to start the next feature from its own approved artifacts.
5. Compare the accepted feature artifacts before and after the checks. Confirm they remain available and unchanged.
6. If the owner later performs the native switch outside this QA exercise, they should inspect its output and customized-file findings, then verify the active integration before starting the new feature. Do not execute this step as Factory QA.

## Expected results

- Both Factory adapter sets can remain installed in one repository.
- Factory installation and readiness checks do not change the active Spec Kit integration or use `--force`.
- Guidance limits provider changes to the boundary after a feature is accepted and before the next feature starts.
- A new feature begins from its own approved requirements, plan, tasks, and recorded project state. Prior accepted artifacts remain available as project records.
- Neither the Factory nor QA claims to transfer conversation history or continue in-progress work in another provider.

## Negative and edge checks

- If the current feature is incomplete or unaccepted, do not switch or claim cross-provider continuation is supported.
- If the active Spec Kit integration does not match the selected provider, confirm Factory reports the native command for the owner and makes no project writes; do not run the command.
- If the owner reports a native switch conflict or customized integration files, do not force or overwrite them and do not claim the transition succeeded without evidence.
- Missing live runtime evidence remains incomplete; installed assets alone do not prove provider behavior.

## Later-story exclusions

- This story does not verify same-feature continuation across providers, conversation-history transfer, concurrent Spec Kit integrations, or forced co-installation.
- Package, distribution, refresh, and upgrade verification remain US-004.
- Provider-role runtime behavior is covered by US-002 and is not re-tested exhaustively here.

## Dependencies and limitations

US-003 depends on both Factory adapters from US-001 and provider workflow support from US-002. The Factory does not own Spec Kit's native switch operation; QA verifies the safe feature-boundary guidance and that Factory commands preserve the active integration. A live switch between features is owner-operated and is not a prerequisite for this story's Factory verification.
