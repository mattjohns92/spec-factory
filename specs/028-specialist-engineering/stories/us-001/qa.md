# QA: US-001 The right Engineer with the right expertise

**Verdict**: Pass with limitations; no blocking findings (independent QA Engineer, read-only, 2026-12-28)
**Level**: story verification, before the remediation. The corrections were then covered by the affected tests listed in [summary.md](summary.md).

- All ten acceptance scenarios, FR-001 to FR-015, FR-017, SC-001 to SC-003 and SC-005 pass. Scenarios about how Lead and Engineers behave are verified as delivered text only.
- `validate_specialist_profiles.py`, `specialist_models.py status` and `check_factory_readiness.py` exit 0. Focused modules: 62 and 210 tests pass.
- Fresh installs (claude, copilot, both) and v0.8.0 refreshes were exercised: accepted, declined, with a customised Engineer profile, and with user files already at new paths. User files, constitution, settings and preferences were unchanged. The driver skips the Spec Kit prerequisite check.
- Invalid roles in model preferences fail with a clear error.

| Finding | Severity | Disposition |
| --- | --- | --- |
| N1 A small one-sided change matched two bullets | Minor | Fixed: specialists take "substantial work" |
| N2 A `model` line in the Engineer profile is not inherited | Minor | Documented in README |
| N3 The specialist-choice pointer sat after character 30,000 of the Copilot Lead profile | Minor | Fixed: moved to the second section |
| N4 "Engineering passes" counts only `engineer` | Information | US-002 (T010) |
