# US-002 T011: Live provider hook capability probe

Date: 2026-12-18. Providers: Claude Code 2.1.352 (`claude`), GitHub Copilot CLI 1.0.125 (`copilot`).
VS Code Copilot Chat: **unverified** (not scriptable here).

## Method

- Two disposable git copies of `test-app/` (`app.py`, `web.py`, `README.md`) in the session scratchpad (`probe-claude`, `probe-copilot`). In each one: `specify init --here --force --non-interactive --integration <p> --script ps` (exit 0), then `python scripts/install_factory.py --target <copy> --provider <p>` (exit 0).
- Probe hook: `python <scratch>/probe.py <tag> <log>`. It appends the raw stdin JSON, a local UTC timestamp and the hook's own runtime to a JSONL log, and always exits 0. Environment values were not logged; only variable names and the three `*_PROJECT_DIR`/`*_HOOK_DIR` paths were recorded.
- Probe story: Lead (`Factory Lead` / `factory-lead`) delegates one assignment to Engineer, which runs `python -c "print('probe-ok')"` (exit 0) and `python -c "import sys; sys.exit(3)"` (exit 3).
- No bypass, yolo or allow-all flags were used. Prompt text is redacted below. The scratch copies were deleted afterwards.

## Runs

| # | Command (prompt omitted) | Exit | Cost |
|---|---|---|---|
| C1 | `claude -p … --agent "Factory Lead" --allowedTools Agent "Bash(python -c:*)" Read --max-budget-usd 1.50 --output-format json --model sonnet` (untrusted scratch folder) | 0 | $0.158, 14.2 s |
| C2 | same, single command, `--debug-file …` | 0 | $0.089, 7.8 s |
| C3 | same as C1, in a temporary copy under `test-app/probe-t011` (git-ignored, deleted afterwards) to check whether trust is inherited from the trusted parent repo | 0 | $0.122 |
| C4 | `claude -p … --agents '<probe-runner JSON with hooks>' --allowedTools Agent "Bash(python -c:*)" --max-budget-usd 1.00 --debug-file …` | 0 | $0.109, 9.6 s |
| P1 | `copilot -p … --agent factory-lead --allow-tool 'shell(python:*)' --no-ask-user --max-ai-credits 50 --usage-output-file … --no-auto-update` (no trust) | 0 | 13.02 AI credits, 1 premium request |
| P2 | P1 + `--trust-folder` | 0 | 7.14 AI credits, 1 premium request |

(`--agent factory-lead` was first refused by Claude: `--agent 'factory-lead' not found`, exit 1. The display name `Factory Lead` is required.)

## Claude Code findings

**a. Specialist agent-frontmatter hooks.**
- In the untrusted scratch folder (C1, C2), the project file `.claude/agents/engineer.md` `hooks:` (PreToolUse, PostToolUse, PostToolUseFailure, Stop) **did not fire**. The debug log states the reason: `[ERROR] Skipping frontmatter hooks for agent 'Engineer': the folder its definition file came from is not trusted (source: projectSettings). Run Claude Code in that folder once and accept the trust dialog, or set projects[...].hasTrustDialogAccepted: true in ~/.claude.json.`
- Trust is **not inherited** from a trusted parent folder (C3 showed the same error for `test-app/probe-t011`, which is its own git root).
- When the definition source is trusted (C4, agent defined by `--agents`), the debug log shows `Registered 4 frontmatter hook(s) from agent 'probe-runner'`. All of these fired inside the subagent with `agent_id` and `agent_type`: PreToolUse, PostToolUse, PostToolUseFailure, and `Stop`. `Stop` was delivered as `hook_event_name: "SubagentStop"`. They ran alongside matching settings hooks, about 6 ms apart, so each event was logged twice.
- **Unverified:** project-file frontmatter hooks after the trust dialog is accepted interactively. That needs an interactive acceptance or an edit to `~/.claude.json`; both are outside this probe's limits.
- **Implication:** in `-p`/CI or fresh clones that were never opened interactively, frontmatter hooks are silently skipped.

**b. `.claude/settings.local.json` hooks** fired in every run, including in `-p` in an untrusted folder with no trust dialog.

| Event | Fields observed |
|---|---|
| SessionStart | `session_id`, `transcript_path`, `cwd`, `agent_type` ("Factory Lead" with `--agent`; absent without), `hook_event_name`, `source` ("startup") |
| UserPromptSubmit | `session_id`, `prompt` (redacted), `prompt_id`, `permission_mode`, `agent_type` |
| PreToolUse | `tool_name`, `tool_input`, `tool_use_id`, `prompt_id`, `model`, `effort`, `context_window`, `permission_mode`; adds `agent_id` and `agent_type` inside a subagent |
| SubagentStart | `agent_id` (e.g. `aacd7133bcd946664`), `agent_type` ("Engineer"), `prompt_id`, `session_id` |
| PostToolUse (Bash, in subagent) | `agent_id`, `agent_type`, `tool_use_id`, **`duration_ms`** (1156, 953, 873), `tool_response` = {`stdout`, `stderr`, `interrupted`, `isImage`, `noOutputExpected`}; **no exit code** |
| PostToolUseFailure (Bash, exit 3) | `agent_id`, `agent_type`, `tool_use_id`, `duration_ms` (254, 219), `error` = `"Exit code 3\n\n\n(Bash returned no output)"`, `is_interrupt` |
| SubagentStop | `agent_id`, `agent_type`, `agent_transcript_path`, `last_assistant_message`, `stop_hook_active`, `background_tasks`, `session_crons` |
| PostToolUse (Agent, foreground) | `duration_ms` 9019; `tool_response` keys `status` ("completed"), `agentId`, `agentType`, **`totalDurationMs`** (9017), `totalTokens`, `totalToolUseCount`, `toolStats`, `usage`, `resolvedModel` |
| PostToolUse (Agent, background) | C3: Lead launched Engineer asynchronously. `duration_ms` was 6, and `tool_response` = {`isAsync`: true, `status`: "async_launched", `agentId`, …} with **no `totalDurationMs`**. An extra UserPromptSubmit fired when the background agent finished. |
| Stop / SessionEnd | `agent_type`, `stop_hook_active`; SessionEnd `reason` ("other") |

- Tool events inside subagents **do** carry `agent_id` and `agent_type`. Lead-level events carry `agent_type` only.
- A **successful Bash call carries no exit code**. Only a failure carries it, as text in `PostToolUseFailure.error`.
- No payload includes an absolute timestamp, so the adapter must stamp the receipt time itself.
- Permission-denied calls (two compound commands in C1) produced a PreToolUse but no PostToolUse or PostToolUseFailure.

**c. `.github/hooks/*.json`:** **not read by Claude Code.** The `gh:*` probe hooks never fired in C1 to C4.

## Copilot CLI findings

**d. Non-interactive firing and trust.**
- Without trust (P1), no repository hook fired. stderr: `Warning: Skipped repository hooks (.github/hooks, repository settings) because the folder "…" is not trusted. To load them without approving all tools, add the folder to "trustedFolders" in ~/.copilot/config.json.`
- With `--trust-folder` (P2), all hook files loaded (log: `Loading repo hooks in prompt mode (folder is trusted or opt-in set)`). `--trust-folder` trusts the folder for that one prompt-mode session only and saves nothing.
- Interactive trust is the folder-trust prompt option "remember this folder", which is stored in `trustedFolders`.
- The explicit allow rule `--allow-tool 'shell(python:*)'` was sufficient.
- **Agent-frontmatter hooks** (`hooks:` with `postToolUse`, `agentStop` and `subagentStop` in `.github/agents/engineer.agent.md`) **never fired** in P1 or P2, and the log contains no diagnostic for them. Their schema was guessed from `copilot help agents`, which lists `hooks` as a field. **Unverified/not working** as written.

**e. Fields (`.github/hooks/probe.json`, camelCase events).** All events have `sessionId`, `cwd` and **`timestamp` (epoch ms)**.

| Event | Fields observed |
|---|---|
| sessionStart | `source` ("new"), `initialPrompt` (redacted). There is no agent field, so the `--agent factory-lead` identity is not exposed. |
| userPromptSubmitted | `prompt`. It also fires inside a subagent, with `agentId`, `agentType` and `parentAgentId`. |
| preToolUse | `toolName`, `toolArgs`, `toolCallId` (Lead: `task`; Engineer: `powershell`) |
| subagentStart | `agentId` (UUID), `agentType` "Engineer", `agentName`, `agentDisplayName`, `agentDescription`, `parentAgentId` (= `sessionId`), `transcriptPath` |
| postToolUse (shell in subagent) | `agentId`, `agentType`, `parentAgentId`, `toolName` "powershell", `toolArgs`, `toolCallId`, `toolResult` = {`resultType`: "success", `textResultForLlm`: "…\<shellId: 1 completed with exit code 3\>"} |
| agentStop | Subagent: `agentId`, `agentType`, `parentAgentId`, `stopReason` "end_turn", `stop_hook_active`. Main agent: the same without the agent fields. |
| subagentStop | `agentId`, `agentType`, `agentName`, `agentDisplayName`, `parentAgentId`, `response` (redacted), `stopReason`, `transcriptPath` |
| postToolUse (`task`, Lead) | `toolCallId`, `toolArgs` {`agent_type`, `name`, `description`, `mode`: "sync", `prompt`}, `toolResult`. No agent fields; no duration. |
| sessionEnd | `reason` ("complete") |

- Tool events inside custom-agent subagents **do** carry `agentId`, `agentType` and `parentAgentId`.
- There is **no duration field**. Durations must come from timestamps: subagentStart and subagentStop give the subagent duration (13.3 s here). Tool duration would need preToolUse, which fails closed.
- **Exit code:** present for success and failure, but only inside the text `textResultForLlm` (`completed with exit code N`). `resultType` was "success" even for exit 3, and `postToolUseFailure` did **not** fire.
- `toolCallId` equals the Claude-form `tool_use_id` (`toolu_…` with this Claude-backed model).

**f. Copilot also reads `.claude/settings.json` and `.claude/settings.local.json`.**
- With `--trust-folder`, the Claude-named hooks in **both** files fired for every event alongside `.github/hooks`, so each event was recorded **three times**.
- Claude-named payloads use Claude field names (`session_id`, `tool_name` "Bash"/"Agent", `tool_input`, `tool_use_id`, `agent_id`, `agent_type`, `parent_agent_id`, `tool_result` {`result_type`, `text_result_for_llm`}) plus an ISO `timestamp`.
- `SubagentStart` under its Claude name kept mixed fields (`agentName`, `sessionId`, `agent_id`).
- Claude-named `Stop` also fired for the subagent's stop, with `agent_id`.
- **The ids are identical across the three sources** (`tool_use_id`/`toolCallId`, `agent_id`/`agentId`), so deduplicating on provider ids works.

## Latency (probe hook = Python start, read stdin, append one line)

- **Claude Code:** debug-log hook durations, n=38: min 158 ms, median about 207 ms, max 306 ms. The in-script work took 0.1 to 1.2 ms, so the cost is almost entirely Python process start-up.
- **Copilot CLI (Windows, PowerShell host):**
  - Hooks run **sequentially**: about 330 to 630 ms between consecutive hooks, median about 480 ms.
  - The first hook ran about 400 to 600 ms after the event `timestamp`; later hooks in the same event ran up to about 1.2 s after it.
  - With three hook sources configured, each event added about 1.5 s.
  - P2's wall time was 32.3 s. It is not comparable to P1 (50.1 s), which included a rejected delegation retry.

## Design-relevant conclusions

1. **Copilot CLI:** `.github/hooks/factory-analytics.json` works when the folder is trusted.
   - Use `subagentStart`/`subagentStop` timestamps for specialist duration.
   - Use `postToolUse` with `agentId` for attribution, parsing the exit code from `textResultForLlm` as best effort.
   - Without trust, nothing fires and there is no error, so silent absence must be treated as normal.
2. **Claude Code:** project frontmatter hooks are skipped until the folder's trust dialog is accepted. They are therefore unreliable for `-p`/CI, and are unverified in trusted folders.
   - Settings hooks fire without trust and give `agent_id`/`agent_type`, `duration_ms`, `totalDurationMs` (foreground only) and failure exit codes.
   - This supports the plan's fallback: a documented opt-in `.claude/settings.local.json` snippet.
3. **Double counting is real on Copilot CLI:** any `.claude/settings*.json` hooks fire in addition to `.github/hooks`. The adapter must deduplicate by `tool_use_id`/`toolCallId` and `agent_id`.
4. **Neither provider gives a success exit code as a field.** The check runner remains the source of check outcomes.

## Limitations

- VS Code Copilot Chat: unverified.
- Claude project-file frontmatter hooks in a trusted folder: unverified.
- Copilot agent-frontmatter hook schema: unverified; the guessed schema did not fire.
- Each provider had one or two runs, with one model (Sonnet).
- Provider session histories for these runs remain in the user-level `~/.claude/projects` and `~/.copilot` stores; they were not modified by this probe beyond normal CLI behaviour.

## Failure-case runs (CR F2 / QA F2 remediation)

Date: 2026-12-18. Claude Code 2.1.352; GitHub Copilot CLI 1.0.125; Windows PowerShell 5.1.26100.10248.

Method: two disposable installed copies of `test-app/` in the session scratchpad (paths without spaces), prepared as above (`specify init --here --force --non-interactive --integration <p> --script ps`, exit 0; `install_factory.py --target <copy> --provider <p>`, exit 0). In each copy the README opt-in snippet was written to `.claude/settings.local.json` and `scripts/factory_events.py` was renamed. Lead delegated one assignment to Engineer, which ran `python -c "print('probe-ok')"`. Explicit allow lists only; no bypass, yolo or allow-all flags. Prompt text is omitted. The copies are disposable.

| # | Case | Command (prompt omitted) | Exit | Cost |
|---|---|---|---|---|
| F1 | Claude Code, script renamed | `claude -p … --agent "Factory Lead" --allowedTools Agent "Bash(python -c:*)" --max-budget-usd 1.50 --output-format json --model sonnet --debug-file …` | 0 | $0.104, 2 turns |
| F2 | Claude Code started from a subdirectory `sub/` (script restored; root snippet only) | same, run in `sub/` | 0 | $0.084, 2 turns |
| F2b | as F2, with the snippet also copied to `sub/.claude/settings.local.json`, so the relative path fails | same, run in `sub/` | 0 | $0.038, 2 turns |
| F3 | Copilot CLI, `.github/hooks/factory-analytics.json` as shipped plus the snippet, script renamed | `copilot -p … --agent factory-lead --allow-tool 'shell(python:*)' --no-ask-user --max-ai-credits 50 --no-auto-update --trust-folder --log-dir … --log-level debug` | 0 | 11.67 AI credits, 1 premium request |
| F4 | Copilot CLI, script restored, snippet in both `.claude/settings.json` and `.claude/settings.local.json` (dedup check for the session-start `source` change) | same as F3 without `--log-level` | 0 | 6.59 AI credits, 1 premium request |

Observations:

- **F1 (Claude, script missing):** all four hooks ran in the background (`Hooks: … moved to the background`) and each exited with status 2 (`python.exe: can't open file …factory_events.py`), logged as `[ERROR] "Hook SubagentStart:Engineer (SubagentStart) error: status code 2 …"` in the debug log. The SubagentStop hook was also backgrounded and exited 2; the Engineer subagent completed and returned `probe-ok`, and Lead's final result was `success` (`is_error: false`). The transcript stores the failures only as `async_hook_response` attachments with no rendered content (`rendered: null`); the model's messages contain no hook error text, and the subagent transcript contains none either. **Not blocked.**
- **F2 (Claude, subdirectory):** Claude Code looked for `sub/.claude/settings.json` and `sub/.claude/settings.local.json` only and did not load the root `.claude/settings.local.json`; no factory hook ran, nothing was recorded, and no error appeared. The session completed (`probe-ok`).
- **F2b (Claude, relative path fails):** the four hooks ran from `sub/`, exited 2 (`can't open file …\sub\scripts\factory_events.py`), and were logged as debug-log errors only; the subagent completed, nothing was passed to the model (`rendered: null`). **Not blocked.**
- **F3 (Copilot, script missing):** with `--trust-folder` the repository hooks loaded (`Loading repo hooks in prompt mode`). For each of the four lifecycle events, both sources (the shipped PowerShell entry and the Claude-format snippet entry) wrote the Python error to stderr; Copilot logged `[WARNING] [rust:hooks] Hook warning: …` and printed four `!` warnings to the terminal's stderr. The subagent completed (`subagent_completed`) and Lead reported `probe-ok`. No request sent to the model contained the hook error. **Not blocked**, but the warnings are visible to the user.
- **F4 (Copilot dedup):** `.factory/analytics/unassigned.jsonl` received 12 lines: each of `hook-session-start`, `hook-agent-start`, `hook-agent-stop` and `hook-session-end` three times under one id, so the three sources still collapse to one event after the session-start `source` was added to the id.
- **PowerShell fail-open (local, Windows PowerShell 5.1, `powershell -NoProfile -NonInteractive -Command`):** the new entry `try { python scripts/factory_events.py hook copilot sessionStart } catch {}; exit 0` exited 0 with `$ErrorActionPreference` `Continue` and `Stop`, each with python present, python missing from `PATH`, and the script missing. The previous entry `python …; exit 0` exited **1** under `Stop` with python missing. PowerShell 7 (`pwsh`) is not installed here and was not tested.

Limitations: one run per case with one model (Sonnet); VS Code Copilot Chat not tested; an interactive Claude Code session was not tested (only `-p`).
