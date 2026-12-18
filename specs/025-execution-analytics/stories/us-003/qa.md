# US-003 QA Record

**Date**: 2026-12-19 | **Final verdict**: PASS (QA Engineer, independent context)

1. **Formal QA: PASS.**
   - The final-state full suite matched the baseline, and the packaging tests passed 60 of 60 in a copy without spaces in its path.
   - Stories built with the real `record` and `run` commands gave correct averages, medians (odd and even counts), totals and unknown counts. Values matched each story's own report.
   - Duplicate targets and duplicate event ids were counted once. Malformed input gave a warning and exit 0. Event files were unchanged.
   - The Retro copies match the generator output. Governance files are unchanged.
   - F1 (Minor): `--output` could replace an event record.
2. **Focused recheck: PASS.**
   - Ten refusal cases, including mixed case, `..` paths, a renamed input and a trailing dot, left every file byte-identical.
   - Writing to a new file or another existing file still works.
   - N1 (Low): an input file named exactly `<output>.tmp` is lost. Accepted as a limitation.

**Not checked:** a live Factory Retro run, symlink outputs, and platforms other than Windows.
