# Verification Guide: Managed-File Refresh

## Prerequisites

Use the approved specification and plan, Python 3.11+, existing project test and build prerequisites, and disposable local projects. Do not modify CB Web App or perform commits, pushes, tags, publication, or external operations.

## Focused automated checks

Run the new refresh unit and integration modules together with the existing installer, CLI, upgrade and distribution regression modules selected for the actual implementation. Record the exact commands, outcomes, missing prerequisites and skips. If bundled scripts change, verify source/bundle parity and package archive contents using the existing distribution checks.

## Behavioral acceptance

1. Fresh install, preview refresh, decline, and compare the entire disposable workspace before and after. Confirm, then repeat with the same package and verify an up-to-date result.
2. Seed a valid installation manifest and ten older, uncustomized managed files plus one new packaged skill. Preview and approve the batch once; verify all ten updated files, the new skill and verified backups without manually moving the ten files.
3. Customize a recorded profile, inspect the displayed difference, keep it, then explicitly select it for replacement in a separate run. Verify preserved or replaced content, backup, truthful metadata and restoration.
4. Add custom agents and skills and configured model preferences. Verify user-created files and personal configuration remain unchanged, identifiable model settings survive safely where possible, and ambiguous changes are highlighted before replacement.
5. Place an unknown file at a managed destination and test missing, malformed and incomplete metadata. Verify no ownership is inferred, the conflict is explained, and the original remains intact.
6. Inject backup write or read-back failure and a partial installation or manifest failure. Verify affected originals and available versions survive, exact paths and recovery steps are reported, and no full success is claimed.
7. In a Gitless workspace with multiple child Git repositories and unrelated dirty and untracked files, snapshot children including Git metadata and unrelated files before and after refresh. Verify byte-for-byte unchanged snapshots and approved root-only changes.
8. Exercise changed destinations and unsafe paths using disposable fixtures. Check conservative refusal and reporting; do not infer race-free behavior from passing tests.

QA verifies the actual final change against the approved requirements. Code Reviewer reviews that final change independently; changes after review require focused re-review. Record any unverified outcomes.
