# US-002 Checkpoint: Governed Project UX Guidelines

**Date**: 2026-12-17 | **Status**: ACCEPTED by the owner on 2026-12-17, with the unverified items below disclosed.

## Evidence

| Check | Result |
| --- | --- |
| Full suite | 822 run, 0 failures, 7 skipped. Run before the final wording polish |
| Affected tests after the polish | 97 run, 0 failures |
| QA | PASS: [qa.md](qa.md) |
| Code Review | PASS: [review.md](review.md) |

## Live trials

Claude Code 2.1.351 ran the Factory Lead profile in three disposable projects. Factory Lead's own session played the owner; those approvals are simulated and carry no authority.

| Trial | Result |
| --- | --- |
| Existing app (`test-app/web.py`) | Inspected in a browser by UX Designer before any question. Hidden editing, instant delete and lost input were listed as harmful, not as rules. Nothing written before approval |
| App whose wording contradicts its constitution | The conflict was shown with the first draft, and the draft followed the constitution |
| New project, documents only | Proposal drawn from the documents, with three real choices left to the owner |
| Approve | File written exactly as shown, with dates filled in. No other file changed |
| Decline an amendment | File unchanged |
| Approve an amendment | Only the rule, version line and history changed |
| "Create UX guidelines" when approved ones exist | Not replaced; amendment or review offered |
| Rule that contradicts the constitution | Refused; conflict, alternative and options shown |
| Ask again for a declined amendment | **Failed first**: it was written without being shown again. After the correction it was shown again and written only on approval |

The new-project, re-create and contradicting-rule trials ran before the corrections and were not repeated; the corrections only tightened those instructions.

## Success criteria

- **SC-005: met**, by QA and by the shipped install, refresh and wheel tests.

## Unverified

- Copilot runtime behaviour.
- Behaviour beyond these single runs; a file without an approval date was not tried live.
