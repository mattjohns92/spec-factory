# Spec Factory

Spec Factory adds Factory Lead and specialist agents for VS Code GitHub Copilot Chat and Claude Code, plus supporting scripts, to a Git project that uses [Spec Kit](https://github.com/github/spec-kit). It does not run an autonomous coding agent or replace Spec Kit.

## Quick Start

You need Python 3.11 or newer, [Git](https://git-scm.com/downloads) and [`uv`](https://docs.astral.sh/uv/getting-started/installation/). For Copilot, you also need [VS Code with GitHub Copilot Chat](https://code.visualstudio.com/docs/copilot/chat/copilot-chat); for Claude, Claude Code.

### Install

Install the command once on your computer:

```powershell
uv tool install specfactory
```

If your terminal then cannot find `specfactory`, run `uv tool update-shell` and open a new terminal.

Then, in the root folder of each Git project:

```powershell
specfactory init
```

`init` shows one plan and asks once. Depending on what is missing, it will:

1. Install the Spec Kit command with `uv`.
2. Set up Spec Kit in the project. Spec Kit asks before continuing in a folder that is not empty, and `init` answers "yes" for you. It never uses `--force`. Spec Kit may reformat existing agent settings, such as `.claude/settings.json`.
3. Add the Spec Factory files, and a local Git exclude entry for optional model preferences.

Your existing files are not overwritten. If one is in the way, or Spec Kit is only partly set up, `init` names the files and stops before anything is set up. It never repairs, upgrades or replaces an existing Spec Kit setup. Declining the plan changes nothing. If a step fails, `init` says what was completed; run it again to continue.

### Update

In the root folder of a project:

```powershell
specfactory update
```

`update` finds the newest version, shows a short summary and asks once. It updates the command first, then the project from that same version. If the command cannot be updated, the project is not touched.

- Files you have not edited are updated, and new files are added for the assistants you already use.
- Files you have edited are kept and listed. To replace some of them with the new version, run `specfactory refresh`, which shows the differences and asks which ones.
- Files of your own at a path Spec Factory needs are never overwritten. `update` lists them; move or rename them, then run it again.
- Model preferences and Spec Kit are not changed.

Replaced files are saved in `.factory/refresh-backups`, which Git ignores. Delete old backups when you no longer need them. If an update is interrupted, run `specfactory update` again to finish it.

### Moving From an Earlier Version

If you used Spec Factory through a long `uvx` or download address, do this once, then use `specfactory update` in each project:

```powershell
uv tool install --force specfactory
```

This replaces only the command. Projects and workspaces installed by v0.1.8 or later can be updated directly. Earlier versions were not tested with `update`, so commit or back up such a project first.

If an old automatic upgrade was interrupted (v0.1.5 or earlier), preview its recovery with `specfactory upgrade --recover --dry-run`. Recovery lists anything it cannot restore and leaves it in place.

### Previews and Scripts

`init --dry-run` lists every file, and `update --dry-run` shows every difference. Neither asks or changes the project, although they may download packages to uv's cache.

Without a terminal, both commands only preview. In a script, add `--non-interactive --yes`:

- `init` then installs Spec Factory in a project whose Spec Kit already works. It does not install or set up Spec Kit.
- `update` then updates both the command and the project.

Use `--target "C:\work\my-project"` to choose another folder.

### Factory Provider Selection

`init` matches the project's active Spec Kit integration, Claude or Copilot. If the project has no Spec Kit, it asks which to use. Use `--provider` to choose yourself or to install both:

```powershell
specfactory init --provider claude
specfactory init --provider both
```

Installing another provider later adds its files and keeps the existing ones. This needs your existing Spec Factory files to match the installed version: if they are older, run `specfactory update` first; if you have edited any, `init` names them and stops. Spec Kit still has one active integration: Copilot-only needs active Spec Kit Copilot, Claude-only needs active Spec Kit Claude, and `both` works with either. If your choice does not match, `init` stops before changing anything. It never switches integrations; to do that yourself, see the next section.

### Choosing a Provider for the Next Feature

Factory assets for both providers can coexist, but Spec Kit has one active integration at a time.
Finish and accept the current feature before changing integrations. The
owner can then use Spec Kit's native command in the same repository before starting a new feature:

```powershell
specify integration switch claude
# Switch back when needed:
specify integration switch copilot
```

Do not add `--force`. Review the command output and resulting changes, especially any customized
integration files, before continuing; stop and resolve any reported conflict rather than
overwriting custom work. Confirm the active integration with `specify integration status --json`.
Factory agents and installer commands do not run the switch. Start the next feature from its own
approved specification and plan; prior accepted feature records remain available as project context.

Conversation history does not transfer between providers, but a [session handoff](#session-handoffs)
can carry in-progress work to the other provider once its Factory assets are installed (with
`specfactory init --provider both`, at first install or later). Only one Spec Kit integration is
normally installed, so the other provider may lack the Spec Kit commands; return any step that needs
them to the provider with the active integration. Resuming from a handoff does not need, perform, or
authorize an integration switch.

The existing Gitless `--workspace` mode remains Copilot-only; `--provider claude` and
`--provider both` are refused for workspaces. Installed asset presence is not evidence of live
provider discovery or behavior; report that capability as unverified until checked in the
corresponding provider runtime.

### Multi-Repository VS Code Workspaces

A workspace is a folder without Git that holds at least two separate Git repositories. Set up Spec Kit there first, then install once for the whole workspace:

```powershell
specify init --here --integration copilot
specfactory init --workspace
```

`specfactory update` recognizes a workspace by itself. Workspaces support Copilot only.

The target must be a Gitless workspace root outside any Git working tree and contain at least two independent child Git repositories. Spec Factory reads each child repository's path, branch, HEAD, and working-tree state, then installs one shared set of agents and scripts at the workspace root. It does not write files or Git metadata in child repositories, initialize Git at the root, change Git excludes, or prompt for model preferences. `.factory/workspace.json` records the child paths found during installation; readiness reports live child state and notes later inventory changes.

Spec Kit must be initialized and its Copilot integration valid at the workspace root. If needed, initialize it there yourself with `specify init --here --integration copilot`, review Specify's merge prompt, and run Spec Factory again. Do not use `--force`. The root-level Spec Kit configuration and `specs/` are shared; existing Spec Kit configuration inside child repositories is outside this installation boundary and is not modified.

Open the workspace root in VS Code so its `.github/agents` files are in the opened workspace. Readiness does not verify that Copilot Chat lists the agents or that live delegation works.

VS Code's usual single-folder workspace is the simplest layout: open the physical parent directory directly. A saved multi-root `.code-workspace` is different. The installer still targets the physical parent directory, not the `.code-workspace` file; include that parent as a workspace folder or the parent's `.github/agents` directory is outside the open workspace. Opening only the individual service directories does not expose the shared parent agents. Some extensions and tools remain scoped to the first or active workspace folder, so a multi-root workspace does not guarantee that a Copilot session can navigate every service. Verify the picker and cross-service context in the actual session; file placement alone is not evidence of delegation.

### Choose Factory Lead

After installation, open the project folder in VS Code, open Copilot Chat, open the agent picker, and select **Factory Lead**. Factory Lead coordinates work with the installed specialist agents and pauses for your approval of specification and plan steps.

The installer does not sign in to Copilot or select model IDs for you. Readiness checks do not verify Copilot authentication, live task dispatch, or sandbox enforcement.

### Workflow and permissions

Factory Lead coordinates the existing Spec Kit specification, plan, tasks, and implementation workflow. Approve the specification and plan before implementation, and give final acceptance after the reported QA and review. Routine project-local work uses native Copilot tools and permissions, without controller records, prompt-hook evidence, or command classification.

Starting with v0.2.2, for ambiguous or substantial requests, Factory Lead can load the installed `requirements-discovery` skill for a short interview and confirm scope before drafting the specification. You can also invoke `requirements-discovery` explicitly in Copilot Chat. Scope confirmation is separate from specification and plan approval; declined optional ideas remain excluded. Clear small changes need not go through an extensive interview. These are agent instructions, not guaranteed enforcement.

### Reporting bugs

Describe the symptom to Factory Lead in ordinary language, including reproduction steps and expected behavior if known. Routine bugs do not require a feature specification or plan. Lead coordinates Engineer's assessment and fix, read-only QA verification, and a separate Code Reviewer review. High-risk, destructive or materially ambiguous repairs require your explicit approval before consequential work; an unreproduced symptom is not a verified fix.

This route requires the official opt-in Spec Kit bug extension and its assessment, fix and test skills to be available to the relevant specialists in your Copilot runtime. Spec Factory does not install it. If the extension, a skill, specialist or permission is unavailable, Lead should report the blocker and seek any necessary permission rather than install or bypass it silently. Follow the [official extension documentation](https://github.github.com/spec-kit/reference/agentic-bugfix.html) for prerequisites and installation when authorized.

The extension uses per-bug `assessment.md`, `fix.md` and `test.md`. QA remains read-only and returns actual verification evidence; where it cannot write the report, Lead writes the official-format `test.md`, identifies QA as verifier and itself as writer, and reports the adaptation. A missing original reproduction or inadequate evidence prevents a verified verdict. This adaptation and fresh linked retry slugs depend on the installed extension and delegated runtime; instructions and structural tests do not establish that they work there.

On a QA or review defect, Lead coordinates corrections and fresh verification and review, preserving previous reports. The owner can set a non-negative correction-attempt limit; the default is two after the initial failure. Existing approval boundaries still apply. Lead escalates when the limit is reached, scope changes materially or safe continuation is unavailable; an unavoidable overwrite requires approval for that specific operation. Actual tests, review, limitations and unknown model observations are reported, not assumed.

The owner must explicitly approve destructive, sensitive, out-of-workspace, external, and other high-risk actions. Native permissions and agent instructions are not a sandbox; their enforcement depends on the runtime. Missing telemetry is unknown, not evidence that an action succeeded or a reason by itself to block routine work.

New installations do not install factory workflow hooks or the old controller. `update` does not remove them from an existing installation; review old hooks and instructions yourself.

Add project-specific agents under `.github/agents/` and skills under `.github/skills/`, following your Copilot runtime's discovery conventions. Factory Lead can delegate to an appropriate available specialist without registering it in a factory controller. Verify discovery in your own runtime; the installer and readiness check validate only the bundled core team.

After installing a Software Factory build that includes `factory-retro`, invoke `/factory-retro` manually in Copilot Chat in the application repository. It reviews only the current conversation and project evidence actually available to it; it does not provide hidden session-history or specialist-telemetry access and does not run automatically. Its only permitted repository change is the requested report, created without overwriting an existing file; it must not alter application files or Factory configuration. Installation and readiness checks confirm file distribution, not live skill discovery or invocation, so verify those in your Copilot runtime.

### Session Handoffs

Invoke `/factory-session-handoff` to save the current session's context, decisions, progress, and next action as one Markdown file. It needs no arguments; optional text describes the next session's focus. Files go to `specs/<feature>/handoffs/`, or to `.factory/handoffs/` when the work belongs to no single feature, and earlier handoffs are never changed. The only other edit it may make is recording an approval you explicitly gave in the conversation but that is missing from the artifact's status text.

To resume, open a new session in Copilot or Claude Code, select Factory Lead, and ask it to continue from the latest session handoff. To avoid relying on discovery, name the file:

```text
Resume from specs/<feature>/handoffs/<file>.md. Read the artifacts it references, check the repository state, and continue with the next authorized action.
```

A handoff is supporting context, not approval: the Spec Kit artifacts and current files take precedence. Handoffs are ordinary files, so another checkout sees one only after you share it, for example by committing it yourself, and uncommitted work it mentions does not travel with it.

You can also give the file to a reviewer who has no repository access. Redaction depends on the agent following instructions, so skim the file before sharing it externally. Installation and readiness checks confirm file distribution, not live skill discovery or behavior, so verify those in your own Copilot or Claude Code runtime.

Existing installations get this skill with `specfactory update`.

### Engineers and Technical Skills

Factory Lead chooses who implements each story and records the reason in `tasks.md`; you are not asked. One general-purpose Engineer is the default. A Frontend Engineer takes substantial work that is mainly user interface, and a Backend Engineer takes substantial work that is mainly APIs, business rules or stored data. When a story needs both, they work one after the other from a recorded contract, and the finished story is verified and reviewed once. Several Engineers never edit the same story at the same time.

Engineers load a short technical skill only when it matches the project and the task: `factory-react`, `factory-web-ui`, `factory-typescript`, `factory-browser-testing`, `factory-api`, `factory-data`, `factory-postgres`, `factory-orm` (Prisma, Drizzle, Kysely, SQLAlchemy and Django), `factory-caching` (including Redis and rate limits), `factory-background-jobs` and `factory-python`. Your project's constitution, instructions, approved designs and own skills take precedence. Work in other technologies follows the project's existing code.

Existing installations get these with `specfactory update`. Tests cover the instructions and their installation; how well an agent follows them varies between runs and providers.

### UX Design and Review

From v0.5.0, Factory Lead decides once per feature whether it materially changes what people see or do. If it does, the UX Designer contributes a design during planning, recorded in `plan.md` with no extra approval. Once the story is built, a fresh UX Designer context attempts user goals in the running app before reading the design or code. Open critical or major findings block acceptance unless you waive them. Backend-only work gets neither.

Existing installations get the UX Designer with `specfactory update`. This is an AI walkthrough, not feedback from your users, and its behavior varies between runs.

#### Project UX Guidelines

Ask Factory Lead in ordinary language, for example "Create UX guidelines for this app." For an existing app, Factory Lead has it inspected first and shows which patterns to keep, which are inconsistent, and which are harmful. For a new project, the draft comes from your existing documents. Either way you are asked only what the evidence leaves open. The draft stays in the conversation until you approve it; Factory Lead then writes `.specify/memory/ux-guidelines.md`.

To change a rule, ask for the change. You see the exact wording before and after, the reason, any conflicts, and the affected features, and nothing changes until you approve. Approved guidelines rank below the project constitution and apply to later user-facing work. Creating or amending them changes no application code; resulting fixes are listed for you to request separately.

The file belongs to your project: `specfactory init` and `specfactory update` never create, change, or track it. Guidelines are optional, and without them general usability principles apply. Existing installations get this skill in the same way as the UX Designer.

#### Usability Audits

Ask Factory Lead for an audit at any time, for example "Audit the usability of this app" or "Audit how people correct an order." A fresh UX Designer context attempts your users' goals in the running app, and you get a backlog in priority order. It groups problems by cause, keeps wider causes apart from isolated defects, gives evidence and severity for each item, and says what was not covered.

An audit runs only when you ask, changes nothing, and does not block any story by itself. Factory Lead saves the backlog only if you ask. To act on an item, ask for it; it then follows the usual approvals. Existing installations get this skill in the same way as the UX Designer.

#### Browser Tools

A rendered review or audit needs browser tools, which Spec Factory does not install or configure. Without them it is labeled limited and the rendered experience is reported as unverified. To enable them, install Node.js 20 or newer and configure [Playwright MCP](https://github.com/microsoft/playwright-mcp) yourself under the server name `playwright`. Replace `<version you reviewed>` with an exact version number that you have checked, not `latest`, so the code you run does not change unnoticed. On Windows, if `npx` does not start directly, set `"command": "cmd"` and put `"/c", "npx"` first in `args`.

Claude Code, in `.mcp.json` at the project root:

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@<version you reviewed>", "--isolated", "--headless"]
    }
  }
}
```

GitHub Copilot in VS Code, in `.vscode/mcp.json`:

```json
{
  "servers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@<version you reviewed>", "--isolated", "--headless"]
    }
  }
}
```

`--isolated` keeps the browser profile in memory, and `--headless` runs without a window. Playwright MCP can save screenshots and snapshots to disk; `--output-dir` can point it at a folder outside the repository. Use local apps, test accounts, and test data only. Playwright MCP's origin allow-list is not a security boundary. Copilot tool names and behavior have not been verified in a live session.

`python scripts/check_factory_readiness.py` reports a `browser-tools` line for each installed provider with a UX Designer. It reads only the project files above (and, for Claude Code, the server lists in `.claude/settings.json` and `.claude/settings.local.json`); it does not read user-level configuration, start the server, or print its command, arguments, or `env` values. A configured `playwright` server shows as INFO with live availability unverified. A missing, misnamed, disabled, or unparseable one shows as NOT VERIFIED with a pointer to this section. The line never changes the readiness verdict.

### Execution Reports

Factory Lead records each story's execution with `scripts/factory_events.py` and, when the story reaches readiness, writes `specs/<feature>/stories/us-NNN/execution-report.md` and links it from the story `summary.md` without being asked. The report has seven sections: A, story summary (project, feature, story, providers, status, wall-clock, cumulative and concurrent specialist time, recorded owner waiting, session gaps, unmeasured time, and measurement coverage); B, agent activity (each specialist's dispatches, measured time, work, and outcomes); C, engineering and verification cycles (passes per role; time, integration and remediation for each Engineering role; remediation cycles, their recorded reasons, and which role found the problem where recorded); D, automated testing (every check run with its duration, exit status, recognised test counts, and repeats); E, delivery friction (returns whose recorded outcome mentions failure, inferred from the outcome text, delegation-failure cycles, repeated handoffs, owner checkpoints and resumes, interruptions, and tooling problems); F, potential improvements (observed bottlenecks with their evidence, suspected causes labelled as suspected, and suggested investigations); and G, limitations. Repeats of an expensive check on an unchanged working tree, reruns after documentation-only changes, and repeated identical failures are suggested investigations, not waste. Every number comes from a recorded timestamp; anything not recorded is reported as unknown, never estimated.

Events are appended to `execution-events.jsonl` in the same story folder. Commit both files with the story. Events hold only identifiers, short summaries, the check class, a redacted command (assignments such as `KEY=value`, credentials in URLs and in `-u`/`--user` `user:password` values, secret-named options (including cookies) and headers, inline code passed to recognised interpreters and shells, including through recognised wrappers such as `env` or `uv run` (best-effort; for example `python -c`, `node -e`, `bash -lc`, `cmd /c`, or `pwsh -Command`), and long opaque tokens are removed, and home-directory paths are shortened to `~`), and a working-tree fingerprint; command output, transcripts, file contents, and environment values are never stored. Local session state lives in `.factory/analytics/active-story.json`, and events recorded with no active story go to `.factory/analytics/unassigned.jsonl`. Lead records `story-end` when the owner accepts the story (or it is abandoned), which clears the active story so later check runs are recorded as unassigned rather than attributed to it; that folder ignores itself, so it never appears as untracked.

Engineer and QA run checks through the recorder where practical, which passes the command's output and exit status through unchanged:

```powershell
python scripts/factory_events.py run --class full-suite -- python -m unittest discover
```

Classes are `focused-unit`, `component`, `integration`, `e2e`, `full-suite`, `typecheck`, `lint`, `build`, and `other`. Test counts are recognised for unittest, pytest, Jest, Vitest, `go test -v`, and `dotnet test`; other runners record duration and exit status with unknown counts. For an expensive whole-application run during story work, add `--reason "<a few words>"` before the `--` to record why it was made, for example `--reason "shared authentication change"`. The reason is optional free text, shortened and redacted like the summaries; it is metadata for the report, never an approval request, and it never changes the exit status. Section D shows focused, broad, and other runs with their time, the number of full-application E2E runs, check time by role, each broad run with its reason or "no reason recorded", and failed checks with the runs that followed. A focused run has the derived scope targeted; a broad run is a derived whole-suite test run that is also expensive by its declared class (`component`, `integration`, `e2e`, `full-suite`, or `build`) or by taking at least 60 seconds, so a fast run declared `full-suite` still counts as broad; every other run counts as other. To regenerate a report yourself, run `python scripts/factory_events.py report specs/<feature>/stories/us-NNN`.

To compare stories, run `python scripts/factory_events.py summary [story-or-feature ...] [--output PATH]`. With no arguments it reads every `specs/*/stories/*/execution-events.jsonl`; a feature, a story (`<feature>/us-NNN`), a story folder, or an event file narrows it. It prints concise Markdown to stdout, or writes the named file with `--output`: the number of stories, the average, median, and total of each measure (wall clock, Engineering, QA, and Code Review passes, remediation cycles, check time, full-suite runs by declared class, whole-suite test runs derived from each command, E2E runs, focused runs, broad runs, full-application E2E runs, and recorded owner interventions and waiting), remediation frequency, common rework reasons, and a per-story table. It uses the same computations as the reports and only reads the event files. A measure a story did not record counts as unknown for that story and is excluded from averages and medians, never treated as zero. Like `report`, it always exits successfully and prints a single warning when nothing can be summarised. Factory Retro may read the reports and this summary as recorded evidence.

Recording never blocks delivery: `record` and `report` always exit successfully and print a single warning on failure, which Lead discloses at the checkpoint. Timing reflects Lead's turn boundaries rather than each specialist's internal start, and agents follow the recording instructions probabilistically, so missing events appear as gaps. Native provider hook timing is optional; see below. A check killed by a POSIX signal is recorded with exit status 128 plus the signal number. On Windows, NTSTATUS exit codes (for example from a crashed process) may not pass through unchanged on Python earlier than 3.12.8 or 3.13.1. The working-tree fingerprint ignores nested repositories, and its cost grows with repository size. Runs of the same command are treated as equivalent whatever `--class` was declared; the report derives each command's scope (whole-suite, targeted, or unknown) heuristically and shows where it disagrees with the declared class. When a specialist's interval included a usage limit or a session end, Lead records the return with `--interrupted usage-limit|session-end` (or `--interrupted` alone for unknown), and the report shows that interval as elapsed time with an interruption rather than active time. In the Copilot cloud agent, local files do not persist, so analytics are unavailable there. Installations without the script stay valid; run `specfactory update` to add it.

#### Native Hook Timing (Optional)

Provider hooks can record when each specialist actually starts and stops. The report then shows that time labelled `hook` in section B and uses it instead of Lead's dispatch-to-return time for the same invocation (same role, overlapping interval), so nothing is counted twice. Only the Factory roles count as specialists; other subagents, such as `Explore`, `Plan`, `general-purpose`, or your own custom agents, are listed separately in section B as other subagents and are not counted in specialist time, concurrency, or potential improvements. Hooks record only session start and end and subagent start and stop: the provider ids, the role, the event type, and the time. Prompts, responses, transcripts, and transcript paths are never stored. The handler, `python scripts/factory_events.py hook <claude|copilot> [event]`, prints nothing, always exits 0, and never blocks a tool call. With no active story, hook events go to `.factory/analytics/unassigned.jsonl`. When no hook events were recorded, section G says hook events were unavailable, which is normal when hooks are not set up or the folder is not trusted.

- **Copilot:** Copilot installations include `.github/hooks/factory-analytics.json`, which calls the handler on `sessionStart`, `sessionEnd`, `subagentStart`, and `subagentStop`, with no tool hooks. Copilot runs repository hooks only in a trusted folder. In Copilot CLI, choose to remember the folder at the folder-trust prompt (stored as `trustedFolders` in `~/.copilot/config.json`), or pass `--trust-folder` for one prompt-mode session. Untrusted folders record nothing and show no error. The PowerShell commands are wrapped in `try { … } catch {}; exit 0`, so they exit 0 even when Python is missing or `$ErrorActionPreference` is `Stop`; this was verified on Windows PowerShell 5.1 only, and PowerShell 7 has not been verified. If the script is missing, Copilot CLI shows a hook warning on stderr for each lifecycle event, and the session and its subagents continue normally (observed in Copilot CLI 1.0.125). Subagent events fire for custom agents such as the Factory specialists, not for `general-purpose`. Install and update never overwrite your own or an edited `.github/hooks/factory-analytics.json` with different content or touch other hook files. VS Code Copilot Chat has not been verified.
- **Claude Code:** the Factory does not ship or write Claude settings, because the installer never merges settings files. To opt in, add this to your personal `.claude/settings.local.json` (if the file already has a `hooks` object, add these four entries to it by hand):

```json
{
  "hooks": {
    "SessionStart": [{"hooks": [{"type": "command", "command": "python scripts/factory_events.py hook claude SessionStart", "async": true, "timeout": 10}]}],
    "SessionEnd": [{"hooks": [{"type": "command", "command": "python scripts/factory_events.py hook claude SessionEnd", "async": true, "timeout": 10}]}],
    "SubagentStart": [{"hooks": [{"type": "command", "command": "python scripts/factory_events.py hook claude SubagentStart", "async": true, "timeout": 10}]}],
    "SubagentStop": [{"hooks": [{"type": "command", "command": "python scripts/factory_events.py hook claude SubagentStop", "async": true, "timeout": 10}]}]
  }
}
```

  Claude Code runs settings hooks without a folder-trust prompt. Start Claude Code from the repository root, because the command uses a relative path. Started from a subdirectory, Claude Code does not read the root's `.claude/settings.local.json`, so nothing is recorded and no error appears. `async` runs each hook in the background. In Claude Code 2.1.352, with the script missing or the relative path failing, each hook exited with status 2 and was logged as an error in the `--debug` log only: the session and its subagents completed, `SubagentStop` was not blocked, and nothing was passed to the model. The command deliberately has no shell-specific suffix such as `|| true`, because Copilot also runs these commands, in PowerShell on Windows.
- **Both providers:** Copilot also runs hooks from `.claude/settings.json` and `.claude/settings.local.json`, so one event can reach the handler up to three times. Each event's id is derived from the provider session id, the agent id, and the event type, so the copies are counted once. A session start also includes its `source` (for example `startup`, `resume`, `compact`, or `clear`), so a resumed session is a new start rather than a duplicate. A resumed subagent that reuses its agent id is counted once: its later run has no separate hook timing and uses Lead's dispatch-to-return time. If a resumed subagent's first stop event is lost, its later stop pairs with the first start, so that hook run spans both runs. Repeated session-end events, and repeated resumes from the same `source` in one session, are likewise counted once and do not affect the metrics. The provider is detected from the payload, not from the command argument.

Measured overhead per hook call is mostly Python start-up: about 160 to 310 ms (median about 210 ms) in Claude Code. In Copilot CLI on Windows, hooks run one after another at about 0.5 s each, so each configured hook source adds about 0.5 s per lifecycle event. Hook timestamps come from Copilot's event `timestamp` and, for Claude Code, from the handler's own clock when it runs.

### Optional Model Configuration

Specialist model preferences are optional and preserved locally in `.factory/model-preferences.json` (excluded from Git in single-repository installs). Factory Lead uses a role override before the configured preset tier when the runtime supports model selection. An unset preference inherits the runtime default. If a configured model cannot be used, an already approved fallback or runtime default may be used only within the approved cost policy; otherwise work is blocked and the limitation is reported. Actual models are reported only when observable. A resolution command is not required for delegation.

To set one shared starting model for all specialists, with optional per-role overrides, from the project (or workspace) root:

```powershell
python scripts/specialist_models.py set-shared <model-id>
python scripts/specialist_models.py set-override <role> <model-id>
python scripts/specialist_models.py resolve <role>
```

Roles are `architect`, `engineer`, `frontend-engineer`, `backend-engineer`, `qa-engineer`, `code-reviewer`, and, from v0.5.0, `ux-designer`. A specialist Engineer without its own override uses the `engineer` override. A `model` line you added to the Engineer profile itself is not copied to the specialists. Existing preference files stay valid: `ux-designer` uses the `balanced` tier in the `budget` and `balanced` presets and `quality` in `quality-first`. Overrides take precedence over the shared model. `python scripts/specialist_models.py report` optionally summarizes available runtime events; missing values remain unknown. Runtime-reported tokens are not necessarily billable usage, and recorded permission events do not prove that a visible prompt appeared or that isolation was enforced.

## Development

Requires Python 3.11 or newer and `uv`. Run the product unit tests with:

```text
python -m unittest tests.unit.test_installer tests.unit.test_agent_profiles tests.unit.test_readiness_check tests.unit.test_specialist_models tests.unit.test_public_package tests.unit.test_public_cli tests.unit.test_project_setup tests.unit.test_update tests.unit.test_release_check
```

The disposable installer workflow requires the `specify` CLI. The distribution tests build and install from local artifacts; their pinned build dependencies must already be available for offline use.

`build-constraints.txt` supplies the hash-pinned dependencies for reproducible offline builds. Historical v0.1.0 archives are retained in the `v0.1.0` Git tag and GitHub release, not in the current checkout. Build new candidate artifacts outside the checkout.

See [RELEASING.md](https://github.com/mattjohns92/spec-factory/blob/main/RELEASING.md) for the root-level build and release checks.

## License

MIT. See [LICENSE](https://github.com/mattjohns92/spec-factory/blob/main/LICENSE).

## Limitations

- For a Git project, `init` sets up Spec Kit only when none is present. An existing setup must be valid, and a workspace must have a valid Copilot integration. `--force` is never used.
- Updating a project needs its intact install record and your confirmation; uninstallation is not automated. Review the install manifest and `git status` before committing project changes.
- Installing and updating are tested on Windows. Linux and macOS are not verified.
