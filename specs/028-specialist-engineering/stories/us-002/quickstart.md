# US-002 Acceptance Guide: Reports show whether this helps

1. Open `specs/028-specialist-engineering/stories/us-002/execution-report.md`, section C. It has an Engineering table by role, a line of Engineering time split by purpose, and remediation cycles by the role that found the problem.
2. Run `python scripts/factory_events.py summary`. The table includes "Specialist Engineering passes" and "Engineering time". Older stories without the information show "not recorded" or "unknown", never an estimate.
3. Run `python -m unittest tests.unit.test_engineering_roles`. The analytics tests check a story built by all three Engineers against exact expected values.

After release, compare the next three to five application stories with the baseline in the specification (42 remediation cycles in 19 stories).
