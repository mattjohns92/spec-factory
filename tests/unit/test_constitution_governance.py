import unittest
from pathlib import Path


CONSTITUTION = Path(__file__).resolve().parents[2] / ".specify/memory/constitution.md"


class ConstitutionGovernanceTests(unittest.TestCase):
    def setUp(self):
        self.constitution = CONSTITUTION.read_text(encoding="utf-8")
        self.policy = " ".join(self.constitution.split()).lower()

    def test_external_fixture_is_not_required(self):
        self.assertNotIn("`specfactory_test_project`", self.policy)
        self.assertNotIn("standard baseline for feature quickstart acceptance", self.policy)

    def test_readiness_does_not_replace_owner_acceptance(self):
        self.assertIn(
            "automated readiness preparation is not product-owner acceptance",
            self.policy,
        )
        self.assertIn("must wait for explicit product-owner acceptance", self.policy)
        self.assertIn("must not start the next story on that basis", self.policy)

    def test_live_factory_workflow_tests_use_repository_test_app(self):
        self.assertIn(
            "live testing of spec factory behavior must use the repository-local app "
            "in `test-app/` as its target",
            self.policy,
        )

    def test_amendment_version_dates_and_ratification(self):
        self.assertIn("Version change: 3.0.0 (ratified) -> 3.1.0 (ratified)", self.constitution)
        self.assertRegex(
            self.constitution,
            r"(?m)^\*\*Version\*\*: 3\.1\.0 \| \*\*Ratified\*\*: 2026-12-13 \| "
            r"\*\*Last Amended\*\*: 2026-12-13$",
        )
        self.assertIn(
            "**Status**: Ratified by the product owner", self.constitution
        )
        self.assertNotIn("TODO(RATIFICATION_DATE)", self.constitution)
        normalized = " ".join(self.constitution.split())
        for phrase in (
            "9. Before the owner accepts the active story",
            "classify each owner-requested adjustment itself by its actual and cumulative impact",
            "amending that story's existing Spec Kit artifacts, not by creating a separate feature",
            "substantial independent functionality uses the normal new-feature process",
            "Refinement never replaces explicit story acceptance",
            "changes the approved plan's approach",
            "requires a new consequential risk, cost, permission or action under II.5",
            "raises its risk tier",
            "draws in another story's scope",
            "another II.4 or II.7 condition applies",
            "the refined story returns for explicit acceptance",
            "acceptance given together with a requested change is treated as a refinement before "
            "acceptance",
            "an adjustment requested after acceptance is new work",
        ):
            self.assertIn(phrase, normalized)
