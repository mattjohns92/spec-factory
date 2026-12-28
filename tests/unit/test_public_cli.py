import hashlib
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))
sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))

import specfactory  # noqa: E402
from specfactory import bundle, cli, project_setup  # noqa: E402


READINESS = bundle.load_script("check_factory_readiness")
SPEC_KIT_FILES = READINESS.SPECKIT_FILES
MANAGED = tuple((*READINESS.COPILOT_FILES, *READINESS.COMMON_MANAGED_FILES))
MANIFEST = READINESS.MANIFEST_PATH
PREFERENCES = READINESS.PREFERENCES_PATH
DRY_PLAN = "PLAN-SENTINEL: 9 create, 0 unchanged, 0 conflict\nDRY RUN: nothing was changed."
REAL_OK = (
    "[created]   scripts/specialist_models.py\nInstalled 10 file(s).\nInstalled readiness check:\n"
    "[PASS] speckit-config: ok\nVerdict: ready with limitations\n"
    "Limitations: authentication, live dispatch, effective sandbox enforcement\nNext steps:\n"
)
REAL_NOT_READY = "Installed 10 file(s).\nInstalled readiness check:\n[FAIL] interactive-hooks: policy missing\nVerdict: not ready\n"


class World:
    """A fake machine and project: tools on PATH, Spec Kit state, and a chronological event log."""

    def __init__(self, target, *, specify=True, spec_kit="ok", uv=True, python=True,
                 integration="copilot"):
        self.target = str(target)
        self.tools = {"git": "/bin/git"}
        if specify:
            self.tools["specify"] = "/bin/specify"
        if uv:
            self.tools["uv"] = "/bin/uv"
        if python:
            self.tools["python"] = "/bin/python"
        self.python_version = "Python 3.11.0"
        self.active_integration = integration
        self.toplevel = self.target
        self.events = []
        self.output = io.StringIO()
        self.integration_ok = False
        self.cli_install_status = 0
        self.cli_install_on_path = True
        self.dry = (0, DRY_PLAN)
        self.real = (0, REAL_OK)
        self.spec_kit_result = (0, "")
        self.spec_kit_completes = True
        self.cache_works = True
        self.spec_kit_leaves = ()
        if spec_kit == "ok":
            self.make_spec_kit_valid()
        elif spec_kit == "incomplete":
            (Path(self.target) / ".specify").mkdir()

    def make_spec_kit_valid(self):
        for relative in SPEC_KIT_FILES:
            path = Path(self.target) / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n", encoding="utf-8")
        self.integration_ok = True

    def which(self, name):
        return self.tools.get(name)

    def query(self, arguments, cwd=None, timeout=None):
        arguments = list(arguments)
        self.events.append(("query", arguments))
        done = subprocess.CompletedProcess
        if arguments[1:3] == ["tool", "run"]:
            assert arguments[3:6] == ["--from", "specify-cli==1.0.6", "specify"], arguments
            if not self.cache_works:
                return done(arguments, 1, "", "offline")
            arguments = arguments[5:]
        if arguments[:1] == ["git"]:
            return done(arguments, 0, self.toplevel + "\n", "")
        if arguments[1:] == ["--version"]:
            if arguments[0] == self.tools.get("python"):
                return done(arguments, 0, self.python_version + "\n", "")
            return done(arguments, 0, "specify 1.0.6\n", "")
        if arguments[1:] == ["integration", "status", "--json"]:
            if not self.integration_ok:
                return done(arguments, 1, "", "no integration")
            document = {
                "status": "ok", "default_integration": self.active_integration,
                "installed_integrations": [self.active_integration], "missing_managed_files": 0,
                "modified_managed_files": 0, "invalid_manifest_paths": 0,
                "unchecked_manifests": 0, "findings": [],
            }
            return done(arguments, 0, json.dumps(document), "")
        raise AssertionError(f"unexpected query: {arguments}")

    def setup(self, arguments, cwd):
        arguments = list(arguments)
        self.events.append(("setup", arguments, cwd))
        if arguments[1:3] == ["tool", "install"]:
            if self.cli_install_status == 0 and self.cli_install_on_path:
                self.tools["specify"] = "/bin/specify"
            return self.cli_install_status
        raise AssertionError(f"unexpected setup command: {arguments}")

    def spec_kit(self, arguments, cwd, environment):
        arguments = list(arguments)
        self.events.append(("spec-kit", arguments, cwd))
        for relative in self.spec_kit_leaves:
            path = Path(self.target) / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n", encoding="utf-8")
        if isinstance(self.spec_kit_result, BaseException):
            raise self.spec_kit_result
        if self.spec_kit_completes:
            self.active_integration = arguments[arguments.index("--integration") + 1]
            self.make_spec_kit_valid()
        status, text = self.spec_kit_result
        return subprocess.CompletedProcess(arguments, status, text, "")

    def script(self, arguments, cwd, environment):
        arguments = list(arguments)
        self.events.append(("script", arguments, dict(environment)))
        done = subprocess.CompletedProcess
        script = Path(arguments[2])
        if script.name == "install_factory.py":
            assert Path(arguments[2]).parent.parent == bundle.asset_root()
            status, text = self.dry if "--dry-run" in arguments else self.real
            return done(arguments, status, text, "")
        if script.name == "specialist_models.py":
            if arguments[3] == "set-preset":
                path = Path(self.target) / PREFERENCES
                path.parent.mkdir(exist_ok=True)
                path.write_text("{}\n", encoding="utf-8")
            return done(arguments, 0, "ok\n", "")
        raise AssertionError(f"unexpected script: {arguments}")

    def commands(self, kind):
        return [event for event in self.events if event[0] == kind]

    def engine_runs(self, dry):
        return [
            event for event in self.commands("script")
            if Path(event[1][2]).name == "install_factory.py" and (("--dry-run" in event[1]) == dry)
        ]

    def helper_runs(self):
        return [e for e in self.commands("script") if Path(e[1][2]).name == "specialist_models.py"]

    def prompts(self):
        return [event for event in self.events if event[0] == "prompt"]

    def order(self):
        """Compact chronological summary of prompts, setup and engine runs."""
        summary = []
        for event in self.events:
            if event[0] == "prompt":
                summary.append("prompt")
            elif event[0] == "setup":
                summary.append("setup:" + " ".join(event[1][1:3]))
            elif event[0] == "spec-kit":
                summary.append("spec-kit")
            elif event[0] == "script" and Path(event[1][2]).name == "install_factory.py":
                summary.append("engine:dry" if "--dry-run" in event[1] else "engine:real")
        return summary


class PublicCliCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.target = Path(os.path.realpath(temporary.name))

    def world(self, **options):
        return World(self.target, **options)

    def run_cli(self, world, *argv, answers=(), interactive=True, cwd=None):
        pending = list(answers)

        def ask(prompt):
            world.events.append(("prompt", prompt, world.output.getvalue()))
            if not pending:
                raise AssertionError(f"unexpected prompt: {prompt}")
            return pending.pop(0)

        code = cli.main(
            list(argv), stdout=world.output, environment={"PATH": "", "FACTORY_X": "1", "PYTHONPATH": "p"},
            which=world.which, query_runner=world.query, setup_runner=world.setup,
            script_runner=world.script, input_fn=ask, interactive=interactive,
            cwd=str(cwd or self.target), spec_kit_runner=world.spec_kit,
        )
        self.assertEqual(pending, [], "scripted answers were not all consumed")
        return code

    def text(self, world):
        return world.output.getvalue()


class ParsingAndTargetTests(PublicCliCase):
    def test_bad_arguments_exit_2_without_any_action(self):
        import contextlib

        for argv in ([], ["factory"], ["init", "--force"], ["init", "--provider", "invalid"]):
            world = self.world()
            with self.subTest(argv=argv), contextlib.redirect_stderr(io.StringIO()):
                code = self.run_cli(world, *argv)
            self.assertEqual(code, 2)
            self.assertEqual(world.events, [])

    def test_target_defaults_to_the_current_directory(self):
        world = self.world()
        self.assertEqual(self.run_cli(world, "init", "--dry-run"), 0)
        self.assertIn(f"Target: {self.target}", self.text(world))
        arguments = world.engine_runs(dry=True)[0][1]
        self.assertEqual(arguments[arguments.index("--target") + 1], str(self.target))
        self.assertEqual(arguments[arguments.index("--provider") + 1], "copilot")

    def test_explicit_target_is_used_instead_of_the_current_directory(self):
        world = self.world()
        elsewhere = tempfile.TemporaryDirectory()
        self.addCleanup(elsewhere.cleanup)
        code = self.run_cli(world, "init", "--dry-run", "--target", str(self.target), cwd=elsewhere.name)
        self.assertEqual(code, 0)
        self.assertIn(f"Target: {self.target}", self.text(world))

    def test_missing_target_directory_is_refused(self):
        world = self.world()
        code = self.run_cli(world, "init", "--target", str(self.target / "nope"))
        self.assertEqual(code, 2)
        self.assertEqual(world.events, [])
        self.assertIn("existing directory", self.text(world))

    def test_explicit_provider_is_forwarded(self):
        world = self.world(integration="claude")
        code = self.run_cli(world, "init", "--provider", "claude", "--dry-run")

        self.assertEqual(code, 0)
        arguments = world.engine_runs(dry=True)[0][1]
        self.assertEqual(arguments[arguments.index("--provider") + 1], "claude")
        self.assertIn("Spec Kit in this project: [PASS]", self.text(world))

    def test_provider_mismatch_is_refused_before_any_installer_or_setup_action(self):
        world = self.world(integration="copilot")
        code = self.run_cli(world, "init", "--provider", "claude", "--dry-run")

        self.assertEqual(code, 2)
        self.assertIn("do not match active Spec Kit integration copilot", self.text(world))
        self.assertIn("specify integration switch claude", self.text(world))
        self.assertEqual(world.commands("script"), [])
        self.assertEqual(world.commands("setup"), [])

    def test_both_mode_accepts_one_active_supported_integration(self):
        world = self.world(integration="claude")
        code = self.run_cli(world, "init", "--provider", "both", "--dry-run")

        self.assertEqual(code, 0)
        self.assertIn("Spec Kit in this project: [PASS]", self.text(world))
        self.assertEqual(
            world.engine_runs(dry=True)[0][1][world.engine_runs(dry=True)[0][1].index("--provider") + 1],
            "both",
        )

    def test_factory_install_never_switches_spec_kit_or_passes_force(self):
        for provider, integration in (("copilot", "copilot"), ("claude", "claude"), ("both", "copilot")):
            with self.subTest(provider=provider):
                world = self.world(integration=integration)
                code = self.run_cli(world, "init", "--provider", provider, answers=["y"])

                self.assertEqual(code, 0)
                commands = [
                    event[1]
                    for event in world.events
                    if event[0] in ("query", "setup", "script")
                ]
                self.assertFalse(any("--force" in command for command in commands))
                self.assertFalse(
                    any(command[1:3] == ["integration", "switch"] for command in commands)
                )

    def test_a_subdirectory_of_a_repository_is_refused_naming_the_root(self):
        world = self.world()
        sub = self.target / "sub"
        sub.mkdir()
        world.toplevel = str(self.target)
        code = self.run_cli(world, "init", "--target", str(sub))
        self.assertEqual(code, 2)
        self.assertIn("not the Git project root", self.text(world))
        self.assertIn(str(self.target), self.text(world))
        self.assertEqual(world.commands("setup"), [])
        self.assertEqual(world.commands("script"), [])

    def test_a_directory_outside_any_repository_is_refused(self):
        world = self.world()

        def failing(arguments, cwd=None, timeout=None):
            return subprocess.CompletedProcess(arguments, 128, "", "fatal")

        world.query = failing
        code = self.run_cli(world, "init")
        self.assertEqual(code, 2)
        self.assertIn("not inside a Git working tree", self.text(world))

    def test_git_missing_is_refused(self):
        world = self.world()
        del world.tools["git"]
        self.assertEqual(self.run_cli(world, "init"), 2)
        self.assertIn("git was not found", self.text(world))

    def test_no_factory_command_alias_is_offered(self):
        parser = cli._build_parser()
        self.assertEqual(parser.prog, "specfactory")
        self.assertNotIn("factory", parser._subparsers._group_actions[0].choices)
        self.assertEqual(list(parser._subparsers._group_actions[0].choices), ["init", "update", "project-update", "upgrade", "refresh"])


class WorkspaceCliTests(PublicCliCase):
    def test_workspace_rejects_claude_and_both_before_inspection_or_writes(self):
        for provider in ("claude", "both"):
            world = self.world()
            with self.subTest(provider=provider):
                code = self.run_cli(world, "init", "--workspace", "--provider", provider)
                self.assertEqual(code, 2)
                self.assertIn("workspace installation supports only", self.text(world))
                self.assertEqual(world.events, [])

    def test_missing_workspace_spec_kit_gives_manual_root_setup_instructions(self):
        world = self.world(spec_kit="none")
        repositories = [
            {"path": "clients/web", "branch": "main", "head": "abc123", "clean": True, "dirty_paths": 0},
            {"path": "services/api", "branch": "main", "head": "def456", "clean": True, "dirty_paths": 0},
        ]
        with mock.patch.object(READINESS, "discover_workspace_repositories", return_value=(repositories, None)):
            code = self.run_cli(world, "init", "--workspace", "--dry-run")

        self.assertEqual(code, 2)
        self.assertIn("specify init --here --integration copilot", self.text(world))
        self.assertIn("review its merge prompt", self.text(world))
        self.assertIn("never uses --force", self.text(world))
        self.assertEqual(world.commands("script"), [])
        self.assertEqual(world.commands("setup"), [])

    def test_workspace_mode_forwards_flag_and_does_not_prompt_for_preferences(self):
        world = self.world()
        repositories = [
            {"path": "clients/web", "branch": "main", "head": "abc123", "clean": True, "dirty_paths": 0},
            {"path": "services/api", "branch": "main", "head": "def456", "clean": False, "dirty_paths": 1},
        ]
        with mock.patch.object(READINESS, "discover_workspace_repositories", return_value=(repositories, None)):
            code = self.run_cli(world, "init", "--workspace", answers=["y"])

        self.assertEqual(code, 0, self.text(world))
        self.assertEqual(len(world.prompts()), 1)
        self.assertEqual(world.helper_runs(), [])
        self.assertIn("services/api (branch main; HEAD def456; dirty (1 path(s)))", self.text(world))
        self.assertIn("child repositories were not modified", self.text(world))
        self.assertTrue(all("--workspace" in event[1] for event in world.engine_runs(dry=True)))
        self.assertTrue(all("--workspace" in event[1] for event in world.engine_runs(dry=False)))
        arguments = world.engine_runs(dry=True)[0][1]
        self.assertEqual(arguments[arguments.index("--target") + 1], str(self.target))

    def test_a_workspace_with_another_integration_is_refused_even_without_the_command(self):
        for specify in (True, False):
            world = self.world(integration="claude", specify=specify)
            repositories = [
                {"path": path, "branch": "main", "head": "abc123", "clean": True, "dirty_paths": 0}
                for path in ("clients/web", "services/api")
            ]
            with self.subTest(specify=specify), mock.patch.object(
                READINESS, "discover_workspace_repositories", return_value=(repositories, None)
            ):
                self.assertEqual(self.run_cli(world, "init", "--workspace"), 2)
                self.assertIn("no valid Spec Kit Copilot integration", self.text(world))
                self.assertEqual(world.order(), [])

    def test_a_workspace_that_cannot_be_checked_is_not_told_to_initialize(self):
        world = self.world(specify=False)
        world.cache_works = False
        repositories = [
            {"path": path, "branch": "main", "head": "abc123", "clean": True, "dirty_paths": 0}
            for path in ("clients/web", "services/api")
        ]
        with mock.patch.object(READINESS, "discover_workspace_repositories", return_value=(repositories, None)):
            self.assertEqual(self.run_cli(world, "init", "--workspace"), 2)
        self.assertIn("leave it as it is", self.text(world))
        self.assertNotIn("specify init", self.text(world))

    def test_declining_workspace_install_never_runs_the_real_installer(self):
        world = self.world()
        repositories = [
            {"path": "clients/web", "branch": "main", "head": "abc123", "clean": True, "dirty_paths": 0},
            {"path": "services/api", "branch": "main", "head": "def456", "clean": True, "dirty_paths": 0},
        ]
        with mock.patch.object(READINESS, "discover_workspace_repositories", return_value=(repositories, None)):
            code = self.run_cli(world, "init", "--workspace", answers=["n"])

        self.assertEqual(code, 2)
        self.assertEqual(len(world.engine_runs(dry=True)), 1)
        self.assertEqual(world.engine_runs(dry=False), [])
        self.assertEqual(world.helper_runs(), [])
        self.assertIn("Declined", self.text(world))


class PreviewAndConsentTests(PublicCliCase):
    def test_dry_run_is_read_only_asks_nothing_and_runs_only_the_engine_dry_run(self):
        world = self.world()
        code = self.run_cli(world, "init", "--dry-run")
        self.assertEqual(code, 0)
        self.assertEqual(world.prompts(), [])
        self.assertEqual(world.commands("setup"), [])
        self.assertEqual(world.engine_runs(dry=False), [])
        self.assertEqual(len(world.engine_runs(dry=True)), 1)
        self.assertIn("PLAN-SENTINEL", self.text(world))
        self.assertIn("DRY RUN: nothing was changed", self.text(world))

    def test_dry_run_without_spec_kit_shows_the_steps_and_does_nothing(self):
        world = self.world(specify=False, spec_kit="none")
        self.assertEqual(self.run_cli(world, "init", "--dry-run"), 0)
        self.assertEqual(world.order(), ["engine:dry"])
        text = self.text(world)
        for fragment in ("will ask whether to use Claude or Copilot", "Install the Spec Kit command",
                         "Set up Spec Kit for Copilot", "PLAN-SENTINEL"):
            self.assertIn(fragment, text)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_an_already_complete_installation_asks_nothing(self):
        world = self.world()
        world.dry = (0, "[exclude]   already ignored; no change\nPlan: 0 create, 34 unchanged, 0 conflict")
        self.assertEqual(self.run_cli(world, "init"), 0)
        self.assertEqual(world.order(), ["engine:dry"])
        self.assertIn("already installed", self.text(world))

    def test_pending_metadata_or_exclude_changes_still_need_confirmation(self):
        for line, words in (
            ("[update]    records/manifest.json", "Update the existing install record: records/manifest.json"),
            ("[exclude]   append '/x' to y/exclude (creates y)", "out of Git, using y/exclude\n"),
            ("[cleanup]   a/.b.sf-tmp: remove leftover temporary file", "left by an earlier run: a/.b.sf-tmp"),
        ):
            for created in (0, 29):
                world = self.world()
                world.dry = (0, f"{line}\nPlan: {created} create, 34 unchanged, 0 conflict")
                with self.subTest(line=line, created=created):
                    self.run_cli(world, "init", answers=["y"])
                    self.assertEqual(world.order(), ["engine:dry", "prompt", "engine:real"])
                    self.assertIn(words, world.prompts()[0][2])
                    self.assertNotIn("Add 0", world.prompts()[0][2])

    def test_a_slow_first_start_of_the_new_spec_kit_command_is_waited_for(self):
        world = self.world(specify=False, spec_kit="absent", integration="claude")
        original, slept = world.query, []

        def query(arguments, cwd=None, timeout=None):
            if list(arguments) == ["/bin/specify", "--version"] and not slept:
                slept.append(timeout)
                if timeout < 60:
                    raise subprocess.TimeoutExpired(arguments, timeout)
            return original(arguments, cwd, timeout)
        world.query = query
        self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 0, self.text(world))
        self.assertEqual(slept, [cli.FIRST_START_TIMEOUT_SECONDS])

    def test_the_plan_says_when_git_ignores_the_new_files(self):
        world = self.world()
        world.dry = (0, "[warning]   .claude/a is ignored by .gitignore:1:.claude/; it will not be shared\n"
                        "Plan: 3 create, 0 unchanged, 0 conflict")
        self.run_cli(world, "init", answers=["y"])
        self.assertIn("Git ignores 1 of these files (for example .claude/a)", world.prompts()[0][2])

    def test_edited_and_outdated_files_get_the_command_that_resolves_them(self):
        for name, content in (("old", b"installed"), ("mine", b"edited")):
            (self.target / name).write_bytes(content)
        (self.target / MANIFEST).parent.mkdir(parents=True)
        recorded = READINESS.fingerprint(b"installed")
        (self.target / MANIFEST).write_text(
            json.dumps({"files": {"old": recorded, "mine": recorded}}), encoding="utf-8")
        world = self.world()
        world.dry = (1, "[conflict]  old: different content\n[conflict]  mine: different content")
        self.assertEqual(self.run_cli(world, "init"), 1)
        text = self.text(world)
        self.assertIn("1 of its files differ from this version. Run `specfactory update` first.", text)
        self.assertIn("  mine\nTo choose which to replace with the new version, run `specfactory refresh`.", text)
        self.assertNotIn("Move or rename", text)

    def test_many_conflicts_are_shortened(self):
        world = self.world()
        world.dry = (1, "\n".join(f"[conflict]  file{n}: different content" for n in range(30)))
        self.assertEqual(self.run_cli(world, "init"), 1)
        text = self.text(world)
        self.assertEqual(text.count("[conflict]"), 10)
        self.assertIn("... and 20 more", text)

    def test_updating_is_not_suggested_for_files_that_are_the_users_own(self):
        (self.target / MANIFEST).parent.mkdir(parents=True)
        (self.target / MANIFEST).write_text('{"files": {"other": "sha256:x"}}', encoding="utf-8")
        for output in ("[conflict]  mine: different content", "Refused: preferences are already tracked by Git"):
            world = self.world()
            world.dry = (2, output)
            with self.subTest(output=output):
                self.assertEqual(self.run_cli(world, "init"), 2)
                self.assertNotIn("specfactory refresh", self.text(world))
                self.assertNotIn("specfactory update", self.text(world))
                self.assertIn(output, self.text(world))

    def test_a_preview_with_conflicts_does_not_promise_an_installation(self):
        world = self.world()
        world.dry = (1, "[conflict]  x: different content")
        self.assertEqual(self.run_cli(world, "init", "--dry-run"), 1)
        self.assertNotIn("This will:", self.text(world))

    def test_valid_project_has_a_single_install_prompt_after_the_engine_plan(self):
        world = self.world()
        code = self.run_cli(world, "init", answers=["y"])
        self.assertEqual(code, 0)
        self.assertEqual(world.order(), ["engine:dry", "prompt", "engine:real"])
        self.assertIn("This will:", world.prompts()[0][2])
        self.assertEqual(world.commands("setup"), [])

    def test_declining_the_install_changes_nothing(self):
        for answer in ("n", "", "no", "maybe", "yes please"):
            world = self.world()
            with self.subTest(answer=answer):
                code = self.run_cli(world, "init", answers=[answer])
                self.assertEqual(code, 2)
                self.assertEqual(world.engine_runs(dry=False), [])
                self.assertIn("No project changes were made", self.text(world))

    def test_eof_at_a_prompt_is_a_decline(self):
        world = self.world()

        def eof(prompt):
            raise EOFError

        code = cli.main(
            ["init"], stdout=world.output, environment={"PATH": ""}, which=world.which,
            query_runner=world.query, setup_runner=world.setup, script_runner=world.script,
            input_fn=eof, interactive=True, cwd=str(self.target),
        )
        self.assertEqual(code, 2)
        self.assertEqual(world.engine_runs(dry=False), [])

    def test_installer_conflict_in_the_dry_run_stops_before_any_prompt(self):
        world = self.world()
        world.dry = (1, "[conflict]  .github/agents/engineer.agent.md: different content\nPlan: 8 create, 0 unchanged, 1 conflict")
        code = self.run_cli(world, "init")
        self.assertEqual(code, 1)
        self.assertEqual(world.prompts(), [])
        self.assertEqual(world.engine_runs(dry=False), [])

    def test_installer_refusal_exit_status_is_preserved(self):
        world = self.world()
        world.dry = (2, "Refused: .factory/model-preferences.json is already tracked by Git")
        self.assertEqual(self.run_cli(world, "init"), 2)
        self.assertEqual(world.engine_runs(dry=False), [])

    def test_engine_result_and_exit_status_are_preserved(self):
        for status in (1, 2, 3):
            world = self.world()
            world.real = (status, "installer output\n")
            with self.subTest(status=status):
                self.assertEqual(self.run_cli(world, "init", answers=["y"]), status)

    def test_engine_runs_the_bundled_script_without_bytecode_or_inherited_overrides(self):
        world = self.world()
        self.run_cli(world, "init", answers=["y"])
        for event in world.commands("script"):
            arguments, environment = event[1], event[2]
            self.assertEqual(arguments[:2], [sys.executable, "-B"])
            self.assertEqual(Path(arguments[2]), bundle.asset_root() / "scripts" / "install_factory.py")
            self.assertNotIn("PYTHONPATH", environment)
            self.assertFalse(any(key.startswith("FACTORY_") for key in environment))
            self.assertEqual(environment["PYTHONDONTWRITEBYTECODE"], "1")

    def test_prerequisite_findings_are_reported_exactly(self):
        world = self.world()
        world.tools.pop("uv")
        world.python_version = "Python 3.9.1"
        self.run_cli(world, "init", "--dry-run")
        text = self.text(world)
        self.assertIn("Spec Kit command: [PASS]", text)
        self.assertIn(
            "Copilot CLI (readiness check only; VS Code Copilot Chat is the primary path): "
            "NOT FOUND on PATH; optional for installed-project readiness",
            text,
        )
        self.assertIn("Spec Kit in this project: [PASS]", text)
        self.assertIn("uv: not found", text)
        self.assertIn("older than 3.11", text)

    def test_missing_python_on_path_is_reported_as_a_finding_not_a_blocker(self):
        world = self.world(python=False)
        self.assertEqual(self.run_cli(world, "init", "--dry-run"), 0)
        self.assertIn("install Python 3.11+", self.text(world))


class ProviderDetectionTests(PublicCliCase):
    def provider(self, world):
        arguments = world.engine_runs(dry=True)[0][1]
        return arguments[arguments.index("--provider") + 1]

    def test_the_active_integration_selects_the_provider_without_a_question(self):
        for integration in ("claude", "copilot"):
            for argv, answers in ((["init"], ["y"]), (["init", "--non-interactive", "--yes"], [])):
                world = self.world(integration=integration)
                with self.subTest(integration=integration, argv=argv):
                    self.assertEqual(self.run_cli(world, *argv, answers=answers), 0)
                    self.assertEqual(self.provider(world), integration)
                    self.assertEqual(len(world.prompts()), len(answers))

    def test_an_unsupported_active_integration_stops_without_switching(self):
        world = self.world(integration="gemini")
        self.assertEqual(self.run_cli(world, "init"), 2)
        self.assertIn("active Spec Kit integration is gemini", self.text(world))
        self.assertIn("never switches integrations", self.text(world))
        self.assertEqual(world.order(), [])

    def test_without_spec_kit_the_user_chooses_once(self):
        for answer, expected in (("1", "claude"), ("Copilot", "copilot"), ("2", "copilot")):
            world = self.world(spec_kit="none")
            with self.subTest(answer=answer):
                self.assertEqual(self.run_cli(world, "init", answers=[answer, "y"]), 0, self.text(world))
                self.assertEqual(self.provider(world), expected)
                self.assertEqual(world.active_integration, expected)
            shutil.rmtree(self.target / ".specify")

    def test_an_explicit_provider_answers_the_question(self):
        world = self.world(spec_kit="none")
        self.assertEqual(self.run_cli(world, "init", "--provider", "claude", answers=["y"]), 0)
        self.assertEqual(world.active_integration, "claude")

    def test_both_without_spec_kit_asks_only_for_the_active_integration(self):
        world = self.world(spec_kit="none")
        self.assertEqual(self.run_cli(world, "init", "--provider", "both", answers=["1", "y"]), 0)
        self.assertIn("Which assistant should Spec Kit use?", world.prompts()[0][1])
        self.assertEqual(self.provider(world), "both")
        self.assertEqual(world.active_integration, "claude")

    def test_invalid_choices_are_asked_again_then_cancelled(self):
        world = self.world(spec_kit="none")
        self.assertEqual(self.run_cli(world, "init", answers=["x", "", "3"]), 2)
        self.assertIn("Cancelled", self.text(world))
        self.assertEqual(world.order(), ["prompt"] * 3)


class SpecKitSetupTests(PublicCliCase):
    def setup_commands(self, world):
        return [event[1] for event in world.commands("setup")]

    def test_everything_missing_is_set_up_after_one_confirmation(self):
        world = self.world(specify=False, spec_kit="none")
        code = self.run_cli(world, "init", answers=["1", "y"])
        self.assertEqual(code, 0, self.text(world))
        self.assertEqual(
            world.order(),
            ["prompt", "engine:dry", "prompt", "setup:tool install", "spec-kit", "engine:real"],
        )
        self.assertEqual(self.setup_commands(world), [["/bin/uv", "tool", "install", "specify-cli==1.0.6"]])

    def test_the_plan_lists_every_step_before_the_confirmation(self):
        world = self.world(specify=False, spec_kit="none")
        world.dry = (0, "[exclude]   append '/x' to repo/.git/info/exclude\nPlan: 33 create, 0 unchanged, 0 conflict")
        self.run_cli(world, "init", answers=["1", "n"])
        plan = world.prompts()[-1][2]
        for fragment in ("Install the Spec Kit command (specify-cli==1.0.6) on this machine",
                         "Set up Spec Kit for Claude", '"yes" will be answered for you',
                         "may reformat existing agent settings", "Add 33 Spec Factory files for Claude",
                         ".git/info/exclude"):
            self.assertIn(fragment, plan)

    def test_declining_changes_nothing(self):
        world = self.world(specify=False, spec_kit="none")
        self.assertEqual(self.run_cli(world, "init", answers=["1", "n"]), 2)
        self.assertEqual(world.order(), ["prompt", "engine:dry", "prompt"])
        self.assertIn("No project changes were made", self.text(world))
        self.assertEqual(list(self.target.iterdir()), [])

    def test_spec_kit_command_has_the_integration_and_never_force(self):
        world = self.world(spec_kit="none")
        self.run_cli(world, "init", "--provider", "copilot", answers=["y"])
        ((_, command, cwd),) = world.commands("spec-kit")
        self.assertEqual(command[:5], ["/bin/specify", "init", "--here", "--integration", "copilot"])
        self.assertEqual(command[command.index("--script") + 1], "ps" if os.name == "nt" else "sh")
        self.assertFalse(any("force" in part for part in command))
        self.assertEqual(cwd, str(self.target))

    def test_a_cancelled_setup_that_exits_zero_is_a_failure(self):
        world = self.world(spec_kit="none")
        world.spec_kit_completes = False
        world.spec_kit_result = (0, "Operation cancelled\n")
        self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
        text = self.text(world)
        self.assertIn("Spec Kit setup did not succeed", text)
        self.assertIn("Operation cancelled", text)
        self.assertIn("No project changes were made", text)
        self.assertEqual(world.engine_runs(dry=False), [])

    def test_a_partial_setup_lists_its_files_and_is_not_cleaned_up(self):
        for result in ((1, "boom\n"), (0, "")):
            world = self.world(spec_kit="none")
            world.spec_kit_completes = False
            world.spec_kit_result = result
            world.spec_kit_leaves = (".specify/templates/spec-template.md",)
            with self.subTest(result=result):
                self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
                self.assertIn("Files added during setup:\n  .specify/templates/spec-template.md", self.text(world))
                self.assertIn("Changes made so far: started setting up Spec Kit", self.text(world))
                self.assertTrue((self.target / ".specify/templates/spec-template.md").is_file())
                self.assertEqual(world.engine_runs(dry=False), [])
            shutil.rmtree(self.target / ".specify")

    def test_a_setup_that_times_out_or_cannot_start_is_reported(self):
        for error, words in ((subprocess.TimeoutExpired("specify", 1), "did not finish in time"),
                             (FileNotFoundError(), "could not start")):
            world = self.world(spec_kit="none")
            world.spec_kit_result = error
            with self.subTest(words=words):
                self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
                self.assertIn(words, self.text(world))
                self.assertEqual(world.engine_runs(dry=False), [])

    def test_changes_are_reported_without_relying_on_git(self):
        # Git would hide an ignored folder, and would not show that an already modified file changed again.
        (self.target / ".gitignore").write_text(".claude/\n", encoding="utf-8")
        settings = self.target / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text("{}", encoding="utf-8")
        (self.target / "my-work.txt").write_text("mine", encoding="utf-8")
        world = self.world(spec_kit="none")
        world.spec_kit_completes = False
        world.spec_kit_result = (1, "boom")
        world.spec_kit_leaves = (".claude/settings.json", ".claude/skills/speckit-plan/SKILL.md")
        self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
        text = self.text(world)
        self.assertIn("Files added during setup:\n  .claude/skills/speckit-plan/SKILL.md\n", text)
        self.assertIn("Existing files changed during setup:\n  .claude/settings.json\n", text)
        self.assertNotIn("my-work.txt", text)
        self.assertNotIn("No project changes were made", text)
        self.assertFalse(any("status" in e[1] and e[1][0] == "git" for e in world.commands("query")))

    def test_an_error_exit_with_a_complete_setup_says_to_continue(self):
        world = self.world(spec_kit="none")
        world.spec_kit_result = (1, "late failure")
        self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
        self.assertIn("now looks complete. Run `specfactory init` again", self.text(world))
        self.assertNotIn("Remove the added files", self.text(world))

    def test_interrupting_any_step_says_what_changed_and_what_to_do(self):
        def interrupt(*_):
            raise KeyboardInterrupt

        for step, words in (("setup", "started installing the Spec Kit command"),
                            ("spec_kit", "started setting up Spec Kit"),
                            ("script", "started adding the Spec Factory files")):
            world = self.world(specify=False, spec_kit="none")
            if step == "spec_kit":
                world.spec_kit_result = KeyboardInterrupt()
                world.spec_kit_leaves = (".specify/x",)
            elif step == "script":
                original = world.script
                world.script = lambda a, c, e: original(a, c, e) if "--dry-run" in a else interrupt()
            else:
                world.setup = interrupt
            with self.subTest(step=step):
                self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
                self.assertRegex(self.text(world), "Changes made so far: .*" + words)
                self.assertRegex(self.text(world), "(?i)interrupted")
                self.assertIn("`specfactory init` again", self.text(world))
            shutil.rmtree(self.target / ".specify", ignore_errors=True)

    def test_interrupting_the_inspection_changes_nothing(self):
        world = self.world()

        def interrupt(arguments, cwd=None, timeout=None):
            if list(arguments)[:1] == ["git"] and not first:
                return World.query(world, arguments, cwd, timeout)
            raise KeyboardInterrupt

        for first in (True, False):
            world = self.world()
            world.query = interrupt
            with self.subTest(first=first):
                self.assertEqual(self.run_cli(world, "init"), 2)
                self.assertIn("No project changes were made", self.text(world))

    def test_a_setup_that_cannot_be_checked_is_not_called_broken(self):
        world = self.world(specify=False, spec_kit="ok")
        world.cache_works = False
        self.assertEqual(self.run_cli(world, "init"), 2)
        text = self.text(world)
        self.assertIn("could not be checked", text)
        self.assertIn("leave it as it is", text)
        self.assertNotIn("incomplete or invalid", text)
        self.assertNotIn("remove", text)
        self.assertEqual(world.order(), [])

    def test_removal_is_never_suggested_for_a_setup_with_all_its_files(self):
        world = self.world()
        world.integration_ok = False
        self.assertEqual(self.run_cli(world, "init"), 2)
        self.assertIn("specify integration status", self.text(world))
        self.assertNotIn("remove those files", self.text(world))

    def test_files_that_appear_while_confirming_stop_setup(self):
        world = self.world(spec_kit="none")
        answers = ["1", "y"]

        def ask(prompt):
            if prompt.startswith("Continue?"):
                (self.target / ".specify").mkdir()
            return answers.pop(0)

        code = cli.main(
            ["init"], stdout=world.output, environment={"PATH": ""}, which=world.which,
            query_runner=world.query, setup_runner=world.setup, script_runner=world.script,
            input_fn=ask, interactive=True, cwd=str(self.target), spec_kit_runner=world.spec_kit,
        )
        self.assertEqual(code, 2)
        self.assertIn("appeared after the plan was shown", self.text(world))
        self.assertEqual(world.commands("spec-kit"), [])

    def test_a_different_active_integration_after_setup_is_a_failure(self):
        world = self.world(spec_kit="none")
        original = world.spec_kit

        def wrong(arguments, cwd, environment):
            result = original(arguments, cwd, environment)
            world.active_integration = "copilot"
            return result

        world.spec_kit = wrong
        self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
        self.assertEqual(world.engine_runs(dry=False), [])

    def test_files_that_appear_after_the_plan_stop_setup(self):
        world = self.world(specify=False, spec_kit="none")
        original = world.setup

        def install(arguments, cwd):
            (self.target / ".specify").mkdir()
            return original(arguments, cwd)

        world.setup = install
        self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 2)
        self.assertEqual(world.commands("spec-kit"), [])

    def test_partial_or_colliding_files_stop_before_any_question_or_change(self):
        for relative in (".specify/memory/constitution.md", ".claude/skills/speckit-plan/SKILL.md",
                         ".github/prompts/speckit.plan.prompt.md", ".github/agents/SpecKit.tasks.agent.md"):
            for specify in (True, False):
                world = self.world(specify=specify, spec_kit="none")
                path = self.target / relative
                path.parent.mkdir(parents=True)
                path.write_text("mine", encoding="utf-8")
                with self.subTest(relative=relative, specify=specify):
                    self.assertEqual(self.run_cli(world, "init"), 2)
                    self.assertEqual(world.order(), [])
                    self.assertIn("never repairs or overwrites", self.text(world))
                    self.assertIn("No project changes were made", self.text(world))
                    self.assertEqual(path.read_text(encoding="utf-8"), "mine")
                shutil.rmtree(self.target / relative.split("/")[0])

    def test_a_factory_conflict_is_found_before_spec_kit_is_set_up(self):
        world = self.world(specify=False, spec_kit="none")
        world.dry = (1, "[create]    a\n[conflict]  b: different content\nPlan: 1 create, 0 unchanged, 1 conflict")
        self.assertEqual(self.run_cli(world, "init", answers=["1"]), 1)
        self.assertEqual(world.order(), ["prompt", "engine:dry"])
        self.assertIn("--assume-spec-kit", world.engine_runs(dry=True)[0][1])
        self.assertIn("[conflict]  b", self.text(world))
        self.assertNotIn("[create]", self.text(world))

    def test_working_spec_kit_without_the_command_is_checked_from_the_cache(self):
        world = self.world(specify=False, spec_kit="ok", integration="claude")
        self.assertEqual(self.run_cli(world, "init", answers=["y"]), 0, self.text(world))
        self.assertEqual(world.order(), ["engine:dry", "prompt", "setup:tool install", "engine:real"])
        self.assertEqual(world.commands("spec-kit"), [])

    def test_failed_command_installation_stops(self):
        world = self.world(specify=False, spec_kit="none")
        world.cli_install_status = 1
        self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
        self.assertEqual(world.commands("spec-kit"), [])
        self.assertEqual(world.engine_runs(dry=False), [])

    def test_command_not_on_path_after_installation_stops(self):
        world = self.world(specify=False, spec_kit="none")
        world.cli_install_on_path = False
        self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
        self.assertEqual(world.commands("spec-kit"), [])
        self.assertIn("still not on PATH", self.text(world))
        self.assertIn("installed the Spec Kit command", self.text(world))

    def test_missing_uv_blocks_command_installation_with_guidance(self):
        for spec_kit in ("none", "ok"):
            world = self.world(specify=False, spec_kit=spec_kit, uv=False)
            with self.subTest(spec_kit=spec_kit):
                self.assertEqual(self.run_cli(world, "init"), 2)
                self.assertEqual(world.order(), [])
                self.assertIn(cli.UV_INSTALL_URL, self.text(world))

    def test_unusable_specify_is_not_replaced_automatically(self):
        world = self.world()

        def broken(arguments, cwd=None, timeout=None):
            if list(arguments)[1:] == ["--version"] and arguments[0] == "/bin/specify":
                return subprocess.CompletedProcess(arguments, 1, "", "boom")
            return World.query(world, arguments, cwd, timeout)

        world.query = broken
        self.assertEqual(self.run_cli(world, "init"), 2)
        self.assertEqual(world.order(), [])
        self.assertIn("unusable", self.text(world))

    def test_a_failed_install_after_setup_says_what_was_completed(self):
        world = self.world(spec_kit="none")
        world.real = (1, "error: disk full\n")
        self.assertEqual(self.run_cli(world, "init", answers=["1", "y"]), 1)
        self.assertIn("Completed before this step: set up Spec Kit", self.text(world))
        self.assertIn("disk full", self.text(world))

    def test_setup_commands_that_try_force_are_refused_by_the_guard(self):
        world = self.world()
        onboarding = cli._Onboarding(
            str(self.target), stdout=world.output, input_fn=None, interactive=True, environment={},
            which=world.which, query=world.query, setup=world.setup, script=world.script,
        )
        with self.assertRaises(ValueError):
            onboarding.run_setup("x", ["specify", "init", "--force"], None)
        self.assertEqual(world.commands("setup"), [])


class NonInteractiveTests(PublicCliCase):
    def test_yes_requires_non_interactive(self):
        import contextlib

        world = self.world()
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.run_cli(world, "init", "--yes"), 2)
        self.assertEqual(world.events, [])

    def test_yes_is_rejected_with_dry_run(self):
        import contextlib

        world = self.world()
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.run_cli(world, "init", "--non-interactive", "--yes", "--dry-run"), 2)
        self.assertEqual(world.events, [])

    def test_non_interactive_without_yes_is_preview_only(self):
        world = self.world()
        code = self.run_cli(world, "init", "--non-interactive")
        self.assertEqual(code, 0)
        self.assertEqual(world.prompts(), [])
        self.assertEqual(world.commands("setup"), [])
        self.assertEqual(world.engine_runs(dry=False), [])
        self.assertIn("Preview only", self.text(world))
        self.assertIn("--non-interactive --yes", self.text(world))

    def test_non_interactive_with_missing_prerequisites_and_no_yes_changes_nothing(self):
        world = self.world(specify=False, spec_kit="none")
        code = self.run_cli(world, "init", "--non-interactive")
        self.assertEqual(code, 2)
        self.assertEqual(world.prompts(), [])
        self.assertEqual(world.commands("setup"), [])
        self.assertEqual(world.engine_runs(dry=False), [])
        self.assertIn("run `specfactory init` in a terminal", self.text(world))

    def test_yes_installs_only_when_prerequisites_already_pass_and_never_prompts(self):
        world = self.world()
        code = self.run_cli(world, "init", "--non-interactive", "--yes")
        self.assertEqual(code, 0)
        self.assertEqual(world.prompts(), [])
        self.assertEqual(world.commands("setup"), [])
        self.assertEqual(len(world.engine_runs(dry=False)), 1)
        self.assertEqual(world.order(), ["engine:dry", "engine:real"])

    def test_yes_never_authorizes_specify_or_spec_kit_setup(self):
        for options in ({"specify": False, "spec_kit": "none"}, {"spec_kit": "none"}, {"spec_kit": "incomplete"}):
            world = self.world(**options)
            with self.subTest(options=options):
                code = self.run_cli(world, "init", "--non-interactive", "--yes")
                self.assertEqual(code, 2)
                self.assertEqual(world.prompts(), [])
                self.assertEqual(world.commands("setup"), [])
                self.assertEqual(world.commands("script"), [])
                self.assertIn("Refused", self.text(world))
                self.assertIn("No project changes were made", self.text(world))
            shutil.rmtree(self.target / ".specify", ignore_errors=True)

    def test_yes_does_not_apply_when_the_installer_plan_has_conflicts(self):
        world = self.world()
        world.dry = (1, "[conflict] x\nPlan: 8 create, 0 unchanged, 1 conflict")
        self.assertEqual(self.run_cli(world, "init", "--non-interactive", "--yes"), 1)
        self.assertEqual(world.engine_runs(dry=False), [])

    def test_redirected_input_without_non_interactive_never_prompts_or_writes(self):
        world = self.world()
        code = self.run_cli(world, "init", interactive=False)
        self.assertEqual(code, 0)
        self.assertEqual(world.prompts(), [])
        self.assertEqual(world.engine_runs(dry=False), [])
        self.assertIn("not a terminal", self.text(world))

    def test_non_interactive_reports_model_guidance_without_prompting(self):
        world = self.world()
        self.run_cli(world, "init", "--non-interactive", "--yes")
        self.assertEqual(world.prompts(), [])
        self.assertEqual(world.helper_runs(), [])
        self.assertIn("choose models later", self.text(world))


class ModelGuidanceTests(PublicCliCase):
    def test_init_asks_no_model_question_and_says_how_to_choose_later(self):
        world = self.world()
        self.assertEqual(self.run_cli(world, "init", answers=["y"]), 0)
        self.assertEqual(len(world.prompts()), 1)
        self.assertEqual(world.helper_runs(), [])
        self.assertFalse((self.target / PREFERENCES).exists())
        self.assertIn("python scripts/specialist_models.py --help", self.text(world))

    def test_existing_preferences_are_left_alone(self):
        world = self.world()
        path = self.target / PREFERENCES
        path.parent.mkdir()
        path.write_text('{"keep": true}\n', encoding="utf-8")
        self.run_cli(world, "init", answers=["y"])
        self.assertEqual(path.read_text(encoding="utf-8"), '{"keep": true}\n')
        self.assertIn("left unchanged", self.text(world))

    def test_no_model_guidance_when_the_installer_did_not_install(self):
        world = self.world()
        world.real = (1, "conflict\n")
        self.run_cli(world, "init", answers=["y"])
        self.assertNotIn("specialist_models", self.text(world))


class ReadinessAndGuidanceTests(PublicCliCase):
    def test_ready_result_reports_the_verdict_limitations_and_vscode_steps(self):
        world = self.world()
        code = self.run_cli(world, "init", "--non-interactive", "--yes")
        text = self.text(world)
        self.assertEqual(code, 0)
        self.assertIn("Spec Factory is installed.", text)
        self.assertIn("Readiness verdict: ready with limitations", text)
        self.assertIn("Limitations: authentication, live dispatch, effective sandbox enforcement", text)
        self.assertIn("Copilot Chat", text)
        self.assertIn("'Factory Lead'", text)
        self.assertIn("Open this project folder in VS Code", text)
        self.assertIn("git status", text)

    def test_guidance_does_not_claim_chat_verification(self):
        world = self.world()
        self.run_cli(world, "init", "--non-interactive", "--yes")
        text = self.text(world)
        self.assertIn("Not verified", text)
        self.assertIn("no Copilot session was run", text)
        self.assertNotIn("verified in Chat", text)

    def test_not_ready_is_reported_without_claiming_success_or_rollback(self):
        world = self.world()
        world.real = (3, REAL_NOT_READY)
        code = self.run_cli(world, "init", "--non-interactive", "--yes")
        text = self.text(world)
        self.assertEqual(code, 3)
        self.assertIn("Readiness verdict: not ready", text)
        self.assertIn("NOT READY", text)
        self.assertIn("nothing was rolled back", text)
        self.assertNotIn("Spec Factory is installed.", text)
        self.assertNotIn("Limitations:", text.split("Result:")[1])
        self.assertIn("Next steps:\n  1. Open this project folder", text)

    def test_incomplete_install_gives_no_vscode_launch_guidance(self):
        world = self.world()
        world.real = (1, "[conflict]  x: appeared during installation\n")
        code = self.run_cli(world, "init", "--non-interactive", "--yes")
        text = self.text(world)
        self.assertEqual(code, 1)
        self.assertIn("INCOMPLETE", text)
        self.assertNotIn("Open this project folder", text)
        self.assertNotIn("Spec Factory is installed.", text)

    def test_missing_verdict_is_reported_as_not_reported(self):
        world = self.world()
        world.real = (0, "Installed 10 file(s).\n")
        self.run_cli(world, "init", "--non-interactive", "--yes")
        self.assertIn("Readiness verdict: not reported", self.text(world))

    def test_installer_output_is_shown_verbatim(self):
        world = self.world()
        self.run_cli(world, "init", "--non-interactive", "--yes")
        self.assertIn(REAL_OK.rstrip("\n"), self.text(world))


def _snapshot(root):
    entries = {}
    for directory, directories, files in os.walk(root):
        for name in directories:
            entries[os.path.relpath(os.path.join(directory, name), root)] = "D"
        for name in files:
            full = os.path.join(directory, name)
            with open(full, "rb") as handle:
                entries[os.path.relpath(full, root)] = hashlib.sha256(handle.read()).hexdigest()
    return entries


def _force_remove(function, path, _info):
    os.chmod(path, stat.S_IWRITE)
    function(path)


class RealEngineSmokeTests(unittest.TestCase):
    """The bundled engine, unmodified, run from the asset root against a real Specify project."""

    @classmethod
    def setUpClass(cls):
        if shutil.which("git") is None:
            raise RuntimeError("git is required for the real-engine acceptance fixture")
        if shutil.which("specify") is None:
            raise unittest.SkipTest("specify is absent; the optional real-Specify fixture cannot run")
        cls.base = Path(os.path.realpath(tempfile.mkdtemp()))
        cls.template = cls.base / "template"
        cls.template.mkdir()
        subprocess.run(["git", "init", "-q", str(cls.template)], check=True, capture_output=True)
        # Test fixture only: --force lets Specify initialize a pre-existing empty repository offline.
        subprocess.run(
            ["specify", "init", "--here", "--force", "--non-interactive", "--integration", "copilot"],
            cwd=cls.template, check=True, capture_output=True,
        )

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.base, onerror=_force_remove)

    def setUp(self):
        self.project = self.base / self._testMethodName
        shutil.copytree(self.template, self.project, symlinks=True)

    def run_init(self, *argv):
        out = io.StringIO()
        environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("FACTORY_")
                       and k.upper() not in ("PYTHONPATH", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
        code = cli.main(["init", "--target", str(self.project), *argv], stdout=out, environment=environment,
                        interactive=False)
        return code, out.getvalue()

    def test_dry_run_and_non_interactive_preview_leave_the_project_byte_identical(self):
        before = _snapshot(self.project)
        for argv in (["--dry-run"], ["--non-interactive"], []):
            code, text = self.run_init(*argv)
            self.assertEqual(code, 0, text)
            self.assertIn("create", text)
            self.assertEqual(_snapshot(self.project), before)
        self.assertEqual(list(bundle.asset_root().rglob("__pycache__")), [])

    def test_yes_installs_with_the_bundled_assets_and_reports_readiness(self):
        code, text = self.run_init("--non-interactive", "--yes")
        self.assertEqual(code, 0, text)
        for relative in (*MANAGED, MANIFEST):
            self.assertTrue((self.project / relative).is_file(), relative)
        manifest = json.loads((self.project / MANIFEST).read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_revision"], f"specfactory-{specfactory.__version__}")
        self.assertIn("Readiness verdict:", text)
        self.assertFalse((self.project / PREFERENCES).exists())
        self.assertEqual(list(bundle.asset_root().rglob("__pycache__")), [])
        self.assertFalse((self.project / "scripts" / "__pycache__").exists())
        code, text = self.run_init("--non-interactive", "--yes")
        self.assertEqual(code, 0, text)
        self.assertIn("already installed", text)


if __name__ == "__main__":
    unittest.main()
