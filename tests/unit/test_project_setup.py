import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from specfactory import bundle, project_setup  # noqa: E402

READINESS = bundle.load_script("check_factory_readiness")


class SpecKitStateTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.calls = []

    def write(self, relative):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x", encoding="utf-8")

    def query(self, arguments, cwd, timeout):
        self.calls.append((list(arguments), timeout))
        document = {
            "status": "ok", "default_integration": "claude", "installed_integrations": ["claude"],
            "missing_managed_files": 0, "modified_managed_files": 0, "invalid_manifest_paths": 0,
            "unchecked_manifests": 0, "findings": [],
        }
        return subprocess.CompletedProcess(arguments, 0, json.dumps(document), "")

    def test_a_project_without_spec_kit_names_is_absent_and_runs_nothing(self):
        for relative in ("README.md", ".claude/skills/mine/SKILL.md", ".github/agents/other.agent.md", "docs/speckit.md"):
            self.write(relative)
        self.assertEqual(project_setup.inspect(self.root, self.query, "specify", "uv").kind, "absent")
        self.assertEqual(self.calls, [])

    def test_every_spec_kit_name_is_found(self):
        for relative in (".specify/x", ".claude/skills/speckit-plan/SKILL.md", ".claude/commands/speckit.plan.md",
                         ".claude/agents/speckit.md", ".github/skills/speckit-plan/SKILL.md",
                         ".github/hooks/speckit.json", ".github/hooks/mine.json",
                         ".github/prompts/speckit.plan.prompt.md", ".github/agents/SPECKIT.a.md"):
            self.write(relative)
        self.assertEqual(project_setup.find_paths(self.root), (
            ".specify", ".claude/agents/speckit.md", ".claude/commands/speckit.plan.md",
            ".claude/skills/speckit-plan", ".github/agents/SPECKIT.a.md", ".github/hooks/speckit.json",
            ".github/prompts/speckit.plan.prompt.md", ".github/skills/speckit-plan",
        ))

    def test_a_working_setup_reports_its_integration(self):
        for relative in READINESS.SPECKIT_FILES:
            self.write(relative)
        state = project_setup.inspect(self.root, self.query, "specify", None)
        self.assertEqual((state.kind, state.active_integration), ("working", "claude"))

    def test_missing_files_make_the_setup_partial(self):
        self.write(READINESS.SPECKIT_FILES[0])
        state = project_setup.inspect(self.root, self.query, "specify", None)
        self.assertEqual(state.kind, "partial")
        self.assertEqual(state.paths, (".specify",))

    def test_a_missing_command_is_replaced_by_the_pinned_cached_version(self):
        for relative in READINESS.SPECKIT_FILES:
            self.write(relative)
        self.assertEqual(project_setup.inspect(self.root, self.query, None, "/bin/uv").kind, "working")
        prefix = ["/bin/uv", "tool", "run", "--from", "specify-cli==1.0.6", "specify"]
        limit = project_setup.CACHED_QUERY_TIMEOUT_SECONDS
        self.assertEqual(self.calls, [
            ([*prefix, "--version"], limit), ([*prefix, "integration", "status", "--json"], limit),
        ])

    def test_a_complete_setup_that_cannot_be_asked_is_unchecked(self):
        for relative in READINESS.SPECKIT_FILES:
            self.write(relative)

        def failing(arguments, cwd, timeout):
            return subprocess.CompletedProcess(arguments, 1, "", "offline")

        for uv in ("/bin/uv", None):
            with self.subTest(uv=uv):
                self.assertEqual(project_setup.inspect(self.root, failing, None, uv).kind, "unchecked")

    def test_missing_files_are_partial_even_without_a_command(self):
        self.write(".specify/x")
        state = project_setup.inspect(self.root, self.query, None, None)
        self.assertEqual((state.kind, state.files_missing), ("partial", True))

    def test_snapshot_covers_what_setup_writes_and_nothing_else(self):
        for relative in ("CLAUDE.md", ".specify/a/b", ".claude/settings.json", ".github/x", ".vscode/settings.json",
                         "src/app.py", ".claude/worktrees/one/big.txt"):
            self.write(relative)
        first = project_setup.snapshot(self.root)
        self.assertEqual(set(first), {"CLAUDE.md", ".specify/a/b", ".claude/settings.json", ".github/x",
                                      ".vscode/settings.json"})
        (self.root / ".claude/settings.json").write_text("y", encoding="utf-8")
        second = project_setup.snapshot(self.root)
        self.assertEqual({p for p in first if first[p] != second[p]}, {".claude/settings.json"})

    def test_the_pinned_version_is_the_supported_version(self):
        version = project_setup.SPECIFY_PACKAGE.split("==")[1]
        self.assertIn(version, READINESS.COMPATIBILITY["specify"]["supported"])


class RunSetupTests(unittest.TestCase):
    def test_setup_sends_one_answer_with_a_time_limit_and_no_shell(self):
        with mock.patch.object(subprocess, "run") as run:
            project_setup.run_setup(["specify", "init"], "cwd", {"PATH": "x"})
        options = run.call_args.kwargs
        self.assertEqual(options["input"], "y\n")
        self.assertEqual(options["env"], {"PATH": "x", "PYTHONUTF8": "1"})
        self.assertEqual(options["timeout"], project_setup.SETUP_TIMEOUT_SECONDS)
        self.assertFalse(options["shell"])

    def test_the_command_never_uses_force(self):
        for name, script in (("nt", "ps"), ("posix", "sh")):
            with self.subTest(name=name), mock.patch.object(project_setup.os, "name", name):
                command = project_setup.setup_command("specify", "claude")
            self.assertEqual(command[command.index("--script") + 1], script)
            self.assertFalse(any("force" in part for part in command))


if __name__ == "__main__":
    unittest.main()
