# Story Acceptance Guide: US-001 — Display a task name in uppercase

**Objective:** Verify `--uppercase` uppercases a valid task for display, whether supplied positionally or entered at the existing prompt. Without the flag, display remains unchanged. Existing validation and multiple-argument rejection remain in effect.

## Prerequisites and required data

- Run commands from the repository root; the live application is `test-app\app.py`.
- Spec Kit and Factory context remain at the repository root.
- Python 3.11 or newer; no additional dependencies or configuration.
- Use `Write a test` as the mixed-case sample. The app does not save task data.
- Run this guide after the approved implementation is present.

## Exercise steps and expected results

1. **Unflagged positional input**

   ```powershell
   python test-app\app.py "Write a test"
   ```

   Expected: exit code `0`; stdout is `Task: Write a test` followed by a newline; stderr is empty.

2. **Flag with positional input**

   ```powershell
   python test-app\app.py --uppercase "Write a test"
   ```

   Expected: exit code `0`; stdout is `Task: WRITE A TEST` followed by a newline; stderr is empty. The flag is not displayed as task text.

3. **Flag-only invocation retains the prompt**

   ```powershell
   python test-app\app.py --uppercase
   ```

   At the prompt, enter `Write a test` and press Enter.

   Expected interactive transcript:

   ```text
   Enter a task: Write a test
   Task: WRITE A TEST
   ```

   Exit code is `0`, with no stderr. The typed input shown after the prompt is terminal echo, not additional app output.

4. **Unflagged prompt remains unchanged**

   ```powershell
   python test-app\app.py
   ```

   At the prompt, enter `Write a test` and press Enter.

   Expected interactive transcript:

   ```text
   Enter a task: Write a test
   Task: Write a test
   ```

   Exit code is `0`, with no stderr.

## Negative and edge checks

1. **Whitespace-only task with the flag**

   ```powershell
   python test-app\app.py --uppercase "   "
   ```

   Expected: exit code `1`; stdout is empty; stderr is `Task cannot be empty.` followed by a newline. No task is displayed.

2. **EOF during flag-only prompt**

   ```powershell
   python -c "import subprocess,sys; r=subprocess.run([sys.executable, 'test-app/app.py', '--uppercase'], input='', text=True, capture_output=True); print('stdout='+repr(r.stdout)); print('stderr='+repr(r.stderr)); print('exit='+str(r.returncode))"
   ```

   Expected:

   ```text
   stdout='Enter a task: '
   stderr='No task was provided.\n'
   exit=1
   ```

   No task is displayed.

3. **Multiple task values with the flag**

   ```powershell
   python test-app\app.py --uppercase "First task" "Second task"
   ```

   Expected: exit code `1`; stdout is empty; stderr is `Only one task-name argument is allowed.` followed by a newline. No prompt or task output appears.

4. **Multiple task values without the flag**

   ```powershell
   python test-app\app.py "First task" "Second task"
   ```

   Expected: the same rejection as the preceding check: exit code `1`, empty stdout, and `Only one task-name argument is allowed.` on stderr, followed by a newline.

Run the automated regression suite from the repository root:

```powershell
python -m unittest tests.unit.test_test_app
```

Expected: all existing and new tests pass.

## Later-story exclusions

There are no later stories in this feature; US-001 is the only story.

## Dependencies and limitations

Acceptance depends on the US-001 implementation being present. This guide describes checks; it is not evidence that the new behavior has been run or verified. The app accepts at most one task value per invocation. Uppercase mode affects display only; it does not add persistence or change task-input validation.

No new setup, external service, or configuration is required. Record actual commands, expected and observed output, exit statuses, and any deviation.
