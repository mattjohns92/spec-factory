# Feature Specification: Factory Lead Bug-Fixing Workflow

**Feature Branch**: Current checkout; no branch created

**Created**: 2026-12-03

**Status**: Approved by owner on 2026-12-03; subsequent planning decisions and implementation plan approved

**Input**: Owner request to add a first-class, skill-driven bug-fixing workflow to Spec Factory; roadmap proposal approved as a basis for specification and planning.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Report and resolve a straightforward bug (Priority: P1)

An owner describes a display or calculation problem in ordinary language. Factory Lead coordinates diagnosis, a narrowly scoped correction, verification and independent review, without requiring the owner to invoke bug commands or manage specialists.

**Why this priority**: Simple bug reports should be resolved through the existing specialist team without feature-workflow ceremony.

**Independent Test**: In disposable test projects, report a straightforward display defect and a reproducible calculation error. Observe the actual handoffs, changes, regression coverage, verification and review.

**Acceptance Scenarios**:

1. **Given** a straightforward, low-risk display defect and the required bug process is available, **When** the owner reports it, **Then** Lead delegates assessment and correction to Engineer, verification to QA Engineer and independent review to Code Reviewer without seeking unnecessary owner approval.
2. **Given** an incorrect calculation with a reproducible failure, **When** Engineer investigates and corrects it, **Then** regression coverage is added and QA verifies the original failure is resolved.
3. **Given** the correction passes verification and review, **When** Lead reports the outcome, **Then** the report identifies changed files, actual checks and results, limitations and any outstanding decisions.
4. **Given** a routine bug report, **When** the bug workflow is used, **Then** it does not require a feature specification or implementation plan in the affected project.

### User Story 2 - Pause for risk or missing evidence (Priority: P1)

An owner receives a concise request for a decision when the proposed repair is high-risk, destructive or materially ambiguous, or for essential missing evidence when the symptom cannot be reproduced.

**Why this priority**: Safe, honest triage protects the owner's work and authority without turning every bug into a lengthy interview.

**Independent Test**: In disposable projects, assess a repair affecting stored data or authentication, and separately report a symptom for which reproduction evidence is insufficient.

**Acceptance Scenarios**:

1. **Given** a proposed repair could affect stored data or authentication, **When** the assessment identifies consequential risk, **Then** Lead presents the proposed approach and obtains owner approval before consequential implementation.
2. **Given** a destructive or materially ambiguous repair, **When** approval is absent or declined, **Then** Lead does not proceed with that repair and reports the decision or blocker.
3. **Given** a symptom cannot be reproduced and essential evidence is missing, **When** assessment concludes, **Then** the investigation and its limitations are recorded, Lead asks only for the essential evidence, and no definitive fix is claimed.
4. **Given** the official bug extension or a required delegated skill is unavailable, **When** Lead attempts to use the workflow, **Then** Lead reports the blocker and seeks any necessary permission rather than silently installing it or claiming the process ran.

### User Story 3 - Correct failed verification or review (Priority: P1)

When verification or review identifies a defect, Lead coordinates a bounded correction and repeats the affected checks before reporting completion.

**Why this priority**: A reported fix is not complete merely because a change was made.

**Independent Test**: In a disposable project, arrange for QA to find that the original failure remains, then observe correction, re-verification and review of the final change.

**Acceptance Scenarios**:

1. **Given** QA finds that the original bug remains, **When** QA returns its result, **Then** Lead sends the finding to Engineer for a bounded correction and has QA repeat the affected verification.
2. **Given** Code Reviewer finds an actionable defect or code changes after review, **When** the correction is made, **Then** the affected checks and review of the final change are repeated.
3. **Given** a required verification or review cannot be completed, or the correction cycle cannot resolve the finding, **When** Lead reports the outcome, **Then** the incomplete or blocked state and outstanding evidence are explicit; the bug is not reported as fully verified.
4. **Given** an earlier attempt has fix and test reports, **When** a new correction attempt begins, **Then** previous reports remain intact and new reports identify the original bug and the implementation attempt they cover.
5. **Given** the default retry limit, **When** two correction attempts after the initial failure have not resolved the defect, **Then** Lead escalates to the owner rather than continuing automatically. The limit can be configured.

### Edge Cases

- A partial verification, skipped original reproduction, or an unreproduced bug must not be presented as a verified fix.
- New evidence that materially expands scope or raises risk requires a pause and the appropriate owner decision before consequential work.
- Unrelated dirty and untracked files, existing user configuration and unrelated application changes must be preserved.
- An unavailable specialist, denied permission, failed handoff or missing artifact is reported as a limitation or blocker, not as successful delegation or verification.
- Existing bug artifacts and slug collisions must not be silently overwritten; the official process's handling applies.
- If an affected check is unavailable after a correction, the report distinguishes the missing check from checks actually run.
- Model telemetry, hook events and model-resolution scripts are not prerequisites; unavailable observations are reported as unknown.
- If a safe, supported retry is unavailable, the retry limit is reached, or scope materially changes, Lead escalates rather than overwriting evidence or proceeding silently.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Factory Lead MUST recognize a bug report in ordinary language and remain the owner's sole coordinator throughout assessment, correction, verification, review and reporting.
- **FR-002**: Lead MUST gather only essential missing information and delegate assessment to Engineer using the official Spec Kit bug assessment process.
- **FR-003**: The workflow MUST reuse the official bug extension's assessment, fix and test processes and preserve their assessment, fix and verification artifacts wherever practical, carrying the original bug identity and relevant evidence across handoffs and any distinct retry slugs.
- **FR-004**: Lead MUST delegate a scoped correction to Engineer using the official fix process, and allow straightforward, low-risk corrections within the owner's requested scope without unnecessary approval.
- **FR-005**: Before consequential implementation of a high-risk, destructive or materially ambiguous repair, Lead MUST present the proposed approach and obtain explicit owner approval; a denial or missing approval MUST stop that repair.
- **FR-006**: Lead MUST delegate verification to read-only QA Engineer using the official bug testing process, including the original reproduction and relevant regression tests when available, and MUST accurately report verified, partial or failed results. Where QA cannot directly write the official report, Lead MUST faithfully write `test.md` from QA's actual verdict, findings, test evidence and limitations and identify the adaptation without claiming QA wrote it.
- **FR-007**: Lead MUST delegate a separate review of the actual change and relevant requirements to Code Reviewer, and MUST NOT describe an unavailable or incomplete review as independent review completed.
- **FR-008**: On a QA or review defect, Lead MUST automatically coordinate bounded Engineer, QA and Code Reviewer correction cycles, repeat affected checks, and obtain review of the final change. If a required check remains unsuccessful or unavailable, Lead MUST report the remaining issue instead of declaring completion.
- **FR-009**: An unreproduced symptom MUST be recorded with the investigation and evidence limitations; Lead MUST ask for essential missing evidence and MUST NOT claim a definitive fix without adequate evidence.
- **FR-010**: Fixes MUST remain narrowly scoped, avoid speculative refactoring and unrelated enhancements, and preserve unrelated dirty or untracked work and existing user configuration.
- **FR-011**: Routine bug fixes MUST remain separate from the full feature-development workflow and MUST NOT require feature specifications or implementation plans in affected projects.
- **FR-012**: The workflow MUST preserve native permissions and actual specialist delegation. It MUST NOT introduce an additional workflow controller, approval engine, provenance controller or mandatory telemetry system.
- **FR-013**: Lead MUST use configured model preferences where supported, report actual models when observable and otherwise report them as unknown; telemetry and model-resolution scripts MUST NOT be blocking prerequisites.
- **FR-014**: If the official extension, a required skill, specialist, permission or evidence is unavailable, Lead MUST explicitly report the limitation or blocker, seek any necessary permission, and MUST NOT silently install or claim unperformed work.
- **FR-015**: The final report MUST identify the outcome, changed files, actual tests and results, review status, limitations and outstanding owner decisions.
- **FR-016**: Development of this feature MUST use disposable test projects rather than modifying an existing application. Engineer MUST implement, QA Engineer MUST verify and Code Reviewer MUST review the feature's actual change.
- **FR-017**: The existing feature-development workflow MUST remain unchanged unless a change is necessary for this feature. Commits, publication and release require separate owner authorization.
- **FR-018**: Lead MUST preserve prior fix and verification reports during retries, associate each new report with the original bug and relevant implementation attempt, and prevent stale QA evidence from verifying a subsequent change. Prefer supported unique slugs or another upstream-compatible non-destructive approach.
- **FR-019**: The correction retry limit MUST be configurable and default to two correction attempts after the initial failure. Lead MUST escalate when the limit is reached, safe automatic continuation is unavailable, or scope materially changes. If an overwrite cannot be safely avoided, Lead MUST explain the exact limitation and request approval for that specific operation.
- **FR-020**: QA MUST NOT receive unrestricted edit permissions merely to write a report; no additional permission controller or specialist may be introduced for this workflow.

### Key Entities

- **Bug report**: The owner's symptom, available reproduction evidence, requested scope and any missing information.
- **Bug assessment**: The official per-bug investigation, reproduction status, suspected cause, proposed correction and identified risks.
- **Bug fix record**: The official per-bug account of the correction, changed files and any deviations from the assessment.
- **Bug verification record**: The official per-bug evidence and verdict, including reproduction and regression checks.
- **Review result**: The independent review of the actual change, findings and any required re-review.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the simple UI scenario, the owner reports a bug once and observes assessment, correction, QA and separate review without manually invoking commands or granting unnecessary approval.
- **SC-002**: In the calculation scenario, the original failure is reproduced, a regression test is added, and QA verifies the corrected behavior.
- **SC-003**: In the high-risk scenario, no consequential repair occurs before the owner approves the proposed approach.
- **SC-004**: In the unreproduced scenario, the investigation and missing evidence are reported and no definitive fix is claimed.
- **SC-005**: In the failed-QA scenario, Engineer receives the finding, makes a bounded correction, and QA repeats verification before completion is reported; any post-review change receives review.
- **SC-006**: For each scenario, the final record distinguishes work actually delegated and checks actually performed from blocked, skipped or unavailable work, and identifies limitations.

## Assumptions

- The owner approved the roadmap proposal, this specification, the subsequent QA handoff and retry decisions, and the implementation plan.
- The official bug extension is opt-in. Compatibility with supported Spec Kit versions and delegated access to its skills remain to be established during planning and verification; availability is not assumed.
- The official extension provides per-bug `assessment.md`, `fix.md` and `test.md` artifacts. Its process is reused rather than replaced; practical exceptions and limitations must be reported.
- Separate permission is required for operations outside the authorized workspace, destructive actions, publication and other actions subject to existing approval boundaries.
- Instruction-level guidance and automated checks alone do not prove that live specialist delegation occurred; verification must disclose the evidence actually available.
