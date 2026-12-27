"""Tests for the execution event recorder, check runner, execution report (Feature 025 US-001) and
provider hook adapter (US-002), and cross-story summary (US-003); analytics accuracy (Feature 026 US-004);
run reasons and focused and broad runs (Feature 027 US-002)."""

import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPOSITORY_ROOT / "scripts" / "factory_events.py"
PACKAGED = REPOSITORY_ROOT / "src" / "specfactory" / "assets"
STORY = "001-demo/us-001"
STORY_DIR = Path("specs/001-demo/stories/us-001")

_spec = importlib.util.spec_from_file_location("factory_events_under_test", SCRIPT)
events_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(events_module)


def git(root, *arguments):
    subprocess.run(
        ["git", "-c", "user.email=test@example.invalid", "-c", "user.name=Test", "-c", "core.autocrlf=false",
         *arguments],
        cwd=root, check=True, capture_output=True,
    )


class Project(unittest.TestCase):
    """A disposable application repository with the script installed at scripts/."""

    use_git = True

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "app"
        (self.root / "scripts").mkdir(parents=True)
        (self.root / "specs" / "001-demo").mkdir(parents=True)
        shutil.copyfile(SCRIPT, self.root / "scripts" / "factory_events.py")
        (self.root / "app.py").write_text("value = 1\n", encoding="utf-8")
        if self.use_git:
            git(self.root, "init", "-q")
            git(self.root, "add", "-A")
            git(self.root, "commit", "-q", "-m", "init")

    def tearDown(self):
        self.temporary.cleanup()

    def tool(self, *arguments, cwd=None):
        environment = {key: value for key, value in os.environ.items() if not key.startswith("FACTORY_")}
        return subprocess.run(
            [sys.executable, str(self.root / "scripts" / "factory_events.py"), *arguments],
            cwd=cwd or self.root, capture_output=True, text=True, env=environment, timeout=120,
        )

    def events(self, relative=STORY_DIR / "execution-events.jsonl"):
        path = self.root / relative
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def start(self):
        result = self.tool("record", "story-start", "--story", STORY, "--provider", "claude")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def warnings(self, result):
        return [line for line in result.stderr.splitlines() if line.startswith("factory_events: warning:")]


class RecorderTests(Project):
    def test_story_start_sets_the_active_story_and_records_the_event(self):
        result = self.start()
        active = json.loads((self.root / ".factory/analytics/active-story.json").read_text(encoding="utf-8"))
        self.assertEqual(active["story"], STORY)
        self.assertEqual(active["dir"], STORY_DIR.as_posix())
        self.assertEqual(active["provider"], "claude")
        self.assertIn(STORY, result.stdout)
        (event,) = self.events()
        self.assertEqual(event["type"], "story-start")
        self.assertEqual(event["story"], STORY)
        self.assertEqual(event["session"], active["session"])
        self.assertRegex(event["ts"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
        self.assertRegex(event["id"], r"^[0-9a-f]{32}$")

    def test_local_session_state_is_never_an_untracked_file(self):
        self.start()
        self.tool("run", "--class", "lint", "--", sys.executable, "-c", "pass")
        self.assertFalse((self.root / ".factory/active-story.json").exists())
        status = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=self.root,
                                capture_output=True, text=True, check=True).stdout
        self.assertNotIn(".factory", status)
        self.assertIn("execution-events.jsonl", status)

    def test_story_number_alone_uses_the_spec_kit_feature_pointer(self):
        (self.root / ".specify").mkdir()
        (self.root / ".specify/feature.json").write_text(
            json.dumps({"feature_directory": "specs/001-demo"}), encoding="utf-8")
        result = self.tool("record", "story-start", "--story", "us-001")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(self.events()[0]["story"], STORY)

    def test_lead_events_carry_role_purpose_summary_outcome_and_reason(self):
        self.start()
        self.tool("record", "dispatch", "--role", "engineer", "--purpose", "initial", "--summary", "Implement T002")
        self.tool("record", "return", "--role", "engineer", "--outcome", "implemented")
        self.tool("record", "cycle", "--reason", "regression", "--basis", "observed", "--summary", "QA saw a failure")
        self.tool("record", "checkpoint")
        self.tool("record", "owner-resume")
        types = [event["type"] for event in self.events()]
        self.assertEqual(types, ["story-start", "dispatch", "return", "cycle", "checkpoint", "owner-resume"])
        dispatch, returned, cycle = self.events()[1:4]
        self.assertEqual((dispatch["role"], dispatch["purpose"], dispatch["summary"]),
                         ("engineer", "initial", "Implement T002"))
        self.assertEqual(returned["outcome"], "implemented")
        self.assertEqual((cycle["reason"], cycle["basis"]), ("regression", "observed"))
        self.assertEqual(len({event["id"] for event in self.events()}), 6)

    def test_role_aliases_are_recorded_as_canonical_roles_and_unknown_roles_are_kept(self):
        self.start()
        for alias in ("qa", "QA Engineer", "Code Review", "reviewer", "Factory Lead", "lead", "UX", "ux_designer",
                      "ENGINEER", "Architect", "Security Auditor"):
            self.tool("record", "dispatch", "--role", alias)
        self.tool("run", "--class", "lint", "--role", "qa", "--", sys.executable, "-c", "pass")
        roles = [event["role"] for event in self.events()[1:]]
        self.assertEqual(roles, ["qa-engineer", "qa-engineer", "code-reviewer", "code-reviewer", "factory-lead",
                                 "factory-lead", "ux-designer", "ux-designer", "engineer", "architect",
                                 "Security Auditor", "qa-engineer"])

    def test_normalize_role_is_case_and_separator_insensitive(self):
        normalize = events_module.normalize_role
        for alias, canonical in (("qa-engineer", "qa-engineer"), ("Qa_Engineer", "qa-engineer"),
                                 ("code-reviewer", "code-reviewer"), ("factory_lead", "factory-lead"),
                                 ("ux designer", "ux-designer")):
            with self.subTest(alias=alias):
                self.assertEqual(normalize(alias), canonical)
        self.assertIsNone(normalize(None))
        self.assertIsNone(normalize("  "))
        self.assertEqual(normalize("custom-role"), "custom-role")

    def test_cycle_reason_defaults_to_unknown_and_rejects_unlisted_reasons(self):
        self.start()
        self.assertEqual(self.tool("record", "cycle").returncode, 0)
        result = self.tool("record", "cycle", "--reason", "laziness")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(self.warnings(result)), 1)
        self.assertEqual([event["reason"] for event in self.events()[1:]], ["unknown", "unknown"])

    def test_session_resume_continues_the_same_story_record_with_a_new_session(self):
        self.start()
        first = self.events()[0]["session"]
        self.tool("record", "session-resume")
        self.tool("record", "dispatch", "--role", "qa-engineer", "--purpose", "verification")
        events = self.events()
        self.assertEqual([event["type"] for event in events], ["story-start", "session-resume", "dispatch"])
        self.assertNotEqual(events[1]["session"], first)
        self.assertEqual(events[2]["session"], events[1]["session"])
        self.assertEqual({event["provider"] for event in events}, {"claude"})

    def test_missing_story_key_records_to_the_unassigned_file(self):
        result = self.tool("record", "dispatch", "--role", "engineer")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(self.warnings(result)), 1)
        (event,) = self.events(".factory/analytics/unassigned.jsonl")
        self.assertIsNone(event["story"])
        self.assertEqual((self.root / ".factory/analytics/.gitignore").read_text(encoding="utf-8"), "*\n")

    def test_failures_always_exit_zero_with_one_warning(self):
        cases = (
            ("record", "not-a-type"),
            ("record", "story-start"),
            ("record", "story-start", "--story", "999-missing/us-001"),
            ("record", "story-start", "--story", "nonsense"),
            ("record", "story-end"),
        )
        for arguments in cases:
            with self.subTest(arguments=arguments):
                result = self.tool(*arguments)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(len(self.warnings(result)), 1, result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_invalid_purpose_and_basis_are_recorded_as_unknown_with_a_warning(self):
        self.start()
        for arguments in (("dispatch", "--role", "engineer", "--purpose", "sideways"),
                          ("cycle", "--reason", "regression", "--basis", "hunch")):
            with self.subTest(arguments=arguments):
                result = self.tool("record", *arguments)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(len(self.warnings(result)), 1, result.stderr)
        dispatch, cycle = self.events()[1:]
        self.assertEqual(dispatch["purpose"], "unknown")
        self.assertEqual((cycle["reason"], cycle["basis"]), ("regression", "unknown"))

    def test_story_end_clears_the_active_story_so_later_runs_are_unassigned(self):
        self.start()
        result = self.tool("record", "story-end")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.warnings(result), [])
        self.assertEqual([event["type"] for event in self.events()], ["story-start", "story-end"])
        self.assertFalse((self.root / ".factory/analytics/active-story.json").exists())
        run = self.tool("run", "--class", "lint", "--", sys.executable, "-c", "pass")
        self.assertEqual(run.returncode, 0)
        self.assertEqual(len(self.events()), 2, "a run after story-end must not append to the story")
        (event,) = self.events(".factory/analytics/unassigned.jsonl")
        self.assertIsNone(event["story"])
        self.assertEqual(self.tool("report", STORY).returncode, 0)
        self.assertIn("| Status | story ended at ",
                      (self.root / STORY_DIR / "execution-report.md").read_text(encoding="utf-8"))

    def test_concurrent_appends_keep_every_event(self):
        self.start()
        environment = {key: value for key, value in os.environ.items() if not key.startswith("FACTORY_")}
        processes = [subprocess.Popen(
            [sys.executable, str(self.root / "scripts" / "factory_events.py"), "record", "dispatch",
             "--role", "engineer", "--summary", f"parallel {index} " + "x" * 150],
            cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=environment)
            for index in range(20)]
        for process in processes:
            _, error = process.communicate(timeout=120)
            self.assertEqual(process.returncode, 0)
            self.assertNotIn(b"warning", error)
        lines = (self.root / STORY_DIR / "execution-events.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 21)
        summaries = {json.loads(line).get("summary", "").split(" ")[1] for line in lines[1:]}
        self.assertEqual(summaries, {str(index) for index in range(20)})
        self.assertEqual([name for name in os.listdir(self.root / ".factory/analytics") if name.endswith(".tmp")], [])

    def test_unwritable_event_file_does_not_fail(self):
        self.start()
        events_file = self.root / STORY_DIR / "execution-events.jsonl"
        events_file.unlink()
        events_file.mkdir()
        result = self.tool("record", "dispatch", "--role", "engineer")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(self.warnings(result)), 1)
        self.assertNotIn("Traceback", result.stderr)

    def test_summaries_are_redacted_and_bounded(self):
        self.start()
        secret = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
        self.tool("record", "dispatch", "--role", "engineer", "--summary", f"use {secret} " + "x" * 400)
        summary = self.events()[1]["summary"]
        self.assertNotIn(secret, summary)
        self.assertLessEqual(len(summary), events_module.TEXT_LIMIT)


class RunnerTests(Project):
    def run_check(self, *command, check_class="focused-unit", cwd=None):
        return self.tool("run", "--class", check_class, "--role", "engineer", "--", *command, cwd=cwd)

    def test_exit_status_passes_through_and_output_is_not_stored(self):
        self.start()
        for status in (0, 3, 1):
            with self.subTest(status=status):
                # The markers are assembled at runtime so that they appear only in the output.
                code = ("import sys; print('visible' + '-out'); print('visible' + '-err', file=sys.stderr); "
                        f"sys.exit({status})")
                result = self.run_check(sys.executable, "-c", code)
                self.assertEqual(result.returncode, status)
                self.assertIn("visible-out", result.stdout)
                self.assertIn("visible-err", result.stderr)
        records = [event for event in self.events() if event["type"] == "check"]
        self.assertEqual([event["exit"] for event in records], [0, 3, 1])
        stored = (self.root / STORY_DIR / "execution-events.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("visible-out", stored)
        self.assertNotIn("visible-err", stored)
        event = records[0]
        self.assertEqual(event["class"], "focused-unit")
        self.assertEqual(event["role"], "engineer")
        self.assertIsInstance(event["duration_ms"], int)
        self.assertRegex(event["tree"], r"^[0-9a-f]{16}$")
        self.assertIsNone(event["counts"])

    def test_lead_event_recorded_while_a_check_runs_is_not_a_clock_anomaly(self):
        self.start()
        code = ("import subprocess, sys, time; subprocess.run([sys.executable, 'scripts/factory_events.py', "
                "'record', 'dispatch', '--role', 'qa']); time.sleep(0.2)")
        self.assertEqual(self.run_check(sys.executable, "-c", code).returncode, 0)
        events = self.events()
        self.assertEqual([event["type"] for event in events], ["story-start", "dispatch", "check"])
        check = events[-1]
        self.assertLess(check["ts"], events[1]["ts"])
        self.assertGreaterEqual(check["end"], events[1]["ts"])
        self.assertEqual(self.tool("report", STORY).returncode, 0)
        report = (self.root / STORY_DIR / "execution-report.md").read_text(encoding="utf-8")
        self.assertNotIn("clock anomalies", report)

    def test_unittest_counts_are_recognised(self):
        self.start()
        (self.root / "test_sample.py").write_text(
            "import unittest\n"
            "class T(unittest.TestCase):\n"
            "    def test_a(self): pass\n"
            "    def test_b(self): self.fail('no')\n"
            "    @unittest.skip('later')\n"
            "    def test_c(self): pass\n", encoding="utf-8")
        result = self.run_check(sys.executable, "-m", "unittest", "test_sample")
        self.assertEqual(result.returncode, 1)
        counts = self.events()[-1]["counts"]
        self.assertEqual(counts, {"runner": "unittest", "total": 3, "passed": 1, "failed": 1, "skipped": 1})

    def test_recording_failure_does_not_change_the_exit_status(self):
        self.start()
        events_file = self.root / STORY_DIR / "execution-events.jsonl"
        events_file.unlink()
        events_file.mkdir()
        result = self.run_check(sys.executable, "-c", "import sys; sys.exit(5)")
        self.assertEqual(result.returncode, 5)
        self.assertEqual(len(self.warnings(result)), 1)
        self.assertNotIn("Traceback", result.stderr)

    def test_missing_story_key_still_runs_and_records_unassigned(self):
        result = self.run_check(sys.executable, "-c", "import sys; sys.exit(2)")
        self.assertEqual(result.returncode, 2)
        (event,) = self.events(".factory/analytics/unassigned.jsonl")
        self.assertEqual(event["exit"], 2)

    def test_command_not_found_and_missing_command(self):
        self.start()
        result = self.run_check("definitely-not-a-real-command-xyz")
        self.assertEqual(result.returncode, 127)
        self.assertEqual(self.events()[-1]["outcome"], "not-started")
        self.assertEqual(self.tool("run", "--class", "lint").returncode, 2)

    def test_any_start_failure_is_reported_without_a_traceback(self):
        self.start()
        options = mock.Mock(check_class="lint", role="engineer")
        stderr = io.StringIO()
        with mock.patch.object(events_module.subprocess, "Popen", side_effect=ValueError("embedded null byte")), \
                mock.patch.object(sys, "stderr", stderr):
            status = events_module.run(self.root, options, ["ruff", "check"])
        self.assertEqual(status, 126)
        self.assertIn("command could not start (ValueError: embedded null byte)", stderr.getvalue())
        self.assertEqual((self.events()[-1]["outcome"], self.events()[-1]["exit"]), ("not-started", 126))

    def test_unknown_class_is_recorded_as_unknown(self):
        self.start()
        result = self.tool("run", "--class", "mystery", "--", sys.executable, "-c", "pass")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(self.events()[-1]["class"], "unknown")

    def test_reason_is_stored_clipped_and_redacted_without_changing_the_exit_status(self):
        self.start()
        secret = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
        cases = (("shared authentication change", 0), ("anything at all, not from a list", 4),
                 (f"policy {secret} " + "x" * 400, 0), ("regression", 1))
        for reason, status in cases:
            with self.subTest(reason=reason[:30]):
                result = self.tool("run", "--class", "e2e", "--role", "engineer", "--reason", reason, "--",
                                   sys.executable, "-c", f"import sys; print('shown'); sys.exit({status})")
                self.assertEqual(result.returncode, status)
                self.assertIn("shown", result.stdout)
                self.assertEqual(self.warnings(result), [])  # free text: never checked against a list
        records = [event for event in self.events() if event["type"] == "check"]
        self.assertEqual([event["exit"] for event in records], [0, 4, 0, 1])
        self.assertEqual([(event["class"], event["role"]) for event in records], [("e2e", "engineer")] * 4)
        self.assertEqual(records[0]["reason"], "shared authentication change")
        self.assertEqual(records[1]["reason"], "anything at all, not from a list")
        self.assertEqual(records[3]["reason"], "regression")
        clipped = records[2]["reason"]
        self.assertNotIn(secret, clipped)
        self.assertTrue(clipped.startswith("policy [redacted] xxx"), clipped)
        self.assertEqual(len(clipped), events_module.TEXT_LIMIT)
        self.assertTrue(clipped.endswith("..."))

    def test_run_without_a_reason_stores_no_reason_field(self):
        self.start()
        self.assertEqual(self.run_check(sys.executable, "-c", "pass").returncode, 0)
        result = self.tool("run", "--class", "e2e", "--role", "engineer", "--reason=", "--", sys.executable, "-c", "pass")
        self.assertEqual(result.returncode, 0)
        records = [event for event in self.events() if event["type"] == "check"]
        self.assertEqual(len(records), 2)
        for event in records:
            self.assertNotIn("reason", event)

    def test_reason_with_no_value_keeps_the_class_role_and_exit_status(self):
        self.start()
        orders = (("--class", "e2e", "--role", "qa", "--reason"), ("--reason", "--class", "e2e", "--role", "qa"),
                  ("--class", "e2e", "--reason", "--role", "qa"))
        for status, options in zip((0, 6, 1), orders):
            with self.subTest(options=options):
                result = self.tool("run", *options, "--", sys.executable, "-c", f"import sys; sys.exit({status})")
                self.assertEqual(result.returncode, status)
                self.assertEqual(self.warnings(result), [])
                event = self.events()[-1]
                self.assertEqual((event["class"], event["role"], event["exit"]), ("e2e", "qa-engineer", status))
                self.assertNotIn("reason", event)

    def test_run_reason_is_separate_from_the_cycle_reason_list(self):
        self.start()
        result = self.tool("record", "cycle", "--reason", "shared authentication change")
        self.assertEqual(len(self.warnings(result)), 1)  # `record --reason` still takes the fixed list only
        self.assertEqual(self.events()[-1]["reason"], "unknown")
        self.assertNotIn("shared authentication change", events_module.REASONS)

    def test_command_runs_in_the_callers_directory(self):
        self.start()
        (self.root / "sub").mkdir()
        result = self.run_check(sys.executable, "-c", "import os; print(os.path.basename(os.getcwd()))",
                                cwd=self.root / "sub")
        self.assertEqual(result.stdout.strip(), "sub")
        self.assertEqual(self.events()[-1]["exit"], 0)

    def test_interrupt_is_recorded_honestly_and_the_child_status_returned(self):
        class FakeProcess:
            def __init__(self, *args, **kwargs):
                self.stdout = io.BufferedReader(io.BytesIO(b""))
                self.stderr = io.BufferedReader(io.BytesIO(b""))
                self.calls = 0

            def wait(self, timeout=None):
                self.calls += 1
                if self.calls == 1:
                    raise KeyboardInterrupt
                return 130

            def kill(self):
                pass

        self.start()
        options = mock.Mock(check_class="full-suite", role="qa-engineer")
        with mock.patch.object(events_module.subprocess, "Popen", FakeProcess):
            status = events_module.run(self.root, options, ["pytest"])
        self.assertEqual(status, 130)
        event = self.events()[-1]
        self.assertEqual((event["outcome"], event["exit"]), ("interrupted", 130))


class NonGitRunnerTests(Project):
    use_git = False

    def test_fingerprint_is_unknown_outside_git(self):
        self.tool("record", "story-start", "--story", STORY)
        result = self.tool("run", "--class", "lint", "--", sys.executable, "-c", "pass")
        self.assertEqual(result.returncode, 0)
        event = self.events()[-1]
        self.assertEqual((event["tree"], event["code_tree"]), ("unknown", "unknown"))


class FingerprintTests(Project):
    def test_code_and_documentation_changes_are_distinguished(self):
        tree = events_module.tree_fingerprints
        first = tree(self.root)
        self.assertEqual(tree(self.root), first)
        (self.root / STORY_DIR).mkdir(parents=True)
        (self.root / STORY_DIR / "execution-events.jsonl").write_text("{}\n", encoding="utf-8")
        (self.root / STORY_DIR / "execution-report.md").write_text("# r\n", encoding="utf-8")
        (self.root / ".factory/analytics").mkdir(parents=True, exist_ok=True)
        (self.root / ".factory/analytics/active-story.json").write_text("{}", encoding="utf-8")
        self.assertEqual(tree(self.root), first, "analytics files must not change the fingerprint")
        (self.root / "notes.md").write_text("doc\n", encoding="utf-8")
        documented = tree(self.root)
        self.assertNotEqual(documented[0], first[0])
        self.assertEqual(documented[1], first[1])
        (self.root / "app.py").write_text("value = 2\n", encoding="utf-8")
        changed = tree(self.root)
        self.assertNotEqual(changed[1], documented[1])
        (self.root / "app.py").write_text("value = 3\n", encoding="utf-8")
        self.assertNotEqual(tree(self.root), changed, "content changes to a modified file must be detected")


class RedactionTests(unittest.TestCase):
    def test_command_redaction(self):
        redact = events_module.redact_command
        self.assertEqual(redact(["API_KEY=abc", "pytest", "tests/unit/test_x.py::test_y"]),
                         "pytest tests/unit/test_x.py::test_y")
        self.assertEqual(redact(["tool", "--token=abc", "--password", "hunter2", "-k", "name"]),
                         "tool --token=[redacted] --password [redacted] -k name")
        self.assertEqual(redact(["git", "clone", "https://user:pa55@example.com/r.git"]),
                         "git clone https://[redacted]@example.com/r.git")
        self.assertEqual(redact(["curl", "-H", "Authorization: Bearer abc.def"]),
                         'curl -H "Authorization: [redacted]"')
        self.assertEqual(redact(["run", "0123456789abcdef0123456789abcdef"]), "run [redacted]")
        self.assertEqual(redact([str(Path.home() / "venv" / "python"), "-m", "unittest"]),
                         "python -m unittest")
        self.assertEqual(
            redact(["python", "-m", "unittest", "tests.unit.test_installer.InstallerTests.test_conflict_is_reported"]),
            "python -m unittest tests.unit.test_installer.InstallerTests.test_conflict_is_reported")
        self.assertLessEqual(len(redact(["x"] * 500)), events_module.COMMAND_LIMIT)

    def test_inline_code_is_never_stored(self):
        redact = events_module.redact_command
        for argv, expected in (
            (["python", "-c", "import os; print(1)"], "python -c [inline code]"),
            (["node", "-e", "run()"], "node -e [inline code]"),
            (["node", "--eval=run()"], "node --eval=[inline code]"),
            (["pwsh", "-Command", "Get-Item x"], "pwsh -Command [inline code]"),
            (["powershell", "-encodedcommand", "SQBFAFgA"], "powershell -encodedcommand [inline code]"),
            (["pwsh", "-COMMAND", "x"], "pwsh -COMMAND [inline code]"),
            (["tool", "first line\nsecond line"], "tool [inline code]"),
            (["bash", "-lc", "echo hi"], "bash -lc [inline code]"),
            (["/bin/sh", "-ec", "echo hi"], "sh -ec [inline code]"),
            (["cmd", "/c", "x"], "cmd /c [inline code]"),
            (["cmd.exe", "/C", "set", "TOKEN=abc", "&&", "run"], "cmd.exe /C [inline code]"),
            (["pwsh", "-Command", "Get-Item", "x"], "pwsh -Command [inline code]"),
            (["pwsh", "-c", "Get-Item x"], "pwsh -c [inline code]"),
            (["powershell.exe", "-Enc", "SQBFAFgA"], "powershell.exe -Enc [inline code]"),
            (["/usr/bin/python3", "-c", "print(1)"], "python3 -c [inline code]"),
            (["python.exe", "-c", "print(1)"], "python.exe -c [inline code]"),
            (["python3.11", "-c", "print(1)"], "python3.11 -c [inline code]"),
            (["py", "-3", "-c", "print(1)"], "py -3 -c [inline code]"),
            (["node", "-p", "1+1"], "node -p [inline code]"),
            (["ruby", "-e", "puts 1"], "ruby -e [inline code]"),
            (["pwsh", "-e", "SQBFAFgA"], "pwsh -e [inline code]"),
            (["pwsh", "-Com", "Get-Item x"], "pwsh -Com [inline code]"),
            (["powershell", "-comm", "Get-Item", "x"], "powershell -comm [inline code]"),
            (["pwsh", "-En", "SQBFAFgA"], "pwsh -En [inline code]"),
            (["pwsh", "-EncodedC", "SQBFAFgA"], "pwsh -EncodedC [inline code]"),
            (["python", "-Bc", "print(1)"], "python -Bc [inline code]"),
            (["php", "-r", "echo 1;"], "php -r [inline code]"),
            (["perl", "-E", "say 1"], "perl -E [inline code]"),
            (["env", "A=1", "-i", "python", "-c", "print(1)"], "env -i python -c [inline code]"),
            (["env", "-u", "HOME", "bash", "-lc", "echo hi"], "env -u HOME bash -lc [inline code]"),
            (["uv", "run", "--with", "rich", "python", "-c", "print(1)"],
             "uv run --with rich python -c [inline code]"),
            (["uv", "run", "--", "python", "-c", "print(1)"], "uv run -- python -c [inline code]"),
            (["npx", "node", "-e", "run()"], "npx node -e [inline code]"),
            (["poetry", "run", "python", "-c", "print(1)"], "poetry run python -c [inline code]"),
            (["pipenv", "run", "python", "-c", "print(1)"], "pipenv run python -c [inline code]"),
            (["hatch", "run", "python", "-c", "print(1)"], "hatch run python -c [inline code]"),
            (["pdm", "run", "python", "-c", "print(1)"], "pdm run python -c [inline code]"),
            (["conda", "run", "-n", "base", "--no-capture-output", "python", "-c", "print(1)"],
             "conda run -n base --no-capture-output python -c [inline code]"),
            (["env", "uv", "run", "pwsh", "-Command", "Get-Item x"], "env uv run pwsh -Command [inline code]"),
        ):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), expected)

    def test_shell_errexit_is_not_code_but_the_following_command_is(self):
        redact = events_module.redact_command
        for argv, expected in (
            (["bash", "-e", "-c", "echo secret"], "bash -e -c [inline code]"),
            (["sh", "-e", "-c", "echo secret"], "sh -e -c [inline code]"),
            (["zsh", "-e", "-lc", "echo secret"], "zsh -e -lc [inline code]"),
            (["bash", "-ec", "echo secret"], "bash -ec [inline code]"),
            (["deno", "-e", "run()"], "deno -e [inline code]"),
            (["perl", "-e", "print 1"], "perl -e [inline code]"),
        ):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), expected)
        for argv in (["bash", "-e", "script.sh"], ["sh", "-e", "run.sh", "arg"], ["fish", "-e", "x.fish"],
                     ["python", "-e", "x.py"], ["php", "-e", "x.php"], ["dash", "-e", "-x", "s.sh"]):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), " ".join(argv))

    def test_powershell_command_prefixes_and_slash_forms_hide_code(self):
        redact = events_module.redact_command
        for argv, expected in (
            (["pwsh", "-co", "Get-Item x"], "pwsh -co [inline code]"),
            (["powershell", "-Co", "Get-Item", "x"], "powershell -Co [inline code]"),
            (["pwsh", "-CommandWithArgs", "echo $args", "a"], "pwsh -CommandWithArgs [inline code]"),
            (["pwsh", "-cwa", "echo $args", "a"], "pwsh -cwa [inline code]"),
            (["pwsh", "-CommandW", "echo $args"], "pwsh -CommandW [inline code]"),
            (["powershell", "/Command", "Get-Item x"], "powershell /Command [inline code]"),
            (["powershell.exe", "/c", "Get-Item", "x"], "powershell.exe /c [inline code]"),
            (["powershell", "/EncodedCommand", "SQBFAFgA", "-NoExit"],
             "powershell /EncodedCommand [inline code] -NoExit"),
            (["pwsh", "/enc", "SQBFAFgA"], "pwsh /enc [inline code]"),
        ):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), expected)
        for argv in (["pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "x.ps1"],
                     ["powershell", "/NoProfile", "/File", "x.ps1"], ["pwsh", "-Configuration", "x"]):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), " ".join(argv))

    def test_wrapper_option_values_options_before_run_env_split_string_and_npx_call(self):
        redact = events_module.redact_command
        for argv, expected in (
            (["uv", "run", "--extra", "dev", "python", "-c", "print(1)"],
             "uv run --extra dev python -c [inline code]"),
            (["uv", "run", "--group", "g", "--from", "pkg", "--index", "idx", "python", "-c", "x"],
             "uv run --group g --from pkg --index idx python -c [inline code]"),
            (["uv", "run", "-p", "3.12", "--env-file", ".env", "node", "-e", "x"],
             "uv run -p 3.12 --env-file .env node -e [inline code]"),
            (["uv", "--quiet", "run", "python", "-c", "x"], "uv --quiet run python -c [inline code]"),
            (["uv", "--directory", "d", "run", "python", "-c", "x"],
             "uv --directory d run python -c [inline code]"),
            (["hatch", "-e", "test", "run", "python", "-c", "x"], "hatch -e test run python -c [inline code]"),
            (["hatch", "--env", "test", "run", "python", "-c", "x"],
             "hatch --env test run python -c [inline code]"),
            (["poetry", "-C", "dir", "run", "python", "-c", "x"], "poetry -C dir run python -c [inline code]"),
            (["poetry", "run", "--directory", "dir", "python", "-c", "x"],
             "poetry run --directory dir python -c [inline code]"),
            (["pipenv", "-C", "dir", "run", "bash", "-c", "x"], "pipenv -C dir run bash -c [inline code]"),
            (["pdm", "-p", "proj", "run", "python", "-c", "x"], "pdm -p proj run python -c [inline code]"),
            (["env", "-S", "python -c 'print(1)'"], "env -S python -c [inline code]"),
            (["env", "-S", "A=1 bash -e -c 'echo secret'"], "env -S bash -e -c [inline code]"),
            (["env", "-Spython -c x"], "env -S python -c [inline code]"),
            (["env", "--split-string=node -e x"], "env --split-string node -e [inline code]"),
            (["/usr/bin/env", "--split-string", "uv run python -c x"],
             "env --split-string uv run python -c [inline code]"),
            (["npx", "-c", "echo secret"], "npx -c [inline code]"),
            (["npx", "-p", "pkg", "-c", "echo secret"], "npx -p pkg -c [inline code]"),
            (["npx", "--call=echo secret"], "npx --call=[inline code]"),
        ):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), expected)
        for argv in (["uv", "run", "--extra", "dev", "pytest", "-c", "setup.cfg"],
                     ["uv", "--quiet", "pip", "install", "-e", "."], ["uv", "--version"],
                     ["hatch", "-e", "test", "env", "show"], ["poetry", "-C", "dir", "install"],
                     ["env", "-S", "pytest -c setup.cfg"], ["npx", "-p", "pkg", "eslint", "-c", "x.js"]):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), " ".join(argv))

    def test_wrappers_with_ordinary_arguments_are_kept(self):
        redact = events_module.redact_command
        for argv in (["uv", "run", "pytest", "-c", "setup.cfg"], ["uv", "pip", "install", "-e", "."],
                     ["npx", "eslint", "-c", "config.js"], ["env", "pytest", "-c", "file"],
                     ["poetry", "run", "python", "-m", "pytest", "-c", "setup.cfg"],
                     ["conda", "run", "-n", "base", "tox", "-e", "py311"], ["hatch", "run", "test"],
                     ["pdm", "run", "python", "-B", "-m", "unittest"], ["python", "-W", "error", "-m", "x"],
                     ["pwsh", "-NoProfile", "-File", "x.ps1"]):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), " ".join(argv))

    def test_code_like_options_of_other_programs_are_kept(self):
        redact = events_module.redact_command
        for argv in (["tox", "-e", "py311"], ["dotnet", "test", "-c", "Release"], ["git", "-C", "dir", "status"],
                     ["pip", "install", "-e", "."], ["pytest", "-c", "file"],
                     ["python", "-m", "pytest", "-c", "setup.cfg"], ["bash", "-l", "script.sh"],
                     ["python", "-C", "x"]):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), " ".join(argv))

    def test_secrets_inside_arguments_with_spaces_and_user_credentials_are_redacted(self):
        redact = events_module.redact_command
        secret = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
        self.assertEqual(redact(["curl", "-H", "X-Api-Key: plainvalue"]), 'curl -H "X-Api-Key: [redacted]"')
        self.assertEqual(redact(["curl", "--header=Private-Token: abc"]), 'curl "--header=Private-Token: [redacted]"')
        self.assertEqual(redact(["tool", f"note {secret} here"]), 'tool "note [redacted] here"')
        self.assertEqual(redact(["tool", f"note\t{secret}"]), 'tool "note [redacted]"')
        self.assertEqual(redact(["curl", "-u", "bob:hunter2", "https://example.com"]),
                         "curl -u bob:[redacted] https://example.com")
        self.assertEqual(redact(["curl", "--user", "bob:hunter2"]), "curl --user bob:[redacted]")
        self.assertEqual(redact(["curl", "--user=bob:hunter2"]), "curl --user=bob:[redacted]")
        self.assertEqual(redact(["python", "-u", "-m", "pytest"]), "python -u -m pytest")
        self.assertEqual(redact(["python", "-u", "C:\\proj\\t.py"]), "python -u C:\\proj\\t.py")
        self.assertEqual(redact(["python", "-u", "D:/proj/t.py"]), "python -u D:/proj/t.py")
        self.assertEqual(redact(["python", "-u", "t.py"]), "python -u t.py")
        self.assertEqual(redact(["curl", "--cookie", "session=abc", "https://example.com"]),
                         "curl --cookie [redacted] https://example.com")
        self.assertEqual(redact(["curl", "--cookie=session=abc"]), "curl --cookie=[redacted]")
        self.assertEqual(events_module.redact_text(f"a\n{secret}\tb").split(), ["a", "[redacted]", "b"])

    def test_home_paths_are_shortened_anywhere_in_an_argument(self):
        redact = events_module.redact_command
        home = str(Path.home())
        self.assertEqual(redact(["pytest", f"--rootdir={home}{os.sep}proj"]), f"pytest --rootdir=~{os.sep}proj")
        self.assertEqual(redact(["pytest", "C:\\Users\\alice\\proj\\t.py"]), "pytest ~\\proj\\t.py")
        self.assertEqual(redact(["pytest", "/home/bob/p/t.py", "--x=/Users/carol/y", "src/home/views.py"]),
                         "pytest ~/p/t.py --x=~/y src/home/views.py")

    def test_ordinary_test_selectors_are_not_redacted(self):
        redact = events_module.redact_command
        for argv in (["pytest", "tests/test_auth.py::TestAuth::test_token_refresh"],
                     ["python", "-m", "unittest", "tests.unit.test_auth.AuthTests.test_password_reset"],
                     ["pytest", "-k", "auth and not slow"],
                     ["go", "test", "./...", "-run", "TestSecretRotation"]):
            with self.subTest(argv=argv):
                self.assertEqual(redact(argv), " ".join(f'"{word}"' if " " in word else word for word in argv))


class CountParserTests(unittest.TestCase):
    def test_recognised_runner_summaries(self):
        parse = events_module.parse_counts
        cases = {
            "unittest": ("Ran 10 tests in 0.5s\n\nFAILED (failures=1, errors=1, skipped=2)\n",
                         {"total": 10, "passed": 6, "failed": 2, "skipped": 2}),
            "pytest": ("===== 2 failed, 8 passed, 1 skipped in 1.20s =====\n",
                       {"total": 11, "passed": 8, "failed": 2, "skipped": 1}),
            "jest": ("Tests:       1 failed, 2 skipped, 10 passed, 13 total\n",
                     {"total": 13, "passed": 10, "failed": 1, "skipped": 2}),
            "vitest": ("      Tests  1 failed | 10 passed (11)\n",
                       {"total": 11, "passed": 10, "failed": 1, "skipped": 0}),
            "go": ("=== RUN   TestA\n--- PASS: TestA (0.00s)\n--- FAIL: TestB (0.00s)\n--- SKIP: TestC (0.00s)\n",
                   {"total": 3, "passed": 1, "failed": 1, "skipped": 1}),
            "dotnet": ("Passed!  - Failed:     0, Passed:    10, Skipped:     1, Total:    11, Duration: 1 s\n",
                       {"total": 11, "passed": 10, "failed": 0, "skipped": 1}),
        }
        for runner, (text, expected) in cases.items():
            with self.subTest(runner=runner):
                self.assertEqual(parse("\x1b[32m" + text + "\x1b[0m"), {"runner": runner, **expected})

    def test_unrecognised_output_is_unknown(self):
        self.assertIsNone(events_module.parse_counts("build succeeded\nall good\n"))
        self.assertIsNone(events_module.parse_counts("Ran 3 tests in 0.1s\n"))


class ReportTests(Project):
    def write_events(self, events):
        path = self.root / STORY_DIR / "execution-events.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = []
        for index, event in enumerate(events):
            full = {"id": f"e{index:03d}", "session": "s1", "provider": "claude", "story": STORY, "role": None}
            full.update(event)
            lines.append(json.dumps(full))
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def report(self):
        result = self.tool("report", STORY)
        self.assertEqual(result.returncode, 0)
        path = self.root / STORY_DIR / "execution-report.md"
        self.assertTrue(path.exists(), result.stderr)
        return path.read_text(encoding="utf-8")

    @staticmethod
    def section(text, letter):
        match = re.search(rf"^## {letter}\. .*?(?=^## |\Z)", text, re.M | re.S)
        return match.group(0)

    @staticmethod
    def check(ts, tree, exit=0, code_tree=None, command="python -m unittest", check_class="full-suite", role="engineer",
              duration_ms=120000, counts=None):
        return {"ts": ts, "type": "check", "class": check_class, "command": command, "role": role,
                "duration_ms": duration_ms, "exit": exit, "outcome": "completed", "counts": counts,
                "tree": tree, "code_tree": code_tree or tree}

    def test_redundant_run_on_unchanged_tree_is_flagged_and_run_after_change_is_not(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            {"ts": "2026-12-18T10:01:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            self.check("2026-12-18T10:02:00.000Z", "aaaa"),
            self.check("2026-12-18T10:05:00.000Z", "aaaa"),
            self.check("2026-12-18T10:09:00.000Z", "bbbb"),
            {"ts": "2026-12-18T10:20:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
        ])
        text = self.report()
        investigate = self.section(text, "F")
        unchanged = [line for line in investigate.splitlines() if "unchanged tree" in line]
        self.assertEqual(len(unchanged), 1, investigate)
        self.assertIn("10:05:00", unchanged[0])
        self.assertNotIn("10:09:00.000Z on an unchanged", investigate)
        self.assertIn("not confirmed waste", investigate)
        self.assertIn("3 full-suite runs within one engineer pass", investigate)
        checks = self.section(text, "D")
        self.assertIn("| unchanged |", checks)
        self.assertIn("| changed |", checks)
        # Feature 026 US-004: the class-based count is labelled as declared, beside the derived count.
        self.assertIn("Total runs: 3; measured time: 6m 00s; declared full-suite runs: 3; repeated commands: 1", checks)
        self.assertIn("Whole-suite test runs (derived): 3;", checks)
        self.assertIn("potentially redundant runs: 2 (see F)", checks)
        for match in re.finditer(r"waste", text):
            self.assertRegex(text[max(match.start() - 14, 0):match.start()], r"not (confirmed )?$")

    def test_documentation_only_changes_and_identical_failures_are_flagged(self):
        counts = {"runner": "pytest", "total": 5, "passed": 4, "failed": 1, "skipped": 0}
        self.write_events([
            self.check("2026-12-18T10:00:00.000Z", "aaaa", code_tree="cccc", check_class="focused-unit",
                       command="pytest -k a", exit=1, counts=counts, duration_ms=1000),
            self.check("2026-12-18T10:01:00.000Z", "bbbb", code_tree="cccc", check_class="focused-unit",
                       command="pytest -k a", exit=1, counts=counts, duration_ms=1000),
        ])
        investigate = self.section(self.report(), "F")
        self.assertIn("after only documentation changed", investigate)
        self.assertIn("failed identically", investigate)
        self.assertNotIn("unchanged tree", investigate)

    def test_wall_clock_concurrency_and_unmeasured_time_are_separate(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "qa-engineer", "purpose": "verification"},
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "code-reviewer", "purpose": "verification"},
            {"ts": "2026-12-18T10:10:00.000Z", "type": "return", "role": "qa-engineer", "outcome": "PASS"},
            {"ts": "2026-12-18T10:20:00.000Z", "type": "return", "role": "code-reviewer", "outcome": "PASS"},
            {"ts": "2026-12-18T10:30:00.000Z", "type": "checkpoint"},
        ])
        time_section = self.section(self.report(), "A")
        self.assertIn("| Wall clock, first to last event | 30m 00s | recorder |", time_section)
        self.assertIn("| Cumulative specialist time (dispatch to return) | 30m 00s | recorder |", time_section)
        self.assertIn("| Time with any specialist active | 20m 00s | recorder |", time_section)
        self.assertIn("| Time with two or more specialists active | 10m 00s | recorder |", time_section)
        self.assertIn("| Recorded owner waiting (checkpoint to owner resume) | unknown | unknown |", time_section)
        self.assertIn("Unmeasured (Lead coordination and unrecorded work; not waste) | 10m 00s", time_section)

    def test_session_gaps_owner_waiting_and_duplicates(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "checkpoint"},
            {"ts": "2026-12-18T10:20:00.000Z", "type": "owner-resume"},
            {"ts": "2026-12-18T12:20:00.000Z", "type": "session-resume", "session": "s2"},
            {"ts": "2026-12-18T12:30:00.000Z", "type": "dispatch", "role": "engineer", "session": "s2"},
        ])
        path = self.root / STORY_DIR / "execution-events.jsonl"
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join(lines + [lines[-1], "not json"]) + "\n", encoding="utf-8")
        text = self.report()
        self.assertIn("| Sessions | 2 | recorder |", text)
        self.assertIn("| Session gaps | 2h 00m | recorder |", text)
        self.assertIn("| Recorded owner waiting (checkpoint to owner resume) | 15m 00s | recorder |", text)
        self.assertIn("(1 duplicate id(s) counted once)", text)
        limitations = self.section(text, "G")
        self.assertIn("1 duplicate event id(s) were counted once", limitations)
        self.assertIn("1 unreadable or invalid event line(s) were ignored", limitations)
        self.assertIn("no recorded return", limitations)
        self.assertEqual(self.section(text, "B").count("| engineer | 1 | 0 | unknown |"), 1)

    def test_cycles_separate_confirmed_observations_from_suspected_causes(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "cycle", "reason": "regression", "basis": "observed",
             "summary": "QA reproduced a failing import"},
            {"ts": "2026-12-18T10:01:00.000Z", "type": "cycle", "reason": "inadequate-tests", "basis": "suspected",
             "summary": "edge case probably untested"},
            {"ts": "2026-12-18T10:02:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "remediation"},
            {"ts": "2026-12-18T10:03:00.000Z", "type": "return", "role": "engineer"},
        ])
        text = self.report()
        cycles = self.section(text, "C")
        self.assertIn("remediation dispatches: 1; remediation cycles: 2", cycles)
        self.assertIn("| regression | 1 |", cycles)
        self.assertIn("| inadequate-tests | 1 |", cycles)
        self.assertGreater(cycles.index("QA reproduced"), cycles.index("Confirmed observations:"))
        self.assertNotIn("edge case", cycles)
        self.assertIn("Suspected causes are listed under F.", cycles)
        improvements = self.section(text, "F")
        self.assertIn("Suspected causes (suspected, not confirmed):", improvements)
        self.assertIn("inadequate-tests: edge case probably untested", improvements)
        self.assertNotIn("QA reproduced", improvements)

    def test_role_aliases_in_recorded_events_count_as_canonical_passes(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "qa", "purpose": "verification"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "QA Engineer", "outcome": "PASS"},
            {"ts": "2026-12-18T10:06:00.000Z", "type": "dispatch", "role": "Code Review", "purpose": "verification"},
            {"ts": "2026-12-18T10:07:00.000Z", "type": "return", "role": "reviewer", "outcome": "PASS"},
        ])
        text = self.report()
        self.assertIn("Engineering passes: 0; QA passes: 1; Code Review passes: 1;", self.section(text, "C"))
        agents = self.section(text, "B")
        self.assertIn("| qa-engineer | 1 | 1 | 5m 00s |", agents)
        self.assertNotIn("| qa |", agents)
        self.assertNotIn("no recorded return", self.section(text, "G"))

    def test_delivery_friction_and_observed_bottlenecks(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "summary": "Build T1"},
            {"ts": "2026-12-18T10:10:00.000Z", "type": "return", "role": "engineer", "outcome": "Incomplete: blocked on env"},
            {"ts": "2026-12-18T10:11:00.000Z", "type": "cycle", "reason": "tooling-failure", "basis": "observed"},
            {"ts": "2026-12-18T10:12:00.000Z", "type": "dispatch", "role": "engineer", "summary": "build t1 "},
            {"ts": "2026-12-18T10:20:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
            {"ts": "2026-12-18T10:21:00.000Z", "type": "check", "class": "lint", "command": "ruff", "duration_ms": 5,
             "exit": 127, "outcome": "not-started", "tree": "aaaa", "code_tree": "aaaa", "role": "qa-engineer"},
            {"ts": "2026-12-18T10:22:00.000Z", "type": "dispatch", "role": "qa-engineer", "summary": "Verify"},
            {"ts": "2026-12-18T10:30:00.000Z", "type": "checkpoint"},
            {"ts": "2026-12-18T10:40:00.000Z", "type": "owner-resume"},
            {"ts": "2026-12-18T11:00:00.000Z", "type": "session-resume", "session": "s2"},
        ])
        text = self.report()
        friction = self.section(text, "E")
        self.assertRegex(friction, r"\| Returns whose recorded outcome mentions failure \(inferred from outcome text\)"
                                   r"[^|]*\| 1 \| engineer at 2026-12-18T10:10:00.000Z \|")
        self.assertRegex(friction, r"\| Repeated handoffs [^|]*\| 1 \| engineer at 2026-12-18T10:12:00.000Z \|")
        self.assertRegex(friction, r"\| Owner interventions [^|]*\| 2 \| 1 checkpoint\(s\), 1 resume\(s\); recorded waiting 10m 00s \|")
        self.assertRegex(friction, r"\| Interruptions [^|]*\| 2 \|")
        self.assertRegex(friction, r"\| Environment or tooling problems [^|]*\| 2 \|")
        self.assertIn("| Status | owner resumed at 2026-12-18T10:40:00.000Z after a checkpoint | recorder |",
                      self.section(text, "A"))
        improvements = self.section(text, "F")
        self.assertIn("Longest recorded work item: engineer dispatched at 2026-12-18T10:00:00.000Z, 10m 00s (17% of wall clock).",
                      improvements)
        self.assertIn("Suspected causes (suspected, not confirmed):\n\n- None recorded.", improvements)

    def test_zero_failed_outcomes_are_not_failures(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "qa-engineer"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "qa-engineer", "outcome": "PASS, 0 failed"},
        ])
        self.assertRegex(self.section(self.report(), "E"), r"\| Returns whose recorded outcome [^|]*\| 0 \| - \|")

    def test_repeated_failure_with_unknown_counts_is_not_called_identical(self):
        self.write_events([
            self.check("2026-12-18T10:00:00.000Z", "aaaa", exit=2, check_class="lint", command="ruff", duration_ms=10),
            self.check("2026-12-18T10:01:00.000Z", "bbbb", exit=2, check_class="lint", command="ruff", duration_ms=10),
        ])
        investigate = self.section(self.report(), "F")
        self.assertIn("failed again with the same exit status; counts unknown", investigate)
        self.assertNotIn("failed identically", investigate)

    def test_backwards_timestamp_creates_no_session_or_gap_and_is_disclosed(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            {"ts": "2026-12-18T10:30:00.000Z", "type": "dispatch", "role": "engineer"},
            {"ts": "2026-12-18T10:40:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
            {"ts": "2026-12-18T12:00:00.000Z", "type": "session-resume", "session": "s2"},
            {"ts": "2026-12-18T10:15:00.000Z", "type": "checkpoint", "session": "s2"},
            {"ts": "2026-12-18T12:10:00.000Z", "type": "owner-resume", "session": "s2"},
        ])
        text = self.report()
        summary = self.section(text, "A")
        self.assertIn("| Sessions | 2 | recorder |", summary)
        self.assertIn("| Session gaps | 1h 20m | recorder |", summary)
        self.assertIn("| Intervals affected by clock anomalies | incomplete: 1 event(s)", summary)
        self.assertIn("1 event(s) are timestamped earlier than an event recorded before them", self.section(text, "G"))

    def test_session_starting_before_the_previous_session_ended_is_not_counted(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start", "session": "A"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "checkpoint", "session": "A"},
            {"ts": "2026-12-18T09:00:00.000Z", "type": "session-resume", "session": "B"},
            {"ts": "2026-12-18T09:10:00.000Z", "type": "owner-resume", "session": "B"},
            {"ts": "2026-12-18T11:00:00.000Z", "type": "session-resume", "session": "C"},
        ])
        text = self.report()
        summary = self.section(text, "A")
        self.assertIn("| Sessions | 2 | recorder |", summary)
        self.assertNotIn("1h 50m", summary)
        self.assertIn("| Session gaps | unknown (1 gap(s) after a clock anomaly) | recorder |", summary)
        self.assertIn("| Intervals affected by clock anomalies | incomplete: 2 event(s)", summary)
        self.assertIn("they start no session and no session gap", self.section(text, "G"))

    def test_session_gap_starts_when_a_long_final_check_finishes(self):
        final = self.check("2026-12-18T10:00:00.000Z", "aaaa", duration_ms=3600000)
        final["end"] = "2026-12-18T11:00:00.000Z"
        self.write_events([
            {"ts": "2026-12-18T09:59:00.000Z", "type": "story-start"},
            final,
            {"ts": "2026-12-18T11:30:00.000Z", "type": "session-resume", "session": "s2"},
        ])
        summary = self.section(self.report(), "A")
        self.assertIn("| Session gaps | 30m 00s | recorder |", summary)
        self.assertNotIn("clock anomalies", summary)

    def test_session_resume_with_a_clock_anomaly_is_not_an_interruption(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            {"ts": "2026-12-18T10:30:00.000Z", "type": "checkpoint"},
            {"ts": "2026-12-18T09:00:00.000Z", "type": "session-resume", "session": "s2"},
        ])
        text = self.report()
        self.assertIn("| Intervals affected by clock anomalies | incomplete: 1 event(s)", self.section(text, "A"))
        self.assertRegex(self.section(text, "E"), r"\| Interruptions [^|]*\| 0 \| - \|")

    def test_check_overlapping_a_later_record_event_is_not_a_clock_anomaly(self):
        overlapping = self.check("2026-12-18T10:01:00.000Z", "aaaa", duration_ms=500)
        overlapping["end"] = "2026-12-18T10:01:06.000Z"  # appended after the dispatch below
        backwards = self.check("2026-12-18T09:00:00.000Z", "aaaa", command="ruff", check_class="lint",
                               duration_ms=500)
        backwards["end"] = "2026-12-18T09:00:01.000Z"
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            {"ts": "2026-12-18T10:01:05.000Z", "type": "dispatch", "role": "qa-engineer"},
            overlapping,
        ])
        self.assertNotIn("clock anomalies", self.report())
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "dispatch", "role": "qa-engineer"},
            backwards,
        ])
        self.assertIn("| Intervals affected by clock anomalies | incomplete: 1 event(s)", self.section(self.report(), "A"))

    def test_text_files_are_not_documentation_for_fingerprints(self):
        self.assertNotIn(".txt", events_module.DOC_SUFFIXES)

    def test_regeneration_replaces_the_report_in_place(self):
        self.write_events([{"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"}])
        self.report()
        self.write_events([{"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
                           {"ts": "2026-12-18T10:01:00.000Z", "type": "checkpoint"}])
        text = self.report()
        self.assertEqual(text.count("# Execution Report"), 1)
        self.assertIn("from 2 recorded event(s)", text)
        self.assertEqual(sorted(p.name for p in (self.root / STORY_DIR).iterdir()),
                         ["execution-events.jsonl", "execution-report.md"])

    def test_no_events_means_no_report_is_fabricated(self):
        (self.root / STORY_DIR).mkdir(parents=True)
        result = self.tool("report", STORY)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(self.warnings(result)), 1)
        self.assertIn("no execution events were recorded", result.stderr)
        self.assertFalse((self.root / STORY_DIR / "execution-report.md").exists())

    def test_report_without_story_uses_the_active_story_end_to_end(self):
        self.start()
        self.tool("record", "dispatch", "--role", "engineer", "--purpose", "initial", "--summary", "Build it")
        self.tool("run", "--class", "full-suite", "--role", "engineer", "--", sys.executable, "-c", "pass")
        self.tool("run", "--class", "full-suite", "--role", "engineer", "--", sys.executable, "-c", "pass")
        self.tool("record", "return", "--role", "engineer", "--outcome", "done")
        result = self.tool("report")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.root / STORY_DIR / "execution-report.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"(?m)^## .*$", text), [
            "## A. Story summary", "## B. Agent activity", "## C. Engineering and verification cycles",
            "## D. Automated testing", "## E. Delivery friction", "## F. Potential improvements", "## G. Limitations"])
        summary = self.section(text, "A")
        for row in ("| Project | app | repository |", "| Feature | 001-demo | recorder |", "| Story | us-001 | recorder |",
                    "| Provider(s) | claude | recorder |", "| Status | in progress (no checkpoint recorded) | recorder |",
                    "| Measurement coverage |", "1 of 1 dispatch(es) paired with a return; 2 check run(s); 0 hook event(s)"):
            self.assertIn(row, summary)
        self.assertIn("unchanged tree", self.section(text, "F"))
        self.assertIn("Build it -> done", text)


class SummaryTests(Project):
    """US-003: the cross-story summary over three fixture story records, one with missing data."""

    def write_story(self, story_dir, events):
        path = self.root / story_dir / "execution-events.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps({"id": f"{story_dir.name}-{index}", "session": "s1", "provider": "claude",
                             "role": None, **event}) for index, event in enumerate(events)]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def fixtures(self):
        def at(minute, hour=10):
            return f"2026-12-18T{hour + minute // 60:02d}:{minute % 60:02d}:00.000Z"

        def check(minute, check_class, duration_ms):
            return {"ts": at(minute), "type": "check", "class": check_class, "command": "python -m unittest",
                    "role": "engineer", "duration_ms": duration_ms, "exit": 0, "outcome": "completed",
                    "counts": None, "tree": "aaaa", "code_tree": "aaaa"}

        (self.root / "specs" / "002-other").mkdir(parents=True)
        complete = self.write_story(Path("specs/001-demo/stories/us-001"), [
            {"ts": at(0), "type": "story-start"},
            {"ts": at(0), "type": "dispatch", "role": "engineer", "purpose": "initial"},
            check(5, "full-suite", 120000),
            {"ts": at(20), "type": "return", "role": "engineer", "outcome": "done"},
            {"ts": at(21), "type": "dispatch", "role": "qa", "purpose": "verification"},
            {"ts": at(30), "type": "return", "role": "qa", "outcome": "FAIL"},
            {"ts": at(31), "type": "cycle", "reason": "regression", "basis": "observed"},
            {"ts": at(32), "type": "dispatch", "role": "engineer", "purpose": "remediation"},
            {"ts": at(40), "type": "return", "role": "engineer", "outcome": "fixed"},
            {"ts": at(45), "type": "checkpoint"},
            {"ts": at(60), "type": "owner-resume"},
        ])
        second = self.write_story(Path("specs/001-demo/stories/us-002"), [
            {"ts": at(0), "type": "story-start"},
            {"ts": at(0), "type": "dispatch", "role": "engineer", "purpose": "initial"},
            check(1, "focused-unit", 30000),
            {"ts": at(10), "type": "return", "role": "engineer", "outcome": "done"},
            {"ts": at(11), "type": "dispatch", "role": "code-reviewer", "purpose": "verification"},
            {"ts": at(20), "type": "return", "role": "code-reviewer", "outcome": "findings"},
            {"ts": at(21), "type": "cycle", "reason": "regression"},
            {"ts": at(22), "type": "cycle", "reason": "inadequate-tests"},
            {"ts": at(23), "type": "dispatch", "role": "engineer", "purpose": "remediation"},
            {"ts": at(30), "type": "return", "role": "engineer", "outcome": "fixed"},
        ])
        missing = self.write_story(Path("specs/002-other/stories/us-001"), [  # no dispatches, checks or owner resume
            {"ts": at(0, 9), "type": "story-start"},
            {"ts": at(10, 9), "type": "checkpoint"},
        ])
        return complete, second, missing

    @staticmethod
    def row(text, label):
        match = re.search(rf"^\| {re.escape(label)} \|.*$", text, re.M)
        return match.group(0) if match else None

    def test_measures_are_averaged_over_known_values_and_missing_data_is_counted_as_unknown(self):
        self.fixtures()
        result = self.tool("summary")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.warnings(result), [])
        text = result.stdout
        self.assertIn("from 3 story record(s)", text)
        expected = {  # stories with data | unknown | average | median | total
            "Story wall clock (first to last event)": "3 | 0 | 33m 20s | 30m 00s | 1h 40m",
            "Engineering passes": "2 | 1 | 2.0 | 2 | 4",
            "QA passes": "2 | 1 | 0.5 | 0.5 | 1",
            "Code Review passes": "2 | 1 | 0.5 | 0.5 | 1",
            "Remediation cycles": "2 | 1 | 1.5 | 1.5 | 3",
            "Automated check time": "2 | 1 | 1m 15s | 1m 15s | 2m 30s",
            "Full-suite runs (declared class)": "2 | 1 | 0.5 | 0.5 | 1",
            "Whole-suite test runs (derived)": "2 | 1 | 1.0 | 1 | 2",  # `python -m unittest` in both
            "E2E runs": "2 | 1 | 0.0 | 0 | 0",
            # Feature 027: the 2-minute full-suite run is broad; the 30-second whole-suite unit run is other
            "Focused runs (derived scope targeted)": "2 | 1 | 0.0 | 0 | 0",
            "Broad runs (derived whole-suite, expensive by class or duration)": "2 | 1 | 0.5 | 0.5 | 1",
            "Full-application E2E runs (derived whole-suite)": "2 | 1 | 0.0 | 0 | 0",
            "Recorded owner interventions (checkpoints and resumes)": "3 | 0 | 1.0 | 1 | 3",
            "Recorded owner waiting": "1 | 2 | 15m 00s | 15m 00s | 15m 00s",
        }
        for label, values in expected.items():
            with self.subTest(measure=label):
                self.assertEqual(self.row(text, label), f"| {label} | {values} |")
        self.assertIn("Remediation frequency: 2 of 2 story record(s)", text)
        self.assertEqual(self.row(text, "regression"), "| regression | 2 | 2 |")
        self.assertEqual(self.row(text, "inadequate-tests"), "| inadequate-tests | 1 | 1 |")
        self.assertLess(text.index("| regression |"), text.index("| inadequate-tests |"))
        self.assertEqual(self.row(text, "002-other/us-001"),
                         "| 002-other/us-001 | 10m 00s | " + " | ".join(["unknown"] * 11)
                         + " | 1 | unknown | unknown | unknown |")
        self.assertEqual(self.row(text, "001-demo/us-001"),
                         "| 001-demo/us-001 | 1h 00m | 2 | 1 | 0 | 1 | 2m 00s | 1 | 1 | 0 | 0 | 1 | 0 | 2 | 15m 00s | "
                         "0 | 28m 00s |")

    def test_a_recorded_cycle_without_dispatches_is_counted_consistently_with_its_reason(self):
        self.write_story(Path("specs/001-demo/stories/us-001"), [
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "cycle", "reason": "regression"},
        ])
        text = self.tool("summary").stdout
        self.assertEqual(self.row(text, "Remediation cycles"), "| Remediation cycles | 1 | 0 | 1.0 | 1 | 1 |")
        self.assertEqual(self.row(text, "regression"), "| regression | 1 | 1 |")
        self.assertEqual(self.row(text, "Engineering passes"),
                         "| Engineering passes | 0 | 1 | unknown | unknown | unknown |")

    def test_summary_is_read_only_and_output_writes_the_named_file(self):
        paths = self.fixtures()
        before = {path: path.read_bytes() for path in paths}
        target = self.root / "summary.md"
        target.write_text("old\n", encoding="utf-8")
        result = self.tool("summary", "--output", str(target))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("factory_events: wrote", result.stdout)
        self.assertNotIn("# Execution Summary", result.stdout)
        self.assertTrue(target.read_text(encoding="utf-8").startswith("# Execution Summary"))
        self.assertEqual({path: path.read_bytes() for path in paths}, before)
        for path in paths:
            self.assertEqual(sorted(item.name for item in path.parent.iterdir()), ["execution-events.jsonl"])
        self.assertFalse((self.root / ".factory").exists())

    def test_output_never_replaces_an_event_record_a_report_or_an_input_file(self):
        events = self.fixtures()[0]
        report = events.with_name("execution-report.md")
        report.write_text("existing report\n", encoding="utf-8")
        renamed = self.root / "archived.jsonl"
        renamed.write_bytes(events.read_bytes())
        cases = [(events, ()), (report, ()), (renamed, (str(renamed),)),
                 (self.root / "Execution-Report.MD", ()), (self.root / "EXECUTION-EVENTS.jsonl", ())]
        for target, sources in cases:
            with self.subTest(target=target.name):
                before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
                result = self.tool("summary", *sources, "--output", str(target))
                self.assertEqual(result.returncode, 0)
                self.assertEqual(len(self.warnings(result)), 1)
                self.assertIn("summary not written", result.stderr)
                self.assertEqual(result.stdout, "")
                after = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
                self.assertEqual(after, before)

    def test_limitations_disclose_that_stories_in_progress_affect_the_averages(self):
        self.fixtures()
        limitations = self.tool("summary").stdout.split("## Limitations")[1]
        self.assertIn("Stories still in progress are included, so their partial durations and counts (including "
                      "zero passes for roles not yet reached) affect the averages.", limitations)

    def test_story_and_feature_arguments_select_records(self):
        complete, _, missing = self.fixtures()
        result = self.tool("summary", "001-demo/us-001", "specs/002-other")
        self.assertIn("from 2 story record(s)", result.stdout)
        self.assertIsNotNone(self.row(result.stdout, "001-demo/us-001"))
        self.assertIsNone(self.row(result.stdout, "001-demo/us-002"))
        result = self.tool("summary", str(complete.parent), str(complete), "specs/001-demo")
        self.assertIn("from 2 story record(s)", result.stdout)  # the same record is counted once

    def test_unreadable_or_missing_records_are_disclosed_and_never_fail(self):
        self.fixtures()
        empty = self.root / "specs" / "001-demo" / "stories" / "us-003" / "execution-events.jsonl"
        empty.parent.mkdir(parents=True)
        empty.write_text("not json\n", encoding="utf-8")
        result = self.tool("summary", "specs/001-demo", "001-demo/us-009", "nonsense")
        self.assertEqual(result.returncode, 0)
        self.assertIn("from 2 story record(s)", result.stdout)
        limitations = result.stdout.split("## Limitations")[1]
        self.assertIn("Not included: 001-demo/us-003: no valid events.", limitations)
        self.assertIn("Not included: no execution events were recorded for 001-demo/us-009.", limitations)
        self.assertIn("'nonsense' is not a story directory, event file or feature", limitations)

    def test_no_records_exits_zero_with_one_warning_and_writes_nothing(self):
        target = self.root / "summary.md"
        result = self.tool("summary", "--output", str(target))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(self.warnings(result)), 1)
        self.assertIn("summary not written", result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertFalse(target.exists())


# Payload shapes observed in the T011 probe (specs/025-execution-analytics/stories/us-002/probe.md).
# Prompts, responses and transcript text are replaced with markers that must never be stored.
SECRET = "PRIVATE-TEXT-MUST-NOT-BE-STORED"
CLAUDE_SESSION = "0b1c2d3e-claude-session"
CLAUDE_AGENT = "aacd7133bcd946664"
COPILOT_SESSION = "5f0e9a7c-copilot-session"
COPILOT_AGENT = "8d2f4b6a-1c3e-4a5b-9c7d-0e1f2a3b4c5d"
COPILOT_MS = 1797588000000  # 2026-12-18T10:00:00Z
CLAUDE_PAYLOADS = {
    "SessionStart": {"session_id": CLAUDE_SESSION, "transcript_path": f"C:/Users/someone/{SECRET}.jsonl",
                     "cwd": "C:/app", "agent_type": "Factory Lead", "hook_event_name": "SessionStart",
                     "source": "startup"},
    "SubagentStart": {"session_id": CLAUDE_SESSION, "transcript_path": f"C:/Users/someone/{SECRET}.jsonl",
                      "cwd": "C:/app", "hook_event_name": "SubagentStart", "agent_id": CLAUDE_AGENT,
                      "agent_type": "Engineer", "prompt_id": "p-1"},
    "SubagentStop": {"session_id": CLAUDE_SESSION, "transcript_path": f"C:/Users/someone/{SECRET}.jsonl",
                     "cwd": "C:/app", "hook_event_name": "SubagentStop", "agent_id": CLAUDE_AGENT,
                     "agent_type": "Engineer", "agent_transcript_path": f"C:/Users/someone/{SECRET}-agent.jsonl",
                     "last_assistant_message": SECRET, "stop_hook_active": False, "background_tasks": [],
                     "session_crons": []},
    "SessionEnd": {"session_id": CLAUDE_SESSION, "transcript_path": f"C:/Users/someone/{SECRET}.jsonl",
                   "cwd": "C:/app", "hook_event_name": "SessionEnd", "reason": "other"},
}
COPILOT_PAYLOADS = {
    "sessionStart": {"sessionId": COPILOT_SESSION, "cwd": "C:/app", "timestamp": COPILOT_MS, "source": "new",
                     "initialPrompt": SECRET},
    "subagentStart": {"sessionId": COPILOT_SESSION, "cwd": "C:/app", "timestamp": COPILOT_MS + 5000,
                      "agentId": COPILOT_AGENT, "agentType": "Engineer", "agentName": "engineer",
                      "agentDisplayName": "Engineer", "agentDescription": SECRET, "parentAgentId": COPILOT_SESSION,
                      "transcriptPath": f"C:/Users/someone/{SECRET}.jsonl"},
    "subagentStop": {"sessionId": COPILOT_SESSION, "cwd": "C:/app", "timestamp": COPILOT_MS + 18300,
                     "agentId": COPILOT_AGENT, "agentType": "Engineer", "agentName": "engineer",
                     "agentDisplayName": "Engineer", "parentAgentId": COPILOT_SESSION, "response": SECRET,
                     "stopReason": "end_turn", "transcriptPath": f"C:/Users/someone/{SECRET}.jsonl"},
    "sessionEnd": {"sessionId": COPILOT_SESSION, "cwd": "C:/app", "timestamp": COPILOT_MS + 30000,
                   "reason": "complete"},
}


def copilot_claude_format(event, payload):
    """The Claude-named payload Copilot sends to .claude/settings*.json hooks: Claude field names,
    an ISO timestamp, and (for SubagentStart) some camelCase fields kept."""
    moment = events_module.datetime.fromtimestamp(payload["timestamp"] / 1000, events_module.timezone.utc)
    converted = {"session_id": payload["sessionId"], "sessionId": payload["sessionId"], "cwd": payload["cwd"],
                 "timestamp": events_module.stamp(moment), "hook_event_name": event[0].upper() + event[1:]}
    if "agentId" in payload:
        converted.update({"agent_id": payload["agentId"], "agent_type": payload["agentType"],
                          "parent_agent_id": payload["parentAgentId"], "agentName": payload["agentName"]})
    return converted


class HookTests(Project):
    def hook(self, payload, *arguments):
        data = payload if isinstance(payload, (bytes, str)) else json.dumps(payload)
        environment = {key: value for key, value in os.environ.items() if not key.startswith("FACTORY_")}
        result = subprocess.run(
            [sys.executable, str(self.root / "scripts" / "factory_events.py"), "hook", *arguments],
            cwd=self.root, input=data.encode("utf-8") if isinstance(data, str) else data,
            capture_output=True, env=environment, timeout=60)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"", "a hook must write nothing to stdout")
        self.assertEqual(result.stderr, b"")
        return result

    def all_written(self):
        texts = []
        for path in self.root.rglob("*.jsonl"):
            texts.append(path.read_text(encoding="utf-8"))
        return "".join(texts)

    def test_claude_lifecycle_payloads_are_recorded_with_our_own_clock_and_nothing_private(self):
        self.start()
        before = events_module.now()
        for name, payload in CLAUDE_PAYLOADS.items():
            self.hook(payload, "claude")
        after = events_module.now()
        recorded = [event for event in self.events() if event.get("source") == "hook"]
        self.assertEqual([event["type"] for event in recorded],
                         ["hook-session-start", "hook-agent-start", "hook-agent-stop", "hook-session-end"])
        for event in recorded:
            self.assertEqual(event["provider"], "claude")
            self.assertEqual(event["session"], CLAUDE_SESSION)
            self.assertEqual(event["story"], STORY)
            self.assertRegex(event["id"], r"^[0-9a-f]{32}$")
            moment = events_module.parse_stamp(event["ts"])
            self.assertTrue(before.replace(microsecond=before.microsecond // 1000 * 1000) <= moment <= after)
            self.assertLessEqual(set(event), {"id", "ts", "session", "provider", "story", "type", "role", "source",
                                              "agent"})
        self.assertEqual(recorded[0]["role"], "factory-lead")
        self.assertEqual([recorded[1]["role"], recorded[1]["agent"]], ["engineer", CLAUDE_AGENT])
        self.assertEqual(recorded[2]["agent"], CLAUDE_AGENT)
        written = self.all_written()
        for private in (SECRET, "transcript", "Users/someone", "startup", "prompt"):
            self.assertNotIn(private, written)

    def test_copilot_payloads_use_the_event_timestamp_and_the_configured_event_name(self):
        self.start()
        for name, payload in COPILOT_PAYLOADS.items():
            self.hook(payload, "copilot", name)
        recorded = [event for event in self.events() if event.get("source") == "hook"]
        self.assertEqual([event["type"] for event in recorded],
                         ["hook-session-start", "hook-agent-start", "hook-agent-stop", "hook-session-end"])
        self.assertEqual([event["ts"] for event in recorded],
                         ["2026-12-18T10:00:00.000Z", "2026-12-18T10:00:05.000Z", "2026-12-18T10:00:18.300Z",
                          "2026-12-18T10:00:30.000Z"])
        self.assertTrue(all(event["provider"] == "copilot" and event["session"] == COPILOT_SESSION
                            for event in recorded))
        self.assertEqual([recorded[1]["role"], recorded[1]["agent"]], ["engineer", COPILOT_AGENT])
        self.assertNotIn(SECRET, self.all_written())

    def test_provider_is_detected_from_the_payload_shape_not_the_argument(self):
        self.start()
        payload = copilot_claude_format("subagentStart", COPILOT_PAYLOADS["subagentStart"])
        self.hook(payload, "claude", "SubagentStart")
        self.hook(CLAUDE_PAYLOADS["SubagentStart"], "copilot", "subagentStart")
        first, second = [event for event in self.events() if event.get("source") == "hook"]
        self.assertEqual((first["provider"], first["ts"]), ("copilot", "2026-12-18T10:00:05.000Z"))
        self.assertEqual(second["provider"], "claude")

    def test_event_name_comes_from_the_payload_when_no_argument_is_given(self):
        self.start()
        self.hook(CLAUDE_PAYLOADS["SubagentStop"], "claude")
        (event,) = [event for event in self.events() if event.get("source") == "hook"]
        self.assertEqual(event["type"], "hook-agent-stop")

    def test_one_event_from_three_hook_sources_is_recorded_once_and_counted_once(self):
        """Copilot runs .github/hooks and both .claude/settings*.json files for each event."""
        self.start()
        for name in ("subagentStart", "subagentStop"):
            native = COPILOT_PAYLOADS[name]
            self.hook(native, "copilot", name)
            claude_name = name[0].upper() + name[1:]
            self.hook(copilot_claude_format(name, native), "claude", claude_name)  # .claude/settings.json
            self.hook(copilot_claude_format(name, native), "claude", claude_name)  # settings.local.json
        recorded = [event for event in self.events() if event.get("source") == "hook"]
        self.assertEqual(len(recorded), 6)
        self.assertEqual(len({event["id"] for event in recorded}), 2)
        self.tool("report")
        text = (self.root / STORY_DIR / "execution-report.md").read_text(encoding="utf-8")
        self.assertIn("4 duplicate id(s) counted once", text)
        self.assertIn("2 hook event(s) (1 hook-measured specialist run(s), 0 also recorded by Lead)", text)
        self.assertIn("engineer started at 2026-12-18T10:00:05.000Z, 13s, hook-measured", text)

    def test_resumed_session_start_is_not_collapsed_into_the_original_start(self):
        self.start()
        for source in ("startup", "resume", "compact", "resume"):
            self.hook(dict(CLAUDE_PAYLOADS["SessionStart"], source=source), "claude")
        self.hook(COPILOT_PAYLOADS["sessionStart"], "copilot", "sessionStart")
        self.hook(dict(COPILOT_PAYLOADS["sessionStart"], source="resume"), "copilot", "sessionStart")
        recorded = [event for event in self.events() if event.get("source") == "hook"]
        self.assertEqual(len(recorded), 6)
        claude_ids = [event["id"] for event in recorded if event["provider"] == "claude"]
        self.assertEqual(len(set(claude_ids)), 3)  # startup, resume, compact; the repeated resume is one id
        self.assertEqual(claude_ids[1], claude_ids[3])
        self.assertEqual(len({event["id"] for event in recorded if event["provider"] == "copilot"}), 2)
        self.assertNotIn("resume", self.all_written())

    def test_active_story_directory_outside_the_repository_is_ignored(self):
        outside = Path(self.temporary.name) / "outside" / "specs" / "001-demo" / "stories" / "us-001"
        outside.mkdir(parents=True)
        (self.root / ".factory/analytics").mkdir(parents=True)
        for story_dir in ("../outside/specs/001-demo/stories/us-001", str(outside),
                          "specs/../../outside/specs/001-demo/stories/us-001"):
            with self.subTest(story_dir=story_dir):
                (self.root / ".factory/analytics/active-story.json").write_text(
                    json.dumps({"story": STORY, "dir": story_dir, "session": "s", "provider": "claude"}),
                    encoding="utf-8")
                result = self.tool("record", "dispatch", "--role", "engineer")
                self.assertEqual(result.returncode, 0)
                self.assertTrue(any("outside the repository" in line for line in self.warnings(result)),
                                result.stderr)
                self.hook(CLAUDE_PAYLOADS["SubagentStart"], "claude")  # silent: hook() asserts empty stderr
                self.assertEqual(list(outside.iterdir()), [])
        lines = (self.root / ".factory/analytics/unassigned.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 6)
        self.assertTrue(all(json.loads(line)["story"] is None for line in lines))

    def test_unused_and_unknown_events_are_ignored(self):
        self.start()
        before = self.events()
        ignored = [
            ({"session_id": CLAUDE_SESSION, "hook_event_name": "PreToolUse", "tool_name": "Bash",
              "tool_input": {"command": SECRET}, "tool_use_id": "toolu_1", "agent_id": CLAUDE_AGENT}, ("claude",)),
            ({"session_id": CLAUDE_SESSION, "hook_event_name": "PostToolUse", "duration_ms": 900,
              "tool_use_id": "toolu_1"}, ("claude",)),
            ({"session_id": CLAUDE_SESSION, "hook_event_name": "UserPromptSubmit", "prompt": SECRET}, ("claude",)),
            ({"session_id": CLAUDE_SESSION, "hook_event_name": "Stop", "agent_id": CLAUDE_AGENT}, ("claude",)),
            ({"sessionId": COPILOT_SESSION, "timestamp": COPILOT_MS, "toolName": "powershell",
              "toolCallId": "toolu_2", "agentId": COPILOT_AGENT}, ("copilot", "postToolUse")),
            ({"sessionId": COPILOT_SESSION, "timestamp": COPILOT_MS, "agentId": COPILOT_AGENT,
              "stopReason": "end_turn"}, ("copilot", "agentStop")),
            ({"sessionId": COPILOT_SESSION, "timestamp": COPILOT_MS, "prompt": SECRET}, ("copilot",)),
            # a subagent event without an agent id can be neither paired nor de-duplicated
            ({"sessionId": COPILOT_SESSION, "timestamp": COPILOT_MS}, ("copilot", "subagentStart")),
        ]
        for payload, arguments in ignored:
            with self.subTest(arguments=arguments, payload=sorted(payload)):
                self.hook(payload, *arguments)
        self.assertEqual(self.events(), before)
        self.assertFalse((self.root / ".factory/analytics/unassigned.jsonl").exists())

    def test_malformed_or_empty_input_exits_zero_and_writes_nothing(self):
        self.start()
        before = self.events()
        for data in (b"", b"   \n", b"{broken", b"[1, 2]", b"null", b"\xff\xfe\x00garbage", b'"text"'):
            with self.subTest(data=data):
                self.hook(data, "claude")
        self.hook(b"{}")  # no provider argument at all
        self.assertEqual(self.events(), before)

    def test_unwritable_event_file_exits_zero_silently(self):
        self.start()
        path = self.root / STORY_DIR / "execution-events.jsonl"
        path.unlink()
        path.mkdir()  # appending to a directory fails
        self.hook(CLAUDE_PAYLOADS["SubagentStart"], "claude")
        self.assertTrue(path.is_dir())

    def test_handler_exception_never_escapes(self):
        with mock.patch.object(events_module, "hook", side_effect=RuntimeError("boom")), \
                mock.patch.object(events_module.sys, "stdin", io.TextIOWrapper(io.BytesIO(b'{"a": 1}'))):
            self.assertEqual(events_module.main(["--root", str(self.root), "hook", "claude"]), 0)
        with mock.patch.object(events_module, "hook", side_effect=KeyboardInterrupt), \
                mock.patch.object(events_module.sys, "stdin", io.TextIOWrapper(io.BytesIO(b'{"a": 1}'))):
            self.assertEqual(events_module.main(["--root", str(self.root), "hook", "claude"]), 0)

    def test_without_an_active_story_hook_events_are_unassigned(self):
        self.hook(CLAUDE_PAYLOADS["SubagentStart"], "claude")
        lines = (self.root / ".factory/analytics/unassigned.jsonl").read_text(encoding="utf-8").splitlines()
        (event,) = [json.loads(line) for line in lines]
        self.assertIsNone(event["story"])
        self.assertEqual(event["type"], "hook-agent-start")


class HookReportTests(Project):
    write_events = ReportTests.write_events
    report = ReportTests.report
    section = staticmethod(ReportTests.section)

    @staticmethod
    def hook_event(ts, kind, agent=None, role=None, session="provider-session"):
        event = {"ts": ts, "type": kind, "source": "hook", "session": session, "provider": "copilot", "role": role}
        if agent:
            event["agent"] = agent
        return event

    def test_hook_timing_replaces_lead_timing_for_the_same_invocation_without_double_counting(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "story-start"},
            self.hook_event("2026-12-18T09:59:58.000Z", "hook-session-start"),
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial",
             "summary": "Build it"},
            self.hook_event("2026-12-18T10:00:05.000Z", "hook-agent-start", "a1", "engineer"),
            # concurrent QA recorded by Lead only
            {"ts": "2026-12-18T10:02:00.000Z", "type": "dispatch", "role": "qa-engineer", "purpose": "verification"},
            {"ts": "2026-12-18T10:06:00.000Z", "type": "return", "role": "qa-engineer", "outcome": "PASS"},
            self.hook_event("2026-12-18T10:09:00.000Z", "hook-agent-stop", "a1", "engineer"),
            {"ts": "2026-12-18T10:10:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
            # a reviewer run seen only by the hook, and an engineer start whose stop never arrived
            self.hook_event("2026-12-18T10:11:00.000Z", "hook-agent-start", "a2", "code-reviewer"),
            self.hook_event("2026-12-18T10:12:00.000Z", "hook-agent-stop", "a2", "code-reviewer"),
            self.hook_event("2026-12-18T10:13:00.000Z", "hook-agent-start", "a3", "engineer"),
            {"ts": "2026-12-18T10:20:00.000Z", "type": "checkpoint"},
        ])
        text = self.report()
        summary, agents, limits = self.section(text, "A"), self.section(text, "B"), self.section(text, "G")
        # engineer 8m 55s (hook) instead of 10m (Lead) + QA 4m + reviewer 1m: 13m 55s, not 23m 55s
        self.assertIn("| Cumulative specialist time (hook start to stop where measured, otherwise dispatch to "
                      "return) | 13m 55s | hook + recorder |", summary)
        self.assertIn("| Sessions | 1 | recorder |", summary)
        self.assertIn("| Session gaps | 0s | recorder |", summary)
        self.assertIn("| First event | 2026-12-18T09:59:58.000Z | hook |", summary)
        self.assertIn("| Last event | 2026-12-18T10:20:00.000Z | recorder |", summary)
        self.assertIn("| Wall clock, first to last event | 20m 02s | hook + recorder |", summary)
        self.assertNotIn("clock anomal", text)
        self.assertIn("6 hook event(s) (2 hook-measured specialist run(s), 1 also recorded by Lead); "
                      "sources present: recorder, hook", summary)
        self.assertIn("| engineer | 1 | 1 | 8m 55s | initial 1 | done | 1 | hook |", agents)
        self.assertIn("| qa-engineer | 1 | 1 | 4m 00s | verification 1 | PASS | 0 | recorder |", agents)
        self.assertIn("| code-reviewer | 0 | 0 | 1m 00s | - | - | 1 | hook |", agents)
        self.assertIn("engineer (initial, 8m 55s hook; Lead-recorded 10m 00s): Build it -> done", agents)
        self.assertIn("2026-12-18T10:11:00.000Z code-reviewer (hook, 1m 00s): no Lead dispatch recorded", agents)
        self.assertIn("2026-12-18T10:13:00.000Z engineer (hook, incomplete): agent start without a stop", agents)
        self.assertIn("1 hook agent event(s) have no matching start or stop", limits)
        self.assertNotIn("Hook events unavailable", limits)

    def test_lead_and_hook_runs_of_the_same_role_are_matched_one_to_one_by_overlap(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            self.hook_event("2026-12-18T10:00:10.000Z", "hook-agent-start", "a1", "engineer"),
            self.hook_event("2026-12-18T10:04:00.000Z", "hook-agent-stop", "a1", "engineer"),
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
            {"ts": "2026-12-18T10:10:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "remediation"},
            self.hook_event("2026-12-18T10:10:30.000Z", "hook-agent-start", "a2", "engineer"),
            self.hook_event("2026-12-18T10:12:30.000Z", "hook-agent-stop", "a2", "engineer"),
            {"ts": "2026-12-18T10:13:00.000Z", "type": "return", "role": "engineer", "outcome": "fixed"},
        ])
        text = self.report()
        self.assertIn("| engineer | 2 | 2 | 5m 50s | initial 1, remediation 1 | done; fixed | 2 | hook |",
                      self.section(text, "B"))
        self.assertIn("4 hook event(s) (2 hook-measured specialist run(s), 2 also recorded by Lead)",
                      self.section(text, "A"))

    def test_resumed_subagent_reusing_its_agent_id_falls_back_to_lead_timing_for_its_later_run(self):
        # A resumed subagent keeps its agent id, so its later start and stop carry the same event ids as
        # the first run's and are counted once: the first Lead interval uses the hook timing and the
        # second, with no separate hook run, uses Lead's dispatch-to-return time.
        start = dict(self.hook_event("2026-12-18T10:00:10.000Z", "hook-agent-start", "a1", "engineer"), id="h-start")
        stop = dict(self.hook_event("2026-12-18T10:04:00.000Z", "hook-agent-stop", "a1", "engineer"), id="h-stop")
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            start,
            stop,
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
            {"ts": "2026-12-18T10:10:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "remediation"},
            dict(start, ts="2026-12-18T10:10:30.000Z"),
            dict(stop, ts="2026-12-18T10:12:30.000Z"),
            {"ts": "2026-12-18T10:13:00.000Z", "type": "return", "role": "engineer", "outcome": "fixed"},
        ])
        text = self.report()
        summary, agents = self.section(text, "A"), self.section(text, "B")
        # 3m 50s hook-measured for the first run + 3m 00s Lead-recorded for the resumed run
        self.assertIn("| engineer | 2 | 2 | 6m 50s | initial 1, remediation 1 | done; fixed | 1 | hook + recorder |",
                      agents)
        self.assertIn("engineer (initial, 3m 50s hook; Lead-recorded 5m 00s)", agents)
        self.assertIn("2 duplicate id(s) counted once", text)
        self.assertIn("(1 hook-measured specialist run(s), 1 also recorded by Lead)", summary)
        self.assertNotIn("no matching start or stop", text)

    def test_hook_run_of_a_different_role_is_not_merged_into_a_lead_interval(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            self.hook_event("2026-12-18T10:01:00.000Z", "hook-agent-start", "a1", "qa-engineer"),
            self.hook_event("2026-12-18T10:02:00.000Z", "hook-agent-stop", "a1", "qa-engineer"),
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
        ])
        agents = self.section(self.report(), "B")
        self.assertIn("| engineer | 1 | 1 | 5m 00s | initial 1 | done | 0 | recorder |", agents)
        self.assertIn("| qa-engineer | 0 | 0 | 1m 00s | - | - | 1 | hook |", agents)

    def test_hook_run_that_only_touches_a_lead_interval_is_not_merged(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
            self.hook_event("2026-12-18T10:05:00.000Z", "hook-agent-start", "a1", "engineer"),
            self.hook_event("2026-12-18T10:07:00.000Z", "hook-agent-stop", "a1", "engineer"),
        ])
        text = self.report()
        self.assertIn("| engineer | 1 | 1 | 7m 00s | initial 1 | done | 1 | hook + recorder |",
                      self.section(text, "B"))
        self.assertIn("(1 hook-measured specialist run(s), 0 also recorded by Lead)", self.section(text, "A"))

    def test_non_factory_subagents_are_listed_separately_and_not_counted(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            self.hook_event("2026-12-18T10:00:10.000Z", "hook-agent-start", "a1", "engineer"),
            self.hook_event("2026-12-18T10:01:00.000Z", "hook-agent-start", "x1", "Explore"),
            self.hook_event("2026-12-18T10:04:00.000Z", "hook-agent-stop", "a1", "engineer"),
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
            self.hook_event("2026-12-18T10:20:00.000Z", "hook-agent-stop", "x1", "Explore"),
            self.hook_event("2026-12-18T10:21:00.000Z", "hook-agent-start", "g1", "general-purpose"),
            self.hook_event("2026-12-18T10:22:00.000Z", "hook-agent-stop", "g1", "general-purpose"),
            self.hook_event("2026-12-18T10:23:00.000Z", "hook-agent-start", "c1", "my-custom-agent"),
        ])
        text = self.report()
        summary, agents, improvements = self.section(text, "A"), self.section(text, "B"), self.section(text, "F")
        self.assertIn("| Cumulative specialist time (hook start to stop where measured, otherwise dispatch to "
                      "return) | 3m 50s | hook |", summary)
        self.assertIn("| Time with two or more specialists active | 0.0s | hook |", summary)
        self.assertIn("(1 hook-measured specialist run(s), 1 also recorded by Lead; 2 other subagent run(s) "
                      "not counted)", summary)
        self.assertIn("| engineer | 1 | 1 | 3m 50s | initial 1 | done | 1 | hook |", agents)
        for role in ("Explore", "general-purpose", "my-custom-agent"):
            self.assertNotIn(f"| {role} |", agents)
            self.assertNotIn(f"Z {role} (hook", agents)
        self.assertIn("Other subagents (not counted)", agents)
        self.assertIn("- Explore: 1 hook run(s), 0 Lead dispatch(es), measured 19m 00s.", agents)
        self.assertIn("- general-purpose: 1 hook run(s), 0 Lead dispatch(es), measured 1m 00s.", agents)
        self.assertIn("- my-custom-agent: 0 hook run(s), 0 Lead dispatch(es), measured unknown, "
                      "1 incomplete hook event(s).", agents)
        self.assertIn("Longest recorded work item: engineer", improvements)
        self.assertNotIn("Explore", improvements)

    def test_without_hook_events_the_report_says_hooks_were_unavailable(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
        ])
        text = self.report()
        self.assertIn("0 hook event(s); sources present: recorder |", self.section(text, "A"))
        self.assertIn("| Cumulative specialist time (dispatch to return) | 5m 00s | recorder |", text)
        self.assertIn("Hook events unavailable: no native provider hook events were recorded (normal when provider "
                      "hooks are not installed or opted in, or the folder is not trusted)", self.section(text, "G"))


FIXTURES = REPOSITORY_ROOT / "tests" / "fixtures" / "analytics"
FIXTURE_STORIES = {  # fixture file -> story key it is reported under
    "005-us-004.jsonl": "005-sample-feature/us-004",
    "005-us-005.jsonl": "005-sample-feature/us-005",
    "005-us-005-interrupted.jsonl": "005-marked/us-005",
    "006-us-001.jsonl": "006-second-feature/us-001",
    "old-format.jsonl": "001-sample/us-001",
    "unknown-event-type.jsonl": "001-sample/us-002",
    "focused-and-broad.jsonl": "002-sample/us-001",  # Feature 027 US-002, planted
}


class AnalyticsFixtureTests(Project):
    """Feature 026 US-004 (SC-006): reports regenerated from neutralised copies of three real event
    records (owner decision D1, Option B) and from small planted fixtures."""

    use_git = False
    section = staticmethod(ReportTests.section)

    def setUp(self):
        super().setUp()
        for name, story in FIXTURE_STORIES.items():
            feature, number = story.split("/")
            target = self.root / "specs" / feature / "stories" / number / "execution-events.jsonl"
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(FIXTURES / name, target)

    def report_for(self, name):
        story = FIXTURE_STORIES[name]
        result = self.tool("report", story)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.warnings(result), [])
        feature, number = story.split("/")
        return (self.root / "specs" / feature / "stories" / number / "execution-report.md").read_text(encoding="utf-8")

    def test_fixtures_are_neutralised_copies(self):
        forbidden = re.compile(r"(?i)lyniq|research|backup|claim|personalis|outline|49 files|overwrit|proposal|restore")
        for name in FIXTURE_STORIES:
            for line in (FIXTURES / name).read_text(encoding="utf-8").splitlines():
                event = json.loads(line)
                for field in ("story", "summary", "outcome", "reason"):
                    with self.subTest(fixture=name, id=event["id"], field=field):
                        self.assertIsNone(forbidden.search(str(event.get(field) or "")))

    def test_unmarked_long_interval_is_flagged_and_unchanged_and_missing_telemetry_is_disclosed(self):
        text = self.report_for("005-us-005.jsonl")
        summary, agents, checks = self.section(text, "A"), self.section(text, "B"), self.section(text, "D")
        self.assertIn("| Cumulative specialist time (dispatch to return) | 21h 27m | recorder | "
                      "dispatch-to-return elapsed |", summary)
        item = [line for line in agents.splitlines() if line.startswith("- 2026-12-19T06:38:15.042Z engineer")]
        self.assertEqual(len(item), 1, agents)
        self.assertIn("(remediation, 12h 15m)", item[0])
        self.assertIn("[possibly includes waiting: no interruption marker on an interval over 4h 00m; value unchanged]",
                      item[0])
        self.assertIn("engineer interval dispatched at 2026-12-19T06:38:15.042Z lasted 12h 15m with no interruption "
                      "marker", self.section(text, "F"))
        self.assertIn("| Automated check time (sum of runs) | unknown: check telemetry missing", summary)
        self.assertNotRegex(summary, r"\| Automated check time \(sum of runs\) \| 0")
        self.assertIn("Check telemetry missing: 14 Engineer or QA return(s) were recorded", checks)
        self.assertIn("(9 of them report test results in their outcome)", self.section(text, "G"))
        for kind in ("elapsed (reference)", "dispatch-to-return elapsed", "concurrent (specialists)",
                     "waiting or interruption", "concurrent (check runs)", "| unknown |"):
            self.assertIn(kind, summary)

    def test_marked_interval_is_elapsed_with_interruption_not_active_time(self):
        text = self.report_for("005-us-005-interrupted.jsonl")
        summary, agents = self.section(text, "A"), self.section(text, "B")
        # 21h 27m less the 12h 15m interrupted interval
        self.assertIn("| Cumulative specialist time (dispatch to return; excludes 1 interrupted interval(s)) | 9h 12m |",
                      summary)
        self.assertIn("| Interrupted specialist intervals (not counted as active time; active portion unknown) | "
                      "12h 15m elapsed in 1 interval(s) (usage-limit 1) | recorder | "
                      "dispatch-to-return elapsed with interruption |", summary)
        self.assertIn("engineer (remediation, 12h 15m elapsed with interruption: usage-limit; not active time, "
                      "active portion unknown)", agents)
        self.assertIn("| engineer | 11 | 11 | 7h 20m + 1 interrupted interval(s), active portion unknown |", agents)
        self.assertNotIn("possibly includes waiting", text)
        self.assertNotIn("12h 15m (55% of wall clock)", self.section(text, "F"))
        self.assertRegex(self.section(text, "E"), r"\| Interruptions [^|]*\| 2 \|[^|]*engineer at 2026-12-19T18:53:59")

    def test_006_scope_identical_failure_cycles_and_purpose_conflict(self):
        text = self.report_for("006-us-001.jsonl")
        checks, cycles, investigate = self.section(text, "D"), self.section(text, "C"), self.section(text, "F")
        unit_rows = [line for line in checks.splitlines() if "| `npm run test:unit` |" in line]
        self.assertEqual(len(unit_rows), 5)
        for row in unit_rows:
            self.assertIn("| full-suite | whole-suite |", row)
        self.assertIn("`npm run test:unit -- --reporter=default --reporter=json --outputFile=~/AppData/Local/Temp/claude/"
                      "s/672209318904/scratchpad/qa/unit.json` declared focused-unit in 1 run(s) but its derived scope "
                      "is whole-suite", checks)
        self.assertIn("`npm run test:unit` failed identically at 2026-12-20T19:35:28.381Z and "
                      "2026-12-20T20:32:20.308Z (exit 1, same counts, tree unchanged).", investigate)
        self.assertIn("remediation dispatches: 2; remediation cycles: 3", cycles)
        self.assertIn("- The tooling-failure cycle at 2026-12-20T20:50:45.482Z had no remediation dispatch before the "
                      "next cycle; the next dispatch was ux-designer recorded `initial` at 2026-12-20T20:50:45.891Z.",
                      cycles)
        conflicts = [line for line in cycles.splitlines() if "possibly a re-review or rework" in line]
        self.assertEqual(conflicts, ["- 2026-12-20T20:50:45.891Z ux-designer dispatch recorded `initial` after the "
                                     "tooling-failure cycle at 2026-12-20T20:50:45.482Z, and ux-designer was previously "
                                     "dispatched at 2026-12-20T20:48:57.401Z: possibly a re-review or rework; record "
                                     "those as `verification` or `remediation`."])
        self.assertIn("1 dispatch purpose(s) may not match the sequence of events (see C); they are reported as "
                      "recorded and counts are unchanged.", self.section(text, "G"))

    def test_005_us_004_cycles_and_one_consistent_scope_for_npm_run_test_unit(self):
        text = self.report_for("005-us-004.jsonl")
        checks, cycles = self.section(text, "D"), self.section(text, "C")
        self.assertIn("remediation dispatches: 3; remediation cycles: 4", cycles)
        self.assertIn("- 2 cycles recorded together at 2026-12-19T00:13:43.584Z to 2026-12-19T00:13:43.798Z "
                      "(incorrect-implementation, unmet-criterion) were addressed together by one remediation "
                      "dispatch (engineer at 2026-12-19T00:13:43.976Z).", cycles)
        self.assertNotIn("Purpose conflicts", cycles)
        rows = [line for line in checks.splitlines() if "| `npm run test:unit` |" in line]
        self.assertEqual(len(rows), 7)
        self.assertEqual({row.split(" | ")[3] for row in rows},
                         {"whole-suite", "whole-suite (disagrees with declared)"})
        self.assertEqual(sum("| full-suite | whole-suite |" in row for row in rows), 2)
        self.assertEqual(sum("| focused-unit | whole-suite (disagrees with declared) |" in row for row in rows), 5)
        self.assertIn("- `npm run test:unit` was recorded under more than one declared class (focused-unit 5, "
                      "full-suite 2); derived scope: whole-suite.", checks)
        self.assertIn("Whole-suite test runs (derived): 17; E2E runs: 5;", checks)

    def test_old_format_and_unknown_event_types_still_report(self):
        old = self.report_for("old-format.jsonl")
        self.assertIn("| Recorded owner waiting (checkpoint to owner resume) | unknown | unknown |", old)
        self.assertIn("The working-tree fingerprint is unknown for 1 check run(s)", old)
        self.assertIn("| `python -m unittest` | 1m 00s | 0 | unknown | first run |", old)
        unknown = self.report_for("unknown-event-type.jsonl")
        self.assertIn("from 5 recorded event(s)", unknown)
        self.assertIn("3 event(s) of a type this version does not recognise were ignored (agent-heartbeat 1, "
                      "missing 1, note 1)", self.section(unknown, "G"))
        self.assertIn("| qa-engineer | 1 | 1 | 9m 00s | verification 1 | PASS |", self.section(unknown, "B"))

    def test_summary_lists_missing_telemetry_and_shows_unknown_not_zero(self):
        stories = [f"specs/{FIXTURE_STORIES[name].replace('/', '/stories/')}"
                   for name in ("005-us-004.jsonl", "005-us-005.jsonl", "006-us-001.jsonl")]
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = self.tool("summary", *stories)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}, before)
        text = result.stdout
        row = SummaryTests.row
        self.assertEqual(row(text, "Automated check time"), "| Automated check time | 2 | 1 | 1h 34m | 1h 34m | 3h 09m |")
        self.assertEqual(row(text, "Whole-suite test runs (derived)"),
                         "| Whole-suite test runs (derived) | 2 | 1 | 15.5 | 15.5 | 31 |")
        self.assertEqual(row(text, "E2E runs"), "| E2E runs | 2 | 1 | 6.0 | 6 | 12 |")
        self.assertIn("their check time and counts are unknown, not zero: `005-sample-feature/us-005`.", text)
        self.assertEqual(row(text, "005-sample-feature/us-005"),
                         "| 005-sample-feature/us-005 | 22h 14m | 11 | 3 | 8 | 6 | "
                         + " | ".join(["unknown"] * 7) + " | 2 | 44m 56s | 0 | 19h 36m |")
        # Feature 027: the new measures over the same three stories; the story without telemetry is unknown
        self.assertEqual(row(text, "Focused runs (derived scope targeted)"),
                         "| Focused runs (derived scope targeted) | 2 | 1 | 16.0 | 16 | 32 |")
        self.assertEqual(row(text, "Broad runs (derived whole-suite, expensive by class or duration)"),
                         "| Broad runs (derived whole-suite, expensive by class or duration) | 2 | 1 | 11.5 | 11.5 | 23 |")
        self.assertEqual(row(text, "Full-application E2E runs (derived whole-suite)"),
                         "| Full-application E2E runs (derived whole-suite) | 2 | 1 | 3.5 | 3.5 | 7 |")
        self.assertIn("| Story | Story wall clock | Engineering passes | QA passes | Code Review passes | "
                      "Remediation cycles | Automated check time | Full-suite runs | Whole-suite test runs | E2E runs | "
                      "Focused runs | Broad runs | Full-application E2E runs | Recorded owner interventions | "
                      "Recorded owner waiting | Specialist Engineering passes | Engineering time |", text)
        self.assertIn("All three are unknown, not zero, for a story with no check run of known scope", text)


class FocusedAndBroadTests(Project):
    """Feature 027 US-002 (SC-004): focused, broad and other runs, full-application E2E runs, check time by
    role, broad-run reasons, and failed checks with what followed. Broad follows owner decision D1, option A."""

    use_git = False
    section = staticmethod(ReportTests.section)
    write_events = ReportTests.write_events
    report = ReportTests.report
    check = staticmethod(ReportTests.check)
    FIXTURE = "focused-and-broad.jsonl"
    STORY = FIXTURE_STORIES[FIXTURE]

    def fixture_report(self, name=FIXTURE):
        feature, number = FIXTURE_STORIES[name].split("/")
        target = self.root / "specs" / feature / "stories" / number / "execution-events.jsonl"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(FIXTURES / name, target)
        result = self.tool("report", FIXTURE_STORIES[name])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.warnings(result), [])
        return target.with_name("execution-report.md").read_text(encoding="utf-8")

    @staticmethod
    def table(text, header):
        """The data rows of the Markdown table whose header row starts with ``header``."""
        lines = text.splitlines()
        start = next(index for index, line in enumerate(lines) if line.startswith(header))
        rows = []
        for line in lines[start + 2:]:
            if not line.startswith("|"):
                break
            rows.append(line)
        return rows

    def test_fixture_holds_only_neutral_planted_data(self):
        events = [json.loads(line) for line in (FIXTURES / self.FIXTURE).read_text(encoding="utf-8").splitlines()]
        checks = [event for event in events if event["type"] == "check"]
        self.assertEqual(len(checks), 9)
        self.assertEqual({event["role"] for event in checks}, {"engineer", "qa-engineer"})
        self.assertEqual([event.get("reason") for event in checks],
                         [None, None, None, "shared authentication change", None, None, None, None, "project policy"])
        self.assertEqual({event["story"] for event in events}, {self.STORY})
        for event in events:  # nothing but the known fields: no output, file contents or environment values
            self.assertLessEqual(set(event), {"id", "ts", "session", "provider", "story", "type", "role", "purpose",
                                              "summary", "outcome", "class", "command", "duration_ms", "exit",
                                              "counts", "tree", "code_tree", "end", "reason"})
            self.assertNotRegex(json.dumps(event), r"(?i)token|secret|password|://|[A-Za-z]:\\\\|/home/|/Users/")

    def test_fixture_report_has_the_exact_focused_broad_and_role_values(self):
        text = self.fixture_report()
        checks = self.section(text, "D")
        # existing values are still shown
        self.assertIn("Total runs: 9; measured time: 21m 22s; declared full-suite runs: 0; repeated commands: 2; "
                      "failed runs (non-zero or unknown exit): 2;", checks)
        self.assertIn("Whole-suite test runs (derived): 4; E2E runs: 5;", checks)
        # 4 + 3 + 2 = 9 runs and 2m 17s + 18m 30s + 35s = 21m 22s
        self.assertIn("Focused runs: 4 (2m 17s); broad runs: 3 (18m 30s); other runs: 2 (35s); full-application E2E "
                      "runs: 2 (source: recorder; the three groups add up to the 9 total run(s)).", checks)
        self.assertEqual(self.table(checks, "| Role | Runs | Time |"), [
            "| engineer | 7 | 19m 02s | 3 | 2 | 2 | recorder |",
            "| qa-engineer | 2 | 2m 20s | 1 | 1 | 0 | recorder |",
        ])
        self.assertEqual(self.table(checks, "| Start | Role | Command (declared class) |"), [
            "| 2026-12-21T10:20:00.000Z | engineer | `npm run test:e2e` (e2e) | 9m 00s | failed (exit 1) | "
            "shared authentication change |",
            "| 2026-12-21T10:35:00.000Z | engineer | `npm run test:e2e` (e2e) | 8m 00s | passed (exit 0) | "
            "no reason recorded |",
            "| 2026-12-21T10:52:00.000Z | qa-engineer | `npm run test:integration` (integration) | 1m 30s | "
            "passed (exit 0) | project policy |",
        ])
        self.assertEqual(text.count("no reason recorded"), 1)  # only the one broad run without a reason
        # the fast whole-suite unit run and the typecheck are other; no targeted run is asked for a reason
        broad = "\n".join(self.table(checks, "| Start | Role | Command (declared class) |"))
        for command in ("npm run test:unit", "npx tsc --noEmit", "npx vitest run", "npx playwright test"):
            self.assertNotIn(command, broad)
        failed = [line for line in checks.splitlines() if line.startswith("- 2026-12-21T")
                  and ("followed by" in line or "no other check run" in line)]
        self.assertEqual(failed, [
            "- 2026-12-21T10:20:00.000Z engineer `npm run test:e2e` (broad, 9m 00s, exit 1): followed by 2 run(s) "
            "before the same command ran again: `npx playwright test tests/e2e/sign-in.spec.ts` (focused, 40s, exit 1); "
            "`npx playwright test tests/e2e/sign-in.spec.ts` (focused, 35s, exit 0). The same command next ran at "
            "2026-12-21T10:35:00.000Z (exit 0).",
            "- 2026-12-21T10:30:00.000Z engineer `npx playwright test tests/e2e/sign-in.spec.ts` (focused, 40s, "
            "exit 1): no other check run was recorded before the same command ran again. The same command next ran "
            "at 2026-12-21T10:32:00.000Z (exit 0).",
        ])
        self.assertIn("Failed checks and what followed (2 run(s) with a non-zero or unknown exit;", checks)

    def test_limits_are_disclosed_in_sections_d_and_g(self):
        text = self.fixture_report()
        checks, limits = self.section(text, "D"), self.section(text, "G")
        for phrase in ("the scope is derived from the command text",
                       "E2E runs are detected by the declared class or the command wording",
                       "a fast run declared full-suite is still counted as broad",
                       "check runs made outside `factory_events.py run` are not visible",
                       "a reason is free text given when the check was run and is not verified",
                       "its declared class is component, integration, e2e, full-suite or build, or it took at least "
                       "60 seconds",
                       "A missing reason blocks nothing and is not a finding by itself"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, checks)
        self.assertIn("- Focused, broad and full-application E2E figures are derived (see D): the scope comes from the "
                      "command text, E2E runs are detected by the declared class or the command wording, and a fast "
                      "run declared full-suite still counts as broad. Check runs made outside `factory_events.py run` "
                      "are not visible. A broad-run reason is free text and is not verified.", limits)

    def test_broad_needs_a_whole_suite_test_run_that_is_expensive_by_class_or_duration(self):
        def at(minute):
            return f"2026-12-18T10:{minute:02d}:00.000Z"
        self.write_events([
            {"ts": at(0), "type": "dispatch", "role": "engineer", "purpose": "initial"},
            # other: whole-suite test runs that are not expensive (the rejected option B would list them)
            self.check(at(1), "t1", command="npm run test:unit", check_class="focused-unit", duration_ms=20000),
            self.check(at(2), "t2", command="npm test", check_class="other", duration_ms=59999),
            # broad by duration alone, and by class alone (a fast run declared full-suite: disclosed limit)
            self.check(at(3), "t3", command="npm run test:unit", check_class="focused-unit", duration_ms=60000),
            self.check(at(5), "t4", command="python -m unittest", check_class="full-suite", duration_ms=5000),
            # other: expensive by class and duration but the scope is unknown, or not a test run
            self.check(at(6), "t5", command="some-tool --flag", check_class="e2e", duration_ms=600000),
            self.check(at(17), "t6", command="npx tsc --noEmit", check_class="build", duration_ms=90000),
            # focused: targeted, however slow or whatever class
            self.check(at(19), "t7", command="npx playwright test tests/e2e/a.spec.ts", check_class="e2e",
                       duration_ms=300000, role=None),
            # full-application E2E by command wording, but fast and not declared expensive: counted, not broad
            self.check(at(25), "t8", command="npx playwright test", check_class="other", duration_ms=30000,
                       role="reviewer"),
            {"ts": at(40), "type": "return", "role": "engineer", "outcome": "done"},
        ])
        checks = self.section(self.report(), "D")
        self.assertIn("Focused runs: 1 (5m 00s); broad runs: 2 (1m 05s); other runs: 5 (13m 20s); full-application "
                      "E2E runs: 1 (source: recorder; the three groups add up to the 8 total run(s)).", checks)
        self.assertEqual(self.table(checks, "| Start | Role | Command (declared class) |"), [
            f"| {at(3)} | engineer | `npm run test:unit` (focused-unit) | 1m 00s | passed (exit 0) | no reason recorded |",
            f"| {at(5)} | engineer | `python -m unittest` (full-suite) | 5.0s | passed (exit 0) | no reason recorded |",
        ])
        # Engineering and QA are always listed; other roles and runs without a role follow
        self.assertEqual(self.table(checks, "| Role | Runs | Time |"), [
            "| engineer | 6 | 13m 55s | 0 | 2 | 4 | recorder |",
            "| qa-engineer | 0 | none recorded | 0 | 0 | 0 | recorder |",
            "| code-reviewer | 1 | 30s | 0 | 0 | 1 | recorder |",
            "| unknown | 1 | 5m 00s | 1 | 0 | 0 | recorder |",
        ])
        self.assertIn("Failed checks and what followed: no failed check runs were recorded.", checks)
        result = self.tool("summary")
        self.assertEqual(SummaryTests.row(result.stdout, "001-demo/us-001"),
                         "| 001-demo/us-001 | 40m 00s | 1 | 0 | 0 | 0 | 19m 25s | 1 | 5 | 3 | 1 | 2 | 1 | 0 | unknown | "
                         "0 | 40m 00s |")

    def test_reasons_are_shown_as_recorded_and_never_invented(self):
        long_reason = "why " * 80
        events = [
            self.check("2026-12-18T10:01:00.000Z", "t1", command="npm run test:e2e", check_class="e2e", exit=2),
            self.check("2026-12-18T10:05:00.000Z", "t2", command="npm run test:e2e", check_class="e2e"),
            self.check("2026-12-18T10:09:00.000Z", "t3", command="npm run test:e2e", check_class="e2e"),
            self.check("2026-12-18T10:13:00.000Z", "t4", command="npm run test:e2e", check_class="e2e"),
            self.check("2026-12-18T10:17:00.000Z", "t5", command="npx vitest run tests/unit/a.test.ts",
                       check_class="focused-unit", exit=1),
        ]
        events[0]["reason"] = "critical | regression found"
        events[1]["reason"] = "   "
        events[2]["reason"] = 7  # not text: a foreign recorder
        events[3]["reason"] = long_reason
        events[4]["reason"] = "targeted runs may carry one, and it is simply not listed"
        events[2].pop("exit")
        events[2].pop("duration_ms")
        self.write_events(events)
        text = self.report()
        rows = self.table(self.section(text, "D"), "| Start | Role | Command (declared class) |")
        self.assertEqual(len(rows), 4)
        self.assertTrue(rows[0].endswith("| 2m 00s | failed (exit 2) | critical \\| regression found |"), rows[0])
        self.assertTrue(rows[1].endswith("| passed (exit 0) | no reason recorded |"), rows[1])
        self.assertTrue(rows[2].endswith("| unknown | unknown | no reason recorded |"), rows[2])
        self.assertTrue(rows[3].endswith("| " + events_module.clip(long_reason) + " |"), rows[3])
        self.assertNotIn("simply not listed", text)
        checks = self.section(text, "D")
        self.assertIn("Focused runs: 1 (2m 00s); broad runs: 4 (6m 00s, 1 without a recorded duration); other runs: "
                      "0 (0.0s); full-application E2E runs: 4", checks)
        self.assertIn("- 2026-12-18T10:01:00.000Z engineer `npm run test:e2e` (broad, 2m 00s, exit 2): no other check "
                      "run was recorded before the same command ran again. The same command next ran at "
                      "2026-12-18T10:05:00.000Z (exit 0).", checks)
        self.assertIn("- 2026-12-18T10:09:00.000Z engineer `npm run test:e2e` (broad, unknown, exit unknown): no other "
                      "check run was recorded before the same command ran again.", checks)
        self.assertIn("- 2026-12-18T10:17:00.000Z engineer `npx vitest run tests/unit/a.test.ts` (focused, 2m 00s, "
                      "exit 1): no other check run was recorded after it. The same command did not run again.", checks)

    def test_many_runs_after_a_failure_are_listed_up_to_five(self):
        events = [self.check("2026-12-18T10:00:00.000Z", "t0", command="npm run test:e2e", check_class="e2e", exit=1)]
        events += [self.check(f"2026-12-18T10:{minute:02d}:00.000Z", f"t{minute}", check_class="focused-unit",
                              command=f"npx vitest run tests/unit/{minute}.test.ts", duration_ms=1000)
                   for minute in range(5, 12)]
        self.write_events(events)
        line = next(line for line in self.section(self.report(), "D").splitlines()
                    if line.startswith("- 2026-12-18T10:00:00.000Z"))
        self.assertIn("followed by 7 run(s) to the end of the record: ", line)
        self.assertEqual(line.count("npx vitest run"), 5)
        self.assertTrue(line.endswith("; and 2 more. The same command did not run again."), line)

    def test_records_made_before_this_feature_still_report_with_no_reason_recorded(self):
        old = self.fixture_report("old-format.jsonl")
        checks = self.section(old, "D")
        self.assertIn("Focused runs: 0 (0.0s); broad runs: 1 (1m 00s); other runs: 0 (0.0s); full-application E2E "
                      "runs: 0", checks)
        self.assertEqual(self.table(checks, "| Start | Role | Command (declared class) |"), [
            "| 2026-11-02T09:20:00.000Z | engineer | `python -m unittest` (full-suite) | 1m 00s | passed (exit 0) | "
            "no reason recorded |"])
        self.assertIn("| `python -m unittest` | 1m 00s | 0 | unknown | first run |", checks)  # existing row unchanged
        unknown = self.fixture_report("unknown-event-type.jsonl")
        self.assertIn("Broad runs: none recorded.", self.section(unknown, "D"))
        self.assertIn("3 event(s) of a type this version does not recognise were ignored", self.section(unknown, "G"))
        expected = {"006-us-001.jsonl": ("Focused runs: 20 (29m 36s); broad runs: 13 (1h 37m); other runs: 21 "
                                         "(20m 43s); full-application E2E runs: 3", 13, 54),
                    "005-us-004.jsonl": ("Focused runs: 12 (6m 28s); broad runs: 10 (30m 35s); other runs: 26 "
                                         "(5m 05s); full-application E2E runs: 4", 10, 48)}
        for name, (line, broad, total) in expected.items():
            with self.subTest(fixture=name):
                checks = self.section(self.fixture_report(name), "D")
                self.assertIn(line, checks)
                self.assertIn(f"Total runs: {total};", checks)
                rows = self.table(checks, "| Start | Role | Command (declared class) |")
                self.assertEqual(len(rows), broad)
                for row in rows:
                    self.assertTrue(row.endswith("| no reason recorded |"), row)

    def test_missing_check_telemetry_shows_no_focused_or_broad_figures(self):
        text = self.fixture_report("005-us-005.jsonl")
        checks = self.section(text, "D")
        self.assertIn("Check telemetry missing", checks)
        for absent in ("Focused runs", "Broad runs", "broad runs", "Failed checks and what followed",
                       "no reason recorded"):
            self.assertNotIn(absent, text)

    def test_summary_shows_the_new_measures_and_unknown_where_records_cannot_support_them(self):
        for name in (self.FIXTURE, "old-format.jsonl", "005-us-005.jsonl"):
            self.fixture_report(name)
            feature, number = FIXTURE_STORIES[name].split("/")
            (self.root / "specs" / feature / "stories" / number / "execution-report.md").unlink()
        # a story whose only check run has an unknown scope: unknown, not zero
        (self.root / "specs" / "003-sample" / "stories" / "us-001").mkdir(parents=True)
        (self.root / "specs" / "003-sample" / "stories" / "us-001" / "execution-events.jsonl").write_text(
            json.dumps({"id": "u1", "session": "s1", "provider": "claude", "story": "003-sample/us-001",
                        **self.check("2026-12-18T10:01:00.000Z", "t1", command="some-tool --flag", check_class="e2e")})
            + "\n", encoding="utf-8")
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = self.tool("summary")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}, before)
        text, row = result.stdout, SummaryTests.row
        self.assertIn("from 4 story record(s)", text)
        self.assertEqual(row(text, "Focused runs (derived scope targeted)"),
                         "| Focused runs (derived scope targeted) | 2 | 2 | 2.0 | 2 | 4 |")
        self.assertEqual(row(text, "Broad runs (derived whole-suite, expensive by class or duration)"),
                         "| Broad runs (derived whole-suite, expensive by class or duration) | 2 | 2 | 2.0 | 2 | 4 |")
        self.assertEqual(row(text, "Full-application E2E runs (derived whole-suite)"),
                         "| Full-application E2E runs (derived whole-suite) | 2 | 2 | 1.0 | 1 | 2 |")
        self.assertEqual(row(text, self.STORY),
                         f"| {self.STORY} | 1h 00m | 1 | 1 | 0 | 0 | 21m 22s | 0 | 4 | 5 | 4 | 3 | 2 | 1 | unknown | "
                         "0 | 44m 50s |")
        self.assertEqual(row(text, "001-sample/us-001"),
                         "| 001-sample/us-001 | 1h 05m | 2 | 0 | 0 | 1 | 1m 00s | 1 | 1 | 0 | 0 | 1 | 0 | 1 | unknown | "
                         "0 | 53m 00s |")
        self.assertEqual(row(text, "003-sample/us-001"),
                         "| 003-sample/us-001 | unknown | unknown | unknown | unknown | unknown | 2m 00s | 0 | unknown | "
                         "1 | unknown | unknown | unknown | unknown | unknown | unknown | unknown |")
        self.assertEqual(row(text, "005-sample-feature/us-005"),
                         "| 005-sample-feature/us-005 | 22h 14m | 11 | 3 | 8 | 6 | "
                         + " | ".join(["unknown"] * 7) + " | 2 | 44m 56s | 0 | 19h 36m |")


class CheckScopeTests(unittest.TestCase):
    def test_scope_is_derived_from_the_command(self):
        cases = {
            "npm run test:unit": "whole-suite",
            "npm.cmd run test:unit": "whole-suite",
            "npm test": "whole-suite",
            "npm run test:integration -- --hookTimeout=60000": "whole-suite",
            "npm run test:unit -- --reporter=default --outputFile=~/x/unit.json": "whole-suite",
            "npm run test:unit -- tests/unit/outline tests/unit/ai": "targeted",
            "npm run test:integration -- --hookTimeout=60000 tests/integration/a": "targeted",
            "npx vitest run --config vitest.config.ts tests/unit": "whole-suite",
            "npx vitest run --config vitest.config.ts tests/unit/a tests/unit/b": "targeted",
            "npx vitest run --config ~/scratch/seed/vitest.config.mjs": "unknown",
            "npx vitest run --reporter verbose tests": "whole-suite",
            "node node_modules/vitest/vitest.mjs run tests/unit/a": "targeted",
            "node scripts/run-e2e.mjs": "whole-suite",
            "node scripts/run-e2e.mjs some-spec workflow.spec": "targeted",
            'node scripts/run-e2e.mjs some-spec -g "keyboard only"': "targeted",
            "python -m unittest": "whole-suite",
            "python -m unittest discover -s tests -t .": "whole-suite",
            "python -m unittest tests.unit.test_factory_events": "targeted",
            "pytest": "whole-suite",
            "pytest -k slow": "targeted",
            "python -m pytest tests/unit/test_a.py::test_b": "targeted",
            "go test ./...": "whole-suite",
            "go test -run TestX ./...": "targeted",
            "dotnet test": "whole-suite",
            "dotnet test --filter Category=Fast": "targeted",
            "npx tsc --noEmit": "whole-suite",
            "npx eslint .": "whole-suite",
            "sh -c [inline code]": "unknown",
            "python -c [inline code]": "unknown",
            "some-tool --flag": "unknown",
            "npx vitest run --unknown-option value": "unknown",
            "npx vitest run " + "x" * 200 + "...": "targeted",
            "npm run test:unit -- --a=" + "b" * 200 + "...": "unknown",
            "": "unknown",
            None: "unknown",
        }
        for command, expected in cases.items():
            with self.subTest(command=command):
                self.assertEqual(events_module.check_scope(command), expected)

    def test_test_runs_are_told_from_other_tools_and_fall_back_to_the_declared_class(self):
        def run(command, check_class="unknown"):
            return events_module._is_test_run({"command": command, "class": check_class})
        self.assertTrue(run("npm run test:unit", "lint"))
        self.assertFalse(run("npm run lint", "full-suite"))
        self.assertFalse(run("npx tsc --noEmit", "full-suite"))
        self.assertTrue(run("sh -c [inline code]", "integration"))
        self.assertFalse(run("sh -c [inline code]", "lint"))


class AccuracyReportTests(Project):
    """Feature 026 US-004: duration kinds, interruptions, derived scope and cycle explanations."""

    use_git = False
    write_events = ReportTests.write_events
    report = ReportTests.report
    section = staticmethod(ReportTests.section)
    check = staticmethod(ReportTests.check)

    def test_record_return_stores_an_interruption_and_rejects_unknown_values(self):
        self.start()
        self.tool("record", "dispatch", "--role", "engineer", "--purpose", "remediation")
        marked = self.tool("record", "return", "--role", "engineer", "--interrupted", "usage-limit")
        bogus = self.tool("record", "return", "--role", "engineer", "--interrupted", "bogus")
        bare = self.tool("record", "return", "--role", "engineer", "--interrupted")
        plain = self.tool("record", "return", "--role", "engineer")
        elsewhere = self.tool("record", "dispatch", "--role", "engineer", "--interrupted", "session-end")
        for result in (marked, bogus, bare, plain, elsewhere):
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.warnings(marked), [])
        self.assertEqual(len(self.warnings(bogus)), 1)
        self.assertIn("unknown interruption 'bogus'; recorded as unknown", bogus.stderr)
        self.assertEqual(len(self.warnings(elsewhere)), 1)
        recorded = self.events()
        self.assertEqual([event.get("interrupted") for event in recorded[2:]],
                         ["usage-limit", "unknown", "unknown", None, None])
        self.assertNotIn("interrupted", recorded[-1])

    def test_long_unmarked_interval_threshold_is_four_hours(self):
        self.assertEqual(events_module.LONG_INTERVAL_SECONDS, 4 * 3600)
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            {"ts": "2026-12-18T14:00:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
            {"ts": "2026-12-18T14:00:00.000Z", "type": "dispatch", "role": "qa-engineer", "purpose": "verification"},
            {"ts": "2026-12-18T18:00:01.000Z", "type": "return", "role": "qa-engineer", "outcome": "PASS"},
        ])
        text = self.report()
        agents = self.section(text, "B")
        self.assertIn("engineer (initial, 4h 00m): no summary recorded -> done\n", agents)
        self.assertIn("qa-engineer (verification, 4h 00m): no summary recorded -> PASS [possibly includes waiting",
                      agents)
        self.assertIn("| Cumulative specialist time (dispatch to return) | 8h 00m |", text)

    def test_overlapping_check_runs_rerun_key_by_command_and_mixed_classes(self):
        first = self.check("2026-12-18T10:00:00.000Z", "aaaa", command="npm run test:unit", check_class="focused-unit",
                           duration_ms=60000)
        second = self.check("2026-12-18T10:00:30.000Z", "aaaa", command="npm run test:unit", check_class="full-suite",
                            duration_ms=60000)
        self.write_events([first, second])
        text = self.report()
        self.assertIn("| Time with two or more check runs overlapping | 30s | recorder | concurrent (check runs) |",
                      self.section(text, "A"))
        self.assertIn("| full-suite | whole-suite | `npm run test:unit` | 1m 00s | 0 | unknown | unchanged |",
                      self.section(text, "D"))
        self.assertIn("Equivalent full-suite check `npm run test:unit` re-ran at 2026-12-18T10:00:30.000Z on an "
                      "unchanged tree", self.section(text, "F"))
        self.assertIn("was recorded under more than one declared class (focused-unit 1, full-suite 1)",
                      self.section(text, "D"))
        self.assertIn("1 check run(s) have a declared class that disagrees with the derived scope, and 1 command(s)",
                      self.section(text, "G"))

    def test_full_suites_per_pass_count_derived_whole_suite_test_runs(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            self.check("2026-12-18T10:01:00.000Z", "aaaa", command="npm run test:unit", check_class="focused-unit"),
            self.check("2026-12-18T10:05:00.000Z", "bbbb", command="npm run test:unit", check_class="focused-unit"),
            self.check("2026-12-18T10:09:00.000Z", "cccc", command="npm run lint", check_class="full-suite"),
            {"ts": "2026-12-18T10:20:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
        ])
        investigate = self.section(self.report(), "F")
        self.assertIn("2 full-suite runs within one engineer pass", investigate)
        self.assertNotIn("npm run lint` 2026", investigate)

    def test_remediation_dispatch_without_a_cycle_and_matching_counts_are_explained(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "remediation"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "engineer"},
        ])
        self.assertIn("The remediation dispatch to engineer at 2026-12-18T10:00:00.000Z has no recorded cycle before it.",
                      self.section(self.report(), "C"))
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "cycle", "reason": "regression"},
            {"ts": "2026-12-18T10:01:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "remediation"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "engineer"},
        ])
        cycles = self.section(self.report(), "C")
        self.assertIn("Each remediation cycle was followed by one remediation dispatch.", cycles)
        self.assertNotIn("Purpose conflicts", cycles)

    def test_check_telemetry_is_not_reported_missing_without_engineer_or_qa_returns(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "code-reviewer", "purpose": "verification"},
            {"ts": "2026-12-18T10:05:00.000Z", "type": "return", "role": "code-reviewer", "outcome": "PASS"},
        ])
        text = self.report()
        self.assertNotIn("telemetry missing", text)
        self.assertIn("| Automated check time (sum of runs) | unknown | unknown | cumulative checks |", text)

    def conflicts(self, sequence, interrupted=(), same_time=()):
        """Purpose-conflict lines for (role, purpose) dispatches, each returned, and "cycle" entries. Returns
        of the dispatches at the positions in `interrupted` are marked interrupted; dispatches at the positions
        in `same_time` share the previous item's timestamp (parallel dispatches)."""
        events, minute = [], -1
        for index, item in enumerate(sequence):
            minute += 0 if index in same_time else 1
            ts = f"2026-12-18T10:{minute:02d}:00.000Z"
            if item == "cycle":
                events.append({"ts": ts, "type": "cycle", "reason": "regression"})
            else:
                events.append({"ts": ts, "type": "dispatch", "role": item[0], "purpose": item[1]})
                returned = {"ts": ts.replace(":00.000Z", ":30.000Z"), "type": "return", "role": item[0]}
                if index in interrupted:
                    returned["interrupted"] = "usage-limit"
                events.append(returned)
        self.write_events(events)
        return [line for line in self.section(self.report(), "C").splitlines()
                if line.startswith("- ") and "possibly a re-review or rework" in line]

    def test_reviewer_initial_after_cycle_and_remediation_is_a_purpose_conflict(self):
        found = self.conflicts([("engineer", "initial"), ("code-reviewer", "initial"), "cycle",
                                ("engineer", "remediation"), ("code-reviewer", "initial")])
        self.assertEqual(found, ["- 2026-12-18T10:04:00.000Z code-reviewer dispatch recorded `initial` after the "
                                 "remediation dispatch to engineer at 2026-12-18T10:03:00.000Z, and code-reviewer was "
                                 "previously dispatched at 2026-12-18T10:01:00.000Z: possibly a re-review or rework; "
                                 "record those as `verification` or `remediation`."])

    def test_repeat_reviewer_initial_without_a_cycle_is_not_a_purpose_conflict(self):
        # Changed from round 1 (which flagged any repeat): with no cycle or remediation between them, a
        # second `initial` review may be a separate first review, so it is no longer flagged.
        self.assertEqual(self.conflicts([("engineer", "initial"), ("qa-engineer", "initial"),
                                         ("qa-engineer", "initial")]), [])

    def test_parallel_initial_parts_are_not_purpose_conflicts(self):
        self.assertEqual(self.conflicts([("engineer", "initial"), "cycle", ("engineer", "remediation"),
                                         ("qa-engineer", "initial"), ("qa-engineer", "initial")],
                                        same_time={4}), [])

    def test_ux_design_then_first_ux_review_is_not_a_purpose_conflict(self):
        self.assertEqual(self.conflicts([("ux-designer", "initial"), ("engineer", "initial"),
                                         ("ux-designer", "initial")]), [])

    def test_reviewer_redispatched_after_an_interrupted_return_is_not_a_purpose_conflict(self):
        # The same sequence without the interruption is flagged (see the first purpose-conflict test).
        self.assertEqual(self.conflicts([("engineer", "initial"), ("code-reviewer", "initial"), "cycle",
                                         ("engineer", "remediation"), ("code-reviewer", "initial")],
                                        interrupted={1}), [])

    def test_engineer_initial_parts_are_conflicts_only_after_rework_since_the_last_part(self):
        self.assertEqual(self.conflicts([("engineer", "initial"), ("engineer", "initial"), ("engineer", "initial"),
                                         ("code-reviewer", "verification"), ("engineer", "initial")]), [])
        self.assertEqual(self.conflicts([("engineer", "initial"), "cycle", ("engineer", "remediation"),
                                         ("engineer", "initial")]), [])
        found = self.conflicts([("engineer", "initial"), ("code-reviewer", "verification"), "cycle",
                                ("engineer", "initial")])
        self.assertEqual(len(found), 1)
        self.assertIn("engineer dispatch recorded `initial` after the regression cycle at 2026-12-18T10:02:00.000Z",
                      found[0])

    def test_unknown_interruption_values_are_reported_as_unknown(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            {"ts": "2026-12-18T10:10:00.000Z", "type": "return", "role": "engineer", "interrupted": True},
            {"ts": "2026-12-18T10:10:00.000Z", "type": "dispatch", "role": "qa-engineer", "purpose": "verification"},
            {"ts": "2026-12-18T10:20:00.000Z", "type": "return", "role": "qa-engineer",
             "interrupted": {"reason": "<b>x</b>"}},
        ])
        text = self.report()
        self.assertIn("20m 00s elapsed in 2 interval(s) (unknown 2)", self.section(text, "A"))
        self.assertIn("elapsed with interruption: unknown;", self.section(text, "B"))
        self.assertNotIn("True", text)
        self.assertNotIn("<b>", text)

    def test_specialist_time_rows_disclose_excluded_interrupted_intervals(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            {"ts": "2026-12-18T10:10:00.000Z", "type": "return", "role": "engineer", "interrupted": "usage-limit"},
            {"ts": "2026-12-18T10:10:00.000Z", "type": "dispatch", "role": "qa-engineer", "purpose": "verification"},
            {"ts": "2026-12-18T10:20:00.000Z", "type": "return", "role": "qa-engineer"},
        ])
        summary = self.section(self.report(), "A")
        self.assertIn("| Time with any specialist active (excludes 1 interrupted interval(s)) | 10m 00s |", summary)
        self.assertIn("| Time with two or more specialists active (excludes 1 interrupted interval(s)) | 0.0s |", summary)

    def test_summary_whole_suite_runs_are_unknown_when_every_check_scope_is_unknown(self):
        self.write_events([
            {"ts": "2026-12-18T10:00:00.000Z", "type": "dispatch", "role": "engineer", "purpose": "initial"},
            self.check("2026-12-18T10:01:00.000Z", "aaaa", command="some-tool --flag", check_class="full-suite"),
            self.check("2026-12-18T10:05:00.000Z", "bbbb", command="sh -c [inline code]", check_class="integration"),
            {"ts": "2026-12-18T10:20:00.000Z", "type": "return", "role": "engineer", "outcome": "done"},
        ])
        result = self.tool("summary")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(SummaryTests.row(result.stdout, "Whole-suite test runs (derived)"),
                         "| Whole-suite test runs (derived) | 0 | 1 | unknown | unknown | unknown |")
        self.assertEqual(SummaryTests.row(result.stdout, "Full-suite runs (declared class)"),
                         "| Full-suite runs (declared class) | 1 | 0 | 1.0 | 1 | 1 |")
        self.assertIn("E2E runs are heuristic", result.stdout)

    def test_e2e_runs_count_only_test_runs(self):
        def e2e(command, check_class):
            return events_module._is_e2e_run({"command": command, "class": check_class})
        self.assertFalse(e2e("npx tsc -p tsconfig.e2e.json", "typecheck"))
        self.assertFalse(e2e("npx tsc -p tsconfig.e2e.json", "e2e"))
        self.assertFalse(e2e("npx eslint e2e", "lint"))
        self.assertTrue(e2e("npx playwright test", "other"))
        self.assertTrue(e2e("node scripts/run-e2e.mjs", "other"))
        self.assertTrue(e2e("some-runner", "e2e"))


class DistributionTests(unittest.TestCase):
    def test_packaged_script_matches_the_root_script(self):
        self.assertEqual((PACKAGED / "scripts/factory_events.py").read_bytes().replace(b"\r\n", b"\n"),
                         SCRIPT.read_bytes().replace(b"\r\n", b"\n"))

    def test_script_uses_only_the_standard_library(self):
        imports = re.findall(r"(?m)^(?:from|import) ([\w.]+)", SCRIPT.read_text(encoding="utf-8"))
        allowed = set(sys.stdlib_module_names)
        self.assertEqual([name for name in imports if name.split(".")[0] not in allowed], [])

    def test_script_is_registered_for_install_refresh_readiness_and_packaging(self):
        sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))
        try:
            import check_factory_readiness as readiness
        finally:
            sys.path.pop(0)
        sys.path.insert(0, str(REPOSITORY_ROOT / "src"))
        try:
            from specfactory import bundle
        finally:
            sys.path.pop(0)
        relative = "scripts/factory_events.py"
        self.assertIn(relative, readiness.COMMON_MANAGED_FILES)
        self.assertIn(relative, readiness.ADDED_AFTER_V0_3_0)
        self.assertIn(relative, bundle.BUNDLED_ASSETS)
        pyproject = (REPOSITORY_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertEqual(pyproject.count('"src/specfactory/assets/scripts/factory_events.py"'), 2)
        # An older manifest without the script still identifies its provider.
        files = dict.fromkeys(
            set(readiness.COMMON_MANAGED_FILES) - {relative} | set(readiness.CLAUDE_FILES), "sha256:" + "0" * 64)
        self.assertEqual(readiness._manifest_providers(files), (("claude",), None))


class HookDistributionTests(unittest.TestCase):
    HOOK = ".github/hooks/factory-analytics.json"
    EVENTS = ("sessionStart", "sessionEnd", "subagentStart", "subagentStop")

    def test_packaged_hook_file_matches_the_root_copy(self):
        self.assertEqual((PACKAGED / self.HOOK).read_bytes().replace(b"\r\n", b"\n"),
                         (REPOSITORY_ROOT / self.HOOK).read_bytes().replace(b"\r\n", b"\n"))

    def test_copilot_hook_file_runs_the_fail_open_handler_on_lifecycle_events_only(self):
        document = json.loads((PACKAGED / self.HOOK).read_text(encoding="utf-8"))
        self.assertEqual(document["version"], 1)
        self.assertEqual(sorted(document["hooks"]), sorted(self.EVENTS))
        for event, entries in document["hooks"].items():
            with self.subTest(event=event):
                (entry,) = entries
                command = f"python scripts/factory_events.py hook copilot {event}"
                self.assertEqual(entry["type"], "command")
                self.assertEqual(entry["bash"], f"{command} || true")
                # try/catch: exits 0 even under $ErrorActionPreference='Stop' when python is missing
                self.assertEqual(entry["powershell"], f"try {{ {command} }} catch {{}}; exit 0")
                self.assertLessEqual(entry["timeoutSec"], 10)

    def test_hook_file_is_registered_for_copilot_only_and_no_claude_settings_are_shipped(self):
        sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))
        try:
            import check_factory_readiness as readiness
        finally:
            sys.path.pop(0)
        sys.path.insert(0, str(REPOSITORY_ROOT / "src"))
        try:
            from specfactory import bundle
        finally:
            sys.path.pop(0)
        self.assertIn(self.HOOK, readiness.COPILOT_FILES)
        self.assertNotIn(self.HOOK, readiness.CLAUDE_FILES)
        self.assertIn(self.HOOK, readiness.ADDED_AFTER_V0_3_0)
        self.assertIn(self.HOOK, bundle.BUNDLED_ASSETS)
        pyproject = (REPOSITORY_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertEqual(pyproject.count(f'"src/specfactory/assets/{self.HOOK}"'), 2)
        for name in (*bundle.BUNDLED_ASSETS, *readiness.MANAGED_FILES):
            self.assertNotRegex(name, r"^\.claude/settings")
        self.assertEqual(list((PACKAGED / ".claude").glob("settings*.json")), [])
        # An older Copilot manifest without the hook file still identifies its provider.
        files = dict.fromkeys(set(readiness.COMMON_MANAGED_FILES) | set(readiness.COPILOT_FILES) - {self.HOOK},
                              "sha256:" + "0" * 64)
        self.assertEqual(readiness._manifest_providers(files), (("copilot",), None))

    def test_readme_documents_the_claude_opt_in_snippet_trust_and_deduplication(self):
        text = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
        snippet = re.search(r"#### Native Hook Timing \(Optional\).*?```json\n(.*?)```", text, re.S)
        self.assertIsNotNone(snippet)
        hooks = json.loads(snippet.group(1))["hooks"]
        self.assertEqual(sorted(hooks), ["SessionEnd", "SessionStart", "SubagentStart", "SubagentStop"])
        for event, (group,) in hooks.items():
            (entry,) = group["hooks"]
            self.assertEqual(entry["command"], f"python scripts/factory_events.py hook claude {event}")
            self.assertIs(entry["async"], True)
        prose = " ".join(text.split())
        for phrase in ("`.claude/settings.local.json`", "the Factory does not ship or write Claude settings",
                       "only in a trusted folder", "`--trust-folder`", "counted once",
                       "Copilot also runs hooks from `.claude/settings.json` and `.claude/settings.local.json`",
                       "Measured overhead per hook call", "are not counted in specialist time",
                       "`try { … } catch {}; exit 0`", "`SubagentStop` was not blocked",
                       "a resumed session is a new start", "A resumed subagent that reuses its agent id is counted once"):
            self.assertIn(phrase, prose)


def words(path):
    return " ".join(path.read_text(encoding="utf-8").split())


class ProfileTests(unittest.TestCase):
    LEADS = (".claude/agents/factory-lead.md", ".github/agents/factory-lead.agent.md")
    CHECKERS = (".claude/agents/engineer.md", ".claude/agents/qa-engineer.md",
                ".github/agents/engineer.agent.md", ".github/agents/qa-engineer.agent.md")
    REASON_SENTENCE = ("For an expensive whole-application run during story work, add `--reason` with a few words "
                       "saying why; the reason is metadata for the execution report, never an approval request.")

    def copies(self, relative):
        return (REPOSITORY_ROOT / relative, PACKAGED / relative)

    def test_lead_profiles_record_events_and_present_the_report(self):
        for relative in self.LEADS:
            provider = "claude" if relative.startswith(".claude") else "copilot"
            for path in self.copies(relative):
                text = words(path)
                for phrase in (
                    f"record story-start --story <feature>/us-NNN --provider {provider}",
                    "record session-resume", "record dispatch --role <role> --purpose",
                    "record return --role <role> --outcome", "record cycle --reason <reason>",
                    "add `--interrupted usage-limit|session-end` when the interval included a usage limit or "
                    "session end",
                    "delegation-failure", "`unknown` (the default)", "Record `checkpoint`", "`owner-resume`",
                    "without waiting to be asked", "python scripts/factory_events.py report",
                    "link `execution-report.md` from the story `summary.md`",
                    "Recording and reporting never gate delivery", "disclose the failure at the checkpoint",
                    "report execution analytics as unavailable and recommend `specfactory refresh`",
                    "Never reconstruct or estimate timings",
                    "record story-end` when the owner accepts the story or it is abandoned",
                    "using the role names factory-lead, architect, engineer, frontend-engineer, backend-engineer, "
                    "qa-engineer, code-reviewer, or ux-designer",
                    "Use `initial` for a role's first assignment of a piece of work (including a new part or a first "
                    "review), `verification` for a re-check or re-review after changes, and `remediation` for "
                    "corrections.",
                ):
                    with self.subTest(path=str(path), phrase=phrase):
                        self.assertIn(phrase, text)

    def test_claude_lead_has_story_record_parity(self):
        for path in self.copies(".claude/agents/factory-lead.md"):
            text = words(path)
            for phrase in (
                "`stories/us-NNN/quickstart.md`", "QA evidence in `qa.md`", "Code Review in `review.md`",
                "story checkpoint in `summary.md`", "introduced regression", "story-blocking existing defect",
                "uncertain-origin finding", "three cycles per failure category",
            ):
                with self.subTest(path=str(path), phrase=phrase):
                    self.assertIn(phrase, text)

    def test_engineer_and_qa_run_checks_through_the_runner_without_changing_required_checks(self):
        for relative in self.CHECKERS:
            for path in self.copies(relative):
                with self.subTest(path=str(path)):
                    text = words(path)
                    role = "qa-engineer" if "qa-engineer" in relative else "engineer"
                    self.assertIn(f"python scripts/factory_events.py run --class <class> --role {role} --` where practical",
                                  text)
                    self.assertIn("does not change which checks are required", text)
                    # Feature 027 US-002: one sentence, directly after the runner sentence
                    self.assertEqual(text.count(self.REASON_SENTENCE), 1)
                    self.assertIn("does not change which checks are required. " + self.REASON_SENTENCE
                                  + " If the script is absent, run checks directly.", text)
                    self.assertEqual(text.count("--reason"), 1)
                    if role == "qa-engineer":
                        self.assertIn("runner's analytics append is the sanctioned exception to the no-write rule",
                                      text)

    def test_run_reason_is_metadata_and_sets_no_threshold_gate_or_cap(self):
        sentence = self.REASON_SENTENCE.lower()
        self.assertNotRegex(sentence, r"\d")  # no numeric threshold
        for word in ("must", "approval required", "before running", "full suite", "full-suite", "once", "at most",
                     "only when"):
            self.assertNotIn(word, sentence)
        for relative in (".claude/agents/factory-lead.md", ".github/agents/factory-lead.agent.md",
                         ".claude/agents/code-reviewer.md", ".github/agents/code-reviewer.agent.md"):
            for path in self.copies(relative):
                with self.subTest(path=str(path)):
                    self.assertNotIn(self.REASON_SENTENCE, words(path))

    def test_readme_documents_the_optional_run_reason_and_the_new_report_measures(self):
        prose = words(REPOSITORY_ROOT / "README.md")
        for phrase in ('add `--reason "<a few words>"` before the `--` to record why it was made',
                       "The reason is optional free text, shortened and redacted like the summaries; it is metadata "
                       "for the report, never an approval request, and it never changes the exit status.",
                       'each broad run with its reason or "no reason recorded"',
                       "so a fast run declared `full-suite` still counts as broad",
                       "E2E runs, focused runs, broad runs, full-application E2E runs, and recorded owner "
                       "interventions and waiting"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, prose)

    def test_code_reviewer_is_unchanged_by_analytics(self):
        for relative in (".claude/agents/code-reviewer.md", ".github/agents/code-reviewer.agent.md"):
            for path in self.copies(relative):
                with self.subTest(path=str(path)):
                    self.assertNotIn("factory_events", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
