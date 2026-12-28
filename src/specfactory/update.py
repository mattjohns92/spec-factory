"""`specfactory update`: bring the installed command and the current project up to date.

The newest release describes its own changes to the project, so the summary is exact before anything is
installed. After one confirmation, uv upgrades the command, and the new version then applies the same
plan. Every name used after the upgrade is imported here, because uv replaces this package's files.
"""

import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tomllib

from . import __version__, bundle, refresh

PACKAGE = "specfactory"
PROJECT_COMMAND = "project-update"
PLAN_FORMAT = 1
CHECK_TIMEOUT_SECONDS = 300
INSTALL_COMMAND = f"uv tool install --force {PACKAGE}"
UV_INSTALL_URL = "https://docs.astral.sh/uv/getting-started/installation/"

EXIT_OK = 0
EXIT_INCOMPLETE = 1
EXIT_REFUSED = 2
EXIT_PLAN_CHANGED = 4

_VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")
_PATH_LISTS = ("add", "update", "keep", "finish")


def parse_version(text):
    match = _VERSION.fullmatch(text) if isinstance(text, str) else None
    return tuple(map(int, match.groups())) if match else None


# The project side runs in whichever version is asked: the newest for the plan, the installed one to apply.

def inspect_project(target, onboarding, root_problem, workspace=False, diff=False):
    """Return (document, inspection, children) for this version's files, without changing anything."""
    readiness = onboarding.readiness
    installer = bundle.load_script("install_factory")
    root = Path(target)
    document = {
        "format": PLAN_FORMAT, "version": __version__, "installed": True, "problem": None,
        "newer": None, "add": [], "update": [], "keep": [], "finish": [], "conflicts": [],
        "fingerprint": None,
    }

    def problem(text):
        document["problem"] = text
        return document, None, ()

    if installer._is_factory_source_checkout(target):
        return problem("this folder is the Spec Factory source code, not a project that uses it.")
    workspace = workspace or os.path.lexists(root / readiness.WORKSPACE_MANIFEST_PATH)
    if not workspace and not os.path.lexists(root / readiness.MANIFEST_PATH):
        for parent in root.parents:
            if (parent / readiness.MANIFEST_PATH).is_file():
                return problem(f"Spec Factory is installed in {parent}. Run `specfactory update` there.")
        saved = refresh.interrupted_manifest(target)
        if saved:
            return problem(
                f"the install record {readiness.MANIFEST_PATH} is missing, probably because an update was "
                f"stopped while replacing it. Copy {saved} to {root / readiness.MANIFEST_PATH}, then run "
                f"`specfactory update` again. If you removed Spec Factory on purpose, delete "
                f"{root / refresh.BACKUPS} instead."
            )
        document["installed"] = False
        return document, None, ()
    found = root_problem(onboarding, target, workspace=workspace)
    if found:
        return problem(found)
    children = tuple(item["path"] for item in onboarding.workspace_repositories)
    try:
        inspection = refresh.inspect_current(target, children)
    except (OSError, ValueError) as error:
        return problem(f"the project files could not be inspected: {error}.")
    if inspection.manifest_problem:
        return problem(
            f"the install record {readiness.MANIFEST_PATH} cannot be used ({inspection.manifest_problem}). "
            "Restore it, for example from Git."
        )
    installed = _project_version(inspection.manifest)
    if installed and installed > parse_version(__version__):
        document["newer"] = ".".join(map(str, installed))
        return document, None, ()

    plan = refresh.plan_update(inspection)
    for name in _PATH_LISTS:
        document[name] = [entry.path for entry in getattr(plan, name)]
    document["conflicts"] = [[entry.path, entry.reason or "blocked"] for entry in plan.conflicts]
    document["fingerprint"] = refresh.plan_fingerprint(inspection, __version__)
    if diff:
        document["diff"] = [
            [action, entry.path, refresh.full_diff(entry)]
            for action in ("add", "update", "keep") for entry in getattr(plan, action)
        ]
    return document, inspection, children


def _project_version(manifest):
    """Return the version that last wrote the project, or None when it was not recorded."""
    document = json.loads(manifest.decode("utf-8"))
    for key in ("source_revision", "package"):
        value = document.get(key)
        version = parse_version(value.removeprefix(PACKAGE + "-")) if isinstance(value, str) else None
        if version:
            return version
    return None


def project_command(arguments, target, onboarding, root_problem):
    """Hidden command: print this version's plan as JSON, or apply it if it is still the same plan."""
    document, inspection, children = inspect_project(
        target, onboarding, root_problem, arguments.workspace, arguments.diff
    )
    if arguments.apply is None:
        onboarding.emit(json.dumps(document))
        return EXIT_OK
    if document["fingerprint"] is None or document["fingerprint"] != arguments.apply:
        return EXIT_PLAN_CHANGED
    lines = []
    try:
        code = refresh.apply(target, inspection, set(), children, emit=lines.append, update=True)
    except (OSError, ValueError) as error:
        lines.append(f"Failed: {error}")
        code = EXIT_INCOMPLETE
    except KeyboardInterrupt:
        lines.append("Interrupted before the update was recorded.")
        code = EXIT_INCOMPLETE
    for line in lines:
        # A complete update needs only its backup location; anything else needs the whole account.
        if code != EXIT_OK:
            onboarding.emit(line)
        elif line.startswith("Backup: "):
            onboarding.emit("Previous versions are saved in " + line.removeprefix("Backup: "))
    return code


# The user's side.

def run(arguments, cwd, environment, *, timeout=None, uninterrupted=None):
    """Run a command and capture its output.

    `uninterrupted` is for a command that is replacing files: Ctrl+C then neither reaches the command nor
    stops this process. It is called instead, so the caller can stop once the command has finished.
    """
    options = {}
    if uninterrupted:
        # Without its own group, uv stops halfway and leaves the installed command broken.
        options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
                   else {"start_new_session": True})
        previous = signal.signal(signal.SIGINT, lambda *_: uninterrupted())
    try:
        return subprocess.run(
            list(arguments), cwd=cwd, env=environment, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, encoding="utf-8", errors="replace", shell=False, check=False, timeout=timeout,
            **options,
        )
    finally:
        if uninterrupted:
            signal.signal(signal.SIGINT, previous)


class Update:
    def __init__(self, arguments, target, onboarding, root_problem, *, runner=None, prefix=None):
        self.arguments = arguments
        self.target = target
        self.onboarding = onboarding
        self.root_problem = root_problem
        self.runner = runner or run
        self.prefix = Path(prefix or sys.prefix)
        self.uv = onboarding.which("uv")
        self.environment = onboarding._child_environment()
        self.emit = onboarding.emit
        self.stop = onboarding.stop
        self.interrupted = False

    def interrupt(self):
        if not self.interrupted:
            self.emit("Finishing this step before stopping, so that nothing is left half updated...")
        self.interrupted = True

    def execute(self, command, **options):
        """Return (completed, None) or (None, why it did not run)."""
        try:
            return self.runner(command, self.target, self.environment, **options), None
        except subprocess.TimeoutExpired:
            return None, "it took too long"
        except OSError as error:
            return None, f"it could not start ({type(error).__name__})"

    def project_arguments(self, *extra):
        workspace = ["--workspace"] if self.arguments.workspace else []
        return [PROJECT_COMMAND, "--target", self.target, *workspace, *extra]

    # checking -----------------------------------------------------------------------------------

    def newest_plan(self):
        """Ask the newest release for its plan; return (document, None) or (None, reason)."""
        diff = ["--diff"] if self.arguments.dry_run else []
        completed, problem = self.execute(
            [self.uv, "tool", "run", f"{PACKAGE}@latest", *self.project_arguments(*diff)],
            timeout=CHECK_TIMEOUT_SECONDS,
        )
        if problem:
            return None, f"could not check for a new version: {problem}."
        try:
            document = json.loads(completed.stdout.strip().splitlines()[-1])
        except (IndexError, ValueError):
            document = None
        if completed.returncode != 0 or not isinstance(document, dict) or "format" not in document:
            self.show_output(completed)
            return None, "could not check for a new version. Check your internet connection, then try again."
        if document["format"] != PLAN_FORMAT or not self._valid(document):
            return None, (
                "the newest version cannot be installed by this one. "
                f"Run `{INSTALL_COMMAND}`, then `specfactory update` again."
            )
        return document, None

    @staticmethod
    def _valid(document):
        return (
            parse_version(document.get("version")) is not None
            and all(isinstance(document.get(name), list) for name in (*_PATH_LISTS, "conflicts"))
            and {"installed", "problem", "newer", "fingerprint"} <= document.keys()
        )

    def upgradable(self):
        """True when this is uv's own installation, tied to no version, file or address."""
        try:
            receipt = tomllib.loads((self.prefix / "uv-receipt.toml").read_text(encoding="utf-8"))
            requirements = [item for item in receipt["tool"]["requirements"] if item["name"] == PACKAGE]
        except (OSError, ValueError, KeyError, TypeError):
            return False
        if len(requirements) != 1 or set(requirements[0]) != {"name"}:
            return False
        # `uv tool upgrade` must act on the installation that is running.
        completed, problem = self.execute([self.uv, "tool", "dir"], timeout=CHECK_TIMEOUT_SECONDS)
        if problem or completed.returncode != 0:
            return False
        try:
            return os.path.samefile(completed.stdout.strip(), self.prefix.parent)
        except OSError:
            return False

    def show_output(self, completed):
        for line in (completed.stderr or completed.stdout or "").strip().splitlines()[-8:]:
            self.emit(f"  {line}")

    # summary ------------------------------------------------------------------------------------

    def show_summary(self, plan, new_command):
        version = plan["version"] if new_command else __version__
        self.emit(f"Command: {__version__} -> {version}" if new_command else f"Command: {version} (newest)")
        if not plan["installed"]:
            self.emit("Project: Spec Factory is not installed in this folder. "
                      "To add it, run `specfactory init` in your project.")
            return
        if plan["newer"]:
            self.emit(f"Project: already uses the later version {plan['newer']}, so it is left as it is.")
            return
        summary = self.file_counts(plan, "to add", "to update") or "up to date"
        if plan["finish"]:
            summary += f", {len(plan['finish'])} already updated but not yet recorded"
        if plan["keep"]:
            summary += f", {len(plan['keep'])} kept because you edited them"
        self.emit(f"Project: {summary}")
        for path in plan["keep"]:
            self.emit(f"  kept: {path}")
        for path, reason in plan["conflicts"]:
            self.emit(f"  not changed: {path} ({reason})")

    @staticmethod
    def file_counts(plan, added, updated):
        """Return, for example, "3 files to add, 12 to update", or an empty string."""
        counts = [(len(plan[name]), label) for name, label in (("add", added), ("update", updated)) if plan[name]]
        return ", ".join(
            f"{count} {'' if index else 'file ' if count == 1 else 'files '}{label}"
            for index, (count, label) in enumerate(counts)
        )

    def show_diff(self, plan):
        titles = {"add": "Would add", "update": "Would update",
                  "keep": "Would keep your version of (differences from the new version shown)"}
        for action, path, text in plan.get("diff", ()):
            self.emit("")
            self.emit(f"{titles[action]}: {path}")
            self.emit(text.rstrip("\n"))

    # changing -----------------------------------------------------------------------------------

    def installed_version(self):
        completed, problem = self.execute(
            [sys.executable, "-I", "-B", "-c", f"import {PACKAGE}.cli; print({PACKAGE}.__version__)"],
        )
        return None if problem or completed.returncode != 0 else completed.stdout.strip()

    def upgrade_command(self, version):
        """Upgrade with uv and prove it by asking the installed command; return None or an exit code."""
        self.emit("Updating the command...")
        self.onboarding.changes.append("started updating the command")
        completed, problem = self.execute([self.uv, "tool", "upgrade", PACKAGE], uninterrupted=self.interrupt)
        # uv's exit status says little: Windows locks the running launcher, which uv reports as a failure
        # although the new version works, and an installation it may not upgrade counts as success.
        installed = self.installed_version()
        if installed == version:
            self.onboarding.changes[-1] = f"updated the command to {version}"
            return None
        if completed is not None:
            self.show_output(completed)
        elif problem:
            self.emit(f"  uv did not finish: {problem}")
        if installed == __version__:
            self.onboarding.changes.pop()
            text = (f"Stopped: the command could not be updated, so it is still {installed}. "
                    "Fix the problem above, then run `specfactory update` again.")
        elif parse_version(installed):
            self.onboarding.changes[-1] = f"updated the command to {installed}"
            text = (f"Stopped: the command is now {installed}, not the {version} shown above. "
                    "Run `specfactory update` again to see its changes to your project.")
        else:
            text = f"Stopped: the command may be damaged. To repair it, run `{INSTALL_COMMAND}`."
        if self.onboarding.changes:
            text += " Your project was not changed."
        return self.stop(EXIT_INCOMPLETE, text)

    def update_project(self, plan):
        self.emit("Updating the project...")
        self.onboarding.changes.append("started updating the project")
        completed, problem = self.execute(
            [sys.executable, "-I", "-B", "-X", "utf8", "-m", PACKAGE,
             *self.project_arguments("--apply", plan["fingerprint"])],
            uninterrupted=self.interrupt,
        )
        if completed is not None and completed.returncode == EXIT_PLAN_CHANGED:
            self.onboarding.changes.pop()
            return self.stop(
                EXIT_INCOMPLETE,
                "Stopped: project files changed after the summary, so none were replaced. "
                "Run `specfactory update` again.",
            )
        explained = completed is not None and bool(completed.stdout.strip())
        if explained:
            self.emit(completed.stdout.rstrip("\n"))
        if completed is None or completed.returncode not in (EXIT_OK, EXIT_INCOMPLETE) or (
            completed.returncode == EXIT_INCOMPLETE and not explained  # a crash also exits with 1
        ):
            if completed is not None:
                self.show_output(completed)
            return self.stop(
                EXIT_INCOMPLETE,
                f"Stopped: the project update did not finish{f' ({problem})' if problem else ''}. "
                "Run `specfactory update` again to continue.",
            )
        if completed.returncode == EXIT_INCOMPLETE:
            self.onboarding.changes[-1] = "started updating the project, with the result listed above"
            return self.stop(
                EXIT_INCOMPLETE,
                "The project update is incomplete. Resolve anything listed above, then run "
                "`specfactory update` again.",
            )
        return EXIT_OK

    def __call__(self):
        interactive = self.onboarding.interactive
        if self.uv is None:
            return self.stop(EXIT_REFUSED, f"Stopped: updating needs uv. Install it from {UV_INSTALL_URL}.")
        self.emit("Checking for a new version...")
        plan, problem = self.newest_plan()
        if problem:
            return self.stop(EXIT_REFUSED, f"Stopped: {problem}")
        current = parse_version(__version__)
        new_command = current is None or parse_version(plan["version"]) > current
        if new_command and not self.upgradable():
            return self.stop(
                EXIT_REFUSED,
                f"Stopped: version {plan['version']} is available, but this copy of the command ({__version__}) "
                "was not installed in a way that can be updated. Run this once, then run "
                f"`specfactory update` again:\n  {INSTALL_COMMAND}",
            )
        if not new_command:
            # The installed version is the one that will change the project.
            plan, _, _ = inspect_project(
                self.target, self.onboarding, self.root_problem, self.arguments.workspace,
                self.arguments.dry_run,
            )
        if plan["problem"]:
            return self.stop(EXIT_REFUSED, f"Stopped: {plan['problem']}")

        self.show_summary(plan, new_command)
        change_project = any(plan[name] for name in ("add", "update", "finish"))
        outcome = EXIT_INCOMPLETE if plan["conflicts"] else EXIT_OK
        if plan["conflicts"]:
            self.emit("Spec Factory did not create the files marked \"not changed\". "
                      "Move or rename them, then run `specfactory update` again.")
        if self.arguments.dry_run:
            self.show_diff(plan)
        if not (new_command or change_project):
            if not plan["conflicts"]:
                self.emit("Nothing to update.")
            self.kept_note(plan)
            return outcome
        if self.arguments.dry_run:
            self.emit("DRY RUN: nothing was changed.")
            return outcome
        if not (interactive or self.arguments.yes):
            self.emit("Preview only: nothing was changed. To apply it without a terminal, use "
                      "--non-interactive --yes.")
            return outcome
        if interactive and not self.onboarding.approve("Update now?"):
            return self.stop(EXIT_REFUSED, "Declined.")

        if new_command:
            code = self.upgrade_command(plan["version"])
            if code is not None:
                return code
            if self.interrupted and change_project:
                return self.stop(
                    EXIT_INCOMPLETE,
                    "Interrupted. Your project was not changed. Run `specfactory update` again to continue.",
                )
        if change_project:
            code = self.update_project(plan)
            if code != EXIT_OK:
                return code
        parts = [f"the command is now {plan['version']}"] if new_command else []
        if change_project:
            parts.append("in the project, " + (self.file_counts(plan, "added", "updated") or "the record was completed"))
        self.emit("Done: " + "; ".join(parts) + ".")
        if change_project:
            workspace = Path(self.target) / self.onboarding.readiness.WORKSPACE_MANIFEST_PATH
            self.emit("Child repositories were not changed." if os.path.lexists(workspace) else
                      "Review the project changes with `git status`, then commit them.")
        self.kept_note(plan)
        return outcome

    def kept_note(self, plan):
        if plan["keep"]:
            self.emit("To replace a kept file with the new version, run `specfactory refresh`.")
