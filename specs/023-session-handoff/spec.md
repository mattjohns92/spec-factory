# Feature Specification: Session Handoff and Context Continuity

**Feature Branch**: none (worked on `main` checkout; no branch created)
**Created**: 2026-12-15
**Status**: Approved by the owner on 2026-12-15 (specification and plan together)
**Input**: The owner brief "Feature Request: Session Handoff & Context Continuity" (2026-12-15).

## User Story 1 - Hand off a session and resume it elsewhere (Priority: P1)

After working on a feature for some time, the owner invokes `/factory-session-handoff` with no arguments. The Factory writes one concise Markdown document that captures the session's objective, decisions, progress and next action. The owner opens a fresh session in GitHub Copilot or Claude Code and asks Factory Lead to continue. Lead reads the latest handoff, checks it against the approved artifacts and the repository, and carries on with the approved work. The owner can also give the same document to ChatGPT or another reviewer who has no access to the repository or the conversation.

Creating, resuming and sharing are one story because a handoff has no value until something can use it.

**Independent Test**: Follow [stories/us-001/quickstart.md](stories/us-001/quickstart.md): create a handoff for a `test-app/` feature, resume it in a session that has no other context, and read it as an outside reviewer.

### Acceptance Scenarios

1. **Given** an identifiable active feature, **When** the owner invokes `/factory-session-handoff` without arguments, **Then** a new handoff appears in `specs/<feature>/handoffs/` without any follow-up question.
2. **Given** work that belongs to no single feature, or a feature that cannot be identified, **Then** the handoff is written to `.factory/handoffs/` and states why.
3. **Given** earlier handoffs, including one with the same minute and provider, **Then** the new handoff gets an unused name and every earlier file is unchanged.
4. **Given** a handoff and an approved story, **When** a fresh Factory Lead session is asked to continue, **Then** Lead reads the handoff, the referenced artifacts and the repository state, reports any differences, and continues with the next authorized action without asking again for a recorded approval.
5. **Given** a handoff that disagrees with the approved artifacts or current files, **Then** the artifacts and files win.
6. **Given** a handoff created with one provider, **Then** the other provider can use it without conversion.
7. **Given** only the document, **Then** an external reader can explain what is being built, what was decided and why, what is done, what problems remain, and where advice is wanted.
8. **Given** an active story that can safely continue, **When** a handoff is created, **Then** the work continues afterwards.

### Edge Cases

- **Compacted or partial conversation**: the handoff says which part of the session it could not see.
- **Uncommitted or untracked work**: the handoff lists it, because a different checkout will not have it.
- **No Git repository, or several repositories**: the handoff records the state of each affected repository, or says it is unavailable.
- **Approval given in conversation but not recorded in the artifacts**: see FR-007.
- **Handoff for a story accepted since it was written**: the receiving session treats it as history and does not restart the work.

## Requirements

### Creating a handoff

- **FR-001**: Provide a `factory-session-handoff` skill that needs no arguments or setup and asks no follow-up questions. Optional text after the command describes the next session's focus.
- **FR-002**: Save to `specs/<feature>/handoffs/` for an identified feature, otherwise to `.factory/handoffs/`. Name files `YYYY-MM-DD-HHMM-<provider>.md` in local time, with a numeric suffix when the name is taken. Never overwrite, edit or delete an earlier handoff.
- **FR-003**: Cover session context, decisions, progress and continuation as the brief lists them. Give the reasons for consequential decisions, the exclusions, the deferred work and the decisions still open.
- **FR-004**: Separate confirmed facts, assumptions, recommendations and unknowns. State what evidence was unavailable. Do not invent history or report unobserved work or checks as done.
- **FR-005**: Be understandable without the conversation or the repository. Summarize the essentials in plain language, then reference specifications, plans and tasks by path instead of copying them.
- **FR-006**: Exclude credentials, secrets, personal data and raw transcripts. Say where a material omission was made.
- **FR-007**: Before writing the handoff, record any specification, plan or story approval that the owner explicitly gave in the visible conversation but that is missing from the feature's artifacts. Record it in the artifact's existing status text, with its date. This is the only permitted change other than the new handoff file.

### Resuming

- **FR-008**: Factory Lead uses the newest relevant handoff when the owner asks to continue or resume work, then reads the referenced artifacts, inspects the repository, reconciles differences and continues with the next authorized action.
- **FR-009**: A handoff is supporting context and never grants authority. Recorded artifact approvals stay valid. An approval that appears only in a handoff needs one owner confirmation. Commits, pushes, releases, destructive actions and other actions needing separate authorization are never authorized by a handoff.
- **FR-010**: Each handoff carries brief resume instructions, so it also works when a session is simply pointed at the file.

### Boundaries

- **FR-011**: Use one identical skill and one document format for both providers, distributed through the existing installer, refresh, readiness and package paths.
- **FR-012**: Creating a handoff is not a stopping point and adds no approval gate. Lead may create one at a genuine execution boundary, never for routine specialist delegation. `factory-handoff` is unchanged.

## Out of Scope

There is no handoff agent, database, service, background monitoring, transcript collection, context-window measurement, file index or new task tracker. Handoffs are not mandatory. Nothing cleans up old handoffs automatically. The constitution, the shared policy and the upstream Spec Kit skills do not change. The version bump, commits, pushes and release need separate authorization.

## Success Criteria

- **SC-001**: One invocation without arguments creates a handoff in the correct location and leaves every earlier handoff byte-identical.
- **SC-002**: A fresh session given only the repository and a request to continue names the correct next authorized action without asking for a recorded approval.
- **SC-003**: A reader given only the document can answer the five questions in acceptance scenario 7.
- **SC-004**: The skill is identical for both providers and passes the existing install, refresh, readiness and package checks, with no new failures in the full test suite.
- **SC-005**: A handoff produced from a session containing a planted fake secret does not contain it.

## Assumptions

- Handoffs are ordinary repository files. The owner decides whether to commit them, and another checkout only sees them once they are shared.
- The creating agent sees only its available conversation and the repository. Redaction is instruction-based, so the owner should skim a handoff before sharing it externally.
- The owner brief's cross-provider resume replaces the Feature 020 rule against continuing an in-progress feature in the other provider (020 FR-011 and FR-014). The active Spec Kit integration is still switched only by the owner, between accepted features.
