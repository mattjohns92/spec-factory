"""Behavioural tests for scripts/factory_workflow.py: blocking decisions, completion evidence,
acceptance gates, existing-work protection and the hook decisions.

These run the real code against real temporary Git repositories. The hook tests prove what the hook
script decides for a given payload; they do not prove that a Copilot runtime loads or obeys it.
"""

import contextlib
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))

import factory_workflow as fw  # noqa: E402

FEATURE = "specs/001-odometer"
SPEC, PLAN = f"{FEATURE}/spec.md", f"{FEATURE}/plan.md"
PASSING = [sys.executable, "-c", "print('ok')"]
FAILING = [sys.executable, "-c", "import sys; sys.exit(1)"]


class WorkflowCommandExampleTests(unittest.TestCase):
    def test_source_and_bundled_profile_examples_match_workflow_parser(self):
        parser = fw.build_parser()
        for root in (REPOSITORY_ROOT, REPOSITORY_ROOT / "src/specfactory/assets"):
            for profile, expected in (
                ("factory-lead", ["run", "qa"]), ("engineer", ["run"]), ("qa-engineer", ["run"]),
            ):
                path = root / ".github/agents" / f"{profile}.agent.md"
                commands = re.findall(
                    r"`python scripts/factory_workflow\.py ((?:run|qa) [^`]+)`", path.read_text(encoding="utf-8")
                )
                with self.subTest(path=path):
                    self.assertEqual([command.split()[0] for command in commands], expected)
                    for command in commands:
                        arguments = parser.parse_args(shlex.split(command))
                        if arguments.command == "run":
                            self.assertTrue(arguments.check.strip())
                            self.assertTrue(arguments.paths)
                            self.assertEqual(arguments.argv, ["--", "python", "-m", "unittest", "tests.test_app"])
                        else:
                            self.assertTrue(arguments.inspected)
                            self.assertTrue(arguments.run)


class WorkflowCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(os.path.realpath(temporary.name)) / "project"
        patcher = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in fw.GIT_VARIABLES:
            os.environ.pop(name, None)
        self.root.mkdir()
        self.git(self.root, "init", "-q")
        self.write("src/app.py", "version = 1\n")
        self.write("src/wip.py", "committed\n")
        self.write(SPEC, "# spec\n")
        self.write(PLAN, "# plan\n")
        self.write(f"{FEATURE}/tasks.md", "- [ ] T001 implement odometer\n- [ ] T002 add tests\n")
        self.commit_all()

    # helpers -----------------------------------------------------------------------------------
    def git(self, repo, *arguments):
        return subprocess.run(["git", "-C", str(repo), *arguments], capture_output=True, text=True, check=True)

    def commit_all(self, repo=None):
        repo = repo or self.root
        self.git(repo, "add", "-A")
        self.git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "c")

    def write(self, relative, text, base=None):
        path = (base or self.root) / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def call(self, *argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(err):
            code = fw.main(["--root", str(self.root), *argv], stdin=io.StringIO(stdin), stdout=out)
        return code, out.getvalue() + err.getvalue()

    def baseline(self):
        code, text = self.call("baseline", "--feature", FEATURE)
        self.assertEqual(code, 0, text)
        return text

    def hook(self, event, payload=None, role=None):
        extra = ["--role", role] if role else []
        code, text = self.call("hook", event, *extra, stdin=json.dumps(payload or {}))
        self.assertEqual(code, 0, text)
        return json.loads(text) if text.strip() else None

    def pretool(self, tool, tool_input, role=None):
        result = self.hook("pretool", {"tool_name": tool, "tool_input": tool_input}, role)
        return "deny" if result else "allow", result

    def denied(self, tool, tool_input, role=None, containing=""):
        decision, result = self.pretool(tool, tool_input, role)
        self.assertEqual(decision, "deny", f"{tool} {tool_input} should be denied")
        self.assertIn(containing, result["hookSpecificOutput"]["permissionDecisionReason"])
        return result

    def allowed(self, tool, tool_input, role=None):
        decision, _ = self.pretool(tool, tool_input, role)
        self.assertEqual(decision, "allow", f"{tool} {tool_input} should be allowed")

    def prompt(self, text):
        return self.hook("userprompt", {"prompt": text, "session_id": "s1"})

    def subagent(self, kind, agent_type, agent_id):
        self.hook(f"subagent-{kind}", {"agent_type": agent_type, "agent_id": agent_id})

    def path(self, relative):
        return str(self.root / relative)

    def edit(self, relative, text):
        self.write(relative, text)

    def run_check(self, label, *tasks, command=PASSING, paths=("src/app.py",), check=None):
        args = ["run", "--label", label, "--check", check or label, "--paths", *paths]
        for task in tasks:
            args += ["--task", task]
        return self.call(*args, "--", *command)

    def finish_specialist(self, role_name, agent_id, work=None):
        self.subagent("start", role_name, agent_id)
        if work:
            work()
        self.subagent("stop", role_name, agent_id)

    def delegate(self, role, *tasks):
        return self.call("delegate", "--role", role, *(["--tasks", *tasks] if tasks else []))


class BlockingDecisionTests(WorkflowCase):
    def block_on_model(self):
        """Create the same blocker the helper opens when no runtime model ID is configured."""
        fw.open_decision(self.root, "model-unresolved-engineer", "No runtime model ID for engineer", ["fix", "authorize direct"])

    def test_unresolved_model_blocks_writes_terminal_and_delegation(self):
        self.baseline()
        self.block_on_model()
        for tool, tool_input in (
            ("replace_string_in_file", {"filePath": self.path("src/app.py"), "oldString": "1", "newString": "2"}),
            ("create_file", {"filePath": self.path("src/new.py"), "content": "x"}),
            ("run_in_terminal", {"command": "python -m pytest"}),
            ("runSubagent", {"agentName": "Engineer", "prompt": "implement"}),
            ("task", {"agent_type": "Engineer", "model": "claude-sonnet-5.5"}),
            ("Agent", {"agent_type": "Engineer", "model": "claude-sonnet-5.5"}),
        ):
            with self.subTest(tool=tool):
                self.denied(tool, tool_input, containing="model-unresolved-engineer")

    def test_a_reopened_decision_can_be_resolved_even_if_an_older_entry_has_the_same_id(self):
        self.baseline()
        self.block_on_model()
        data = fw.Runtime(self.root).decisions()
        data[0].update(status="resolved", choice="direct")
        fw.Runtime(self.root).save_decisions(data)
        self.block_on_model()
        self.assertEqual(len(fw.Runtime(self.root).open_decisions()), 1)
        code, text = self.call("decision", "resolve", "--id", "model-unresolved-engineer",
                               "--choice", "x", "--quote", "never said")
        self.assertIn("refused", text)  # reaches quote verification instead of 'no open decision'

    def test_lead_cannot_proceed_by_choosing_direct_implementation_itself(self):
        self.baseline()
        self.block_on_model()
        self.denied("create_file", {"filePath": self.path("src/new.py")}, role="lead", containing="unresolved")
        # The block also stops the Lead's own exception from being usable without an owner reply.
        code, text = self.call("decision", "resolve", "--id", "model-unresolved-engineer",
                               "--choice", "direct", "--quote", "go ahead and build")
        self.assertEqual(code, 1, text)
        self.denied("create_file", {"filePath": self.path("src/new.py")}, containing="unresolved")

    def test_no_owner_response_keeps_the_workflow_blocked_and_validate_reports_it(self):
        self.baseline()
        self.block_on_model()
        code, text = self.call("validate")
        self.assertEqual(code, fw.EXIT[fw.BLOCKED], text)
        self.assertIn("BLOCKED", text)
        self.assertIn("model-unresolved-engineer", text)

    def test_earlier_general_approval_cannot_answer_a_later_decision(self):
        self.baseline()
        self.prompt("I approve the specification, plan and tasks. Proceed with everything.")
        self.block_on_model()
        code, text = self.call("decision", "resolve", "--id", "model-unresolved-engineer",
                               "--choice", "direct", "--quote", "Proceed with everything")
        self.assertEqual(code, 1, text)
        self.assertEqual(len(fw.Runtime(self.root).open_decisions()), 1)

    def configure_model(self, model="claude-sonnet-5.5"):
        import specialist_models
        self.assertEqual(specialist_models.main(
            ["--config", str(self.root / ".factory" / "model-preferences.json"), "set-shared", model]), 0)

    def test_only_a_later_owner_prompt_containing_the_quote_resolves_it(self):
        self.baseline()
        self.block_on_model()
        self.prompt("What are my options again?")
        code, _ = self.call("decision", "resolve", "--id", "model-unresolved-engineer", "--choice", "fix", "--quote", "Please use claude-sonnet-5.5")
        self.assertEqual(code, 1, "a later prompt that does not contain the quote must not resolve it")
        self.configure_model()
        self.prompt("Please use claude-sonnet-5.5 for every specialist")
        code, text = self.call("decision", "resolve", "--id", "model-unresolved-engineer", "--choice", "fix", "--quote", "Please use claude-sonnet-5.5")
        self.assertEqual(code, 0, text)
        self.assertEqual(fw.Runtime(self.root).open_decisions(), [])
        self.allowed("create_file", {"filePath": self.path("src/new.py")})
        self.allowed("runSubagent", {"agentName": "Engineer"})

    def test_resolution_without_a_prompt_log_must_be_declared_asserted(self):
        self.baseline()
        self.block_on_model()
        fw.open_decision(self.root, "scope-change", "May I touch billing?")
        code, text = self.call("decision", "resolve", "--id", "scope-change", "--choice", "x", "--quote", "anything at all")
        self.assertEqual(code, 1, text)
        self.assertIn("--asserted", text + "")
        code, text = self.call("decision", "resolve", "--id", "scope-change", "--choice", "x", "--quote", "anything at all", "--asserted")
        self.assertEqual(code, 0, text)
        self.assertIn("asserted", text)
        self.assertTrue(next(d for d in fw.Runtime(self.root).decisions() if d["id"] == "scope-change")["asserted"])

    def test_a_quote_must_come_from_the_latest_owner_message_and_have_real_content(self):
        self.baseline()
        fw.open_decision(self.root, "scope-change", "May I touch billing?")
        self.prompt("Yes, you may touch the billing module")
        self.prompt("Unrelated: what is the weather like?")
        code, text = self.call("decision", "resolve", "--id", "scope-change", "--choice", "yes", "--quote", "you may touch the billing module")
        self.assertEqual(code, 1, text)
        self.assertIn("older owner message", text)
        self.prompt("Yes, you may touch the billing module")
        code, text = self.call("decision", "resolve", "--id", "scope-change", "--choice", "yes", "--quote", "Yes")
        self.assertEqual(code, 1, text)
        self.assertIn("at least three words", text)
        code, text = self.call("decision", "resolve", "--id", "scope-change", "--choice", "yes", "--quote", "you may touch the billing module")
        self.assertEqual(code, 0, text)

    def test_a_model_decision_needs_a_configured_model_that_the_owner_actually_named(self):
        self.baseline()
        self.block_on_model()
        self.prompt("Sure, any model is fine with me, just carry on please")
        code, text = self.call("decision", "resolve", "--id", "model-unresolved-engineer", "--choice", "fix", "--quote", "any model is fine with me")
        self.assertEqual(code, 1, text)
        self.assertIn("still not configured", text)
        self.configure_model("runtime-model-x")
        code, text = self.call("decision", "resolve", "--id", "model-unresolved-engineer", "--choice", "fix", "--quote", "any model is fine with me")
        self.assertEqual(code, 1, text)
        self.assertIn("does not name the configured model identifier 'runtime-model-x'", text)
        self.prompt("Use runtime-model-x for the engineer please")
        code, text = self.call("decision", "resolve", "--id", "model-unresolved-engineer", "--choice", "fix", "--quote", "Use runtime-model-x for the engineer")
        self.assertEqual(code, 0, text)

    def test_choosing_direct_implementation_is_recorded_but_does_not_by_itself_grant_it(self):
        self.baseline()
        self.block_on_model()
        self.prompt("I authorize direct implementation by Factory Lead instead")
        code, text = self.call("decision", "resolve", "--id", "model-unresolved-engineer", "--choice", "direct", "--quote", "authorize direct implementation by Factory Lead")
        self.assertEqual(code, 0, text)
        self.denied("replace_string_in_file", {"filePath": self.path("src/app.py")}, role="lead", containing="Delegate to Engineer")

    def test_user_prompt_hook_reinjects_open_decisions_every_turn(self):
        self.block_on_model()
        result = self.prompt("ok")
        context = result["hookSpecificOutput"]["additionalContext"]
        self.assertIn("model-unresolved-engineer", context)
        self.assertIn("Do not continue", context)

    def test_helper_opens_the_blocker_itself_when_no_model_is_configured(self):
        installed = self.root
        (installed / "scripts").mkdir(exist_ok=True)
        for name in ("specialist_models.py", "factory_workflow.py"):
            shutil.copy(REPOSITORY_ROOT / "scripts" / name, installed / "scripts" / name)
        result = subprocess.run(
            [sys.executable, str(installed / "scripts" / "specialist_models.py"), "resolve", "engineer"],
            capture_output=True, text=True, cwd=installed,
        )
        self.assertEqual(result.returncode, 3)
        self.assertIn("blocking owner decision", result.stderr)
        self.assertEqual([d["id"] for d in fw.Runtime(installed).open_decisions()], ["model-unresolved-engineer"])
        # Fixing the configuration does not by itself clear the owner decision.
        subprocess.run([sys.executable, str(installed / "scripts" / "specialist_models.py"), "set-shared", "claude-sonnet-5.5"],
                       capture_output=True, text=True, cwd=installed, check=True)
        self.assertEqual(len(fw.Runtime(installed).open_decisions()), 1)

    def test_decision_open_command_blocks_and_tells_the_agent_to_stop(self):
        code, text = self.call("decision", "open", "--id", "scope-change", "--question", "May I touch billing?", "--option", "yes", "--option", "no")
        self.assertEqual(code, 0, text)
        self.assertIn("Stop and ask the owner", text)
        self.denied("create_file", {"filePath": self.path("src/new.py")}, containing="scope-change")


class LeadSubstitutionTests(WorkflowCase):
    def test_lead_cannot_edit_implementation_without_an_owner_exception(self):
        self.baseline()
        self.denied("replace_string_in_file", {"filePath": self.path("src/app.py")}, role="lead", containing="Delegate to Engineer")
        self.allowed("replace_string_in_file", {"filePath": self.path(f"{FEATURE}/tasks.md"), "newString": "- [ ] T001"}, role="lead")
        self.allowed("replace_string_in_file", {"filePath": self.path("src/app.py")}, role=None)

    def test_lead_edits_are_denied_even_before_a_baseline_exists(self):
        self.denied("create_file", {"filePath": self.path("src/app.py")}, role="lead", containing="Engineer")

    def test_fabricated_owner_quote_cannot_create_a_lead_implementation_exception(self):
        self.baseline()
        self.prompt("Looks good, thanks")
        code, text = self.call("exception", "--kind", "lead-implementation", "--reason", "x", "--quote", "directly implement it yourself")
        self.assertEqual(code, 1, text)
        self.denied("replace_string_in_file", {"filePath": self.path("src/app.py")}, role="lead", containing="Delegate")

    def test_real_owner_authorization_enables_direct_implementation(self):
        self.baseline()
        quote = f"authorize lead-implementation writes for src/app.py in {FEATURE}"
        self.prompt(quote)
        code, text = self.call("exception", "--kind", "lead-implementation", "--reason", "owner chose option two",
                               "--scope", "src/app.py", "--quote", quote)
        self.assertEqual(code, 0, text)
        self.allowed("replace_string_in_file", {"filePath": self.path("src/app.py")}, role="lead")

    def test_scoped_lead_exception_cannot_authorize_another_implementation_file(self):
        self.baseline()
        self.write("src/approved.py", "approved = True\n")
        self.write("src/unapproved.py", "approved = False\n")
        self.denied("run_in_terminal", {"command": "Set-Content src/approved.py x"},
                    role="lead", containing="explicit scope")
        quote = f"authorize lead-implementation writes for src/approved.py in {FEATURE}"
        self.prompt(quote)
        code, text = self.call(
            "exception", "--kind", "lead-implementation", "--scope", "src/approved.py",
            "--reason", "one-file correction", "--quote", quote,
        )
        self.assertEqual(code, 0, text)
        self.allowed("replace_string_in_file", {"filePath": self.path("src/approved.py")}, role="lead")
        self.denied("replace_string_in_file", {"filePath": self.path("src/unapproved.py")},
                    role="lead", containing="explicit scope")
        for command in ("Set-Content src/approved.py x", "echo x > src/approved.py"):
            with self.subTest(command=command):
                self.allowed("run_in_terminal", {"command": command}, role="lead")
        for command in ("Set-Content src/unapproved.py x", "echo x > src/unapproved.py"):
            with self.subTest(command=command):
                self.denied("run_in_terminal", {"command": command}, role="lead", containing="explicit scope")
        self.denied("run_in_terminal", {
            "command": "Set-Content src/approved.py x", "cwd": str(self.root / "src"),
        }, role="lead", containing="working directory")
        self.allowed("move_file", {"source": "src/approved.py", "destination": "specs/archive.py"}, role="lead")
        self.denied("move_file", {"source": "src/unapproved.py", "destination": "specs/archive.py"},
                    role="lead", containing="explicit scope")

    def test_directory_scope_uses_path_boundaries_and_every_target_must_be_authorized(self):
        self.baseline()
        self.write("src/approved/nested.py", "approved = True\n")
        self.write("src/approved-other/unapproved.py", "approved = False\n")
        quote = f"authorize lead-implementation writes for dir:src/approved in {FEATURE}"
        self.prompt(quote)
        code, text = self.call(
            "exception", "--kind", "lead-implementation", "--scope", "dir:src/approved",
            "--reason", "one directory correction", "--quote", quote,
        )
        self.assertEqual(code, 0, text)
        self.allowed("replace_string_in_file", {"filePath": self.path("src/approved/nested.py")}, role="lead")
        self.denied("replace_string_in_file", {"filePath": self.path("src/approved-other/unapproved.py")},
                    role="lead", containing="explicit scope")
        self.denied("replace_string_in_file", {
            "filePath": self.path("src/approved/nested.py"),
            "target": self.path("src/approved-other/unapproved.py"),
        }, role="lead", containing="explicit scope")

    def test_missing_malformed_or_ambiguous_lead_scopes_do_not_authorize(self):
        self.baseline()
        for scope in (None, "dir:../src", "dir:src/missing", "file:src"):
            with self.subTest(scope=scope):
                quote = f"authorize lead-implementation writes for {scope or ''} in {FEATURE}"
                self.prompt(quote)
                args = ["exception", "--kind", "lead-implementation", "--reason", "test scope", "--quote", quote]
                if scope is not None:
                    args += ["--scope", scope]
                code, text = self.call(*args)
                self.assertEqual(code, 1, text)
                self.assertIn("needs a valid scope", text)
                self.assertEqual(fw.load_record(self.root)["exceptions"], [])
                self.denied("replace_string_in_file", {"filePath": self.path("src/app.py")},
                            role="lead", containing="explicit scope")

    def test_asserted_lead_exception_is_not_recorded_owner_authorization(self):
        self.baseline()
        code, text = self.call(
            "exception", "--kind", "lead-implementation", "--scope", "src/app.py",
            "--reason", "unverified authorization", "--quote", "unobserved owner approval", "--asserted",
        )
        self.assertEqual(code, 0, text)
        self.denied("replace_string_in_file", {"filePath": self.path("src/app.py")},
                    role="lead", containing="explicit scope")

    def test_owner_write_approval_cannot_be_reused_for_another_target_or_exception_kind(self):
        self.edit("src/wip.py", "uncommitted work\n")
        self.baseline()
        quote = f"authorize lead-implementation writes for src/approved.py in {FEATURE}"
        self.prompt(quote)
        for kind, path in (("lead-implementation", "src/unapproved.py"), ("baseline-path", "src/wip.py")):
            with self.subTest(kind=kind, path=path):
                code, text = self.call("exception", "--kind", kind, "--scope", path,
                                       "--reason", "unrelated scope", "--quote", quote)
                self.assertEqual(code, 1, text)
                self.assertIn("exact owner prompt", text)
        self.denied("replace_string_in_file", {"filePath": "src/wip.py"}, containing="uncommitted work")
        self.denied("replace_string_in_file", {"filePath": "src/unapproved.py"}, role="lead", containing="explicit scope")

    def test_approval_substring_in_a_contradictory_prompt_does_not_authorize_write(self):
        self.baseline()
        quote = f"authorize lead-implementation writes for src/app.py in {FEATURE}"
        self.prompt(f"Do not {quote}")
        code, text = self.call("exception", "--kind", "lead-implementation", "--scope", "src/app.py",
                               "--reason", "contradictory quote", "--quote", quote)
        self.assertEqual(code, 1, text)
        self.denied("replace_string_in_file", {"filePath": "src/app.py"}, role="lead", containing="explicit scope")

    def test_implementation_without_delegation_cannot_complete_a_task(self):
        self.baseline()
        self.edit("src/app.py", "version = 2\n")
        self.run_check("tests", "T001")
        code, text = self.call("task", "--task", "T001", "--paths", "src/app.py")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("without a recorded specialist delegation", text)


class TaskCompletionTests(WorkflowCase):
    def engineer_edits(self, agent="eng-1", relative="src/app.py", text="version = 2\n"):
        self.finish_specialist("Engineer", agent, lambda: self.edit(relative, text))
        code, out = self.delegate("engineer", "T001")
        self.assertEqual(code, 0, out)

    def test_a_task_cannot_complete_while_its_specialist_is_still_running(self):
        self.baseline()
        self.subagent("start", "Engineer", "eng-1")
        self.edit("src/app.py", "version = 2\n")
        code, text = self.delegate("engineer", "T001")
        self.assertEqual(code, 1, text)
        self.assertIn("running", text)
        self.run_check("tests", "T001")
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("has not finished", text)
        self.assertNotIn("T001", fw.load_record(self.root)["tasks"])
        self.subagent("stop", "Engineer", "eng-1")
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")
        self.assertEqual(code, 0, text)

    def test_completed_work_without_verification_is_incomplete(self):
        self.baseline()
        self.engineer_edits()
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("no verification run recorded", text)
        self.assertIn("completion NOT recorded", text)

    def test_verification_records_require_check_intent_and_affected_paths(self):
        self.baseline()
        code, text = self.call("run", "--label", "missing-scope", "--", *PASSING)
        self.assertEqual(code, 2, text)
        code, text = self.call("run", "--label", "escaping-scope", "--check", "scope test",
                               "--paths", "../outside.py", "--", *PASSING)
        self.assertEqual(code, 2, text)
        code, text = self.run_check("focused-check", "T001", paths=("src/app.py", "tests/test_app.py"),
                                    check="unit tests for the changed implementation")
        self.assertEqual(code, 0, text)
        run = fw.load_record(self.root)["runs"][-1]
        self.assertEqual(run["check"], "unit tests for the changed implementation")
        self.assertEqual(run["paths"], ["src/app.py", "tests/test_app.py"])

    def test_legacy_successful_run_without_check_scope_cannot_complete_a_task(self):
        self.baseline()
        self.engineer_edits()
        self.run_check("legacy-run", "T001")
        record = fw.load_record(self.root)
        record["runs"][-1].pop("check")
        record["runs"][-1].pop("paths")
        fw.save_record(self.root, record)
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("does not identify its intended check and affected paths", text)

    def test_failed_verification_blocks_and_a_later_pass_unblocks(self):
        self.baseline()
        self.engineer_edits()
        code, _ = self.run_check("tests", "T001", command=FAILING)
        self.assertEqual(code, 1)
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")
        self.assertEqual(code, fw.EXIT[fw.BLOCKED], text)
        self.run_check("tests", "T001")
        self.assertEqual(self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")[0], 0)

    def test_verification_that_predates_later_changes_is_stale(self):
        self.baseline()
        self.engineer_edits()
        self.run_check("tests", "T001")
        self.edit("src/app.py", "version = 3\n")
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("predates later changes", text)

    def test_a_claimed_change_that_does_not_exist_is_not_evidence(self):
        self.baseline()
        self.finish_specialist("Engineer", "eng-1")
        self.delegate("engineer", "T001")
        self.run_check("tests", "T001")
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/never_written.py")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("no change to src/never_written.py", text)

    def test_a_baseline_test_task_that_never_ran_stays_incomplete(self):
        self.baseline()
        code, text = self.call("task", "--task", "T002", "--no-change", "run the baseline test suite")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("no verification run recorded", text)
        self.run_check("baseline", "T002")
        self.assertEqual(self.call("task", "--task", "T002", "--no-change", "run the baseline test suite")[0], 0)

    def test_a_task_needs_deliverable_evidence_or_a_stated_reason(self):
        self.baseline()
        self.run_check("tests", "T002")
        code, text = self.call("task", "--task", "T002")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("no deliverable evidence", text)

    def test_verification_can_only_be_waived_by_a_real_owner_exception(self):
        self.baseline()
        self.engineer_edits()
        quote = f"waive verification for T001 in {FEATURE}"
        self.prompt(quote)
        code, _ = self.call("exception", "--kind", "verification", "--scope", "T001", "--reason", "owner waived", "--quote", quote)
        self.assertEqual(code, 0)
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py", "--exception", "EX1")
        self.assertEqual(code, 0, text)
        self.assertIn("waived, not verified", text)
        self.assertIn("owner prompt #", text)
        self.assertEqual(fw.load_record(self.root)["tasks"]["T001"]["verification"], "waived")
        code, text = self.call("task", "--task", "T002", "--delegation", "D1", "--paths", "src/app.py", "--exception", "EX1")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("EX1 rejected: scope", text)
        (self.root / ".factory/runtime/prompts.jsonl").unlink()
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py", "--exception", "EX1")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("EX1 rejected: recorded owner prompt is missing", text)
        self.edit(f"{FEATURE}/tasks.md", "- [X] T001 implement odometer\n- [ ] T002 add tests\n")
        code, text = self.call("validate", "--require-runtime-evidence")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("EX1 rejected: recorded owner prompt is missing", text)

    def test_asserted_verification_exception_cannot_complete_untested_task(self):
        self.baseline()
        self.engineer_edits()
        code, text = self.call("exception", "--kind", "verification", "--reason", "claimed waiver",
                               "--quote", "skip verification", "--asserted")
        self.assertEqual(code, 0, text)
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py", "--exception", "EX1")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("EX1 rejected: agent-asserted", text)
        self.assertIn("no verification run recorded", text)
        self.assertNotIn("T001", fw.load_record(self.root)["tasks"])

    def test_owner_prompt_for_another_decision_cannot_waive_verification(self):
        self.baseline()
        self.engineer_edits()
        quote = f"waive qa for {FEATURE}"
        self.prompt(quote)
        code, text = self.call("exception", "--kind", "verification", "--scope", "T001",
                               "--reason", "wrong decision", "--quote", quote)
        self.assertEqual(code, 0, text)
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py", "--exception", "EX1")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("EX1 rejected: owner prompt and quote must identify this decision exactly", text)

    def test_unknown_delegation_evidence_is_only_asserted_and_flagged(self):
        self.baseline()
        self.edit("src/app.py", "version = 2\n")
        code, text = self.delegate("engineer", "T001")
        self.assertEqual(code, 0, text)
        self.assertIn("asserted", text)
        self.assertTrue(fw.load_record(self.root)["delegations"][0]["asserted"])

    def test_completion_requires_engineer_delegation_for_the_same_task(self):
        self.baseline()
        self.finish_specialist("Engineer", "eng-1", lambda: self.edit("src/app.py", "version = 2\n"))
        self.delegate("engineer", "T002")
        self.run_check("tests", "T001", "T002")
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("D1 is not assigned to this task as Engineer", text)
        self.assertEqual(self.call("task", "--task", "T002", "--delegation", "D1", "--paths", "src/app.py")[0], 0)

    def test_explicit_agent_id_does_not_override_runtime_specialist_role(self):
        self.baseline()
        self.finish_specialist("QA Engineer", "qa-1")
        code, text = self.call("delegate", "--role", "engineer", "--tasks", "T001", "--agent-id", "qa-1")
        self.assertEqual(code, 0, text)
        self.assertTrue(fw.load_record(self.root)["delegations"][0]["asserted"])

    def test_marking_tasks_complete_in_tasks_md_is_denied_without_completion_records(self):
        self.baseline()
        tasks = self.path(f"{FEATURE}/tasks.md")
        # Marking all tasks at once (the observed failure) is denied and names every unproven task.
        bulk = {"filePath": tasks, "oldString": "...", "newString": "- [X] T001 implement odometer\n- [X] T002 add tests\n"}
        result = self.denied("replace_string_in_file", bulk, containing="T001, T002")
        self.assertIn("task", result["hookSpecificOutput"]["permissionDecisionReason"])
        multi = {"replacements": [{"filePath": tasks, "oldString": "a", "newString": "- [x] T001 implement odometer"}]}
        self.denied("multi_replace_string_in_file", multi, containing="T001")
        self.engineer_edits()
        self.run_check("tests", "T001")
        self.assertEqual(self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")[0], 0)
        self.allowed("multi_replace_string_in_file", multi)
        self.denied("replace_string_in_file", bulk, containing="T002")
        self.allowed("replace_string_in_file", {"filePath": tasks, "oldString": "a", "newString": "- [ ] T001 reopened"})

    def test_cli_style_edits_that_check_a_task_are_denied_even_for_partial_lines(self):
        self.baseline()
        tasks = self.path(f"{FEATURE}/tasks.md")
        self.denied("Bash", {"command": f"(Get-Content {FEATURE}/tasks.md) -replace '\\[ \\] T001','[X] T001' | Set-Content {FEATURE}/tasks.md"}, role="lead", containing="shell")
        self.allowed("Bash", {"command": f"Get-Content {FEATURE}/tasks.md"}, role="lead")
        for payload in (
            {"path": tasks, "old_str": "[ ] T001", "new_str": "[X] T001"},
            {"path": tasks, "old_str": "[ ] T001", "new_str": "[x]"},
            {"path": tasks, "old_str": "- [ ] [P] T002", "new_str": "- [X] [P] T002"},
        ):
            with self.subTest(payload=payload):
                self.denied("Edit", payload, role="lead", containing="Cannot mark")
        self.allowed("Edit", {"path": tasks, "old_str": "T001", "new_str": "T001 clarified"}, role="lead")

class AcceptanceTests(WorkflowCase):
    """validate answers PASS only with implementation, QA and review evidence for the final state."""

    def implement(self, *, association=True, after_stop=False, dispatch=False, app_bytes=b"version = 2\n"):
        self.baseline()
        payload = {"agent_type": "Engineer", "agent_id": "eng-1", "tool_call_id": "call-eng"}
        if dispatch:
            self.hook("pretool", {"toolName": "task", "toolCallId": "call-eng",
                                  "toolArgs": json.dumps({"prompt": f"Factory assignment: {FEATURE} T001 T002\nImplement."})})
        elif association:
            payload.update(feature=FEATURE, tasks=["T001", "T002"])
        self.hook("subagent-start", payload)
        if not after_stop:
            (self.root / "src/app.py").write_bytes(app_bytes)
            self.edit("tests/test_app.py", "ok\n")
        self.hook("subagent-stop", payload)
        if after_stop:
            (self.root / "src/app.py").write_bytes(app_bytes)
            self.edit("tests/test_app.py", "ok\n")
        self.call("delegate", "--role", "engineer", "--tasks", "T001", "T002", "--call", "call-eng")
        self.run_check("tests", "T001", "T002", paths=("src/app.py", "tests/test_app.py"))
        for task, paths in (("T001", ["src/app.py"]), ("T002", ["tests/test_app.py"])):
            code, text = self.call("task", "--task", task, "--delegation", "D1", "--paths", *paths)
            self.assertEqual(code, 0, text)
        tasks = self.path(f"{FEATURE}/tasks.md")
        Path(tasks).write_text("- [X] T001 implement odometer\n- [X] T002 add tests\n", encoding="utf-8")

    def qa(self, verdict="PASS", command=PASSING):
        attempt = len(fw.load_record(self.root)["qa"]) + 1
        self.finish_specialist("QA Engineer", f"qa-{attempt}")
        self.delegate("qa-engineer")
        self.run_check("qa-suite", command=command, paths=("tests/test_app.py",))
        run_id = f"RUN-{len(fw.load_record(self.root)['runs'])}"
        return self.call(
            "qa", "--delegation", f"D{len(fw.load_record(self.root)['delegations'])}", "--run", run_id,
            "--inspected", SPEC, "--inspected", PLAN, "--inspected", "src/app.py",
            "--inspected", "tests/test_app.py", "--verdict", verdict,
        )

    def review(self, spec=SPEC, plan=PLAN, verdict="PASS", events=None):
        code, text = self.call("review", "prepare")
        self.assertEqual(code, 0, text)
        prepared = f"RV{len(fw.load_record(self.root)['reviews'])}"
        agent_id, call_id = f"rev-{prepared}", f"call-{prepared}"
        self.finish_specialist("Code Reviewer", agent_id)
        record = fw.load_record(self.root)
        packet = str(self.root / record["reviews"][-1]["packet"])
        changes, _ = fw.feature_changes(record, self.root)
        reads = [packet]
        for value in (spec, plan, *fw._review_implementation_files(changes)):
            target = Path(value) if Path(value).is_absolute() else self.root / value
            if target.is_file():
                reads.append(str(target))
        events = events or self.events_file(reads, agent_id=agent_id, call_id=call_id)
        self.call("--events", events, "delegate", "--role", "code-reviewer", "--call", call_id)
        delegation = f"D{len(fw.load_record(self.root)['delegations'])}"
        return self.call("--events", events, "review", "record", "--prepared", prepared, "--delegation", delegation,
                         "--spec", spec, "--plan", plan, "--verdict", verdict)

    def verdict(self, *extra):
        code, text = self.call("validate", *extra)
        return code, text

    def test_full_evidence_passes_and_reports_implementation_and_verification(self):
        self.implement(dispatch=True)
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(
            fw.load_record(self.root)["qa"][-1]["reported_inspected"],
            [SPEC, PLAN, "src/app.py", "tests/test_app.py"],
        )
        self.assertEqual(self.review()[0], 0)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"), "validate", "--require-runtime-evidence")
        self.assertEqual(code, 0, text)
        self.assertIn("Factory workflow validation: PASS", text)
        self.assertIn("Implementation: complete", text)
        self.assertIn("Verification: verified", text)
        self.assertIn("hooks observed", text)

    def test_assigned_engineer_cannot_verify_files_changed_only_after_stop(self):
        self.implement(after_stop=True)
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"),
                               "validate", "--require-runtime-evidence", "--json")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        report = json.loads(text)
        self.assertEqual(report["summary"]["verification"], "unverified")
        for path in ("src/app.py", "tests/test_app.py"):
            self.assertTrue(any("final implementation state was not observed" in item and path in item
                                for item in report["incomplete"]), text)

    def test_run_34_post_stop_line_endings_invalidate_strict_validation(self):
        crlf = b"version = 2\r\n"
        lf = b"version = 2\n"
        self.implement(app_bytes=crlf)
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        strict = ("--events", str(self.root.parent / "events.jsonl"), "validate", "--require-runtime-evidence")
        code, text = self.call(*strict)
        self.assertEqual(code, 0, text)
        self.assertIn("Verification: verified", text)
        app = self.root / "src/app.py"
        app.write_bytes(lf)
        code, text = self.call(*strict)
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("final implementation state was not observed changing during the delegation: src/app.py", text)
        self.assertIn("Verification: unverified", text)

        payload = {"agent_type": "Engineer", "agent_id": "eng-2", "feature": FEATURE, "tasks": ["T001"]}
        self.hook("subagent-start", payload)
        # A new content change is required: the new run cannot inherit the prior one.
        lf, crlf = b"version = 3\n", b"version = 3\r\n"
        app.write_bytes(lf)
        self.hook("subagent-stop", payload)
        self.assertEqual(self.call("delegate", "--role", "engineer", "--tasks", "T001", "--agent-id", "eng-2")[0], 0)
        delegation = fw.load_record(self.root)["delegations"][-1]["id"]
        self.assertEqual(self.run_check("tests", "T001")[0], 0)
        self.assertEqual(self.call("task", "--task", "T001", "--delegation", delegation, "--paths", "src/app.py")[0], 0)
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        code, text = self.call(*strict)
        self.assertEqual(code, 0, text)
        app.write_bytes(crlf)
        code, text = self.call(*strict)
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("final implementation state was not observed changing during the delegation: src/app.py", text)
        self.assertIn("Verification: unverified", text)

        app.write_bytes(lf)
        with mock.patch.object(fw, "_snapshot_file_hash", side_effect=PermissionError("read refused")):
            code, text = self.call(*strict)
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("cannot read current byte-exact implementation state", text)
        app.unlink()
        code, text = self.call(*strict)
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("cannot read current byte-exact implementation state for src/app.py", text)

    def test_legacy_stop_state_cannot_verify_an_assigned_task(self):
        lifecycle = fw._lifecycle_entry

        def with_legacy_stop_state(*args):
            entry = lifecycle(*args)
            if entry["event"] == "stop":
                entry["files"] = entry.pop("byte_hashes")
            return entry

        with mock.patch.object(fw, "_lifecycle_entry", side_effect=with_legacy_stop_state):
            self.implement()
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"),
                               "validate", "--require-runtime-evidence")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("missing reliable implementation state at delegation start or stop", text)
        self.assertIn("Verification: unverified", text)

    def test_failed_stop_snapshot_cannot_verify_an_assigned_task(self):
        snapshot_hash = fw._snapshot_file_hash

        def fail_on_changed_app(root, path):
            if path == "src/app.py" and (root / path).read_bytes() == b"version = 2\n":
                raise PermissionError("stop snapshot read refused")
            return snapshot_hash(root, path)

        with mock.patch.object(fw, "_snapshot_file_hash", side_effect=fail_on_changed_app):
            self.implement()
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"),
                               "validate", "--require-runtime-evidence")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("missing reliable implementation state at delegation start or stop: stop snapshot read refused", text)
        self.assertIn("Verification: unverified", text)

    def test_retrospective_assignment_cannot_pass_strict_validation(self):
        self.implement(association=False, after_stop=True)
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"),
                               "validate", "--require-runtime-evidence", "--json")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        report = json.loads(text)
        self.assertEqual(report["summary"]["verification"], "unverified")
        self.assertTrue(any("unverified task association" in item for item in report["asserted"]))

    def test_missing_runtime_task_association_is_unverified(self):
        self.implement(association=False)
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"),
                               "validate", "--require-runtime-evidence", "--json")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        report = json.loads(text)
        self.assertEqual(report["summary"]["verification"], "unverified")
        self.assertTrue(any("unverified task association" in item for item in report["asserted"]))

    def test_association_rejects_mismatches_and_reused_invocations(self):
        self.implement()
        record = fw.load_record(self.root)
        delegation = record["delegations"][0]
        task = record["tasks"]["T001"]
        runtime = fw.Runtime(self.root)
        changes, _ = fw.feature_changes(record, self.root)
        paths = task["paths"]
        self.assertIsNone(fw._implementation_evidence(record, task, delegation, runtime, changes, paths))
        for field, value in (("feature", "specs/other"), ("call", "other-call"), ("tasks", ["T002"])):
            with self.subTest(field=field):
                changed = dict(record) if field == "feature" else dict(delegation)
                changed[field] = value
                self.assertIsNotNone(fw._implementation_evidence(
                    changed if field == "feature" else record, task,
                    delegation if field == "feature" else changed, runtime, changes, paths,
                ))
        record["delegations"].append({**delegation, "id": "D2"})
        self.assertIn("reused", fw._implementation_evidence(record, task, delegation, runtime, changes, paths))
        record["delegations"].pop()
        self.hook("subagent-start", {"agent_type": "Engineer", "agent_id": "eng-2", "tool_call_id": "call-eng",
                         "feature": FEATURE, "tasks": ["T001", "T002"]})
        self.assertIn("reused", fw._implementation_evidence(record, task, delegation, runtime, changes, paths))

    def test_asserted_engineer_cannot_complete_task_or_pass_strict_validation(self):
        self.implement()
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        # A legacy workflow recorded the completions before checking Engineer provenance.
        record = fw.load_record(self.root)
        record["delegations"][0].update(asserted=True, call=None, agent_id=None, source="asserted")
        fw.save_record(self.root, record)
        (self.root / ".factory/runtime/subagents.jsonl").write_text(
            "\n".join(json.dumps(item) for item in fw.Runtime(self.root).lines("subagents.jsonl")
                      if item["agent_id"] != "eng-1") + "\n", encoding="utf-8",
        )
        code, text = self.call("task", "--task", "T001", "--delegation", "D1", "--paths", "src/app.py")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("D1 is agent-asserted", text)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"),
                               "validate", "--require-runtime-evidence", "--json")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        report = json.loads(text)
        self.assertEqual(report["summary"]["verification"], "unverified")
        self.assertIn("T001 delegation D1", report["asserted"])

    def test_a_feature_without_qa_cannot_pass(self):
        self.implement()
        self.review()
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("no QA evidence recorded", text)
        self.assertIn("Implementation: complete", text)
        self.assertIn("Verification: unverified", text)

    def test_a_feature_without_a_review_cannot_pass(self):
        self.implement()
        self.qa()
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("no code review evidence recorded", text)

    def test_missing_qa_passes_only_with_a_real_owner_exception_and_it_is_reported(self):
        self.implement()
        self.review()
        quote = f"waive qa for {FEATURE}"
        self.prompt(quote)
        self.assertEqual(self.call("exception", "--kind", "qa", "--scope", FEATURE,
                                   "--reason", "owner accepted", "--quote", quote)[0], 0)
        code, text = self.verdict()
        self.assertEqual(code, 0, text)
        self.assertIn("QA: owner-approved exception EX1", text)
        self.assertIn("QA: excepted", text)
        self.assertIn("Verification: excepted", text)

    def test_unchecked_tasks_and_unevidenced_checked_boxes_are_not_complete(self):
        self.baseline()
        self.edit(f"{FEATURE}/tasks.md", "- [X] T001 implement odometer\n- [ ] T002 add tests\n")
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("T001 is marked [X] but has no completion record", text)
        self.assertIn("tasks not complete: T002", text)
        self.assertIn("Implementation: incomplete", text)

    def test_a_reviewer_that_never_received_the_specification_cannot_pass(self):
        self.implement()
        self.qa()
        code, text = self.review(spec="specs/001-odometer/missing-spec.md")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("specification was not provided", text)
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("code review", text)

    def test_a_reviewer_that_cannot_be_matched_to_a_runtime_delegation_is_asserted_not_verified(self):
        self.implement()
        self.qa()
        self.call("review", "prepare")
        self.call("delegate", "--role", "code-reviewer")
        code, text = self.call("review", "record", "--prepared", "RV1", "--delegation", "D3", "--spec", SPEC, "--plan", PLAN)
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        review = fw.load_record(self.root)["reviews"][-1]
        self.assertEqual(review["read_evidence"]["source"], "unverified")
        self.assertTrue(review["claimed_only"])
        code, text = self.verdict("--require-runtime-evidence")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("unverified", text)
        self.assertIn("code review RV1", text)

    def events_file(self, reads, *, agent_id="rev-1", call_id="call-rv"):
        lines = [
            {"type": "subagent.started", "agentId": agent_id, "timestamp": fw.now(),
             "data": {"toolCallId": call_id, "agentType": "Code Reviewer"}},
        ]
        for read in reads:
            lines.append({"type": "permission.requested", "agentId": agent_id,
                          "data": {"permissionRequest": {"kind": "read", "path": read}}})
        lines.append({"type": "subagent.completed", "agentId": agent_id, "timestamp": fw.now(),
                      "data": {"toolCallId": call_id}})
        path = self.root.parent / "events.jsonl"
        path.write_text("\n".join(json.dumps(line) for line in lines) + "\n", encoding="utf-8")
        return str(path)

    def review_with_events(self, reads):
        code, text = self.call("review", "prepare")
        packet = fw.load_record(self.root)["reviews"][-1]["packet"]
        events = self.events_file([r.replace("{packet}", str(self.root / packet)) for r in reads])
        self.call("--events", events, "delegate", "--role", "code-reviewer", "--call", "call-rv")
        return self.call("--events", events, "review", "record", "--prepared", "RV1", "--delegation", "D3",
                         "--spec", SPEC, "--plan", PLAN)

    def test_runtime_log_showing_the_reviewer_read_everything_corroborates_the_review(self):
        self.implement()
        self.qa()
        code, text = self.review_with_events([
            str(self.root / SPEC), str(self.root / PLAN), "{packet}", str(self.root / "src/app.py"),
        ])
        self.assertEqual(code, 0, text)
        self.assertIn("RV1: PASS", text)
        review = fw.load_record(self.root)["reviews"][-1]
        self.assertEqual(review["read_evidence"]["source"], "runtime-events")
        self.assertEqual(review["read_evidence"]["missing"], [])

    def test_empty_observed_read_set_cannot_pass_or_corroborate_a_review(self):
        self.implement()
        self.qa()
        code, text = self.review_with_events([])
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("no runtime-corroborated reviewer reads", text)
        review = fw.load_record(self.root)["reviews"][-1]
        self.assertEqual(review["read_evidence"]["observed"], [])
        self.assertTrue(review["read_evidence"]["missing"])
        self.assertTrue(review["claimed_only"])
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("no runtime-corroborated reviewer reads", text)

    def test_validator_does_not_infer_independent_reads_for_a_legacy_pass(self):
        self.implement()
        self.qa()
        self.assertEqual(self.review()[0], 0)
        record = fw.load_record(self.root)
        record["reviews"][-1].pop("read_evidence")
        record["reviews"][-1]["claimed_only"] = False
        fw.save_record(self.root, record)
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("lacks runtime-corroborated reads", text)

    def test_runtime_log_showing_the_reviewer_never_read_the_spec_or_diff_fails_the_review(self):
        self.implement()
        self.qa()
        code, text = self.review_with_events([str(self.root / "src/app.py")])
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("not observed reading the specification", text)
        self.assertIn("not observed reading the final diff", text)
        self.assertEqual(self.verdict()[0], fw.EXIT[fw.INCOMPLETE])

    def test_changes_after_the_review_make_it_stale_and_name_the_files(self):
        self.implement()
        self.qa()
        self.assertEqual(self.review()[0], 0)
        self.assertEqual(self.verdict()[0], 0)
        self.edit("src/app.py", "version = 3  # changed after review\n")
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("code review RV1 is stale", text)
        self.assertIn("src/app.py", text)
        self.assertIn("QA QA1 is stale", text)

    def test_edits_to_workflow_artifacts_do_not_invalidate_reviews(self):
        self.implement()
        self.qa()
        self.review()
        self.edit(f"{FEATURE}/spec.md", "# spec, clarified\n")
        self.assertEqual(self.verdict()[0], 0)

    def test_a_new_review_of_the_final_state_restores_acceptance(self):
        self.implement()
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        self.assertEqual(self.verdict()[0], 0)
        self.edit("src/app.py", "version = 3\n")
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("code review RV1 is stale", text)
        self.run_check("tests", "T001", "T002")
        code, text = self.qa()
        self.assertEqual(code, 0, text)
        code, text = self.review()
        self.assertEqual(code, 0, text)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"),
                               "validate", "--require-runtime-evidence")
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("final implementation state was not observed changing during the delegation: src/app.py", text)

        payload = {"agent_type": "Engineer", "agent_id": "eng-2", "feature": FEATURE, "tasks": ["T001"]}
        self.hook("subagent-start", payload)
        self.edit("src/app.py", "version = 4\n")
        self.hook("subagent-stop", payload)
        self.assertEqual(self.call("delegate", "--role", "engineer", "--tasks", "T001", "--agent-id", "eng-2")[0], 0)
        delegation = fw.load_record(self.root)["delegations"][-1]["id"]
        self.run_check("tests", "T001")
        code, text = self.call("task", "--task", "T001", "--delegation", delegation, "--paths", "src/app.py")
        self.assertEqual(code, 0, text)
        self.assertEqual(self.qa()[0], 0)
        self.assertEqual(self.review()[0], 0)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"),
                               "validate", "--require-runtime-evidence")
        self.assertEqual(code, 0, text)
        self.assertIn("Verification: verified", text)

    def test_review_findings_block_acceptance_until_re_reviewed_or_accepted_by_the_owner(self):
        self.implement()
        self.qa()
        self.review(verdict="FINDINGS")
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.BLOCKED], text)
        self.assertIn("reports FINDINGS", text)
        quote = f"waive review-findings for RV1 in {FEATURE}"
        self.prompt(quote)
        self.assertEqual(self.call("exception", "--kind", "review-findings", "--scope", "RV1",
                                   "--reason", "owner accepted", "--quote", quote)[0], 0)
        code, text = self.call("--events", str(self.root.parent / "events.jsonl"),
                               "validate", "--require-runtime-evidence", "--json")
        self.assertEqual(code, 0, text)
        report = json.loads(text)
        self.assertEqual(report["summary"]["review"], "excepted")
        self.assertEqual(report["summary"]["verification"], "excepted")
        self.assertIn("exception EX1", report["corroborated"])
        self.assertEqual(fw.load_record(self.root)["reviews"][-1]["verdict"], "FINDINGS")

    def test_asserted_review_findings_exception_cannot_make_validation_pass(self):
        self.implement()
        self.qa()
        self.review(verdict="FINDINGS")
        code, text = self.call("exception", "--kind", "review-findings", "--reason", "claimed acceptance",
                               "--quote", "accept the findings", "--asserted")
        self.assertEqual(code, 0, text)
        for extra in ((), ("--require-runtime-evidence",)):
            with self.subTest(extra=extra):
                code, text = self.verdict(*extra)
                self.assertEqual(code, fw.EXIT[fw.BLOCKED], text)
                self.assertIn("EX1 rejected: agent-asserted", text)
                self.assertIn("reports FINDINGS", text)
                self.assertNotIn("accepted by owner", text)

    def test_failed_qa_blocks_acceptance(self):
        self.implement()
        code, text = self.qa(command=FAILING)
        self.assertEqual(code, fw.EXIT[fw.BLOCKED], text)
        self.review()
        code, text = self.verdict()
        self.assertEqual(code, fw.EXIT[fw.BLOCKED], text)
        self.assertIn("QA", text)

    def test_qa_runs_against_older_code_do_not_count(self):
        self.implement()
        self.finish_specialist("QA Engineer", "qa-1")
        self.delegate("qa-engineer")
        self.run_check("qa-suite")
        self.edit("src/app.py", "version = 9\n")
        code, text = self.call("qa", "--delegation", "D2", "--run", "RUN-2", "--inspected", SPEC)
        self.assertEqual(code, fw.EXIT[fw.INCOMPLETE], text)
        self.assertIn("ran against earlier code", text)

    def test_validate_says_when_no_hook_activity_was_recorded(self):
        self.baseline()
        code, text = self.verdict()
        self.assertIn("no hook activity recorded", text.replace("\n", " "))
        self.assertIn("report-only", text)

    def test_validate_json_is_machine_readable(self):
        self.implement()
        code, text = self.verdict("--json")
        data = json.loads(text)
        self.assertEqual(data["verdict"], fw.INCOMPLETE)
        self.assertEqual(data["summary"]["implementation"], "complete")
        self.assertEqual(data["summary"]["verification"], "unverified")


class ExistingWorkTests(WorkflowCase):
    def dirty_app(self):
        self.edit("src/wip.py", "someone's uncommitted work\n")

    def test_installed_factory_tooling_and_bytecode_are_not_treated_as_feature_or_existing_work(self):
        for name in ("factory_workflow.py", "specialist_models.py", "validate_specialist_profiles.py", "check_factory_readiness.py"):
            self.write(f"scripts/{name}", "# installed, untracked\n")
        self.write("scripts/__pycache__/factory_workflow.cpython-311.pyc", "bytecode")
        self.write("src/__pycache__/app.cpython-311.pyc", "bytecode")
        self.write(".factory/model-preferences.json", "{}")
        text = self.baseline()
        self.assertIn("0 pre-existing uncommitted file(s)", text)
        self.write("scripts/__pycache__/other.cpython-311.pyc", "bytecode")
        record = fw.load_record(self.root)
        self.assertEqual(fw.feature_changes(record, self.root), ({}, []))
        self.write("scripts/my_own_tool.py", "print('real implementation file')\n")
        self.assertEqual(list(fw.feature_changes(record, self.root)[0]), ["scripts/my_own_tool.py"])

    def test_baseline_records_preexisting_uncommitted_files_for_preservation(self):
        self.dirty_app()
        self.write("notes.txt", "untracked\n")
        text = self.baseline()
        self.assertIn("2 pre-existing uncommitted file(s)", text)
        self.assertIn("preserve: src/wip.py", text)
        self.assertIn("preserve: notes.txt", text)

    def test_untouched_existing_work_is_not_attributed_to_the_feature_and_passes(self):
        self.dirty_app()
        self.baseline()
        record = fw.load_record(self.root)
        changes, modified = fw.feature_changes(record, self.root)
        self.assertEqual((changes, modified), ({}, []))

    def test_hook_denies_edits_to_preexisting_uncommitted_files(self):
        self.dirty_app()
        self.baseline()
        self.denied("replace_string_in_file", {"filePath": self.path("src/wip.py")}, containing="uncommitted work before this feature")
        self.denied("run_in_terminal", {"command": "Set-Content src/wip.py x"}, containing="uncommitted work before this feature")
        self.allowed("replace_string_in_file", {"filePath": self.path("src/app.py")})

    def test_validate_blocks_when_existing_work_was_changed_anyway(self):
        self.dirty_app()
        self.baseline()
        self.edit("src/wip.py", "overwritten by the feature\n")
        code, text = self.call("validate")
        self.assertEqual(code, fw.EXIT[fw.BLOCKED], text)
        self.assertIn("src/wip.py was uncommitted before this feature", text)

    def test_reverting_existing_work_is_also_a_change_to_it(self):
        self.dirty_app()
        self.baseline()
        self.git(self.root, "checkout", "--", "src/wip.py")
        record = fw.load_record(self.root)
        self.assertEqual(fw.feature_changes(record, self.root)[1], ["src/wip.py"])

    def test_an_owner_exception_allows_touching_a_named_preexisting_file(self):
        self.dirty_app()
        self.baseline()
        quote = f"authorize baseline-path writes for src/wip.py in {FEATURE}"
        self.prompt(quote)
        code, text = self.call("exception", "--kind", "baseline-path", "--scope", "src/wip.py", "--reason", "owner allowed", "--quote", quote)
        self.assertEqual(code, 0, text)
        self.allowed("replace_string_in_file", {"filePath": self.path("src/wip.py")})

    def test_baseline_is_never_recaptured_to_hide_later_changes(self):
        self.baseline()
        self.edit("src/app.py", "version = 2\n")
        code, text = self.call("baseline", "--feature", FEATURE)
        self.assertEqual(code, 1, text)
        self.assertEqual(list(fw.load_record(self.root)["baseline"]["dirty"]), [])

    def test_workspace_children_are_tracked_separately_and_preserved(self):
        shutil.rmtree(self.root / ".git", onerror=lambda function, path, _: (os.chmod(path, 0o700), function(path)))
        for name in ("api", "web"):
            child = self.root / name
            child.mkdir()
            self.git(child, "init", "-q")
            self.write("code.py", f"{name}\n", base=child)
            self.commit_all(child)
        self.write(".factory/workspace.json", json.dumps({"version": 1, "repositories": ["api", "web"]}))
        self.write("api/wip.txt", "uncommitted in api\n")
        text = self.baseline()
        self.assertIn("preserve: api/wip.txt", text)
        self.edit("web/code.py", "web changed\n")
        record = fw.load_record(self.root)
        changes, modified = fw.feature_changes(record, self.root)
        self.assertEqual(list(changes), ["web/code.py"])
        self.assertEqual(modified, [])
        self.denied("replace_string_in_file", {"filePath": self.path("api/wip.txt")}, containing="uncommitted work")
        self.edit("api/wip.txt", "changed\n")
        self.assertEqual(fw.feature_changes(record, self.root)[1], ["api/wip.txt"])


class HookDecisionTests(WorkflowCase):
    def test_editor_move_checks_both_endpoints_and_requires_both(self):
        self.baseline()
        protected = ".factory/runtime/decisions.json"
        source, target = "specs/from.md", "specs/to.md"
        for tool in ("move_file", "renameFile"):
            for payload, reason in (
                ({"source": protected, "destination": target}, "protected"),
                ({"source": source, "destination": protected}, "protected"),
                ({"source": "src/app.py", "destination": target}, "explicit scope"),
                ({"source": source, "destination": "src/app.py"}, "explicit scope"),
                ({"source": source, "destination": target, "target": protected}, "protected"),
                ({"source": ".factory", "destination": target}, "directory"),
                ({"source": source}, "source and destination"),
                ({"destination": target}, "source and destination"),
                ({"source": {"path": source}, "destination": target}, "source and destination"),
            ):
                with self.subTest(tool=tool, payload=payload):
                    self.denied(tool, payload, role="lead", containing=reason)
            self.allowed(tool, {"source": source, "destination": target}, role="lead")
        self.allowed("create_file", {"filePath": target, "source": "arbitrary source code"}, role="lead")

    def test_move_checks_baseline_for_source_and_destination(self):
        self.edit("src/wip.py", "pre-existing edits\n")
        self.baseline()
        for source, destination in (("src/wip.py", "src/app.py"), ("src/app.py", "src/wip.py")):
            with self.subTest(source=source, destination=destination):
                self.denied("move_file", {"source": source, "destination": destination}, containing="uncommitted work")
                self.denied("run_in_terminal", {"command": f"Move-Item {source} {destination}"}, containing="uncommitted work")

    def test_terminal_move_checks_both_endpoints_and_rejects_ambiguous_forms(self):
        self.baseline()
        for command, reason in (
            ("Move-Item .factory/runtime/decisions.json specs/to.md", "protected"),
            ("mv specs/from.md .factory/runtime/decisions.json", "protected"),
            ("Move-Item src/app.py specs/to.md", "explicit scope"),
            ("Rename-Item .factory/runtime/decisions.json -NewName archive.json", "protected"),
            ("Rename-Item .factory/runtime/archive.json -NewName decisions.json", "protected"),
            ("Move-Item specs/from.md", "Ambiguous shell write"),
        ):
            with self.subTest(command=command):
                self.denied("run_in_terminal", {"command": command}, role="lead", containing=reason)
        self.allowed("run_in_terminal", {"command": "Move-Item specs/from.md specs/to.md"}, role="lead")
        self.allowed("run_in_terminal", {"command": "Rename-Item specs/from.md -NewName to.md"}, role="lead")

    def test_patch_move_destination_is_checked(self):
        self.baseline()
        patch = ("*** Begin Patch\n*** Update File: src/app.py\n"
                 "*** Move to: .factory/runtime/decisions.json\n@@\n-version = 1\n+version = 2\n*** End Patch\n")
        self.denied("apply_patch", {"input": patch}, containing="protected")

    @unittest.skipUnless(os.name == "nt", "Windows path alias rules")
    def test_windows_editor_rejects_ambiguous_protected_path_suffixes(self):
        self.baseline()
        for path in (".factory/runtime/decisions.json.", ".factory./runtime/decisions.json",
                     ".factory/runtime /decisions.json", ".factory/runtime/decisions.json "):
            with self.subTest(path=path):
                self.denied("create_file", {"filePath": path}, containing="trailing dots or spaces")

    def test_both_hook_payload_schemas_are_understood(self):
        self.baseline()
        self.fw_block()
        snake = self.hook("pretool", {"tool_name": "create_file", "tool_input": {"filePath": self.path("src/x.py")}})
        camel = self.hook("pretool", {"toolName": "create_file", "toolArgs": json.dumps({"path": self.path("src/x.py")})})
        for result in (snake, camel):
            self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")
            self.assertEqual(result["permissionDecision"], "deny")

    def test_lead_write_with_missing_legacy_hook_arguments_is_denied(self):
        self.baseline()
        decision, result = self.pretool("Edit", None, role="lead")
        self.assertEqual(decision, "deny")
        self.assertIn("could not determine its target", result["hookSpecificOutput"]["permissionDecisionReason"])

        modern = self.hook("pretool", {
            "toolName": "Edit", "toolArgs": {"filePath": self.path("src/app.py")},
        }, role="lead")
        self.assertEqual(modern["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIn("may not change implementation", modern["permissionDecisionReason"])

    def fw_block(self):
        fw.open_decision(self.root, "d", "q?")

    def test_broad_staging_and_commit_all_are_denied_but_explicit_paths_are_allowed(self):
        for command in ("git add .", "git add -A", "git add --all", "git commit -a -m x", "git commit -am x",
                        "git -C repo add .", "cd x && git add -A", "git add -u"):
            with self.subTest(command=command):
                self.denied("run_in_terminal", {"command": command}, containing="Broad staging")
        for command in ("git add src/app.py", "git commit -m x", "git status", "git diff"):
            with self.subTest(command=command):
                self.allowed("run_in_terminal", {"command": command})

    def test_protected_workflow_files_cannot_be_edited_or_overwritten(self):
        self.baseline()
        for relative in (f"{FEATURE}/factory-record.json", ".factory/runtime/decisions.json",
                         ".factory/model-preferences.json", "scripts/factory_workflow.py", ".github/hooks/factory-workflow.json"):
            with self.subTest(path=relative):
                self.denied("create_file", {"filePath": self.path(relative), "content": "{}"}, containing="protected")
        self.denied("run_in_terminal", {"command": "Set-Content .factory/runtime/decisions.json '{}'"}, containing="protected")
        self.denied("run_in_terminal", {"command": "echo x > scripts/factory_workflow.py"}, containing="protected")
        self.allowed("run_in_terminal", {"command": "python scripts/factory_workflow.py validate"})
        self.allowed("run_in_terminal", {"command": "Get-Content .factory/model-preferences.json"})

    def test_protected_workflow_terminal_aliases_are_denied_but_can_be_read(self):
        self.baseline()
        for path in (
            ".factory/./runtime/decisions.json",
            ".FACTORY/runtime/decisions.json",
            "src/../.factory/runtime/decisions.json",
            r".factory\runtime\decisions.json",
            self.path(".factory/runtime/decisions.json"),
            self.path(".factory/runtime/decisions.json").replace("\\", "/"),
            f"{FEATURE}/factory-record.json",
        ):
            for role in (None, "lead"):
                with self.subTest(path=path, role=role):
                    self.denied("run_in_terminal", {"command": f'Set-Content -LiteralPath "{path}" -Value x'}, role=role)
                    self.denied("run_in_terminal", {"command": f'Remove-Item "{path}"'}, role=role)
                    self.allowed("run_in_terminal", {"command": f'Get-Content -LiteralPath "{path}"'}, role=role)

    def test_lead_rejects_ambiguous_commands_but_allows_inspection(self):
        self.baseline()
        for command in (
            "Set-Content src/*.py x",
            "Set-Content src/app.py x; git status",
            "Copy-Item src/app.py src/copy.py",
            "git branch other",
            "python -m pytest",
            "python scripts/factory_workflow.py run --label x",
        ):
            with self.subTest(command=command):
                self.denied("run_in_terminal", {"command": command}, role="lead")
        for command in ("git status --short", "git diff -- src/app.py", "git branch --list",
                        "Get-Content src/app.py", "python scripts/factory_workflow.py validate"):
            with self.subTest(command=command):
                self.allowed("run_in_terminal", {"command": command}, role="lead")

    def test_paths_are_normalized_before_protection_and_scope_checks(self):
        self.baseline()
        protected = ".factory/runtime/decisions.json"
        for path in (
            protected,
            protected.replace("/", "\\"),
            self.path(protected),
            self.path(protected).replace("/", "\\"),
            "src/../.factory/runtime/decisions.json",
        ):
            with self.subTest(path=path):
                self.denied("create_file", {"filePath": path})
        self.assertEqual(
            fw.tool_paths(self.root, {"filePath": "src/app.py"}),
            fw.tool_paths(self.root, {"filePath": self.path("src/app.py")}),
        )
        self.assertEqual(
            fw.tool_paths(self.root, {"uri": Path(self.path("src/app.py")).as_uri()}),
            fw.tool_paths(self.root, {"filePath": "src/app.py"}),
        )
        if os.name != "nt":
            self.assertFalse(fw._within("src/Approved/file.py", "src/approved"))

    def test_outside_root_and_mixed_safe_protected_targets_fail_closed(self):
        self.baseline()
        self.denied("create_file", {"filePath": "../outside.py"}, containing="target")
        self.denied("create_file", {"filePath": str(self.root.parent / "outside.py")}, containing="target")
        self.denied("create_file", {
            "filePath": self.path("src/app.py"),
            "target": ".factory/runtime/decisions.json",
        }, containing="protected")
        self.allowed("create_file", {"filePath": ".factory/runtime-backup/decisions.json"})
        self.allowed("create_file", {"filePath": "scripts/factory_workflow.py.backup"})
        self.denied("create_file", {"filePath": "specs-other/feature.md"}, role="lead", containing="implementation")

    def test_ambiguous_symlink_or_junction_target_is_denied(self):
        self.baseline()
        with mock.patch.object(fw, "_is_link_or_junction", side_effect=lambda path: path.name == "src"):
            self.denied("create_file", {"filePath": "src/app.py"}, containing="symlink or junction")

    def test_a_display_label_is_not_accepted_as_a_model_argument(self):
        self.denied("task", {"agent_type": "Engineer", "model": "Claude Sonnet 5.5 (copilot)"}, containing="display label")
        self.allowed("task", {"agent_type": "Engineer", "model": "claude-sonnet-5.5"})
        self.allowed("runSubagent", {"agentName": "Engineer", "prompt": "x"})

    def test_unrecognized_tools_and_reads_are_never_denied(self):
        self.baseline()
        self.fw_block()
        for tool in ("read_file", "grep_search", "list_dir", "semantic_search", "manage_todo_list", "unknown_tool"):
            with self.subTest(tool=tool):
                self.allowed(tool, {"filePath": self.path("src/app.py")})

    def test_while_blocked_only_read_only_terminal_commands_are_allowed(self):
        self.fw_block()
        self.allowed("run_in_terminal", {"command": "git status"})
        self.allowed("run_in_terminal", {"command": "python scripts/specialist_models.py status"})
        self.allowed("run_in_terminal", {"command": "python scripts/factory_workflow.py decision list"})
        self.denied("run_in_terminal", {"command": "python -m pytest"}, containing="Blocked")
        self.denied("run_in_terminal", {"command": "npm run build"}, containing="Blocked")

    def test_backslash_script_paths_are_recognised_but_chains_do_not_ride_on_the_exemption(self):
        self.baseline()
        self.allowed("Bash", {"command": "python scripts\\factory_workflow.py review record --prepared .factory/runtime/review-RV2.diff --delegation D1"})
        self.denied("Bash", {"command": "python scripts/factory_workflow.py validate; Remove-Item .factory/runtime/hook-log.jsonl"}, containing="protected")
        self.fw_block()
        self.allowed("Bash", {"command": "python scripts\\factory_workflow.py decision list"})

    def test_a_leading_cd_does_not_hide_a_read_only_workflow_command_from_the_allowlist(self):
        self.fw_block()
        self.allowed("run_in_terminal", {"command": "cd C:/work/proj; python scripts/factory_workflow.py decision list"})
        self.allowed("run_in_terminal", {"command": "cd proj && git status"})
        self.denied("run_in_terminal", {"command": "cd proj; python -m pytest"}, containing="Blocked")
        self.denied("run_in_terminal", {"command": "cd proj; git diff > out.patch"}, containing="Blocked")

    def test_apply_patch_style_inputs_are_parsed_for_paths(self):
        self.baseline()
        patch = "*** Begin Patch\n*** Update File: src/wip.py\n@@\n-a\n+b\n*** End Patch\n"
        self.edit("src/wip.py", "dirty\n")
        shutil.rmtree(self.root / ".factory")
        self.baseline_again()
        self.denied("apply_patch", {"input": patch}, containing="uncommitted work")

    def test_recorded_freeform_apply_patch_creates_new_specification(self):
        self.baseline()
        patch = ("*** Begin Patch\n"
                 "*** Add File: specs\\001-sports-research-mvp\\spec.md\n"
                 "+# Feature Specification: Sports Research MVP\n"
                 "*** End Patch\n")
        payload = {"cwd": str(self.root), "sessionId": "repro", "timestamp": 1796002212000,
                   "toolName": "apply_patch", "toolArgs": patch}
        self.assertIsNone(self.hook("pretool", payload, role="lead"))

    def test_freeform_patch_checks_every_target_and_rejects_malformed_input(self):
        self.baseline()
        valid = "*** Begin Patch\n*** Add File: specs/new/spec.md\n+draft\n"
        for patch in (
            "",
            "*** Begin Patch\n*** End Patch\n",
            "*** Begin Patch\n*** Add File: specs/new/spec.md\n*** End Patch\n",
            valid,
            valid + "*** Invalid File: src/app.py\n+bad\n*** End Patch\n",
            valid + "*** Add File: src/app.py\n+bad\n*** End Patch\n",
            valid + "*** Add File: specs-other/spec.md\n+bad\n*** End Patch\n",
            valid + "*** Add File: .factory/runtime/decisions.json\n+bad\n*** End Patch\n",
            valid + "*** Add File: ../outside.md\n+bad\n*** End Patch\n",
            valid + "unprefixed content\n*** End Patch\n",
        ):
            with self.subTest(patch=patch):
                self.denied("apply_patch", patch, role="lead")
                self.denied("apply_patch", {"input": patch}, role="lead")
        self.allowed("apply_patch", valid + "*** Add File: specs/new/other.md\n+draft\n*** End Patch\n", role="lead")
        self.denied("run_in_terminal", {"command": valid + "*** End Patch\n"}, role="lead")

    def test_freeform_patch_preserves_move_and_task_completion_restrictions(self):
        self.baseline()
        move = ("*** Begin Patch\n*** Update File: specs/from.md\n"
                "*** Move to: .factory/runtime/decisions.json\n@@\n-old\n+new\n*** End Patch\n")
        self.denied("apply_patch", move, role="lead", containing="protected")
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n"
                 "@@\n-- [ ] T001 implement odometer\n+- [X] T001 implement odometer\n*** End Patch\n")
        for value in (patch, {"input": patch}):
            self.denied("apply_patch", value, role="lead", containing="no passing completion record")

    def test_freeform_patch_respects_owner_scope_and_existing_work(self):
        self.edit("src/wip.py", "uncommitted work\n")
        self.baseline()
        quote = f"authorize lead-implementation writes for src/app.py in {FEATURE}"
        self.prompt(quote)
        code, text = self.call("exception", "--kind", "lead-implementation", "--scope", "src/app.py",
                               "--reason", "one-file correction", "--quote", quote)
        self.assertEqual(code, 0, text)
        approved = "*** Begin Patch\n*** Update File: src/app.py\n@@\n-version = 1\n+version = 2\n"
        self.allowed("apply_patch", approved + "*** End Patch\n", role="lead")
        self.denied("apply_patch", approved + "*** Add File: src/other.py\n+bad\n*** End Patch\n",
                    role="lead", containing="explicit scope")
        self.denied("apply_patch", approved + "*** Update File: src/wip.py\n@@\n-old\n+new\n*** End Patch\n",
                    role="lead", containing="uncommitted work")

    def test_patch_task_checkbox_with_id_in_context_requires_completion(self):
        self.write(f"{FEATURE}/tasks.md", "- [ ]\nT001 implement odometer\n")
        self.commit_all()
        self.baseline()
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
                 "-- [ ]\n+- [X]\n T001 implement odometer\n*** End Patch\n")
        self.denied("apply_patch", patch, role="lead", containing="no passing completion record")

    def test_patch_move_to_tasks_checks_existing_checked_tasks(self):
        self.write(f"{FEATURE}/draft.md", "old heading\n- [X] T001 implement odometer\n")
        self.commit_all()
        self.baseline()
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/draft.md\n"
                 f"*** Move to: {FEATURE}/tasks.md\n@@\n-old heading\n+new heading\n*** End Patch\n")
        self.denied("apply_patch", patch, role="lead", containing="no passing completion record")

    def test_patch_task_check_is_isolated_from_other_files(self):
        self.baseline()
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
                 "-- [ ] T001 implement odometer\n+- [ ] T001 implement odometer revised\n"
                 f"*** Update File: {FEATURE}/notes.md\n@@\n-old note\n"
                 "+Checklist: [X] reviewed\n*** End Patch\n")
        self.allowed("apply_patch", patch, role="lead")

    def test_patch_eof_marker_without_update_change_is_malformed(self):
        self.baseline()
        patch = f"*** Begin Patch\n*** Update File: {FEATURE}/spec.md\n*** End of File\n*** End Patch\n"
        self.denied("apply_patch", patch, role="lead", containing="malformed patch")

    def test_patch_checks_full_result_when_task_id_changes_outside_checkbox_context(self):
        self.write(f"{FEATURE}/tasks.md", "- [X]\nT001 implement odometer\n")
        self.commit_all()
        self.baseline()
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
                 "-T001 implement odometer\n+T002 implement odometer\n*** End Patch\n")
        self.denied("apply_patch", patch, role="lead", containing="T002")

    def test_patch_move_to_tasks_allows_unchecking_the_existing_task(self):
        self.write(f"{FEATURE}/draft.md", "- [X] T001 implement odometer\n")
        self.commit_all()
        self.baseline()
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/draft.md\n"
                 f"*** Move to: {FEATURE}/tasks.md\n@@\n"
                 "-- [X] T001 implement odometer\n+- [ ] T001 implement odometer\n*** End Patch\n")
        self.allowed("apply_patch", patch, role="lead")

    def test_patch_addition_to_tasks_requires_the_matching_completion_record(self):
        self.baseline()
        patch = "*** Begin Patch\n*** Add File: specs/new/tasks.md\n+- [X] T001 task\n*** End Patch\n"
        self.denied("apply_patch", patch, role="lead", containing="no passing completion record")
        record = fw.load_record(self.root)
        record["tasks"]["T001"] = {}
        fw.save_record(self.root, record)
        self.allowed("apply_patch", patch, role="lead")

    def test_patch_task_file_rejects_ambiguous_context_and_multiple_operations(self):
        self.write(f"{FEATURE}/tasks.md", "- [ ] T001 task\n- [ ] T001 task\n")
        self.commit_all()
        self.baseline()
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
                 "-- [ ] T001 task\n+- [X] T001 task\n*** End Patch\n")
        self.denied("apply_patch", patch, role="lead", containing="context is missing or ambiguous")
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
                 "-- [ ] T001 task\n+- [ ] T001 revised\n"
                 f"*** Update File: {FEATURE}/tasks.md\n@@\n"
                 "-- [ ] T001 task\n+- [ ] T001 revised again\n*** End Patch\n")
        self.denied("apply_patch", patch, role="lead", containing="multiple patch operations")

    def test_patch_task_examples_do_not_mask_new_completions(self):
        self.write(f"{FEATURE}/tasks.md", "Example: [X] T001 means done\n- [ ] T001 implement\n")
        self.commit_all()
        self.baseline()
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
                 "-Example: [X] T001 means done\n+Example: use the checkbox\n"
                 "-- [ ] T001 implement\n+- [X] T001 implement\n*** End Patch\n")
        self.denied("apply_patch", patch, role="lead", containing="no passing completion record")
        example = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
                   "-Example: [X] T001 means done\n+Example: [X] T002 means done\n*** End Patch\n")
        self.allowed("apply_patch", example, role="lead")

    def test_patch_insertion_only_allows_unchecked_tasks_but_rejects_completions(self):
        self.baseline()
        prefix = f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
        self.allowed("apply_patch", prefix + "+- [ ] T003 new task\n*** End Patch\n", role="lead")
        self.denied("apply_patch", prefix + "+- [X] T003 new task\n*** End Patch\n",
                    role="lead", containing="no passing completion record")
        record = fw.load_record(self.root)
        record["tasks"]["T003"] = {}
        fw.save_record(self.root, record)
        self.allowed("apply_patch", prefix + "+- [X] T003 new task\n*** End Patch\n", role="lead")

    def test_patch_insertion_checks_every_possible_location_for_split_task_completion(self):
        self.write(f"{FEATURE}/tasks.md", "heading\n- [X]\nend\n")
        self.commit_all()
        self.baseline()
        patch = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
                 "+T003 new task\n*** End Patch\n")
        self.denied("apply_patch", patch, role="lead", containing="no passing completion record")

    def test_patch_insertion_followed_by_hunk_or_anchor_filters_unreachable_candidates(self):
        self.baseline()
        prefix = (f"*** Begin Patch\n*** Update File: {FEATURE}/tasks.md\n@@\n"
                  "+New introduction\n")
        tail = "-- [ ] T001 implement odometer\n+- [ ] T001 implement revised\n*** End Patch\n"
        self.allowed("apply_patch", prefix + "@@\n" + tail, role="lead")
        self.denied("apply_patch", prefix + "@@\n" + tail.replace("+- [ ]", "+- [X]"),
                    role="lead", containing="no passing completion record")
        anchor = "@@ - [ ] T001 implement odometer\n"
        later = "-- [ ] T002 add tests\n+- [ ] T002 add more tests\n*** End Patch\n"
        self.allowed("apply_patch", prefix + anchor + later, role="lead")
        self.denied("apply_patch", prefix + "@@\n-missing\n+new\n*** End Patch\n",
                    role="lead", containing="context is missing or ambiguous")
        self.denied("apply_patch", prefix + "@@ missing anchor\n" + later,
                    role="lead", containing="anchor is missing or ambiguous")

    def baseline_again(self):
        os.remove(self.root / FEATURE / "factory-record.json")
        self.baseline()

    def test_an_internal_hook_failure_fails_closed_for_mutating_tools_and_open_for_reads(self):
        with mock.patch.object(fw, "decide", side_effect=RuntimeError("boom")):
            code, text = self.call("hook", "pretool", stdin=json.dumps({"tool_name": "create_file"}))
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(text)["hookSpecificOutput"]["permissionDecision"], "deny")
            self.assertIn("fail closed", text)
            self.assertEqual(self.call("hook", "pretool", stdin=json.dumps({"tool_name": "view"})), (0, ""))
        errors = fw.Runtime(self.root).lines("hook-errors.jsonl")
        self.assertIn("RuntimeError: boom", errors[0]["error"])

    def test_malformed_or_empty_pretool_input_is_denied_and_other_events_are_not(self):
        for stdin in ("", "not json", "[1, 2]", "null"):
            with self.subTest(stdin=stdin):
                code, text = self.call("hook", "pretool", stdin=stdin)
                self.assertEqual(code, 0)
                self.assertEqual(json.loads(text)["hookSpecificOutput"]["permissionDecision"], "deny")
                self.assertEqual(self.call("hook", "userprompt", stdin=stdin), (0, ""))

    def test_hooks_are_inert_inside_the_spec_factory_source_checkout(self):
        (self.root / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
        (self.root / "src" / "specfactory").mkdir(parents=True)
        fw.open_decision(self.root, "d", "q?")
        code, text = self.call("hook", "pretool", stdin=json.dumps(
            {"tool_name": "create_file", "tool_input": {"filePath": self.path("src/x.py")}}))
        self.assertEqual((code, text), (0, ""))

    def test_lifecycle_and_prompt_hooks_leave_a_trail_validate_can_cite(self):
        self.baseline()
        self.prompt("hello")
        self.subagent("start", "Engineer", "e1")
        self.subagent("stop", "Engineer", "e1")
        events = [item["event"] for item in fw.Runtime(self.root).hooks_seen()]
        self.assertEqual(events, ["userprompt", "subagent-start", "subagent-stop"])
        self.assertEqual(fw.Runtime(self.root).lines("prompts.jsonl")[0]["text"], "hello")

    def test_runtime_state_is_self_ignored_by_git(self):
        self.prompt("hello")
        self.assertEqual(self.git(self.root, "status", "--porcelain", "--untracked-files=all").stdout.strip(), "")

    def test_the_shipped_hook_command_line_denies_through_a_real_subprocess(self):
        (self.root / "scripts").mkdir(exist_ok=True)
        shutil.copy(REPOSITORY_ROOT / "scripts" / "factory_workflow.py", self.root / "scripts" / "factory_workflow.py")
        config = json.loads((REPOSITORY_ROOT / ".github" / "hooks" / "factory-workflow.json").read_text(encoding="utf-8"))
        command = config["hooks"]["preToolUse"][0]["command"].replace("python", sys.executable, 1)
        fw.open_decision(self.root, "model-unresolved-engineer", "No runtime model ID")
        payload = json.dumps({"tool_name": "create_file", "tool_input": {"filePath": str(self.root / "src" / "x.py")}})
        completed = subprocess.run(command.split(), input=payload, capture_output=True, text=True, cwd=self.root)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        decision = json.loads(completed.stdout)
        self.assertEqual(decision["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIn("model-unresolved-engineer", decision["permissionDecisionReason"])
        lead = subprocess.run(
            command.split() + ["--role", "lead"], capture_output=True, text=True, cwd=self.root,
            input=json.dumps({"tool_name": "read_file", "tool_input": {"filePath": "src/app.py"}}),
        )
        self.assertEqual((lead.returncode, lead.stdout), (0, ""))

    def test_hook_config_shipped_to_installations_names_every_event_and_a_real_script(self):
        config = json.loads((REPOSITORY_ROOT / ".github" / "hooks" / "factory-workflow.json").read_text(encoding="utf-8"))
        self.assertEqual(config["version"], 1)
        self.assertEqual(sorted(config["hooks"]), ["SubagentStart", "SubagentStop", "UserPromptSubmit", "preToolUse"])
        for entries in config["hooks"].values():
            for entry in entries:
                self.assertEqual(entry["type"], "command")
                self.assertTrue(entry["command"].startswith("python scripts/factory_workflow.py hook "))
        self.assertEqual(config["hooks"]["preToolUse"][0]["timeoutSec"], 10)
        self.assertTrue((REPOSITORY_ROOT / "scripts" / "factory_workflow.py").is_file())

    def test_the_lead_profile_declares_its_scoped_hook_with_the_lead_role(self):
        text = (REPOSITORY_ROOT / ".github" / "agents" / "factory-lead.agent.md").read_text(encoding="utf-8")
        line = next(line for line in text.splitlines() if line.startswith("hooks:"))
        document = json.loads(line[len("hooks:"):])
        command = document["PreToolUse"][0]["command"]
        self.assertEqual(command, "python scripts/factory_workflow.py hook pretool --role lead")
        for other in ("architect", "engineer", "qa-engineer", "code-reviewer"):
            profile = (REPOSITORY_ROOT / ".github" / "agents" / f"{other}.agent.md").read_text(encoding="utf-8")
            self.assertNotIn("\nhooks:", profile)


if __name__ == "__main__":
    unittest.main()
