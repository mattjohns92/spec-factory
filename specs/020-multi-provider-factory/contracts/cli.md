# CLI Contract: Provider Installation

## Invocation

```text
specfactory init [--provider copilot|claude|both] [--target ROOT] [--workspace] [--dry-run] [--non-interactive [--yes]]
specfactory refresh [--target ROOT] [--workspace] [--dry-run]
```

These signatures retain existing target, workspace, preview, and approval options. `--provider` is added to `init`, applies to standard application Git repositories, and defaults to `copilot`. The existing workspace mode remains Copilot-only; selecting `claude` or `both` with `--workspace` is refused before any write. `--yes` remains available only with `--non-interactive` and authorizes only the Factory installation after prerequisites pass.

## Provider selection and installation

- `copilot` adds shared Factory assets and the Copilot-native assets.
- `claude` adds shared Factory assets and the Claude-native assets.
- `both` adds both Factory-native asset groups.
- Re-running `init` for an existing installation with a different provider mode adds missing assets and retains previously installed provider assets.
- No mode change deletes provider assets or user customizations.
- `refresh` updates the managed assets already present in the validated installation; it does not implicitly install a provider that was not selected.
- If the requested provider does not match the currently active Spec Kit integration, the installer explains that the owner must use Spec Kit's native `specify integration switch <key>` and retry. The Factory does not run the switch or use `--force`.
- `both` requires one supported active Spec Kit integration, not simultaneous installation of both integrations.
- An unknown, customized, or blocked managed destination is reported using the existing preview/conflict protections. No existing file is silently overwritten or deleted.

## Approval and reporting

- Provider selection does not authorize file writes. Existing preview and explicit approval behavior remains in force.
- Dry-run and decline paths make no project changes.
- Reports distinguish the requested mode, cumulative installed Factory providers, and active Spec Kit integration.
- Conflicts, partial installation, absent runtime verification, and unsupported workspace modes are reported as incomplete or refused, never as full success.

## Upgrade compatibility

- The automatic `upgrade` path remains disabled and recovery-only.
- Managed package updates continue through the existing `refresh` operation.
- Existing Copilot-only manifest entries remain recognized; new provider paths are added without dropping existing valid records.
