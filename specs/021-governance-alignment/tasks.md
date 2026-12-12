# Tasks: Governance and Workflow Alignment

**Input**: Approved [spec.md](spec.md) and [plan.md](plan.md). There is one story, and the Lead continues it to readiness for owner acceptance.

## Phase 1: User Story 1 - Factory Lead owns story delivery (P1)

- [X] T001 [US1] Amend `.specify/memory/constitution.md` to 3.0.0 (still a draft) with the approved wording; update `tests/unit/test_constitution_governance.py`.
- [X] T002 [US1] Update `factory-source/shared/factory-policy.md` and `factory-source/shared/skills/factory-handoff/SKILL.md`; run `scripts/generate_provider_assets.py`; copy the generated outputs to the root `.claude/` and `.github/` copies.
- [X] T003 [US1] Update the Factory Lead in `src/specfactory/assets/` and the root (Copilot and Claude).
- [X] T004 [US1] Add one sentence each to the QA and Engineer agents (Copilot and Claude, root and packaged).
- [X] T005 [US1] Update the affected wording tests and add one guard for the continuation and readiness-with-limitations wording; run the full `unittest` suite.
- [X] T006 [US1] Formal QA and Code Review (in parallel; the reviewer gets the actual diff and the gate-preservation mapping); targeted remediation; owner acceptance checkpoint.

## Deferred (owner decision D4)

Factory Retro improvement; finding-classification simplification; stale `docs/development/constitution-draft.md`.
