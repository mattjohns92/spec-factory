"""Feature 028: specialist Engineers, technical skills, and how Factory Lead chooses between them."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src" / "specfactory" / "assets"
sys.path.insert(0, str(ROOT / "scripts"))
import check_factory_readiness as readiness  # noqa: E402
import factory_events  # noqa: E402
import generate_provider_assets as generator  # noqa: E402
import validate_specialist_profiles as validator  # noqa: E402

TREES = (ROOT, ASSETS)
PROFILES = (".claude/agents/{}.md", ".github/agents/{}.agent.md")
SPECIALISTS = ("frontend-engineer", "backend-engineer")
TECHNICAL_SKILLS = validator.TECHNICAL_SKILLS
COPILOT_LEAD_LIMIT = 36847  # size in v0.8.0; Feature 028 must not lengthen it (FR-015)


def read(path):
    return path.read_text(encoding="utf-8")


def flat(text):
    return " ".join(text.split())


def tools(text):
    return re.search(r"(?m)^tools: (.*)$", text).group(1)


class SpecialistProfileTests(unittest.TestCase):
    def test_specialists_keep_every_engineer_rule_and_exactly_its_tools(self):
        for pattern in PROFILES:
            engineer = read(ASSETS / pattern.format("engineer"))
            rules = engineer.split("---", 2)[2].split("\n\n")
            for role in SPECIALISTS:
                specialist = read(ASSETS / pattern.format(role))
                with self.subTest(profile=pattern.format(role)):
                    self.assertEqual(tools(specialist), tools(engineer))
                    self.assertIn(f"name: {generator.SPECIALISTS[role][0]}\n", specialist)
                    for rule in rules:
                        self.assertIn(rule.strip().replace("--role engineer --", f"--role {role} --"), specialist)
                    self.assertNotIn("--role engineer --", specialist)

    def test_repository_copies_of_generated_profiles_match_the_package(self):
        for pattern in PROFILES:
            for role in SPECIALISTS:
                with self.subTest(profile=pattern.format(role)):
                    self.assertEqual(read(ROOT / pattern.format(role)), read(ASSETS / pattern.format(role)))

    def test_generation_fails_when_the_engineer_profile_loses_an_expected_line(self):
        with self.assertRaises(ValueError):
            generator.specialist_profile("name: Engineer\ndescription: x\n", "frontend-engineer", "focus")

    def test_focus_sections_stay_short_and_do_not_add_a_gate(self):
        for role in SPECIALISTS:
            focus = read(ROOT / "factory-source/shared/roles" / f"{role}.md")
            with self.subTest(role=role):
                self.assertLessEqual(len(focus), 2000)
                self.assertIn("return", focus)
                self.assertNotRegex(focus.lower(), r"\b(approval|sign-off|gate)\b")

    def test_frontend_implements_the_design_and_backend_protects_data(self):
        frontend = flat(read(ROOT / "factory-source/shared/roles/frontend-engineer.md"))
        backend = flat(read(ROOT / "factory-source/shared/roles/backend-engineer.md"))
        self.assertIn("Build the approved UX design", frontend)
        self.assertIn("do not redesign unrelated areas", frontend)
        self.assertIn("complete the affected user journeys yourself", frontend)
        self.assertIn("Stay within the approved architecture and preserve existing data", backend)
        self.assertIn("check the business rules, the contract and the failures that apply", backend)


class TechnicalSkillTests(unittest.TestCase):
    def test_skills_are_curated_concise_and_state_when_not_to_use_them(self):
        for skill in TECHNICAL_SKILLS:
            text = read(ROOT / "factory-source/shared/skills" / skill / "SKILL.md")
            description = re.search(r"(?m)^description: (.*)$", text).group(1)
            with self.subTest(skill=skill):
                self.assertIn(f"name: {skill}\n", text)
                self.assertLessEqual(len(text), 6000)
                self.assertLessEqual(len(description), 300)
                self.assertIn("Use when", description)
                self.assertIn("Do not use", description)

    def test_every_engineer_is_told_to_load_only_matching_skills(self):
        for tree in TREES:
            for pattern in PROFILES:
                for role in ("engineer", *SPECIALISTS):
                    text = flat(read(tree / pattern.format(role)))
                    with self.subTest(tree=tree.name, profile=pattern.format(role)):
                        self.assertIn("load only the technical skills whose descriptions match the task", text)
                        self.assertIn("none when none fits", text)
                        self.assertIn("the project's own skills prevail over them", text)
                        self.assertIn("skill", tools(read(tree / pattern.format(role))).lower())
                        for skill in TECHNICAL_SKILLS:
                            self.assertIn(f"`{skill}`", text)

    def test_database_and_operations_skills_carry_their_main_safeguards(self):
        for skill, phrases in {
            "factory-postgres": ("CREATE INDEX CONCURRENTLY", "`WITH CHECK`", "may reach another client",
                                 "only inside the transaction that uses it"),
            "factory-orm": ('`undefined` in a filter means "no condition"', "Never run a migration against production yourself",
                            "drops or rewrites stored data to Factory Lead", "**Version 8 and later (`db.orm`)**",
                            "Never pass a request body straight into a create or update"),
            "factory-caching": ("Do not decide permissions, balances, stock or payments from a cached value",
                                "tenant, user or role", "Adding Redis or another new service is an architecture decision",
                                "Return 429 with `Retry-After`"),
            "factory-background-jobs": ("Assume every job can run twice", "only after the database transaction commits",
                                        "Adding a broker is an architecture decision",
                                        "After a timeout the call may have succeeded"),
            "factory-data": ("## MySQL and MariaDB", "`factory-postgres`", "`factory-orm`"),
            "factory-api": ("## Logging and monitoring", "`factory-background-jobs`", "`factory-caching`"),
        }.items():
            text = flat(read(ROOT / "factory-source/shared/skills" / skill / "SKILL.md"))
            for phrase in phrases:
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)

    def test_skills_are_not_preloaded_into_any_profile(self):
        for tree in TREES:
            for path in (*(tree / ".claude/agents").glob("*.md"), *(tree / ".github/agents").glob("*.md")):
                with self.subTest(path=path.name):
                    self.assertNotRegex(read(path).split("---", 2)[1], r"(?m)^skills:")


class EngineerSelectionTests(unittest.TestCase):
    def setUp(self):
        self.handoff = flat(read(ROOT / "factory-source/shared/skills/factory-handoff/SKILL.md"))

    def assert_guidance(self, *phrases):
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.handoff)

    def test_each_representative_case_has_one_assignment(self):
        self.assert_guidance(
            "Factory Lead chooses, without asking the owner",
            "**Engineer**, the default: small changes, ordinary bugs, scripts",
            "full-stack work whose parts are small or tightly coupled",
            "**Frontend Engineer**: substantial work that is mainly what users see or do",
            "**Backend Engineer**: substantial work that is mainly APIs, business rules, stored data",
            "**Both, one after the other**: only when each part is substantial enough to benefit",
            "Send a correction to the Engineer suited to the affected code, within the one consolidated remediation",
            "When it spans both sides, use the general-purpose Engineer",
            "If a specialist is not installed, use Engineer and recommend `specfactory refresh`",
        )

    def test_both_providers_are_told_that_specialists_inherit_the_engineer_model(self):
        self.assert_guidance("a Frontend or Backend Engineer without its own override uses the `engineer` override")

    def test_shared_work_is_sequential_with_a_recorded_contract_and_one_verification(self):
        self.assert_guidance(
            "First record the contract between them",
            "Only one Engineer edits a story's working tree at a time",
            "returns it to Factory Lead, who updates the record before work continues",
            "the last one integrates both parts and runs story verification once",
            "QA and Code Review examine the integrated story, not each part",
        )

    def test_assignments_carry_needed_context_only(self):
        self.assert_guidance("Point to other material by path instead of pasting it",
                             "never leave out something needed for correct work")

    def test_policy_and_every_lead_copy_apply_the_choice(self):
        self.assertIn('"Engineer" means whichever engineering role is assigned',
                      flat(read(ROOT / "factory-source/shared/factory-policy.md")))
        for tree in TREES:
            for pattern in PROFILES:
                text = flat(read(tree / pattern.format("factory-lead")))
                with self.subTest(tree=tree.name, profile=pattern):
                    self.assertIn("only one editing at a time", text)
                    self.assertIn("frontend-engineer, backend-engineer, qa-engineer", text)

    def test_copilot_lead_profile_does_not_grow(self):
        self.assertLessEqual(len(read(ASSETS / ".github/agents/factory-lead.agent.md")), COPILOT_LEAD_LIMIT)


class RegistrationTests(unittest.TestCase):
    def test_new_files_are_managed_and_optional_for_older_installs(self):
        for prefix, pattern, files in ((".github", PROFILES[1], readiness.COPILOT_FILES),
                                       (".claude", PROFILES[0], readiness.CLAUDE_FILES)):
            expected = [pattern.format(role) for role in SPECIALISTS]
            expected += [f"{prefix}/skills/{skill}/SKILL.md" for skill in TECHNICAL_SKILLS]
            for path in expected:
                with self.subTest(path=path):
                    self.assertIn(path, files)
                    self.assertIn(path, readiness.ADDED_AFTER_V0_3_0)
                    self.assertTrue((ASSETS / path).is_file())

    def test_analytics_recognises_the_provider_names_of_the_specialists(self):
        for name, role in (("Frontend Engineer", "frontend-engineer"), ("backend-engineer", "backend-engineer")):
            self.assertEqual(factory_events.normalize_role(name), role)
            self.assertIn(role, factory_events.KNOWN_ROLES)


def event(minute, kind, role=None, **fields):
    return {"id": f"{minute}-{kind}-{role}", "ts": f"2026-12-28T10:{minute:02d}:00.000Z", "session": "s1",
            "provider": "claude", "story": "001-demo/us-001", "type": kind, **({"role": role} if role else {}), **fields}


FULL_STACK = (
    event(0, "story-start"),
    event(1, "dispatch", "backend-engineer", purpose="initial"),
    event(5, "check", "backend-engineer", **{"class": "focused-unit"}, command="npm test -- api", exit=0,
          duration_ms=30000),
    event(11, "return", "backend-engineer", outcome="done"),
    event(9, "dispatch", "frontend-engineer", purpose="initial"),
    event(15, "return", "frontend-engineer", outcome="done"),
    event(16, "dispatch", "engineer", purpose="integration"),
    event(19, "return", "engineer", outcome="done"),
    event(20, "cycle", reason="regression", found_by="qa-engineer"),
    event(21, "cycle", reason="unmet-criterion", found_by="code-reviewer"),
    event(22, "cycle", reason="unmet-criterion", found_by="code-reviewer"),
    event(23, "cycle", reason="unknown"),
    event(24, "dispatch", "frontend-engineer", purpose="remediation"),
    event(26, "return", "frontend-engineer", outcome="fixed"),
)


class EngineeringAnalyticsTests(unittest.TestCase):
    def report(self, events, measures=None):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "events.jsonl"
            path.write_text("\n".join(json.dumps(item) for item in events) + "\n", encoding="utf-8")
            return factory_events.build_report(*factory_events.load_events(path), "001-demo/us-001", "now",
                                               measures=measures)

    def test_roles_purposes_overlap_and_finders_have_exact_values(self):
        measures = {}
        text = self.report(FULL_STACK, measures)
        for line in (
            "Engineering passes: 4; QA passes: 0; Code Review passes: 0; remediation dispatches: 1; "
            "remediation cycles: 4 (source: recorder).",
            "| engineer | 1 | 0 | 1 | 0 | 0 | 3m 00s | unknown |",
            "| frontend-engineer | 2 | 1 | 0 | 1 | 0 | 8m 00s | unknown |",
            "| backend-engineer | 1 | 1 | 0 | 0 | 0 | 10m 00s | 30s |",
            "| All Engineering | 4 | 2 | 1 | 1 | 0 | 21m 00s | 30s (recorded runs only) |",
            "Engineering time: cumulative 21m 00s; with any Engineer active 19m 00s; with two or more Engineers "
            "active 2m 00s. By purpose: implementation 16m 00s; integration 3m 00s; remediation 2m 00s; "
            "other none recorded. Same intervals and sources as B.",
            "Cycles by the role that found the problem: code-reviewer 2; qa-engineer 1; not recorded 1.",
        ):
            with self.subTest(line=line):
                self.assertIn(line, text.splitlines())
        self.assertEqual((measures["engineer"], measures["specialist_engineer"], measures["engineering_time"]),
                         (4, 3, 1260.0))
        self.assertEqual(measures["finders"], {"code-reviewer": 2, "qa-engineer": 1, "not recorded": 1})

    def test_interrupted_engineering_is_not_counted_as_active_time(self):
        events = [dict(item) for item in FULL_STACK]
        events[7]["interrupted"] = "usage-limit"
        text = self.report(events)
        self.assertIn("Engineering time: cumulative 18m 00s;", text)
        self.assertIn("integration unknown", text)
        self.assertIn("| engineer | 1 | 0 | 1 | 0 | 0 | unknown | unknown |", text)

    def test_a_hook_run_without_a_dispatch_adds_time_but_no_dispatch(self):
        text = self.report([event(0, "story-start"),
                            event(1, "hook-agent-start", "backend-engineer", agent="a1", source="hook"),
                            event(4, "hook-agent-stop", "backend-engineer", agent="a1", source="hook")])
        self.assertIn("| backend-engineer | 0 | 0 | 0 | 0 | 0 | 3m 00s | unknown |", text)
        self.assertIn("other 3m 00s", text)

    def test_malformed_purpose_and_finder_do_not_stop_the_report(self):
        text = self.report([event(1, "dispatch", "engineer", purpose=["initial"]), event(2, "return", "engineer"),
                            event(3, "cycle", reason="unknown", found_by={"role": "qa"})])
        self.assertIn("| engineer | 1 | 0 | 0 | 0 | 1 | 1m 00s | unknown |", text)
        self.assertIn("Cycles by the role that found the problem: not recorded 1.", text)

    def test_a_specialist_return_without_checks_is_missing_telemetry_not_zero(self):
        events = [item for item in FULL_STACK if item["type"] != "check" and item.get("role") != "engineer"]
        measures = {}
        self.assertIn("Check telemetry missing", self.report(events, measures))
        self.assertTrue(measures["telemetry_missing"])

    def test_records_without_engineering_or_finders_stay_valid(self):
        measures = {}
        text = self.report([event(0, "story-start"), event(1, "cycle", reason="unknown")], measures)
        self.assertNotIn("| Engineering role |", text)
        self.assertIn("Cycles by the role that found the problem: not recorded 1.", text)
        self.assertIsNone(measures["engineering_time"])
        self.assertIsNone(measures["specialist_engineer"])

    def test_recorder_accepts_integration_and_finder_and_ignores_a_misplaced_finder(self):
        with tempfile.TemporaryDirectory() as folder:
            def tool(*arguments):
                return subprocess.run([sys.executable, str(ROOT / "scripts/factory_events.py"), "--root", folder,
                                       "record", *arguments], capture_output=True, text=True, timeout=60)
            (Path(folder) / "specs/001-demo").mkdir(parents=True)
            tool("story-start", "--story", "001-demo/us-001")
            self.assertNotIn("unknown purpose", tool(
                "dispatch", "--role", "Backend Engineer", "--purpose", "integration").stderr)
            tool("cycle", "--reason", "regression", "--found-by", "QA Engineer")
            misplaced = tool("checkpoint", "--found-by", "qa")
            lines = (Path(folder) / "specs/001-demo/stories/us-001/execution-events.jsonl").read_text(
                encoding="utf-8").splitlines()
            events = [json.loads(line) for line in lines]
            self.assertEqual((events[1]["role"], events[1]["purpose"]), ("backend-engineer", "integration"))
            self.assertEqual(events[2]["found_by"], "qa-engineer")
            self.assertNotIn("found_by", events[3])
            self.assertEqual(misplaced.returncode, 0)
            self.assertIn("--found-by applies only to a cycle", misplaced.stderr)

    def test_summary_shows_specialists_engineering_time_and_finders(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "specs/001-demo/stories/us-001/execution-events.jsonl"
            path.parent.mkdir(parents=True)
            path.write_text("\n".join(json.dumps(item) for item in FULL_STACK) + "\n", encoding="utf-8")
            text = factory_events.build_summary(Path(folder), [path], [], "now")
        self.assertIn("| Specialist Engineering passes (frontend and backend, included above) | 1 | 0 | 3.0 | 3 | 3 |", text)
        self.assertIn("| Engineering time (cumulative, all Engineering roles) | 1 | 0 | 21m 00s | 21m 00s | 21m 00s |", text)
        for label, values in (("Engineering time with any Engineer active", "19m 00s | 19m 00s | 19m 00s"),
                              ("Engineering time with two or more Engineers active", "2m 00s | 2m 00s | 2m 00s"),
                              ("Automated check time run by Engineering", "30s | 30s | 30s"),
                              ("Engineering remediation dispatches", "1.0 | 1 | 1"),
                              ("Integration dispatches", "1.0 | 1 | 1"),
                              ("Integration time", "3m 00s | 3m 00s | 3m 00s")):
            self.assertIn(f"| {label} | 1 | 0 | {values} |", text)
        self.assertIn("Cycles by the role that found the problem: code-reviewer 2; qa-engineer 1; not recorded 1.", text)

    def test_lead_is_told_how_to_record_integration_and_finders(self):
        handoff = flat(read(ROOT / "factory-source/shared/skills/factory-handoff/SKILL.md"))
        self.assertIn("record its dispatch with `--purpose integration`", handoff)
        self.assertIn("Record each remediation cycle with `--found-by <role>`", handoff)
        for tree in TREES:
            for pattern in PROFILES:
                self.assertIn("record cycle --reason <reason> --found-by <role>",
                              flat(read(tree / pattern.format("factory-lead"))))


if __name__ == "__main__":
    unittest.main()
