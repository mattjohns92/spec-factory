# US-001 Code Review

## Round 1 (2026-12-22): independent, read-only, no commands run

**Verdict**: PASS WITH FINDINGS, 6 findings.

**Coverage**:
- FR-001 to FR-006 are met in all copies.
- The new rules are consistent with constitution IV.7.
- No scope crept into US-002.
- No path was found that reaches readiness without the broader checks.

### Findings and Lead triage

The reviewer labelled every finding non-blocking. Lead classified each one by its content against the approved criteria, as US-002 will require.

| ID | Finding | Origin | Reviewer label | Lead triage |
| --- | --- | --- | --- | --- |
| N1 | "Current" at readiness is not defined as "no older than the last code change it covers" (scenario 8). | introduced | non-blocking | Small item in files already being changed; folded into round 1. |
| N2 | Engineer text does not say that an intermediate part is not story completion. Scenario 1 depends only on Lead's wording. | introduced | non-blocking | **Blocking.** Scenario 1 and E2 are the core of the story. |
| N3 | The high-risk edge case is only implied, and its test duplicates another test. | introduced | non-blocking | Small; the spec edge case requires the guidance to say this. Folded in. |
| N4 | Claude Lead's "repeat only affected checks" lacks the "broader when justified" qualifier, and there is a stray line break. | existing / placement | non-blocking | Small; same file. Folded in. |
| N5 | The tests are brittle: the "continuously" word ban and a narrow cap regex. | introduced | non-blocking | Small; same test file. Folded in. |
| N6 | CRLF failures disappeared only because the files are now LF. | pre-existing, environmental | non-blocking | Deferred. Reported at the checkpoint, not as a fix. |

**Limitation noted by the reviewer**: there is no behavioural evidence for US-001 until T016 in US-002. US-001 behaviour must be reported as unverified at its checkpoint.

## Round 2 (2026-12-22): focused re-review of the round 1 corrections, read-only

**Verdict**: PASS WITH FINDINGS.

N2 (blocking) and N1, N3, N4 and N5 are resolved, and the fixes are consistent across every root and packaged copy, which the reviewer confirmed with matching blob hashes. The N2 sentence cannot be read as a cap or as letting the final part skip the broader checks. The reviewer found no regressions.

| ID | Finding | Reviewer label | Lead triage |
| --- | --- | --- | --- |
| R2-F1 | The full-suite result was older than the round 1 change. Four other test modules read the changed files and were not rerun. Scenario 8 therefore could not be met at readiness. | non-blocking (evidence gap) | **Required check.** Lead reran the full suite once on the remediated tree (see `summary.md`). No code change was needed. |
| R2-F2 | The cap-detection regex only covers sentences that mention "full suite". | non-blocking | Deferred as optional. Positive "nothing caps" assertions already cover FR-006 in every copy. |
| R2-F3 | Two over-long lines in the Claude Engineer and Lead copies. | non-blocking | Deferred as cosmetic. |
