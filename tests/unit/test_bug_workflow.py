"""Instruction and asset checks, not evidence of live specialist behavior."""

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LEAD = ".github/agents/factory-lead.agent.md"
ENGINEER = ".github/agents/engineer.agent.md"
QA = ".github/agents/qa-engineer.agent.md"
HANDOFF = ".github/skills/factory-handoff/SKILL.md"


def guidance(path):
    return (ROOT / path).read_text(encoding="utf-8")


class BugWorkflowInstructions(unittest.TestCase):
    def assert_phrases(self, path, phrases):
        text = guidance(path)
        for phrase in phrases:
            with self.subTest(path=path, phrase=phrase):
                self.assertIn(phrase, text)

    def test_route_and_official_process(self):
        self.assert_phrases(LEAD, (
            "ordinary language", "routine bug", "feature specification or plan",
            "official bug extension", "assessment.md", "fix.md", "test.md",
            "Engineer", "QA Engineer", "Code Reviewer", "native Copilot delegation",
        ))
        for path in (ENGINEER, "src/specfactory/assets/" + ENGINEER):
            self.assert_phrases(path, (
                "official bug assessment", "official fix", "original reproduction",
                "regression", "unreproduced",
            ))

    def test_read_only_qa_and_faithful_report(self):
        tools = guidance(QA).split("---", 2)[1]
        self.assertNotIn('"edit"', tools)
        for path in (QA, "src/specfactory/assets/" + QA):
            self.assert_phrases(path, (
                "official bug-test", "do not write", "verdict", "commands", "limitations",
                "original reproduction", "implementation state",
            ))
        self.assert_phrases(LEAD, (
            "Lead writes", "official-format `test.md`", "QA's actual", "verifier",
            "report writer", "missing or inconsistent evidence", "partial",
        ))

    def test_risk_missing_evidence_and_prerequisite_blockers(self):
        self.assert_phrases(LEAD, (
            "high-risk", "destructive", "materially ambiguous", "explicit owner approval",
            "essential missing evidence", "unreproduced", "unavailable",
            "denied", "silently install",
        ))
        self.assert_phrases(ENGINEER, (
            "explicit owner approval", "denied", "unavailable", "essential missing evidence",
        ))

    def test_approved_fix_is_delegated_and_blockers_are_not_bypassed(self):
        for path in (LEAD, "src/specfactory/assets/" + LEAD):
            self.assert_phrases(path, (
                "Delegate a straightforward, low-risk correction within scope to Engineer using the official fix process",
                "obtain explicit owner approval; absent or declined approval stops that work",
                "After approval, delegate the authorized scoped correction to Engineer using the official fix process",
                "If Engineer cannot safely complete the correction, coordinate safe bounded Engineer continuation within the authorized scope or report the blocker",
                "Lead must not apply the correction, even with disclosure",
                "Respect official process refusals and native permissions; do not bypass a skill or permission refusal, or retry a denied action through another tool or specialist",
            ))

    def test_linked_retries_and_current_evidence(self):
        self.assert_phrases(LEAD, (
            "non-negative", "default two correction attempts", "invalid",
            "three automatic cycles per failure category", "fresh unique slug",
            "original bug", "preceding attempt", "preserve prior reports",
            "specific operation", "stale", "relevant untracked files",
            "repeat affected checks", "focused re-review", "escalate",
        ))
        self.assert_phrases(HANDOFF, (
            "original bug", "preceding attempt", "implementation state",
            "actual verdict", "report writer", "stale",
        ))

    def test_ui_and_calculation_scenarios_require_evidence_and_review(self):
        # These assert instructions only; they do not execute either scenario.
        self.assert_phrases(LEAD, (
            "straightforward, low-risk correction", "without unnecessary approval",
            "original reproduction must be exercised", "separate review",
        ))
        self.assert_phrases(ENGINEER, ("relevant regression coverage", "actual checks"))
        self.assert_phrases(QA, ("original reproduction", "relevant regression checks"))

    def test_failed_qa_or_review_must_not_reuse_evidence(self):
        self.assert_phrases(LEAD, (
            "actionable QA or review defect", "initial failure", "preserve prior reports",
            "repeat affected checks", "verification or review is unavailable or incomplete",
        ))

    def test_upstream_overwrite_refusal_cannot_be_bypassed(self):
        instruction = (
            "If the installed upstream process refuses an overwrite, including in automated mode, "
            "honor the refusal even with owner approval: stop and escalate; "
            "never write around it or bypass it through another tool."
        )
        for path in (ROOT / LEAD, ROOT / "src/specfactory/assets" / LEAD):
            with self.subTest(path=path):
                self.assertTrue(instruction in path.read_text(encoding="utf-8"), str(path))

    def test_bug_attribution_is_carried_into_handoffs_and_official_reports(self):
        for path in (LEAD, ENGINEER, HANDOFF):
            text = guidance(path)
            for phrase in (
                "owner-provided", "Lead-generated", "Engineer-observed",
                "slug", "reproduction command", "hash", "unknown",
            ):
                with self.subTest(path=path, phrase=phrase):
                    self.assertTrue(phrase in text, f"{path}: missing {phrase}")
        text = guidance(ENGINEER)
        for phrase in ("official assessment and fix reports", "do not invent attribution"):
            with self.subTest(phrase=phrase):
                self.assertTrue(phrase in text, phrase)

    def test_lead_checks_report_attribution_and_respects_existing_guards(self):
        text = guidance(LEAD)
        for phrase in (
            "actual owner prompt", "`assessment.md` and `fix.md`",
            "before counting either as completed", "report misattribution",
            "never silently modify existing reports",
            "official overwrite and permission guards", "honor the refusal even with owner approval",
        ):
            with self.subTest(phrase=phrase):
                self.assertTrue(phrase in text, phrase)

    def test_initial_slug_is_prepared_and_attributed_before_delegation(self):
        lead = guidance(LEAD)
        for phrase in (
            "before delegating assessment", "explicitly owner-supplied slug",
            "descriptive normalized unique slug", "existing bug directory",
            "fresh unique slug", "Lead-assigned, not owner-provided",
            "explicit `slug=`", "official collision and overwrite safeguards",
        ):
            with self.subTest(phrase=phrase):
                self.assertTrue(phrase in lead, phrase)
        engineer = guidance(ENGINEER)
        for phrase in ("supplied `slug=`", "do not prompt the owner for a routine internal identifier"):
            with self.subTest(phrase=phrase):
                self.assertTrue(phrase in engineer, phrase)

    def test_unreproduced_assessment_and_upstream_refusal(self):
        for path in (LEAD, ENGINEER):
            text = guidance(path)
            for phrase in (
                "intelligible unreproduced report", "investigation and missing evidence",
                "as supported", "unintelligible report", "actual blocker", "invent an artifact",
            ):
                with self.subTest(path=path, phrase=phrase):
                    self.assertTrue(phrase in text, f"{path}: {phrase}")

    def test_packaged_roles_inherit_policy_and_shared_skill_matches_source(self):
        for path in (LEAD, ENGINEER, QA):
            with self.subTest(path=path):
                self.assertIn(
                    "Follow the shared Factory policy inherited through project instructions.",
                    guidance("src/specfactory/assets/" + path),
                )
        self.assertEqual(
            (ROOT / "src/specfactory/assets" / HANDOFF).read_bytes(),
            (ROOT / "factory-source/shared/skills/factory-handoff/SKILL.md").read_bytes(),
        )


if __name__ == "__main__":
    unittest.main()
