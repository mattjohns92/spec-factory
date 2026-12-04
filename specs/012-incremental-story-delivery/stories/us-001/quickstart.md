# US-001 Quickstart: Prepare Independently Verifiable Stories

## Objective

Verify that planning prepares each story's acceptance guide from approved criteria before implementation, identifies genuine dependencies, and preserves the root end-to-end guide.

## Prerequisites

- A disposable Spec Kit project with the Factory Lead and Architect profiles available.
- An approved synthetic feature specification with at least three user stories, one later-story exclusion, and one genuine story dependency.
- No implementation of the synthetic feature has started.

## Test Data and Configuration

Use a small synthetic feature with distinct story identifiers and acceptance criteria. Include one story that depends on a preceding story; do not make all stories artificially independent.

## Instructions

1. Ask Factory Lead to coordinate planning for the approved feature.
2. Inspect the generated feature plan and each `stories/us-NNN/quickstart.md` before any Engineer implementation begins.
3. Check each guide against its approved objective and criteria.
4. Inspect the root `quickstart.md` for complete-feature integration coverage.
5. Confirm the stated dependency and later-story exclusions are understandable.

## Expected Results

- Every independently deliverable story has its own guide prepared before implementation.
- Guides state objective, prerequisites, required data/configuration, steps, expected outcomes, negative/edge checks, later-story exclusions, and real limitations or dependencies.
- The dependent story's limitation is explicit; planning does not silently split, combine, or reorder approved stories.
- The root quickstart remains a distinct end-to-end guide and is not a concatenation of story guides.
- No code for this feature was implemented as part of guide preparation.

## Negative and Edge Checks

- A guide must not claim independence where the approved criteria require a prior story.
- Missing test setup or expected results must be reported rather than inferred from implementation.
- Confirm that a feature without stories remains on the existing workflow and is not forced through story-directory migration.

## Later-Story Exclusions

This check validates planning and guide quality only. It does not authorize implementation, story progression, known-issue lifecycle management, or feature integration.

## Dependencies and Limitations

Actual Architect availability and outputs depend on the supported agent runtime. Record whether the handoff was genuinely delegated; do not claim independent work if only one agent performed the pass.
