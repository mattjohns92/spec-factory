# US-003 Quickstart: Verify and Review Within Story Scope

## Objective

Verify that QA and Code Reviewer independently assess the selected story, classify findings by origin and relationship, and trigger only bounded in-scope corrections.

## Prerequisites

- A disposable Spec Kit repository with the Factory Lead, Engineer, QA Engineer, and Code Reviewer profiles available.
- One approved story with a story-specific guide and a controlled baseline.
- Permission to use the disposable repository; no customer application or real user data.

## Test Data and Configuration

Prepare isolated examples of:

- A defect introduced by the current story.
- An unrelated defect present in the baseline.
- A finding whose origin cannot be determined from available evidence.
- An optional improvement unrelated to acceptance.
- If safe, an existing defect that directly blocks the story.

## Instructions

1. Have Engineer implement only the selected story in the disposable repository.
2. Delegate QA independently to execute the story guide, acceptance criteria, relevant negative checks, and regression checks.
3. Have Code Reviewer independently inspect the actual diff, requirements, and QA evidence.
4. Compare finding classifications with the baseline and actual evidence.
5. Coordinate narrow correction of an introduced regression, then repeat affected QA and review.
6. Confirm that any relevant unrelated or deferred findings are recorded in the project-level registry and referenced by ID in story artifacts.

## Expected Results

- QA and review report checks actually performed and classify introduced regressions, story-blocking existing defects, unrelated pre-existing defects, uncertain-origin findings, and optional improvements.
- Introduced regressions are corrected before acceptance; affected verification and review repeat after changes.
- Existing blockers are corrected only within approved scope; material expansion pauses for owner input.
- Unrelated or uncertain findings remain evidenced and classified; recording them does not authorize Engineer to fix them.
- Serious security, financial-correctness, or data-loss risks are prominently reported without authorizing unlimited unrelated changes.

## Negative and Edge Checks

- Missing baseline evidence does not cause an uncertain finding to be labeled a new regression.
- QA does not claim a manual check, external provider, or browser check that was not actually performed.
- A new issue record starts Open; no lifecycle or automatic resolution behavior is exercised.

## Later-Story Exclusions

Do not repair unrelated existing defects or implement later-story behavior. Do not add issue discovery, deduplication, closure, Bug Fixing ID integration, or resolved-history reporting.

## Dependencies and Limitations

Finding origin depends on available baseline and reproduction evidence. Record uncertainty when the evidence cannot establish whether the current story introduced the problem.
