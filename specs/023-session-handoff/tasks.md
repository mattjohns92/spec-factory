# Tasks: Session Handoff and Context Continuity

**Input**: Approved [spec.md](spec.md) and [plan.md](plan.md). There is one story.

## Phase 1: User Story 1 - Hand off a session and resume it elsewhere (P1)

- [X] T001 [US1] Write `factory-source/shared/skills/factory-session-handoff/SKILL.md` (FR-001 to FR-007, FR-010, FR-012).
- [X] T002 [US1] Add the skill to `scripts/generate_provider_assets.py`, run it, and copy the generated skill to the root `.github/skills/` and `.claude/skills/`.
- [X] T003 [US1] Add the approved paragraph to the Factory Lead profiles (Copilot and Claude, root and packaged) (FR-008, FR-009, FR-012).
- [X] T004 [US1] Register the skill in `src/specfactory/bundle.py`, `pyproject.toml`, `scripts/check_factory_readiness.py` and `scripts/validate_specialist_profiles.py`, with the packaged script copies (FR-011).
- [X] T005 [US1] Add `tests/unit/test_session_handoff_skill.py` and update the existing file lists, fixtures and counts.
- [X] T006 [US1] Add the README section on creating, resuming and sharing a handoff.
- [X] T007 [US1] Run the focused tests and the full suite, and compare with the baseline. 764 tests pass, 7 skipped; the baseline had 750 tests and the same 7 skipped.
- [X] T008 [US1] Run the representative create-and-resume scenario against `test-app/` (SC-001, SC-002, SC-003, SC-005).
- [X] T009 [US1] Formal QA and Code Review, then targeted remediation. QA PASS WITH LIMITATIONS; Code Review PASS WITH NOTES after corrections, and the last note (README wording) was applied as the reviewer wrote it. No blocking findings remain. A live Copilot session is unverified.
- [X] T010 [US1] Owner acceptance checkpoint. The owner explicitly accepted the story on 2026-12-15, with the disclosed limitations.
