# Data Model: Numbered Task Display

This feature adds no persistent data or new domain entity. It changes only how the existing task value is displayed for one CLI invocation.

## Task display

- **Input**: One task name supplied positionally or read through the existing prompt.
- **Validation**: Empty and whitespace-only task names remain invalid; multiple task-name arguments remain unsupported.
- **Number**: A derived, 1-based display position. Because only one task is accepted per invocation, its value is `1`.
- **Formatting**:
  - No flags: `Task: <task>`
  - `--numbered`: `1. Task: <task>`
  - `--uppercase`: `Task: <uppercase task>`
  - Both flags: `1. Task: <uppercase task>`
- **Persistence**: None. Input is not retained between app runs.
