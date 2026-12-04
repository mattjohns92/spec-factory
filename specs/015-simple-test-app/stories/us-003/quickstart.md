# F015 US3 — Display several supplied task names in order

**Objective:** Verify that multiple nonblank positional task names produce exactly one `Task:` line per argument, in supplied order, without prompting. Any blank argument rejects the entire batch before task output.

## Prerequisites and dependencies

- Run from the repository root in PowerShell with Python 3.11 or newer available as `python`.
- This is a separate later story, **not part of US2**. Use this guide only after the owner accepts the US2 checkpoint, US3 scope is authorized, and US3 is implemented.
- The `Invoke-F015Probe` function from the US2 guide must be loaded in the current PowerShell session.

## Required data and configuration

Use the literal batches below, including whitespace-only and empty arguments. No configuration, saved data, external service, or separate test copy is needed.

## Steps and expected results

1. Run:

   ```powershell
   Invoke-F015Probe @'
   probe(["Second task", "First task"], "")
   probe(["First task", "  Middle task  ", "First task"], keep_open=True)
   probe(["First task", "   ", "Third task"], "")
   probe(["First task", ""], "")
   probe(["  Write a test  "], keep_open=True)
   probe(["   "], "")
   probe([""], "")
   '@
   ```

2. Verify each result:

   | Case | Expected result |
   |---|---|
   | Two names in non-alphabetical order | Exit `0`; stdout exactly `'Task: Second task\nTask: First task\n'`; stderr empty; no prompt. |
   | Three names, surrounding spaces on the middle name, and a repeated name | Exits without waiting; exit `0`; stdout exactly `'Task: First task\nTask:   Middle task  \nTask: First task\n'`; stderr empty. No trimming, sorting, or deduplication. |
   | Whitespace-only or empty argument within a batch | Nonzero exit; stdout empty; clear invalid-input error on stderr. No prompt or partial task output. |
   | One nonblank argument with surrounding spaces | US2 behavior unchanged: exit `0`; stdout exactly `'Task:   Write a test  \n'`; stderr empty. |
   | One whitespace-only or empty argument | US2 rejection remains unchanged: nonzero exit, stdout empty, clear blank-task error, and no prompt. |

   The contract does not fix the exact batch-error wording or numeric failure code. A diagnostic does not compensate for partial task output.

3. Run the zero-argument regression checks from US1. Confirm that no name from a previous batch is restored.
4. Run `python -B -m unittest tests.unit.test_test_app`. Expect exit `0` and `OK`; record actual results for T016.

## Negative and edge checks

- Batch output preserves argument order and repeated values.
- A batch containing any invalid argument fails atomically; no valid prefix is printed.
- Zero- and one-argument behavior remains unchanged.

## Later-story exclusions

No additional story behavior is required. Batch display does not add persistence, task history, completion tracking, list management, CLI flags, or a separate test-project workflow.

## Limitations and checkpoint

The fresh-run check is not a filesystem audit. Passing this guide does not establish a live Spec Factory run or owner acceptance.
