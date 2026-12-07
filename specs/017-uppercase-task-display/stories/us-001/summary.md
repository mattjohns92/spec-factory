# Story Summary: Uppercase Task Display — US-001

**Feature**: [spec.md](../../spec.md)  
**Story**: US-001 — Display a task name in uppercase  
**Approved objective**: Add an optional `--uppercase` flag for valid displayed task names, preserve all existing behavior without the flag, and retain prompt and validation behavior.  
**Approved guide**: [quickstart.md](./quickstart.md)  
**Status**: **accepted by owner on 2026-12-06** — required automated and direct checks passed, QA and Code Review passed, and the owner explicitly accepted the checkpoint.

## Actual changes

Application change:

- `test-app/app.py`: recognizes `--uppercase`, keeps the existing prompt when no task value is positional, validates before transformation, and changes only the displayed task casing when requested.
- `tests/unit/test_test_app.py`: adds positional and prompted uppercase tests; extends blank, EOF, and multiple-argument regression checks to flagged mode.
- `test-app/README.md`: documents positional and prompt usage.

Approximate app diff size: **46 insertions and 9 deletions** across the three existing application/test/documentation files. No generated files.

Feature workflow artifacts created or updated during this run:

- `.specify/feature.json` — current feature pointer updated to `specs/017-uppercase-task-display` (local/ignored configuration).
- `specs/017-uppercase-task-display/spec.md`
- `specs/017-uppercase-task-display/checklists/requirements.md`
- `specs/017-uppercase-task-display/plan.md`
- `specs/017-uppercase-task-display/research.md`
- `specs/017-uppercase-task-display/data-model.md`
- `specs/017-uppercase-task-display/quickstart.md`
- `specs/017-uppercase-task-display/tasks.md`
- `specs/017-uppercase-task-display/stories/us-001/quickstart.md`
- `specs/017-uppercase-task-display/stories/us-001/qa.md`
- `specs/017-uppercase-task-display/stories/us-001/review.md`
- `specs/017-uppercase-task-display/stories/us-001/summary.md`

These are Spec Kit and story-checkpoint records, not changes to Factory installation or app runtime behavior.

## Checks and outcomes

- `python -m unittest tests.unit.test_test_app` — **PASS**, 10 tests, exit status 0 (Engineer and QA independently reported successful runs).
- Direct unflagged positional input — **PASS**, output `Task: Write a test`, exit 0.
- Direct flagged positional input — **PASS**, output `Task: WRITE A TEST`, exit 0.
- Flagged and unflagged prompt inputs through subprocess stdin — **PASS**, prompt and corresponding output observed, exit 0.
- Blank flagged input — **PASS**, `Task cannot be empty.`, no task output, exit 1.
- EOF during flagged prompt — **PASS**, `No task was provided.`, no task output, app exit 1.
- Multiple task values, with and without flag — **PASS**, `Only one task-name argument is allowed.`, no task output, exit 1.
- `git diff --check -- test-app/app.py tests/unit/test_test_app.py test-app/README.md` — **PASS**, clean, exit 0.

Prompt scenarios used piped input, not a real terminal; terminal input echo was not verified. The captured app prompt and response were verified.

## QA and Code Review

- **QA verdict: PASS.** QA ran the focused suite and exercised the direct cases above. Full evidence: [qa.md](./qa.md).
- **Code Review verdict: PASS.** The reviewer inspected the source/docs, then a focused reviewer follow-up inspected the actual app/test diff. No findings remain. Review scope and limitations: [review.md](./review.md).
- The first review response was partial because its initial assignment omitted the diff; the actual final diff was subsequently reviewed in the focused follow-up. No code changes occurred between those review steps.
- Actual task-runtime model telemetry was not exposed. The role model requested from the configured preference was `gpt-6-luna`; actual runtime model is unknown.

## Baseline and unrelated work

QA inspected baseline `HEAD` `a6dc755` for the app and tests. Existing prompt, positional display, validation, EOF, and argument-count behavior were present at baseline. No story-blocking existing defect or introduced regression was identified.

The following other working-tree state was preserved and is not attributed to this story: `.factory/model-preferences.json` modified; Feature 016 and Factory Retrospective artifacts untracked; and the `factory-retro` source/bundled skills and `tests/unit/test_factory_retro_skill.py` untracked. The story implementation changes are limited to the three application paths listed above.

## Outstanding owner decision

The owner accepted US-001 on 2026-12-06. It is the only story in Feature 017, so this is the final feature acceptance checkpoint.
