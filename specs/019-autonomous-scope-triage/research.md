# Research: Autonomous Scope Control & Issue Triage

**Feature**: [spec.md](spec.md)  
**Date**: 2026-12-08

This research reviews the owner-approved revised Feature 019 scope against existing Factory role instructions, Feature 011 bug-fixing, Feature 012 incremental story delivery, package mirrors, profile tests, and runtime-probe conventions. It assesses whether the approved decision procedure can be planned with existing mechanisms; it does not authorize implementation or new infrastructure.

## Decisions

### 1. Integrate the defined procedure into existing role workflows

**Decision**: Integrate the behavior into the existing Factory Lead and specialist profiles, using `factory-handoff` only for genuinely shared guidance. Do not create a new agent, separate workflow layer, or executable controller under this plan.

**Rationale**: The repository already has the five requested roles, and Factory Lead coordinates approved requirements and specialist work. Feature 012 likewise extends existing profiles and their packaged copies. Existing profiles, role capabilities, static tests, and representative native probes can express, test, and observe the procedure without a new authority source. They do not provide an unconditional programmatic action gate; the plan must report that limit and must not claim universal runtime enforcement.

**Alternatives considered**:

- Add a permanent scope-control agent — rejected by the approved specification.
- Add a policy engine, scoring matrix, separate workflow layer, or executable controller — not authorized by the approved plan. If later evidence shows these are necessary to satisfy the approved behavior, pause and seek a further owner decision before proposing or adding them.
- Require a new scope document for each assignment — rejected; scope is derived from existing approved requests and artifacts.

### 2. Keep triage action, finding origin, and acceptance impact distinct

**Decision**: Express Feature 019's five action-oriented triage categories without replacing Feature 012's origin/story-impact classifications. Preserve evidence, origin confidence, and acceptance impact separately.

**Rationale**: Feature 012 already distinguishes introduced regressions, story-blocking existing defects, unrelated pre-existing defects, uncertain origin, and optional improvements/technical debt. Those classes answer when a finding arose and how it relates to a story. Feature 019's categories guide what action to take. Treating them as one list could misclassify uncertain findings or lose story impact.

**Alternatives considered**:

- Replace Feature 012 classes with Feature 019 classes — rejected because the owner requires compatibility and because origin and action are different questions.
- Infer a finding's origin from its action category — rejected because baseline evidence may be incomplete.

### 3. Preserve autonomous routine correction and existing approval gates together

**Decision**: Factory Lead autonomously authorizes routine in-scope corrections and necessary localized fixes for direct implementation or verification blockers without an additional owner gate. Preserve approval gates for consequential, destructive, materially ambiguous, and materially out-of-scope work.

**Rationale**: Feature 011 already permits straightforward low-risk bug fixes within requested scope. Feature 012 assigns story-blocking existing defects for an in-scope decision. The revised Feature 019 specification applies a consistent Lead decision across feature development, story implementation, bug fixing, QA remediation, and Code Review, clarifying that routine localized necessary work can proceed within existing authorization while material scope expansion and risk retain owner gates.

**Alternatives considered**:

- Require owner approval for every existing blocker — rejected as unnecessary intervention.
- Allow any finding called a dependency to be repaired — rejected because classification alone cannot authorize broader or consequential work.

### 4. Reuse project-level issue recording without expanding issue management

**Decision**: Use a suitable existing issue mechanism when available, retaining evidence, why the finding is excluded from current work, origin confidence, and reasonably assessable impact or priority. Report unavailability instead of adding a new platform.

**Rationale**: Feature 012 already establishes suitable project-level recording and excludes issue lifecycle and cross-feature management. This satisfies visibility while preventing recording from becoming authorization.

**Alternatives considered**:

- Create a Feature 019-local register — rejected because it duplicates project records.
- Add automated issue discovery, deduplication, lifecycle, or Bug Fixing integration — rejected as explicitly outside this feature.

### 5. Reuse each workflow's existing correction limits and reassessment signal

**Decision**: Do not add a Feature 019 retry count. Preserve Feature 011's configurable default of two correction attempts after an initial failure and Feature 012's approximate-two-substantial-corrections reassessment signal as defined for their respective workflows.

**Rationale**: The approved specification says remediation follows existing rules. These existing controls have different meanings; a new shared numeric limit would alter approved behavior.

**Alternatives considered**:

- Establish one new universal retry limit — rejected because it would conflict with existing workflows and the explicit exclusion.
- Treat the Feature 012 reassessment guidance as a hard cap — rejected; the existing instructions explicitly characterize it as a signal, not a fixed limit.

### 6. Verify behavior using existing tests and runtime probes without overstating guarantees

**Decision**: Extend focused profile/workflow tests and verify packaged mirrors for changed managed files. Add representative decision-behavior checks across the named workflow contexts using available native role probes; use `test-app/` as the live Factory target when runtime testing is available, without changing the app as part of this feature.

**Rationale**: Existing tests in `tests/unit/test_story_delivery_profiles.py` assert role instructions and workflow boundaries; `tests/unit/test_agent_profiles.py` verifies profile validity and shipped content. Feature 012 identifies source/package parity as a requirement for profile changes. Native probes can observe representative behavior but are not universal or non-bypassable enforcement. The constitution designates the repository-local test app as the target for live Factory behavior testing.

**Alternatives considered**:

- Rely only on text search — rejected because it does not verify package parity or representative behavior.
- Claim universal compliance from static tests or a small number of probes — rejected because those checks cannot prove behavior in every runtime interaction.
- Add test app features for this workflow — rejected as unrelated implementation and contrary to the approved limited scope.

### 7. Bound enforceability to the capabilities that exist

**Decision**: Plan for a consistently defined procedure in the existing role instructions, conformance tests for role and package alignment, and representative behavior probes. These mechanisms strengthen and verify written and exercised behavior but do not constitute a hard policy gate. If implementation or verification evidence shows they cannot meet the approved routing behavior, stop and seek owner approval before adding infrastructure.

**Rationale**: Inspection found role capability boundaries and instruction/test surfaces, but no repository mechanism that conditionally blocks an action based on a finding's classification. The approved spec requires behavioral enforcement and tests where supported and explicitly conditions any new controller or layer on evidence and another owner decision.

**Alternatives considered**:

- Treat profile text and its presence in a test as sufficient proof of agent behavior — rejected.
- Add runtime interception or an executable decision engine immediately — not authorized by this plan; feasibility evidence and explicit owner approval would be required first.

## Repository Evidence

- The five source profiles exist under `.github/agents/`; the corresponding shipped profiles exist under `src/specfactory/assets/.github/agents/`.
- `.github/skills/factory-handoff/SKILL.md` already establishes bounded assignments, authority boundaries, evidence reporting, and honesty about unavailable dispatch.
- Feature 011's spec and `contracts/bug-workflow.md` define low-risk bug correction, owner approval for consequential risks, and the existing configurable correction-attempt behavior.
- Feature 012's spec, plan, data model, and story summaries establish story-level scope, origin classification, baseline uncertainty, project-level initial issue records, packaged profiles, and reassessment after repeated substantial corrections.
- `tests/unit/test_story_delivery_profiles.py` already checks role instructions, findings classification, bounded assignments, known-issue scope, and checkpoint behavior.
- `tests/unit/test_agent_profiles.py` validates the five profiles and contains shipped-file consistency checks.
- Existing role capability boundaries differ: Factory Lead can edit, execute, and delegate; Engineer can edit and execute; Architect is read-only; QA can execute but not edit; Code Reviewer is read-only. These are tool-capability boundaries, not conditional policy gates.
- Repository inspection found no mechanism that programmatically blocks a Lead or Engineer action based on a triage classification. Static tests verify written guidance and packaging; representative runtime probes can test observed decisions but do not guarantee universal compliance.
- The constitution is a draft and has not been ratified; its relevant Spec Kit, approval, role, evidence, and local test-app requirements are used as planning guidance.

## Verification Limits

The planning inspection did not run tests, modify profiles, or exercise live Copilot dispatch. The existing US-001 summary records 75 focused tests passing, QA PARTIAL, Code Review INCOMPLETE, and the consequential-approval pause not directly demonstrated; this evidence does not establish universal behavior. Static profile and package checks can confirm written guidance and shipped-content consistency but cannot prove specialists follow it in every live workflow. Native delegation and runtime behavior remain verification-time observations, not assumed capabilities.
