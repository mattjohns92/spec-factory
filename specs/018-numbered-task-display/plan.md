# Implementation Plan: Numbered Task Display

**Branch**: `018-numbered-task-display` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Status**: Approved by owner on 2026-12-06; implementation has not started.

**Input**: Approved feature specification for an optional `--numbered` option in `test-app/`.

## Summary

Add `--numbered` to the existing one-task CLI display. Numbered output prefixes the existing `Task: ` label with `1. `; omitting the flag preserves existing output. The option composes with `--uppercase`, and existing prompt, validation, and argument-count behavior remains unchanged. Use the existing standard-library subprocess test suite and update the app README.

## Technical Context

- **Language/Version**: Python 3.11+, matching the repository's `requires-python`.
- **Primary Dependencies**: Python standard library only; no dependency changes.
- **Storage**: None; task values remain transient.
- **Testing**: `python -m unittest tests.unit.test_test_app`.
- **Target Platform**: Existing repository-supported Python environments.
- **Project Type**: Repository-local command-line sample app.
- **Performance Goals**: No performance target is applicable to this output-formatting change.
- **Constraints**: Preserve current no-flag and `--uppercase` output, prompting, invalid-input handling, and rejection of multiple task names. Keep app and README changes in `test-app/`; add focused coverage to the established `tests/unit/test_test_app.py`.
- **Scale/Scope**: One task per invocation; `--numbered` displays the 1-based position `1`.

## Constitution Check

**Pre-design gate**

- Spec Kit artifacts and owner approval remain the source of scope and authorization: **PASS**. The specification and plan are approved; implementation may proceed within the accepted scope.
- Work stays local and proportionate, preserves unrelated changes, and adds no dependencies or external actions: **PASS**.
- Existing observable behavior is protected with regression coverage and explicit checks: **PASS**.
- No security, privacy, persistence, or data-model expansion is introduced: **PASS**.

No gate violations or exceptions are required.

## Project Structure

### Documentation (this feature)

```text
specs/018-numbered-task-display/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── cli.md
├── checklists/
│   └── requirements.md
└── stories/
    └── us-001/
        └── quickstart.md
```

### Implementation and tests

```text
test-app/
├── app.py
└── README.md
tests/
└── unit/
    └── test_test_app.py
```

**Structure Decision**: Extend the existing single-file app and its README. Put regression coverage in the existing subprocess-based unittest module; no new application modules, dependencies, or test frameworks are needed. Spec Kit planning and story-checkpoint artifacts remain under this feature directory.

## Story Plan

### US-001 - Display a numbered task (P1)

- **Objective**: Let the user opt into a 1-based prefix for a task display while preserving the existing default and uppercase modes.
- **Acceptance criteria**:
  - Default positional output remains exactly `Task: <name>\n`.
  - `--numbered` positional and prompted output uses `1. Task: <name>\n`.
  - Both flags yield `1. Task: <UPPERCASE NAME>\n`, independent of flag order.
  - Existing task validation, prompt, EOF, and multiple-positional-argument rejection remain intact.
  - README documents numbered and combined-flag usage; focused automated tests cover default, numbered, and combined output.
- **Dependencies**: None; this is the only story. The current app's existing `--uppercase` behavior is the required baseline.
- **Likely change areas**: `test-app/app.py`, `test-app/README.md`, and `tests/unit/test_test_app.py`.
- **Size and risks**: Small. Main risk is changing existing output or mishandling option order; exact-output subprocess assertions and existing regression tests cover this.
- **Story guide**: Draft `stories/us-001/quickstart.md` from these criteria before implementation; it must include manual positive, combined-flag, prompt, and negative checks.

## Implementation and Verification

1. Recognize `--numbered` as an option without changing the existing one-task input rules.
2. Prefix only the displayed task line when numbering is enabled; apply uppercase to the task text when requested, preserving the existing label and its default output.
3. Add focused subprocess tests for exact default output, numbered output, and combined flags; retain the existing regression tests.
4. Update `test-app/README.md` with positional and combined-flag invocations.
5. Run the focused unittest module, then perform every manual scenario in the approved US-001 guide and record actual results.
6. Review only the actual feature changes against the approved spec and plan; preserve pre-existing uncommitted work.

## Post-design Constitution Check

- No new dependency, service, storage, permission, or project-level runtime behavior is introduced: **PASS**.
- The plan stays within the approved sample-app behavior and required tests/docs; implementation is gated on owner approval: **PASS**.
- Required measurable behavior is verifiable through exact CLI output and the existing focused test runner: **PASS**.

No post-design gate violations or exceptions are required.

## Complexity Tracking

No constitution violations; no complexity justification is required.
