# F015 US2 — Supply one task name without a prompt

**Objective:** Verify that exactly one nonblank positional task name is displayed unchanged, without prompting or waiting for stdin. Blank arguments and invocations with two or more arguments must fail without task output. Zero arguments retain the accepted US1 behavior. US3 batch support is not part of US2.

## Prerequisites and dependencies

- Run from the repository root in PowerShell with Python 3.11 or newer available as `python`.
- US2 depends on the accepted US1 baseline.
- Run this guide against the US2 implementation before US3 changes multiple-argument behavior.

## Required data and configuration

Use the literal names and blank values below. No configuration, saved data, external service, or separate test copy is needed.

## Steps and expected results

1. Paste this probe into PowerShell from the repository root. It creates no files and passes empty arguments directly through Python.

   ```powershell
   $F015Probe = @'
   import subprocess
   import sys

   def probe(args, data=None, keep_open=False):
       command = [sys.executable, "-B", r"test-app\app.py", *args]
       print(f"args={args!r}, input={data!r}, stdin_open={keep_open}")
       if keep_open:
           with subprocess.Popen(command, stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=True) as child:
               try:
                   child.wait(timeout=10)
               except subprocess.TimeoutExpired:
                   child.kill()
                   child.communicate()
                   print("FAIL: app waited for input")
                   return
               stdout, stderr = child.communicate()
               status = child.returncode
       else:
           result = subprocess.run(command, input=data, capture_output=True,
                                   text=True, timeout=10)
           status, stdout, stderr = result.returncode, result.stdout, result.stderr
       print(f"exit={status}; stdout={stdout!r}; stderr={stderr!r}")

   '@
   function Invoke-F015Probe {
       param([string]$Cases)
       ($F015Probe + "`n" + $Cases) | python -B -
   }
   Invoke-F015Probe @'
   probe(["Write a test"], "")
   probe(["  Write a test  "], keep_open=True)
   probe(["   "], "")
   probe([""], "")
   probe(["First task", "Second task"], "")
   probe(["First task", "Second task", "Third task"], "")
   '@
   ```

2. Verify each result:

   | Case | Expected result |
   |---|---|
   | One name, stdin at EOF | Exit `0`; stdout exactly `'Task: Write a test\n'`; stderr empty. |
   | One name with two leading and two trailing spaces, stdin open but no input sent | Exits without waiting; exit `0`; stdout exactly `'Task:   Write a test  \n'`; stderr empty. |
   | One whitespace-only or empty argument | Nonzero exit; stdout empty; clear blank-task error on stderr; no prompt or fallback. |
   | Two or three valid names | Nonzero exit; stdout empty; clear multiple-argument error on stderr; no prompt and no partial task output. |

   Judge new argument-count diagnostics by their meaning, not exact wording or a particular nonzero code. The established blank-input message is `Task cannot be empty.` The first of the three spaces after `Task:` in the exact-output example belongs to the `Task: ` prefix.

3. Run the existing no-argument regression checks from US1: enter a task interactively; run a second fresh process; try empty input, whitespace-only input, and immediate EOF. Confirm the original behavior and that no prior task is restored.
4. Run `python -B -m unittest tests.unit.test_test_app`. Expect exit `0` and `OK`; record actual manual and automated results for T012.

## Negative and edge checks

- An empty argument is different from no arguments and must fail.
- Multiple arguments are rejected in US2 even if each name is valid.
- A failed invocation must not display a partial task or prompt for replacement input.
- The no-argument prompt flow and EOF error remain unchanged.

## Later-story exclusions

Do not implement or expect multiple-argument batch output. US3 is a distinct later story. Do not add persistence, task history, completion tracking, list management, CLI flags, or the previously declined `--format` idea.

## Limitations and checkpoint

These are black-box command checks, not a filesystem audit. US3 remains unstarted until US2 passes this guide and required checks and the owner explicitly accepts the US2 checkpoint.
