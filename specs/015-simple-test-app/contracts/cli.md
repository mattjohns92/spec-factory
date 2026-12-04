# Command-line Contract

The app supports staged input modes:

- With no positional arguments, preserve the existing prompt, exact task-name display, empty/whitespace error, and EOF error.
- In US2, accept exactly one positional task name, display it exactly without prompting, and apply the existing whitespace-only validation. Reject two or more arguments with a clear error and no task output.
- Only after US3, accept multiple positional task names and display one `Task:` line per argument in input order. If any argument is whitespace-only, reject the batch without partial task output.

No input is persisted between runs.
