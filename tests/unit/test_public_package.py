import re
import sys
import tomllib
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = REPOSITORY_ROOT
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import specfactory  # noqa: E402
from specfactory import bundle  # noqa: E402

PACKAGE = PROJECT_ROOT / "src" / "specfactory"
ASSETS = PACKAGE / "assets"
CODE_FILES = ("__init__.py", "__main__.py", "bundle.py", "cli.py", "refresh.py", "project_setup.py", "update.py")
COPILOT_ADAPTERS = {
    ".github/agents/factory-lead.agent.md",
    ".github/agents/architect.agent.md",
    ".github/agents/engineer.agent.md",
    ".github/agents/qa-engineer.agent.md",
    ".github/agents/ux-designer.agent.md",
    ".github/agents/frontend-engineer.agent.md",
    ".github/agents/backend-engineer.agent.md",
    ".github/agents/code-reviewer.agent.md",
}
CLAUDE_ADAPTERS = {
    ".claude/agents/factory-lead.md",
    ".claude/agents/architect.md",
    ".claude/agents/engineer.md",
    ".claude/agents/qa-engineer.md",
    ".claude/agents/ux-designer.md",
    ".claude/agents/frontend-engineer.md",
    ".claude/agents/backend-engineer.md",
    ".claude/agents/code-reviewer.md",
}
GENERATED_SHARED_OUTPUTS = {
    ".github/instructions/software-factory.instructions.md",
    ".github/skills/factory-handoff/SKILL.md",
    ".github/skills/factory-retro/SKILL.md",
    ".github/skills/factory-session-handoff/SKILL.md",
    ".github/skills/factory-ux-audit/SKILL.md",
    ".github/skills/factory-ux-design/SKILL.md",
    ".github/skills/factory-ux-guidelines/SKILL.md",
    ".github/skills/factory-ux-review/SKILL.md",
    ".github/skills/factory-api/SKILL.md",
    ".github/skills/factory-background-jobs/SKILL.md",
    ".github/skills/factory-browser-testing/SKILL.md",
    ".github/skills/factory-caching/SKILL.md",
    ".github/skills/factory-data/SKILL.md",
    ".github/skills/factory-orm/SKILL.md",
    ".github/skills/factory-postgres/SKILL.md",
    ".github/skills/factory-python/SKILL.md",
    ".github/skills/factory-react/SKILL.md",
    ".github/skills/factory-typescript/SKILL.md",
    ".github/skills/factory-web-ui/SKILL.md",
    ".github/skills/requirements-discovery/SKILL.md",
    ".claude/rules/software-factory.md",
    ".claude/skills/factory-handoff/SKILL.md",
    ".claude/skills/factory-retro/SKILL.md",
    ".claude/skills/factory-session-handoff/SKILL.md",
    ".claude/skills/factory-ux-audit/SKILL.md",
    ".claude/skills/factory-ux-design/SKILL.md",
    ".claude/skills/factory-ux-guidelines/SKILL.md",
    ".claude/skills/factory-ux-review/SKILL.md",
    ".claude/skills/factory-api/SKILL.md",
    ".claude/skills/factory-background-jobs/SKILL.md",
    ".claude/skills/factory-browser-testing/SKILL.md",
    ".claude/skills/factory-caching/SKILL.md",
    ".claude/skills/factory-data/SKILL.md",
    ".claude/skills/factory-orm/SKILL.md",
    ".claude/skills/factory-postgres/SKILL.md",
    ".claude/skills/factory-python/SKILL.md",
    ".claude/skills/factory-react/SKILL.md",
    ".claude/skills/factory-typescript/SKILL.md",
    ".claude/skills/factory-web-ui/SKILL.md",
    ".claude/skills/requirements-discovery/SKILL.md",
}
# Source files that the bundled copies must match (the accepted, tested originals).
SOURCE_FOR_ASSET = {
    name: REPOSITORY_ROOT / name
    for name in bundle.BUNDLED_ASSETS
    if name != "BUNDLE_VERSION"
    and name not in COPILOT_ADAPTERS
    and name not in CLAUDE_ADAPTERS
    and name not in GENERATED_SHARED_OUTPUTS
}
FORBIDDEN = re.compile(
    r"software_factory|\.specify|(^|/)specs(/|$)|(^|/)tests?(/|$)|\.factory|model-preferences|"
    r"policy|sandbox|settings\.local|run_engineer|speckit|\.git(/|$)|(^|/)dist(/|$)",
    re.IGNORECASE,
)


def lf(data):
    return data.replace(b"\r\n", b"\n")


def load_pyproject():
    with open(PROJECT_ROOT / "pyproject.toml", "rb") as handle:
        return tomllib.load(handle)


def disk_assets():
    return sorted(
        path.relative_to(ASSETS).as_posix()
        for path in ASSETS.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    )


class BundledAssetTests(unittest.TestCase):
    def test_every_required_asset_is_present(self):
        self.assertEqual(bundle.missing_assets(ASSETS), [])

    def test_disk_matches_the_explicit_asset_list_exactly(self):
        self.assertEqual(disk_assets(), sorted(bundle.BUNDLED_ASSETS))

    def test_bundled_copies_match_the_accepted_sources(self):
        for relative, source in SOURCE_FOR_ASSET.items():
            with self.subTest(asset=relative):
                self.assertEqual(lf((ASSETS / relative).read_bytes()), lf(source.read_bytes()))

    def test_managed_files_of_the_engine_are_all_bundled(self):
        engine = bundle.load_script("install_factory")
        for relative in engine.MANAGED_FILES:
            self.assertIn(relative, bundle.BUNDLED_ASSETS)

    def test_exactly_the_engine_and_its_helpers_are_bundled_as_scripts(self):
        scripts = sorted(name for name in bundle.BUNDLED_ASSETS if name.startswith("scripts/"))
        self.assertEqual(
            scripts,
            [
                "scripts/check_factory_readiness.py",
                "scripts/factory_events.py",
                "scripts/install_factory.py",
                "scripts/specialist_models.py",
                "scripts/upgrade_factory.py",
                "scripts/validate_specialist_profiles.py",
            ],
        )

    def test_forbidden_content_is_absent_from_the_asset_list(self):
        for relative in bundle.BUNDLED_ASSETS:
            with self.subTest(asset=relative):
                self.assertIsNone(FORBIDDEN.search(relative))
        # Only the approved provider asset roots are permitted.
        for relative in bundle.BUNDLED_ASSETS:
            first = relative.split("/")[0]
            if first.startswith("."):
                self.assertIn(first, {".github", ".claude"})

    def test_github_assets_are_exactly_the_profiles_instruction_and_skills(self):
        github = sorted(name for name in bundle.BUNDLED_ASSETS if name.startswith(".github/"))
        self.assertEqual(
            github,
            [
                ".github/agents/architect.agent.md",
                ".github/agents/backend-engineer.agent.md",
                ".github/agents/code-reviewer.agent.md",
                ".github/agents/engineer.agent.md",
                ".github/agents/factory-lead.agent.md",
                ".github/agents/frontend-engineer.agent.md",
                ".github/agents/qa-engineer.agent.md",
                ".github/agents/ux-designer.agent.md",
                ".github/hooks/factory-analytics.json",
                ".github/instructions/software-factory.instructions.md",
                ".github/skills/factory-api/SKILL.md",
                ".github/skills/factory-background-jobs/SKILL.md",
                ".github/skills/factory-browser-testing/SKILL.md",
                ".github/skills/factory-caching/SKILL.md",
                ".github/skills/factory-data/SKILL.md",
                ".github/skills/factory-handoff/SKILL.md",
                ".github/skills/factory-orm/SKILL.md",
                ".github/skills/factory-postgres/SKILL.md",
                ".github/skills/factory-python/SKILL.md",
                ".github/skills/factory-react/SKILL.md",
                ".github/skills/factory-retro/SKILL.md",
                ".github/skills/factory-session-handoff/SKILL.md",
                ".github/skills/factory-typescript/SKILL.md",
                ".github/skills/factory-ux-audit/SKILL.md",
                ".github/skills/factory-ux-design/SKILL.md",
                ".github/skills/factory-ux-guidelines/SKILL.md",
                ".github/skills/factory-ux-review/SKILL.md",
                ".github/skills/factory-web-ui/SKILL.md",
                ".github/skills/requirements-discovery/SKILL.md",
            ],
        )

    def test_claude_assets_are_exactly_the_agents_rule_and_skills(self):
        claude = sorted(name for name in bundle.BUNDLED_ASSETS if name.startswith(".claude/"))
        self.assertEqual(
            claude,
            [
                ".claude/agents/architect.md",
                ".claude/agents/backend-engineer.md",
                ".claude/agents/code-reviewer.md",
                ".claude/agents/engineer.md",
                ".claude/agents/factory-lead.md",
                ".claude/agents/frontend-engineer.md",
                ".claude/agents/qa-engineer.md",
                ".claude/agents/ux-designer.md",
                ".claude/rules/software-factory.md",
                ".claude/skills/factory-api/SKILL.md",
                ".claude/skills/factory-background-jobs/SKILL.md",
                ".claude/skills/factory-browser-testing/SKILL.md",
                ".claude/skills/factory-caching/SKILL.md",
                ".claude/skills/factory-data/SKILL.md",
                ".claude/skills/factory-handoff/SKILL.md",
                ".claude/skills/factory-orm/SKILL.md",
                ".claude/skills/factory-postgres/SKILL.md",
                ".claude/skills/factory-python/SKILL.md",
                ".claude/skills/factory-react/SKILL.md",
                ".claude/skills/factory-retro/SKILL.md",
                ".claude/skills/factory-session-handoff/SKILL.md",
                ".claude/skills/factory-typescript/SKILL.md",
                ".claude/skills/factory-ux-audit/SKILL.md",
                ".claude/skills/factory-ux-design/SKILL.md",
                ".claude/skills/factory-ux-guidelines/SKILL.md",
                ".claude/skills/factory-ux-review/SKILL.md",
                ".claude/skills/factory-web-ui/SKILL.md",
                ".claude/skills/requirements-discovery/SKILL.md",
            ],
        )

    def test_copilot_profiles_inherit_shared_policy_without_duplicate_clauses(self):
        duplicated_clauses = (
            "Implement only the assigned current story and its approved tasks.",
            "Never treat silence as owner acceptance",
            "Preserve existing work and user configuration.",
            "By default, present the checkpoint and wait for explicit owner acceptance",
            "create a parallel task tracker",
            "authorize scope expansion",
            "Report only files inspected and evidence actually gathered.",
        )
        for relative in (
            ".github/agents/factory-lead.agent.md",
            ".github/agents/architect.agent.md",
            ".github/agents/engineer.agent.md",
            ".github/agents/qa-engineer.agent.md",
            ".github/agents/ux-designer.agent.md",
            ".github/agents/frontend-engineer.agent.md",
            ".github/agents/backend-engineer.agent.md",
            ".github/agents/code-reviewer.agent.md",
        ):
            with self.subTest(profile=relative):
                content = (ASSETS / relative).read_text(encoding="utf-8")
                self.assertIn("include-custom-instructions: true", content)
                self.assertIn("Follow the shared Factory policy inherited through project instructions.", content)
                for clause in duplicated_clauses:
                    self.assertNotIn(clause, content)

    def test_no_model_ids_or_personal_data_are_bundled(self):
        pattern = re.compile(rb"claude-|gpt-|gemini-|sonnet|haiku|opus", re.IGNORECASE)
        for relative in bundle.BUNDLED_ASSETS:
            with self.subTest(asset=relative):
                self.assertIsNone(pattern.search((ASSETS / relative).read_bytes()))
        self.assertFalse((ASSETS / ".factory").exists())

    def test_bundle_version_marker_matches_the_package_version(self):
        version = load_pyproject()["project"]["version"]
        self.assertEqual(specfactory.__version__, version)
        self.assertEqual((ASSETS / "BUNDLE_VERSION").read_text(encoding="utf-8"), f"specfactory-{version}\n")

    def test_bundled_engine_records_the_bundle_version_instead_of_querying_git(self):
        engine = bundle.load_script("install_factory")

        def runner(*_args, **_kwargs):
            raise AssertionError("git must not be queried for a bundled asset root")

        self.assertEqual(engine._source_revision(runner), f"specfactory-{specfactory.__version__}")
        self.assertEqual(engine.SOURCE_ROOT, ASSETS)

    def test_loading_bundled_scripts_writes_no_bytecode(self):
        bundle.load_script("check_factory_readiness")
        bundle.load_script("specialist_models")
        self.assertEqual(list(ASSETS.rglob("__pycache__")), [])


class EngineFallbackTests(unittest.TestCase):
    def test_checkout_engine_without_marker_still_uses_git_revision(self):
        sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))
        try:
            import install_factory as checkout_engine
        finally:
            sys.path.pop(0)
        self.assertFalse(checkout_engine.BUNDLE_VERSION_FILE.exists())
        calls = []

        def runner(arguments, cwd=None, timeout=None):
            calls.append(list(arguments))
            raise OSError("no git")

        self.assertEqual(checkout_engine._source_revision(runner), "unknown")
        self.assertTrue(calls and calls[0][-2:] == ["rev-parse", "HEAD"])


class DistributionMetadataTests(unittest.TestCase):
    def test_only_the_specfactory_entry_point_is_declared(self):
        scripts = load_pyproject()["project"]["scripts"]
        self.assertEqual(scripts, {"specfactory": "specfactory.cli:main"})
        self.assertNotIn("factory", scripts)

    def test_the_module_for_the_entry_point_exists(self):
        from specfactory import cli

        self.assertTrue(callable(cli.main))

    def test_name_python_and_dependencies(self):
        project = load_pyproject()["project"]
        self.assertEqual(project["name"], "specfactory")
        self.assertEqual(project["requires-python"], ">=3.11")
        self.assertEqual(project["dependencies"], [])
        self.assertEqual(project["readme"], "README.md")
        self.assertEqual(project["license"], "MIT")
        self.assertEqual(project["license-files"], ["LICENSE"])
        self.assertNotIn("urls", project)

    def test_root_project_is_the_public_specfactory_package(self):
        root = load_pyproject()["project"]
        self.assertEqual(root["name"], "specfactory")
        self.assertEqual(root["scripts"], {"specfactory": "specfactory.cli:main"})

    def test_wheel_and_sdist_allowlists_are_explicit_and_complete(self):
        retro_skill = "src/specfactory/assets/.github/skills/factory-retro/SKILL.md"
        targets = load_pyproject()["tool"]["hatch"]["build"]["targets"]
        self.assertIn(".gitignore", targets["sdist"]["only-include"])
        expected = sorted(
            [f"src/specfactory/{name}" for name in CODE_FILES]
            + [f"src/specfactory/assets/{name}" for name in bundle.BUNDLED_ASSETS]
        )
        self.assertEqual(sorted(targets["wheel"]["only-include"]), expected)
        self.assertEqual(
            sorted(targets["sdist"]["only-include"]),
            sorted(expected + [".gitignore", "pyproject.toml", "README.md", "build-constraints.txt", "LICENSE"]),
        )
        self.assertEqual(targets["wheel"]["sources"], ["src"])
        self.assertIn(retro_skill, expected)
        for path in expected:
            with self.subTest(path=path):
                self.assertTrue((PROJECT_ROOT / path).is_file())
                self.assertIsNone(FORBIDDEN.search(path.replace("src/specfactory/assets/.github", "")))

    def test_package_directory_holds_only_allowlisted_files(self):
        found = sorted(
            path.relative_to(PACKAGE).as_posix()
            for path in PACKAGE.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts
        )
        self.assertEqual(
            found, sorted(list(CODE_FILES) + [f"assets/{name}" for name in bundle.BUNDLED_ASSETS])
        )

    def test_interactive_product_is_not_nested_under_a_distribution_directory(self):
        self.assertFalse((PROJECT_ROOT / "distributions" / "interactive").exists())
        self.assertTrue((PROJECT_ROOT / "scripts" / "install_factory.py").is_file())
        self.assertTrue((PROJECT_ROOT / "tests" / "unit" / "test_installer.py").is_file())

    def test_release_readme_uses_the_versioned_github_wheel(self):
        readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
        version = load_pyproject()["project"]["version"]
        install = readme.split("### Install\n", 1)[1].split("### Multi-Repository", 1)[0]
        workspace = readme.split("### Multi-Repository VS Code Workspaces\n", 1)[1].split(
            "### Refreshing an Existing Installation", 1
        )[0]
        refresh = readme.split("### Refreshing an Existing Installation\n", 1)[1].split(
            "### Upgrading an Existing Installation", 1
        )[0]
        self.assertIn(f"Once v{version} is published", install)
        self.assertIn("If using the previously published v0.1.8 wheel", install)
        self.assertIn(f"Once v{version} is published", workspace)
        self.assertIn("For the previously published v0.1.8 wheel", workspace)
        self.assertIn("it does not include Requirements Discovery", install)
        for section in (install, workspace):
            for wheel_version in (version, "0.1.8"):
                wheel = (
                    f'https://github.com/mattjohns92/spec-factory/releases/download/v{wheel_version}/'
                    f'specfactory-{wheel_version}-py3-none-any.whl'
                )
                commands = [line for line in section.splitlines() if wheel in line]
                self.assertEqual(len(commands), 2)
                self.assertTrue(all('uvx --from "' in line for line in commands))
                self.assertTrue(any("specfactory init" in line and "--dry-run" in line for line in commands))
                self.assertTrue(any("specfactory init" in line and "--dry-run" not in line for line in commands))
                notice = "Once v" if wheel_version == version else "previously published v0.1.8"
                self.assertLess(section.index(notice), section.index(wheel))
                if section == workspace:
                    self.assertTrue(all("--workspace" in line and "--target" in line for line in commands))
        candidate_wheel = (
            f'https://github.com/mattjohns92/spec-factory/releases/download/v{version}/'
            f'specfactory-{version}-py3-none-any.whl'
        )
        self.assertIn(f"Once v{version} is published", refresh)
        self.assertLess(refresh.index(f"Once v{version} is published"), refresh.index(candidate_wheel))
        self.assertIn(f'uvx --from "{candidate_wheel}" specfactory refresh --workspace', refresh)
        self.assertIn("For a Git repository, omit `--workspace`", refresh)
        self.assertEqual(
            set(re.findall(
                r"releases/download/v(\d+\.\d+\.\d+)/specfactory-(\d+\.\d+\.\d+)-py3-none-any\.whl",
                readme,
            )),
            {(version, version), ("0.1.8", "0.1.8")},
        )

    def test_approved_license_is_packaged_but_internal_release_checklist_is_not(self):
        targets = load_pyproject()["tool"]["hatch"]["build"]["targets"]
        self.assertIn("LICENSE", targets["sdist"]["only-include"])
        for target in ("wheel", "sdist"):
            self.assertNotIn("RELEASE.md", targets[target]["only-include"])


if __name__ == "__main__":
    unittest.main()
