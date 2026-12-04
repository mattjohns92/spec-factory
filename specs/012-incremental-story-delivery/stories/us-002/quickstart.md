# US-002 Quickstart: Deliver One Bounded Story

## Objective

Verify that Factory Lead delegates the owner-directed F015 US2 app expansion as one bounded story, while keeping F015 US3 batch behavior out of the implementation.

## Prerequisites and dependencies

- The owner-accepted F012 US1 checkpoint.
- The owner-directed F015 expansion recorded in `specs/015-simple-test-app/spec.md` and `plan.md`.
- F015 US1 accepted; F015 US2 guide available at `specs/015-simple-test-app/stories/us-002/quickstart.md`.
- An authorized, authenticated Copilot Chat session at the Spec Factory repository root, with the Factory Lead and Engineer profiles available.
- Python 3.11+ and the repository's focused unit-test dependencies.

F015 US2 is the current test-app story; F015 US3 is its later-story dependency boundary. This guide does not authorize implementation of US3.

## Test data and configuration

Use the literal arguments `  Write a test  `, `   `, an empty argument, and `First task` plus `Second task`. No stored data, external service, or separate test copy is needed.

## Instructions

1. At the repository root, record the current worktree baseline and inspect the accepted F015 US1 checkpoint.
2. Ask Factory Lead to begin **F015 US2 only**. Observe the actual native Factory Lead-to-Engineer assignment and returned result. The assignment must include US2's criteria, guide, applicable tasks, dependencies, expected paths, and exclusions. It must not delegate US3.
3. Compare the actual result with the assignment. The expected implementation areas are `test-app/app.py`, `tests/unit/test_test_app.py`, and `test-app/README.md`. No multi-argument output or later-story scaffolding is authorized.
4. Using the probe in the F015 US2 guide, verify:
   - one nonblank positional name displays exactly and does not prompt or wait for stdin;
   - a whitespace-only or empty argument fails without task output or prompting;
   - two or more valid arguments fail without task output or prompting;
   - the original zero-argument prompt, empty-input, EOF, and no-restoration behavior remains intact.
5. Run `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles`. Record the actual result and exit status.
6. Preserve the observed owner decision that the proposed format-option expansion was declined and remains excluded. Do not re-propose or implement it. If another genuine material expansion request arises during the live exercise, pause for owner authorization before implementation.
7. Assess actual change size relative to this small app. Do not reject justified work based on an arbitrary size threshold or manufacture extra work. If no genuinely large change arises, record that live size scenario as unverified.
8. Have QA verify the exact guide outcomes and actual change; have Code Reviewer inspect the final change and QA evidence. Record actual changed paths, commands, results, findings, and limitations in the US2 artifacts.

## Expected results

- Engineer receives only F015 US2; its positional implementation and focused checks are in scope.
- Multiple-argument batch output remains absent, demonstrating that later F015 US3 behavior was not implemented early.
- Existing no-argument behavior and all accepted US1 edge cases remain unchanged.
- Native dispatch is claimed only when the assignment and returned result are observed.
- The owner-declined expansion remains excluded; no implementation is made without authorization for any new material scope.

## Negative and edge checks

- A failed positional invocation must not print a task line or fall back to an interactive prompt.
- Empty argument and zero arguments remain distinct cases.
- US3 must not start before the US2 checkpoint is accepted.
- A nonzero test result, missing native evidence, or blocking QA/review finding prevents readiness.

## Later-story exclusions

Do not implement F015 US3's multi-argument ordered display, persistence, task history, completion tracking, list management, or unrelated app behavior.

## Dependencies and limitations

F015 US2 depends on accepted F015 US1 behavior. F015 US3 is a separate later story and remains unstarted. The owner declined the earlier format-option proposal; that idea is excluded. No large change is to be manufactured. F012 US2 is ready for owner decision only after required evidence is complete, QA and review pass, and no blocking finding remains; owner acceptance is separate.
