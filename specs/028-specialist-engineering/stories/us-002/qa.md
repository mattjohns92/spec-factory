# QA: US-002 Reports show whether this helps

**Verdict**: Pass after one focused re-check; no open blocking findings (independent QA Engineer, read-only, 2026-12-28)

- All five acceptance scenarios, FR-016 and SC-004 pass. Reports and summaries from QA's own four-story record matched hand calculations, including overlaps, an interruption and a dispatch without a return.
- Compared with v0.8.0, seven fixtures (report and summary) and the eight real story records in this repository (report) have no changed or removed line. Additions are new lines and two appended columns.
- `--purpose integration` and `--found-by` work from the command line; a misplaced or empty finder never fails a command.
- Hook timing was checked with simulated payloads only.

| Finding | Severity | Disposition |
| --- | --- | --- |
| F1 No check time for Engineering as a whole | Blocking | Fixed: "All Engineering" row; re-checked |
| F2 A list or object as `purpose` stopped the report (an empty one did not in v0.8.0) | Non-blocking | Fixed: ignored on load; re-checked |
| F3 Other malformed fields (`class`, `command`, `reason`) can stop a report, with a warning | Non-blocking, in v0.8.0 too | Not changed |
| F4 `Factory Frontend Engineer` is not recognised as a role name | Cosmetic | Not changed; the delivered agent names are recognised |
| N1 Partial check time is marked in the report, but partial Engineering time and the summary are not | Non-blocking | Not changed; the unknown rows are listed above the total |
| N2 The summary shows integration time as unknown for stories with no integration work | Non-blocking | Not changed; the integration dispatch count beside it is 0 |
