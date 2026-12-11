# Verification Guide: Multi-Provider Software Factory

## Prerequisites

- Python 3.11+ and the repository's existing build/test prerequisites.
- Specify CLI 1.0.6 in a disposable Spec Kit application repository.
- The Factory package built locally from the approved source.
- A supported live Copilot Chat or Claude Code runtime for the corresponding manual workflow checks.
- Use repository-local `test-app/` as the live Factory test target. Do not run installer or Spec Kit switching commands against an unrelated project.

## Automated installation and distribution checks

1. Build the local wheel and sdist using the repository's existing distribution workflow.
2. Run the existing focused `unittest` modules for installer, readiness, refresh, public CLI, agent profiles, package inventory, and public distribution.
3. In disposable standard Git repositories with a supported active Spec Kit integration, preview and install Copilot-only, Claude-only, and Both. Confirm omitted provider selection defaults to Copilot.
4. Add a provider to an existing Copilot installation. Confirm the installed-provider report is cumulative, existing Factory assets remain, and user-created/customized files are not silently replaced or removed.
5. Attempt Claude/Both workspace selection and confirm refusal before writes. Confirm default Copilot workspace behavior remains unchanged.
6. Test unknown manifest versions, unrecognized paths, customized managed files, missing integration status, and provider/integration mismatch. Confirm the result is a truthful refusal or incomplete report with no unapproved writes.

## Provider changes between features

1. Complete and obtain owner acceptance for the current feature using its selected provider. Do not change providers or hand off in-progress work.
2. Confirm both Factory adapter sets are installed if the next feature may use either provider. Check the active Spec Kit integration with `specify integration status --json`; Factory installation and readiness checks must not change it.
3. After the current feature is accepted and before starting the next feature, the owner may run `specify integration switch claude` or `specify integration switch copilot` as appropriate. Do not use `--force`. This owner-operated native switch is not run as part of Factory QA.
4. Review the command output and resulting changes, especially customized integration files. Stop and resolve any reported conflict rather than overwriting custom work, then confirm the active integration with `specify integration status --json`.
5. Start the new feature from its own approved requirements, plan, tasks, and recorded project state. Prior accepted feature artifacts remain available as context; conversation history and in-progress feature work do not transfer.
6. Exercise representative Factory workflows in each available provider runtime: discovery, delegation, scope and approval behavior, QA, review, and remediation. If a runtime is unavailable, report the corresponding checks as incomplete; static asset presence alone is not live compatibility evidence.

## Expected results

- Each provider mode installs only its requested new Factory asset groups, while repeated installs retain previously installed provider assets.
- Both Factory adapter sets can coexist in the same repository; one Spec Kit integration is used at a time.
- Provider changes occur only after a feature is accepted and before a new feature begins. The owner performs the native switch; Factory agents and installer commands do not.
- Factory installation does not change the active Spec Kit integration or force co-installation.
- A new feature uses its own approved artifacts; prior accepted feature records remain available, but an in-progress feature is not continued across providers and conversation history is not transferred.
- Automated and live results, unavailable checks, exact commands, and limitations are reported truthfully.
