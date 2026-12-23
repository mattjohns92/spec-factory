# US-002 Code Review

**Reviewer**: Code Reviewer (read-only, no commands run). **Date**: 2026-12-24.
**Reviewed**: the working-tree diff against the accepted US-001 tree (12 files), the new fixture `tests/fixtures/analytics/focused-and-broad.jsonl`, the changed regions and helpers of `scripts/factory_events.py`, `spec.md`, `plan.md` and `tasks.md`.

## Verdict (first review)

No blocking finding. The change meets FR-015 to FR-018, D1 option A and FR-021 as far as a read-only review can establish. QA evidence was not yet available at the time of the review.

## Confirmed by reading

- The two script copies had the same Git blob hash in the diff and identical hunks.
- D1 option A: a run is broad only when it is a derived whole-suite test run that is expensive by class or by duration. The existing `expensive` expression is untouched, so the section F redundancy flags are unchanged.
- Each check gets exactly one group, so focused, broad and other always add up to the total, and the group times add up to the measured time.
- Missing duration, role, exit status, and a non-string or blank reason are handled without a crash; empty groups involve no division.
- The "what followed" slicing, the five-name bound and the "and N more" count are correct.
- Every pinned fixture and boundary figure was recomputed by hand and matches (59,999 ms is other, 60,000 ms is broad).
- Recording happens after the child exits, inside the existing error handling, so it cannot change output or exit status. Redaction precedes clipping. `--reason` alone keeps class and role. Arguments after `--` never reach the parser.
- The three changed assertions only insert the three new column values; existing values are intact.
- The instruction sentence and README are accurate, metadata only, with no numeric threshold in the instructions.
- No new store, service, gate, cap or framework.

## Findings (all non-blocking)

| # | Finding | Severity |
| --- | --- | --- |
| 1 | An unquoted multi-word reason is silently cut to its first word (`run --class e2e --reason shared authentication change -- ...` stores "shared"). Documented examples are quoted. | Low |
| 2 | A reason starting with `-` and containing no space is dropped without a warning; a reason of exactly `--` splits the command early. | Low |
| 3 | `--r` is now ambiguous between `--role` and `--reason` and falls back to class unknown with a warning. Every documented invocation spells `--role` in full. | Low |
| 4 | For a story whose only checks have unknown scope, the report line shows focused 0 and broad 0 where the summary shows unknown. It follows the existing precedent, and the adjacent text says unknown-scope runs count as other. | Low |
| 5 | Reason redaction and Markdown escaping equal those of the existing `--summary` and `--outcome`: home-directory paths, short secrets such as `password=...`, backticks and inline HTML are not covered. This matches the plan ("like existing summaries"). | Low |
| 6 | Small duplication: the class-or-duration test and the seconds helper are restated rather than shared with the existing `expensive` expression. | Optional |

## Evidence notes

- The summary should say why the two baseline line-ending failures are absent from the feature-completion run, so the comparison is not read as an improvement.
- `tests.integration.test_public_distribution` did not run in either the baseline or the feature-completion run; state it as a limitation, not as passed.

## Untested behaviour

Findings 1 to 3; `--reason=value` with a non-empty value; a reason containing a newline or a home path; a whole-suite run with no duration and a non-expensive class; "what followed" with overlapping or equal timestamps; a failed check with no command field.

## Limitations

Read-only; test outcomes are the Engineer's reported evidence. The whole of the test module outside the diff was not read. Byte-identity rests on the blob hashes in the diff. Copilot runtime behaviour is unverified.

Lead's disposition is recorded in `summary.md`.
