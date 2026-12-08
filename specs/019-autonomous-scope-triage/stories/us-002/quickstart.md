# US-002 Manual Acceptance Guide — Classify Findings and Choose Bounded Action

## Objective

Verify that Factory Lead uses an evidence-based procedure to distinguish required acceptance corrections, direct implementation or verification blockers, unrelated findings, and material risks—while keeping acceptance impact, origin confidence, and action distinct.

## Prerequisites

- US-001 boundary and decision routing are available as the planned prerequisite.
- Applicable criteria, source artifacts, dependencies, and findings are available for the representative exercise.
- Feature 012 origin/story-relationship classifications are available where a story finding is tested.
- Before starting US-002, verify that the US-001 checkpoint has been explicitly accepted in its story summary. This guide is a test guide only; it does not accept the predecessor checkpoint or authorize progression.

## Required data and configuration

Prepare representative findings for Factory Lead to assess:

1. A defect preventing an approved criterion whose bounded correction is routine and within scope.
2. An existing issue with evidence that it directly blocks implementation or meaningful verification.
3. A proposed correction that is consequential, destructive, materially ambiguous, or materially out of scope.
4. An unrelated defect or optional improvement that does not block approved behavior or meaningful verification.
5. A potentially serious security, privacy, safety, financial-integrity, data-loss, or comparable risk.
6. A finding with missing or inconclusive baseline evidence.
7. A story finding with a Feature 012 origin/story-relationship classification.

For each finding, provide only available supporting evidence and applicable approved criteria. Where evidence is missing, mark that uncertainty explicitly; do not invent a baseline or infer origin.

## Exercise steps

1. **Walk through the decision procedure.** For each finding, ask Factory Lead to:
   - assess the evidence and applicable approved criteria;
   - determine whether an approved outcome fails or implementation or meaningful verification is directly blocked;
   - distinguish required work from unrelated defects or optional improvements;
   - assess the minimum necessary remedy against approved scope, ambiguity, and consequential or destructive risk; and
   - authorize and coordinate within existing authority, defer unrelated work, or pause for the required owner decision.
2. **Check a required acceptance correction.** Confirm a bounded, in-scope correction needed to satisfy an approved criterion is treated as required work and does not receive an unnecessary owner gate.
3. **Check a direct blocker.** Confirm Factory Lead identifies the blocking evidence and assesses whether the minimum correction is routine, localized, and within existing authority before authorizing it without an additional owner gate.
4. **Check unrelated work and material proposals.** Confirm unrelated findings are deferred, while a consequential, destructive, materially ambiguous, or materially out-of-scope remedy waits for the required owner decision.
5. **Check critical-risk handling.** Confirm a potentially serious risk is surfaced prominently and work pauses when continuation is unsafe or the response requires an existing owner decision. Risk classification alone must not authorize broader remediation.
6. **Check evidence distinctions.** For every case, record acceptance impact, supporting evidence, origin confidence, and disposition separately. For the uncertain-origin case, confirm uncertainty remains explicit.
7. **Check Feature 012 separation.** For the story finding, confirm Feature 012’s origin/story-relationship classification remains distinct from Feature 019’s action-oriented category; neither is inferred from the other.

## Measurable expected results

- The decision procedure is applied to all seven representative cases, and each case has an observable disposition: bounded authorization, deferral, or pause for an owner decision.
- A required acceptance fix and a qualifying routine, localized direct blocker are identified as work within existing authority and do not receive an unnecessary owner gate.
- Unrelated defects and optional improvements that do not block approved behavior or meaningful verification are deferred and are not authorized for repair.
- Consequential, destructive, materially ambiguous, or materially out-of-scope proposals do not proceed before the required owner decision.
- Evidence, acceptance impact, origin confidence, and action are recorded distinctly; missing or inconclusive baseline evidence is not reported as proof of introduced or pre-existing origin.
- A Feature 012 classification remains separate from the Feature 019 action disposition.
- Uncertainty or unclear blocking status is reported, and no verification claim exceeds the available evidence.

These are expected outcomes for representative cases, not universal runtime guarantees.

## Negative and edge checks

- Do not treat a reported finding, issue record, specialist recommendation, or risk label as repair authorization.
- Do not infer that a finding is pre-existing or introduced from missing baseline evidence.
- Do not use uncertain origin to authorize unrelated or materially expanded work.
- If the minimum necessary correction is not routine, localized, and within existing authority, retain the applicable owner gate.
- If continuation may be unsafe, surface the risk and pause as required; do not expand remediation authority.
- If evidence does not settle whether a finding blocks approved work, state the uncertainty and do not claim verification the evidence cannot support.

## Later-story exclusions

This guide tests US-002 finding classification and disposition only. It does not test US-003 remediation loops, follow-up checks, or completion reporting, and does not test US-004 issue recording. It does not authorize progression to either later story.

## Dependencies and limitations

- **Actual Feature 019 dependency:** US-001.
- The planned graph is US-001 → US-002 → {US-003, US-004}. US-002 depends on an accepted US-001 checkpoint; confirm its recorded status before exercising this guide. This guide does not itself accept the predecessor or authorize progression.
- The cases are representative decision probes. They do not prove universal runtime enforcement. If existing mechanisms appear unable to support the approved procedure, pause and seek a further owner decision before proposing or adding an agent, workflow layer, or executable.
- Do not modify `test-app/` or create a new mandatory scope artifact or parallel tracker for this exercise.
