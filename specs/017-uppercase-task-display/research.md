# Research: Uppercase Task Display

## Decision 1: Extend the existing command-line argument handling

**Decision**: Add only the requested `--uppercase` option, keep the current single-task positional limit, and preserve the no-argument prompt.

**Rationale**: The app is a small test target with established behavior for no arguments, one positional task, and invalid argument counts. A general CLI framework or broader argument syntax is unnecessary.

**Alternatives considered**:

- Add a general-purpose argument parser or additional options: rejected as unnecessary for one flag.
- Change task-count behavior or add batch input: excluded from this feature.

**Evidence**: `test-app/app.py` and `tests/unit/test_test_app.py` cover prompt input, one positional task, whitespace handling, EOF, and multiple arguments.

## Decision 2: Preserve validation and apply uppercase only to displayed valid input

**Decision**: Keep empty-input and EOF handling intact. Apply uppercase to a valid task only when the flag is present.

**Rationale**: The feature changes display casing, not input acceptance, and should not alter existing error paths.

**Alternatives considered**:

- Normalize or trim the task value: rejected because the existing app preserves surrounding spaces and the feature does not request normalization.

## Decision 3: Reuse the current test and documentation surfaces

**Decision**: Add regression cases to `tests/unit/test_test_app.py` and usage examples to `test-app/README.md`.

**Rationale**: Both are existing, directly relevant surfaces. New test infrastructure is not needed.

**Alternatives considered**:

- Create a new test module or test harness: rejected as duplicate structure.
- Add Factory/Spec Kit setup inside `test-app/`: rejected; the repository root is the supported Git project and workspace, while `test-app/` is the application target.

## Decision 4: No separate external contract

**Decision**: Do not create a contract artifact.

**Rationale**: This is a local command-line behavior with no external API. The spec, focused tests, and README define and verify its observable behavior.
