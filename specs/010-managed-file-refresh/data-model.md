# Data Model: Managed-File Refresh

## Installation record

- Existing version-1 manifest: source revision and per-path installed fingerprints.
- Only paths in the current package's managed inventory are candidates for refresh; manifest data is not authority to write arbitrary paths.
- A retained customized or failed file keeps its old baseline fingerprint. A successful write records its verified installed content, including safely preserved preferences. Existing valid entries for assets no longer packaged remain recorded without deleting those assets.
- A mixed installation must not be represented as wholly current. Existing readiness validation must remain truthful without weakening unrelated safeguards.

## Preview entry

- Destination, packaged content/fingerprint, observed destination state, recorded baseline where available, classification, proposed action, and customization or preference differences.
- Classifications: unchanged; recorded and outdated; recorded and customized; safely absent/new; unknown ownership or blocked destination.
- An unrecorded file matching the package may be displayed as unchanged, but is not automatically recorded as Factory-owned.
- Customized entries default to keep; explicit selection is required to replace them. Unknown ownership is not automatically adopted.

## Verified backup

- Root-local location, original relative destination and verified original bytes.
- Every existing replaced file, including the manifest when updated, has a verified backup before replacement. The backup must remain accessible for manual recovery.

## Result

- Installed, unchanged, kept, conflict and failure paths; preserved preferences; backup location and recovery instructions.
- Success requires that all selected actions and their metadata are verified; conflicts, partial failures and unsafe recovery are reported as incomplete, with available versions retained.
- A file write and manifest update can be interrupted between steps. A subsequent refresh must treat any resulting mismatch conservatively rather than assume completion.
