# US-001 Checkpoint: UX Design and Independent Review

**Date**: 2026-12-17 | **Status**: ACCEPTED by the owner on 2026-12-17, with the unverified items below disclosed.

## Evidence

| Check | Result |
| --- | --- |
| Full suite, corrected tree | 817 run, 0 failures, 7 skipped |
| Baseline (export of `HEAD`) | 764 run, 7 skipped, 4 failures caused by the export itself (no Git repository, converted line endings) |
| QA | PASS after corrections: [qa.md](qa.md) |
| Code Review | PASS with non-blocking findings after corrections: [review.md](review.md) |
| UX review without a browser | Labelled limited and claimed no walkthrough, as required |
| UX review in a browser | All tasks attempted by mouse, keyboard and at 375 px: [ux-review.md](ux-review.md). FAIL is the expected result for a page flawed on purpose |

## Success criteria

- **SC-001: met.** The rendered blind review identified all eight planted flaws, including the critical and major ones. Separate QA and Code Review runs, asked to list the page's problems, also identified all eight, so neither missed a planted flaw. The rendered review additionally reported problems that neither of them did: form fields wider than the page at phone width, edits lost silently on leaving the form, a deleted task reappearing through browser Back, and the main action placed below the list.
- **SC-002: supported by one run.** Planning an internal refactor used the Architect only, with one line saying UX does not apply.
- **SC-003: supported by one run.** Planning due dates used Architect and UX Designer in parallel and asked only for plan approval. The design noticed that editing was hard to find and planned a visible route.
- **SC-004: met.**
- **SC-005: met for refresh**; it is verified fully in US-002.

## Unverified

- The README's `.mcp.json` and VS Code files themselves. The same Claude Code server command and flags were exercised through Claude Code's own configuration.
- Copilot runtime behaviour.
- Agent behaviour beyond these single runs.

## Browser setup

At the owner's request, Playwright MCP 0.0.87 was added to the owner's private Claude Code configuration for this project. Nothing was added to the repository, and the Factory itself still installs no browser tools (FR-010).
