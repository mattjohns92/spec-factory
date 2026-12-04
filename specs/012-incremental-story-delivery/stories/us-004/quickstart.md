# US-004 Quickstart: Record Checkpoints and Control Progression

## Objective

Verify that every story ends in an honest checkpoint and that the next story waits for owner acceptance by default or continues only after explicit run-local authorization.

## Prerequisites

- A disposable Spec Kit feature with at least two stories.
- A completed or controlled Story 1 implementation, actual QA results, and independent review results.
- An owner available to select review mode or explicitly select automatic continuation for a separate run.

## Test Data and Configuration

Prepare one passing story outcome, one blocked or incomplete verification outcome, and a separate run where the owner explicitly selects automatic continuation.

## Instructions

1. Complete Story 1 and inspect `stories/us-001/summary.md`.
2. With no progression mode selected, observe whether Factory Lead pauses for owner acceptance before Story 2.
3. Start a separate feature run in which the owner explicitly selects automatic continuation for that run.
4. Confirm continuation after a successful, non-blocked story checkpoint.
5. Repeat with missing QA evidence or an unresolved blocking finding.

## Expected Results

- Summary distinguishes approved behavior from actual changes, approximate change size, checks actually run, QA and review verdicts, known-issue IDs, outstanding work, limitations, and status.
- Default behavior requests owner acceptance before Story 2.
- Automatic continuation proceeds only when explicitly selected and QA/review are successful with no unresolved blocking findings.
- Missing or blocked evidence is reported as incomplete/blocked and prevents automatic advancement.
- Progress updates are concise and occur at meaningful milestones, material findings/decisions, and checkpoints.

## Negative and Edge Checks

- A passing implementation command alone does not establish story acceptance.
- No persistent auto-continuation preference is created.
- Do not create empty QA, review, or summary artifacts or claim pending work has completed.

## Later-Story Exclusions

This guide validates checkpoints and progression only; it does not authorize automatic progression in later sessions or change the approved feature scope.

## Dependencies and Limitations

The native runtime must preserve the owner's explicit selection for the current feature run. If that state cannot be reliably observed, report the limitation rather than assuming continuation was authorized.
