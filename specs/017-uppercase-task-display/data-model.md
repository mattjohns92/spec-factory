# Data Model: Uppercase Task Display

This feature adds no persistent data, storage, or new domain entities. A task name remains transient input used by one app invocation.

## Displayed task

| Attribute | Meaning | Validation |
|---|---|---|
| Input value | Text supplied as one positional argument or entered at the existing prompt | Existing blank-input and EOF behavior remains unchanged |
| Uppercase mode | Whether the optional `--uppercase` flag was supplied | Affects display casing only |
| Display value | The task value shown to the user | Matches the input exactly without the flag; uses uppercase when the flag is present |
