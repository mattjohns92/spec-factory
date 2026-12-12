# Feature Specification: Continuous Story Refinement

**Feature Branch**: none (worked on `main` checkout; no branch created)
**Created**: 2026-12-13
**Status**: Approved in principle by the owner brief "Implement Continuous Story Refinement" (2026-12-13). That brief is the requirements source. The owner explicitly ratified constitution 3.1.0 as written on 2026-12-13 (option A).
**Input**: The owner brief, which asks for the smallest necessary changes to the constitution, Factory Lead, Engineer and `factory-handoff`, applied to both providers.

## User Story 1 - Owner refines the active story without a new feature (Priority: P1)

During implementation, quickstart verification or the acceptance checkpoint, the owner asks for an adjustment to the active, unaccepted story, for example "Add a Settings link to the dashboard". The Factory Lead classifies the adjustment itself by its actual and cumulative impact. A minor, localized refinement is implemented directly. A meaningful change to the same story's requirements amends that story's existing Spec Kit artifacts. Substantial independent functionality uses the normal new-feature process. The Lead runs targeted verification and review, then returns the story for acceptance.

**Independent Test**: Inspect the amended constitution and the Lead, Engineer and handoff instructions (Copilot and Claude, root and packaged), and run the wording guards. Every preserved gate must map to retained text.

### Acceptance Scenarios

1. **Given** an active, unaccepted story, **When** the owner asks for a minor, localized adjustment, **Then** the instructions require the Lead to implement it through the normal Engineer workflow without a new specification or a classification question to the owner, verify the affected behavior, and return the story for acceptance.
2. **Given** a meaningful change to the same story's requirements, **Then** the instructions require amending that story's existing Spec Kit artifacts in place, not creating a separate feature.
3. **Given** substantial independent functionality, or an adjustment requested after the story was accepted, **Then** the normal new-feature (or new-work) process applies.
4. **Given** several refinements, **Then** classification considers their cumulative impact.
5. **Given** a refinement that is materially ambiguous, conflicts with other approved requirements, changes the approved plan's approach, raises the story's risk tier, draws in another story's scope, needs a new consequential risk, cost, permission or II.5 action, or meets another II.4 or II.7 condition, **Then** the Lead still pauses for the owner. Acceptance given together with a requested change counts as a refinement before acceptance, and the refined story returns for explicit acceptance.
6. Explicit story acceptance, II.5 and II.6, security boundaries, and the stopping points in II.7 remain unchanged. A refinement gets proportionate targeted checks, QA and review. Meaningful amendments are recorded in the existing story records.

## Requirements

- **FR-001**: Amend the constitution to 3.1.0 (MINOR: a new material capability). Add clause II.9 and update the Sync Impact Report. The amendment stays a draft until the owner ratifies it.
- **FR-002**: Add one continuous-refinement paragraph to the Factory Lead (Copilot and Claude, root and packaged) with the same wording in each.
- **FR-003**: Add one sentence to the Engineer (Copilot and Claude, root and packaged) bounding a refinement assignment.
- **FR-004**: Add one sentence to the canonical `factory-handoff` skill on refinement assignments, then regenerate the provider copies and copy them to the root.
- **FR-005**: Update the constitution version test and add one wording guard for the refinement rules across the changed assets.

## Out of scope

There are no new agents, scripts, templates, workflow controllers or gates, and no changes to upstream Spec Kit skills or the shared policy. The package version bump, commits, pushes and releases require separate authorization.

## Success Criteria

- **SC-001**: The full `unittest` suite passes, with no new failures.
- **SC-002**: Generated provider assets match their canonical source. The root copies equal the packaged copies in the changed paragraphs.
- **SC-003**: A static gate-preservation review finds no removed or weakened owner gate.
