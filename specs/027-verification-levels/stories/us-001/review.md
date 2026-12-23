# US-001 Code Review

**Reviewer**: Code Reviewer (read-only, no commands run). **Date**: 2026-12-24.
**Reviewed**: the full working-tree diff against `21c9598` (27 files), `spec.md`, `plan.md`, `tasks.md`, the packaged Claude Engineer and QA files in full, and the relevant parts of the Lead, Reviewer and test files.

## Verdict (first review)

No blocking defect in the diff. The wording meets FR-001 to FR-014 and FR-019 to FR-021, the copies are consistent, and the scope matches the plan (no agent, gate, document, cap, framework or constitution change, and no US-002 work).

At the time of this review the installed check (T010) and the QA verdict were not yet available, so the reviewer did not call the story ready: SC-002, SC-003 and SC-005 rest on them.

## Findings (all non-blocking as reported)

| # | Finding | Severity | Requirement |
| --- | --- | --- | --- |
| N1 | Engineer has no role sentence allowing it to broaden beyond the assigned scope outside remediation; "Follow the verification level and scope stated in the assignment" could be read as binding when a risk appears mid-story. The policy rule still governs. | Low to medium | Scenarios 7 and 8, FR-007 |
| N2 | Lead Decision 2's "qa.md says whether QA relied on that evidence or re-ran it" has no sentence in the QA or Lead copies. FR-005 is met through `summary.md`. | Low | Plan, Lead Decision 2 |
| N3 | The Lead release sentence says "owner authorization", weaker than the "explicit" wording used elsewhere. | Low | FR-006 |
| N4 | "Approved requirements" is not named among the things that prevail; covered in practice by "removes a required check" and "evidence for every approved acceptance criterion". | Low | FR-008, scenario 9 |
| N5 | FR-013's "no new framework, test configuration changed only as authorised work" is not in the Engineer text; covered by the existing "do not install dependencies or expand the assignment". | Low | FR-013 |
| N6 | Some tests are weaker than their names: the per-feature cap test compiles its own regex; the cap pattern is duplicated three times; the end-of-feature pattern misses some phrasings; the six-assignment fixture mostly repeats phrases asserted elsewhere. | Low | Plan, tests |
| N7 | The "0 failures" full-suite result depends on working-tree line endings (four policy files are LF after regeneration; git will convert them). Report as state-dependent, not fixed. | Low, evidence quality | Verification |
| N8 | The pre-existing `setUpModule` error means `tests.integration.test_public_distribution` did not run, so the packaged-distribution path rests on the installed check. | Evidence gap | FR-019 |

## Failure-case review

- Skipping a suite a story needs: guarded by the risk list, the override clause, "removes a required check" and evidence for every criterion; N1 is the residual gap.
- Deferring a failure: no sentence permits it.
- Every suite for every story: no remaining sentence implies it; the seven replaced 026 phrases are gone and asserted absent.
- Silent omission of feature-completion verification: covered by Lead naming it, both `summary.md` branches and the not-ready clause.
- Ambiguity noted: after a small remediation following the feature-completion run, the currency rule could be read as requiring a full rerun or not; the safe reading costs time, not safety.

## Tests against 026

Replaced assertions are equal or stronger. One 026 assertion has no direct successor ("ask for the broader checks the project and story require in the final part"), as intended by the plan. No other 026 assertion is lost.

## Limitations

Read-only; relied on Engineer's reported results. Line endings and byte identity were inferred from blob hashes in the diff. Not every root copy was re-read in full where the hashes matched. Mutation resistance of the new assertions is untested.

Lead's disposition of N1 to N8 is recorded in `summary.md`.
