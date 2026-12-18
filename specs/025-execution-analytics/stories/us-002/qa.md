# US-002 QA Record

**Date**: 2026-12-18 | **Final verdict**: PASS (QA Engineer, independent context)

## Passes

1. **First attempt.** A usage limit stopped it before it produced a report. No verdict.
2. **Formal QA: FAIL, one Major finding.**
   - F1: the readiness check exempted edited analytics hooks that chained other commands, such as `; curl … | sh`, `&& python scripts/evil.py` and `$(…)`. Seven variants were reported as log-only.
   - F2 (Low): with Python missing and `$ErrorActionPreference` set to Stop, the PowerShell entry exited 1.
   - F3 (Low): a resumed session was merged into the first session.
   - Everything else passed. The handler survived 29 checks of malformed, empty and 20 MB input, wrong events and both provider payload shapes. It also passed checks on privacy, de-duplication, 25 concurrent processes, report preference, the "unavailable" message, the hook file contents, refusing to overwrite a user's hook file on install, refresh, and older manifests.
3. **Focused re-check: PASS.**
   - The exact shipped file is not counted as a declared hook. Twelve edited variants are counted as declared, and a changed `cwd` fails.
   - PowerShell exited 0 in all four cases: Stop or Continue, with Python missing or the script missing.
   - Resumed sessions keep their own ids.
   - Subagents that are not Factory specialists are kept separate.
   - Hook runs that only touch a Lead interval are not merged with it.
   - An active-story directory outside the repository is ignored, and nothing is written outside it.
   - The packaged copies match the root copies byte for byte.

## Not checked

- QA ran no live provider sessions. The live behaviour rests on the Engineer's probe runs in [probe.md](probe.md).
- PowerShell 7.
- VS Code Copilot Chat.
