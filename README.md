# Spec Factory

## Quick Start

Spec Factory adds a small team of VS Code Copilot Chat agents, led by Factory Lead, and supporting scripts to an existing Spec Kit project. Its guided installer checks the project, shows the planned changes, and asks before installing; it does not run an autonomous coding agent or replace Spec Kit.

### Before You Start

- Python 3.11 or newer, [`uv`](https://docs.astral.sh/uv/getting-started/installation/), and [Git](https://git-scm.com/downloads).
- An existing project that is the root of a Git repository, with Spec Kit already initialized and its Copilot integration working. The `specify` command is used for readiness checks; if it is missing, the installer can offer to install `specify-cli==1.0.6` with `uv` after asking permission.
- [VS Code with GitHub Copilot Chat](https://code.visualstudio.com/docs/copilot/chat/copilot-chat), with access to Copilot, to use the installed agents.

The installer does not initialize or repair Spec Kit. If the project is not ready, set up or repair Spec Kit yourself, then run the installer again.

### Install

Open a terminal at the root of your existing Spec Kit project, then run the `v0.1.7` wheel directly from GitHub Releases:

```powershell
uvx --from "https://github.com/mattjohns92/spec-factory/releases/download/v0.1.7/specfactory-0.1.7-py3-none-any.whl" specfactory init
```

The v0.1.6 hook can block legitimate free-form `apply_patch` specification writes. v0.1.7 corrects this while retaining the existing write restrictions.

The installer checks prerequisites and previews its plan. It asks separately before installing the Specify CLI (if needed) and before writing the Spec Factory files. It creates managed files only when they are absent, never overwrites existing files, writes an install manifest, and adds a local Git exclude entry for optional model preferences. Declining an action leaves that action unapplied.

To preview without setup commands, prompts, or project writes:

```powershell
uvx --from "https://github.com/mattjohns92/spec-factory/releases/download/v0.1.7/specfactory-0.1.7-py3-none-any.whl" specfactory init --dry-run
```

This command downloads the published wheel from GitHub Releases; it does not use PyPI.

### Multi-Repository VS Code Workspaces

Workspace installation is supported by the `v0.1.7` wheel. From the directory that contains your workspace, preview first, then install:

```powershell
uvx --from "https://github.com/mattjohns92/spec-factory/releases/download/v0.1.7/specfactory-0.1.7-py3-none-any.whl" specfactory init --workspace --target "C:\work\my-workspace" --dry-run
uvx --from "https://github.com/mattjohns92/spec-factory/releases/download/v0.1.7/specfactory-0.1.7-py3-none-any.whl" specfactory init --workspace --target "C:\work\my-workspace"
```

The target must be a Gitless workspace root outside any Git working tree and contain at least two independent child Git repositories. Spec Factory reads each child repository's path, branch, HEAD, and working-tree state, then installs one shared set of agents and scripts at the workspace root. It does not write files or Git metadata in child repositories, initialize Git at the root, change Git excludes, or prompt for model preferences. `.factory/workspace.json` records the child paths found during installation; readiness reports live child state and notes later inventory changes.

Spec Kit must be initialized and its Copilot integration valid at the workspace root. If needed, initialize it there yourself with `specify init --here --integration copilot`, review Specify's merge prompt, and run Spec Factory again. Do not use `--force`. The root-level Spec Kit configuration and `specs/` are shared; existing Spec Kit configuration inside child repositories is outside this installation boundary and is not modified.

Open the workspace root in VS Code so its `.github/agents` files are in the opened workspace. Readiness does not verify that Copilot Chat lists the agents or that live delegation works.

VS Code's usual single-folder workspace is the simplest layout: open the physical parent directory directly. A saved multi-root `.code-workspace` is different. The installer still targets the physical parent directory, not the `.code-workspace` file; include that parent as a workspace folder or the parent's `.github/agents` directory is outside the open workspace. Opening only the individual service directories does not expose the shared parent agents. Some extensions and tools remain scoped to the first or active workspace folder, so a multi-root workspace does not guarantee that a Copilot session can navigate every service. Verify the picker and cross-service context in the actual session; file placement alone is not evidence of delegation.

### Upgrading an Existing Installation

**Do not use the v0.1.5 automatic upgrade.** It has a known safety defect: a concurrent save can be overwritten, and deeply nested Windows backups can fail. v0.1.7 refuses automatic upgrades before writing anything, even with `--yes` or `--replace`. Fresh `init` still works. Migrate side by side instead:

```powershell
uvx --from "https://github.com/mattjohns92/spec-factory/releases/download/v0.1.7/specfactory-0.1.7-py3-none-any.whl" specfactory init --target "C:\work\new-project" --dry-run
uvx --from "https://github.com/mattjohns92/spec-factory/releases/download/v0.1.7/specfactory-0.1.7-py3-none-any.whl" specfactory init --target "C:\work\new-project"
```

1. Keep the existing installation untouched and make a separate backup. Record Git status and refs, including local branches, and preserve uncommitted and untracked work before copying anything.
2. Prepare a separate Git project or Gitless workspace with a valid Spec Kit Copilot integration. For a workspace, add `--workspace` to both commands and prepare separate copies of the child repositories first. Preserve their Git histories and local refs individually; a clone alone does not include uncommitted or untracked work. Do not copy one child's `.git` into another or flatten the workspace into a single repository.
3. Preview and run fresh `init` in the new location. Do not copy the old install manifest, workspace inventory, or the managed files wholesale; a project copy that already contains managed files may be refused. Leave the installer-generated manifest and inventory in place.
4. Compare the old and new `specs/` contents, Spec Kit configuration, `.factory/model-preferences.json`, custom agents, and other local changes. Preserve existing specifications and their associated records, including uncommitted and untracked files; check for collisions before copying and never overwrite newer work. Migrate only the changes you approve. Keep preferences local and out of Git. Port agent customizations selectively without silently replacing the bundled profiles.
5. Run `python scripts/check_factory_readiness.py --root .` in the new root. Verify the migrated configuration, Copilot agent discovery, and each child's refs and working-tree state before switching. Keep the original root available so you can switch back without copying over newer work.

For a previously interrupted upgrade, use the v0.1.7 `specfactory upgrade --recover --dry-run --target <original-root>` first. Recovery reports unresolved material by exact path, including unexpected files, directories, or links beside the transaction journal. It preserves those entries, exits nonzero, and does not mark the transaction recovered. Compare live files with `files` and `displaced` under the reported backup (inside the Git directory or `.factory/upgrade-backups` for a workspace). Preserve all versions in a separate location before resolving manually. If the preview finds no conflicts and you choose to restore eligible files, re-run without `--dry-run`; ownership is checked again. Recovery is not a migration step.

### Choose Factory Lead

After installation, open the project folder in VS Code, open Copilot Chat, open the agent picker, and select **Factory Lead**. Factory Lead coordinates work with the installed specialist agents and pauses for your approval of specification and plan steps.

The installer does not sign in to Copilot or select model IDs for you. Readiness checks do not verify Copilot authentication, live task dispatch, or sandbox enforcement.

### Workflow Controls

Factory Lead's reliability controls come in three layers. Hook behaviour is runtime-specific: the observations below are limited to Copilot CLI 1.0.116 and one manual VS Code 1.141.0 acceptance test; they are not guarantees for other versions, tools or workspaces.

1. **Runtime hooks (preventive only where the runtime invokes and honours them).** In the tested Copilot CLI 1.0.116 session, workspace pre-tool hooks ran for Factory Lead calls and the runtime denied prohibited edits. CLI subagent lifecycle hooks recorded Engineer starts and stops, but that CLI did not invoke the pre-tool hook for Engineer tool calls. Those specialist actions were outside preventive hook coverage in that tested runtime; do not assume their edits or commands were blocked. Separately, one disposable VS Code 1.141.0 test used the canonical `preToolUse` event: the Copilot tool-completion event reported an `apply_patch` operation denied by the hook, and the target file's SHA-256 was unchanged. This proves that specific action in that environment, not coverage for every tool, version or workspace. The workspace hook configuration runs `python scripts/factory_workflow.py hook ...` before eligible tool calls and on prompt and subagent lifecycle events. The observed Factory Lead denials included:
   - any edit, terminal command or delegation while an owner decision is open (reads, `git status`/`diff` and the workflow commands stay allowed);
   - Factory Lead editing implementation files (it may edit `specs/` and `.specify/`) unless the owner approved a `lead-implementation` exception;
   - edits to files that had uncommitted work before the feature, to the workflow record and runtime state, to the hook script and config, and to `.factory/model-preferences.json`;
   - marking a task `[X]` in `tasks.md` without a passing completion record;
   - `git add .`, `git add -A`, `git commit -a` and similar;
   - delegating with a model value that looks like a display label (words with spaces or parentheses) rather than a runtime ID.
   Hooks also log owner prompts and subagent lifecycle events, and re-inject open-decision context into owner turns. In the tested CLI, a hook process error produced an actual denial, while an internal pre-tool exception is designed to deny state-changing tools and allow recognized read-only tools. A CLI hook timeout may instead fall through to the runtime's normal permission handling; do not assume timeout is fail-closed. Hook crash, internal exception and timeout are distinct cases. Hooks are inert inside the Spec Factory source checkout.
   Terminal command filtering is not a filesystem sandbox. The hook enforces its rules on recognized operations only when the runtime invokes it and honours its decision. Unknown tools, unsupported payload shapes and unclassified shell commands can limit coverage. In the tested Copilot CLI version, subagent lifecycle events were observed but Engineer pre-tool calls were not covered.
2. **Evidence and validation (after-the-fact, not prevention).** `python scripts/factory_workflow.py` records a baseline of Git HEAD and uncommitted files, runs verification commands and records their real exit status and the files they ran against, links specialist delegations to runtime evidence, and records QA, review and owner exceptions. `task` records a completion only when the evidence supports it, and `validate` reports PASS, INCOMPLETE or BLOCKED for final acceptance. It distinguishes implementation complete from verified, detects missing completion, QA and review evidence, detects reviews and QA that predate later changes, reports existing work that changed, and says whether hooks were observed and how much evidence is only asserted by an agent. Validation can report a problem after an action; it does not prevent that action. Specialist work must still receive the required completion, QA and review evidence before validation can pass. When `specialist_models.py resolve` finds no runtime model it opens the blocking decision itself.
3. **Instructions (guidance).** The profiles and `factory-handoff` skill tell the agents to use the commands. Tests check that this text ships, not that agents follow it.

Owner decision matching is a heuristic, not secure authorization: it checks for quoted words in a later owner prompt, but cannot establish intent or meaning. `--asserted` records an unverified decision or exception when no prompt log exists, and `validate --require-runtime-evidence` rejects such evidence. Event matching for delegations uses hook lifecycle events and, with `--events`, a Copilot `events.jsonl`; a recorded delegation is evidence of a task lifecycle, not proof that specialist actions were prevented. The tested CLI did not gate subagent tool calls with its pre-tool hook. Arbitrary shell actions, runtime-specific hook gaps and hook timeouts are not made safe by after-the-fact validation. The VS Code 1.141.0 test is limited to the recorded Factory Lead `apply_patch` attempt; other VS Code tool calls and versions remain unverified. Verify hook loading and actual denial in the exact Copilot runtime and version you use.

Strict validation requires the Engineer's lifecycle start payload to identify the active feature and assigned tasks. When the runtime does not expose that association, it remains unverified even if the delegation is recorded later. A corroborated association does not prove who authored the code.

Acceptance waivers are not passing checks. Use `exception --kind ... --scope ... --reason ... --quote ...` with a recorded owner prompt and a quote that both say exactly:

| Exception kind | Scope | Owner prompt and quote (example) |
|---|---|---|
| `verification` | `T001` | `waive verification for T001 in specs/001-feature` |
| `review-findings` | `RV1` | `waive review-findings for RV1 in specs/001-feature` |
| `qa` | `specs/001-feature` | `waive qa for specs/001-feature` |
| `review` | `specs/001-feature` | `waive review for specs/001-feature` |

Use the actual task, review and feature identifiers. Approval of review findings must follow the recorded review and applies only to that review of the unchanged implementation; it does not waive missing review evidence. Waived checks are reported as `excepted`, not `verified`. Asserted or unmatched records remain historical evidence only and cannot waive a requirement.

Write exceptions require a separate exact owner prompt and matching `--quote` after the feature baseline: `authorize lead-implementation writes for src/app.py in specs/001-feature` or `authorize baseline-path writes for src/wip.py in specs/001-feature`. Set `--scope` to the same path or, for a Lead directory exception, the same `dir:` entry. A Lead exception does not waive baseline preservation, and resolving an owner decision does not grant write access. Older exceptions with free-form approval text do not authorize writes under these rules.

Engineer completion requires a finished runtime delegation. For strict validation, the assignment must be observed at dispatch or start, and the final task files must match the byte-exact SHA-256 snapshots captured by the start and stop hooks. A change to line endings also changes the snapshot. Older normalized snapshots and missing or unreadable files cannot satisfy this check. Where the runtime provides the same call ID to the pre-tool and start hooks, the first line of the Engineer prompt can declare the assignment before dispatch: `Factory assignment: specs/001-feature T001 T002`. A task list supplied afterward to `delegate` does not replace that evidence. Strict delegation association has been tested with fixtures but has not been demonstrated end-to-end in the supported Copilot runtime. Without correlatable hook payloads and usable snapshots, strict validation stays incomplete. These snapshots corroborate the change window and final contents, not who authored the code. For strict review validation, supply the original Copilot events with `--events`. Requested read permissions do not prove the reviewer understood the material.

### Optional Model Configuration

Specialist models are optional until a specialist is first needed. If none is configured, Factory Lead explains this and offers a setup step; it writes the local `.factory/model-preferences.json` (excluded from Git in single-repository installs) only after you approve. Use the model identifier your Copilot task runtime accepts (for example the `model` value reported by an earlier delegation), not a Copilot display label. Spec Factory does not bundle or validate model IDs against the live runtime.

To set one shared starting model for all specialists, with optional per-role overrides, from the project (or workspace) root:

```powershell
python scripts/specialist_models.py set-shared <model-id>
python scripts/specialist_models.py set-override <role> <model-id>
python scripts/specialist_models.py resolve <role>
```

Roles are `architect`, `engineer`, `qa-engineer`, and `code-reviewer`. Overrides take precedence over the shared model. `python scripts/specialist_models.py report` summarizes models, runtime-reported tokens (not necessarily billable usage), tool calls, and permission events from the latest Copilot session log. Permission events are listed separately for the main agent and each specialist, with the runtime-reported `permissionMode` and `agentMode` and the decision sources; missing values show as "not available". A recorded approval does not mean a prompt appeared in the UI, and none of this demonstrates sandbox enforcement.

## Development

Requires Python 3.11 or newer and `uv`. Run the product unit tests with:

```text
python -m unittest tests.unit.test_installer tests.unit.test_agent_profiles tests.unit.test_readiness_check tests.unit.test_specialist_models tests.unit.test_public_package tests.unit.test_public_cli
```

The disposable installer workflow requires the `specify` CLI. The distribution tests build and install from local artifacts; their pinned build dependencies must already be available for offline use.

See [RELEASING.md](RELEASING.md) for the root-level build and release checks.

## License

MIT. See [LICENSE](LICENSE).

## Limitations

- Spec Kit must already be initialized and its Copilot integration must be valid; the installer does not run `specify init` or use `--force`.
- Managed-file upgrades, customization, and uninstall automation are not provided. Review the install manifest and `git status` before committing project changes.
- Each release must include the approved license and a wheel whose version matches the release URL.
