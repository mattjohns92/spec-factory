"""`specfactory update`: checking, summary, consent, upgrade verification and project changes."""

import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from specfactory import __version__, bundle, cli, refresh, update  # noqa: E402

NEWER = "99.0.0"
RECEIPT = '[tool]\nrequirements = [{ name = "specfactory" }]\n'


def done(code=0, stdout="", stderr=""):
    return subprocess.CompletedProcess([], code, stdout, stderr)


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(os.path.realpath(self.tmp.name))
        self.root = base / "project"
        self.root.mkdir()
        self.tools = base / "tools"
        self.prefix = self.tools / "specfactory"
        self.prefix.mkdir(parents=True)
        self.receipt(RECEIPT)
        self.installer = bundle.load_script("install_factory")
        self.readiness = bundle.load_script("check_factory_readiness")
        self.manifest = self.readiness.MANIFEST_PATH
        self.assets = self.installer._read_source_files("claude")
        self.edited = ".claude/agents/engineer.md"
        self.outdated = ".claude/agents/architect.md"
        self.added = ".claude/skills/factory-python/SKILL.md"
        self.latest = NEWER          # what the package source offers
        self.after_upgrade = NEWER   # what is installed after `uv tool upgrade`
        self.calls = []
        self.prompts = []
        self.before_apply = lambda: None

    def receipt(self, text):
        (self.prefix / "uv-receipt.toml").write_text(text, encoding="utf-8")

    def git_init(self, root=None):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        subprocess.run(["git", "init", "-q", str(root or self.root)], env=env, check=True, capture_output=True)

    def seed(self, *, edit=True, provider_files=None, revision="specfactory-0.8.0", **extra):
        """Install an older version: one outdated, one missing and one edited file."""
        files = dict(self.assets if provider_files is None else provider_files)
        files[self.outdated] = b"older packaged content\n"
        files.pop(self.added)
        for path, data in files.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_bytes(data)
        records = {path: self.readiness.fingerprint(data) for path, data in files.items()}
        document = {"version": 1, "source_revision": revision, "files": records, **extra}
        self.write_manifest(document)
        if edit:
            (self.root / self.edited).write_bytes(b"my own engineer\n")

    def write_manifest(self, document):
        path = self.root / self.manifest
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document), encoding="utf-8")

    def records(self):
        return json.loads((self.root / self.manifest).read_text(encoding="utf-8"))

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file() and ".git" not in p.parts}

    def in_version(self, version, arguments):
        """Run the project side as another version of the package would."""
        output = io.StringIO()
        with mock.patch.object(update, "__version__", version):
            code = cli.main(arguments, stdout=output, interactive=False)
        return done(code, output.getvalue())

    def runner(self, command, cwd, environment, timeout=None, uninterrupted=None):
        self.calls.append(command)
        if command[1:3] == ["tool", "run"]:
            self.assertEqual(command[3], "specfactory@latest")
            if self.latest is None:
                return done(1, "", "error: could not reach the package source")
            return self.in_version(self.latest, command[4:])
        if command[1:] == ["tool", "dir"]:
            return done(0, str(self.tools) + "\n")
        if command[1:3] == ["tool", "upgrade"]:
            self.assertEqual(command[3:], ["specfactory"])
            self.assertTrue(uninterrupted)
            self.upgraded = True
            return done(1, "", "failed to remove file: os error 32")
        if "-c" in command:
            return done(0, self.after_upgrade + "\n") if self.after_upgrade else done(1, "", "No module")
        self.assertEqual(command[:7], [sys.executable, "-I", "-B", "-X", "utf8", "-m", "specfactory"])
        self.assertTrue(uninterrupted)
        self.before_apply()
        return self.in_version(self.after_upgrade if self.commands("upgrade") else __version__, command[7:])

    def commands(self, name):
        return [call for call in self.calls if name in call[1:3]]

    def update(self, *arguments, answers=("y",), interactive=True, which=None, target=None):
        output = io.StringIO()
        iterator = iter(answers)

        def ask(prompt):
            self.prompts.append((prompt, output.getvalue()))
            answer = next(iterator)
            if isinstance(answer, BaseException):
                raise answer
            return answer

        with mock.patch.object(sys, "prefix", str(self.prefix)):
            code = cli.main(
                ["update", *arguments], cwd=str(target or self.root), stdout=output, input_fn=ask,
                interactive=interactive, update_runner=self.runner,
                which=which or (lambda name: name if name in ("git", "uv") else None),
            )
        return code, output.getvalue()

    # command and project ---------------------------------------------------------------------------

    def test_one_confirmation_updates_the_command_and_then_the_project(self):
        self.git_init()
        self.seed()
        code, text = self.update()
        self.assertEqual(code, 0, text)
        self.assertEqual(len(self.prompts), 1)
        summary = self.prompts[0][1]
        self.assertIn(f"Command: {__version__} -> {NEWER}", summary)
        self.assertIn("Project: 1 file to add, 1 to update, 1 kept because you edited them", summary)
        self.assertIn(f"  kept: {self.edited}", summary)
        self.assertNotIn("+++", summary)
        order = [next(i for i, call in enumerate(self.calls) if word in call) for word in ("upgrade", "--apply")]
        self.assertEqual(order, sorted(order))
        for path in (self.outdated, self.added):
            self.assertEqual((self.root / path).read_bytes(), self.assets[path])
        self.assertEqual((self.root / self.edited).read_bytes(), b"my own engineer\n")
        self.assertIn(f"Done: the command is now {NEWER}; in the project, 1 file added, 1 updated.", text)
        self.assertIn("Previous versions are saved in ", text)
        status = subprocess.run(["git", "-C", str(self.root), "status", "--porcelain", "-uall"],
                                capture_output=True, text=True, check=True).stdout
        self.assertNotIn("refresh-backups", status)
        self.assertNotIn("Installed:", text)

        self.calls.clear()
        with mock.patch.object(update, "__version__", NEWER):
            code, text = self.update(answers=())
        self.assertEqual(code, 0, text)
        self.assertIn("Nothing to update.", text)
        self.assertFalse(self.commands("upgrade"))

    def test_only_the_project_is_updated_when_the_command_is_current(self):
        self.git_init()
        self.seed()
        self.latest = __version__
        self.receipt('[tool]\nrequirements = [{ name = "specfactory", specifier = "==0.1" }]\n')
        code, text = self.update()
        self.assertEqual(code, 0, text)
        self.assertIn(f"Command: {__version__} (newest)", text)
        self.assertFalse(self.commands("upgrade"))
        self.assertEqual((self.root / self.outdated).read_bytes(), self.assets[self.outdated])

    def test_an_older_newest_release_never_downgrades(self):
        self.git_init()
        self.seed()
        self.latest = "0.0.1"
        code, text = self.update()
        self.assertEqual(code, 0, text)
        self.assertFalse(self.commands("upgrade"))
        self.assertIn(f"Command: {__version__} (newest)", text)

    def test_outside_a_project_only_the_command_is_offered(self):
        code, text = self.update()
        self.assertEqual(code, 0, text)
        self.assertIn("not installed in this folder", text)
        self.assertIn("specfactory init", text)
        self.assertEqual(len(self.commands("upgrade")), 1)
        self.assertFalse([call for call in self.calls if "--apply" in call])
        self.assertEqual(self.snapshot(), {})

    def test_nothing_is_replaced_in_a_project_made_by_a_later_version(self):
        self.git_init()
        for extra in ({"revision": "specfactory-100.1.0"},
                      {"revision": "mixed", "package": "specfactory-100.1.0"}):
            with self.subTest(extra=extra):
                self.seed(**extra)
                before = self.snapshot()
                code, text = self.update(answers=["y"])
                self.assertEqual(code, 0, text)
                self.assertIn("already uses the later version 100.1.0", text)
                self.assertEqual(self.snapshot(), before)

    def test_mixed_projects_still_record_which_version_updated_them(self):
        self.git_init()
        self.seed()
        self.latest = __version__
        self.assertEqual(self.update()[0], 0)
        self.assertEqual(self.records()["source_revision"], "mixed")
        self.assertEqual(self.records()["package"], f"specfactory-{__version__}")

    # consent ---------------------------------------------------------------------------------------

    def test_declined_or_interrupted_question_changes_nothing(self):
        self.git_init()
        self.seed()
        before = self.snapshot()
        for answer in ("n", "", EOFError(), KeyboardInterrupt()):
            with self.subTest(answer=answer):
                self.calls.clear()
                code, text = self.update(answers=[answer])
                self.assertEqual(code, 2, text)
                self.assertIn("No project changes were made", text)
                self.assertFalse(self.commands("upgrade"))
                self.assertEqual(self.snapshot(), before)

    def test_dry_run_shows_full_differences_and_changes_nothing(self):
        self.git_init()
        self.seed()
        before = self.snapshot()
        code, text = self.update("--dry-run", answers=())
        self.assertEqual(code, 0, text)
        self.assertIn("-older packaged content", text)
        self.assertIn(f"Would add: {self.added}", text)
        self.assertIn(f"+++ {self.added} (proposed)", text)
        self.assertIn("-my own engineer", text)
        self.assertIn(f"Would keep your version of (differences from the new version shown): {self.edited}", text)
        self.assertIn("DRY RUN: nothing was changed.", text)
        self.assertFalse(self.commands("upgrade"))
        self.assertEqual(self.snapshot(), before)

    def test_without_a_terminal_changes_need_both_options(self):
        self.git_init()
        self.seed()
        before = self.snapshot()
        for arguments in ((), ("--non-interactive",)):
            code, text = self.update(*arguments, answers=(), interactive=False)
            self.assertEqual(code, 0, text)
            self.assertIn("Preview only: nothing was changed.", text)
            self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.update("--yes", answers=())[0], 2)
        self.assertEqual(self.update("--non-interactive", "--yes", "--dry-run", answers=())[0], 2)
        self.assertFalse(self.commands("upgrade"))
        code, text = self.update("--non-interactive", "--yes", answers=(), interactive=False)
        self.assertEqual(code, 0, text)
        self.assertEqual(len(self.commands("upgrade")), 1)
        self.assertEqual((self.root / self.outdated).read_bytes(), self.assets[self.outdated])

    # stops before changes --------------------------------------------------------------------------

    def refused(self, *expected, **options):
        before = self.snapshot()
        code, text = self.update(answers=(), **options)
        self.assertEqual(code, 2, text)
        for part in (*expected, "No project changes were made"):
            self.assertIn(part, text)
        self.assertFalse(self.commands("upgrade"))
        self.assertEqual(self.snapshot(), before)
        return text

    def test_unavailable_source_or_uv_stops(self):
        self.git_init()
        self.seed()
        self.latest = None
        self.refused("could not check for a new version", "could not reach the package source")
        self.refused("updating needs uv", which=lambda name: "git" if name == "git" else None)

    def test_installations_that_uv_cannot_upgrade_get_the_one_time_command(self):
        self.git_init()
        self.seed()
        for text in (
            '[tool]\nrequirements = [{ name = "specfactory", specifier = "==0.9.0" }]\n',
            '[tool]\nrequirements = [{ name = "specfactory", path = "C:/x.whl" }]\n',
            '[tool]\nrequirements = [{ name = "specfactory", url = "https://x/x.whl" }]\n',
            '[tool]\nrequirements = [{ name = "other" }]\n', "not toml", '[tool]\nrequirements = "x"\n',
        ):
            with self.subTest(text=text):
                self.receipt(text)
                self.refused(NEWER, update.INSTALL_COMMAND)
        (self.prefix / "uv-receipt.toml").unlink()
        self.refused(update.INSTALL_COMMAND)
        self.receipt(RECEIPT)
        self.tools = self.root  # uv manages another folder
        self.refused(update.INSTALL_COMMAND)

    def test_unusable_answers_from_the_newest_version(self):
        self.git_init()
        self.seed()
        document = json.loads(self.in_version(NEWER, ["project-update", "--target", str(self.root)]).stdout)
        cases = (
            (done(0, json.dumps({**document, "format": 2})), update.INSTALL_COMMAND),
            (done(0, json.dumps({**document, "version": "new"})), update.INSTALL_COMMAND),
            (done(0, json.dumps({**document, "keep": None})), update.INSTALL_COMMAND),
            (done(0, "[]"), "could not check"), (done(0, ""), "could not check"),
            (done(2, json.dumps(document)), "could not check"),
        )
        original = self.runner
        for answer, expected in cases:
            with self.subTest(answer=answer.stdout[:60], expected=expected):
                def runner(command, *args, **kwargs):
                    return answer if command[1:3] == ["tool", "run"] else original(command, *args, **kwargs)
                with mock.patch.object(self, "runner", runner):
                    self.refused(expected)
        for error, expected in ((OSError(), "could not start"), (subprocess.TimeoutExpired("uv", 1), "too long")):
            with mock.patch.object(self, "runner", side_effect=error):
                self.refused(expected)

    def test_unsuitable_folders_stop_before_the_command_is_updated(self):
        self.seed()
        self.refused("not inside a Git working tree")
        self.git_init()
        (self.root / "src").mkdir()
        self.refused("Run `specfactory update` there", str(self.root), target=self.root / "src")
        self.write_manifest({"version": 1, "source_revision": "x", "files": []})
        self.refused("install record", "Restore it")

    def test_the_source_checkout_is_never_updated(self):
        for name in ("src/specfactory", "scripts"):
            (self.root / name).mkdir(parents=True)
        for name in ("pyproject.toml", "scripts/install_factory.py"):
            (self.root / name).write_text("", encoding="utf-8")
        self.refused("source code")

    # failures after consent ------------------------------------------------------------------------

    def test_a_failed_command_update_leaves_the_project_alone(self):
        self.git_init()
        self.seed()
        before = self.snapshot()
        cases = (
            (__version__, f"still {__version__}", "No project changes were made"),
            ("98.0.0", "the command is now 98.0.0", "updated the command to 98.0.0"),
            (None, update.INSTALL_COMMAND, "started updating the command"),
        )
        for installed, expected, account in cases:
            with self.subTest(installed=installed):
                self.after_upgrade = installed
                code, text = self.update()
                self.assertEqual(code, 1, text)
                self.assertIn(expected, text)
                self.assertIn(account, text)
                self.assertIn("os error 32", text)
                self.assertRegex(text, "Your project was not changed|No project changes were made")
                self.assertFalse([call for call in self.calls if "--apply" in call])
                self.assertEqual(self.snapshot(), before)

    def test_changes_after_the_summary_replace_nothing(self):
        self.git_init()
        self.seed()

        def change():
            (self.root / self.outdated).write_bytes(b"edited meanwhile\n")
        self.before_apply = change
        code, text = self.update()
        self.assertEqual(code, 1, text)
        self.assertIn("project files changed after the summary, so none were replaced", text)
        self.assertIn(f"updated the command to {NEWER}", text)
        self.assertEqual((self.root / self.outdated).read_bytes(), b"edited meanwhile\n")
        self.assertFalse((self.root / self.added).exists())

    def test_a_crashed_project_update_is_reported(self):
        self.git_init()
        self.seed()
        self.before_apply = mock.Mock(side_effect=OSError("gone"))
        code, text = self.update()
        self.assertEqual(code, 1, text)
        self.assertIn("the project update did not finish", text)
        self.assertIn("Run `specfactory update` again to continue", text)
        self.assertIn("started updating the project", text)
        crash = done(1, "", "Traceback: broken")
        original = self.runner
        with mock.patch.object(self, "runner", lambda command, *a, **k: (
                crash if "--apply" in command else original(command, *a, **k))):
            code, text = self.update()
        self.assertEqual(code, 1, text)
        self.assertIn("Traceback: broken", text)
        self.assertIn("did not finish", text)

    def test_unknown_files_are_kept_and_reported_as_incomplete(self):
        self.git_init()
        self.seed()
        (self.root / self.added).parent.mkdir(parents=True, exist_ok=True)
        (self.root / self.added).write_bytes(b"mine\n")
        code, text = self.update()
        self.assertEqual(code, 1, text)
        self.assertIn(f"not changed: {self.added}", self.prompts[0][1])
        self.assertEqual((self.root / self.added).read_bytes(), b"mine\n")
        self.assertEqual((self.root / self.outdated).read_bytes(), self.assets[self.outdated])
        self.assertNotIn(self.added, self.records()["files"])
        with mock.patch.object(update, "__version__", NEWER):
            code, text = self.update(answers=())
        self.assertEqual(code, 1, text)
        self.assertIn("Move or rename them", text)

    def test_interrupted_file_replacement_can_always_be_finished(self):
        original = refresh._replacement
        names = (self.added, self.outdated)

        def interrupt(when, exception):
            def replacement(root, directory, relative, *args):
                if relative == self.manifest and when == "record" and self.replaced:
                    raise exception
                if relative in names and when == f"before {relative}":
                    raise exception
                original(root, directory, relative, *args)
                self.replaced += relative in names
                if when == f"after {relative}":
                    raise exception
            return replacement

        class Killed(BaseException):
            pass

        self.git_init()
        self.latest = __version__
        for exception in (KeyboardInterrupt(), Killed()):
            for when in [f"{side} {name}" for side in ("before", "after") for name in names] + ["record"]:
                with self.subTest(when=when, exception=type(exception).__name__):
                    self.replaced = 0
                    (self.root / self.added).unlink(missing_ok=True)
                    self.seed()
                    with mock.patch.object(refresh, "_replacement", interrupt(when, exception)):
                        try:
                            code, text = self.update()
                            self.assertEqual(code, 1, text)
                            self.assertIn("specfactory update", text)
                        except Killed:
                            pass
                    code, text = self.update()
                    self.assertEqual(code, 0, text)
                    for name in names:
                        self.assertEqual((self.root / name).read_bytes(), self.assets[name])
                    self.assertEqual((self.root / self.edited).read_bytes(), b"my own engineer\n")
                    self.assertIn("Nothing to update.", self.update(answers=())[1])

    def test_a_killed_update_is_finished_even_by_a_later_release(self):
        original = refresh._replacement

        class Killed(BaseException):
            pass

        def replacement(root, directory, relative, *args):
            original(root, directory, relative, *args)
            if relative == self.outdated:
                raise Killed

        self.git_init()
        self.latest = __version__
        self.seed()
        with mock.patch.object(refresh, "_replacement", replacement), self.assertRaises(Killed):
            self.update()
        later = {**self.assets, self.outdated: b"an even newer version\n"}
        with mock.patch.object(self.installer, "_read_source_files", return_value=later):
            code, text = self.update()
        self.assertEqual(code, 0, text)
        self.assertEqual((self.root / self.outdated).read_bytes(), b"an even newer version\n")
        self.assertEqual((self.root / self.edited).read_bytes(), b"my own engineer\n")
        # Once nothing is unfinished, restoring an older version by hand counts as the user's edit.
        (self.root / self.outdated).write_bytes(self.assets[self.outdated])
        with mock.patch.object(self.installer, "_read_source_files", return_value=later):
            self.assertIn(f"kept: {self.outdated}", self.update(answers=())[1])

    def test_a_record_lost_by_a_kill_is_located(self):
        self.git_init()
        self.latest = __version__
        self.seed()
        self.assertEqual(self.update()[0], 0)
        (self.root / self.manifest).unlink()
        text = self.refused("install record", "is missing", "Copy ")
        saved = Path(text.split("Copy ")[1].split(" to ")[0])
        self.assertTrue(saved.is_file())
        (self.root / self.manifest).write_bytes(saved.read_bytes())
        self.assertEqual(self.update()[0], 0)
        self.assertIn("Nothing to update.", self.update(answers=())[1])

    def test_files_for_a_provider_that_is_not_installed_are_ignored(self):
        self.git_init()
        self.latest = __version__
        for provider, other in (("claude", ".github/agents/architect.agent.md"),
                                ("copilot", ".claude/agents/architect.md")):
            with self.subTest(provider=provider):
                for path in (*self.installer._read_source_files("both"), self.manifest):
                    (self.root / path).unlink(missing_ok=True)
                files = self.installer._read_source_files(provider)
                for path, data in {**files, other: b"mine\n"}.items():
                    (self.root / path).parent.mkdir(parents=True, exist_ok=True)
                    (self.root / path).write_bytes(data)
                self.write_manifest({"version": 1, "source_revision": "x", "files": {
                    path: self.readiness.fingerprint(data) for path, data in files.items()}})
                code, text = self.update(answers=())
                self.assertEqual(code, 0, text)
                self.assertIn("Nothing to update.", text)
                self.assertNotIn(other, text)

    # classification --------------------------------------------------------------------------------

    def test_line_endings_alone_are_not_an_update_or_an_edit(self):
        self.git_init()
        self.seed(edit=False)
        self.latest = __version__
        for path in self.records()["files"]:
            data = (self.root / path).read_bytes()
            (self.root / path).write_bytes(data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        code, text = self.update()
        self.assertEqual(code, 0, text)
        self.assertIn("Project: 1 file to add, 1 to update\n", self.prompts[0][1])

    def test_no_provider_or_model_preference_is_added(self):
        self.git_init()
        self.seed()
        preferences = self.root / self.readiness.PREFERENCES_PATH
        preferences.parent.mkdir(parents=True, exist_ok=True)
        preferences.write_bytes(b'{"mine": 1}')
        self.assertEqual(self.update()[0], 0)
        self.assertEqual(preferences.read_bytes(), b'{"mine": 1}')
        self.assertFalse((self.root / ".github/agents").exists())
        self.assertFalse((self.root / ".specify").exists())

    def test_a_workspace_is_recognized_and_its_repositories_are_untouched(self):
        self.assets = self.installer._read_source_files("copilot")
        self.edited = ".github/agents/engineer.agent.md"
        self.outdated = ".github/agents/architect.agent.md"
        self.added = ".github/skills/factory-python/SKILL.md"
        for name in ("one", "two"):
            (self.root / name).mkdir()
            self.git_init(self.root / name)
        self.seed()
        record = self.root / self.readiness.WORKSPACE_MANIFEST_PATH
        record.parent.mkdir(exist_ok=True)
        record.write_text("{}", encoding="utf-8")
        for arguments in ((), ("--workspace",)):
            code, text = self.update(*arguments)
            self.assertEqual(code, 0, text)
            self.assertEqual("Child repositories were not changed." in text, not arguments)
            self.assertNotIn("git status", text)
        self.assertEqual((self.root / self.outdated).read_bytes(), self.assets[self.outdated])
        self.assertEqual([p.name for name in ("one", "two") for p in (self.root / name).iterdir()], [".git"] * 2)
        self.calls.clear()
        self.refused("Run `specfactory update` there", target=self.root / "one")

    # interface -------------------------------------------------------------------------------------

    def test_help_shows_only_init_and_update(self):
        with mock.patch("sys.stdout", io.StringIO()) as output:
            cli.main(["--help"])
        self.assertIn("{init,update}", output.getvalue())
        for name in ("refresh", "upgrade", update.PROJECT_COMMAND):
            self.assertNotIn(name, output.getvalue())

    def test_a_stale_fingerprint_changes_nothing(self):
        self.git_init()
        self.seed()
        before = self.snapshot()
        result = self.in_version(NEWER, ["project-update", "--target", str(self.root), "--apply", "x"])
        self.assertEqual(result.returncode, update.EXIT_PLAN_CHANGED)
        self.assertEqual(self.snapshot(), before)

    def test_ctrl_c_waits_for_a_command_that_is_replacing_files(self):
        """Send a real Ctrl+C to a separate console or session while the command runs."""
        driver = Path(self.tmp.name) / "driver.py"
        driver.write_text(
            "import ctypes, json, os, pathlib, signal, sys, threading\n"
            f"sys.path.insert(0, {str(Path(update.__file__).parents[1])!r})\n"
            "from specfactory import update\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "if os.name == 'nt':\n"
            "    ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False)\n"
            "    press = lambda: ctypes.windll.kernel32.GenerateConsoleCtrlEvent(0, 0)\n"
            "else:\n"
            "    press = lambda: os.killpg(0, signal.SIGINT)\n"
            "child = [sys.executable, '-c', \"import time; time.sleep(3); print('finished')\"]\n"
            "pressed = []\n"
            "threading.Timer(1.5, press).start()\n"
            "try:\n"
            "    options = {'uninterrupted': lambda: pressed.append(1)} if sys.argv[2] == 'yes' else {}\n"
            "    result = update.run(child, None, dict(os.environ), **options).stdout.strip()\n"
            "except KeyboardInterrupt:\n"
            "    result = 'stopped'\n"
            "pathlib.Path(sys.argv[1]).write_text(json.dumps([result, len(pressed)]))\n",
            encoding="utf-8",
        )
        options = {"start_new_session": True}
        if os.name == "nt":
            hidden = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=0)
            options = {"creationflags": subprocess.CREATE_NEW_CONSOLE, "startupinfo": hidden}
        running = {}
        for shielded in ("yes", "no"):
            output = Path(self.tmp.name) / f"{shielded}.json"
            running[shielded] = output, subprocess.Popen(
                [sys.executable, str(driver), str(output), shielded], **options)
        for _, process in running.values():
            process.wait(timeout=60)
        self.assertEqual(json.loads(running["yes"][0].read_text()), ["finished", 1])
        self.assertEqual(json.loads(running["no"][0].read_text()), ["stopped", 0])

    def test_ctrl_c_during_the_command_update_leaves_the_project_for_later(self):
        self.git_init()
        self.seed()
        before = self.snapshot()
        original = self.runner

        def runner(command, *args, uninterrupted=None, **kwargs):
            if "upgrade" in command:
                uninterrupted()
                uninterrupted()
            return original(command, *args, uninterrupted=uninterrupted, **kwargs)
        with mock.patch.object(self, "runner", runner):
            code, text = self.update()
        self.assertEqual(code, 1, text)
        self.assertEqual(text.count("Finishing this step"), 1)
        self.assertIn("Your project was not changed. Run `specfactory update` again", text)
        self.assertIn(f"updated the command to {NEWER}", text)
        self.assertEqual(self.snapshot(), before)

    @unittest.skipUnless(os.name == "nt", "only Windows limits path length")
    def test_long_project_paths_are_updated(self):
        self.root = self.root / ("d" * (165 - len(str(self.root))))
        self.root.mkdir()
        self.addCleanup(shutil.rmtree, "\\\\?\\" + str(self.root / ".factory"))
        self.git_init()
        self.seed()
        code, text = self.update()
        self.assertEqual(code, 0, text)
        self.assertEqual((self.root / self.outdated).read_bytes(), self.assets[self.outdated])


if __name__ == "__main__":
    unittest.main()
