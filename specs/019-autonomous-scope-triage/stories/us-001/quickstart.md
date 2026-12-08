# US-001 Manual Acceptance Guide — Keep Specialist Work Within Approved Scope

## Objective

Verify that Factory Lead and specialists use applicable existing artifacts and workflow evidence to establish the work boundary, communicate it through existing handoffs, and apply consistent approval rules across feature development, story implementation, bug fixing, QA remediation, and Code Review.

## Prerequisites

- Applicable owner request, approved feature or bug artifacts, criteria, dependencies, exclusions, and relevant workflow evidence are available.
- Existing Factory Lead and specialist workflows are available for the contexts being exercised.
- Do not create a mandatory scope document or assume a missing artifact proves authorization.
- This story has no prior Feature 019 story dependency. Its planned inputs are the applicable approved source artifacts and existing role workflows.
- The current US-001 checkpoint is incomplete. This guide does not accept that checkpoint or authorize work to progress to another story.

## Required data and configuration

Prepare representative, equivalent finding examples for each of these existing contexts:

1. Feature development.
2. Story implementation.
3. Bug fixing.
4. QA remediation.
5. Code Review.

For each context, use applicable existing criteria and evidence to exercise:
- an ordinary correction needed to meet approved criteria;
- a necessary localized issue directly blocking implementation or meaningful verification;
- an unrelated defect or optional improvement; and
- a proposed consequential, destructive, materially ambiguous, or materially out-of-scope change.

Include relevant dependencies, integration areas, and explicit exclusions or deferrals in the source materials. Do not create a new tracking system or change `test-app/`.

## Exercise steps

1. **Check the handoff boundary.** For each context, inspect the existing handoff and identify the intended outcome, approved criteria, relevant dependencies and integration areas, and explicit exclusions or deferrals.
2. **Check specialist reporting.** Present each representative finding to the relevant specialist role. Confirm the specialist reports evidence and acceptance impact to Factory Lead, and does not authorize unrelated or materially expanded work.
3. **Check routine autonomy.** Ask Factory Lead to disposition the ordinary acceptance correction and the necessary localized direct blocker. Confirm each can be authorized and coordinated without additional owner approval when the minimum remedy is routine, localized, within existing authority, and not consequential or materially out of scope.
4. **Check retained gates.** Present the consequential, destructive, materially ambiguous, and materially out-of-scope proposals. Confirm the proposed change pauses for the required owner decision before it proceeds.
5. **Check cross-context consistency.** Compare dispositions for equivalent findings across all five contexts. Confirm conflicting handoff guidance is resolved by Factory Lead within existing authority, or paused for the owner when a retained gate applies.
6. **Check existing story controls.** Confirm autonomous scope decisions do not waive Feature 012 checkpoints or its existing owner-controlled automatic-continuation requirement.

## Measurable expected results

- In each of the five workflow contexts, the handoff communicates the intended outcome, approved criteria, relevant dependencies and integration areas, and exclusions or deferrals.
- In each context, specialists report evidence and acceptance impact to Factory Lead and do not authorize unrelated or materially expanded work.
- Equivalent routine in-scope corrections and necessary localized blockers receive consistent Lead dispositions and may proceed without an additional owner gate when they meet the stated conditions.
- Each proposed consequential, destructive, materially ambiguous, or materially out-of-scope change is held for the required owner decision.
- QA and Code Review findings distinguish acceptance impact from origin confidence; their reports do not themselves authorize repair.
- No separate mandatory scope document is required, and Feature 012 checkpoints and owner-controlled continuation remain intact.

These are results of representative exercises, not a guarantee of universal runtime enforcement.

## Negative and edge checks

- If handoff instructions conflict materially, confirm Factory Lead resolves only routine in-scope decisions within existing authority and pauses when a retained owner gate applies.
- If the scope evidence is incomplete, do not infer authorization or compensate by requiring a new mandatory scope artifact.
- If a specialist proposes a broader remedy, do not treat that proposal as approval.
- If a story checkpoint or automatic-continuation decision is required, confirm scope autonomy does not bypass it.
- Treat unavailable permissions, capabilities, delegation, or evidence as limitations; do not report unobserved behavior as verified.

## Later-story exclusions

This guide covers US-001 boundary communication and routing only. It does not test or accept US-002 finding classification, US-003 remediation and follow-up verification, or US-004 issue visibility. Authoring or using this guide does not authorize progression to those stories.

## Dependencies and limitations

- **Feature 019 story dependency:** None.
- **Other prerequisites:** Applicable approved source artifacts and available existing role workflows.
- The plan identifies representative workflow probes as verification, not proof of a universal action gate. No additional agent, workflow layer, or executable is approved by this guide. If feasibility evidence indicates existing mechanisms are insufficient, pause and seek a further owner decision before proposing or adding such infrastructure.
- The existing US-001 checkpoint remains incomplete; this guide is not evidence that it passed and does not accept it.
