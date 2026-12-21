# US-004 Code Review: Analytics accuracy corrections

**Scope reviewed**:
- the tracked diff against `38e327b`;
- the untracked `tests/fixtures/analytics/`;
- spec US4 / FR-022–FR-027;
- plan "US-004", Lead Decisions 3–4 and D1;
- the quickstart.

**Reviewer limitations**:
- The reviewer ran no commands, so test counts are the Engineer's.
- The interrupted fixture copy was not diffed line by line (QA did this: only line 31 differs).
- `tasks.md` and the plan's Risks section were not read in full.

## Round 1 (Code Reviewer, 2026-12-22)

**Verdict**: PASS WITH FINDINGS, **1 blocking** (F1).

### Coverage

FR-022 to FR-025 and FR-027 are met statically:
- Interrupted intervals are kept out of active time.
- A Kind column is added, and the 4h flag leaves values unchanged.
- The derived scope is shown beside the declared class, which is never hidden.
- Missing telemetry is never shown as zero.
- Unknown event types are counted.
- Old records still report.

Redaction is unchanged. Scope derivation reads the already-redacted command. The Lead edit is identical and minimal in all four copies, and the packaged script is byte-identical. The changed test expectations add assertions and remove none. No scope creep was found.

### Findings

1. **F1, blocking.** The purpose-conflict check (`scripts/factory_events.py` ~2065) misses a re-review recorded `initial` once a remediation dispatch exists (FR-026's example). Origin: introduced in US-004.
2. **F2, non-blocking.** Distinct whole suites run once each in one pass (for example unit, integration and e2e) are counted as "full-suite runs within one pass" and as potentially redundant. The plan specifies counting derived whole-suite runs per pass. Origin: intended behaviour change.
3. **F3, non-blocking.** `README.md` ~293–295 now contradicts the rerun-matching rule, and does not mention the new summary measures or `--interrupted`. Origin: introduced.
4. **F4, non-blocking.** `summary` shows the derived whole-suite count as 0 when every scope is unknown. Origin: introduced.
5. **F5, non-blocking.** The E2E count is a substring heuristic (`tsconfig.e2e.json` counts as an E2E run) and is not labelled as heuristic. Origin: introduced.
6. **F6, non-blocking.** Two Section A rows exclude interrupted intervals without saying so. Origin: introduced.
7. **F7, non-blocking.** A shortened command whose cut last token was a suite root may be labelled targeted instead of unknown. Origin: introduced.
8. **F8, non-blocking.** A session resume inside an unmarked interval is not detected; only the 4h flag catches it. Origin: optional improvement.
9. **F9, non-blocking.** Fixture commands keep app-specific test paths and a home-shortened scratchpad path, as D1 Option B allows. Recorded for owner awareness.

## Lead triage (round 1)

QA F1 and Review F1 describe the same defect, and Lead classed it blocking: it fails an explicit FR-026 example. This started remediation cycle 1 (`unmet-criterion`).

The same consolidated remediation also includes these cheap, in-scope accuracy items:
- Review F3, F4, F5 and F6;
- QA F2.

They are corrected together so the story's reports do not show unknowns as zero or mislabel values.

Deferred, with no remediation:
- Review F2 (needs an owner decision, because it changes a planned metric);
- Review F7 and F8;
- QA F3 and F4;
- Review F9 and QA F6, which follow D1 Option B.

## Round 2: focused re-review after remediation 1 (Code Reviewer, 2026-12-22)

**Verdict**: PASS WITH FINDINGS. No blocking findings. Reviewed `us004-r1.diff` against `us004.diff`, the current script, tests, README and FR-022–FR-027.

- **F1**: resolved. The FR-026 example (a cycle, then remediation, then a reviewer recorded `initial`) is flagged and tested. Engineer multi-part `initial` dispatches are not flagged unless they directly follow rework. The 006 conflict text is unchanged.
- **F3–F6 and QA F2**: resolved. The README matches the code (`nargs="?"`, `const="unknown"`; equivalence by command; disagreement disclosure; new measures).
- **Regressions**: none found. The deferred items were not made worse.

### Findings (all non-blocking)

1. **N1.** The review-role rule can give false positives:
   - a reviewer re-dispatched after a return marked `--interrupted`, which is this story's own new workflow;
   - multiple QA parts;
   - UX design followed by UX review, all recorded `initial`.

   The message "a repeat, not initial work" is unhedged. Counts are unaffected. Options: skip the flag after an interrupted return, or hedge the wording. Origin: this round.
2. **N2.** The Lead instructions never define `initial|verification|remediation`, or say that re-reviews are `verification`. Origin: pre-existing, and outside this story's authorised files.
3. **N3.** The F4 unknown rule checks all check runs, not just test runs, so a mixed case shows a disclosed lower bound of 0. Origin: this round.
4. **N4.** Report section D's "E2E runs" line is not labelled heuristic; only the summary note is. Origin: round 0, partly addressed.

## Lead triage (round 2)

All round 2 findings are non-blocking, so none starts a remediation cycle. QA R1-1 and R1-2 and Review N1 are the same issue: purpose-conflict false positives. Review N2 is its root cause, and it lies outside US-004's authorised files. This is presented to the owner at the checkpoint with a recommendation.

Deferred: QA R1-3 and Review N3 (a disclosed lower bound), and Review N4 (cosmetic).

## Round 3: owner refinement, option A (Code Reviewer, 2026-12-22)

**Verdict**: PASS. No blocking findings. The reviewer compared `us004-r2.diff` against `us004-r1.diff`, using FR-026.

- **FR-026**: still met. A dispatch recorded `initial` is flagged only when:
  - the role has a strictly earlier dispatch;
  - a cycle or remediation dispatch follows that earlier dispatch;
  - the role's latest return is not marked interrupted.

  Both the planted test and the 006 fixture test assert the FR-026 example exactly. The reported false positives are removed. The docstring, the section C heading and the section G sentence are consistent with the rule.
- **Lead sentence**: identical in all four copies and placed next to the `--purpose` instruction. It is consistent with the rule. `ProfileTests` covers all four copies.
- **Tests**: inverting the round-1 "repeat reviewer `initial` without a cycle" test is justified by the approved definition.
- **Regressions**: none found.

### Findings (all non-blocking)

1. **N1.** The interruption exemption is keyed only by role, so an interrupted later pass also exempts a genuine re-review. The exemption lasts until that role returns again. Low risk: the flag is advisory and the exemption was owner-directed. Origin: this refinement.
2. **N2.** An `initial` dispatch for a genuinely new part or first review after an unrelated cycle can still be flagged; the 006 UX line may be one. The events cannot distinguish these cases. The "possibly" wording, together with "counts are unchanged", is proportionate. Origin: this refinement.
3. **N3.** Test gaps: no test covers N1, or several `initial` dispatches at the same instant after rework. QA probed both: the same-instant re-reviews were flagged as intended, and the N1 case was not flagged, as described.

## Lead triage (round 3)

All round 3 findings are non-blocking, so no cycle was started. They are recorded as deferred in `summary.md`.
