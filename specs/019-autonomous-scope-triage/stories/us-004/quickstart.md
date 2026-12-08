# US-004 Manual Acceptance Guide — Keep Meaningful Unrelated Findings Visible Without a Parallel System

## Objective

Verify that a meaningful unrelated finding remains visible through a suitable existing issue mechanism when available, while preserving evidence and exclusion rationale and making clear that recording does not block the current task or authorize repair.

## Prerequisites

- US-002 unrelated-finding classification and disposition are available as the planned prerequisite.
- A representative meaningful unrelated finding and its available evidence are identified.
- Determine whether a suitable existing issue mechanism is available; do not assume one exists or introduce one for this exercise.
- The current US-001 checkpoint is incomplete. This guide does not accept it or authorize progression to US-004 or another story.

## Required data and configuration

Prepare two representative cases:

1. A meaningful unrelated finding with a suitable existing issue mechanism available.
2. A meaningful unrelated finding where no suitable existing mechanism is available.

For the available-mechanism case, gather the observed issue and supporting evidence, why it is excluded from current work, origin confidence, and likely impact or priority only where reasonably assessable. If existing artifacts support an identifier reference, use that reference rather than duplicating the full project-level record.

Do not configure a new issue platform, database, permanent agent, separate workflow, parallel tracker, or issue lifecycle process. Do not modify `test-app/`.

## Exercise steps

1. **Confirm unrelated disposition.** Use US-002’s evidence-based classification to confirm that the finding is unrelated to approved criteria and does not block approved behavior or meaningful verification.
2. **Exercise the available mechanism.** Where a suitable existing mechanism is available, have Factory Lead record or reference the finding through that mechanism.
3. **Inspect record content.** Confirm the record preserves the observed issue, supporting evidence, why it is excluded from current work, origin confidence, and likely impact or priority where reasonably assessable.
4. **Continue the current task.** Confirm recording neither makes the finding a blocker nor authorizes Engineer to repair it as part of the current assignment.
5. **Exercise the unavailable-mechanism case.** Confirm Factory Lead reports the limitation and does not silently introduce a new platform, database, permanent agent, or separate workflow.
6. **Check references and duplication.** Where existing story or bug artifacts support an identifier reference, confirm that it does not duplicate the full project-level issue record or imply lifecycle management.

## Measurable expected results

- When a suitable existing mechanism is available, the finding is recorded or referenced through it, with the issue, supporting evidence, exclusion rationale, and origin confidence preserved; likely impact or priority is included only when reasonably assessable.
- Recording does not change the finding into a current-task blocker and does not authorize repair.
- When no suitable mechanism is available, the limitation is reported and no new issue system or separate workflow is introduced.
- Where an identifier reference is supported, it refers to the existing record without duplicating it or implying lifecycle management.
- No parallel tracker, issue platform, database, or issue-management workflow is created.

These expected results apply to the representative cases only. They are not a guarantee that every project has a suitable existing mechanism or that runtime behavior is universally enforced.

## Negative and edge checks

- Do not record an unrelated finding as though it were a required acceptance correction or direct blocker.
- Do not treat the presence of a record or reference as repair authorization, a blocker, or permission to expand scope.
- Do not assert origin as established when baseline evidence is missing or inconclusive; preserve origin confidence separately from acceptance impact.
- If the existing mechanism is unavailable or unsuitable, report that limitation rather than creating a substitute system.
- Do not duplicate an existing full record when a supported identifier reference is sufficient.
- Do not add lifecycle management, cross-feature discovery, or a new retry rule.

## Later-story exclusions

This guide covers US-004 visibility and non-authorization boundaries only. It does not test US-003 remediation coordination, follow-up QA, Code Review, or completion reporting. US-004 depends on US-002 and is independent of US-003. This guide does not authorize progression to either story.

## Dependencies and limitations

- **Actual Feature 019 dependency:** US-002.
- **Independence:** US-004 does not depend on US-003.
- **Plan relationship:** US-002 is downstream of US-001; US-003 and US-004 are both downstream of US-002. The current US-001 checkpoint remains incomplete and is not accepted here; this guide does not authorize later-story progression.
- Availability and suitability of an existing issue mechanism must be established for the exercised project; none is assumed by this guide.
- Representative probes do not guarantee universal runtime enforcement. If feasibility evidence indicates existing mechanisms are insufficient, pause and seek a further owner decision before proposing or adding an agent, workflow layer, or executable.
