# Implementation Plan: Factory Efficiency Optimisation and Retrospective Intelligence

**Branch**: none (work on the `main` checkout, as in Feature 025) | **Date**: 2026-12-22 | **Spec**: [spec.md](spec.md)
**Status**: Plan approved by the owner on 2026-12-22, with D1 = Option B (neutralised fixtures) and D2 = High tier for US-001 and US-002. Specification approved 2026-12-22 (Option A for browser tooling).

## Summary

The work is a set of targeted corrections to existing assets. There are no new agents, gates, services or storage.

- **Shared policy.** The common rules go into the shared policy, generated identically for both providers:
  - staged verification;
  - no cap on full suites;
  - project rules prevail;
  - severity decides whether a finding blocks;
  - non-blocking findings never start a cycle.
- **Role files.** The Lead, Engineer, QA, Code Reviewer and UX skill files get short role-specific sentences. Existing conflicting wording is replaced, notably Engineer's "Run relevant local checks continuously" and Lead's origin-only triage rule.
- **Scripts.** Two scripts change:
  - `factory_events.py` (US-004), for analytics accuracy;
  - `check_factory_readiness.py` (FR-015), for a read-only browser-tools detection line.
- **Retro.** `factory-retro` is rewritten for multi-story analysis and uses the existing read-only `summary` command, with no new code.

## UX Applicability

**Decision: not applicable.** The outputs are agent instructions, Markdown reports and terminal readiness text, and no screen or user workflow changes. No UX design or UX review is created for this feature.

## Risk Tier

Constitution VII.3 treats changes to verification rules as high risk, and IV.2 says the higher tier applies when uncertain. This supersedes the spec assumption that instruction changes are low risk.

- **US-001: High.** Verification rules.
- **US-002: High.** Acceptance, triage and readiness rules.
- **US-003: Low.** Read-only skill.
- **US-004: Medium.** Recorder and report logic.

For US-001 and US-002, the high tier adds explicit failure-case review and regression tests. The failure cases are:

- a planted blocking defect is still remediated;
- a project rule requiring full suites prevails;
- a high-risk story keeps its broader checks;
- PASS WITH FINDINGS with a substantive defect is still treated as blocking;
- a finding with no severity is classified by Lead, and is blocking when Lead is unsure.

Owner authorisation for the high tier is part of plan approval.

## Technical Context

- **Language:** Python 3 (scripts and tests), plus Markdown instruction assets.
- **Tests:**
  - `python -m unittest discover -s tests -t .`;
  - focused modules: `tests.unit.test_factory_events`, `test_readiness_check`, `test_factory_retro_skill`, `test_ux_engineering`, `test_provider_asset_generation`, `test_public_package`, `test_story_delivery_profiles`.
- **Sources and generated copies:**
  - Shared policy and skills are edited in `factory-source/shared/`, then generated with `python scripts/generate_provider_assets.py` into `src/specfactory/assets/{.claude,.github}`. The generated outputs are then copied to this repo's root `.claude/` and `.github/`; tests require these to be identical.
  - Agent profiles are hand-maintained, with four copies per role: packaged and root, for Claude and Copilot. Root `.github/agents/factory-lead.agent.md` intentionally differs from the packaged copy, so equivalent edits are made by hand and never copied.
  - Scripts: root `scripts/factory_events.py` and `scripts/check_factory_readiness.py` are the sources. They are copied byte-identically to `src/specfactory/assets/scripts/`.
- **Unchanged:** `bundle.py`, `refresh.py`, the installer, upgrade, validator and `pyproject.toml` allowlists. `BUNDLE_VERSION` stays as it is; the release is out of scope.
- **Size limits:** UX skills must stay under 5,500 characters and the root `ux-designer.md` under 3,200; it is currently 3,105. UX changes therefore go into the skills, not the UX Designer profile.

## Lead Decisions (within the approved spec)

1. **Meaning of "introduced regression".** In FR-010 it means previously working behaviour that the story broke, not any defect in new code. Origin decides ownership; severity decides whether a finding blocks.
2. **Reconciling FR-014 and FR-016.** Lead checks the readiness browser-tools line before the first browser-dependent UX review. If the tools are not configured, Lead tells the owner once and dispatches the review once as a declared LIMITED review, with the cause stated. There is no surprise LIMITED result and no re-dispatch through another agent.
3. **Long-interval threshold.** An unmarked dispatch-to-return interval over 4 hours (`LONG_INTERVAL_SECONDS`) is flagged as possibly including waiting. Its value is not changed.
4. **Concurrent check time.** It is reported as a "check runs overlapping" row, which supports E4. The `summary` command gains "whole-suite test runs (derived)" and "E2E runs". There is no `report --stdout`; the retro uses `summary`.
5. **Finding labels on Copilot.** Copilot's QA and Code Reviewer profiles already have an "acceptance impact" field. It is defined as blocking or non-blocking with a one-line reason, rather than adding a new field.
6. **Story order.** Stories are delivered in spec priority order: US-001, then US-002 (same files), then US-003, then US-004.

## Changes by Story

### US-001: Risk-based verification (FR-001 to FR-006)
- **Engineer, all four copies:**
  - Replace "Run relevant local checks continuously while developing" with the staged approach:
    - focused checks while implementing;
    - the broader required verification once at completion, on the delivered tree;
    - affected checks plus regression coverage during remediation, with broader suites only when justified and the justification stated;
    - every required result current at readiness.
  - Add: investigate or narrow a failing check before rerunning it unchanged (one deliberate flakiness rerun is fine).
  - Add: run expensive suites one at a time unless the project permits parallel runs.
  - The handoff states which checks ran, on what code state, and why a broader suite was or was not run.
  - Keep "deliver the coherent assigned story".
- **Lead, both providers:** Engineer assignments state the verification scope. Intermediate parts are treated as intermediate, and Lead does not ask for every suite by default.
- **QA, both providers:** for broad suites, rely on current Engineer evidence for the same tree. Rerun only on doubt, a changed tree or a project requirement. Always verify the acceptance scenarios independently.
- **Shared policy:** one bullet stating the staged approach, that there is no full-suite cap or removal of required checks, and that stronger project or constitution rules prevail.
- **Tests:** phrase tests across all four copies and the policy; "continuously" and "all suites" absent; asset consistency.

### US-002: First-pass quality, triage and UX verification (FR-007 to FR-016)
- **Engineer, all four copies:** proportionate interaction checks before the first formal handoff. They cover whichever of these apply:
  - navigation and browser history;
  - validation and errors;
  - unsaved changes and destructive confirmations;
  - state preservation;
  - loading, failure and recovery;
  - keyboard and focus;
  - behavioural criteria.

  The checks use the running app or existing browser tests. Engineer reports each expectation as exercised or not. There is no fixed checklist for trivial changes and no QA step.
- **`factory-ux-design`:** a new result heading, "Acceptance-critical interaction expectations". The Lead UX paragraph, both providers, records them in `plan.md` and passes them to Engineer.
- **QA and Code Reviewer:**
  - Claude: label each finding blocking or non-blocking with a one-line reason.
  - Copilot: the "acceptance impact" field is defined the same way. The Copilot reviewer's "Flag introduced regressions for correction" wording is aligned.
- **`factory-ux-review`:**
  - Critical and Major findings are blocking. Minor and Enhancement findings are non-blocking unless they fail an approved criterion.
  - Re-reviews cover the affected tasks. New suggestions are non-blocking unless critical or major.
- **Lead, both providers:**
  - the severity-and-origin triage rule (FR-010);
  - one consolidated remediation, with small non-blocking items allowed only in files already being changed, and a stop when only non-blocking items remain (FR-011);
  - deferred items recorded in `summary.md` and listed at the checkpoint (FR-012).

  The Copilot paragraph that routes deferred findings to `docs/known-issues.md` is narrowed to unrelated pre-existing defects. The browser-path rule is Lead Decision 2.
- **`check_factory_readiness.py`, new `browser-tools` check:**
  - Runs per installed provider that has a UX Designer. It is read-only and starts nothing.
  - Claude: looks for `mcpServers.playwright` in `.mcp.json`. It reads `.claude/settings*.json` for disabled or approved server lists.
  - Copilot: looks for `servers.playwright` in `.vscode/mcp.json`, with a JSONC text fallback.
  - Status: configured gives INFO, with live availability unverified. Absent or malformed gives NOT VERIFIED, with opt-in setup text pointing to README "Browser Tools". The check never fails.
  - It never prints commands, arguments or `env` values. It does not read home-directory or user-level configuration, and says so.
- **README:** the "Browser Tools" section is updated to mention the readiness line.
- **Tests:**
  - phrase tests;
  - `tests/fixtures/triage_findings.md`;
  - readiness tests: absent, present, wrongly named, malformed, JSONC, disabled, planted `env` secret not printed, verdict unchanged, no writes.

### US-003: Multi-story Factory Retro (FR-017 to FR-021)
- **Rewrite** `factory-source/shared/skills/factory-retro/SKILL.md`. It stays manual and read-only except for the new report.
- **Default (no arguments):** discover the `specs/*/stories/*/` records in the repo, plus the current session.
- **Arguments:** name story directories, event files, feature folders or repository roots. Records in other repositories are read only.
- **Commands:** use `python scripts/factory_events.py summary <paths>` and direct reads. Never run `report`, `summary --output`, `record`, `run` or `hook`.
- **Report:**
  - sources and staleness;
  - limitations;
  - the seven questions answered;
  - separate Instrumentation findings and Execution inefficiencies;
  - for each finding: priority, evidence and story, impact, cause with uncertainty, specific action and target file or instruction, measurable outcome, and recurring or one-off;
  - recommendations ranked by impact, confidence, cost and regression risk.
- Existing safeguards and destination rules are kept.
- **Tests:** update `tests/unit/test_factory_retro_skill.py`.

### US-004: Analytics accuracy (FR-022 to FR-027), `scripts/factory_events.py`
- **Interrupted returns:**
  - `record return ... --interrupted usage-limit|session-end|unknown` stores an optional `interrupted` field.
  - A bad value warns and is stored as `unknown`.
  - Older records are unaffected.
  - Lead recording paragraphs, both providers, document the flag.
- **Duration labels:** section A rows are labelled measured active, dispatch-to-return elapsed (with an interrupted note), waiting or interruption, cumulative checks, concurrent (specialists, and overlapping check runs) and unknown.
- **Long intervals:** unmarked intervals over 4 hours are flagged in sections B and F, with their values unchanged.
- **Derived check scope:**
  - `check_scope(command)` returns whole-suite, targeted or unknown.
  - Section D gets a derived-scope column beside the declared class. Disagreements are disclosed in sections D and G.
  - The equivalence key for reruns becomes the command (not class plus command).
  - "Full suites per pass" counts derived whole-suite test runs.

  These are behaviour changes; the affected tests are updated and the change is disclosed.
- **Missing telemetry:** Engineer or QA returns with zero runs give "check telemetry missing", not zero time. `summary` lists those stories.
- **Cycles and dispatches:** section C explains the difference between cycle and dispatch counts. A conflicting purpose is flagged, for example a repeat dispatch recorded as `initial` after a cycle.
- **Unrecognised events:** event types not recognised are counted as a limitation. Unknown fields are ignored.
- **Fixtures:** `tests/fixtures/analytics/` holds the three Lyniq records (see owner decision D1), a copy of US-005 marked as interrupted, and small planted fixtures.

  The assertions are:
  - the 12h 15m interval is flagged when unmarked and shown as interrupted elapsed when marked;
  - `npm run test:unit` is whole-suite;
  - US-005 is reported as missing check telemetry;
  - the identical-failure flag is kept;
  - 4/3 and 3/2 cycle and dispatch differences are explained;
  - the UX purpose conflict is flagged.

## Owner Decisions at Plan Approval (approved 2026-12-22: D1 Option B, D2 High)

- **D1: Lyniq fixtures in this public repository.** `github.com/mattjohns92/spec-factory` is public. The three event records include short summaries naming Lyniq features, for example "Research workspace", "backup v4" and "Claim status…", and one mentions the 49-file overwrite. They contain no secrets, credentials, paths or application data.
  - **A:** Commit the records verbatim.
  - **B (recommended):** Keep timings, roles, classes, commands, exit statuses, counts and severity words, but replace Lyniq-specific nouns in `summary` and `outcome`, and the feature names in story keys, with neutral wording. The retro acceptance run (US-003) still reads the real Lyniq files in place, read-only.
- **D2: Risk tier.** US-001 and US-002 are planned as **High** (see Risk Tier), not the Low the spec assumed. Approving the plan approves this.

## Verification

- **Baseline:** before any change, run `python -m unittest discover -s tests -t .` and record the counts. Known environmental failures from earlier features (CRLF comparisons, and the space in the repository path) are compared against the baseline, not counted as introduced.
- **During each story** (the same staged approach this feature introduces):
  - focused modules while developing;
  - asset generation and consistency tests after asset edits;
  - the full suite once at story completion;
  - affected tests only during remediation.
- **Representative installed check, done once in US-002 for both US-001 and US-002:**
  1. Install Factory v0.6.0 into a disposable copy of `test-app/` in the scratch directory, for both providers.
  2. Hash the constitution, `.claude/settings*.json`, `.github/copilot/*`, `.vscode/*` and `.mcp.json`.
  3. Refresh the copy to the new build.
  4. Compare the hashes (SC-007) and the readiness output.
  5. In Claude Code, run representative Lead, Engineer and QA assignments against the planted findings and changes in the quickstarts (SC-002 to SC-004).
  6. Report Copilot as unverified unless a runtime is available.
- **Retro (SC-005):** run on the three Lyniq records, read-only. Lyniq's git status and file hashes must be unchanged afterwards.
- **Analytics (SC-006):** fixture tests, plus regenerated reports in a scratch directory.
- **QA and Code Review:** each story gets QA and Code Review once its implementation is coherent, run in parallel. There is no UX review (not applicable).
- **SC-008:** a post-release evaluation over the next 3 to 5 application stories. It is not an acceptance gate.

## Constitution Check

- **I to III (authority, Spec Kit, delegation):** satisfied. The feature works through the existing Spec Kit artifacts, specialist delegation and approval gates. It adds no tracker or agent.
- **IV (evidence-based quality):**
  - IV.2: the tiers above apply, with failure-case review for the high-tier stories.
  - IV.5 and IV.6: no test is weakened and no check is removed. The guidance explicitly prevents capping full suites.
  - IV.7: the guidance is aligned with this principle and does not change it.
- **V (security):** the readiness check is read-only and never prints `env` values or commands. Fixture content is decided by the owner (D1).
- **VII.3 (high-risk changes):** verification and triage rules are changed under owner approval of this plan.
- **Application constitutions:** untouched, which SC-007 checks.

## Risks

- **Under-remediation:** a real defect could be labelled low. Mitigated by content-based classification, by treating unsure findings as blocking, and because the verdict label never decides.
- **Longer initial Engineering:** interaction checks may lengthen it. This trade-off is intended.
- **Sequential suites by default** could slow projects where parallel runs are safe. Projects can override. The cause of E4 is only suspected.
- **Report output changes:** the derived-scope and rerun-key changes alter existing report output. The declared class and command stay visible, and unclear cases show `unknown`.
- **Readiness blind spots:** the browser-tools check cannot see user-level configuration (stated in its output). The JSONC fallback match could give a false positive.
- **Root and packaged copies drifting,** especially the root Copilot Lead file. Mitigated by consistency tests and diff review.
- **An older script given the new `--interrupted` flag** loses that return. Install and refresh ship the script and the Lead text together.
- **Evidence limits:** agent compliance is probabilistic and the evidence base is only three stories. SC-008 measures the live effect after release.

## Project Structure

```text
specs/026-factory-efficiency/
├── spec.md, plan.md, tasks.md (next), checklists/requirements.md
└── stories/us-001..us-004/ quickstart.md (drafted), qa.md, review.md, summary.md, execution-report.md (during delivery)
```
