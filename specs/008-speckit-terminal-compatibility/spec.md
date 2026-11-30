# Spec Kit Terminal Compatibility

## Approved scope

Restore safe execution of legitimate, installed Spec Kit specification, planning,
and task-generation commands. Keep role, approval, task-state, protected-file,
and terminal restrictions intact. Do not modify the sports application.

The observed blocked call was the `powershell` tool with
`command: "& '.\\.specify\\scripts\\powershell\\setup-plan.ps1' -Json"`.
The installed hook denied it as an unclassified terminal command.

Classify only necessary installed script variants. Require the expected script
inside the current project, fixed arguments, and an appropriate working
directory. Reject untrusted scripts, out-of-scope targets, unexpected arguments,
command chaining, injection, and dangerous or unclassified commands.

Add regression tests for the actual command shape and rejected alternatives,
run the relevant hook regression suite, and verify source/bundle parity. Exercise
the workflow in a disposable project, including specification, owner approval,
planning, and appropriately authorized task setup, while verifying unauthorized
writes and dangerous commands remain blocked. A hosted Copilot session or live
delegation test requires separate run-specific owner authorization.
