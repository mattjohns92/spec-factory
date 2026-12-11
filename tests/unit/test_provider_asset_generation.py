import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT / "scripts"))
import generate_provider_assets as generator  # noqa: E402


class ProviderAssetGenerationTests(unittest.TestCase):
    def test_shared_policy_preserves_role_specific_correction_authority(self):
        policy = " ".join(
            (ROOT / "factory-source" / "shared" / "factory-policy.md")
            .read_text(encoding="utf-8")
            .split()
        )

        self.assertIn(
            "Factory Lead may assign routine, in-scope corrections required by approved criteria "
            "or directly blocking implementation or meaningful verification without additional "
            "owner approval.",
            policy,
        )
        self.assertIn(
            "Engineers may implement only those authorized, bounded corrections and must refer "
            "material, out-of-scope, or unassigned work to Factory Lead.",
            policy,
        )
        self.assertIn(
            "Consequential, materially ambiguous, or out-of-scope changes still require explicit "
            "owner approval.",
            policy,
        )

    def test_checked_in_package_assets_match_shared_sources(self):
        canonical = ROOT / "factory-source" / "shared"
        package_root = ROOT / "src" / "specfactory" / "assets"
        expected = generator.rendered_files(canonical)

        for relative, content in expected.items():
            with self.subTest(path=relative):
                self.assertEqual((package_root / relative).read_bytes(), content)

    def test_handoff_skill_uses_provider_native_delegation_in_all_packaged_copies(self):
        canonical = ROOT / "factory-source/shared/skills/factory-handoff/SKILL.md"
        text = canonical.read_text(encoding="utf-8")

        self.assertIn(
            "Use the provider's native delegation mechanism and the runtime's configured model preferences.",
            text,
        )
        self.assertNotIn("Copilot delegation", text)
        for path in (
            ROOT / "src/specfactory/assets/.claude/skills/factory-handoff/SKILL.md",
            ROOT / "src/specfactory/assets/.github/skills/factory-handoff/SKILL.md",
        ):
            with self.subTest(path=path):
                self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_default_generation_only_writes_package_assets_and_matches_sources(self):
        canonical = ROOT / "factory-source" / "shared"
        expected = generator.rendered_files(canonical)
        with tempfile.TemporaryDirectory() as temporary:
            project_root = Path(temporary)
            package_root = project_root / "src" / "specfactory" / "assets"
            for relative in expected:
                root_file = project_root / relative
                root_file.parent.mkdir(parents=True, exist_ok=True)
                root_file.write_bytes(b"existing project file")

            def project_files():
                return {
                    path.relative_to(project_root): path.read_bytes()
                    for path in project_root.rglob("*")
                    if path.is_file() and package_root not in path.parents
                }

            before = project_files()
            with patch.object(generator, "ROOT", project_root), patch.object(
                generator, "SOURCE", canonical
            ):
                self.assertEqual(generator.main([]), 0)

            self.assertEqual(project_files(), before)
            generated = {
                path.relative_to(package_root).as_posix(): path.read_bytes()
                for path in package_root.rglob("*")
                if path.is_file()
            }
            self.assertEqual(set(generated), set(expected))
            for relative, content in expected.items():
                with self.subTest(path=relative):
                    self.assertEqual(generated[relative], content)
