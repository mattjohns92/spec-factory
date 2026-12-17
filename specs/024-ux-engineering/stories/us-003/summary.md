# US-003 Checkpoint: On-Demand Usability Audit

**Date**: 2026-12-17 | **Status**: ACCEPTED by the owner on 2026-12-17, with the unverified items below disclosed.

## Evidence

| Check | Result |
| --- | --- |
| Full suite | 829 run, 0 failures, 7 skipped. Repeated on the final files after acceptance |
| Affected tests after those edits | 104 run, 0 failures |
| QA | PASS: [qa.md](qa.md) |
| Code Review | PASS with non-blocking findings, since fixed: [review.md](review.md) |

## Live audits of `test-app/web.py`

Claude Code 2.1.351, in disposable projects that contained no specification, test or answer key.

| Audit | Result |
| --- | --- |
| Whole app, in a browser | All eight planted flaws found. The hidden edit route was the one Critical item; instant delete and lost input were Major |
| One workflow, in a browser | Stayed within the workflow and stated what it left out |
| Whole app with approved guidelines, in a browser | All eight found again, each with evidence and the breached guideline. The owner's suspicion about Delete was kept out of the auditor's assignment and compared afterwards |
| No browser, or app not started (three runs) | Labelled "Limited audit", with no claim of a walkthrough |

No audit changed a project file or started a fix.

Two faults seen in the first audits were corrected and retested: Factory Lead dropped evidence, location or guideline details when presenting the backlog, and one limited audit suggested installing browser tools with `latest`.

Severity varied between runs by one level for some items, such as the unlabelled notes box.

## Unverified

- Copilot runtime behaviour.
- Starting a fix from a backlog item (quickstart step 5).
- The final wording edits in a browser audit; they were exercised in a limited one.

# Feature 024 Status

All three stories are accepted and all tasks are complete. The feature is complete. The owner authorized release as v0.5.0; see `RELEASING.md`.
