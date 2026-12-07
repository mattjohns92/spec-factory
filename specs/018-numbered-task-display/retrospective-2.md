# Factory Retrospective — Feature 018 (Numbered Task Display), second report

Written for a Factory Lead without access to the source repository or session. Recommendations are evidence for Factory Lead evaluation and investigation, **not authorization to implement anything**.

## Source and scope

- **Project:** Software Factory (`mattjohns92/spec-factory`), with the change applied to its repository-local test app.
- **Reviewed work:** Feature 018, "Numbered Task Display": one story (US-001) adding an optional `--numbered` flag that prefixes the task display with `1. `, composing with the existing `--uppercase` flag. Owner accepted US-001 on 2026-12-06 and the feature is complete.
- **Why this report exists:** The owner asked for a retrospective of Feature 018 after an earlier run in the same repository covered Feature 016. An earlier Feature 018 report (`retrospective.md`) already exists, so this one is a numbered variant and does not replace it.
- **Evidence inspected (project artifacts only):** Feature 018's `plan.md`, `tasks.md`, and the US-001 `qa.md`, `review.md` and `summary.md`; the existing Feature 018 `retrospective.md`; the Code Reviewer agent instructions (checked for existing guardrails). These records were written by the Factory Lead from specialist handoffs, so they are secondhand.
- **Not available or not inspected:** The raw Feature 018 conversation and delegation messages, the exact review assignment text, source diffs, the pre-story working tree, and runtime telemetry. Duration, token use and cost are unknown.
- **Effect of limits:** Claims about what a reviewer received or why come from `review.md` and `summary.md` and cannot be checked against the actual handoffs.

## Executive summary

The feature was delivered through all gates with no defects reported: spec and plan approved, tests first, 14 focused tests passing, thorough QA, final review PASS, owner acceptance. Three supported workflow findings: the first code review returned PASS without the raw diff despite a guardrail against it; the plan's status line is still stale; and the baseline for judging "no regressions" was weakened because earlier uncommitted work sat in the same files.

## Prioritized findings

### 1. First reviewer returned PASS without the raw diff (P2, potential Factory-wide)

- **Observed behavior:** `review.md` records three review passes. The first returned PASS from current files plus a baseline description, without the raw diff. A follow-up returned PARTIAL because it could not access the diff. A final pass given the literal diff returned PASS with no findings.
- **Evidence and provenance:** From `review.md`: "The first delegated review returned PASS based on the current files and the supplied baseline description, but did not have the raw diff." The Code Reviewer instructions say: "If the requirements, plan, or diff is missing, or you could not inspect them, do not return a PASS; report the review as incomplete and name the missing material. A PASS applies only to the diff you inspected." Not seen: the first reviewer's report or its stated inspected inputs.
- **Potential impact:** A PASS that did not cover the diff could have given false assurance. The final diff-based review found no issues, so no missed defect is shown.
- **Suspected cause:** Unknown. The instruction exists, so the cause is not an absent guardrail. It may be that the reviewer treated the baseline description as sufficient, or that the PASS was recorded without its limitation. The evidence does not distinguish these.
- **Recommendation (investigate):** Check, from the original handoffs, whether the first report disclosed the missing diff, and whether the Lead should require a reviewer's PASS to name the diff it inspected before it is recorded as final. Also consider supplying the scoped diff in the first assignment.
- **Priority and confidence:** P2 because it concerns a quality gate, though no defect resulted. Confidence 8/10 that it happened as recorded, 3/10 on cause.
- **Verification:** In a later story, every recorded review verdict names the diff inspected, and the first pass is not recorded as PASS when no diff was available.

### 2. Plan still says implementation has not started (P3, application-specific to this feature)

- **Observed behavior:** `plan.md` line 5 reads "Approved by owner on 2026-12-06; implementation has not started." All six tasks are checked complete and the summary records owner acceptance on 2026-12-06.
- **Evidence and provenance:** Both statements were read directly from the files today. The earlier Feature 018 report noted the same discrepancy, and it was still unchanged.
- **Potential impact:** A reader of the plan alone could misjudge the feature's state. Minor.
- **Suspected cause:** Unknown. No task or instruction visible here updates the plan status after approval.
- **Recommendation:** Factory Lead may decide whether plan status should be refreshed at story completion. Only application-specific evidence supports this, so it is not generalized.
- **Priority and confidence:** P3 for the cosmetic effect. Confidence 9/10.
- **Verification:** The plan's status matches the summary after the next feature completes.

### 3. Regression baseline weakened by pre-existing uncommitted work (P3, potential Factory-wide)

- **Observed behavior:** Before US-001 began, the same three files (`test-app/app.py`, `test-app/README.md`, `tests/unit/test_test_app.py`) already held uncommitted `--uppercase` changes. QA compared default output only against committed `HEAD` and said that this "was not a snapshot of the pre-US-001 working tree". The summary says an exact story-only line count could not be calculated.
- **Evidence and provenance:** Taken from `qa.md` and `summary.md`. The work was preserved and disclosed, and QA also ran combined-flag and uppercase-only checks directly.
- **Potential impact:** Potential: attributing which changes belong to which story, and proving "no regression from the immediately preceding state", is harder when stories stack on uncommitted work.
- **Suspected cause:** The prior feature (017) was accepted but not committed before 018 started. This is visible in the artifacts, though no instruction in the evidence requires committing between stories.
- **Recommendation:** Investigate whether a recorded baseline (commit, stash or patch) at story start would help QA and review.
- **Priority and confidence:** P3 because verification was otherwise thorough. Confidence 7/10.
- **Verification:** The next story's QA names a baseline that reproduces the exact starting state.

## Positive observations

- Approval gates were honored: explicit spec and plan approval before implementation, and explicit owner acceptance after QA and review.
- QA evidence was specific and honest. It listed exact outputs and exit statuses across positive and negative cases, and stated that piped stdin, not a live terminal, was used and that the full suite was not run.
- Tests were required before implementation (T001 first), and the change stayed within the approved single story.
- Review records disclose the review progression, including the PARTIAL, not only the final PASS.

## Unavailable or insufficient evidence

Cause of finding 1 is unknown without the raw handoffs. Hidden conversation, telemetry and the actual diff were not inspected. No claim is made about usage, duration or cost.

## Handoff guidance for Factory Lead investigation

1. Start with finding 1, using the original review handoffs if available.
2. Findings 2 and 3 are low-priority hygiene.
3. Nothing here is independently verified beyond the artifacts listed.
