# Tasks: Factory Execution Analytics and Test Efficiency

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

Each story stops at its own owner-acceptance checkpoint. Mark a task complete only after its result is inspected.

## US-001 - Automatic execution report for every story

- [X] T001 Record the worktree and full-suite baseline
- [X] T002 Write `scripts/factory_events.py` (root and packaged) with `record`, `run` and `report`: event format, story key and `.factory/analytics/active-story.json` (self-ignoring; plan path corrected during implementation), unassigned fallback, redaction, tree fingerprint, count parsers, fail-safe behaviour and exit passthrough
- [X] T003 Add the Lead recording points and the readiness report to both Lead profiles, root and packaged; add the Claude story-record parity paragraph
- [X] T004 Add the check-runner sentence to the Engineer and QA profiles for both providers, root and packaged
- [X] T005 Register the script in `bundle.py`, the readiness check, both `pyproject.toml` allowlists and the older-manifest optional set
- [X] T006 Add unit tests for recorder, runner and report, including the failure cases in the plan, and install, refresh and package tests
- [X] T007 Update the README
- [X] T008 Run the full suite and compare it with the baseline
- [X] T009 Live run: install the built package into a disposable `test-app/` copy and run one small story through Claude Code Lead; repeat with the recorder broken; measure overhead
- [X] T010 Complete QA and Code Review, correct findings and record the checkpoint in `stories/us-001/`

## US-002 - Native provider timing where supported

- [X] T011 Live capability probe on each available provider in a disposable `test-app/` copy
- [X] T012 Add the `hook` subcommand, the Copilot hook file and the Claude adapter chosen from T011, and register them
- [X] T013 Add install, refresh, existing-settings, double-counting and failure-case tests
- [X] T014 Complete QA and Code Review, correct findings and record the checkpoint

## US-003 - Cross-story summary and retro evidence

- [X] T015 Add the `summary` subcommand and fixtures
- [X] T016 Add the Factory Retro compatibility paragraph and generate provider copies
- [X] T017 Add the ROADMAP recommendation for the risk-tier, repair-limit and QA-timing policy summary
- [X] T018 Complete QA and Code Review, correct findings and record the checkpoint
