# Feature Specification: Factory Retrospective Skill

**Feature Branch**: `016-factory-retro`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Owner-confirmed request for a manually invoked, reusable retrospective skill that analyzes available development-session evidence and produces a portable report for Software Factory improvement.

## User Scenarios & Testing

### User Story 1 - Review a completed development session (Priority: P1)

After completing work with Software Factory, an owner invokes `/factory-retro` without arguments. The skill reviews the current session and project evidence that is actually available to it, then creates a Markdown report. If the evidence is insufficient, it explains what it could not access and avoids inventing findings.

**Why this priority**: A reliable, low-friction retrospective is the core user outcome.

**Independent Test**: Invoke the skill in a session with known development activity and verify that the resulting report reflects observable activity. Repeat with insufficient session evidence and verify that the report describes the limitation rather than presenting unsupported findings.

**Acceptance Scenarios**:

1. **Given** a session with accessible development activity, **When** the owner invokes `/factory-retro` without arguments, **Then** the skill reviews the current session by default and creates a report without requiring setup or follow-up input.
2. **Given** specialist-agent activity is visible to the skill, **When** it reviews the session, **Then** it may use that activity as evidence and accurately identify what it observed.
3. **Given** session history, agent activity, telemetry, or other evidence is unavailable, **When** the skill creates the report, **Then** it identifies the unavailable evidence and does not imply it reviewed that evidence.
4. **Given** the available evidence is insufficient to support a meaningful finding, **When** the skill creates the report, **Then** it states the limitation and does not manufacture findings.
5. **Given** the review scope is one clearly identified feature with an existing feature folder, **When** the skill creates the report, **Then** it saves it there as `retrospective.md` or a non-conflicting numbered variant; for multiple features, unclear scope, or no existing feature folder, it saves a dated report under `docs/retrospectives/`.

### User Story 2 - Hand off an actionable retrospective across repositories (Priority: P1)

The owner gives the report to a Software Factory Lead in a different repository. The recipient can understand and investigate each finding without access to the original session or repository. The report informs possible improvement work but does not authorize implementation.

**Why this priority**: The report is useful only if it preserves enough evidence and context to survive the cross-repository handoff.

**Independent Test**: Review the report without access to its source session or repository. Confirm that each finding can be understood from included evidence and context, that unavailable supporting evidence is disclosed, and that observations, hypotheses, and recommendations are distinguishable.

**Acceptance Scenarios**:

1. **Given** an identifiable project or feature, **When** the report is produced, **Then** it identifies the source project and reviewed session or feature where that information is available.
2. **Given** a finding is included, **When** a separate Factory Lead reads it without source access, **Then** the finding includes its observed behavior, self-contained supporting evidence or an explicit evidence limitation, potential impact, suspected cause clearly labeled as a hypothesis, recommended investigation or possible improvement, priority, confidence, and a way to verify a future improvement.
3. **Given** supporting evidence is available only through a source-session or repository reference, **When** the report is produced, **Then** it includes sufficient evidence and context inline to explain the finding independently, or clearly states what could not be embedded and why; a reference alone is insufficient.
4. **Given** the retrospective observes practices that helped, **When** the report is produced, **Then** it identifies those practices as positive observations worth preserving.
5. **Given** a potential improvement is recommended, **When** the report is handed off, **Then** it makes clear that the report is evidence for Factory Lead evaluation and is not authorization to implement the recommendation.

### User Story 3 - Make the skill available in application repositories (Priority: P1)

An owner installs the Software Factory assets in an application repository and can invoke `/factory-retro` there using the existing skill mechanism. Running the retrospective leaves application code and Factory configuration unchanged, apart from creating the requested report.

**Why this priority**: The skill is intended to run in application repositories, not only in the Software Factory repository.

**Independent Test**: Install the Factory assets into a representative application repository, verify that the skill is available for manual invocation, invoke it, and confirm that the only resulting repository change is the newly created retrospective report.

**Acceptance Scenarios**:

1. **Given** an application repository supported by the existing installation mechanism, **When** the Software Factory assets are installed, **Then** the `factory-retro` skill is included and available for manual invocation.
2. **Given** the owner invokes the retrospective in an application repository, **When** it completes, **Then** it creates the report without changing application source code, existing specifications, instructions, permissions, policies, or workflow configuration.
3. **Given** a report with the chosen output name already exists, **When** the skill creates another report, **Then** it does not silently overwrite the existing report.

### Edge Cases

- The session or feature cannot be identified; the report must state that rather than guessing.
- The current conversation does not include earlier session messages or specialist-agent activity; the report must limit its claims to evidence actually exposed to the skill.
- Token usage, duration, cost, or other quantitative data is not available; the report must omit estimates and identify the limitation rather than infer values.
- A finding concerns an application-specific defect rather than Factory behavior; the report must classify it accordingly and avoid presenting it as a systemic Factory issue without evidence.
- The evidence supports an observation but not its cause; the report must keep the cause explicitly hypothetical or leave it unknown.
- Evidence is sensitive or cannot be safely embedded; the report must explain the evidence limitation without exposing secrets or relying on inaccessible references.
- There are no well-supported findings; the report may contain no findings while still documenting scope, evidence limitations, and any supported positive observations.
- Creating the report would overwrite an existing file; the skill must choose a non-conflicting output rather than replacing that file.

## Requirements

### Functional Requirements

- **FR-001**: The skill MUST be manually invocable as `/factory-retro` in application repositories where the existing Software Factory skill mechanism is available.
- **FR-002**: The normal invocation MUST require no arguments, additional prompt, or configuration.
- **FR-003**: Unless the owner has specified a different session through context, the skill MUST review the current development session by default.
- **FR-004**: The skill MUST use only session and project evidence actually available to it. It MUST NOT claim access to hidden session history, specialist activity, telemetry, or other sources it did not inspect.
- **FR-005**: The skill MUST consider available evidence relevant to Factory Lead coordination and decisions, specialist delegation and handoffs, instructions and context management, file exploration and repeated work, tool use and retries, specification and planning, implementation, testing, code review, approval gates, workflow bottlenecks, usage, duration, cost, and other observable development-quality concerns.
- **FR-006**: The skill MUST distinguish application-specific observations from potential systemic Software Factory issues and MUST NOT generalize an application-specific issue into a Factory-wide finding without supporting evidence.
- **FR-007**: Each reported finding MUST separately identify the observed behavior, supporting evidence or evidence limitation, potential impact, suspected cause when one can be reasonably proposed, recommended investigation or possible improvement, priority, confidence, and a suggested way to verify a future improvement.
- **FR-008**: The report MUST distinguish observations from hypotheses and recommendations. It MUST NOT present an unverified cause or proposed improvement as an established fact.
- **FR-009**: The skill MUST include measurable usage, duration, or cost information only when it is supported by available evidence. It MUST NOT invent or estimate missing values.
- **FR-010**: The skill MUST avoid recommending reduced execution time as an improvement when the recommendation would compromise software quality, reliability, or appropriate verification.
- **FR-011**: The report MUST be a standalone Markdown document that identifies the source project and reviewed session or feature where possible; describes review scope and evidence limitations; provides an executive summary, prioritized findings, positive observations, and handoff guidance; and can be understood without access to the source repository or session.
- **FR-012**: For each finding, the report MUST embed enough relevant evidence and context to explain it independently. Where evidence cannot be embedded, the report MUST state the limitation and MUST NOT rely on an inaccessible reference as its sole support.
- **FR-013**: The report MUST state that it is evidence for Factory Lead evaluation and does not authorize implementation of recommendations.
- **FR-014**: If the available evidence does not support a meaningful retrospective, the report MUST clearly explain what is unavailable or insufficient and MUST NOT invent findings.
- **FR-015**: The skill MUST operate read-only with respect to the application and Factory artifacts. The only permitted repository change is creation of the requested report; existing files MUST NOT be silently overwritten.
- **FR-016**: The skill MUST NOT automatically invoke itself, monitor development in the background, implement its recommendations, or modify its own instructions or other Factory configuration.
- **FR-017**: The skill MUST be included in the existing Software Factory skill distribution so an owner can make it available in supported application repositories without additional infrastructure.
- **FR-018**: The skill MUST place a report for one clearly identified feature in that feature's existing folder, using `retrospective.md` when available and a non-conflicting numbered variant if occupied. For a report covering multiple features, an unclear feature scope, or no existing feature folder, it MUST place a dated report under `docs/retrospectives/`. It MUST create no other repository files and MUST NOT overwrite existing reports.

### Key Entities

- **Retrospective report**: A standalone Markdown handoff describing the reviewed source and scope, evidence limitations, supported findings, positive observations, and Factory Lead next steps.
- **Finding**: An evidence-supported observation about development execution, with impact, confidence, priority, any labeled hypothesis, recommended investigation or possible improvement, and a verification suggestion.
- **Evidence item**: Session or project information actually available to and inspected by the skill; it may be summarized inline in the report, with source references only as supplementary verification context.

## Success Criteria

### Measurable Outcomes

- **SC-001**: An owner can invoke `/factory-retro` without arguments in a supported application repository and receive a Markdown retrospective report without additional setup.
- **SC-002**: A report reader without access to the original project or session can explain each reported finding using the evidence and context included in that report, or can identify the stated limitation when the evidence could not be included.
- **SC-003**: A reviewer can distinguish reported observations, suspected causes, and recommendations for every finding, and can identify the priority, confidence, and proposed verification method.
- **SC-004**: When session activity, agent activity, usage, duration, or cost is unavailable, the report explicitly avoids claiming or estimating that information.
- **SC-005**: After a retrospective run, repository changes are limited to the newly created Markdown report; no existing source, specification, Factory instruction, permission, policy, or workflow configuration is changed.
- **SC-006**: The report includes enough scope and evidence context for a Software Factory Lead in another repository to investigate its recommendations without direct access to the original session.
- **SC-007**: A reviewer can identify the report destination and base filename from its scope: one identified feature uses `retrospective.md` in its existing feature folder; multi-feature or unclear scope uses a dated filename under `docs/retrospectives/`; an existing report is never overwritten.

## Assumptions

- Owner-approved filename refinement: a single-feature report uses `retrospective.md` in its existing feature folder, with numbered variants on collision; dated filenames remain for the `docs/retrospectives/` fallback.
- The skill receives the current conversation context and may inspect project files that the runtime makes available; access to earlier session history, specialist-agent activity, and telemetry is not guaranteed.
- When source evidence is not available to the skill or cannot be embedded, transparent limitation reporting is preferable to a speculative conclusion.
- For one clearly identified feature, use its existing feature folder with `retrospective.md` or a numbered non-conflicting variant; for multiple features, unclear scope, or no existing feature folder, use a dated report under `docs/retrospectives/`. Creation must not silently overwrite an existing file.
- Retrospective recommendations are suggestions for Factory Lead investigation and the normal approval workflow, not authorization for changes.
- The implementation will reuse the existing Software Factory skill distribution mechanism and will not add monitoring, analytics infrastructure, cross-repository communication, a permanent specialist, or new runtime dependencies.
- Suitable concepts from Matt Pocock's Retro skill include manual invocation, defaulting to the current session, checking existing guardrails before proposing new ones, and reviewing navigation, tool economy, and information access. These concepts are adapted to the Software Factory multi-agent model and the required portable evidence standard.
