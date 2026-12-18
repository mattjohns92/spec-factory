# US-001 Quickstart: Execution report for a story

1. Install or refresh Software Factory in an application repository: `specfactory install` for a new installation, or `specfactory refresh` for an existing one. Confirm that `scripts/factory_events.py` is present.
2. Ask Factory Lead to deliver a small approved story as usual. Do not mention analytics.
3. When Lead presents the story checkpoint, open `specs/<feature>/stories/<us-nnn>/execution-report.md`. The checkpoint summary links to it.
4. Check the report:
   - It has sections A-G.
   - Each specialist that worked on the story appears with its invocation count and measured time.
   - Check runs are listed with their class, duration and exit status.
   - Unknown values are labelled as unknown, not estimated.
5. Compare the report with `execution-events.jsonl` in the same folder. Every count and duration should trace to an event there.
6. Optional failure check: in a disposable copy, make `scripts/factory_events.py` raise an error. Then run a story. The story should still reach the checkpoint, and Lead should state that analytics were not recorded.
7. When you accept the story, Lead records `story-end`. Any check run after that goes to `.factory/analytics/unassigned.jsonl` instead of the story's events.
