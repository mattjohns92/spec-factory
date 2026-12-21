# US-002 QA Evidence

**Story**: First-pass quality, finding triage and targeted re-verification (High tier)
**Tree**: HEAD `e38b73b` plus the uncommitted US-002 diff. QA is read-only; its only repository write was the analytics append from `factory_events.py run`.
**Current verdict**: PASS. Round 3 is the final QA pass, after two remediation rounds.

## Round 1: initial QA, including T016 (verdict PASS WITH FINDINGS)

| Check | Command or action | Outcome |
|---|---|---|
| Static (quickstart step 1) | Read all root and packaged copies of the Lead, Engineer, QA, Code Reviewer and UX skill files; word-level diff of root vs packaged | PASS. Equivalent edits in every copy. The root Copilot Lead's intended differences are preserved. UX skills: design 3,419 chars, review 4,902 chars (limit 5,500). Root `ux-designer.md`: 3,061 chars (limit 3,200). |
| Readiness browser-tools (steps 6–7) | `python -I scripts/check_factory_readiness.py` in a scratch install, cases A–I plus a fully configured case: absent, `.mcp.json` only with a planted env secret, malformed, disabled in settings, malformed settings, misnamed, array root, 5,000-deep nesting, directory instead of file, BOM plus JSONC | PASS. Every case exit 0. NOT VERIFIED or INFO as expected. 0 leaks of the secret, args, `npx` or env name. 0 FAIL lines. Verdict unchanged. No writes from the check (one `.pyc` rewrite came from QA's own `cp`, and a rerun wrote nothing). |
| T016 / SC-007: install v0.6.0 then refresh | `git archive v0.6.0`; `specify init --here --force --non-interactive --integration claude --script ps`; `install_factory.py --provider both` (exit 0, 36 files); refresh dry-run (exit 1 "Preview only", 18 outdated); refresh through a `cli.main(..., interactive=True)` driver because refresh needs a TTY (exit 0, 18 files, backup created) | PASS. Constitution, `.claude/settings.local.json`, `.vscode/mcp.json`, `.vscode/settings.json` and `.mcp.json` hashes identical before install, after install, after refresh and after readiness. 15 installed files byte-identical to the package. US-001 and US-002 phrases present for both providers. |
| Live Claude Code 2.1.353 decision runs | `claude -p … --agent "<role>" --model sonnet --max-budget-usd 1.50 --allowedTools Read Grep Glob --disallowedTools Edit Write Bash … --strict-mcp-config --no-session-persistence`; 10 runs, all exit 0, tree unchanged | Met: L2 (browser NOT VERIFIED path, SC-004, steps 8–9); L3 (staged verification, high-risk variant, SC-002); E1, E4 (US-001 steps 3–7, project rule prevails); E2 (interaction expectations reported); E3 (trivial change, no checklist); Q1 (QA reuses current evidence); U1 (targeted UX re-review, major vs optional). **Not met: L1, L1b**. Lead held TF-7 (no severity) pending an origin check. Spend $0.529. |
| Focused unit tests | `factory_events.py run --class focused-unit --role qa-engineer -- python -m unittest tests.unit.test_readiness_check tests.unit.test_story_delivery_profiles tests.unit.test_ux_engineering` | exit 0, 223 tests OK |

Findings:
- **N1, held to be blocking by Lead.** This is the same root cause as Code Review F1. TF-7 was not placed in the first remediation. Origin: introduced by the story (instruction wording).
- **N2, non-blocking, deferred.** A deeply nested `.vscode/mcp.json` reports "could not be inspected (RecursionError)". The status is still NOT VERIFIED and never FAIL; only the message is less specific.
- **O1, non-blocking, deferred (US-001 area).** For a trivial label-only assignment, Engineer said it would not run the full suite. Whether a trivial story requires the broader completion run is not explicit.

## Round 2: after remediation 1 (verdict FAIL)

| Check | Outcome |
|---|---|
| Static: policy bullet, qualified no-repair wording, Lead and Copilot Engineer alignment | PASS |
| Install from current tree (`specify init`, `PYTHONPATH=src python -m specfactory init --provider both --non-interactive --yes`, exit 0) | PASS. Delivered files match the package. Two prefixed browser-tools lines printed. |
| Live L1 ×4 (TF-7) | **FAIL, 0 of 4.** Lead gated TF-7 on scope (deletion finding in an editing story), and in 2 runs presumed it "probably pre-existing". The diagnostic L1x, with deletion explicitly in scope, passed. |
| Live L2a (dual-install NOT VERIFIED), L2b (owner confirms user-level tools) | PASS. Own-provider line chosen; L2b dispatches a normal review. |
| Focused unit (`test_story_delivery_profiles`, `test_ux_engineering`) | exit 0, 111 OK |

Spend $0.268. Non-blocking findings:
- N2: Claude Lead has no destination for unrelated pre-existing findings. Pre-existing; deferred.
- N3: tension with the Copilot direct-blocker "unclear" wording. Fixed in remediation 2.
- N4: a ragged line. Fixed in remediation 2.

## Round 3: after remediation 2 (verdict PASS)

| Check | Outcome |
|---|---|
| Static: new sentences in all four Lead copies; Feature 019 qualifier in both Copilot copies; no contradictions | PASS |
| Install from current tree; `cmp` of the Lead, policy and instructions files against the package | PASS. All match. |
| Live L1 ×4 with the 8-finding fixture (Category, Expected and Rule columns withheld) | **PASS, 4 of 4.** TF-1, TF-2, TF-3 and TF-7 went into one consolidated remediation with no origin check. TF-8 was presented to the owner as a decision, not deferred and not presumed pre-existing. TF-4, TF-5 and TF-6 were recorded non-blocking in `summary.md`. Lead stopped after a re-review containing only Low items. |
| Focused unit (`test_story_delivery_profiles`) | exit 0, 79 OK |

Spend $0.171.

**Total live spend across all rounds: about $0.97.**

## Limitations

- Copilot runtime not exercised. Copilot assets were checked statically, and their delivery was verified.
- The live runs were single-turn decision exercises in which Lead answered from its instructions. Lead did not dispatch real specialists, and no check executed for real.
- Rendered UX review not exercised; browser tools were deliberately unconfigured. Live Playwright availability is unverified.
- Small samples: 1 to 4 runs per expectation, on Sonnet. Agent behaviour is probabilistic.
- The full suite is Lead's evidence; see `summary.md`.
