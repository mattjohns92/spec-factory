# US-002 Quickstart: Native hook timing

## Copilot

1. Install or refresh the Factory for Copilot. Check that `.github/hooks/factory-analytics.json` is present and that readiness reports `interactive-hooks` as PASS.
2. Trust the folder. In VS Code, use workspace trust. In Copilot CLI, accept the trust prompt or pass `--trust-folder`.
3. Run a small story through Factory Lead. In `execution-report.md`, section B should show specialist times marked `hook`, for example "5.3s hook; Lead-recorded 10s".
4. Repeat in an untrusted folder. The story completes, and section G says hook events were unavailable.

## Claude Code (opt-in)

1. Add the snippet from the README's "Native Hook Timing (Optional)" section to `.claude/settings.local.json`. The Factory never writes this file.
2. Start Claude Code from the repository root and run a small story. Section B should show times measured by hooks.
3. Optional failure check, done in a disposable copy: rename `scripts/factory_events.py`. Specialists still finish. The only sign of the problem is an error in Claude's debug log.
