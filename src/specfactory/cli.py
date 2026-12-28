"""The `specfactory` command line, and `specfactory init`, the guided installation.

Everything `init` will do is shown in one plan and approved once. Project writes are performed by
Spec Kit's own setup command and the bundled installer engine; this module inspects, previews, asks,
sequences and reports.
"""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from . import bundle, project_setup, update

EXIT_OK = 0
EXIT_INCOMPLETE = 1
EXIT_REFUSED = 2
EXIT_NOT_READY = 3

UV_INSTALL_URL = "https://docs.astral.sh/uv/getting-started/installation/"
SPECIFY_PACKAGE = project_setup.SPECIFY_PACKAGE
MINIMUM_PYTHON = (3, 11)
PROBLEM_LIMIT = 10
FIRST_START_TIMEOUT_SECONDS = 120
PROVIDER_NAMES = {"copilot": "Copilot", "claude": "Claude", "both": "Claude and Copilot"}


def _default_query(arguments, cwd, timeout):
    readiness = bundle.load_script("check_factory_readiness")
    return readiness.default_runner(arguments, cwd, timeout)


def _default_setup(arguments, cwd):
    """Run an approved setup command with the terminal attached so its own prompts stay visible."""
    return subprocess.run(list(arguments), cwd=cwd, shell=False, check=False).returncode


def _default_script(arguments, cwd, environment):
    return subprocess.run(
        list(arguments), cwd=cwd, env=environment, capture_output=True, text=True,
        encoding="utf-8", errors="replace", shell=False, check=False,
    )


class _Inspection:
    """Read-only snapshot of the prerequisites for one target."""

    def __init__(self):
        self.git = None
        self.copilot = None
        self.python_note = None
        self.uv = None
        self.specify_result = None
        self.specify = None
        self.spec_kit = None

    @property
    def cli_missing(self):
        return self.specify is None

    @property
    def specify_broken(self):
        return self.specify is not None and self.specify_result.status == "FAIL"

    @property
    def spec_kit_absent(self):
        return self.spec_kit is not None and self.spec_kit.kind == project_setup.ABSENT

    @property
    def spec_kit_ok(self):
        return self.spec_kit is not None and self.spec_kit.kind == project_setup.WORKING

    @property
    def ready(self):
        return self.spec_kit_ok and not self.cli_missing


class _Onboarding:
    def __init__(self, target, *, stdout, input_fn, interactive, environment, which,
                 query, setup, script, workspace=False, provider="copilot", spec_kit_setup=None):
        self.target = target
        self.workspace = workspace
        self.provider = provider
        self.integration = None
        self.workspace_repositories = []
        self.stdout = stdout
        self.input_fn = input_fn
        self.interactive = interactive
        self.environment = environment
        self.which = which
        self.query = query
        self.setup = setup
        self.script = script
        self.spec_kit_setup = spec_kit_setup or project_setup.run_setup
        self.changes = []
        self.readiness = bundle.load_script("check_factory_readiness")

    def emit(self, text=""):
        print(text, file=self.stdout)

    # inspection ---------------------------------------------------------------------------------

    def inspect(self):
        found = _Inspection()
        root = Path(self.target)
        found.git = self.which("git")
        found.copilot = self.which("copilot") or self.which("copilot.ps1")
        found.uv = self.which("uv")
        found.python_note = self._python_note(root)
        found.specify_result, found.specify = self.readiness.check_specify(
            root, self.query, self.which
        )
        if not found.specify_broken:
            try:
                found.spec_kit = project_setup.inspect(root, self.query, found.specify, found.uv)
            except OSError as error:
                found.spec_kit = project_setup.State(
                    project_setup.UNCHECKED, f"could not read the project: {error}"
                )
        return found

    def _python_note(self, root):
        python = self.which("python")
        if python is None:
            return "not found on PATH; the installed profiles run `python scripts/...`, so install Python 3.11+"
        completed, error = self.readiness._query(self.query, [python, "--version"], str(root))
        token = self.readiness._version_token(completed.stdout) if completed else None
        parts = (token or "").lstrip("v").split(".")
        try:
            version = (int(parts[0]), int(parts[1]))
        except (ValueError, IndexError):
            return f"found at {python}; version could not be read ({error or 'unrecognized output'})"
        if version < MINIMUM_PYTHON:
            return f"{token} at {python} is older than 3.11; the installed profiles need Python 3.11+"
        return None

    def report(self, found):
        """Show the full prerequisite report used by previews."""
        self.emit("Prerequisites:")
        self.emit(f"  git: {found.git or 'NOT FOUND on PATH'}")
        copilot_status = found.copilot or "NOT FOUND on PATH; optional for installed-project readiness"
        self.emit(
            "  Copilot CLI (readiness check only; VS Code Copilot Chat is the primary path): "
            + copilot_status
        )
        self.emit(f"  python (running specfactory): {sys.version.split()[0]}")
        self.emit(
            "  python (on PATH for the installed profiles): "
            + (found.python_note or "ok")
        )
        self.emit(f"  uv: {found.uv or 'not found (only needed to install the Spec Kit command)'}")
        if found.cli_missing:
            self.emit("  Spec Kit command: NOT FOUND on PATH")
        else:
            self.emit(f"  Spec Kit command: [{found.specify_result.status}] {found.specify_result.finding}")
        if found.spec_kit is None:
            self.emit("  Spec Kit in this project: not checked (the Spec Kit command is unusable)")
        elif found.spec_kit_absent:
            self.emit("  Spec Kit in this project: not set up")
        elif found.spec_kit.kind == project_setup.UNCHECKED:
            self.emit(f"  Spec Kit in this project: not checked ({found.spec_kit.finding})")
        else:
            status = "PASS" if found.spec_kit_ok else "FAIL"
            self.emit(f"  Spec Kit in this project: [{status}] {found.spec_kit.finding}")
        self.report_children()

    def report_children(self):
        if self.workspace:
            self.emit("  Child repositories:")
            for repository in self.workspace_repositories:
                state = "clean" if repository["clean"] else f"dirty ({repository['dirty_paths']} path(s))"
                head = repository["head"] or "no commits"
                self.emit(
                    f"    {repository['path']} (branch {repository['branch']}; HEAD {head}; {state})"
                )

    def blocker(self, found):
        """Return text explaining why `init` cannot continue, else None."""
        if found.git is None:
            return "git was not found on PATH. Install Git, then re-run."
        if found.specify_broken:
            return (
                f"the Spec Kit command is present but unusable ({found.specify_result.finding}). "
                "Repair or reinstall it yourself, then re-run."
            )
        if found.cli_missing and found.uv is None:
            return (
                "the Spec Kit command is missing and uv is not available to install it. Install uv "
                f"({UV_INSTALL_URL}) or install the Spec Kit command yourself, then re-run."
            )
        if found.spec_kit.kind == project_setup.UNCHECKED:
            if not found.spec_kit.paths:
                return f"{found.spec_kit.finding}. Fix access to that location, then re-run."
            return (
                "this project has Spec Kit files, but they could not be checked "
                f"({found.spec_kit.finding}). Your Spec Kit setup may be fine, so leave it as it is. "
                f"Check your internet connection, or install the Spec Kit command yourself (`uv tool "
                f"install {SPECIFY_PACKAGE}`), then re-run."
            )
        if self.workspace and not (found.spec_kit_ok and found.spec_kit.active_integration == "copilot"):
            return (
                "the workspace root has no valid Spec Kit Copilot integration "
                f"({found.spec_kit.finding or 'Spec Kit is not set up'}). Initialize Spec Kit "
                "interactively at the workspace root with `specify init --here --integration copilot`, "
                "review its merge prompt, then re-run; Spec Factory never uses --force or initializes "
                "child repositories."
            )
        if found.spec_kit_absent:
            return None
        active = found.spec_kit.active_integration
        if active is not None and active not in ("claude", "copilot"):
            return (
                f"this project's active Spec Kit integration is {active}, and Spec Factory supports "
                "Claude and Copilot. Spec Factory never switches integrations; review "
                "`specify integration switch <claude|copilot>` yourself, then re-run."
            )
        if not found.spec_kit_ok:
            return (
                "this project already has Spec Kit files, but the setup is incomplete or invalid, and "
                "Spec Factory never repairs or overwrites it.\n"
                "  Found: " + (", ".join(found.spec_kit.paths) or "unknown") + "\n"
                f"  Problem: {found.spec_kit.finding}\n"
                + ("Finish or repair that setup, or remove those files if you do not need them, then re-run."
                   if found.spec_kit.files_missing else
                   "Run `specify integration status` to see what needs attention, then re-run.")
            )
        if self.provider in ("claude", "copilot") and self.provider != active:
            return (
                f"requested {PROVIDER_NAMES[self.provider]} Factory assets do not match active Spec Kit "
                f"integration {active}. Leave out --provider to use {active}, or run "
                f"`specify integration switch {self.provider}` yourself and re-run."
            )
        return None

    # choices ------------------------------------------------------------------------------------

    def choose_provider(self, found):
        """Settle the provider and integration, asking only when neither is known; False if cancelled."""
        if self.workspace:
            self.provider = self.integration = "copilot"
            return True
        if not found.spec_kit_absent:
            self.integration = found.spec_kit.active_integration
            self.provider = self.provider or self.integration
            return True
        if self.provider in ("claude", "copilot"):
            self.integration = self.provider
            return True
        if not self.interactive:
            self.integration = "copilot"
            self.emit("Spec Kit is not set up, so `init` will ask whether to use Claude or Copilot. "
                      "This preview uses Copilot.")
        else:
            question = ("Which assistant should Spec Kit use?" if self.provider == "both"
                        else "Which assistant will you use?")
            self.integration = self._ask_integration(question)
            if self.integration is None:
                return False
        self.provider = self.provider or self.integration
        return True

    def _ask_integration(self, question):
        choices = {"1": "claude", "claude": "claude", "2": "copilot", "copilot": "copilot"}
        for _ in range(3):
            try:
                answer = str(self.input_fn(f"{question} [1] Claude  [2] Copilot: ")).strip().lower()
            except (EOFError, KeyboardInterrupt):
                return None
            if answer in choices:
                return choices[answer]
            self.emit("Enter 1 for Claude or 2 for Copilot.")
        return None

    def approve(self, question):
        try:
            answer = self.input_fn(f"{question} [y/N]: ")
        except (EOFError, KeyboardInterrupt):
            answer = ""
        return str(answer).strip().lower() in ("y", "yes")

    # plan ---------------------------------------------------------------------------------------

    def preview_engine(self, found):
        """Return the installer's own read-only plan."""
        return self.run_engine(dry_run=True, assume_spec_kit=not found.ready)

    def show_engine(self, result):
        if result.stdout:
            self.emit(result.stdout.rstrip("\n"))
        if result.stderr:
            print(result.stderr.rstrip("\n"), file=sys.stderr)

    def show_problems(self, result):
        """Show only what stops the installation, not every file that would have been added."""
        lines = (result.stdout or "").splitlines()
        conflicts = {}
        for line in lines:
            match = re.match(r"\[conflict\]\s+(.+?): ", line)
            if match:
                conflicts[match[1]] = line
        if not conflicts:
            self.show_engine(result)
            return
        outdated, edited = self.recorded_files(conflicts)
        if outdated:
            self.emit(f"This project already has Spec Factory, and {len(outdated)} of its files differ from this "
                      "version. Run `specfactory update` first.")
        if edited:
            self.emit("You have edited these Spec Factory files, so `init` does not replace them:")
            self.show_paths(edited)
            self.emit("To choose which to replace with the new version, run `specfactory refresh`.")
        others = [line for path, line in conflicts.items() if path not in outdated and path not in edited]
        if others:
            self.show_paths(others)
            self.emit("Spec Factory never overwrites these. Move or rename your versions, then re-run.")
        if result.stderr:
            print(result.stderr.rstrip("\n"), file=sys.stderr)

    def show_paths(self, lines):
        for line in lines[:PROBLEM_LIMIT]:
            self.emit(f"  {line}")
        if len(lines) > PROBLEM_LIMIT:
            self.emit(f"  ... and {len(lines) - PROBLEM_LIMIT} more; `specfactory init --dry-run` lists them all.")

    def recorded_files(self, paths):
        """Return the given paths that Spec Factory installed: those left as installed, and those edited."""
        try:
            manifest = json.loads(
                (Path(self.target) / self.readiness.MANIFEST_PATH).read_text(encoding="utf-8")
            )
            recorded = {path: manifest["files"][path] for path in paths if path in manifest["files"]}
        except (OSError, ValueError, KeyError, TypeError):
            return [], []
        outdated, edited = [], []
        for path, value in recorded.items():
            try:
                same = self.readiness.fingerprint((Path(self.target) / path).read_bytes()) == value
            except OSError:
                same = False
            (outdated if same else edited).append(path)
        return outdated, edited

    def factory_steps(self, plan):
        """Describe every change in the installer's plan, or return None when it has none."""
        text = plan.stdout or ""
        place = "at the workspace root" if self.workspace else f"for {PROVIDER_NAMES[self.provider]}"
        count = re.search(r"^Plan: (\d+) create", text, re.MULTILINE)
        details = []
        updated = re.findall(r"^\[update\]\s+(.+)$", text, re.MULTILINE)
        if updated:
            details.append("Update the existing install record: " + ", ".join(updated))
        leftovers = re.findall(r"^\[cleanup\]\s+(.+?): remove", text, re.MULTILINE)
        if leftovers:
            details.append("Remove temporary files left by an earlier run: " + ", ".join(leftovers))
        exclude = re.search(r"^\[exclude\]   append .+? to (.+?)(?: \(creates .*)?$", text, re.MULTILINE)
        if exclude:
            details.append(f"Keep {self.readiness.PREFERENCES_PATH} out of Git, using {exclude[1]}")
        if count and count[1] == "0":
            return ["Update Spec Factory's records", *details] if details else None
        title = f"Add {count[1]} Spec Factory files {place}" if count else f"Add the Spec Factory files {place}"
        if self.workspace:
            details.append("Child repositories are not changed.")
        ignored = re.findall(r"^\[warning\]\s+(.+?) is ignored by", text, re.MULTILINE)
        if ignored:
            details.append(f"Note: Git ignores {len(ignored)} of these files (for example {ignored[0]}), "
                           "so they will not be shared with others.")
        return [title, *details]

    def show_plan(self, found, plan):
        steps = []
        if found.cli_missing:
            steps.append([f"Install the Spec Kit command ({SPECIFY_PACKAGE}) on this machine with uv"])
        if found.spec_kit_absent:
            name = PROVIDER_NAMES[self.integration]
            steps.append([
                f"Set up Spec Kit for {name} in this project",
                'Spec Kit asks before continuing in a folder that is not empty; "yes" will be '
                "answered for you.",
                "It may reformat existing agent settings"
                + (", such as .claude/settings.json." if self.integration == "claude" else "."),
            ])
        factory = self.factory_steps(plan)
        if factory:
            steps.append(factory)
        if not steps:
            self.emit("Spec Factory is already installed; there is nothing to add.")
            return
        self.emit("")
        self.emit("This will:")
        for number, (title, *details) in enumerate(steps, start=1):
            self.emit(f"  {number}. {title}")
            for detail in details:
                self.emit(f"     {detail}")
        self.emit("Apart from that, your existing files are not changed.")

    def warnings(self, found):
        self.report_children()
        if found.python_note:
            self.emit(f"Warning: Python {found.python_note}.")
        if not found.cli_missing and found.specify_result.status == self.readiness.NOT_VERIFIED:
            self.emit(f"Warning: {found.specify_result.finding}.")

    # execution ----------------------------------------------------------------------------------

    def engine_arguments(self, dry_run, assume_spec_kit=False):
        engine = bundle.asset_root() / "scripts" / "install_factory.py"
        arguments = [sys.executable, "-B", str(engine), "--target", self.target]
        arguments.extend(("--provider", self.provider))
        if self.workspace:
            arguments.append("--workspace")
        if dry_run:
            arguments.append("--dry-run")
            if assume_spec_kit:
                arguments.append("--assume-spec-kit")
        return arguments

    def _child_environment(self):
        env = {
            key: value
            for key, value in self.environment.items()
            if not key.upper().startswith("FACTORY_") and key.upper() != "PYTHONPATH"
        }
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"  # the output is read back as UTF-8
        return env

    def run_engine(self, dry_run, assume_spec_kit=False):
        return self.script(
            self.engine_arguments(dry_run, assume_spec_kit), self.target, self._child_environment()
        )

    def stop(self, code, text):
        self.emit(text)
        if self.changes:
            self.emit("Changes made so far: " + "; ".join(self.changes) + ".")
        else:
            self.emit("No project changes were made.")
        return code

    def run_setup(self, label, command, cwd):
        self._refuse_force(command)
        self.emit(f"Running: {' '.join(command)}")
        try:
            status = self.setup(command, cwd)
        except OSError as error:
            self.emit(f"{label} failed to start ({type(error).__name__}).")
            return False
        if status != 0:
            self.emit(f"{label} failed (exit status {status}).")
            return False
        return True

    @staticmethod
    def _refuse_force(command):
        if any(part.lower().startswith("--force") for part in command):
            raise ValueError("setup commands must never use --force")

    def install_cli(self, found):
        """Install the Spec Kit command; return (found, None) or (found, exit code)."""
        command = [found.uv, "tool", "install", SPECIFY_PACKAGE]
        self.changes.append("started installing the Spec Kit command")
        installed = self.run_setup("Spec Kit command installation", command, None)
        self.changes.pop()
        if not installed:
            return found, self.stop(
                EXIT_INCOMPLETE,
                "Stopped: the Spec Kit command was not installed. Fix the problem above, then run "
                "`specfactory init` again.",
            )
        self.changes.append("installed the Spec Kit command")
        previous = found.spec_kit.kind
        specify = self.which("specify")
        if specify:
            # The first start after installation can be slow, and the usual checks would time out.
            try:
                self.query([specify, "--version"], self.target, FIRST_START_TIMEOUT_SECONDS)
            except (OSError, subprocess.TimeoutExpired):
                pass  # the inspection below reports what is wrong
        found = self.inspect()
        if found.cli_missing:
            return found, self.stop(
                EXIT_INCOMPLETE,
                "Stopped: the Spec Kit command is still not on PATH. Run `uv tool update-shell`, "
                "restart the terminal, then run `specfactory init` again.",
            )
        blocked = self.blocker(found)
        if blocked or found.spec_kit.kind != previous:
            return found, self.stop(EXIT_REFUSED, f"Stopped: {blocked or 'the project changed during setup.'}")
        return found, None

    def set_up_spec_kit(self, found):
        """Set up Spec Kit and prove it from the project's state; return None or an exit code."""
        try:
            appeared = project_setup.find_paths(self.target)
        except OSError as error:
            return self.stop(EXIT_REFUSED, f"Stopped: could not inspect the project ({error}).")
        if appeared:
            return self.stop(
                EXIT_REFUSED,
                "Stopped: Spec Kit files appeared after the plan was shown: " + ", ".join(appeared) + ".",
            )
        command = project_setup.setup_command(found.specify, self.integration)
        self._refuse_force(command)
        self.emit(f"Setting up Spec Kit for {PROVIDER_NAMES[self.integration]}...")
        before = project_setup.snapshot(self.target)
        output = problem = ""
        self.changes.append("started setting up Spec Kit")
        try:
            completed = self.spec_kit_setup(command, self.target, self._child_environment())
            output = (completed.stdout or "") + (completed.stderr or "")
            if completed.returncode != 0:
                problem = f"it exited with status {completed.returncode}"
        except subprocess.TimeoutExpired:
            problem = "it did not finish in time"
        except KeyboardInterrupt:
            problem = "it was interrupted"
        except OSError as error:
            problem = f"it could not start ({type(error).__name__})"
        checked = self.inspect()
        # Spec Kit exits 0 even when setup is cancelled, so only the resulting state proves success.
        if not problem and checked.spec_kit_ok and checked.spec_kit.active_integration == self.integration:
            self.changes[-1] = "set up Spec Kit"
            return None
        if not problem:
            problem = (checked.spec_kit.finding if checked.spec_kit else "") or "no Spec Kit setup was found"
        if output.strip():
            self.emit("Last output from Spec Kit:")
            for line in output.strip().splitlines()[-15:]:
                self.emit(f"  {line}")
        after = project_setup.snapshot(self.target)
        added = sorted(after.keys() - before.keys())
        changed = sorted(path for path in after.keys() & before.keys() if after[path] != before[path])
        removed = sorted(before.keys() - after.keys())
        for title, paths in (("Files added", added), ("Existing files changed", changed),
                             ("Existing files removed", removed)):
            if paths:
                self.emit(f"{title} during setup:")
                for path in paths:
                    self.emit(f"  {path}")
        if not (added or changed or removed):
            self.changes.pop()
            advice = "Run `specfactory init` again to retry."
        elif checked.spec_kit_ok:
            advice = "Spec Kit itself now looks complete. Run `specfactory init` again to continue."
        else:
            advice = ("Remove the added files and review any changed ones, or finish the Spec Kit setup "
                      "yourself, then run `specfactory init` again.")
        return self.stop(
            EXIT_INCOMPLETE,
            f"Stopped: Spec Kit setup did not succeed ({problem}). Spec Factory was not installed. {advice}",
        )

    # install and report -------------------------------------------------------------------------

    def install(self):
        self.changes.append("started adding the Spec Factory files")
        result = self.run_engine(dry_run=False)
        self.changes.pop()
        code = result.returncode
        if not self.interactive or code != EXIT_OK:
            self.show_engine(result)
        verdict, limitations = self._readiness_lines(result.stdout or "")
        self.emit("")
        self.emit("Result:")
        if code == EXIT_OK:
            self.emit("  Spec Factory is installed.")
        elif code == EXIT_NOT_READY:
            self.emit("  Spec Factory files are installed, but readiness is NOT READY (nothing was rolled back).")
        elif code == EXIT_INCOMPLETE:
            self.emit("  The installation is INCOMPLETE. See the installer messages above and re-run to finish.")
        else:
            self.emit("  The installer refused to run; it wrote nothing.")
        if self.changes and code != EXIT_OK:
            self.emit("  Completed before this step: " + "; ".join(self.changes) + ".")
        if code in (EXIT_OK, EXIT_NOT_READY):
            self.emit(f"  Readiness verdict: {verdict or 'not reported'}")
            if limitations:
                self.emit(f"  Limitations: {limitations}")
            if self.workspace:
                self.emit("  The Gitless workspace root remains Gitless; child repositories were not modified.")
                self.emit("  Review current service state with `python scripts/check_factory_readiness.py`.")
            else:
                self.emit("  Installed files are uncommitted; review them with `git status`.")
                self.model_guidance()
            self.next_steps()
        return code

    @staticmethod
    def _readiness_lines(text):
        verdict = limitations = None
        for line in text.splitlines():
            if line.startswith("Verdict:"):
                verdict = line[len("Verdict:"):].strip()
            elif line.startswith("Limitations:"):
                limitations = line[len("Limitations:"):].strip()
        return verdict, limitations

    def model_guidance(self):
        if (Path(self.target) / self.readiness.PREFERENCES_PATH).exists():
            self.emit("  Your existing model preferences were left unchanged.")
        else:
            self.emit("  Optional: choose models later with `python scripts/specialist_models.py --help`.")

    def next_steps(self):
        self.emit("Next steps:")
        label = "workspace root" if self.workspace else "project folder"
        self.emit(f"  1. Open this {label} in VS Code (`code \"{self.target}\"`).")
        if self.provider == "claude":
            self.emit("  2. In Claude Code, ask for the Factory Lead agent to work on a feature.")
            self.emit("  Not verified: Claude Code role discovery or runtime behavior; no Claude session was run.")
        else:
            self.emit("  2. Open Copilot Chat, open the agent picker and select 'Factory Lead'.")
            self.emit("  3. Ask it to work on a feature; it stops for your approval of each specification and plan.")
            self.emit("  Not verified: that Chat lists Factory Lead and its delegation work in your project; no Copilot session was run.")
            if self.provider == "both":
                self.emit("  Claude Code assets are also installed, but their runtime discovery and behavior are not verified.")


def _build_parser():
    parser = argparse.ArgumentParser(
        prog="specfactory",
        description="Install Spec Factory and keep it up to date.",
    )
    # Commands missing from this list still work; they are for recovery or for other versions of this tool.
    commands = parser.add_subparsers(dest="command", required=True, metavar="{init,update}")
    init = commands.add_parser(
        "init",
        help="install into the project in the current directory (or --target)",
        description="Show one plan, ask once, then set up Spec Kit if it is missing and install Spec Factory.",
    )
    init.add_argument("--target", help="project root (default: current directory)")
    init.add_argument(
        "--workspace", action="store_true",
        help="install once at a Gitless workspace root containing multiple child Git repositories",
    )
    init.add_argument(
        "--provider", choices=("copilot", "claude", "both"),
        help="assistant files to install (default: match the project's Spec Kit, or ask); "
             "workspace mode is Copilot-only",
    )
    init.add_argument("--dry-run", action="store_true", help="read-only preview; no prompts, setup or writes")
    init.add_argument(
        "--non-interactive", action="store_true",
        help="never prompt; preview only unless --yes is also given",
    )
    init.add_argument(
        "--yes", action="store_true",
        help="with --non-interactive: authorize only the Spec Factory install when prerequisites pass",
    )
    newer = commands.add_parser(
        "update",
        help="update this command and the project in the current directory (or --target)",
        description="Show a short summary, ask once, then update the specfactory command and the current "
                    "project. Files you have edited are kept.",
    )
    newer.add_argument("--target", help="project or workspace root (default: current directory)")
    newer.add_argument("--workspace", action="store_true", help="not needed; workspaces are recognized")
    newer.add_argument("--dry-run", action="store_true", help="show every file difference and change nothing")
    newer.add_argument(
        "--non-interactive", action="store_true",
        help="never prompt; preview only unless --yes is also given",
    )
    newer.add_argument(
        "--yes", action="store_true",
        help="with --non-interactive: authorize updating both the command and the project",
    )
    project = commands.add_parser(
        update.PROJECT_COMMAND, description="Used by `specfactory update`; not meant to be run directly.",
    )
    project.add_argument("--target")
    project.add_argument("--workspace", action="store_true")
    project.add_argument("--diff", action="store_true")
    project.add_argument("--apply", metavar="FINGERPRINT")
    upgrade = commands.add_parser(
        "upgrade",
        description="Use `specfactory update` to update. This command only recovers an upgrade that was "
                    "interrupted in an early release, with --recover.",
    )
    upgrade.add_argument("--target", help="installation root (default: current directory)")
    upgrade.add_argument("--dry-run", action="store_true", help="read-only preview; no prompts or writes")
    upgrade.add_argument(
        "--non-interactive", action="store_true",
        help="never prompt; preview only unless --yes is also given",
    )
    upgrade.add_argument("--yes", action="store_true", help="with --non-interactive: authorize recovery")
    upgrade.add_argument(
        "--replace", action="append", default=[], metavar="PATH",
        help="legacy option; does not enable automatic upgrades",
    )
    upgrade.add_argument("--recover", action="store_true", help="restore the backup of an interrupted upgrade")
    refresh = commands.add_parser(
        "refresh",
        description="Most people need `specfactory update` instead. This updates only the project, from the "
                    "installed version, and can replace files you have edited. Preview managed-file updates, including files new in this package for providers "
                    "already installed, and confirm them once. Never adds a provider.",
    )
    refresh.add_argument("--target", help="installation root (default: current directory)")
    refresh.add_argument("--workspace", action="store_true", help="refresh a Gitless workspace root")
    refresh.add_argument("--dry-run", action="store_true", help="read-only preview without prompts")
    return parser


def _resolve_target(given, cwd):
    path = Path(given).expanduser() if given else Path(cwd)
    if not path.is_dir():
        return None, f"Refused: the target must be an existing directory: {path}"
    return os.path.realpath(os.path.abspath(path)), None


def main(
    argv=None, *, stdin=None, stdout=None, environment=None, which=None, query_runner=None,
    setup_runner=None, script_runner=None, input_fn=None, interactive=None, cwd=None,
    spec_kit_runner=None, update_runner=None,
):
    if stdout is None:
        stdout = sys.stdout
        if hasattr(stdout, "reconfigure"):
            stdout.reconfigure(errors="replace")  # redirected output may not support every character
    environment = os.environ if environment is None else environment
    parser = _build_parser()
    try:
        arguments = parser.parse_args(argv)
    except SystemExit as error:
        return error.code if isinstance(error.code, int) else EXIT_REFUSED
    if getattr(arguments, "yes", False) and not arguments.non_interactive:
        print("error: --yes is accepted only together with --non-interactive.", file=sys.stderr)
        return EXIT_REFUSED
    if getattr(arguments, "yes", False) and arguments.dry_run:
        print("error: --yes cannot be combined with --dry-run.", file=sys.stderr)
        return EXIT_REFUSED
    if (
        arguments.command == "init" and arguments.workspace
        and arguments.provider not in (None, "copilot")
    ):
        print(
            "Refused: workspace installation supports only --provider copilot. "
            "No project changes were made.",
            file=stdout,
        )
        return EXIT_REFUSED

    def emit(text):
        print(text, file=stdout)

    missing = bundle.missing_assets()
    if missing:
        emit("Refused: this installation of specfactory is missing bundled files: " + ", ".join(missing))
        return EXIT_REFUSED

    target, problem = _resolve_target(arguments.target, cwd or os.getcwd())
    if problem:
        emit(problem)
        return EXIT_REFUSED

    if arguments.command in ("refresh", "update", update.PROJECT_COMMAND):
        if interactive is None:
            stream = stdin or sys.stdin
            interactive = bool(getattr(stream, "isatty", lambda: False)())
        readiness = bundle.load_script("check_factory_readiness")
        onboarding = _Onboarding(
            target, stdout=stdout, input_fn=input_fn or input, interactive=interactive,
            environment=environment, which=which or readiness.make_path_lookup(environment, absolute_only=True),
            query=query_runner or _default_query, setup=setup_runner or _default_setup,
            script=script_runner or _default_script, workspace=arguments.workspace,
        )
        if arguments.command == "refresh":
            return _refresh(arguments, target, onboarding)
        if arguments.command == update.PROJECT_COMMAND:
            return update.project_command(arguments, target, onboarding, _root_problem)
        onboarding.interactive = interactive and not arguments.dry_run and not arguments.non_interactive
        try:
            return update.Update(arguments, target, onboarding, _root_problem, runner=update_runner)()
        except KeyboardInterrupt:
            emit("")
            return onboarding.stop(
                EXIT_INCOMPLETE if onboarding.changes else EXIT_REFUSED,
                "Interrupted. Run `specfactory update` again to continue.",
            )

    if arguments.command == "upgrade":
        if interactive is None:
            stream = stdin or sys.stdin
            interactive = bool(getattr(stream, "isatty", lambda: False)())
        return _upgrade(
            arguments, target, stdout=stdout, environment=environment,
            script=script_runner or _default_script, input_fn=input_fn or input,
            interactive=interactive and not arguments.non_interactive,
        )

    readiness = bundle.load_script("check_factory_readiness")
    which = which or readiness.make_path_lookup(environment, absolute_only=True)
    query = query_runner or _default_query
    if interactive is None:
        stream = stdin or sys.stdin
        interactive = bool(getattr(stream, "isatty", lambda: False)())
    interactive = interactive and not arguments.non_interactive

    onboarding = _Onboarding(
        target, stdout=stdout, input_fn=input_fn or input, interactive=interactive,
        environment=environment, which=which, query=query,
        setup=setup_runner or _default_setup, script=script_runner or _default_script,
        workspace=arguments.workspace,
        provider=arguments.provider, spec_kit_setup=spec_kit_runner,
    )

    # Prompts happen only on a real terminal; --yes (with --non-interactive) is the only other way to apply.
    onboarding.interactive = interactive and not arguments.dry_run
    try:
        root_problem = _root_problem(onboarding, target, workspace=arguments.workspace)
        if root_problem:
            emit(f"Refused: {root_problem} No project changes were made.")
            return EXIT_REFUSED
        found = onboarding.inspect()
        if onboarding.interactive:
            return _init_with_prompts(onboarding, found)
        return _init_without_prompts(arguments, onboarding, found)
    except KeyboardInterrupt:
        emit("")
        return onboarding.stop(
            EXIT_INCOMPLETE if onboarding.changes else EXIT_REFUSED,
            "Interrupted. Run `specfactory init` again to continue.",
        )


def _init_without_prompts(arguments, onboarding, found):
    """Preview, or install Spec Factory only when --yes was given and Spec Kit already works."""
    emit = onboarding.emit
    apply = arguments.non_interactive and arguments.yes
    emit(f"Target: {onboarding.target}")
    onboarding.report(found)
    blocker = onboarding.blocker(found)
    plan = None
    if not blocker and (found.ready or not apply):
        onboarding.choose_provider(found)
        plan = onboarding.preview_engine(found)
        if not plan.returncode:
            onboarding.show_plan(found, plan)
        emit("Installer plan:")
        onboarding.show_engine(plan)

    if apply:
        # --yes authorizes only the Spec Factory install, never installing or setting up Spec Kit.
        if plan is None:
            return onboarding.stop(
                EXIT_REFUSED,
                f"Refused: {blocker or 'Spec Kit is not installed and set up.'}\n"
                "--non-interactive --yes needs a working Spec Kit"
                + ("." if onboarding.workspace else ". Run `specfactory init` in a terminal to set it "
                   "up, or do so yourself, then re-run."),
            )
        return plan.returncode or onboarding.install()

    if arguments.dry_run:
        emit("DRY RUN: nothing was changed; no setup command and no installer run was started.")
    elif arguments.non_interactive:
        emit("Preview only: nothing was changed. To apply, re-run with --non-interactive --yes.")
    else:
        emit("Preview only: input is not a terminal, so nothing was asked or changed. "
             "Run interactively to approve changes, or use --non-interactive --yes.")
    if blocker:
        emit(f"Not ready to install: {blocker}")
        return EXIT_REFUSED
    if plan.returncode:
        return plan.returncode
    if not found.ready and not arguments.dry_run:
        emit("Not ready to install without a terminal: run `specfactory init` in a terminal to approve "
             "the Spec Kit steps above.")
        return EXIT_REFUSED
    return EXIT_OK


def _init_with_prompts(onboarding, found):
    emit = onboarding.emit
    emit(f"Project: {onboarding.target}")
    onboarding.warnings(found)
    blocker = onboarding.blocker(found)
    if blocker:
        return onboarding.stop(EXIT_REFUSED, f"Stopped: {blocker}")
    if not onboarding.choose_provider(found):
        return onboarding.stop(EXIT_REFUSED, "Cancelled.")
    plan = onboarding.preview_engine(found)
    if plan.returncode:
        onboarding.show_problems(plan)
        return onboarding.stop(plan.returncode, "Stopped: Spec Factory cannot be installed yet.")
    if found.ready and _nothing_to_do(plan.stdout or ""):
        emit("Spec Factory is already installed; there is nothing to add. To get a newer version, use "
             "`specfactory update`.")
        return EXIT_OK
    onboarding.show_plan(found, plan)
    if not onboarding.approve("Continue?"):
        return onboarding.stop(EXIT_REFUSED, "Declined.")
    if found.cli_missing:
        found, code = onboarding.install_cli(found)
        if code is not None:
            return code
    if found.spec_kit_absent:
        code = onboarding.set_up_spec_kit(found)
        if code is not None:
            return code
    return onboarding.install()


def _nothing_to_do(plan):
    """True when the installer plan has no file, metadata or exclude change."""
    return (
        re.search(r"^Plan: 0 create, \d+ unchanged, 0 conflict", plan, re.MULTILINE) is not None
        and "[update]" not in plan and "[exclude]   append" not in plan and "[cleanup]" not in plan
    )


def _refresh(arguments, target, onboarding):
    from . import refresh

    emit = onboarding.emit
    problem = _root_problem(onboarding, target, workspace=arguments.workspace)
    if problem:
        emit(f"Refused: {problem} No project changes were made.")
        return EXIT_REFUSED
    installer = bundle.load_script("install_factory")
    if installer._is_factory_source_checkout(target):
        emit("Refused: the target is a Software Factory source checkout. Nothing was changed.")
        return EXIT_REFUSED
    children = tuple(item["path"] for item in onboarding.workspace_repositories)
    try:
        preview = refresh.inspect_current(target, children)
    except (OSError, ValueError) as error:
        emit(f"Refused: could not inspect packaged assets: {error}")
        return EXIT_REFUSED
    emit(f"Refresh preview: {target}")
    if preview.manifest_problem:
        emit(f"Manifest {onboarding.readiness.MANIFEST_PATH}: {preview.manifest_problem}; "
             "restore a valid installation manifest before refreshing.")
    for entry in preview.entries:
        emit(f"  [{entry.classification}] {entry.path}" + (f": {entry.reason}" if entry.reason else ""))
        if entry.preference:
            emit(f"    {entry.preference}")
        if entry.diff:
            emit(entry.diff.rstrip("\n"))
    customized = [entry.path for entry in preview.entries if entry.classification == "customized"]
    conflicts = [entry.path for entry in preview.entries
                 if entry.classification in ("unknown", "blocked") or
                 (entry.classification == "unchanged" and entry.reason)]
    routine = [entry.path for entry in preview.entries if entry.classification in ("new", "outdated")]
    if conflicts:
        emit("Inspect each conflict and move or resolve it yourself before retrying; unknown files are never adopted.")
    if arguments.dry_run or not onboarding.interactive:
        emit("Preview only: nothing was changed.")
        return EXIT_INCOMPLETE if conflicts or preview.manifest_problem or routine or customized else EXIT_OK
    if preview.manifest_problem:
        emit("Incomplete: metadata is unavailable or invalid; nothing was changed.")
        return EXIT_INCOMPLETE
    selected = set()
    if customized:
        try:
            choice = str(onboarding.input_fn(
                "Customized paths to replace (comma-separated exact paths, or blank to keep all): "
            )).strip()
        except (EOFError, KeyboardInterrupt):
            emit("Cancelled. Nothing was changed.")
            return EXIT_REFUSED
        selected = {path.strip() for path in choice.split(",") if path.strip()}
        if not selected.issubset(customized):
            emit("Invalid selection. Nothing was changed.")
            return EXIT_REFUSED
    for path in customized:
        emit(f"  [{'replace' if path in selected else 'keep'}] {path}")
    planned = routine + [path for path in customized if path in selected]
    if not planned:
        emit("Incomplete: unresolved conflicts." if conflicts else "Managed files are up to date or kept.")
        return EXIT_INCOMPLETE if conflicts else EXIT_OK
    emit("Selected actions: " + ", ".join(planned))
    try:
        confirmed = str(onboarding.input_fn("Apply these refresh actions now? [y/N]: ")).strip().lower() in ("y", "yes")
    except (EOFError, KeyboardInterrupt):
        confirmed = False
    if not confirmed:
        emit("Declined or unavailable confirmation. Nothing was changed.")
        return EXIT_REFUSED
    previous_children = children
    problem = _root_problem(onboarding, target, workspace=arguments.workspace)
    children = tuple(item["path"] for item in onboarding.workspace_repositories)
    if problem or children != previous_children:
        emit(f"Refused: target or child repositories changed ({problem or 'workspace inventory changed'}).")
        return EXIT_REFUSED
    try:
        return refresh.apply(target, preview, selected, children, emit=emit)
    except (OSError, ValueError) as error:
        emit(f"Incomplete: refresh could not continue: {error}")
        return EXIT_INCOMPLETE


def _root_problem(onboarding, target, *, workspace=False):
    if onboarding.which("git") is None:
        return "git was not found on PATH."
    if workspace:
        repositories, error = bundle.load_script("check_factory_readiness").discover_workspace_repositories(
            target, onboarding.query
        )
        if error:
            return f"workspace mode requires a Gitless root and at least two independent child Git repositories ({error})."
        onboarding.workspace_repositories = repositories
        return None
    completed, error = onboarding.readiness._query(
        onboarding.query, ["git", "-C", target, "rev-parse", "--show-toplevel"], target
    )
    if error:
        return f"{target} is not inside a Git working tree ({error}); run `git init` first or use --target."
    top = completed.stdout.strip()
    try:
        same = os.path.samefile(top, target)
    except OSError:
        same = False
    if not same:
        return f"{target} is not the Git project root (the root is {top}); use --target with the root."
    return None


def _upgrade(arguments, target, *, stdout, environment, script, input_fn, interactive):
    """Refuse upgrades or preview and coordinate recovery consent."""

    def emit(text=""):
        print(text, file=stdout)

    if not arguments.recover:
        emit("Nothing was changed. To update, run `specfactory update`. (`specfactory upgrade --recover` only "
             "recovers an upgrade that was interrupted in an early release.)")
        return EXIT_REFUSED

    def approve(question):
        try:
            return str(input_fn(f"{question} [y/N]: ")).strip().lower() in ("y", "yes")
        except (EOFError, KeyboardInterrupt):
            return False

    engine = bundle.asset_root() / "scripts" / "upgrade_factory.py"
    env = {
        key: value
        for key, value in environment.items()
        if not key.upper().startswith("FACTORY_") and key.upper() != "PYTHONPATH"
    }
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    def run(dry_run):
        command = [sys.executable, "-B", str(engine), "--target", target, "--recover"]
        if dry_run:
            command.append("--dry-run")
        result = script(command, target, env)
        if result.stdout:
            emit(result.stdout.rstrip("\n"))
        if result.stderr:
            print(result.stderr.rstrip("\n"), file=sys.stderr)
        return result

    # Prompts happen only on a real terminal; --yes (with --non-interactive) is the only other way to apply.
    preview_only = arguments.dry_run or not (interactive or (arguments.non_interactive and arguments.yes))
    preview = run(True)
    if preview.returncode != EXIT_OK:
        return preview.returncode
    if preview_only:
        emit("Preview only: nothing was changed.")
        return EXIT_OK
    if not (arguments.yes or approve("Restore eligible files from the interrupted upgrade's backup now?")):
        emit("Declined. Nothing was changed.")
        return EXIT_REFUSED
    return run(False).returncode