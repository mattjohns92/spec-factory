---
name: factory-ux-guidelines
description: Create, review, or amend the project's UX guidelines with the owner. Use when the owner asks, in any wording, for project-wide UX guidelines, conventions, or a change to them. Do not use for feature design or usability review, or on an agent's own initiative.
---

# UX Guidelines

Agree the project's lasting interface conventions with the owner. Factory Lead runs this skill and is the only writer. UX Designer inspects an existing app and may be asked to draft text; it edits nothing.

## Approval

- Guidelines live only in `.specify/memory/ux-guidelines.md`. Show drafts in the conversation. Before approval, write nothing to that path or anywhere else in the repository.
- Nothing is authoritative until the owner explicitly approves the text shown. Silence, or approval of something else, is not approval. Neither is a request for a change, including a repeat of one that was declined: show the exact text, even if it was shown before, and ask.
- If the text changes after approval, show it again. Filling in the dates is not such a change.
- If the owner declines, change nothing.
- Before writing, whether creating or amending, read the file again. If it appeared or changed since the text was shown, stop and show the owner.

Read the file first. If it does not exist, create guidelines. If it holds approved guidelines, never replace them with a new draft, even when asked to "create" guidelines; offer an amendment. If it has no approval date, or cannot be read as guidelines, stop and ask the owner what it is. Then do as the owner says: show its text, with any conflicts, for approval as 1.0.0, or draft new guidelines. Never replace it without approval.

A request only to review approved guidelines changes nothing. Report gaps, conflicts, and rules the app no longer follows, and offer amendments.

## Create

First read the constitution, specifications, README, and other existing documents. With the draft, show any conflict with them, or say there are none.

**New project**: derive a proposal from these documents. Ask the owner only what they cannot settle.

**Existing app**: inspect it before asking anything. Factory Lead starts it locally with test data and has UX Designer inspect it, rendered if UX Designer has browser tools (Factory Lead has none). Only if that is not possible, read the source instead and say so with the draft. Sort the patterns found, each with its location:

- **Keep**: works for users and is used consistently.
- **Inconsistent**: done in different ways. Propose one.
- **Harmful**: hides functions, loses work, or misleads users. It never becomes a rule.
- **Proposed**: a new convention that the evidence supports.
- **Insufficient evidence**: ask the owner, or leave it out.

Separate what was observed from what is inferred. Show this list with the draft.

## Amend

Before approval, show:

1. The exact text before and after, including the history line, and the new version.
2. The reason.
3. Conflicts with other rules and with the constitution, or that there are none.
4. The features affected.

After approval, change only the approved text, the version, the last amended date, and the history. Everything else stays exactly as it was, including line endings.

## Limits

- The constitution ranks above the guidelines. Take any conflict to the owner; never resolve or ignore it silently. Never write a rule that contradicts the constitution, and never edit the constitution here; the owner would have to amend it separately first.
- A material deviation in a feature needs owner approval and sets no precedent. Only an amendment changes a rule.
- Creating or amending guidelines changes no application code, tests, or feature documents and authorizes no redesign. List the resulting remediation as separate work for the owner to request.

## Versions

The first approved version is 1.0.0. Then, as for the constitution:

- **MAJOR**: a rule is removed or redefined incompatibly.
- **MINOR**: a rule is added or materially expanded.
- **PATCH**: wording only, with no change in meaning.

## Template

Write conventions, not requirements, tasks, or general design theory. Each rule must be testable and specific to this project: "Every list screen has a visible Add button above the list", not "Make actions clear". Leave out any section with nothing to say. Known exceptions are lasting ones that the owner approved, not deviations in single features.

```markdown
# UX Guidelines

**Version**: 1.0.0 | **Approved**: YYYY-MM-DD | **Last amended**: YYYY-MM-DD

The project constitution ranks above these guidelines.

## Users and Contexts
## Language and Terms
## Navigation and Discoverability
## Actions
Primary and destructive actions.
## Forms
## Editing and Saving
## Feedback and Errors
## Accessibility
## Viewport Sizes
## Known Exceptions

## Change History

- 1.0.0 (YYYY-MM-DD): First approved version.
```

**Approved** is the date of the first approval and does not change. **Last amended** starts as the same date. Add one history line for each amendment.
