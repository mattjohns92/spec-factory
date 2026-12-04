# Research: Incremental Story Delivery and Acceptance

**Feature**: [spec.md](spec.md)
**Date**: 2026-12-04

This research uses the owner-approved specification, current repository evidence, and Architect's bounded read-only assessment. No external dependency or new technology is proposed.

## Decisions

### 1. Extend existing instructions rather than add an orchestration layer

**Decision**: Implement the workflow primarily in the existing Factory Lead and specialist profiles, reusing `factory-handoff` only where a common instruction is needed.

**Rationale**: The repository already has distinct Factory Lead, Architect, Engineer, QA Engineer, and Code Reviewer profiles and a shared handoff skill. The Lead profile has native delegation tools. This matches the requirement to preserve simplified orchestration and avoids a second source of task or approval state.

**Alternatives considered**:

- Add a controller, policy framework, or workflow engine — rejected by the approved scope and unnecessary for instruction-led coordination.
- Add a new specialist or generic artifact manager — no demonstrated need; rejected for complexity.
- Change upstream Spec Kit commands or templates — no evidence these changes are necessary; preserve the upstream workflow.

### 2. Keep the packaged profiles synchronized with their sources

**Decision**: Any changed managed agent profile or skill must be mirrored under `src/specfactory/assets/.github/`. Extend focused profile and packaged-content tests as needed; retain the existing installer, refresh, readiness, and distribution behavior.

**Rationale**: The package explicitly contains the managed agent profiles and shared skills. Architect's inspection found the bundle and managed-file inventories already cover these paths, so content-only edits do not by themselves require inventory or installer changes.

**Alternatives considered**:

- Change only the repository's source agent profiles — rejected because installed projects would receive stale packaged instructions.
- Modify installer, refresh, readiness, or package inventories preemptively — rejected absent a content-set change.

### 3. Store initial issue records at project level, not under a feature

**Decision**: Reuse an existing suitable project-level registry or record applicable findings in the affected repository's `docs/known-issues.md`. Use the owner-specified fields and initial `Open` status. Story-specific QA, review, and summary artifacts refer to issue identifiers only.

**Rationale**: This preserves one project-wide record, identifies the repository in a multi-repository workspace, and avoids duplicate records in feature directories. The owner amendment explicitly limits Feature 012 to initial recording.

**Alternatives considered**:

- Create `specs/<feature>/known-issues.md` — rejected by the owner.
- Add cross-feature discovery, duplicate detection, lifecycle transitions, Bug Fixing integration, or resolved-history reporting — explicitly out of scope and reserved for the tentative Feature 013 roadmap item.

### 4. Verify US-005 in two stages without changing its story boundary

**Decision**: Verify known-issue recording independently; perform root-guide and cross-story final integration only after applicable stories are complete. Report the two results separately and keep US-005 intact.

**Rationale**: Registry recording can be exercised independently, but final integration depends on completed story deliveries. The approved specification already places final integration after applicable stories, so sequencing verification does not require splitting or reordering the story.

**Alternatives considered**:

- Treat a successful registry check as proof of final integration — rejected because it cannot verify cross-story interactions.
- Split or reorder US-005 — unnecessary on current evidence and would change approved story boundaries.

### 5. Treat live native delegation as a required, conditional verification gate

**Decision**: Test actual Factory Lead-to-Engineer delegation in an authorized, authenticated VS Code Copilot Chat session opened at the root of a disposable Spec Kit project. Observe the actual dispatch, bounded assignment, returned result, and resulting diff. Do not count mocks or role-play.

**Rationale**: Repository evidence establishes intended support but not live runtime availability. The README documents interactive VS Code Copilot use; the Factory Lead profile declares delegation tools. Historical evidence does not establish custom Engineer discovery or successful implementation delegation, and readiness does not verify authentication or live dispatch.

**Alternatives considered**:

- Treat static profile declarations, mocked calls, picker visibility, or same-session role play as proof — rejected because the owner explicitly requires actual native delegation.
- Use a new CLI/headless runner or bypass unavailable permissions — excluded; if the authorized runtime cannot provide evidence, report a blocker.

## Repository Evidence

- The current source roles are under `.github/agents/`; the relevant roles are Factory Lead, Engineer, QA Engineer, and Code Reviewer. Their packaged managed copies are under `src/specfactory/assets/.github/agents/`.
- Shared handoff guidance is available at `.github/skills/factory-handoff/SKILL.md` and is also packaged.
- `pyproject.toml` declares Python `>=3.11`, no runtime dependencies, and explicit wheel and source-distribution allowlists containing the managed agent profiles and skills.
- Existing regression surfaces include `tests/unit/test_agent_profiles.py`, `test_installer.py`, `test_readiness_check.py`, `test_refresh.py`, `test_public_package.py`, plus `tests/integration/test_install_workflow.py`, `test_refresh_workflow.py`, and `test_public_distribution.py`.
- The existing product guidance documents interactive VS Code Copilot use. It does not establish that custom specialist discovery, authentication, runtime dispatch, or effective sandbox enforcement is available in every environment.

## Remaining Verification Limits

Live custom-agent dispatch and model availability remain runtime-dependent and were not exercised during planning. The authorized interactive acceptance test must be attempted after implementation. If unavailable, record the exact limitation; do not report the native-delegation requirement as verified.
