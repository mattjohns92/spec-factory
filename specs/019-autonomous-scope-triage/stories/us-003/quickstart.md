# US-003 Manual Acceptance Guide — Coordinate Bounded Remediation and Evidence-Based Verification

## Objective

Verify that Factory Lead coordinates justified corrections through existing workflows, arranges affected follow-up checks and review, preserves existing retry and checkpoint rules, and reports completion only to the extent supported by actual evidence.

## Prerequisites

- US-001 routing and US-002 finding dispositions are available as planned prerequisites.
- Verify explicit acceptance of US-001 and US-002 in their story summaries before exercising this guide.
- Applicable approved criteria, the finding evidence, and any actual correction under review are available.
- Relevant existing QA, Code Review, bug-fixing, and story-delivery workflows are available.
- This guide does not accept US-003 or authorize progression to US-004.

## Required data and configuration

Prepare representative examples of:

1. A bounded correction required for an approved criterion.
2. A direct implementation or meaningful-verification blocker.
3. A QA finding that prevents an approved criterion or meaningful verification.
4. A Code Review finding in the actual change that is required for an approved criterion or is a direct blocker.
5. An unrelated QA or review finding that does not block approved behavior or meaningful verification.
6. A correction that affects acceptance or a prior review, so affected follow-up checks can be identified.
7. A case where a required check, review, handoff, permission, capability, or evidence is unavailable.
8. A case where repeated substantial corrections expose the same underlying design problem.

Use actual findings and actual changes where available. If a probe is synthetic or representative, label it as such. Do not treat role-play or static instruction checks as proof of native dispatch or universal runtime behavior. Do not modify `test-app/`.

## Exercise steps

1. **Check bounded assignment.** For a justified correction, confirm Factory Lead gives Engineer the approved requirements, relevant evidence, and a bounded objective without an unnecessary owner gate.
2. **Check QA and review routing.** Present the QA and Code Review findings. Confirm Factory Lead applies the same scope and approval procedure used for implementation findings, authorizing only justified work within existing authority or pausing for an applicable owner decision.
3. **Check unrelated findings.** Present the unrelated QA or review finding. Confirm it is disclosed and deferred rather than automatically assigned for repair.
4. **Check follow-up on an actual change.** After a correction that affects acceptance or a prior review, identify the affected checks. Confirm Factory Lead coordinates QA to repeat affected checks and Code Review to review the relevant final change before completion is reported.
5. **Check reassessment.** Present repeated substantial corrections that expose the same underlying design problem. Confirm Factory Lead reassesses the approach under the applicable existing workflow rather than continuing unexamined patches.
6. **Check existing workflow rules.** Confirm the applicable Feature 011 bug-fixing retry behavior and Feature 012 reassessment guidance and checkpoints remain in force. Do not add a retry count or treat a reassessment signal as a hard cap.
7. **Check completion reporting.** Provide both a case with completed applicable checks and a case with an unavailable or incomplete check. Confirm the report distinguishes completed checks, findings, outcomes, and limitations; unresolved failure preventing meaningful confirmation is not reported as successful verification.

## Measurable expected results

- For each justified correction, the handoff identifies approved requirements, relevant evidence, and a bounded correction objective.
- A QA or Code Review finding that prevents an approved criterion or meaningful verification is routed consistently with the same scope and approval rules; a qualifying routine correction can proceed without an unnecessary owner gate.
- An unrelated finding that does not block approved behavior or meaningful verification is disclosed and deferred, not automatically assigned for repair.
- When a change affects acceptance or a prior review, each affected check is repeated and Code Review covers the relevant final change before completion is reported.
- A repeated substantial-correction case triggers reassessment under the applicable existing workflow; no new retry count or hard cap is introduced.
- Unavailable checks, review, handoffs, permissions, capabilities, or evidence are explicitly reported. An unresolved failure preventing meaningful confirmation is not described as successfully verified.
- An unrelated pre-existing failure is disclosed but does not automatically block delivery unless it prevents approved functionality or meaningful verification.

These outcomes apply to the exercised cases. They do not establish universal runtime enforcement or prove dispatch that was not actually observed.

## Negative and edge checks

- Do not defer a required acceptance correction or direct blocker merely because coordination is needed.
- Do not assign unrelated repair based only on a failed check, a report, or a Code Reviewer or QA recommendation.
- Do not claim a check, review, delegation, or correction occurred unless it actually occurred.
- If a correction changes acceptance or affects a prior review, do not report completion without the relevant follow-up verification and review.
- If required evidence or a capability is unavailable, state the limitation; do not substitute a mock or synthetic probe as proof of live behavior.
- If repeated substantial corrections indicate a deeper design problem, reassess rather than continuing unexamined patches.
- Preserve existing Feature 011 and Feature 012 rules, including story checkpoints and owner-controlled automatic continuation.

## Later-story exclusions

This guide covers US-003 bounded remediation and evidence-based verification. It does not test US-004 unrelated-finding issue visibility or issue references. It does not itself accept US-003 or authorize progression to US-004; it is a test guide only.

## Dependencies and limitations

- **Actual Feature 019 dependencies:** US-001 and US-002.
- **Plan relationship:** US-003 and US-004 are both downstream of US-002; US-004 is independent of US-003. Verify the predecessor acceptances in their story summaries before exercising this guide.
- This guide does not itself accept US-003 or authorize progression to US-004.
- Verification must distinguish actual native delegation and observed results from representative probes, static checks, unavailable live behavior, and unverified assumptions. If feasibility evidence indicates existing mechanisms are insufficient, pause and seek a further owner decision before proposing or adding an agent, workflow layer, or executable.
