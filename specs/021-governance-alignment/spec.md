# Feature Specification: Governance and Workflow Alignment

**Feature Branch**: none (worked on `main` checkout; no branch created)
**Created**: 2026-12-12
**Status**: Approved. The owner's "Approved" was relayed by the coordinating agent in answer to the recommended options D1–D4. The Factory Lead did not observe it directly.
**Input**: Owner brief "Software Factory — Constitution & Workflow Optimisation" and the Factory Lead governance alignment proposal (both investigation only), which this specification and the plan adopt.

## User Story 1 - Factory Lead owns story delivery with proportionate verification (Priority: P1)

Once the specification and plan are approved, the Factory Lead continues the active story until it is ready for owner acceptance or a valid stopping point applies. Verification is proportionate to risk, evidence that cannot be obtained is disclosed instead of chased, and formal QA and Code Review run once per coherent story. Every existing owner approval and security boundary stays in place.

**Independent Test**: Inspect the amended constitution, the shared policy, the Lead, handoff, QA and Engineer instructions, and run the wording guards. Each preserved gate must map to retained text.

### Acceptance Scenarios

1. **Given** an approved spec and plan, **When** a task, handoff or check completes and authorized work remains, **Then** the instructions require continuing, not stopping or asking to continue.
2. **Given** a consequential decision, II.5 action, material scope change, genuine blocker, or permission or runtime limit, **Then** the instructions still require stopping, and owner requests state the decision, reasons, options, recommendation and what is blocked.
3. **Given** evidence that cannot reasonably be obtained for low- or medium-risk work, **Then** it is reported as unverified, and the story may be presented as ready with disclosed limitations. A failing check still blocks.
4. **Given** corrections after QA or review, **Then** only affected checks and a focused re-review are repeated, and the repair limit agrees with constitution IV.5 (three cycles per failure category).
5. **Given** a Code Review assignment, **Then** the handoff includes the actual diff and current QA evidence.
6. Story-level owner acceptance, spec and plan approval, and II.5 and II.6 remain unchanged.

## Requirements

- **FR-001**: Amend the constitution exactly as approved (II.3, II.4, II.7, II.8, III.4, III.6, IV.2, IV.5, IV.7, VI.5, VII.2, VII.4, VIII.1, VIII.5, Development Workflow, Governance) at version 3.0.0. It stays a draft pending ratification.
- **FR-002**: Add continuation and proportionate-verification rules to the shared policy and fold in the re-review rule, then regenerate the provider copies.
- **FR-003**: Update the Factory Lead (Copilot and Claude, root and packaged) with stopping points, the decision-request format, readiness with limitations, one consolidated re-review rule, a repair limit aligned with IV.5, in-place records, and a narrowed pause for missing context.
- **FR-004**: Update the `factory-handoff` skill so a result is not a stopping point, the reviewer receives the diff and QA evidence, and the duplicate re-review sentence is removed.
- **FR-005**: Add one sentence each to the QA agent (inaccessible evidence) and the Engineer agent (continuous local checks; deliver a coherent story), in both providers, root and packaged.
- **FR-006**: Update the affected wording tests and add one guard for the continuation and readiness-with-limitations wording.

## Out of scope / deferred

Factory Retro improvement; simplification of the dual finding classification; the stale `docs/development/constitution-draft.md`. These are deferred by owner decision D4. There are no new agents, scripts, templates or gates, and no changes to upstream Spec Kit skills or templates. Commits, pushes and releases require separate authorization.

## Success Criteria

- **SC-001**: The full `unittest` suite passes, with no new failures.
- **SC-002**: Generated provider assets match their canonical source, and the root copies match the packaged copies in the changed paragraphs.
- **SC-003**: The static gate-preservation mapping finds no removed owner gate.
