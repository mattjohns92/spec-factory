import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_ASSETS = REPOSITORY_ROOT / "src" / "specfactory" / "assets"
sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))

import validate_specialist_profiles as validator_module  # noqa: E402

VALIDATOR = REPOSITORY_ROOT / "scripts" / "validate_specialist_profiles.py"
PROFILE_PATHS = (
    "factory-lead.agent.md",
    "architect.agent.md",
    "engineer.agent.md",
    "qa-engineer.agent.md",
    "code-reviewer.agent.md",
    "ux-designer.agent.md",
    "frontend-engineer.agent.md",
    "backend-engineer.agent.md",
)
SKILL_NAMES = (
    "factory-handoff", "factory-retro", "factory-session-handoff", "factory-ux-audit",
    "factory-ux-design", "factory-ux-guidelines", "factory-ux-review", "requirements-discovery",
    *validator_module.TECHNICAL_SKILLS,
)
UX_FRONTMATTER = (
    "name: UX Designer\n"
    "description: Designs and reviews usability.\n"
    "include-custom-instructions: true\n"
    "strict-tools-list: true\n"
    'tools: ["read", "grep", "glob", "skill", "playwright/browser_click"]'
)


class SpecialistProfileValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.agent_directory = self.root / ".github" / "agents"
        self.agent_directory.mkdir(parents=True)
        self.claude_agents = self.root / ".claude" / "agents"
        self.claude_agents.mkdir(parents=True)
        for profile_path in PROFILE_PATHS:
            self.write_profile(profile_path)
            self.write_claude_profile(profile_path)
        instruction = self.root / ".github/instructions/software-factory.instructions.md"
        instruction.parent.mkdir(parents=True)
        instruction.write_text(
            '---\napplyTo: "**"\n---\n\n# Shared Software Factory Policy\n',
            encoding="utf-8",
        )
        rule = self.root / ".claude/rules/software-factory.md"
        rule.parent.mkdir(parents=True)
        rule.write_text("# Shared Software Factory Policy\n", encoding="utf-8")
        for provider_root in (self.root / ".github/skills", self.root / ".claude/skills"):
            for name in SKILL_NAMES:
                path = provider_root / name / "SKILL.md"
                path.parent.mkdir(parents=True)
                path.write_text(
                    f"---\nname: {name}\ndescription: Valid test skill.\n---\nBody.\n",
                    encoding="utf-8",
                )

    def tearDown(self):
        self.temporary_directory.cleanup()

    def write_profile(self, profile_path, frontmatter=None):
        if frontmatter is None:
            if profile_path == "code-reviewer.agent.md":
                frontmatter = (
                    "name: Code Reviewer\n"
                    "description: Reviews approved changes.\n"
                    "include-custom-instructions: true\n"
                    "strict-tools-list: true\n"
                    "tools: [read, grep, glob]"
                )
            elif profile_path == "ux-designer.agent.md":
                frontmatter = UX_FRONTMATTER
            else:
                frontmatter = (
                    f"name: {profile_path.removesuffix('.agent.md')}\n"
                    "description: Specialist profile.\n"
                    "include-custom-instructions: true"
                )
        path = self.agent_directory / profile_path
        path.write_text(f"---\n{frontmatter}\n---\nProfile instructions.\n", encoding="utf-8")
        return path

    def write_claude_profile(self, filename, frontmatter=None):
        name = filename.removesuffix(".agent.md")
        if frontmatter is None:
            tools = "Read, Grep, Glob"
            if name in ("factory-lead", "engineer"):
                tools += ", Edit, Write, Bash"
            elif name == "qa-engineer":
                tools += ", Bash"
            if name == "factory-lead":
                tools += ", Task, Skill"
            elif name != "code-reviewer":
                tools += ", Skill"
            frontmatter = f"name: {name}\ndescription: Specialist profile.\ntools: {tools}"
        path = self.claude_agents / f"{name}.md"
        path.write_text(f"---\n{frontmatter}\n---\nProfile instructions.\n", encoding="utf-8")
        return path

    def run_validator(self, root=None):
        return subprocess.run(
            [sys.executable, str(VALIDATOR), "--root", str(root or self.root)],
            cwd=REPOSITORY_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_packaged_profiles_are_valid(self):
        result = self.run_validator(PACKAGE_ASSETS)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("valid", result.stdout.lower())

    def test_packaged_provider_policies_preserve_shared_workflow_boundaries(self):
        policy_paths = {
            "Copilot": PACKAGE_ASSETS
            / ".github"
            / "instructions"
            / "software-factory.instructions.md",
            "Claude Code": PACKAGE_ASSETS
            / ".claude"
            / "rules"
            / "software-factory.md",
        }
        policy_bodies = {}
        for provider, path in policy_paths.items():
            with self.subTest(provider=provider):
                policy = path.read_text(encoding="utf-8")
                self.assertIn("# Shared Software Factory Policy", policy)
                policy_bodies[provider] = policy.split(
                    "# Shared Software Factory Policy", maxsplit=1
                )[1]

        self.assertEqual(policy_bodies["Copilot"], policy_bodies["Claude Code"])
        policy = " ".join(policy_bodies["Copilot"].split())
        required_statements = (
            "The owner is the final authority for project scope and acceptance.",
            "Implement only the assigned current story and its approved tasks.",
            "Stop and return material scope changes, unanswered decisions, denied permissions, "
            "or unsafe actions to Factory Lead.",
            "Do not turn a proposal or silence into owner approval.",
            "Follow the existing owner-approval gates.",
            "Provider choice does not authorize bypassing them or weakening provider-native "
            "permissions.",
            "QA is read-only and reports exact checks, outcomes, skipped checks, and limitations.",
            "Code Review inspects the actual change and evidence without editing files or running "
            "commands.",
            "Correct only authorized in-scope findings. Use the minimum remedy, add relevant "
            "regression coverage, rerun affected checks, and obtain a focused re-review after "
            "corrections; repeat broader QA or review only when the change or its risk justifies "
            "it.",
            "Preserve acceptance checkpoints. Passing checks do not constitute owner acceptance "
            "or authorize starting a later story.",
        )
        for statement in required_statements:
            with self.subTest(statement=statement):
                self.assertIn(statement, policy)

    def test_packaged_provider_roles_preserve_checkpoint_and_review_invariants(self):
        lead_paths = (
            PACKAGE_ASSETS / ".github/agents/factory-lead.agent.md",
            PACKAGE_ASSETS / ".claude/agents/factory-lead.md",
        )
        qa_paths = (
            PACKAGE_ASSETS / ".github/agents/qa-engineer.agent.md",
            PACKAGE_ASSETS / ".claude/agents/qa-engineer.md",
        )
        reviewer_paths = (
            PACKAGE_ASSETS / ".github/agents/code-reviewer.agent.md",
            PACKAGE_ASSETS / ".claude/agents/code-reviewer.md",
        )
        acceptance_checkpoint = (
            "stop until the owner explicitly accepts it before starting the next story."
        )
        required_material_conditions = (
            "if the requirements, plan, or diff is missing, or you could not inspect them, "
            "do not return a pass; report the review as incomplete and name the missing material.",
            "if the approved requirements, plan, or actual diff is missing or could not be inspected, "
            "do not return pass; report the review as incomplete and name the missing material.",
        )
        for path in lead_paths:
            with self.subTest(path=path):
                profile = " ".join(path.read_text(encoding="utf-8").split())
                self.assertIn(acceptance_checkpoint, profile)

        for path in qa_paths:
            with self.subTest(path=path):
                profile = " ".join(path.read_text(encoding="utf-8").split())
                self.assertIn("original reproduction", profile)
                self.assertIn("cannot support a verified verdict", profile)

        claude_qa = " ".join(qa_paths[1].read_text(encoding="utf-8").split())
        self.assertIn(
            "Exercise the original reproduction before reporting a verified verdict",
            claude_qa,
        )

        for path in reviewer_paths:
            with self.subTest(path=path):
                profile = " ".join(path.read_text(encoding="utf-8").split()).lower()
                self.assertTrue(
                    any(condition in profile for condition in required_material_conditions),
                    f"Missing required-material PASS guard in {path}",
                )

    def test_packaged_claude_reviewer_requires_evidence_for_independence_claims(self):
        reviewer = PACKAGE_ASSETS / ".claude/agents/code-reviewer.md"
        profile = " ".join(reviewer.read_text(encoding="utf-8").split())

        self.assertIn(
            "Claim review independence only when runtime evidence confirms both a distinct "
            "delegated context and effective read-only restrictions; otherwise, state what is "
            "known and the limitation without claiming independence.",
            profile,
        )

    def test_role_profiles_make_correction_authority_explicit(self):
        lead_statement = (
            "Assign only authorized, in-scope implementation corrections to Engineer; "
            "do not implement corrections yourself."
        )
        engineer_statement = (
            "Correct confirmed introduced regressions from the current story only when assigned "
            "by Factory Lead, and do so narrowly before story acceptance."
        )
        profile_paths = (
            PACKAGE_ASSETS / ".claude/agents/factory-lead.md",
            PACKAGE_ASSETS / ".github/agents/engineer.agent.md",
        )
        for path in profile_paths:
            with self.subTest(path=path):
                profile = " ".join(path.read_text(encoding="utf-8").split())
                if path.name == "factory-lead.md":
                    self.assertIn(lead_statement, profile)
                    self.assertNotIn("Correct only findings you authorize within scope", profile)
                else:
                    self.assertIn(engineer_statement, profile)

    def test_rejects_claude_reviewer_with_mutating_tools(self):
        self.write_claude_profile(
            "code-reviewer.agent.md",
            "name: Code Reviewer\ndescription: Reviews.\ntools: Read, Grep, Glob, Edit",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn("reviewer tools must contain exactly Read, Grep, and Glob", result.stderr)

    def test_ux_profile_is_optional_but_validated_when_present(self):
        for path in (self.agent_directory / "ux-designer.agent.md", self.claude_agents / "ux-designer.md"):
            path.unlink()
        self.assertEqual(validator_module.validate_profiles(self.root), [])
        (self.claude_agents / "ux-designer.md").write_text("no frontmatter\n", encoding="utf-8")
        self.assertTrue(validator_module.validate_profiles(self.root))

    def test_rejects_unsafe_copilot_ux_tools(self):
        base = "name: UX Designer\ndescription: UX.\ninclude-custom-instructions: true\n"
        strict = base + "strict-tools-list: true\n"
        cases = [
            (strict + f'tools: ["read", "{tool}"]', f"must not grant {tool}")
            for tool in (
                "edit", "write", "execute", "task", "playwright/*", "playwright/browser_evaluate",
                "playwright/browser_run_code_unsafe", "playwright/browser_run_code",
                "playwright/browser_file_upload", "playwright/browser_drop", "other/anything",
            )
        ]
        cases += [
            (strict.rstrip("\n"), "'tools' must be a list of strings"),
            (strict + "tools: read", "'tools' must be a list of strings"),
            (base + 'tools: ["read"]', "'strict-tools-list' must be true"),
        ]
        for frontmatter, expected in cases:
            with self.subTest(frontmatter=frontmatter):
                self.write_profile("ux-designer.agent.md", frontmatter)
                findings = "\n".join(validator_module.validate_profiles(self.root))
                self.assertIn(".github/agents/ux-designer.agent.md: ", findings)
                self.assertIn(expected, findings)

    def test_rejects_unsafe_claude_ux_tools(self):
        base = "name: UX Designer\ndescription: UX.\n"
        cases = [
            (f"{base}tools: Read, {tool}", f"must not grant {tool}")
            for tool in (
                "Edit", "Write", "NotebookEdit", "Bash", "Task", "Agent", "mcp__other__*",
                "mcp__playwright", "mcp__playwright__*", "mcp__playwright__browser_evaluate",
                "mcp__playwright__browser_run_code_unsafe", "mcp__playwright__browser_run_code",
                "mcp__playwright__browser_file_upload", "mcp__playwright__browser_drop",
                "mcp__playwright__browser_unknown",
            )
        ]
        cases += [
            (base.rstrip("\n"), "'tools' must be a non-empty Claude tool list"),
            (base + 'tools: ["Read"]', "'tools' must be a non-empty Claude tool list"),
            # A denylist does not make a whole-server grant acceptable.
            (f"{base}tools: Read, mcp__playwright__*\ndisallowedTools: mcp__playwright__browser_evaluate",
             "must not grant mcp__playwright__*"),
        ]
        for frontmatter, expected in cases:
            with self.subTest(frontmatter=frontmatter):
                self.write_claude_profile("ux-designer.agent.md", frontmatter)
                findings = "\n".join(validator_module.validate_profiles(self.root))
                self.assertIn(".claude/agents/ux-designer.md: ", findings)
                self.assertIn(expected, findings)
        self.write_claude_profile(
            "ux-designer.agent.md", f"{base}tools: Read, Skill, mcp__playwright__browser_click"
        )
        self.assertEqual(validator_module.validate_profiles(self.root), [])

    def test_rejects_ux_profile_fields_that_bypass_the_tool_list(self):
        claude = "name: UX Designer\ndescription: UX.\ntools: Read"
        for field in ("mcpServers: {}", "mcp-servers: {}", "hooks: {}", "permissionMode: bypassPermissions",
                      "memory: project"):
            expected = f"must not set '{field.split(':')[0]}'"
            with self.subTest(field=field):
                self.write_profile("ux-designer.agent.md", f"{UX_FRONTMATTER}\n{field}")
                self.write_claude_profile("ux-designer.agent.md", f"{claude}\n{field}")
                self.assertEqual(validator_module.validate_profiles(self.root), [
                    f".github/agents/ux-designer.agent.md: {expected}",
                    f".claude/agents/ux-designer.md: {expected}",
                ])

    def test_rejects_duplicate_ux_profile_keys(self):
        # The last duplicate wins, so an unsafe earlier line would otherwise pass unnoticed.
        self.write_profile("ux-designer.agent.md", 'tools: ["execute"]\n' + UX_FRONTMATTER)
        self.write_claude_profile(
            "ux-designer.agent.md", "name: UX Designer\ndescription: UX.\ntools: Bash\ntools: Read"
        )
        expected = [
            f"{path}: duplicate frontmatter key 'tools'"
            for path in (".github/agents/ux-designer.agent.md", ".claude/agents/ux-designer.md")
        ]
        self.assertEqual(validator_module.validate_profiles(self.root), expected)
        with mock.patch.object(validator_module, "yaml", None):
            findings = validator_module.validate_profiles(self.root)
        self.assertEqual([finding for finding in findings if "ux-designer" in finding], expected)

    def test_requires_claude_shared_rule_for_project_instruction_inheritance(self):
        (self.root / ".claude/rules/software-factory.md").unlink()

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".claude/rules/software-factory.md", result.stderr)

    def test_valid_fixture_passes(self):
        result = self.run_validator()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("valid", result.stdout.lower())

    def test_reports_multiple_missing_profiles(self):
        for profile_path in ("architect.agent.md", "engineer.agent.md"):
            (self.agent_directory / profile_path).unlink()

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/architect.agent.md", result.stderr)
        self.assertIn(".github/agents/engineer.agent.md", result.stderr)

    def test_reports_malformed_yaml_and_non_mapping_frontmatter(self):
        self.write_profile("factory-lead.agent.md", "name: [unfinished")
        self.write_profile("architect.agent.md", "- a sequence, not a mapping")

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/factory-lead.agent.md", result.stderr)
        self.assertIn(".github/agents/architect.agent.md", result.stderr)

    def test_reports_absent_and_unclosed_frontmatter(self):
        absent_path = self.agent_directory / "factory-lead.agent.md"
        absent_path.write_text("Profile without metadata.\n", encoding="utf-8")
        unclosed_path = self.agent_directory / "architect.agent.md"
        unclosed_path.write_text(
            "---\nname: Architect\ndescription: Specialist profile.\n",
            encoding="utf-8",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/factory-lead.agent.md", result.stderr)
        self.assertIn(".github/agents/architect.agent.md", result.stderr)
        self.assertGreaterEqual(result.stderr.count("frontmatter"), 2)

    def test_rejects_missing_empty_and_wrong_type_required_metadata(self):
        self.write_profile(
            "factory-lead.agent.md",
            "description: Missing name.",
        )
        self.write_profile(
            "architect.agent.md",
            "name: ''\ndescription: Empty name.",
        )
        self.write_profile(
            "engineer.agent.md",
            "name: 42\ndescription: Specialist profile.",
        )
        self.write_profile(
            "qa-engineer.agent.md",
            "name: QA Engineer\ndescription: 42",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        for profile_path in PROFILE_PATHS[:4]:
            self.assertIn(f".github/agents/{profile_path}", result.stderr)

    def test_rejects_missing_and_empty_descriptions(self):
        self.write_profile("architect.agent.md", "name: Architect")
        self.write_profile(
            "engineer.agent.md",
            "name: Engineer\ndescription: ''",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/architect.agent.md", result.stderr)
        self.assertIn(".github/agents/engineer.agent.md", result.stderr)
        self.assertGreaterEqual(result.stderr.count("'description'"), 2)

    def test_rejects_invalid_reviewer_strict_flag_and_additional_tools(self):
        self.write_profile(
            "code-reviewer.agent.md",
            "name: Code Reviewer\n"
            "description: Reviews approved changes.\n"
            "strict-tools-list: false\n"
            "tools: [read, grep, glob, edit]",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/code-reviewer.agent.md", result.stderr)
        self.assertIn("strict-tools-list", result.stderr)
        self.assertIn("tools", result.stderr.lower())

    def test_rejects_missing_reviewer_tools(self):
        self.write_profile(
            "code-reviewer.agent.md",
            "name: Code Reviewer\n"
            "description: Reviews approved changes.\n"
            "strict-tools-list: true",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/code-reviewer.agent.md", result.stderr)
        self.assertIn("tools", result.stderr.lower())

    def test_rejects_non_list_reviewer_tools(self):
        self.write_profile(
            "code-reviewer.agent.md",
            "name: Code Reviewer\n"
            "description: Reviews approved changes.\n"
            "strict-tools-list: true\n"
            "tools: read",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/code-reviewer.agent.md", result.stderr)
        self.assertIn("tools", result.stderr.lower())

    def test_rejects_non_string_reviewer_tool_entries(self):
        self.write_profile(
            "code-reviewer.agent.md",
            "name: Code Reviewer\n"
            "description: Reviews approved changes.\n"
            "strict-tools-list: true\n"
            "tools: [read, 42, glob]",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/code-reviewer.agent.md", result.stderr)
        self.assertIn("every entry in 'tools' must be a string", result.stderr)

    def test_rejects_incomplete_reviewer_tools(self):
        self.write_profile(
            "code-reviewer.agent.md",
            "name: Code Reviewer\n"
            "description: Reviews approved changes.\n"
            "strict-tools-list: true\n"
            "tools: [read, grep]",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/code-reviewer.agent.md", result.stderr)
        self.assertIn("exactly read, grep, and glob", result.stderr)

    def test_rejects_duplicate_reviewer_tools(self):
        self.write_profile(
            "code-reviewer.agent.md",
            "name: Code Reviewer\n"
            "description: Reviews approved changes.\n"
            "strict-tools-list: true\n"
            "tools: [read, grep, glob, read]",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertIn(".github/agents/code-reviewer.agent.md", result.stderr)
        self.assertIn("duplicate", result.stderr.lower())

    def test_invalid_root_returns_usage_error(self):
        result = self.run_validator(self.root / "missing")

        self.assertEqual(result.returncode, 2)
        self.assertTrue(result.stderr)

    def test_existing_directory_without_agent_directory_returns_usage_error(self):
        empty_root = Path(self.temporary_directory.name, "empty-repository")
        empty_root.mkdir()
        result = self.run_validator(empty_root)

        self.assertEqual(result.returncode, 2)
        self.assertIn(".github/agents", result.stderr)


SHIPPED_FILES = tuple(f".github/agents/{name}" for name in PROFILE_PATHS) + (
    ".github/skills/factory-handoff/SKILL.md",
)
UNSUPPORTED = "unsupported frontmatter syntax"
REVIEWER = ".github/agents/code-reviewer.agent.md"


class FallbackParserTests(unittest.TestCase):
    """The built-in frontmatter parser used when PyYAML is not importable."""

    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.root = Path(self.temporary_directory.name)
        (self.root / ".github" / "agents").mkdir(parents=True)
        for name in PROFILE_PATHS:
            self.write_profile(name)
        instruction = self.root / ".github/instructions/software-factory.instructions.md"
        instruction.parent.mkdir(parents=True)
        instruction.write_text('---\napplyTo: "**"\n---\n\n# Shared Software Factory Policy\n', encoding="utf-8")
        for name in SKILL_NAMES:
            skill = self.root / ".github/skills" / name / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text(
                f"---\nname: {name}\ndescription: Skill.\n---\nBody\n",
                encoding="utf-8",
            )

    def write_profile(self, name, frontmatter=None):
        if frontmatter is None:
            if name == "code-reviewer.agent.md":
                frontmatter = (
                    "name: Code Reviewer\n"
                    "description: Reviews approved changes.\n"
                    "include-custom-instructions: true\n"
                    "strict-tools-list: true\n"
                    'tools: ["read", "grep", "glob"]'
                )
            elif name == "ux-designer.agent.md":
                frontmatter = UX_FRONTMATTER
            else:
                frontmatter = (
                    f"name: {name.removesuffix('.agent.md')}\ndescription: Specialist profile.\n"
                    "include-custom-instructions: true"
                )
        path = self.root / ".github" / "agents" / name
        path.write_text(f"---\n{frontmatter}\n---\nBody.\n", encoding="utf-8")

    def fallback_findings(self):
        with mock.patch.object(validator_module, "yaml", None):
            return validator_module.validate_profiles(self.root, providers=("copilot",))

    def parse(self, relative, content, use_yaml):
        findings = []
        if use_yaml:
            metadata = validator_module._frontmatter(content, relative, findings)
        else:
            with mock.patch.object(validator_module, "yaml", None):
                metadata = validator_module._frontmatter(content, relative, findings)
        return metadata, findings

    # parity
    def test_pyyaml_and_fallback_agree_on_all_shipped_files(self):
        if validator_module.yaml is None:
            self.skipTest("PyYAML is not installed; parity cannot be compared")
        for relative in SHIPPED_FILES:
            with self.subTest(relative=relative):
                content = (PACKAGE_ASSETS / relative).read_text(encoding="utf-8")
                with_yaml, yaml_findings = self.parse(relative, content, use_yaml=True)
                without_yaml, fallback_findings = self.parse(relative, content, use_yaml=False)
                self.assertEqual(yaml_findings, [])
                self.assertEqual(fallback_findings, [])
                self.assertIsInstance(with_yaml, dict)
                self.assertEqual(without_yaml, with_yaml)
                self.assertTrue(without_yaml["name"].strip())
                self.assertTrue(without_yaml["description"].strip())

    def test_shipped_profiles_validate_without_pyyaml(self):
        with mock.patch.object(validator_module, "yaml", None):
            findings = validator_module.validate_profiles(PACKAGE_ASSETS)
        self.assertEqual(findings, [])

    def test_fallback_parses_supported_subset(self):
        content = (
            "---\nname: Example\ndescription: 'single quoted'\nflag: true\nother: false\n"
            'tools: ["a", "b"]\nlabel: "double"\n\n---\nBody\n'
        )
        metadata, findings = self.parse("x.md", content, use_yaml=False)
        self.assertEqual(findings, [])
        self.assertEqual(
            metadata,
            {
                "name": "Example",
                "description": "single quoted",
                "flag": True,
                "other": False,
                "tools": ["a", "b"],
                "label": "double",
            },
        )
        if validator_module.yaml is not None:
            self.assertEqual(metadata, self.parse("x.md", content, use_yaml=True)[0])

    PARITY_INPUTS = (
        "off: false",
        "description: Note:",
        "x: 2026-01-01",
        "x: 0x1f",
        "x: 1:30",
        "x: .inf",
        "x: '''''",
        "x: \"a\"\u00a0",
    )

    def test_fallback_keeps_trailing_non_breaking_space_like_pyyaml(self):
        if validator_module.yaml is None:
            self.skipTest("PyYAML is not installed; parity cannot be compared")
        content = "---\nx: a\u00a0\n---\nBody\n"
        expected, _ = self.parse("x.md", content, use_yaml=True)
        actual, _ = self.parse("x.md", content, use_yaml=False)
        self.assertEqual(actual, expected)
        self.assertEqual(actual, {"x": "a\u00a0"})

    def test_fallback_never_returns_a_different_mapping_than_pyyaml(self):
        if validator_module.yaml is None:
            self.skipTest("PyYAML is not installed; parity cannot be compared")
        for frontmatter in self.PARITY_INPUTS:
            with self.subTest(frontmatter=frontmatter):
                content = f"---\n{frontmatter}\n---\nBody\n"
                expected, _ = self.parse("x.md", content, use_yaml=True)
                actual, findings = self.parse("x.md", content, use_yaml=False)
                if actual is None:
                    self.assertTrue(any(UNSUPPORTED in f for f in findings), findings)
                else:
                    self.assertEqual(actual, expected)

    def test_fallback_reports_unsupported_syntax_for_yaml_resolved_values(self):
        inputs = self.PARITY_INPUTS + (
            "On: x", "NULL: x", "y: x", "n: x", "_a: x", "1a: x",
            "x: True", "x: NO", "x: Null", "x: ~",
            "x: 'a''b'", "x: 'a' 'b'", 'x: "a" tail', 'x: "unclosed', "x: 'unclosed",
            'x: "\\ud83d\\ude00"', 'x: "\\x41"', 'x: ["a", 1]', 'x: ["a",]', "x: [a]",
            "x: a #c", "x: a: b", "x: a\tb", "x:\ta", "x: -1", "x: 1.5", "x: 1e3", "x: +1",
            "x: a\x00b",
        )
        for frontmatter in inputs:
            with self.subTest(frontmatter=frontmatter):
                content = f"---\n{frontmatter}\n---\nBody\n"
                metadata, findings = self.parse("x.md", content, use_yaml=False)
                self.assertIsNone(metadata)
                self.assertEqual(len(findings), 1, findings)
                self.assertIn(UNSUPPORTED, findings[0])

    def test_fallback_still_reports_missing_delimiters(self):
        metadata, findings = self.parse("x.md", "name: x\n", use_yaml=False)
        self.assertIsNone(metadata)
        self.assertIn("opening delimiter", findings[0])
        metadata, findings = self.parse("x.md", "---\nname: x\n", use_yaml=False)
        self.assertIsNone(metadata)
        self.assertIn("closing delimiter", findings[0])

    # unsupported syntax
    def test_fallback_rejects_unsupported_syntax(self):
        cases = {
            "block list": 'name: X\ndescription: d\ntools:\n  - "read"\n  - "grep"',
            "nested mapping": "name: X\ndescription: d\nextra:\n  inner: value",
            "comment line": "# a comment\nname: X\ndescription: d",
            "indented comment": "name: X\n  # a comment\ndescription: d",
            "block scalar": "name: X\ndescription: |\n  folded text",
            "flow mapping": "name: X\ndescription: {a: b}",
            "anchor": "name: X\ndescription: &anchor d",
            "yaml null word": "name: X\ndescription: null",
            "unquoted list items": "name: X\ndescription: d\ntools: [read, grep]",
            "number scalar": "name: 42\ndescription: d",
            "bare key": "name: X\ndescription: d\nnovalue",
        }
        for label, frontmatter in cases.items():
            with self.subTest(case=label):
                path = self.root / ".github" / "agents" / "factory-lead.agent.md"
                path.write_text(f"---\n{frontmatter}\n---\nBody\n", encoding="utf-8")
                findings = self.fallback_findings()
                matching = [f for f in findings if "factory-lead.agent.md" in f]
                self.assertEqual(len(matching), 1, findings)
                self.assertIn(UNSUPPORTED, matching[0])
                self.assertIn("install PyYAML", matching[0])

    def test_inline_agent_hooks_flow_mapping_parses_identically_with_and_without_pyyaml(self):
        lead = ('---\nname: Factory Lead\ndescription: Coordinates work.\n'
                'hooks: {"PreToolUse": [{"type": "command", "command": "example", "timeout": 10}]}\n'
                '---\nBody\n')
        with_yaml, findings_yaml = self.parse(".github/agents/factory-lead.agent.md", lead, use_yaml=True)
        without, findings_fallback = self.parse(".github/agents/factory-lead.agent.md", lead, use_yaml=False)
        self.assertEqual((findings_yaml, findings_fallback), ([], []))
        self.assertEqual(with_yaml, without)
        self.assertEqual(without["hooks"]["PreToolUse"][0]["timeout"], 10)

    def test_malformed_or_non_json_flow_mappings_are_unsupported_in_the_fallback(self):
        for line in ('hooks: {"a": }', "hooks: {a: 1}", 'hooks: {"a": 1.5}', 'hooks: {"a": true}', 'hooks: {"a": null}'):
            with self.subTest(line=line):
                _, findings = self.parse("x.agent.md", f"---\nname: X\ndescription: Y\n{line}\n---\n", use_yaml=False)
                self.assertTrue(any(UNSUPPORTED in finding for finding in findings), findings)

    def test_unsupported_syntax_never_passes_silently(self):
        self.write_profile("architect.agent.md", "name: A\n# comment\ndescription: d")
        findings = self.fallback_findings()
        self.assertTrue(any(UNSUPPORTED in finding for finding in findings), findings)
        with mock.patch.object(validator_module, "yaml", None), \
                mock.patch("sys.stderr", new=io.StringIO()):
            exit_code = validator_module.main(["--root", str(self.root)])
        self.assertEqual(exit_code, 1)

    def test_cli_with_fallback_reports_unsupported_syntax_to_stderr(self):
        self.write_profile("architect.agent.md", "name: A\ndescription: d\ntools:\n  - read")
        stderr = io.StringIO()
        with mock.patch.object(validator_module, "yaml", None), \
                mock.patch("sys.stderr", new=stderr):
            exit_code = validator_module.main(["--root", str(self.root)])
        self.assertEqual(exit_code, 1)
        self.assertIn(".github/agents/architect.agent.md", stderr.getvalue())
        self.assertIn(UNSUPPORTED, stderr.getvalue())

    # reviewer tool restrictions without PyYAML
    def reviewer(self, tools, strict="true"):
        lines = ["name: Code Reviewer", "description: Reviews approved changes."]
        lines.append("include-custom-instructions: true")
        if strict is not None:
            lines.append(f"strict-tools-list: {strict}")
        if tools is not None:
            lines.append(f"tools: {tools}")
        self.write_profile("code-reviewer.agent.md", "\n".join(lines))
        return [f for f in self.fallback_findings() if REVIEWER in f]

    def test_fallback_accepts_exact_reviewer_tools_in_any_order(self):
        self.assertEqual(self.reviewer('["read", "grep", "glob"]'), [])
        self.assertEqual(self.reviewer('["glob", "read", "grep"]'), [])

    def test_fallback_rejects_extra_reviewer_tool(self):
        findings = self.reviewer('["read", "grep", "glob", "edit"]')
        self.assertTrue(any("exactly read, grep, and glob" in f for f in findings), findings)

    def test_fallback_rejects_incomplete_reviewer_tools(self):
        findings = self.reviewer('["read", "grep"]')
        self.assertTrue(any("exactly read, grep, and glob" in f for f in findings), findings)

    def test_fallback_rejects_duplicate_reviewer_tools(self):
        findings = self.reviewer('["read", "grep", "glob", "read"]')
        self.assertTrue(any("duplicate" in f.lower() for f in findings), findings)

    def test_fallback_rejects_non_string_reviewer_tool_entries(self):
        # Inline lists may hold only double-quoted strings; anything else is unsupported syntax.
        findings = self.reviewer('["read", 42, "glob"]')
        self.assertTrue(any(UNSUPPORTED in f for f in findings), findings)

    def test_fallback_rejects_non_list_and_missing_reviewer_tools(self):
        findings = self.reviewer("read")
        self.assertTrue(any("'tools' must be a list" in f for f in findings), findings)
        findings = self.reviewer(None)
        self.assertTrue(any("'tools' must be a list" in f for f in findings), findings)

    def test_fallback_enforces_strict_tools_list(self):
        for strict in ("false", None):
            with self.subTest(strict=strict):
                findings = self.reviewer('["read", "grep", "glob"]', strict=strict)
                self.assertTrue(any("'strict-tools-list' must be true" in f for f in findings), findings)

    def test_fallback_still_requires_name_and_description(self):
        self.write_profile("architect.agent.md", "description: Missing name.")
        self.write_profile("engineer.agent.md", 'name: ""\ndescription: Empty name.')
        findings = self.fallback_findings()
        self.assertTrue(any("architect.agent.md" in f and "'name'" in f for f in findings), findings)
        self.assertTrue(any("engineer.agent.md" in f and "'name'" in f for f in findings), findings)

    def test_pyyaml_behavior_unchanged_when_available(self):
        if validator_module.yaml is None:
            self.skipTest("PyYAML is not installed")
        self.write_profile(
            "code-reviewer.agent.md",
            "name: Code Reviewer\ndescription: Reviews.\nstrict-tools-list: true\n"
            "include-custom-instructions: true\n"
            "tools:\n  - read\n  - grep\n  - glob",
        )
        self.assertEqual(validator_module.validate_profiles(self.root, providers=("copilot",)), [])
        self.assertTrue(any(UNSUPPORTED in f for f in self.fallback_findings()))


if __name__ == "__main__":
    unittest.main()
