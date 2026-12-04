# Data Model: Incremental Story Delivery and Acceptance

The feature adds no database or application data store. These entities describe the information carried in ordinary feature and project Markdown artifacts.

## User Story

- **Identifier**: Stable Spec Kit story identifier, represented in artifact paths as `us-NNN`.
- **Objective**: User-visible behavior expected from this increment.
- **Acceptance criteria**: Approved outcomes that define delivery and verification.
- **Dependencies**: Applicable tasks or genuinely required preceding stories.
- **Scope boundary**: Later-story behavior and unrelated work that are not authorized by the current story.

## Story Acceptance Guide

- **Story identifier and objective**
- **Prerequisites and required data/configuration**
- **Exercise instructions and expected results**
- **Negative and edge checks**
- **Later-story exclusions**
- **Genuine dependencies or limitations**

The guide is derived from approved criteria before implementation. It does not redefine behavior or claim later stories exist.

## Story Delivery Evidence

Each story folder may contain:

- **`quickstart.md`**: Pre-implementation, story-specific manual acceptance steps.
- **`qa.md`**: QA's actual checks, results, findings, verdict, and limitations.
- **`review.md`**: Code Reviewer's findings and verdict for the actual story changes.
- **`summary.md`**: Lead's checkpoint separating approved behavior from actual changes, tests, QA/review results, known-issue IDs, limitations, and status.

Create artifacts when there is actual work or evidence to record; do not create empty or success-shaped reports.

## Finding

- **Category**: Introduced regression; story-blocking existing defect; unrelated pre-existing defect; uncertain origin; optional improvement or technical debt.
- **Evidence**: Relevant reproduction, observation, check, and baseline evidence where available.
- **Story relationship**: Whether the finding was introduced by, blocks, is unrelated to, or has uncertain relation to the current story.
- **Disposition**: In-scope correction, owner decision required, or recorded/recommended without automatic repair authority.

Finding classification is evidence-based. Uncertain origin remains uncertain rather than being silently treated as a regression.

## Project-Level Known-Issue Record

The record is stored in a suitable existing project-level registry or, if none exists, the affected repository's `docs/known-issues.md`.

| Field | Meaning |
|---|---|
| Stable identifier | Reference used by story-specific QA, review, and summary artifacts |
| Description | Concise statement of the finding |
| Severity | Severity assigned to the finding |
| Affected area | Relevant project area |
| Supporting evidence | Reproduction, observation, test result, or other evidence |
| Origin confidence | Whether the finding appears pre-existing, introduced, or uncertain, with confidence supported by available evidence |
| Originating story | Story whose work or verification surfaced the finding |
| Status | Initial value is `Open` |
| Affected repository | Repository identity when the workspace contains multiple repositories |

This feature defines the initial record only. It defines no lifecycle transitions, duplicate-detection mechanism, automatic resolution, closure, resolved history, or Bug Fixing integration. Story artifacts refer to the issue identifier and do not duplicate the full record.

## Story Checkpoint

- **Story identifier and approved behavior**
- **Actual implementation and approximate change size**
- **Automated and manual checks actually performed**
- **QA verdict and limitations**
- **Code Review verdict and unresolved findings**
- **Known-issue identifiers**
- **Outstanding work and status**: ready for owner acceptance, blocked, or incomplete
- **Progression**: owner review by default; automatic continuation only when explicitly selected for the current feature run and the checkpoint has no blocking findings

## Relationships

- A feature contains ordered user stories and a separate end-to-end integration guide.
- A user story has one acceptance guide and may have QA, review, and summary evidence.
- A finding may be referenced by a project-level known-issue identifier.
- A known-issue record is project-level, not feature-local; a multi-repository workspace record identifies its affected repository.
- A final integration result depends on the applicable story deliveries being complete. For US-005, issue-record verification and final integration are reported as separate stages.
