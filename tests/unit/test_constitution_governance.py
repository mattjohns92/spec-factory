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

    def test_amendment_version_date_and_pending_ratification(self):
        self.assertIn("Version change: 2.3.0 (draft) -> 2.4.0 (draft)", self.constitution)
        self.assertRegex(
            self.constitution,
            r"(?m)^\*\*Version\*\*: 2\.4\.0 \| \*\*Ratified\*\*: "
            r"TODO\(RATIFICATION_DATE\): awaiting explicit product-owner ratification \| "
            r"\*\*Last Amended\*\*: 2026-12-04$",
        )
        self.assertIn("**Status**: Draft for product-owner ratification", self.constitution)
