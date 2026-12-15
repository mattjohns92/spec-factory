---
name: factory-session-handoff
description: Write a portable Markdown handoff so another session, provider, or outside reader can pick up the current work. Use only when the owner asks for a session handoff or a genuine execution boundary is ending the session. Do not use for routine specialist delegation.
---

# Session Handoff

Write one new handoff document from the visible conversation and the repository. No arguments or setup are needed; do not ask follow-up questions. Treat any text after the command as the next session's focus: emphasize it, but still cover everything below.

## 1. Choose the file

1. Use the feature evident in the conversation; otherwise the one in `.specify/feature.json`, which may be stale. If they conflict, follow the conversation and say so in the document.
2. Save to `specs/<feature>/handoffs/`. If the work belongs to no single feature, or none can be identified, save to `.factory/handoffs/` and state why.
3. Name it `YYYY-MM-DD-HHMM-<provider>.md`. Read the local time and UTC offset from the system clock; do not guess. The provider is the runtime you are in: `copilot`, `claude`, or otherwise `unknown`.
4. Verify that the name is unused. If it is taken, append `-2`, then `-3`, and so on. Never overwrite, edit, or delete an earlier handoff.

## 2. Record missing approvals

If the owner explicitly approved a specification, plan, or story in this visible conversation and its artifact does not show it, first update that artifact's existing status text to show the approval and its date. Replace a phrase that is now wrong, such as "awaiting owner approval", and leave other text alone. A go-ahead to start a story belongs in the plan's status text; acceptance of a finished story belongs where the project already records story acceptance. Never infer approval from silence, progress, a summary, or an earlier handoff. Record only an unconditional approval that still applies to the artifact as it now stands; approval given together with a requested change, later withdrawn, or followed by a material change to the artifact does not count. If there is no status text to update, or you are unsure, leave the artifact alone and list the approval in the handoff as unrecorded and needing one owner confirmation.

This is the only permitted edit besides the new handoff file.

## 3. Gather the facts

Read the feature's artifacts and inspect the actual repository state. Record the branch, commit, and uncommitted and untracked files, noting that another checkout will not have them. In a multi-repository workspace, do this for each affected repository. Say when Git state is unavailable.

## 4. Write the document

```markdown
# Session Handoff: <project> - <feature or topic>

> Written <local date and time, UTC offset> by <provider>. True when written; check before relying on it.
> To resume: read this, then the referenced artifacts, then the repository state. Where they differ,
> the artifacts and files win. This document grants no approval. Continue with the next authorized action.

## Summary
What is being built, for whom, the intended outcome, and where things stand.

## Session context
Project, feature, story, branch and commit, uncommitted work, and what was not visible.

## Decisions
Confirmed decisions and approvals (with where each is recorded), reasons, exclusions, and deferrals.

## Progress
Completed work, current state, outstanding work, checks run with results, defects, and blockers.

## Open questions
Owner decisions needed, assumptions, unknowns, and advice that would help.

## Continuation
The next action, artifacts, key files, useful skills, precautions, and anything that still needs separate authorization.
```

- Write for a reader with neither the conversation nor the repository. Explain the essentials in plain language, including a summary of the current story's acceptance criteria, then reference artifacts by path instead of copying them. Briefly explain workflow terms on first use, such as what a story is or what a task ID refers to.
- Keep confirmed facts distinct from items labeled assumption, recommendation, or unknown. Do not invent history or report work or checks you have no evidence for.
- If no reason was given for a decision, write that. Mark owner decisions that no artifact records as recorded only in this handoff.
- Distinguish checks observed in the session from any you rerun while writing. Rerunning is optional.
- If the conversation was compacted or only partly visible, say which part you could not see.
- Leave out credentials, secrets, personal data, and raw transcripts. Where an omission matters, say what kind of information was removed without repeating it.
- Be concise. Write "None" or "Unknown" in an empty section instead of padding it.

## 5. Continue

Tell the owner the file path and any approval you recorded. If the session is ending or the owner asked to stop, stop there. Otherwise, continue authorized work that can safely continue. A handoff is not a stopping point by itself.
