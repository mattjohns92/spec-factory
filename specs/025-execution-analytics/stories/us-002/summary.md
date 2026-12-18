# US-002 Checkpoint: Native Provider Timing

**Date**: 2026-12-18 | **Status**: ACCEPTED by the owner on 2026-12-19, with the limitations below disclosed | **Risk**: High

## What was delivered

- **Copilot.** `.github/hooks/factory-analytics.json` is installed for Copilot. It records session start and end and subagent start and stop through `python scripts/factory_events.py hook copilot <event>`. It records no tool events. The `bash` commands end with `|| true`, and the PowerShell commands are wrapped in `try { … } catch {}; exit 0`, so a hook failure never stops Copilot.
- **Claude Code.** The README documents a snippet you can add to `.claude/settings.local.json`. It runs the same four events asynchronously. The Factory never writes or merges a Claude settings file.
- **Report.**
  - Hook start and stop events are paired by agent.
  - A specialist's hook-measured time replaces Lead's time for the matching invocation and is never added on top. Section B labels each time as hook or recorder.
  - Subagents that are not Factory roles are listed separately and are not counted.
  - Duplicate events are collapsed. Copilot also runs `.claude` settings hooks, so the same event can arrive from three places.
  - When no hook events were recorded, section G says hook events were unavailable.
- **Readiness.**
  - The shipped analytics hook is still validated. Readiness checks that the script exists and that the hook's `cwd` is valid.
  - An entry counts as "log-only" only when it exactly matches the entry the Factory shipped. Every edited entry is verified like any other hook.
- **Safety.**
  - The handler always exits 0 and prints nothing.
  - It stores only an id, timestamp, session, provider, story, type, role, source and agent id.
  - It ignores an active-story directory that points outside the repository.
- **Design refinement.** After the T011 probe, Lead dropped tool events from the design. They give no usable timing, and Copilot runs its hooks one after another, at about 0.5 s each, so tool events would slow every tool call. See [plan.md](../../plan.md) and [probe.md](probe.md).

## Evidence

- **Full suite:** 871 run, failures=2, errors=1, skipped=7. These are the same environmental baseline failures as US-001.
- **Distribution:** `test_public_distribution` passed 60 tests in a copy whose path has no spaces.
- **Focused tests after the final cleanup:** `test_factory_events`, `test_readiness_check` and `test_public_package` ran 213 tests, all passed. The recorder's own check event shows exit 0.
- **QA:** PASS after one correction round. See [qa.md](qa.md).
- **Code Review:** APPROVED with no open findings. See [review.md](review.md).
- **Live runs:** see [probe.md](probe.md).
  - **Copilot CLI 1.0.125** with `--trust-folder`: Engineer start and stop were recorded in the story. Duplicates from the `.claude` settings collapsed. The report showed "5.3s hook; Lead-recorded 10s".
  - **Claude Code 2.1.352** with the snippet: the report showed "3.8s hook; Lead-recorded 9.5s".
  - **Failure cases, both providers:** the script was missing, or Claude was started from a subfolder. In every case the specialists finished and nothing was blocked. Claude only wrote a debug-log entry. Copilot printed a stderr warning that the user can see.
- **Overhead:**
  - Claude async hooks are moved to the background within 23-40 ms.
  - Each Copilot hook takes about 0.5 s on Windows. Only 4 lifecycle events are hooked.

## Limitations

- **Untested environments:** VS Code Copilot Chat (preview), PowerShell 7, and Claude Code interactive mode. Live runs were done in `-p` mode only, with one run per case on Sonnet.
- **Untrusted folders:** hooks do not run in untrusted folders. The report then shows hook timing as unavailable.
- **Copilot cloud agent:** it keeps no local files, so it records no analytics.
- **Missing script on Copilot:** Copilot shows warnings that the user can see.
- **Claude must start from the repository root:** the snippet uses a relative path. From a subfolder, nothing is recorded.
- **Timestamps:** the Claude hook timestamp is taken when Python starts, about 0.2 s after the event.
- **Resumed subagents:**
  - A subagent that reuses its agent id gets hook timing for its first run only.
  - If its first stop event is lost, the hook run spans both runs. No test covers this.
- **Duplicate JSON keys:** a hook file with duplicate keys could make readiness and Copilot read different commands. This is accepted, because anyone who can edit repository files already controls the repository.
- **Concurrent sessions:** while a story is active, hook events from any session in that repository are attributed to the story.
- **This repository:** it now contains its own `.github/hooks/factory-analytics.json`, so trusted Copilot sessions here record events.
