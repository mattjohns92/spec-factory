# Story Summary: Numbered Task Display - US-001

**Feature**: [spec.md](../../spec.md)  
**Story**: US-001 - Display a numbered task  
**Approved objective**: Add optional 1-based numbering to the single-task CLI display while preserving default output and existing `--uppercase` behavior.  
**Approved guide**: [quickstart.md](./quickstart.md)  
**Status**: **Accepted by owner on 2026-12-06**.

## Approved behavior

- Without `--numbered`, preserve the current `Task: <name>` output.
- With `--numbered`, prefix the existing label with `1. `.
- Compose numbering and uppercase behavior in either flag order.
- Preserve prompt, input validation, EOF, and multiple-task rejection behavior.
- Document the new option and add focused tests.

## Actual implementation changes

- `test-app/app.py`: recognizes `--numbered`; prefixes the display with `1. ` only when enabled; preserves the existing single-task, prompt, validation, and uppercase paths.
- `test-app/README.md`: documents numbering, prompt use, and combined flags.
- `tests/unit/test_test_app.py`: adds exact-output cases for numbered and combined output, both flag orders, and prompt behavior; strengthens output assertions and extends validation coverage.

These are three existing application, documentation, and test files. The change is small; an exact story-only line count was not calculated because the same files already contained pre-existing, uncommitted uppercase changes. The test-specific delta adds focused cases and strengthens related assertions.

## Feature workflow artifacts

Created or updated for this feature:

- `.specify/feature.json` - points to this feature directory.
- `specs/018-numbered-task-display/spec.md`
- `specs/018-numbered-task-display/checklists/requirements.md`
- `specs/018-numbered-task-display/plan.md`
- `specs/018-numbered-task-display/research.md`
- `specs/018-numbered-task-display/data-model.md`
- `specs/018-numbered-task-display/contracts/cli.md`
- `specs/018-numbered-task-display/quickstart.md`
- `specs/018-numbered-task-display/tasks.md`
- `specs/018-numbered-task-display/stories/us-001/quickstart.md`
- `specs/018-numbered-task-display/stories/us-001/qa.md`
- `specs/018-numbered-task-display/stories/us-001/review.md`
- `specs/018-numbered-task-display/stories/us-001/summary.md`

Spec Kit and checkpoint artifacts are separate from implementation changes. No other pre-existing dirty or untracked work is attributed to this story.

## Checks and outcomes

- **Automated**: `python -m unittest tests.unit.test_test_app` - PASS; QA reported 14 tests passed, exit status 0. Separate stdout/stderr capture and elapsed time were unavailable.
- **Implementation hygiene**: `git diff --check -- test-app/app.py test-app/README.md tests/unit/test_test_app.py` - Engineer reported PASS; the exact exit status was not included in the handoff.
- **Manual positional and flag checks**: QA exercised default, numbered, uppercase-only, and combined flags in three orders - PASS; outputs matched the acceptance guide and valid child exit statuses were 0.
- **Manual prompt checks**: QA exercised default, numbered, and combined prompt flows using piped stdin - PASS; expected prompt and task output observed, child exit statuses 0.
- **Negative checks**: QA exercised whitespace-only task input, multiple task arguments, and EOF - PASS; invalid child exit statuses were 1, expected errors were observed, and no successful task line was displayed.
- **Baseline comparison**: QA reported current default positional and prompt output matched committed `HEAD` app output executed in memory. This did not reconstruct the exact pre-story working tree.
- **Code review**: Final delegated Code Reviewer verdict PASS after receiving the literal diff; no findings.

Full QA commands/actions, expected and actual outputs, statuses, and limitations are in [qa.md](./qa.md). Review evidence and review-attempt history are in [review.md](./review.md).

## Known issues and outstanding work

- No known issue IDs were raised by QA or review.
- No blocking finding remains.
- Full repository tests and live-terminal input echo were not checked; these were not required for this bounded story.
- The owner explicitly accepted the US-001 checkpoint on 2026-12-06. No next story is defined; the feature is complete.

## Preserved pre-existing work

Before US-001 implementation, the worktree already had uncommitted uppercase-related changes in the three implementation/test files and other unrelated dirty or untracked paths. Those changes were preserved and are not represented as originating in this story.
