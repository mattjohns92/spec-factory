# Implementation Plan: Uppercase Task Display

**Branch**: `017-uppercase-task-display` (no branch creation observed) | **Date**: 2026-12-06 | **Spec**: [spec.md](./spec.md)

**Input**: Owner-approved specification for an optional uppercase display mode in the repository-local test app.

**Status**: Approved by owner on 2026-12-06

## Summary

Extend the existing task app with an optional `--uppercase` flag. Keep the current no-flag prompt, positional input, output, validation, and argument-count behavior unchanged. The flag applies to either one supplied task name or the existing prompt flow. Add focused regression cases to the existing test module and document the new invocation.

The owner approved the specification and this plan on 2026-12-06.

## Technical Context

**Language/Version**: Python 3.11+ (existing project requirement).

**Primary Dependencies**: Python standard library only; no new dependencies.

**Storage**: None; task values remain in-memory for a single invocation.

**Testing**: Existing `unittest` subprocess tests in `tests/unit/test_test_app.py`, plus direct app invocations described in [quickstart.md](./quickstart.md).

**Target Platform**: Existing local command-line app on supported Python environments.

**Project Type**: Repository-local command-line test application.

**Performance Goals**: None; preserve the app's simple synchronous behavior.

**Constraints**: Preserve all existing behavior when the flag is absent; continue rejecting blank input, EOF, and multiple task-name arguments without outputting a task. Keep changes confined to the app, directly related tests, and usage documentation. Do not change Spec Kit or Factory configuration.

**Scale/Scope**: One optional display behavior, one existing app file, its existing test module, and the app README.

## Constitution Check

The constitution remains a draft pending product-owner ratification; this check treats it as project guidance without claiming ratification.

- **Spec Kit and owner authority**: Use the existing spec, plan, task, and approval workflow. This plan requires owner approval before implementation. Pass.
- **Evidence-based quality**: Preserve existing validation and test all changed behavior with focused regression coverage. Report actual commands and outcomes. Pass.
- **Simplicity**: Use existing app and `unittest` patterns without dependencies or new project structure. Pass.
- **Test target**: Live manual app checks target `test-app/`, as required by the development workflow. Pass.
- **Scope**: Do not install tools into `test-app/`, add a nested Git repository, or alter Factory/Spec Kit configuration. Pass.

**Post-design recheck**: The proposed design retains these constraints. No constitution exception is proposed.

## Research Decisions

1. **Reuse current argument and test patterns**: Keep the existing app entry point and extend the existing `tests/unit/test_test_app.py` subprocess helper and assertions. The app currently accepts either no arguments (prompt) or one positional task name and rejects more than one argument.
2. **No new parser or dependency**: Recognize the single requested flag using the app's existing lightweight argument handling. Preserve the existing task-count validation after accounting for the flag; do not introduce a general-purpose CLI framework.
3. **Apply formatting after validation**: Preserve input validation and output formatting, applying uppercase only to the displayed task value when requested. This avoids changing the error behavior for empty values or EOF.
4. **Update usage documentation**: Add the flag's positional and prompt usage to `test-app/README.md`; retain existing examples and no-flag behavior.
5. **No external interface contract**: The command-line interaction is a small local app behavior documented by the README and test scenarios; no separate contract artifact is needed.

## Design and Delivery

1. **Application behavior**: Extend `test-app/app.py` to recognize `--uppercase` alongside the existing optional positional value. With no positional value, preserve the current prompt; when the flag is present, uppercase the valid task for display. Without the flag, preserve exact current display. Continue rejecting invalid or multiple task values without task output.
2. **Regression tests**: Extend `tests/unit/test_test_app.py` to verify positional uppercase output, prompted uppercase output, unchanged no-flag display, unchanged blank/EOF failures, and unchanged rejection of multiple task names.
3. **Documentation**: Update `test-app/README.md` with concise usage examples for the flag and its prompt behavior.
4. **Verification**: Run `python -m unittest tests.unit.test_test_app` and the direct invocations in [quickstart.md](./quickstart.md). QA and Code Reviewer inspect the actual change and test evidence before presenting the story for owner acceptance.

## Hypothesis, Baseline, and Rollback

**Hypothesis**: A small optional output transformation can be added without affecting existing input behavior, and the established tests can detect regressions.

**Baseline**: `test-app/app.py` currently prompts with no arguments, displays one positional task unchanged, rejects blank input and EOF, and rejects multiple positional arguments. `tests/unit/test_test_app.py` contains seven existing subprocess tests for these behaviors. The README documents prompt and one-positional-task usage.

**Evaluation**: Run the existing test module with new flagged and unflagged cases. Manually verify positional and prompted uppercase output plus invalid-input behavior as described in the quickstart. Compare the repository state to ensure only approved app, test, and README paths changed.

**Rollback**: Revert only feature-specific changes in `test-app/app.py`, `tests/unit/test_test_app.py`, and `test-app/README.md` after ordinary Git inspection. Preserve all unrelated working-tree changes and do not alter Factory or Spec Kit configuration.

## Project Structure

### Documentation (this feature)

```text
specs/017-uppercase-task-display/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md                 # generated after plan approval
```

### Affected application and tests

```text
test-app/app.py
test-app/README.md
tests/unit/test_test_app.py
```

No separate application package or Factory installation is introduced. Use the repository root as the Spec Kit/Factory workspace and `test-app/` as the live application target.

## Complexity Tracking

No constitution violations or additional infrastructure are proposed.
