# Feature Specification: Factory Execution Analytics and Test Efficiency

**Feature Branch**: none (worked on `main` checkout; no branch created)
**Created**: 2026-12-18
**Status**: Approved by the owner on 2026-12-18 (specification and plan together, including the four decisions below)
**Input**: The owner brief "Feature Request - Factory Execution Analytics & Test Efficiency" (2026-12-18). It takes priority over User-Focused QuickStarts and Unified Installation.

**Governing principle**: Measure before changing. Analytics is observational only. Quality and completeness come before speed, and an unmeasured value is reported as unknown and never estimated.

## Owner Decisions (2026-12-18)

1. Event source: Lead-recorded events and the check runner first (US-001), then provider hooks (US-002) after a live capability check.
2. Commit `execution-events.jsonl` and `execution-report.md` with the story.
3. Include the Claude Lead story-record parity paragraph in US-001. The risk-tier, repair-limit and QA-timing policy summary becomes a roadmap recommendation, not part of this feature.
4. Engineer and QA are instructed to run verification commands through the check runner.

## User Story 1 - Automatic execution report for every story (Priority: P1)

In an application repository with Software Factory installed, the owner works with Factory Lead as usual. When the story reaches readiness, Lead presents an `execution-report.md` without being asked. The report shows how long the story took, which specialists worked and for how long, how many Engineering, QA and Code Review passes there were and why work was repeated, and how much time went on automated checks, including repeated runs on unchanged code.

**Why first**: It answers the owner's questions for the next real story on either provider. It needs no provider hooks.

**Independent Test**: Install the built package into a disposable copy of `test-app/`, run one small story through Lead in Claude Code, and inspect the report against the recorded events.

### Acceptance Scenarios

1. **Given** an installed application repository, **When** Lead starts a story, dispatches specialists and reaches readiness, **Then** `specs/<feature>/stories/<us-nnn>/execution-report.md` exists, the owner did not request it, and every duration in it comes from recorded timestamps.
2. **Given** Engineer and QA run tests through the Factory's check runner, **Then** each run records its command class, start time, duration, exit status, any recognised pass, fail and skip counts, and whether the working tree changed since the previous equivalent run.
3. **Given** an equivalent expensive check run twice on an unchanged tree, **Then** the report lists it as a candidate for investigation and does not call it waste.
4. **Given** a remediation cycle, **Then** the report states its recorded reason from the classification list and separates confirmed observations from suspected causes.
5. **Given** concurrent QA and Code Review, **Then** cumulative specialist time is reported separately from wall-clock time, and unexplained time is labelled unmeasured, not wasted.
6. **Given** the event recorder or report generator fails, **Then** delivery continues and Lead discloses the failure at the checkpoint.
7. **Given** the story resumes in a new session, **Then** events continue in the same story record without duplicates and the session change is shown.
8. **Given** a refinement before acceptance, **Then** the existing report is regenerated, not duplicated.
9. **Given** an application constitution or project testing rule, **Then** it is untouched and continues to govern.

## User Story 2 - Native provider timing where supported (Priority: P2)

Where Claude Code or Copilot exposes supported lifecycle hooks, the Factory also records native specialist start and stop and tool timing. These improve the accuracy of US-001 reports, and measurements a provider does not expose remain unknown.

**Independent Test**: In disposable installed copies of `test-app/`, run a story on each available provider and compare hook-recorded and Lead-recorded events. A provider not exercised is reported as unverified.

### Acceptance Scenarios

1. **Given** hooks are installed and the workspace is trusted, **When** a specialist runs, **Then** native start and stop or tool-duration events are recorded with the provider named.
2. **Given** a hook script error, missing Python, or untrusted workspace, **Then** no tool call is blocked and the report states which measurements were unavailable.
3. **Given** an existing `.claude/settings.json` or hook file in the application, **Then** install and refresh do not overwrite or merge it.
4. **Given** both providers are installed, **Then** the same event is not counted twice.

## User Story 3 - Cross-story summary and retro evidence (Priority: P3)

The owner asks for a summary across stories and receives medians and totals from existing reports. Factory Retro can cite the reports as recorded evidence.

**Independent Test**: Run the summary on three fixture story records, including one with missing data.

### Acceptance Scenarios

1. **Given** several story event records, **When** the summary runs, **Then** it reports the average and median story duration, Engineering passes, QA and review cycles, remediation frequency, test time, full-suite frequency, common rework reasons and recorded owner interruptions, and how many stories lacked each measure.
2. **Given** a retrospective, **Then** Factory Retro may cite execution reports, labels them as recorded evidence, and keeps unknown values unknown.

## Edge Cases

- **Story never started through Lead** (work done outside the Factory): no report is fabricated. Lead says that analytics were not recorded.
- **Clock or timezone change, or a missing return event**: the affected interval is reported as incomplete and not estimated.
- **Test runner output not recognised**: counts are unknown, while duration and exit status are still recorded.
- **Command contains secrets or environment values**: only the redacted, normalised command class and test target are stored.
- **Copilot cloud agent**: local files do not persist after the job. Analytics for that runtime are reported as unavailable.
- **Older installations without the recorder**: Lead reports analytics as unavailable and recommends `specfactory refresh`.
- **Owner waiting time**: it is measured only between recorded checkpoint and resume events, otherwise it is unknown.

## Requirements

### Recording

- **FR-001**: The Factory MUST record story execution as append-only, local, structured events, with one record per story under the story folder and one event format for both providers.
- **FR-002**: Each event MUST carry a unique id, a UTC timestamp from the system clock, the session, provider, feature and story identifiers, the role, and the event type. Lead-dispatched work also carries the purpose (initial, verification or remediation), a short work description and the outcome.
- **FR-003**: Lead MUST record story start, each specialist dispatch and return, each remediation cycle with its reason from the brief's classification list (default `unknown`), the owner checkpoint, owner resumption, and session resumption.
- **FR-004**: A check runner MUST execute a verification command unchanged, return its exit status unchanged, and record the command class (focused unit, component, integration, end-to-end, full suite, type check, lint, build, other, or unknown), the redacted command, timing, exit status, recognised counts, and a working-tree fingerprint.
- **FR-005**: Engineer and QA MUST be instructed to run verification commands through the check runner where practical. This changes how checks are run, not which checks are required.
- **FR-006**: Recording failures MUST never block, fail or delay delivery beyond the recorder's own run. The recorder always exits successfully, and the check runner passes the command's own exit status through.
- **FR-007**: The Factory MUST NOT store transcripts, prompts, command output, file contents, environment values, credentials or application data.

### Reporting

- **FR-008**: At the existing readiness checkpoint, Lead MUST generate `execution-report.md` with the brief's sections: A Story summary (project, feature, story, providers, status, measured duration, measurement coverage), B Agent activity (invocations, measured time, work summary, outcomes per specialist), C Engineering and verification cycles (passes per role, remediation cycles, reasons), D Automated testing (total runs, measured time, full-suite runs, repeated commands, failed or skipped checks, potentially redundant runs), E Delivery friction (failed delegations, repeated handoffs, recorded owner interventions, interruptions, environment problems), F Potential improvements (bottlenecks, evidence, suspected causes, suggested investigations), and G Limitations. Link it it from the story summary. Generation never becomes a gate. A failure is disclosed.
- **FR-009**: The report MUST separate wall-clock time, cumulative specialist time, concurrent work, recorded owner waiting, session gaps and unmeasured time, and label each value as hook-measured, recorder-measured or unknown.
- **FR-010**: The report MUST flag potentially redundant checks (an equivalent expensive check on an unchanged fingerprint, repeated full suites within one pass, checks after documentation-only changes, and repeated identical failures) as items to investigate, with the evidence.
- **FR-011**: The report MUST list only observed roles and activity, and stay concise, with no QA-style narrative.
- **FR-012**: Regeneration after a refinement before acceptance MUST replace the report in place. Duplicate event ids are counted once.

### Providers and distribution

- **FR-013**: The recorder, report, Lead, Engineer and QA instructions MUST be distributed through the existing install, refresh, readiness and package paths for both providers. Older installations remain valid.
- **FR-014** (US-002): Native hook adapters MUST be fail-open, log only, use no tool-approval hooks that could deny a call, never overwrite or merge an existing user settings or hook file, and record only fields the provider documents.
- **FR-015**: Application constitutions, project instructions and Spec Kit templates MUST NOT be changed. Shared Factory guidance stays in the existing shared policy and profiles.

### Summary and retro

- **FR-016** (US-003): A local summary command MUST aggregate story records without a database, service or dashboard.
- **FR-017** (US-003): Factory Retro MAY read execution reports as recorded evidence, with one small compatibility paragraph.

## Success Criteria

- **SC-001**: A real story run through an installed Factory produces a report in which every count and duration traces to a recorded event, and nothing is estimated.
- **SC-002**: With the recorder deliberately broken, the same story still reaches readiness and the failure is disclosed.
- **SC-003**: Install, refresh, older-installation, customized-file and existing-settings checks pass. The full suite has no failure that was absent from the baseline.
- **SC-004**: The application constitution and existing user settings are byte-identical before and after install and refresh.
- **SC-005**: The report identifies at least one planted equivalent check repeated on an unchanged tree in a fixture, and does not flag one repeated after a code change.

No numeric overhead target is set. Recorder overhead is measured and reported (see plan).

## Out of Scope

Section 13 of the brief: an analytics agent, a workflow controller, hosted monitoring, dashboards, databases, transcript capture, new test frameworks, benchmarking, self-modification, removing or weakening tests, new QA or review gates, replacement Spec Kit artifacts, and constitutions for application repositories. Also out of scope: changes to the testing policy (findings are recommendations only), OpenTelemetry configuration, Copilot cloud-agent persistence, a redesign of policy distribution, and any version bump, commit, push or release.

## Assumptions

- Lead-recorded timing measures dispatch to return as Lead observes it. It is accurate to Lead's turn boundaries, not to the specialist's internal start.
- Agent compliance with recording instructions is probabilistic. Missing events appear as gaps and are never filled in.
- Copilot runtime behaviour is unverified unless it is actually observed.
