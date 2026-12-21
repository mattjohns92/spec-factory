# US-001 QA

## Round 1 (2026-12-22): independent QA, read-only

**Verdict**: PASS for the scope that can be verified statically. No blocking findings.

**Tree**: `c5ca812` plus 18 uncommitted files.

### Checks

| # | Check | Command or action | Result |
| --- | --- | --- | --- |
| 1 | Change is limited to US-001 | `git diff --stat`, `git diff`, `git status --porcelain` | PASS. 18 files, +248/−26. No scripts, skills, bundle or UX files changed. |
| 2 | Root and packaged copies agree | `diff` with CR stripped for 8 pairs, compared with HEAD | PASS. New text is identical. Existing intentional differences are unchanged, including the root Copilot Lead. |
| 3 | Quickstart step 1: wording in both providers | Read Engineer, Lead, QA and policy, root and packaged | PASS. All 10 expected elements are present. |
| 4 | Quickstart step 2: no "run everything" phrasing | `grep -rniE "continuously\|all suites\|every suite\|after each (task\|part)"` (exit 0) | PASS. The only hits are a prohibition and the retained "rather than stopping after each task". |
| 5 | FR-001 to FR-006 | Static inspection | PASS, all six. |
| 6 | "once when the coherent story is complete" does not read as a cap | Read the full paragraph | PASS. The no-cap sentence and the project-rule sentence follow it. |
| 7 | Edge and negative wording, and existing blocking-defect wording | `grep` across the 4 Lead copies and the policy | PASS |
| 8 | Focused tests | `factory_events.py run --class focused-unit -- python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_provider_asset_generation tests.unit.test_public_package` | Exit 0. 89 tests, OK. |
| 9 | Engineer's CRLF explanation | `git config core.autocrlf` returned `true`; `git ls-files --eol`; byte comparison of the generator output | Confirmed. The 2 baseline failures would reappear after an autocrlf checkout. They are environmental and pre-existing. |
| 10 | Full suite | Not rerun. QA relied on the Engineer's run on the same unchanged tree. | Engineer result: 888 tests, 0 failures, 1 environmental error, 7 skipped. No new failure against the baseline. |

### Findings

- **F1** (non-blocking, existing wording): Claude Lead's "After corrections, repeat only affected checks" reads tighter than the new sentence next to it. Addressed in round 1 remediation (see review N4).
- **F2** (non-blocking, pre-existing environmental): the CRLF fragility in the policy-output consistency test. Deferred.

### Not performed

- Quickstart steps 3 to 9, which exercise live agent behaviour. These are planned for T016 in US-002.
- No Claude Code or Copilot runtime was exercised.
