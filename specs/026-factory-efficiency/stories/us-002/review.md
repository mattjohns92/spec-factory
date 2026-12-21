# US-002 Code Review

**Reviewer**: Code Reviewer, read-only. It made no edits and ran no commands, and it had no `git diff`. Pre-change text was inferred from the files and the tests' `assertNotIn` guards.
**Current verdict**: PASS WITH FINDINGS. No finding is blocking.

## Initial review (PASS WITH FINDINGS)

| ID | Label | Origin | Finding | Disposition |
|---|---|---|---|---|
| F1 | **Blocking** | Story-blocking existing defect | Existing "do not repair uncertain-origin findings" wording conflicts with severity triage. It appears in the shared policy, the Copilot Engineer and the Copilot Lead. The policy bullet promised in the plan Summary was never implemented. QA N1 confirmed the effect live. | Fixed in remediations 1 and 2 |
| F2 | Non-blocking | Unrelated pre-existing wording | The Copilot Lead's "blocking status is unclear" (Feature 019) reads ambiguously next to the new "blocking when unsure". | Fixed (files already changing) |
| F3 | Non-blocking | Optional improvement | The browser preflight ignores a browser setup at user level. | Fixed: Lead runs a normal review when the owner confirms a user-level setup. |
| F4 | Non-blocking | Optional improvement | Claude "approval not recorded" is INFO, so a subagent may still lack tools. | **Deferred** |
| F5 | Non-blocking | Optional improvement | Lead wording names a single browser-tools line, but a dual install prints two. | Fixed: Lead checks its own provider's line. |
| F6 | Non-blocking (evidence) | Missing evidence | The triage tests are phrase-based, and some are circular against the fixture. Behaviour depends on T016. | Covered by QA live runs |

Deviations reported by Engineer and accepted by the reviewer: same `browser-tools` id for both providers; no line when a provider has no UX Designer; JSONC limited to comments and trailing commas; an absent line treated as unconfigured; the waiver line still says "critical or major".

## Re-review 1, after remediation 1 (PASS)

F1, F2, F3 and F5 were resolved. No test was weakened. Non-blocking findings:
- a slight tension with the existing "story-blocking existing defects only when proportionate" rule. Deferred.
- a ragged line. Fixed in remediation 2.

## Re-review 2, after remediation 2 (PASS WITH FINDINGS, none blocking)

| ID | Label | Origin | Finding | Disposition |
|---|---|---|---|---|
| R2-F1 | Non-blocking (disclosure) | Introduced in round 2 | The fixture's uncertain-scope deletion case (now TF-8) is expected to go to the owner, not into the remediation. The quickstart then listed only seven items. SC-003's wording, "a remediation for every blocking finding", does not address out-of-scope blocking findings. | Quickstart amended in place. SC-003 interpretation disclosed at the checkpoint for the owner. |
| R2-F2 | Non-blocking | Introduced in round 2 | "Present it to the owner as a decision at the checkpoint" is weaker than "when found". While it is pending, readiness must be "not ready". | **Deferred**, disclosed |
| R2-F3 | Non-blocking | Introduced in round 2 | "Behaviour the story changes" is narrower than "approved to change". It is covered elsewhere by the unmet-criteria rule. | **Deferred** |

The reviewer confirmed:
- all four Lead copies are equivalent;
- the TF-7 rewording removes a scope confound and does not weaken the no-severity test;
- no assertions were removed.
