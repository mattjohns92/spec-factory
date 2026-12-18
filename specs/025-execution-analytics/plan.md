# Implementation Plan: Factory Execution Analytics and Test Efficiency

**Spec**: [spec.md](spec.md) | **Date**: 2026-12-18 | **Status**: Approved by the owner on 2026-12-18 with the recommended option for each decision

## Summary

Add one standard-library script, `scripts/factory_events.py`, distributed as a shared managed file. It has three subcommands: `record` (Lead lifecycle events), `run` (a transparent check runner that times a command and passes its exit status through), and `report`/`summary`. Add a few sentences to the Lead, Engineer and QA profiles for both providers. US-002 adds fail-open provider hook adapters after a live check of what each provider actually emits. US-003 adds the cross-story summary and one Factory Retro paragraph. Nothing else changes in governance or testing policy.

## UX Applicability

Not applicable. The output is a Markdown report at an existing checkpoint, with no new screen, workflow or owner action. No UX design or review is created.

## Risk Tier

- **US-001: Medium.** Installation, orchestration instructions and state tracking. A new script runs every check command.
- **US-002: High.** It ships hooks that run automatically in application repositories, which crosses an execution boundary. It needs owner authorization (Decision 1), failure-case review and regression tests.
- **US-003: Low.**

## Investigation Findings (2026-12-18)

**Distribution.** Shared policy and skills are generated from `factory-source/shared/` into `.claude/rules/software-factory.md` and `.github/instructions/software-factory.instructions.md`. Agent profiles are hand-maintained per provider. New files must be registered in `bundle.py`, `check_factory_readiness.py` and both `pyproject.toml` allowlists. Install copies whole files only and never merges. An existing file with different content is a conflict that stops installation, so shipping `.claude/settings.json` would collide with most applications. A separate `.github/hooks/factory-analytics.json` would not.

**Policy reach.** The shared policy reaches both providers and already covers Lead autonomy, scope, minimum remedy, affected-check reruns and proportionate verification. Gaps, recorded here for Decision 3 and not fixed silently:

- The risk-tier definitions, the three-repair-cycle limit and the timing rule for running QA and review once a story is coherent exist only in this repository's constitution (IV.2, IV.5, IV.7). They do not reach installed applications.
- The packaged Claude Lead profile lacks the Copilot Lead's story-record paragraph (`stories/us-NNN/` quickstart, qa, review and summary), its finding-origin classification and its correction-round limits. Claude installations may not create story folders, which this feature depends on.

**Testing instructions (measured later, not changed now).** No distributed file says to run the full suite. Repetition is implicit:

- Engineer: "run relevant local checks continuously" ("relevant" is undefined).
- QA: "run available checks directly", with no guidance on reusing unchanged-code evidence.
- Copilot Lead: its summary requires "actual automated" checks.
- Spec Kit's application-owned templates also call for test-first work and for validating that tests pass.
- This repository's own habit of running a full suite and a baseline run is not distributed.

These are hypotheses for the reports to test. They are not grounds for policy changes in this feature.

**Provider observability.**

- *Claude Code hooks:* `SubagentStart` and `SubagentStop` carry `agent_id` and `agent_type`. `PostToolUse` carries `duration_ms` and `tool_use_id`, and fires inside subagents with the agent identity. The Agent tool response includes `totalDurationMs`. No absolute timestamp is provided. The Bash exit code is documented only on failure. Settings hooks require `.claude/settings.json`, which collides with existing files. Agent-frontmatter hooks avoid that collision but only cover the subagent's own scope. OpenTelemetry cannot be enabled from repository files.
- *Copilot (VS Code, which is preview, and the CLI):* `.github/hooks/*.json` provides `subagentStart` and `subagentStop` (custom agents only, not `general-purpose`), session events, and `postToolUse` with timestamps. There is no exit code or duration. Command `preToolUse` hooks fail closed, so a crash denies the tool. Workspace trust is required. VS Code also reads `.claude/settings.json`, which risks double counting. The cloud agent discards local files.
- *Unverified on both:* whether tool events inside subagents carry the agent identity in practice, and whether frontmatter hooks are honoured.

## Decisions (approved 2026-12-18 as recommended)

1. **Event source.** Options:
   - (a) Lead-recorded events plus the check runner only.
   - (b) (a) first, then provider hooks as US-002, after a live capability check.
   - (c) Hooks only.

   **Recommend (b).** (a) works identically on both providers, has no installation conflicts and delivers useful reports immediately. Hooks add native timing but are High risk, partly unverified and provider-specific. (c) cannot capture purpose, outcome or rework reasons, which only Lead knows. If you choose (a), US-002 becomes a roadmap item.
2. **Version control of story analytics.** Recommend committing `execution-events.jsonl` and `execution-report.md` with the story. They are small, contain no sensitive data after redaction, and are what retrospectives across stories need. The alternative is to ignore events locally and commit only the report.
3. **Policy-reach corrections.** Recommend including the Claude Lead story-record parity paragraph in US-001, because analytics needs story folders on Claude. Recommend *not* adding the risk-tier, repair-limit and QA-timing summary to the shared policy in this feature. It is a governance change, so record it as a roadmap recommendation unless you want it included now.
4. **Check-runner instruction.** Engineer and QA are told to prefix verification commands with `python scripts/factory_events.py run --class <class> --`. This changes the mechanics of running checks, not which checks are required. It is needed for test analytics on Copilot, which exposes no durations. Approve, or limit test analytics to Claude hooks only.

## Design

- **Story key:** `<feature dir basename>/us-NNN`. Lead's `story-start` event writes `.factory/active-story.json` so that later `record` and `run` calls (and hooks) attach to the right story. Without a key, events go to `.factory/analytics/unassigned.jsonl` and are reported as unassigned.
- **Event file:** `specs/<feature>/stories/us-NNN/execution-events.jsonl`, one JSON object per line. The fields are `id`, `ts`, `session`, `provider`, `story`, `type`, `role`, `purpose`, `summary`, `outcome`, `reason`, `class`, `command`, `duration_ms`, `exit`, `counts` and `tree`. Added during implementation: `basis` (observed or suspected cycle cause), `code_tree` (fingerprint excluding documentation, for documentation-only rerun detection) and `end` (when a check was written, for clock-anomaly detection). Local state is `.factory/analytics/active-story.json`, which ignores itself, and `record story-end` clears it at acceptance.
- **Tree fingerprint:** a hash of `git status --porcelain` plus `git diff`, or "unknown" outside Git. Documentation-only change detection compares changed paths by extension.
- **Redaction:** keep the runner and test selectors, drop `KEY=value` assignments, URLs with credentials and long opaque tokens, and cap the command at 200 characters.
- **Counts:** a parser for unittest, pytest, Jest/Vitest, `go test` and `dotnet test` summaries. Anything else is unknown.
- **Session continuity:** each process uses the provider session id if one is exposed, otherwise a generated id stored in `.factory/active-story.json` per session start. Resumption from a handoff records `session-resume`. The report deduplicates by `id`.
- **Report:** generated from events only, sections A-G, and every number carries its source label. Lead runs `report` at readiness and links it from `summary.md`.
- **US-002 hooks (subject to Decision 1):**
  - *Copilot:* `.github/hooks/factory-analytics.json` with `bash` and `powershell` entries for `sessionStart`, `sessionEnd`, `subagentStart`, `subagentStop` and `postToolUse`. It has no `preToolUse` entry.
  - *Claude:* hooks in the specialist profiles' frontmatter if a live check confirms they fire. Otherwise a documented opt-in snippet for `.claude/settings.local.json` that the owner adds; the Factory never writes it.
  - *Both:* the hook calls `factory_events.py hook <provider>`, which always exits 0. Hook events take ids from provider ids such as `tool_use_id` and `agent_id`, so they deduplicate across providers.

## US-002 Design After the T011 Probe (2026-12-18)

The probe results are in [stories/us-002/probe.md](stories/us-002/probe.md). Factory Lead refined the design within the approved Decision 1.

**Events used**

- Only session start and end and subagent start and stop are used.
- Tool events are not used:
  - Neither provider gives a success exit code.
  - Copilot gives no tool duration.
  - Copilot hooks run one after another, at about 0.5 s each on Windows, so firing on every tool call would add significant overhead. That would breach FR-014 and brief section 12.
  - Check outcomes stay with the check runner.

**Copilot**

- Copilot gets `.github/hooks/factory-analytics.json` with `bash` and `powershell` entries.
- These run only in trusted folders. When nothing is recorded, the report treats that as "hook events unavailable".

**Claude**

- Frontmatter hooks are skipped in untrusted folders and in `-p` runs, so they are unreliable and are not shipped.
- The README instead documents an opt-in snippet that the owner adds to `.claude/settings.local.json`. The Factory never writes it, because the installer cannot merge settings files.

**Shared behaviour**

- **One handler:** `factory_events.py hook` handles both providers.
- **Fail-safe:** the handler always exits 0, uses the hook's own clock for Claude, and attaches events to the active story or to unassigned.
- **De-duplication:** Copilot also runs `.claude/settings*.json` hooks, so the event id is derived from the provider agent id and the event type, and duplicates collapse.
- **Precedence in reports:** in section B, hook-measured specialist durations take precedence over Lead-recorded ones when both exist. Each is labelled with its source.

## Changes by Story

**US-001**

1. `scripts/factory_events.py`, root and packaged, with `record`, `run` and `report`.
2. Lead profiles, both providers, root and packaged:
   - recording points and the readiness report;
   - the Claude story-record parity paragraph (Decision 3).
3. Engineer and QA profiles, both providers: one sentence on the check runner (Decision 4).
4. Registration: `bundle.py`, the readiness check, both `pyproject.toml` allowlists, and optional-file handling for older manifests.
5. Tests: unit tests for the recorder, runner (exit passthrough, failure isolation, redaction, fingerprint, counts) and report (fixtures for concurrency, gaps, duplicates and redundant runs). Install, refresh and package tests.
6. README section.

**US-002**

1. Live capability probe on each available provider in a disposable `test-app/` copy.
2. Copilot hook file and Claude adapter, the `hook` subcommand, and registration.
3. Install and refresh tests, including existing settings and hook files.
4. Failure-case tests.

**US-003**

1. The `summary` subcommand and its fixtures.
2. One Factory Retro paragraph, generated for both providers.
3. A ROADMAP entry for any deferred policy recommendation.

## Constitution Check

- **I.3 No parallel tracker:** Pass. Events and reports live in the existing story folder, and reports are not used as a tracker.
- **II Approvals:** Pass. No new gate. Hooks need explicit owner authorization.
- **IV.4 No invented results:** Pass. There are no estimates, and unknown values stay unknown.
- **V.1 and V.2 Least privilege, no secrets:** Pass. Local only, with redaction, no output, no transcripts and no network.
- **VI Simplicity:** Pass. One standard-library script and existing distribution, with no database or service.
- **VII Rollback:** Ordinary Git revert. Removing the script disables analytics without affecting delivery.

## Verification

- **Development checks:** focused tests while developing, then the full suite once per story compared with a recorded baseline.
- **Failure cases:**
  - a recorder exception;
  - an unwritable event file;
  - a missing story key;
  - a command that fails, times out or is interrupted;
  - an unrecognised runner;
  - a non-Git directory;
  - existing user settings or hook files;
  - an older manifest.
- **Live run (SC-001, SC-002):** install the built package into a disposable `test-app/` copy and run one real small story through Claude Code Lead. Inspect the report against its events, then repeat with the recorder broken.
  - Copilot is exercised only if a Copilot runtime is available. Otherwise it is reported as unverified.
  - The brief's AC16 for a real application is completed when the owner next runs a story in an application.
- **Overhead:** the recorder and runner overhead per call is measured in the live run and reported. No target is set.
- **Review:** QA and Code Review once each story is coherent.
