# Research: Managed-File Refresh

## Ownership and installed state

**Decision**: Use valid version-1 installation records and their fingerprints as evidence of ownership and the installed baseline. Compare installed content to the packaged content and the recorded fingerprint. An unrecorded occupied destination remains an ownership conflict, even if its bytes match the current package.

**Rationale**: The existing installer records paths and fingerprints, but a fingerprint does not reconstruct historical content or establish ownership of an unrecorded file. Matching package content can be shown as unchanged without asserting ownership.

**Alternatives considered**: Infer ownership from filenames or automatically adopt matching files; both could take over user-owned files. Historical three-way merge is outside scope.

## Reuse and safety

**Decision**: Extend the existing public command path and reuse appropriate installer classification, workspace discovery, fingerprints and exclusive-write safeguards. Use the installed package's assets as the only update source.

**Rationale**: This preserves existing project conventions and works without access to the development checkout.

**Alternatives considered**: Re-enable the legacy automatic upgrade or build a synchronization framework. Neither is needed for an explicit managed-file refresh; the existing upgrade backup path does not by itself provide the requested verified-backup guarantee.

## Backups and partial outcomes

**Decision**: Back up and verify every replaced file and the manifest before replacement, revalidate reviewed destinations, checkpoint only verified installed state, and report incomplete results and recovery paths explicitly. Use a target-local backup location that cannot enter a child repository or an external Git directory.

**Rationale**: A mixed installation must remain recoverable and must not be recorded as wholly updated. Validation reduces risks but does not establish race-free operation.

**Alternatives considered**: Reconstruct an all-current manifest after any update, or treat a backup write without read-back verification as sufficient; both can misrepresent or risk user data. A broad automatic rollback transaction is excluded.

## Preferences

**Decision**: Preserve recognizable agent model preferences where safely identifiable, showing the proposed result. Leave personal preferences configuration unchanged. Highlight ambiguous settings before any explicitly selected replacement.

**Rationale**: The existing preferences helper and profile formats offer useful context, but their parsers do not constitute a general lossless frontmatter editor.

**Alternatives considered**: Overwrite every profile as packaged, or attempt general YAML merging. The first can discard settings; the second adds unrequested complexity.

## Feasibility limit

There is no established basis for inferring Factory ownership of legacy files absent a trustworthy manifest record. Such destinations must remain actionable conflicts. The ten-file acceptance fixture must therefore record ownership and installed fingerprints; it must not rely on names alone.
