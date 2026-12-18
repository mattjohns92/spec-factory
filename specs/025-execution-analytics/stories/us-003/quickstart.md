# US-003 Quickstart: Summary across stories

1. In an application with at least two stories that have an `execution-events.jsonl`, run `python scripts/factory_events.py summary`.
2. Check the averages and medians against the individual execution reports. Measures a story lacks should appear in the Unknown column, not as zero.
3. Run it for one feature: `python scripts/factory_events.py summary <feature-folder-name>`.
4. Save it with `--output docs/factory-summary.md`. The `docs` folder must already exist. Pointing `--output` at a story's event file is refused.
5. Optional: run `/factory-retro` and check that it cites the execution report as recorded evidence.
