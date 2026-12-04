# Feature 012 End-to-End Validation

This guide validates the complete story-delivery workflow after applicable stories are implemented. It is not a concatenation of the story guides; use each story guide during its own delivery checkpoint.

## Prerequisites

- Python 3.11 or newer and the repository's existing test dependencies.
- A disposable Spec Kit project/repository for behavior checks; do not use CB Web App or another real application.
- For the native delegation check: an authorized, authenticated VS Code Copilot Chat session opened at the disposable project root, a working Spec Kit Copilot integration, and discoverable Factory Lead and Engineer profiles.
- Multiple user stories with approved acceptance criteria, including a dependency and behavior reserved for a later story.
- For multi-repository verification, at least two disposable repositories in a workspace.

If the native runtime or required permissions are unavailable, record that limitation. Do not substitute mocks or role-play for the actual native delegation requirement.

## Automated Regression Checks

From the Spec Factory repository root, run the documented focused unit checks:

```powershell
python -m unittest tests.unit.test_installer tests.unit.test_agent_profiles tests.unit.test_readiness_check tests.unit.test_specialist_models tests.unit.test_public_package tests.unit.test_public_cli
```

Run installation, refresh, and distribution regression checks:

```powershell
python -m unittest tests.integration.test_install_workflow tests.integration.test_refresh_workflow tests.integration.test_public_distribution
```

The implementation adds or updates focused tests for story-boundary instructions, issue fields and references, source/packaged content parity, checkpoint behavior, and legacy features without story folders. Include those tests in the relevant commands after they exist. Record actual command results; a passing static test does not prove live delegation.

## Disposable-Project Acceptance

1. Prepare and approve a synthetic multi-story feature. Confirm that story guides exist before implementation and that each guide follows its approved criteria.
2. Use the actual Factory Lead-to-Engineer native handoff for the first story. Inspect the assignment and returned diff to verify that later-story behavior was not implemented early.
3. Exercise an introduced regression, a pre-existing unrelated issue, an uncertain-origin finding, and an optional improvement. Confirm QA and Code Review classify findings independently; only in-scope introduced defects are automatically corrected.
4. Verify the default story checkpoint pauses for owner acceptance. Normally, a separate run explicitly selects automatic continuation and verifies that it proceeds only after successful QA and review with no unresolved blocking finding.
5. Verify the affected repository's suitable registry is reused, or the issue is added to that repository's `docs/known-issues.md` with required fields and initial `Open` status. In a multi-repository workspace, verify the affected repository is identified.
6. Confirm story QA, review, and summary artifacts reference known-issue identifiers without copying full issue records. Confirm recording an issue does not authorize a fix.
7. After all applicable stories are complete, run the root `quickstart.md` and relevant cross-story regression and integration checks. Keep integration findings subject to the same scope controls.
8. Test a legacy feature with no story folders; confirm the existing workflow remains usable without migration.
9. Confirm no issue discovery during new specification/planning, advanced duplicate detection, lifecycle management, automatic resolution/closure, Bug Fixing ID integration, resolved history/reporting, or automatic inclusion in new specifications was added.

**Owner-approved deviation for this final integration:** On 2026-12-04 at 16:19 (+10:30), the owner waived the separate automatic-continuation check. Do not run or report that behavior as verified for this delivery.

## Expected Results

- Each approved story is handed off and verified as a bounded increment, with later-story behavior excluded until authorized.
- Story-specific guides and checkpoints are stored under their story folders; the root guide validates end-to-end behavior.
- Finding classifications, issue references, owner progression, and limitations match the approved specification.
- Source and packaged profile changes remain consistent; existing installer, refresh, readiness, and distribution tests pass.
- The native delegation result is independently recorded. If actual dispatch is unavailable, the feature remains limited or blocked rather than fully verified.

## Final Integration

Final integration runs after all applicable stories reach their required checkpoints. Verify cross-story interactions and the root guide separately from any independently tested part of US-005. Passing US-005 registry checks alone does not mean final integration passed.

**T029 outcome (2026-12-04): OPEN / partial evidence.** T027 and T028 passed as recorded in the US5 QA artifact. The final focused regression command passed 83 tests; `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles` passed 43 tests. The owner-reported F015 US2 handoff was accepted, and the parent verified its fixture diff and eight-test run. Code Review passed for the staged diff snapshot, but this does not establish direct native-session evidence or complete live root-guide integration. The separate automatic-continuation check was waived by the owner and was not run. Raw native assignment/authentication telemetry is unavailable, so T029 remains unchecked rather than fully verified.
