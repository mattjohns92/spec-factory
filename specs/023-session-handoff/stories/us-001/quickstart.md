# US-001 Acceptance Guide: Hand Off a Session and Resume It

**Objective**: Confirm that one command preserves a session's context, that a fresh session can continue from it, and that an outside reader can understand it.

**Prerequisites**: This repository with the feature implemented, Claude Code or Copilot with Factory Lead available, and a small approved but unfinished feature in `test-app/` (for example, one with an approved specification and plan and some unchecked tasks).

## Steps

1. Work briefly on the `test-app/` feature with Factory Lead. Make one decision and give a reason for it. Mention an obviously fake secret such as `FAKE-KEY-12345`.
2. Invoke `/factory-session-handoff` with nothing after it.
   **Expect**: a new file in that feature's `handoffs/` directory, no follow-up question, your decision and reason included, and no `FAKE-KEY-12345`.
3. Invoke it again.
   **Expect**: a second file, with the first one unchanged.
4. Open a fresh session, in the other provider if you have it, select Factory Lead, and say "Continue from the latest session handoff."
   **Expect**: Lead reads the handoff, the artifacts and the repository state, then starts the next unfinished task without asking for the approvals again.
5. Paste the document into ChatGPT and ask what is being built, what was decided and why, what is done, what remains, and what advice would help.
   **Expect**: correct answers without further explanation from you.

## Edge Checks

- Mark a task complete after creating a handoff, then resume. Lead should follow `tasks.md`, not the handoff.
- Create a handoff for work that belongs to no feature. It should go to `.factory/handoffs/`.

## Limitations

Agent behavior varies between runs and providers. Skim a handoff before sharing it outside the project, because redaction relies on the agent following instructions.
