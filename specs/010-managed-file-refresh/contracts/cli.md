# CLI Contract: Managed-File Refresh

## Invocation

```text
specfactory refresh
specfactory refresh --workspace
```

Resolve the target under existing public installation conventions. `--workspace` selects a Gitless workspace root; child repositories and their metadata are not update targets. The current installed package supplies managed content.

## Preview and consent

- Before any write, list affected paths as unchanged, outdated managed, customized managed, new/missing, or unknown/blocked; show customized-file differences and any model-preference changes that cannot safely be preserved.
- Present a way to select multiple reviewed customized managed files for replacement, defaulting to keep. Routine outdated files and safe new destinations are eligible for a single final confirmation along with any selected customizations.
- No confirmation, unavailable input, cancellation, or rejection means no workspace writes. Preview does not create backup directories or update metadata.
- Unknown ownership is not overwritten or adopted automatically. Explain the affected destination and how the owner can inspect and resolve it.

## Apply and result

- Revalidate applicable target boundaries and reviewed state. Verify an existing file's backup before replacing it; refuse an affected replacement if verification fails.
- Report completed actions, kept files, conflicts and failures with exact paths. Report preserved settings and the location of backups and provide restoration guidance when backups exist.
- A conflict, incomplete action or metadata failure must not be reported as full success. Repeated refresh of an unchanged installation is safe.
- Do not advertise race-free operation.
