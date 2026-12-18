# US-003 Checkpoint: Cross-Story Summary and Retro Evidence

**Date**: 2026-12-19 | **Status**: ACCEPTED by the owner on 2026-12-19, with the limitations below disclosed | **Risk**: Low

## What was delivered

- **Summary command.** `python scripts/factory_events.py summary [feature, story or file ...] [--output FILE]` aggregates existing story event records.
  - It reports the average, median and total for wall-clock time, Engineering, QA and Code Review passes, remediation cycles, check time, full-suite runs, owner interventions and owner waiting.
  - It also lists rework reasons, remediation frequency and a row per story.
  - Missing values are counted as unknown and left out of the averages. They are never treated as zero.
  - It only reads event files, and refuses to write over an event record or execution report.
- **Factory Retro.** One paragraph lets retrospectives cite execution reports, event records and summary output as recorded evidence. Unknown values stay unknown, and redundancy flags stay candidates. Retro still creates no analytics.
- **Roadmap.** Two proposals, each needing separate owner approval:
  - Carry the risk tiers, the three-repair-cycle limit and the QA and review timing rule into the shared policy that installed applications receive.
  - Check the installer "Next steps" text seen on a Claude-only install. The cause has not been investigated.

## Evidence

- **Full suite (QA):** 879 run, failures=2, errors=1, skipped=7, the same environmental failures as the baseline. After it, two small changes were made to `summary`: the output guard and one disclosure sentence. The focused tests then passed (118, exit 0). The full suite was not rerun.
- **Packaging (QA):** `test_public_distribution` passed 60 tests in a copy whose path has no spaces, before those two changes.
- **QA:** PASS, then PASS on the focused recheck. See [qa.md](qa.md).
- **Code Review:** PASS, then PASS on the focused re-review. See [review.md](review.md).
- **Governance:** the constitution, shared policy and Spec Kit templates are unchanged.

## Limitations

- **This repository has no story records at the standard path yet**, so `summary` with no arguments reports that nothing was found. US-001 to US-003 were built before analytics was recording here.
- Stories still in progress are included in the averages. The summary says so.
- A checkpoint and its resume each count as one owner intervention, so one pause counts as two.
- The summary writes through a temporary file named `<output>.tmp`. An existing file with exactly that name would be lost. Standard event records and reports are never at risk.
- Factory Retro was checked by its text only. No live retrospective was run.
