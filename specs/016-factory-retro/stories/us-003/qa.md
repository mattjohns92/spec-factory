# US-003 QA — Partial

**Feature:** 016 — Factory Retrospective Skill  
**Story:** US-003 — Make the skill available in application repositories  
**Approved guide:** `quickstart.md`  
**QA verifier:** QA Engineer (configured model requested: `gpt-6-luna`; actual model not exposed)  
**Verdict:** **PARTIAL** — distribution and automated checks passed; live installation and invocation remain blocked.

## Criteria status

| Criterion | Status | Evidence |
|---|---|---|
| FR-001 / US-003 scenario 1 / SC-001: install and invoke in a supported application repository | Partial | Package, installer, readiness, and fixture-install checks passed. Live installation and Copilot discovery/invocation were not demonstrated. |
| US-003 scenarios 2–3 / SC-005: invocation adds only a report and does not overwrite existing content | Not verified live | Installer-conflict tests passed, but no retrospective report or report-collision run was performed. |

## Checks and evidence

| Check | Expected | Actual result |
|---|---|---|
| `python -m unittest tests.unit.test_installer tests.unit.test_readiness_check tests.unit.test_public_package` | Installer, readiness, and package tests pass | **PASS**, exit 0; 215 tests, 6 skipped. The output included `error: --root must be an existing directory` from a negative-test case; the suite passed. Skip names/reasons were not captured in the test summary. |
| `python -m unittest tests.integration.test_public_distribution tests.integration.test_install_workflow` | Distribution and install-workflow tests pass | **PASS**, exit 0; 75 tests. Archive tests cover wheel/sdist skill membership and parity; the install fixture checks installed asset bytes against source. |
| `python -m unittest tests.unit.test_factory_retro_skill` | Existing skill-content tests pass | **PASS**, exit 0; 13 tests. This does not verify live Copilot behavior. |
| Parse `pyproject.toml` with Python `tomllib` | Valid TOML | **PASS**, exit 0; output: `pyproject.toml: valid TOML`. |
| `git diff --check` on the US-003 implementation paths | No whitespace errors | **PASS**, exit 0; no output. |
| Compare SHA-256 for source/bundled `factory-retro/SKILL.md` and readiness scripts | Each source/bundle pair matches | **PASS**. Skill hash: `E1E0FEBFEC997A4934A8737D88AB1165C5EDCB9C977F5E637695F2F9FF86D5A5`; readiness-script hash: `B3EA0EE766910249888ED0CFD036FBF3014C5247844319B08EF2323AF12E104D`. |
| Read-only installer preview against `test-app/` | Preview succeeds for a supported project root without writing | **BLOCKED**, exit 2. `test-app/.git` and `test-app/.specify` are absent; the installer refused because `test-app` is inside the Factory checkout rather than a Git project root. Output stated `No project changes were made.` `git status --short -- test-app` showed the same pre-existing `README.md` and `app.py` modifications before and after. |

The preview command was:

```powershell
$env:PYTHONPATH='src'
python -m specfactory init --target 'C:\Users\matt\OneDrive\Desktop\Apps\spec-factory\test-app' --dry-run
```

The installer reported: `Refused: ...\test-app is not the Git project root (the root is ...\spec-factory); use --target with the root. No project changes were made.`

QA inspected the approved US-003 criteria, plan, task list, guide, and the scoped implementation diff. No implementation defect was found in the checks performed. A first source/bundle comparison command failed with a PowerShell quoting `SyntaxError` (exit 1); a hash-based comparison then passed. This was a command-quoting failure, not a product test failure.

## Post-review correction recheck

The readiness success message was corrected in the root and bundled scripts to name all three validated skills, and a focused test now asserts that message. The independent QA recheck returned **PASS for this correction**:

| Check | Expected | Actual result |
|---|---|---|
| `python -m unittest tests.unit.test_readiness_check.ReadinessCheckTests.test_ready_with_limitations tests.unit.test_readiness_check.ReadinessCheckTests.test_factory_retro_skill_is_managed_and_must_have_valid_metadata` | The targeted readiness checks pass | **PASS**, exit 0; 2 tests passed. |
| `python -m unittest tests.unit.test_public_package.BundledAssetTests.test_bundled_copies_match_the_accepted_sources` | The bundled copies match their accepted sources | **PASS**, exit 0; 1 test passed. |
| Compare root and bundled readiness-script SHA-256 hashes and bytes | Both copies are identical | **PASS**, exit 0; hashes matched at `8EFF86A589FE725FEEB0D70BC722C5CDB4A8CE4F51477D277D215C0BD870645F`; byte comparison was `True`. |
| `git diff --check -- scripts/check_factory_readiness.py src/specfactory/assets/scripts/check_factory_readiness.py tests/unit/test_readiness_check.py` | No whitespace errors | **PASS**, exit 0; no output. |

The correction recheck does not change the overall **PARTIAL** story verdict because T019 remains blocked. The actual model for the recheck was not exposed; the configured request was `gpt-6-luna`.

## Skipped and limitations

- Live installation, Copilot skill discovery, normal `/factory-retro` invocation, repository before/after comparison, and sentinel collision exercise were not performed.
- No evidence exists that a report was created, only one Markdown report was added, or an existing report remained byte-for-byte unchanged.
- No Git initialization, test-app modification, dependency installation, or installer-gate bypass was attempted.
- Tests ran against the current tree. No pre-change test run or supported installed-application baseline was available.
- The source and bundled skill files pre-existed this story and were not edited; current byte parity was verified.

**Acceptance impact:** The code/package portions are verified, but live installation, discoverability, invocation, and report non-overwrite behavior remain unverified. US-003 is **not ready for owner acceptance** on current evidence.
