# US-005 Quickstart: Record Project Issues and Validate Integration

## Objective

Verify initial project-level issue recording without granting repair authority, then verify final cross-story integration after applicable stories are complete.

## Prerequisites

- A disposable single-repository Spec Kit project with an approved multi-story feature.
- A second disposable repository for the multi-repository workspace check.
- At least one suitable existing project-level registry fixture and one fixture without a suitable registry.
- Completed applicable story deliveries before running final integration.

## Test Data and Configuration

Prepare an unrelated pre-existing finding and an uncertain-origin finding. Ensure each has evidence and an originating story. Use two repositories so the affected repository can be distinguished.

## Instructions

### Stage A: Initial issue recording (independently testable)

1. In a repository with an existing suitable project-level registry, have Factory Lead record a relevant deferred or unrelated finding there.
2. In a repository without a suitable registry, have Factory Lead record the finding in that repository's `docs/known-issues.md`.
3. In the multi-repository workspace, record one finding for each repository and inspect the repository identity.
4. Inspect story QA, review, and summary artifacts that mention the findings.
5. Confirm no Engineer repair is authorized merely by recording the issues.

### Stage B: Final integration (dependent on applicable story deliveries)

6. After all applicable stories reach their checkpoints, execute the root feature `quickstart.md` and relevant cross-story checks.
7. Record integration findings with the same classification and scope controls.

## Expected Results

- Existing suitable project-level registries are reused; otherwise records go to the affected repository's `docs/known-issues.md`, never an individual feature specification directory.
- Each new record contains stable ID, description, severity, affected area, evidence, origin confidence, originating story, and initial `Open` status; multi-repository records identify the affected repository.
- Story QA, review, and summary artifacts reference IDs without copying full issue records.
- Recording an issue neither makes it a story blocker nor grants Engineer authority to fix it.
- Stage A may pass independently; Stage B is reported separately and cannot pass until applicable stories are complete and cross-story checks are performed.

## Negative and Edge Checks

- Do not create a duplicate registry when a suitable project-level registry exists.
- Do not create `specs/<feature>/known-issues.md`.
- Do not search or surface issues in Requirements Discovery or planning, perform advanced duplicate detection, manage lifecycle, auto-resolve or close issues, integrate IDs with Bug Fixing, create resolved history/reporting, or add issues automatically to new specifications.
- Do not treat successful registry checks as proof that final integration passed.

## Later-Story Exclusions

This feature records only initial Open entries. It does not authorize Feature 013, ongoing issue management, or automated cross-workflow integrations.

## Dependencies and Limitations

The root integration stage depends on completed applicable stories. Record its result separately from independent issue-record verification. Any pre-existing registry's suitability is assessed using available project conventions; no advanced duplicate-detection system is introduced.
