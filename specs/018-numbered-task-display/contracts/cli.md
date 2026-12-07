# CLI Contract: Numbered Task Display

## Invocation

```text
python test-app\app.py [--numbered] [--uppercase] [task-name]
```

The options may appear in either order relative to each other and the optional task name.

## Input behavior

- With one positional task name, the app validates and displays that name without prompting.
- Without a positional task name, the app keeps the existing prompt behavior; formatting flags do not disable the prompt.
- Empty or whitespace-only task input remains an error.
- More than one task-name argument remains an error and does not display partial task output.
- End-of-input at the prompt remains an error.

## Output behavior

For a valid task:

| Options | Displayed task line |
|---|---|
| None | `Task: <task>` |
| `--numbered` | `1. Task: <task>` |
| `--uppercase` | `Task: <uppercase task>` |
| Both | `1. Task: <uppercase task>` |

Each displayed line ends with the platform's normal newline. When prompted, the existing `Enter a task: ` prompt remains. Successful invocations return exit status 0; existing invalid-input invocations remain nonzero and do not display a task.
