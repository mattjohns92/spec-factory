# Data Model: Multi-Provider Software Factory

## Factory provider mode

The provider set selected for one installation operation.

| Field | Values | Rule |
|---|---|---|
| `requested` | `copilot`, `claude`, `both` | Optional CLI selection; defaults to `copilot`. |
| `target_kind` | standard Git application repository, existing Gitless workspace | Claude/Both modes apply only to the standard Git repository target. |

The requested mode describes assets to add during the operation, not a desired state that removes assets from previous operations.

## Installed Factory provider set

The cumulative provider-native Factory assets present in a repository.

- Derived from complete provider-specific file groups in the validated installation manifest.
- Existing shared Factory assets are common to either provider.
- Re-running installation with a different provider mode adds missing paths and preserves prior provider records.
- A partial provider group, missing shared assets, unknown path, or fingerprint mismatch is reported as incomplete or conflicting.
- No separate provider-state file is introduced.

## Managed asset record

An entry in the existing installation manifest.

| Field | Meaning |
|---|---|
| Relative path | A recognized shared or provider-specific Factory asset path. |
| Fingerprint | The recorded installed content used by existing conflict and refresh checks. |
| Source revision | Existing manifest source revision; existing mixed-state reporting remains authoritative. |

The manifest remains version 1 unless implementation tests establish that its existing path/fingerprint entries cannot safely represent cumulative provider assets. Older Copilot-only manifests remain valid when all recorded paths and shared assets meet the supported legacy rules.

## Active Spec Kit integration

The provider integration currently selected by Specify.

- Observed from `specify integration status`.
- Supported active keys for this feature are `copilot` and `claude`.
- Kept separate from the Factory provider set: Both Factory adapters may be installed while one Spec Kit integration is active.
- Not written, switched, force-installed, or otherwise managed by the Factory installer.
- Provider transitions use the Spec Kit-owned native switch operation; its generated files and preservation behavior remain Spec Kit-owned.

If active integration state is unknown, unsupported, or incompatible with the requested provider mode, installation/readiness must report the condition and avoid claiming that provider's workflow is ready.

## Recorded project state

Existing repository evidence used to continue a workflow:

- Approved feature specification and plan.
- Tasks and story acceptance guides/checkpoints when present.
- Current code and Git repository state.
- Recorded QA, review, and implementation evidence.

This is not a new transferable conversation model. Decisions or context not recorded in these artifacts remain unknown to the receiving provider.
