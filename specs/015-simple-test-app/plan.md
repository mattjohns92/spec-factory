# Implementation Plan: Simple Test App

**Branch**: `main` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

**Status**: US1 plan approved by owner on 2026-12-04. The owner later directed expansion of the app to support Feature 012's multi-story test; this amendment stages one positional task argument in US2 and multiple arguments in US3.

## Summary

Keep the small, directly editable command-line app in `test-app/`, with its existing no-argument prompt flow and no persistence. Add a single positional task-name input as US2; reserve batch positional input for US3 so the current story has a real, testable later-story boundary. Replace the old Feature 014 approach only after presenting the exact proposed removals and obtaining approval for them.

## Technical Context

- Python 3.11+ and the standard library, matching the existing repository; no new dependencies.
- No storage, external services, or separate test workspace.
- Run the app directly with Python; use the existing `unittest` runner for valid, invalid, and staged positional-input behavior.
- No owner-specified performance or scale targets.

## Constitution Check

The former draft constitution required an external fixture and isolated copies, conflicting with the newly confirmed approach. On 2026-12-04 the owner approved removing that requirement from the constitution, both Lead profiles, and related tests while retaining explicit owner acceptance. The amendment remains a draft pending ratification.

The owner approves the spec and plan before implementation; acceptance remains the owner's decision. Preserve unrelated work and obtain specific approval before deleting old files.

## Project Structure

```text
test-app/
    app.py
    README.md
tests/
    unit/
        test_test_app.py
specs/015-simple-test-app/
    spec.md
    plan.md
    research.md
    data-model.md
    contracts/cli.md
    quickstart.md
    stories/
        us-001/
        us-002/
        us-003/
```

The app is a small repository-local target, not part of the published Spec Factory package. The test location follows the repository's existing test structure.

## Implementation and Verification

1. Preserve the accepted US1 prompt, exact task display, invalid-input handling, and no-persistence behavior.
2. For US2, accept exactly one nonblank positional argument without prompting; reject multiple arguments until US3. Add focused subprocess tests and update the app README.
3. For US3, separately add multiple positional task-name display in argument order, with invalid batches rejected before partial output. Do not begin US3 before US2 reaches its required owner checkpoint.
4. Run the focused tests and exercise the app from the repository root. Verify that a subsequent run does not restore prior input.
5. Inventory original Feature 014 records and specific related changes in shared files. Show the exact deletion and amendment proposal to the owner; do not remove or revert anything before its specific approval.
6. After approved cleanup, rerun affected existing tests and review actual changes. Do not remove unrelated work or claim a full live Factory workflow was tested unless it was actually exercised.

## Design and Risks

See [research.md](research.md), [data-model.md](data-model.md), [CLI contract](contracts/cli.md), and [quickstart.md](quickstart.md). Direct testing can change the main working tree; existing Git and normal owner review remain the boundary. The app deliberately has no automatic reset or isolation.
