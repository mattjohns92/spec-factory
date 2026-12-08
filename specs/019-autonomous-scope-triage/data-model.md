# Data Model: Autonomous Scope Control & Issue Triage

This feature adds no application data store or new issue system. The entities below describe information drawn from approved requests and conveyed through existing handoffs and records. They do not create a required new decision log or scope artifact.

## Approved Work Boundary

- **Intended outcome**: The user-facing or operational result authorized by the owner.
- **Acceptance criteria**: Approved behaviors and conditions for delivery.
- **Dependencies and integration areas**: Existing components or workflows needed to meet the criteria.
- **Exclusions and deferrals**: Work not authorized now, or intentionally left for later.
- **Evidence source**: Existing owner request, approved specification, plan, story criteria, bug assessment, or other applicable artifact.

The boundary is derived from existing artifacts; it is not a new mandatory record.

## Finding

- **Observation**: The defect, dependency, risk, or improvement as observed.
- **Triage category**: One of in-scope defect, necessary blocking dependency, unrelated pre-existing defect, optional improvement, or critical risk.
- **Acceptance impact**: Whether and how the finding prevents an approved criterion or meaningful verification.
- **Supporting evidence**: Reproduction, test result, inspection, or other relevant observation.
- **Origin confidence**: Evidence-based status of introduced, pre-existing, or uncertain origin; uncertainty remains explicit if baseline evidence is inconclusive.
- **Direct-blocker status**: Whether the finding prevents implementation or meaningful verification, independently of whether it is pre-existing.
- **Minimum remedy**: The smallest correction that addresses an approved criterion or direct blocker, evaluated for scope, ambiguity, and consequential or destructive risk.
- **Disposition**: Authorize and coordinate a routine in-scope correction; pause for the required owner decision; defer unrelated work without repair; or report a limitation when evidence or capability is unavailable.

The disposition communicates the Lead's routing decision through existing handoffs or reports. It is not a new persistent record or approval matrix.

### Separate origin and story relationship

Where Feature 012 story-delivery rules apply, retain its existing categories independently: introduced regression, story-blocking existing defect, unrelated pre-existing defect, uncertain origin, and optional improvement or technical debt. These categories describe origin and story relationship; they do not replace the Feature 019 triage category.

## Remediation

A workflow coordination, not a persistent state machine:

1. Assess evidence against the approved boundary and identify whether the finding prevents an approved criterion or directly blocks implementation or meaningful verification.
2. Keep acceptance impact, origin confidence, Feature 019 triage category, and any Feature 012 origin/story-relationship classification distinct.
3. Assess the minimum remedy against existing authorization, material scope, ambiguity, and consequential or destructive risk.
4. Factory Lead authorizes routine in-scope corrections and necessary localized blocker fixes without an additional owner gate; defer unrelated findings; pause for the required owner decision on consequential, destructive, materially ambiguous, or materially out-of-scope work.
5. After a relevant correction, repeat affected checks and review; report limitations, unresolved blockers, and completion status from actual evidence.

Correction counts and retry behavior remain those of the applicable existing bug or story workflow.

## Unrelated Issue Reference

An entry in a suitable existing project-level mechanism, where available, retains:

- Observed issue and affected area.
- Supporting evidence and origin confidence.
- Why it is excluded from current work.
- Likely impact or priority where reasonably assessable.
- Existing stable identifier when the mechanism provides one.

The record does not authorize repair or create a lifecycle, duplicate-detection mechanism, or new tracking system.

## Relationships

- An approved work boundary is derived from one or more existing owner-approved artifacts.
- A finding is evaluated against that boundary and can have both a triage category and (for story work) a separate origin/story-relationship classification.
- A finding can require a remediation coordination or an unrelated issue reference; recording does not determine repair authorization.
- A relevant correction requires affected verification and review before completion is reported.
